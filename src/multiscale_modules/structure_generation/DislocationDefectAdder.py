# DislocationDefectAdder
import networkx as nx
import numpy as np
import matplotlib.pyplot as plt
import math
import os


class DislocationDefectAdder:
    def __init__(
        self,
        graphene_structure,
        total_defect_density_range=(0, 5),  # Total density range for all defect types
        defect_probabilities_input=None,  # Relative probabilities for each defect type
        poisson_ratio=0.1,
        dislocation_scale_factor=10.0,
        defect_type="5_7_double",
        output_dir="output",  # Added output_dir parameter
        min_defect_distance=0.0,
        custom_defect_pattern=None,
    ):
        self.graphene_structure = graphene_structure.copy()
        self.initial_atom_count = self.graphene_structure.shape[0]
        self.total_defect_density_range = total_defect_density_range
        self.poisson_ratio = poisson_ratio
        self.dislocation_scale_factor = dislocation_scale_factor
        self.a_cc = 1.421
        self.output_dir = output_dir  # Store output_dir
        self.min_defect_distance = max(0.0, float(min_defect_distance))
        self.custom_defect_pattern = custom_defect_pattern or {}
        self.defect_center_positions = []
        self.initial_defect_distribution = {}
        
        # Ensure output directory exists
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Initialize defect type tracking
        self.defect_types = {
            'Stone-Wales': '5_7_double',
            '5_7_single': '5_7_single',
            'interstitial': 'interstitial'
        }
        
        # Check if we should skip defect configuration
        if isinstance(self.total_defect_density_range, tuple) and \
           abs(self.total_defect_density_range[0]) < 1e-6 and \
           abs(self.total_defect_density_range[1]) < 1e-6 and \
           not self.custom_defect_pattern:
            print("Density range is (0.00, 0.00) - skipping defect configuration")
            self.active_defect_types = []
            self.active_defect_probabilities = []
            self.n_burgers = 0
            self.bd = {'centers': [], 'types': [], 'densities': []}
            # Initialize neighbor_graph even when skipping defects
            self.neighbor_graph = self.build_initial_neighbour_graph()
            return
        
        # Process defect probabilities
        self.active_defect_types = []
        self.active_defect_probabilities = []
        temp_probs = []
        
        # If no defect_probabilities_input provided, use defect_type parameter
        if defect_probabilities_input is None:
            if defect_type in self.defect_types:
                print(f"Using defect_type parameter: {defect_type}")
                defect_probabilities_input = {defect_type: 1.0}
            else:
                print(f"Warning: Invalid defect_type '{defect_type}'. Defaulting to Stone-Wales defect.")
                defect_probabilities_input = {'Stone-Wales': 1.0}
        
        if not defect_probabilities_input or not isinstance(defect_probabilities_input, dict):
            print("Warning: defect_probabilities_input is invalid. Defaulting to Stone-Wales defect.")
            self.active_defect_types = ['Stone-Wales']
            self.active_defect_probabilities = [1.0]
        else:
            for defect_name in self.defect_types.keys():
                prob = defect_probabilities_input.get(defect_name, 0.0)
                if prob < 0:
                    print(f"Warning: Probability for {defect_name} is negative. Setting to 0.")
                    prob = 0.0
                if prob > 0:
                    self.active_defect_types.append(defect_name)
                    temp_probs.append(prob)
            
            if not self.active_defect_types:
                print("Warning: No defect types have positive probability. Defaulting to Stone-Wales defect.")
                self.active_defect_types = ['Stone-Wales']
                self.active_defect_probabilities = [1.0]
            else:
                # Normalize probabilities
                prob_sum = sum(temp_probs)
                if prob_sum > 0:
                    self.active_defect_probabilities = [p / prob_sum for p in temp_probs]
                else:
                    self.active_defect_types = ['Stone-Wales']
                    self.active_defect_probabilities = [1.0]
        
        print(f"Defect introduction configured for: {self.active_defect_types} with probabilities {self.active_defect_probabilities}")
        
        # Calculate total number of defects based on total density
        self.n_burgers = self.calculate_dislocation_count()
        
        # Initialize bd as a dictionary to store defect information
        self.bd = {
            'centers': [],  # List of initial atom indices
            'types': [],    # List of defect types
            'densities': [] # List of defect densities
        }
        
        self.chiral_vector, self.rotation_matrix = self.calculate_chirality_vectors()
        self.neighbor_graph = self.build_initial_neighbour_graph()
        self.distribute_dislocations()
        self.n_total_defects = self.calculate_dislocation_count()
        self.defect_pipeline = [] # 每个元素是: {'original_center_idx': int, 'defect_type': str, 'status': 'pending', ...}

        # Initialize dislocation_positions
        self.dislocation_positions = np.zeros((self.n_burgers, 3))
        
    def calculate_dislocation_count(self):
        """
        Calculate the number of defects based on the total defect density.
        The density is a percentage of total atoms.
        """
        if isinstance(self.total_defect_density_range, tuple):
            density_percent = np.random.uniform(*self.total_defect_density_range)
        else:
            density_percent = self.total_defect_density_range
            
        total_atoms = self.graphene_structure.shape[0]
        return max(1, int(density_percent * total_atoms / 100.0))

    def calculate_chirality_vectors(self, n=4, m=4):
        chiral_vector = np.array([n, m])
        chiral_vector_norm = np.hypot(*chiral_vector)
        if chiral_vector_norm == 0: # Avoid division by zero
            unit_chiral_vector = np.array([1.0, 0.0]) # Default to armchair-like
        else:
            unit_chiral_vector = chiral_vector / chiral_vector_norm
        rotation_matrix = np.array(
            [
                [unit_chiral_vector[0], unit_chiral_vector[1]],
                [-unit_chiral_vector[1], unit_chiral_vector[0]],
            ]
        )
        return chiral_vector, rotation_matrix

    def build_initial_neighbour_graph(self):
        """
        Builds the initial neighbor graph from the graphene_structure.
        """
        neighbour_graph = nx.Graph()
        num_atoms = self.graphene_structure.shape[0]
        positions = {}
        for i in range(num_atoms):
            position = self.graphene_structure[i, :2]
            positions[i] = position
            # Ensure nodes are added based on their actual index if graphene_structure can have atoms removed
            neighbour_graph.add_node(i, pos=position)

        max_distance = 1.5 * self.a_cc # Standard cutoff for graphene
        for i in range(num_atoms):
            for j in range(i + 1, num_atoms):
                distance = np.linalg.norm(self.graphene_structure[i, :2] - self.graphene_structure[j, :2])
                if distance < max_distance:
                    neighbour_graph.add_edge(i, j)
        # self.positions = positions # Store positions if needed for visualization outside
        return neighbour_graph

    def build_neighbour_graph(self):
        """
        保证节点编号严格为 0~N-1，且与 graphene_structure 行号一一对应。
        """
        self.neighbor_graph = nx.Graph()
        num_atoms = self.graphene_structure.shape[0]
        for i in range(num_atoms):
            self.neighbor_graph.add_node(i)
        max_distance = 1.5 * self.a_cc
        for i in range(num_atoms):
            for j in range(i + 1, num_atoms):
                distance = np.linalg.norm(self.graphene_structure[i, :2] - self.graphene_structure[j, :2])
                if distance < max_distance:
                    self.neighbor_graph.add_edge(i, j)
        # 可选：更新 positions
        self.positions = {i: self.graphene_structure[i, :2] for i in range(num_atoms)}

    def visualize_graph(
        self, positions=None, title="Neighbour Graph Visualization with Dislocations", highlight_nodes=None
    ):
        if positions is None:
            if hasattr(self, 'positions'):
                 positions = self.positions
            else: # Fallback if self.positions not yet set
                 positions = {node: data["pos"] for node, data in self.neighbor_graph.nodes(data=True)}

        if not positions and self.neighbor_graph.number_of_nodes() > 0: # if positions is empty but graph has nodes
            print("Warning: Positions for visualization not found, attempting to extract from graph.")
            positions = {node: data.get("pos", np.random.rand(2)) for node, data in self.neighbor_graph.nodes(data=True)}
            if not positions:
                print("Error: Cannot visualize graph without node positions.")
                return

        if not self.neighbor_graph or self.neighbor_graph.number_of_nodes() == 0:
            print("Graph is empty, nothing to visualize.")
            return

        N = self.neighbor_graph.number_of_nodes()
        scale = math.sqrt(N / 400) if N > 0 else 1

        width = min(20, max(5, 10 * scale))
        height = min(16, max(4, 8 * scale))
        plt.figure(figsize=(width, height))

        base_node_size = 100
        node_size = max(10, int(base_node_size / scale)) if scale > 0 else base_node_size
        base_font_size = 8
        font_size = max(2, int(base_font_size / scale)) if scale > 0 else base_font_size

        draw_labels = N <= 500

        # Ensure all nodes in the graph have a position
        for node in self.neighbor_graph.nodes():
            if node not in positions:
                print(f"Warning: Node {node} is in the graph but missing from positions. Assigning random position.")
                positions[node] = np.random.rand(2) * np.mean([p for p in positions.values()], axis=0) * 0.1 # Small offset from mean

        nx.draw(
            self.neighbor_graph,
            pos=positions,
            with_labels=draw_labels,
            node_color="skyblue",
            edge_color="gray",
            node_size=node_size,
            font_size=font_size,
            nodelist=list(self.neighbor_graph.nodes()) # Ensure nodelist matches positions
        )

        if self.bd['centers'] and len(self.bd['centers']) > 0:
            dislocation_center_nodes = [int(entry) for entry in self.bd['centers'] if int(entry) in self.neighbor_graph] # Ensure nodes exist
            if dislocation_center_nodes:
                 nx.draw_networkx_nodes(
                    self.neighbor_graph,
                    pos=positions,
                    nodelist=dislocation_center_nodes,
                    node_color="red",
                    node_size=int(node_size * 1.5),
                    label="Dislocations",
                )

        if highlight_nodes:
            existing_highlight_nodes = [n for n in highlight_nodes if n in self.neighbor_graph]
            if existing_highlight_nodes:
                nx.draw_networkx_nodes(
                    self.neighbor_graph,
                    pos=positions,
                    nodelist=existing_highlight_nodes,
                    node_color="yellow",
                    node_size=int(node_size * 2.0),
                    label="Affected Atoms"
                )

        plt.title(title)
        plt.xlabel("x-coordinate")
        plt.ylabel("y-coordinate")
        if draw_labels or (self.bd['centers'] and len(self.bd['centers']) > 0) or highlight_nodes:
            plt.legend(loc="upper right")
        plt.tight_layout()
        
        # Use self.output_dir consistently
        os.makedirs(self.output_dir, exist_ok=True)
        plt.savefig(os.path.join(self.output_dir, f"debug_{title.replace(' ', '_')}.png"))
        plt.show()

    def distribute_dislocations(self):
        """
        Distributes dislocation centers across the graphene structure and assigns defect types.
        Each defect type's density is a percentage of total atoms.
        """
        if self.custom_defect_pattern:
            self._distribute_custom_pattern()
            return

        # Check if density range is (0.00, 0.00)
        if isinstance(self.total_defect_density_range, tuple) and \
           abs(self.total_defect_density_range[0]) < 1e-6 and \
           abs(self.total_defect_density_range[1]) < 1e-6:
            print("Density range is (0.00, 0.00) - returning perfect graphene structure")
            self.n_burgers = 0
            self.bd = {'centers': [], 'types': [], 'densities': []}
            return

        self.build_neighbour_graph()
        
        valid_centers = []
        neighbor_cache = {}
        second_neighbor_cache = {}

        # Find valid centers (atoms with 3 neighbors)
        for i in list(self.neighbor_graph.nodes()):
            if i >= self.graphene_structure.shape[0]: 
                continue

            if self.neighbor_graph.degree(i) == 3:
                is_center_valid = True
                current_neighbors = list(self.neighbor_graph.neighbors(i))
                for neigh in current_neighbors:
                    if self.neighbor_graph.degree(neigh) != 3:
                        is_center_valid = False
                        break
                if is_center_valid:
                    valid_centers.append(i)
                    neighbors_set = set(current_neighbors)
                    second_neighbors_set = set()
                    for neigh in neighbors_set:
                        second_neighbors_set.update(self.neighbor_graph.neighbors(neigh))
                    second_neighbors_set.discard(i)
                    neighbor_cache[i] = neighbors_set
                    second_neighbor_cache[i] = second_neighbors_set

        if not valid_centers:
            print("No valid centers found for placing defects.")
            self.n_burgers = 0
            self.bd = {'centers': [], 'types': [], 'densities': []}
            return

        # Calculate number of defects for each type based on their individual densities
        total_atoms = self.graphene_structure.shape[0]
        defect_counts = {}
        
        # First calculate total number of defects based on density
        if isinstance(self.total_defect_density_range, tuple):
            density_percent = np.random.uniform(*self.total_defect_density_range)
        else:
            density_percent = self.total_defect_density_range
        
        total_defects = max(1, int(density_percent * total_atoms / 100.0))
        
        for defect_type in self.active_defect_types:
            # Get the probability for this defect type
            prob = self.active_defect_probabilities[self.active_defect_types.index(defect_type)]
            # Calculate number of defects for this type based on its probability
            count = int(prob * total_defects)
            defect_counts[defect_type] = count

        # Initialize bd dictionary
        self.bd = {
            'centers': [],
            'types': [],
            'densities': []
        }

        # Distribute defects
        chosen_indices = []
        attempts = 0
        max_attempts = len(valid_centers) * 5

        for defect_type, count in defect_counts.items():
            if count == 0:
                continue

            centers_for_type = []
            attempts = 0
            
            while len(centers_for_type) < count and attempts < max_attempts:
                attempts += 1
                if not valid_centers:
                    break
                    
                candidate_idx = np.random.choice(len(valid_centers))
                candidate = valid_centers[candidate_idx]

                is_far_enough = True
                for selected_center in chosen_indices:
                    if (candidate == selected_center or
                        candidate in neighbor_cache.get(selected_center, set()) or
                        candidate in second_neighbor_cache.get(selected_center, set())):
                        is_far_enough = False
                        break
                    if self.min_defect_distance > 0:
                        candidate_pos = self.graphene_structure[candidate, :2]
                        selected_pos = self.graphene_structure[selected_center, :2]
                        if np.linalg.norm(candidate_pos - selected_pos) < self.min_defect_distance:
                            is_far_enough = False
                            break

                if is_far_enough:
                    centers_for_type.append(candidate)
                    chosen_indices.append(candidate)
                    valid_centers.pop(candidate_idx)

            # Add centers for this defect type to bd
            self.bd['centers'].extend(centers_for_type)
            self.bd['types'].extend([defect_type] * len(centers_for_type))
            # Store the actual density percentage for each defect
            self.bd['densities'].extend([self.active_defect_probabilities[self.active_defect_types.index(defect_type)] 
                                       for _ in range(len(centers_for_type))])

        # Update n_burgers to total number of defects
        self.n_burgers = len(self.bd['centers'])
        
        if self.n_burgers == 0:
            print("No defects could be placed.")
            return

        print(f"Distributed {self.n_burgers} defects (total density: {density_percent:.2f}%):")
        for defect_type in self.active_defect_types:
            count = self.bd['types'].count(defect_type)
            prob = self.active_defect_probabilities[self.active_defect_types.index(defect_type)]
            actual_density = count / total_atoms * 100.0
            print(f"- {defect_type}: {count} defects ({actual_density:.4f}% of total atoms, proportion: {prob:.2f})")
        self.defect_center_positions = [
            self.graphene_structure[idx, :3].copy() for idx in self.bd['centers']
        ]
        self.initial_defect_distribution = {
            defect_type: self.bd['types'].count(defect_type)
            for defect_type in self.get_active_defect_types()
        }
        
        self.visualize_graph(title="Initial Graph with Chosen Defect Centers")

    def _collect_valid_centers(self):
        """
        Collect defect-capable centers and their same-y bonded partners.

        Returns:
            list[dict]: Each entry contains center index, bonded partner index,
            x/y coordinates, and a rounded row key.
        """
        self.build_neighbour_graph()

        valid_centers = []
        for i in list(self.neighbor_graph.nodes()):
            if i >= self.graphene_structure.shape[0]:
                continue
            if self.neighbor_graph.degree(i) != 3:
                continue

            neighbors = list(self.neighbor_graph.neighbors(i))
            if not all(self.neighbor_graph.degree(n) == 3 for n in neighbors):
                continue

            same_y_neighbors = [
                neigh for neigh in neighbors
                if np.isclose(
                    self.graphene_structure[neigh, 1],
                    self.graphene_structure[i, 1],
                    atol=1e-1,
                )
            ]
            if len(same_y_neighbors) != 1:
                continue

            x_coord = float(self.graphene_structure[i, 0])
            y_coord = float(self.graphene_structure[i, 1])
            valid_centers.append(
                {
                    "center": i,
                    "paired_center": int(same_y_neighbors[0]),
                    "x": x_coord,
                    "y": y_coord,
                    "row_key": round(y_coord, 6),
                }
            )

        return valid_centers

    def _distribute_custom_pattern(self):
        """
        Deterministically distribute defects for user-defined layouts.

        Supported modes:
        - single_5_7_x_row:
          choose one horizontal row (default: middle row) and place `5_7_single`
          defects along +x, selecting one bonded center pair every
          `hexagon_stride` hexagons.
        - single_5_7_y_column:
          choose one vertical center column (default: middle column) and place
          `5_7_single` defects along +y, selecting one center every
          `hexagon_stride` positions.
        - single_5_7_local:
          choose exactly one bonded center pair on the selected row.
        """
        mode = self.custom_defect_pattern.get("mode")
        if mode not in {"single_5_7_x_row", "single_5_7_y_column", "single_5_7_local"}:
            raise ValueError(f"Unsupported custom defect pattern mode: {mode}")

        valid_centers = self._collect_valid_centers()
        if not valid_centers:
            print("No valid centers found for custom defect distribution.")
            self.n_burgers = 0
            self.bd = {'centers': [], 'types': [], 'densities': []}
            return

        pair_map = {}
        for entry in valid_centers:
            center = entry["center"]
            partner = entry["paired_center"]
            pair_key = tuple(sorted((center, partner)))
            pair_info = pair_map.setdefault(
                pair_key,
                {
                    "row_key": entry["row_key"],
                    "members": [],
                },
            )
            pair_info["members"].append(entry)

        rows = {}
        for pair_key, pair_info in pair_map.items():
            members = sorted(pair_info["members"], key=lambda item: item["x"])
            if len(members) != 2:
                # A horizontal bond should contribute exactly two possible centers.
                continue
            row_pairs = rows.setdefault(pair_info["row_key"], [])
            row_pairs.append(
                {
                    "pair_key": pair_key,
                    "left_center": members[0]["center"],
                    "right_center": members[1]["center"],
                    "left_x": members[0]["x"],
                    "right_x": members[1]["x"],
                    "y": members[0]["y"],
                }
            )

        if not rows:
            print("No valid center pairs found for custom defect distribution.")
            self.n_burgers = 0
            self.bd = {'centers': [], 'types': [], 'densities': []}
            return

        hexagon_stride = int(self.custom_defect_pattern.get("hexagon_stride", 2))
        start_pair_index = int(self.custom_defect_pattern.get("start_pair_index", 0))
        center_choice = self.custom_defect_pattern.get("center_choice", "left")
        max_defects = self.custom_defect_pattern.get("max_defects")

        if hexagon_stride <= 0:
            raise ValueError(f"hexagon_stride must be > 0, got {hexagon_stride}")
        if center_choice not in {"left", "right"}:
            raise ValueError(f"center_choice must be 'left' or 'right', got {center_choice}")

        if mode in {"single_5_7_x_row", "single_5_7_local"}:
            row_selection = self.custom_defect_pattern.get("row_selection", "center")
            available_rows = sorted(rows.keys())
            if row_selection == "center":
                target_row = available_rows[len(available_rows) // 2]
            elif isinstance(row_selection, int):
                if row_selection < 0 or row_selection >= len(available_rows):
                    raise ValueError(
                        f"row_selection index {row_selection} out of range for {len(available_rows)} rows"
                    )
                target_row = available_rows[row_selection]
            else:
                target_row_value = float(row_selection)
                target_row = min(available_rows, key=lambda row: abs(row - target_row_value))

            row_pairs = sorted(rows[target_row], key=lambda pair: pair["left_x"])
            if start_pair_index < 0 or start_pair_index >= len(row_pairs):
                raise ValueError(
                    f"start_pair_index {start_pair_index} out of range for row with {len(row_pairs)} pairs"
                )

            if mode == "single_5_7_local":
                selected_pairs = [row_pairs[start_pair_index]]
            else:
                selected_pairs = row_pairs[start_pair_index::hexagon_stride]
            chosen_centers = [
                pair["left_center"] if center_choice == "left" else pair["right_center"]
                for pair in selected_pairs
            ]
            context_summary = f"row_y={target_row:.6f}, pairs={len(row_pairs)}"
        else:
            x_groups = {}
            for entry in valid_centers:
                x_groups.setdefault(round(entry["x"], 6), []).append(entry)

            available_columns = sorted(x_groups.keys())
            column_selection = self.custom_defect_pattern.get("column_selection", "center")
            if column_selection == "center":
                target_column = available_columns[len(available_columns) // 2]
            elif isinstance(column_selection, int):
                if column_selection < 0 or column_selection >= len(available_columns):
                    raise ValueError(
                        f"column_selection index {column_selection} out of range for {len(available_columns)} columns"
                    )
                target_column = available_columns[column_selection]
            else:
                target_column_value = float(column_selection)
                target_column = min(
                    available_columns,
                    key=lambda col: abs(col - target_column_value),
                )

            column_entries = sorted(x_groups[target_column], key=lambda item: item["y"])
            if start_pair_index < 0 or start_pair_index >= len(column_entries):
                raise ValueError(
                    f"start_pair_index {start_pair_index} out of range for column with {len(column_entries)} centers"
                )
            chosen_centers = [
                item["center"] for item in column_entries[start_pair_index::hexagon_stride]
            ]
            context_summary = f"column_x={target_column:.6f}, centers={len(column_entries)}"

        if max_defects is not None:
            chosen_centers = chosen_centers[: int(max_defects)]

        total_atoms = self.graphene_structure.shape[0]
        actual_density = (len(chosen_centers) / total_atoms * 100.0) if total_atoms > 0 else 0.0

        self.bd = {
            'centers': chosen_centers,
            'types': ['5_7_single'] * len(chosen_centers),
            'densities': [1.0] * len(chosen_centers),
        }
        self.n_burgers = len(chosen_centers)
        self.active_defect_types = ['5_7_single']
        self.active_defect_probabilities = [1.0]
        self.defect_center_positions = [
            self.graphene_structure[idx, :3].copy() for idx in self.bd['centers']
        ]
        self.initial_defect_distribution = {'5_7_single': len(chosen_centers)}

        print(
            f"Distributed custom {mode} pattern: "
            f"{context_summary}, selected={len(chosen_centers)}, "
            f"hexagon_stride={hexagon_stride}, start_pair_index={start_pair_index}, "
            f"center_choice={center_choice}, actual_density={actual_density:.4f}%"
        )

        self.visualize_graph(title="Initial Graph with Chosen Defect Centers")


    def calculate_dislocation_positions(self):
        if not self.bd['centers'] or len(self.bd['centers']) == 0:
            self.dislocation_positions = np.zeros((0, 3))
            print("No dislocation centers (bd) defined to calculate positions.")
            return

        self.dislocation_positions = np.zeros((self.n_burgers, 3)) # Initialize for n_burgers, not dynamically growing
        
        temp_dislocations_list = []

        for i in range(self.n_burgers):
            center_atom_idx = int(self.bd['centers'][i])
            if center_atom_idx >= self.graphene_structure.shape[0]:
                print(f"Warning: Dislocation center index {center_atom_idx} is out of bounds for graphene_structure. Skipping.")
                # Potentially set a default or skip this dislocation
                # For now, let's use origin if this happens, or better, ensure valid indices from distribute_dislocations
                # This should ideally not happen if distribute_dislocations uses graph nodes correctly.
                x0_initial = np.array([0.0, 0.0])
            else:
                 x0_initial = self.graphene_structure[center_atom_idx, :2]

            # The logic for choosing scaling factor for x0 seems specific, ensure it's robust
            # This logic might need re-evaluation depending on graphene sheet orientation and chiral vector definition
            if (self.chiral_vector[1] == 0 and
                (center_atom_idx // (2 * self.chiral_vector[0] if self.chiral_vector[0]!=0 else 1)%2 != (center_atom_idx + 1)%2 )) or \
               (self.chiral_vector[0] == self.chiral_vector[1] and center_atom_idx % 2 == 0):
                x0_scaled = x0_initial * np.array([1, 1])
            else:
                x0_scaled = x0_initial * np.array([-1, 1]) # This [-1,1] scaling might be problematic

            dislocation_coord_2d = self.rotation_matrix @ x0_scaled.reshape(2, 1)
            current_dislocation_position = np.append(dislocation_coord_2d.flatten(), 0.0) # Add z=0
            
            if i < self.dislocation_positions.shape[0]: # Check to prevent out-of-bounds if n_burgers changed
                 self.dislocation_positions[i, :] = current_dislocation_position
            else: # Should not happen if n_burgers is consistent
                 temp_dislocations_list.append(current_dislocation_position.reshape(1,3))

        if temp_dislocations_list: # If any dislocations were appended due to size mismatch
            self.dislocation_positions = np.vstack([self.dislocation_positions[:self.n_burgers]] + temp_dislocations_list)

        # print(f"Calculated dislocation_positions:\n{self.dislocation_positions}")


    def introduce_5_7_defects(self, current_centers):
        """
        原有引入 5-7 缺陷逻辑，加入调试打印、度数检查和环检测（短环检测仅做局部调试）。
        """
        import numpy as np
        import networkx as nx
        
        # --------- 辅助函数区 ---------
        def find_short_loops(graph, center, max_len=8):
            """
            局部环路检测：从中心 center 出发，DFS 找所有首尾回到 center 的简单环，返回各环的长度列表（按边数计）。
            仅检测长度在 [3, max_len] 之间的环。仅用于调试，可能对大图较慢。
            """
            loops = set()
            path = [center]
            visited = {center}

            def dfs(cur, depth):
                if depth > max_len:
                    return
                for nb in graph.neighbors(cur):
                    if nb == center and depth >= 3:
                        # 找到一个环，记录长度 depth
                        loops.add(depth)
                    elif nb not in visited:
                        path.append(nb)
                        visited.add(nb)
                        dfs(nb, depth + 1)
                        visited.remove(nb)
                        path.pop()

            dfs(center, 1)
            return sorted(loops)

        def check_local_degree(graph, nodes, label=""):
            """
            检查 nodes 列表中各节点度数是否为 3，打印异常节点及其邻居列表。
            """
            for n in nodes:
                deg = graph.degree(n)
                if deg != 3:
                    nbrs = list(graph.neighbors(n))
                    print(f"[WARN] {label} 节点 {n} 度数异常: {deg}, 邻居={nbrs}")

        def check_global_degree(graph):
            """
            全局度数检查：遍历整个图，若有度数 != 3 的节点，打印它们。
            """
            bad = [n for n, d in graph.degree() if d != 3]
            if bad:
                print(f"[ERROR] 全局度数异常节点 (度数!=3)：{bad}")
            else:
                print("[INFO] 全局度数正常：所有节点度数均为 3。")

        # --------- 主逻辑开始 ---------
        if self.bd is None:
            print("No valid dislocation centers available for introducing defects.")
            return

        for center in current_centers:
            A = center  # 原逻辑中的中心
            print(f"\n[DEBUG] ==== 开始处理中心 A={A} ====")

            # 操作前度数检查
            degA_before = self.neighbor_graph.degree(A)
            print(f"[DEBUG] 操作前：节点 {A} 度数 = {degA_before}")
            if degA_before != 3:
                print(f"[WARN] 中心 {A} 操作前度数不是 3，而是 {degA_before}，跳过该中心")
                continue

            # 1. 获取邻居并检查
            neighbors = list(self.neighbor_graph.neighbors(A))
            print(f"[DEBUG] center {A} 初始 neighbors = {neighbors}")
            for n in neighbors:
                coord = self.graphene_structure[n, :2]
                print(f"    Neighbor {n} 坐标 = {coord.tolist()}")

            if len(neighbors) != 3:
                print(f"Error: Invalid neighbours for dislocation center {A}. Expected 3, got {len(neighbors)}.")
                continue

            # 2. 找同 y 邻居 B
            tol = 1e-1
            same_y_neighbors = [
                neigh for neigh in neighbors
                if np.isclose(self.graphene_structure[neigh, 1], self.graphene_structure[A, 1], atol=tol)
            ]
            print(f"[DEBUG] same_y_neighbors = {same_y_neighbors}")
            if len(same_y_neighbors) != 1:
                print(f"Error: Could not find exactly one neighbour with the same y-coordinate for dislocation center {A}. Found {len(same_y_neighbors)}.")
                # 仍可继续，也可 skip，按原逻辑是 continue
                continue
            B = same_y_neighbors[0]
            print(f"[DEBUG] 选中 B = {B}")

            # 3. 识别 A1, A2
            A_neighbors = neighbors  # 包括 B
            A1, A2 = [n for n in A_neighbors if n != B]
            print(f"[DEBUG] A_neighbors = {A_neighbors}, A1={A1}, A2={A2}")

            # 4. 识别 B_neighbors
            B_neighbors = list(self.neighbor_graph.neighbors(B))
            B1B2 = [n for n in B_neighbors if n != A]
            print(f"[DEBUG] B_neighbors = {B_neighbors}, 排除 A 后 B1B2 = {B1B2}")
            if len(B1B2) != 2:
                print(f"Warning: B({B}) has neighbors {B_neighbors}, but only {len(B1B2)} not A({A})")
                # continue or不过按原逻辑 continue
                continue
            B1, B2 = B1B2
            print(f"[DEBUG] B1={B1}, B2={B2}")

            # 5. 操作前局部环路检测
            loops_before = find_short_loops(self.neighbor_graph, A, max_len=8)
            print(f"[TRACE] 操作前 A={A} 局部环长度列表: {loops_before}")

            # 6. 断开 A 与 A_neighbors
            print(f"[DEBUG] 开始断边：移除 A={A} 与其 neighbors")
            for n in A_neighbors:
                exists = self.neighbor_graph.has_edge(A, n)
                print(f"    断边前检查 edge({A},{n}): exists={exists}")
                if exists:
                    self.neighbor_graph.remove_edge(A, n)
                    print(f"    已移除 edge({A},{n})")
                else:
                    print(f"    [WARN] 计划移除的边({A},{n})不存在")

            # 7. 断开 B 与 B_neighbors
            print(f"[DEBUG] 开始断边：移除 B={B} 与其 neighbors")
            for n in B_neighbors:
                exists = self.neighbor_graph.has_edge(B, n)
                print(f"    断边前检查 edge({B},{n}): exists={exists}")
                if exists:
                    self.neighbor_graph.remove_edge(B, n)
                    print(f"    已移除 edge({B},{n})")
                else:
                    print(f"    [WARN] 计划移除的边({B},{n})不存在")

            # 8. 坐标更新前记录旧坐标
            coordA_old = self.graphene_structure[A, :2].copy()
            coordB_old = self.graphene_structure[B, :2].copy()
            print(f"[DEBUG] 坐标更新前 A_old={coordA_old.tolist()}, B_old={coordB_old.tolist()}")

            # 9. 维持原逻辑坐标计算
            midpoint = (self.graphene_structure[A, :2] + self.graphene_structure[B, :2]) / 2
            delta = self.graphene_structure[B, :2] - self.graphene_structure[A, :2]
            perpendicular_vector = np.array([-delta[1], delta[0]])
            norm_p = np.linalg.norm(perpendicular_vector)
            if norm_p == 0:
                print(f"[WARN] perpendicular_vector 零向量，跳过坐标偏移")
                perpendicular_unit = perpendicular_vector
            else:
                perpendicular_unit = perpendicular_vector / norm_p
            h = self.a_cc / 2
            new_coord1 = np.append(midpoint + h * perpendicular_unit, 0)
            new_coord2 = np.append(midpoint - h * perpendicular_unit, 0)
            # 按 y 排序
            if new_coord1[1] < new_coord2[1]:
                coord_upper, coord_lower = new_coord1, new_coord2
            else:
                coord_upper, coord_lower = new_coord2, new_coord1
            # 应用坐标更新
            self.graphene_structure[A, :2] = coord_upper[:2]
            self.graphene_structure[B, :2] = coord_lower[:2]
            coordA_new = self.graphene_structure[A, :2].copy()
            coordB_new = self.graphene_structure[B, :2].copy()
            print(f"[DEBUG] 坐标更新后 A_new={coordA_new.tolist()}, B_new={coordB_new.tolist()}")

            # 10. 重连边（基于坐标位置判断）
            print(f"[DEBUG] 开始基于坐标位置重连边")
            
            # 先连接A和B
            self.neighbor_graph.add_edge(A, B)
            print(f"    已添加 edge({A},{B})")
            
            # 获取新坐标位置
            coord_A = self.graphene_structure[A, :2]
            coord_B = self.graphene_structure[B, :2]
            
            # 确定哪个是上方，哪个是下方
            if coord_A[1] > coord_B[1]:
                upper_atom, lower_atom = A, B
                upper_coord, lower_coord = coord_A, coord_B
            else:
                upper_atom, lower_atom = B, A
                upper_coord, lower_coord = coord_B, coord_A
            
            # 重连A的其他邻居（A1, A2）
            for neighbor in [A1, A2]:
                neighbor_coord = self.graphene_structure[neighbor, :2]
                # 根据y坐标关系决定连接
                # 如果邻居的y坐标介于upper和lower之间，根据原始关系连接
                if lower_coord[1] < neighbor_coord[1] < upper_coord[1]:
                    # 邻居原本是A的邻居，所以：
                    # 如果A是upper，则连到upper；如果A是lower，则连到lower
                    if A == upper_atom:
                        self.neighbor_graph.add_edge(upper_atom, neighbor)
                        print(f"    已添加 edge({upper_atom},{neighbor})")
                    else:
                        self.neighbor_graph.add_edge(lower_atom, neighbor)
                        print(f"    已添加 edge({lower_atom},{neighbor})")
                # 如果邻居在两个原子之外
                elif neighbor_coord[1] > upper_coord[1]:
                    self.neighbor_graph.add_edge(upper_atom, neighbor)
                    print(f"    已添加 edge({upper_atom},{neighbor})")
                elif neighbor_coord[1] < lower_coord[1]:
                    self.neighbor_graph.add_edge(lower_atom, neighbor)
                    print(f"    已添加 edge({lower_atom},{neighbor})")
            
            # 重连B的其他邻居（B1, B2）
            for neighbor in [B1, B2]:
                neighbor_coord = self.graphene_structure[neighbor, :2]
                # 根据y坐标关系决定连接
                # 如果邻居的y坐标介于upper和lower之间，根据原始关系连接
                if lower_coord[1] < neighbor_coord[1] < upper_coord[1]:
                    # 邻居原本是B的邻居，所以：
                    # 如果B是upper，则连到upper；如果B是lower，则连到lower
                    if B == upper_atom:
                        self.neighbor_graph.add_edge(upper_atom, neighbor)
                        print(f"    已添加 edge({upper_atom},{neighbor})")
                    else:
                        self.neighbor_graph.add_edge(lower_atom, neighbor)
                        print(f"    已添加 edge({lower_atom},{neighbor})")
                # 如果邻居在两个原子之外
                elif neighbor_coord[1] > upper_coord[1]:
                    self.neighbor_graph.add_edge(upper_atom, neighbor)
                    print(f"    已添加 edge({upper_atom},{neighbor})")
                elif neighbor_coord[1] < lower_coord[1]:
                    self.neighbor_graph.add_edge(lower_atom, neighbor)
                    print(f"    已添加 edge({lower_atom},{neighbor})")

            # 11. 操作后度数检查
            degA_after = self.neighbor_graph.degree(A)
            degB_after = self.neighbor_graph.degree(B)
            print(f"[DEBUG] 操作后度数: A={degA_after}, B={degB_after}, A1={self.neighbor_graph.degree(A1)}, A2={self.neighbor_graph.degree(A2)}, B1={self.neighbor_graph.degree(B1)}, B2={self.neighbor_graph.degree(B2)}")
            # 检查 A, B, A1, A2, B1, B2
            check_local_degree(self.neighbor_graph, [A, B, A1, A2, B1, B2], label=f"A={A}")

            # 12. 操作后局部环检测
            loops_after = find_short_loops(self.neighbor_graph, A, max_len=8)
            print(f"[TRACE] 操作后 A={A} 局部环长度列表: {loops_after}")
            if 5 not in loops_after or 7 not in loops_after:
                print(f"[WARN] 中心 {A} 操作后未同时出现 5-环 和 7-环: {loops_after}")

            # 13. 可视化
            print(f"[INFO] 调用 visualize_graph() 可视化中心 {A} 操作后结构")
            self.visualize_graph()

        # 14. 批量结束后全局检查
        print("\n[DEBUG] ==== 批量操作结束，进行全局度数检查 ====")
        check_global_degree(self.neighbor_graph)

    def sync_after_deletion(self, deleted_indices):
        """
        同步 graphene_structure、bd、neighbor_graph，保证索引一致。
        deleted_indices: list of atom indices to be deleted (升序、无重复)
        """
        # 1. 删除 graphene_structure
        self.graphene_structure = np.delete(self.graphene_structure, deleted_indices, axis=0)
        # 2. 更新 bd
        mask = [c not in deleted_indices for c in self.bd['centers']]
        self.bd['centers'] = [c for c, m in zip(self.bd['centers'], mask) if m]
        self.bd['types'] = [t for t, m in zip(self.bd['types'], mask) if m]
        self.bd['densities'] = [d for d, m in zip(self.bd['densities'], mask) if m]
        # 3. 重新映射所有索引
        old_indices = np.arange(self.graphene_structure.shape[0] + len(deleted_indices))
        new_indices = np.delete(old_indices, deleted_indices)
        index_map = {old: new for new, old in enumerate(new_indices)}
        self.bd['centers'] = [index_map[c] for c in self.bd['centers']]
        # 4. 更新 neighbor_graph（不是重建，而是更新节点编号）
        print("DEBUG: 更新 neighbor_graph 节点编号")
        # 创建新的图，保持原有的拓扑结构
        new_graph = nx.Graph()
        # 添加所有保留的节点（使用新编号）
        for old_idx in sorted(index_map.keys()):
            new_idx = index_map[old_idx]
            new_graph.add_node(new_idx)
        # 添加所有保留的边（使用新编号）
        for u, v in self.neighbor_graph.edges():
            if u in index_map and v in index_map:
                new_u = index_map[u]
                new_v = index_map[v]
                new_graph.add_edge(new_u, new_v)
        self.neighbor_graph = new_graph
        # 更新positions
        new_positions = {}
        for old_idx, new_idx in index_map.items():
            if new_idx < self.graphene_structure.shape[0]:
                new_positions[new_idx] = self.graphene_structure[new_idx, :2]
        self.positions = new_positions
        print("DEBUG: 更新后 degree dist:", np.bincount([d for _, d in self.neighbor_graph.degree()]))

    def introduce_interstitial_defect(self, current_centers):
        """
        引入一个间隙缺陷类型，并同步更新 graphene_structure 和 bd。
        """
        if self.bd is None:
            print("No valid dislocation centers available for introducing defects.")
            return

        valid_dislocations = []
        for center in current_centers:
            if center not in self.neighbor_graph.nodes:
                continue
            valid_dislocations.append(center)

        all_nodes_to_remove = []
        for dislocation_center in valid_dislocations:
            neighbors = list(self.neighbor_graph.neighbors(dislocation_center))
            if len(neighbors) != 3:
                print(f"Error: Invalid neighbors for dislocation center {dislocation_center}. Expected 3, got {len(neighbors)}.")
                continue
            is_left = False
            for neigh in neighbors:
                if self.graphene_structure[neigh, 0] > self.graphene_structure[dislocation_center, 0] and \
                np.isclose(self.graphene_structure[neigh, 1], self.graphene_structure[dislocation_center, 1], atol=1e-1):
                    is_left = True
                    target_neighbor = neigh
                    break
            else:
                target_neighbor = min(neighbors, key=lambda n: abs(self.graphene_structure[n, 1] - self.graphene_structure[dislocation_center, 1]))
            # 获取上下邻居
            dislocation_center_upper = max(neighbors, key=lambda n: self.graphene_structure[n, 1])
            dislocation_center_lower = min(neighbors, key=lambda n: self.graphene_structure[n, 1])
            target_neighbors = list(self.neighbor_graph.neighbors(target_neighbor))
            target_neighbors.remove(dislocation_center)
            target_neighbor_upper = max(target_neighbors, key=lambda n: self.graphene_structure[n, 1])
            target_neighbor_lower = min(target_neighbors, key=lambda n: self.graphene_structure[n, 1])
            h = self.a_cc
            def vertical_shift(atom, offset):
                self.graphene_structure[atom, 1] += offset
            # 检查是否会与现有结构冲突
            # 先检查要添加的边是否已经存在
            if not self.neighbor_graph.has_edge(dislocation_center_upper, dislocation_center_lower):
                self.neighbor_graph.add_edge(dislocation_center_upper, dislocation_center_lower)
                print(f"    添加边: ({dislocation_center_upper}, {dislocation_center_lower})")
            else:
                print(f"    警告: 边({dislocation_center_upper}, {dislocation_center_lower})已存在，跳过")
                
            if not self.neighbor_graph.has_edge(target_neighbor_upper, target_neighbor_lower):
                self.neighbor_graph.add_edge(target_neighbor_upper, target_neighbor_lower)
                print(f"    添加边: ({target_neighbor_upper}, {target_neighbor_lower})")
            else:
                print(f"    警告: 边({target_neighbor_upper}, {target_neighbor_lower})已存在，跳过")
            
            # 移动原子位置
            vertical_shift(dislocation_center_upper, -h / 4)
            vertical_shift(dislocation_center_lower, h / 4)
            vertical_shift(target_neighbor_upper, -h / 4)
            vertical_shift(target_neighbor_lower, h / 4)
            all_nodes_to_remove.extend([dislocation_center, target_neighbor])

        # 删除所有要删除的原子（去重并排序，保证索引正确）
        all_nodes_to_remove = sorted(set(all_nodes_to_remove))
        if all_nodes_to_remove:
            self.sync_after_deletion(all_nodes_to_remove)
            self.visualize_graph(
                {k: v for k, v in self.positions.items() if k in self.neighbor_graph.nodes},
                title=f"After Removing Nodes and Rebuilding Graph (all interstitials)"
            )


    def find_closest_neighbours(self, atom_idx, exclude_indices=None, num_neighbours=3):
        if exclude_indices is None:
            exclude_indices = []
        
        # Ensure atom_idx is valid
        if atom_idx >= self.graphene_structure.shape[0]:
            print(f"Error in find_closest_neighbours: atom_idx {atom_idx} out of bounds.")
            return []

        atom_coord = self.graphene_structure[atom_idx, :2]
        distances = []
        for i in range(self.graphene_structure.shape[0]):
            if i == atom_idx or i in exclude_indices:
                continue
            
            dist = np.linalg.norm(atom_coord - self.graphene_structure[i, :2])
            distances.append((dist, i))
        
        distances.sort()
        return [idx for _, idx in distances[:num_neighbours]]


    def apply_dislocations(self):
        """
        Applies displacement field to atoms due to calculated dislocation positions.
        This typically simulates elastic deformation, not topological changes.
        """
        if self.dislocation_positions is None or self.dislocation_positions.shape[0] == 0 or self.n_burgers == 0:
            print("No dislocation positions or n_burgers is zero. Skipping apply_dislocations.")
            return

        num_atoms_total = self.graphene_structure.shape[0]
        if num_atoms_total == 0:
            print("No atoms in graphene structure. Skipping apply_dislocations.")
            return

        for j in range(num_atoms_total):
            total_displacement_vector = np.array([0.0, 0.0])
            atom_j_pos_2d = self.graphene_structure[j, :2]

            for h_idx in range(self.dislocation_positions.shape[0]): # Iterate over calculated dislocation positions
                # Ensure h_idx corresponds to a valid dislocation in self.chiral_vector if it's per-dislocation
                # Assuming self.chiral_vector is global or self.bd[h_idx, ...] contains specific chiral info
                
                disl_pos_2d = self.dislocation_positions[h_idx, :2]
                dx_vector = atom_j_pos_2d - disl_pos_2d # Vector from dislocation core to atom j

                # Burgers vector properties - this might need to be per-dislocation if they vary
                # Using global self.chiral_vector for now
                # If chiral_vector is [0,0], hypot will be 0, atan2 might be an issue.
                if np.hypot(self.chiral_vector[0], self.chiral_vector[1]) == 0:
                    # print(f"Warning: Chiral vector norm is zero for dislocation {h_idx}. Skipping its contribution.")
                    continue # Avoid division by zero or undefined angle

                phi_burgers_angle = np.arctan2(self.chiral_vector[1], self.chiral_vector[0])
                burgers_magnitude = np.hypot(self.chiral_vector[0], self.chiral_vector[1]) * self.a_cc # Typical definition

                # Rotation matrix for coordinate system aligned with Burgers vector
                cos_phi_b = np.cos(phi_burgers_angle)
                sin_phi_b = np.sin(phi_burgers_angle)
                burgers_rotation_matrix = np.array(
                    [[cos_phi_b, sin_phi_b],
                     [-sin_phi_b, cos_phi_b]]
                )

                # Coordinates of dx in the rotated system (aligned with Burgers vector)
                x_rot_vector = burgers_rotation_matrix @ dx_vector
                
                # Angle and radius in the rotated system
                phi_angle_in_rot = np.arctan2(x_rot_vector[1], x_rot_vector[0])
                r_dist_in_rot = np.hypot(*x_rot_vector)

                # Displacement calculation (isotropic elasticity for screw/edge dislocation components)
                # This formula is for an edge dislocation. If it's mixed, it's more complex.
                # The original formula looks like a mix or a specific form.
                if r_dist_in_rot > 1e-9:  # Avoid division by zero if atom is at dislocation core
                    # Displacement components in the rotated frame
                    # ux' component (along Burgers vector)
                    term_phi = phi_angle_in_rot / (2.0 * np.pi)
                    term_shear = (x_rot_vector[0] * x_rot_vector[1]) / (r_dist_in_rot**2) / (4.0 * np.pi * (1.0 - self.poisson_ratio))
                    xd_prime = burgers_magnitude * (term_phi + term_shear)
                    
                    # uy' component (perpendicular to Burgers vector)
                    term_log = (1.0 - 2.0 * self.poisson_ratio) * np.log(r_dist_in_rot) # log(r) can be problematic for r<1
                    term_dilat = (x_rot_vector[0]**2) / (r_dist_in_rot**2)
                    yd_prime = -burgers_magnitude / (4.0 * np.pi * (1.0 - self.poisson_ratio)) * (term_log + term_dilat)
                else:
                    xd_prime, yd_prime = 0.0, 0.0

                # Rotate displacement back to original coordinate system
                # Inverse of burgers_rotation_matrix is its transpose
                displacement_contribution = burgers_rotation_matrix.T @ np.array([xd_prime, yd_prime])
                total_displacement_vector += displacement_contribution

            # Apply total displacement (original code had scale factor here)
            # self.graphene_structure[j, :2] += self.dislocation_scale_factor * total_displacement_vector
            self.graphene_structure[j, :2] += total_displacement_vector # Using scale factor of 1 for now based on comment

        print("Applied dislocation displacement fields to atomic coordinates.")
        # After applying displacements, rebuild graph if topology might change due to atoms moving too far/close
        # self.build_neighbour_graph()
        # self.visualize_graph(title="After Applying Dislocation Fields")


    def add_dislocations(self):
        """
        Main method to introduce selected defect types.
        Handles multiple defect types and maintains atom indices correctly.
        """
        # Check if we should return perfect graphene
        if isinstance(self.total_defect_density_range, tuple) and \
           abs(self.total_defect_density_range[0]) < 1e-6 and \
           abs(self.total_defect_density_range[1]) < 1e-6 and \
           not self.custom_defect_pattern:
            print("Returning perfect graphene structure (no defects)")
            return self.graphene_structure

        if not self.bd['centers'] or len(self.bd['centers']) == 0:
            print("No defect centers defined. No defects will be added.")
            return self.graphene_structure

        # 按指定顺序处理缺陷，避免后续类型删除前面类型的中心
        ordered_types = [t for t in ["Stone-Wales", "interstitial", "5_7_single"] if t in self.active_defect_types]
        for defect_type in ordered_types:
            print(f"\nProcessing {defect_type} defects...")
            # 获取当前类型的所有中心
            type_centers = [center for i, center in enumerate(self.bd['centers']) 
                          if self.bd['types'][i] == defect_type]
            if not type_centers:
                print(f"No centers found for {defect_type} defects.")
                continue
            print(f"Found {len(type_centers)} centers for {defect_type} defects.")
            # 根据类型调用对应的处理函数
            if defect_type == 'Stone-Wales':
                self.introduce_5_7_defects(type_centers)
                # SW缺陷已经正确处理了拓扑结构，不需要重建邻接图
            elif defect_type == '5_7_single':
                self.introduce_single_5_7_defect(type_centers)
                # 5_7_single缺陷也已经正确处理了拓扑结构，不需要重建邻接图
            elif defect_type == 'interstitial':
                self.introduce_interstitial_defect(type_centers)
                # 间隙缺陷会删除原子，需要重建邻接图来同步索引
                print("DEBUG: 即将全局重建邻接 build_neighbour_graph，当前部分 degree dist:", np.bincount([d for _, d in self.neighbor_graph.degree()]))
                self.build_neighbour_graph()
                print("DEBUG: build_neighbour_graph 之后 degree dist:", np.bincount([d for _, d in self.neighbor_graph.degree()]))
            # Debug 输出
            print(f"[DEBUG] After {defect_type}: graphene_structure N={self.graphene_structure.shape[0]}, "
                  f"bd N={len(self.bd['centers'])}, graph N={self.neighbor_graph.number_of_nodes()}")
            print(f"[DEBUG] bd['centers']={self.bd['centers']}")
            print(f"[DEBUG] bd['types']={self.bd['types']}")
            print(f"[DEBUG] bd['densities']={self.bd['densities']}")
            degrees = [self.neighbor_graph.degree(n) for n in self.neighbor_graph.nodes()]
            print(f"[DEBUG] Degree histogram after {defect_type}: {np.bincount(degrees)}")
            print(f"[DEBUG] All node degrees: {degrees}")
            # 可视化
            self.visualize_graph(title=f"After {defect_type}")
        
        # 最后检查和清理异常边
        self._clean_abnormal_edges()
        
        # 最后可视化和返回
        self.visualize_graph(title="Final structure with all defects")
        return self.graphene_structure
    
    def _clean_abnormal_edges(self):
        """
        清理异常的边（过长或不应该存在的边）
        同时检查是否有应该连接但未连接的近邻原子
        """
        print("\n[DEBUG] 检查并清理异常边...")
        min_bond_length = 1.2 * self.a_cc  # 最小合理键长
        max_bond_length = 1.6 * self.a_cc  # 最大合理键长
        edges_to_remove = []
        
        # 首先，移除过长的边
        for u, v in self.neighbor_graph.edges():
            if u >= self.graphene_structure.shape[0] or v >= self.graphene_structure.shape[0]:
                edges_to_remove.append((u, v))
                continue
                
            dist = np.linalg.norm(self.graphene_structure[u, :2] - self.graphene_structure[v, :2])
            if dist > max_bond_length:
                edges_to_remove.append((u, v))
                print(f"    发现异常长边 ({u}, {v}), 距离={dist:.3f}, 将删除")
        
        for u, v in edges_to_remove:
            if self.neighbor_graph.has_edge(u, v):
                self.neighbor_graph.remove_edge(u, v)
        
        # 检查每个节点的度数
        print("\n[DEBUG] 检查节点度数...")
        degree_issues = []
        for node in self.neighbor_graph.nodes():
            degree = self.neighbor_graph.degree(node)
            if degree > 3:
                neighbors = list(self.neighbor_graph.neighbors(node))
                print(f"    节点 {node} 度数异常: {degree}, 邻居: {neighbors}")
                degree_issues.append(node)
                
                # 对于度数大于3的节点，保留最近的3个邻居
                neighbor_dists = []
                for neighbor in neighbors:
                    dist = np.linalg.norm(
                        self.graphene_structure[node, :2] - 
                        self.graphene_structure[neighbor, :2]
                    )
                    neighbor_dists.append((dist, neighbor))
                
                neighbor_dists.sort()
                # 移除距离最远的邻居
                for i in range(3, len(neighbor_dists)):
                    far_neighbor = neighbor_dists[i][1]
                    if self.neighbor_graph.has_edge(node, far_neighbor):
                        self.neighbor_graph.remove_edge(node, far_neighbor)
                        print(f"    移除边 ({node}, {far_neighbor})")
        
        # 新增：补充缺失的合理连接
        print("\n[DEBUG] 检查并补充缺失的合理连接...")
        edges_to_add = []
        
        # 找出所有度数小于3的节点
        low_degree_nodes = []
        for node in self.neighbor_graph.nodes():
            if node < self.graphene_structure.shape[0] and self.neighbor_graph.degree(node) < 3:
                low_degree_nodes.append(node)
        
        print(f"    发现 {len(low_degree_nodes)} 个度数小于3的节点: {low_degree_nodes}")
        
        # 检查低度数节点之间的距离，如果合理就连接
        for i, node1 in enumerate(low_degree_nodes):
            for node2 in low_degree_nodes[i+1:]:
                # 跳过已经连接的节点
                if self.neighbor_graph.has_edge(node1, node2):
                    continue
                    
                # 计算距离
                pos1 = self.graphene_structure[node1, :2]
                pos2 = self.graphene_structure[node2, :2]
                dist = np.linalg.norm(pos1 - pos2)
                
                # 如果距离在合理范围内，且两个节点都还需要更多连接
                if (min_bond_length <= dist <= max_bond_length and 
                    self.neighbor_graph.degree(node1) < 3 and 
                    self.neighbor_graph.degree(node2) < 3):
                    edges_to_add.append((node1, node2, dist))
                    print(f"    发现应添加的边: ({node1}, {node2}), 距离={dist:.3f}")
        
        # 按距离排序，优先连接距离较近的原子
        edges_to_add.sort(key=lambda x: x[2])
        
        # 添加边，但要避免任何节点度数超过3
        added_edges = 0
        for node1, node2, dist in edges_to_add:
            # 再次检查度数，因为之前的连接可能已经改变了度数
            if (self.neighbor_graph.degree(node1) < 3 and 
                self.neighbor_graph.degree(node2) < 3 and 
                not self.neighbor_graph.has_edge(node1, node2)):
                self.neighbor_graph.add_edge(node1, node2)
                added_edges += 1
                print(f"    已添加边: ({node1}, {node2}), 距离={dist:.3f}")
        
        # 总结
        if edges_to_remove:
            print(f"\n    共删除 {len(edges_to_remove)} 条异常长边")
        if degree_issues:
            print(f"    共修正 {len(degree_issues)} 个度数异常的节点")
        if added_edges > 0:
            print(f"    共添加 {added_edges} 条缺失的合理连接")
        if not edges_to_remove and not degree_issues and added_edges == 0:
            print("    未发现异常，结构完整")

    def _process_stone_wales_defects(self, current_centers, index_mapping, removed_atoms):
        """
        Process Stone-Wales defects and update indices.
        
        Args:
            current_centers: List of tuples (idx, center) for Stone-Wales defects
            index_mapping: Dictionary mapping old indices to new indices
            removed_atoms: Set of removed atom indices
        """
        for idx, center in current_centers:
            if center in removed_atoms:
                continue
                
            if center not in self.neighbor_graph:
                print(f"Skipping SW defect for center {center}: not in graph.")
                continue

            neighbors = list(self.neighbor_graph.neighbors(center))
            if len(neighbors) != 3:
                print(f"Warning: Center {center} for SW defect does not have 3 neighbors. Skipping.")
                continue

            # Find the neighbor that shares the y-coordinate
            same_y_neighbors = [
                n for n in neighbors
                if np.isclose(self.graphene_structure[n, 1],
                            self.graphene_structure[center, 1], atol=1e-1)
            ]

            if not same_y_neighbors:
                print(f"Error for SW at {center}: No neighbor found with similar y-coordinate.")
                continue
                
            if len(same_y_neighbors) > 1:
                same_y_neighbor = min(same_y_neighbors, 
                    key=lambda n: abs(self.graphene_structure[n,0] - self.graphene_structure[center,0]))
            else:
                same_y_neighbor = same_y_neighbors[0]

            # Break bonds
            bonds_to_remove = []
            for neigh in neighbors:
                if self.neighbor_graph.has_edge(center, neigh):
                    bonds_to_remove.append((center, neigh))

            same_y_neighbor_others = [n for n in self.neighbor_graph.neighbors(same_y_neighbor) 
                                    if n != center]
            for other_neigh in same_y_neighbor_others:
                if self.neighbor_graph.has_edge(same_y_neighbor, other_neigh):
                    bonds_to_remove.append((same_y_neighbor, other_neigh))
            
            for u,v in bonds_to_remove:
                if self.neighbor_graph.has_edge(u,v):
                    self.neighbor_graph.remove_edge(u,v)

            # Calculate new positions
            dc_pos = self.graphene_structure[center, :2]
            syn_pos = self.graphene_structure[same_y_neighbor, :2]
            midpoint = (dc_pos + syn_pos) / 2.0
            delta = syn_pos - dc_pos
            
            if np.linalg.norm(delta) < 1e-6:
                print(f"Error for SW at {center}: DC and SYN are too close.")
                # Restore bonds
                for u_rem, v_rem in bonds_to_remove:
                    self.neighbor_graph.add_edge(u_rem, v_rem)
                continue

            perpendicular_vector = np.array([-delta[1], delta[0]])
            perpendicular_unit = perpendicular_vector / np.linalg.norm(perpendicular_vector)
            h_offset = self.a_cc / 2.0

            new_coord1_2d = midpoint + h_offset * perpendicular_unit
            new_coord2_2d = midpoint - h_offset * perpendicular_unit

            # Update positions
            self.graphene_structure[center, :2] = new_coord1_2d
            self.graphene_structure[same_y_neighbor, :2] = new_coord2_2d
            
            # Update graph attributes
            self.neighbor_graph.nodes[center]['pos'] = new_coord1_2d
            self.neighbor_graph.nodes[same_y_neighbor]['pos'] = new_coord2_2d
            if hasattr(self, 'positions'):
                self.positions[center] = new_coord1_2d
                self.positions[same_y_neighbor] = new_coord2_2d

            # Reform bonds
            self.neighbor_graph.add_edge(center, same_y_neighbor)
            
            original_dc_other_neighbors = [n for n in neighbors if n != same_y_neighbor]
            for n_dc_other in original_dc_other_neighbors:
                self.neighbor_graph.add_edge(same_y_neighbor, n_dc_other)
            
            for n_syn_other in same_y_neighbor_others:
                self.neighbor_graph.add_edge(center, n_syn_other)

            print(f"Completed SW defect at center {center}")

    def _process_interstitial_defects(self, current_centers, index_mapping, removed_atoms):
        """
        Process interstitial defects and update indices.
        
        Args:
            current_centers: List of tuples (idx, center) for interstitial defects
            index_mapping: Dictionary mapping old indices to new indices
            removed_atoms: Set of removed atom indices
        """
        processed_centers = set()
        
        for idx, center in current_centers:
            if center in removed_atoms or center in processed_centers:
                continue
                
            if center not in self.neighbor_graph:
                print(f"Skipping interstitial defect for center {center}: not in graph.")
                continue

            neighbors = list(self.neighbor_graph.neighbors(center))
            if len(neighbors) != 3:
                print(f"Warning: Center {center} for interstitial defect does not have 3 neighbors. Skipping.")
                continue

            # Find target neighbor (preferably with similar y-coordinate)
            dc_pos = self.graphene_structure[center, :2]
            target_neighbor_idx = -1
            
            potential_tns = [n for n in neighbors if n not in processed_centers and \
                            np.isclose(self.graphene_structure[n,1], dc_pos[1], atol=self.a_cc*0.5)]
            if potential_tns:
                target_neighbor_idx = potential_tns[0]
            else:
                fallback_tns = [n for n in neighbors if n not in processed_centers]
                if fallback_tns:
                    target_neighbor_idx = fallback_tns[0]
                else:
                    continue

            if target_neighbor_idx == -1 or target_neighbor_idx not in self.neighbor_graph:
                continue
            
            tn_neighbors = list(self.neighbor_graph.neighbors(target_neighbor_idx))
            if center not in tn_neighbors or len(tn_neighbors) != 3:
                print(f"Warning: Target neighbor {target_neighbor_idx} not valid. Skipping.")
                continue

            # Get other neighbors
            dc_other_neighbors = [n for n in neighbors if n != target_neighbor_idx]
            tn_other_neighbors = [n for n in tn_neighbors if n != center]

            if len(dc_other_neighbors) != 2 or len(tn_other_neighbors) != 2:
                print(f"Error: Incorrect number of 'other' neighbors. Skipping.")
                continue
            
            # Sort by Y to get upper/lower consistently
            dc_other_neighbors.sort(key=lambda n: self.graphene_structure[n,1])
            dc_on_lower, dc_on_upper = dc_other_neighbors[0], dc_other_neighbors[1]

            tn_other_neighbors.sort(key=lambda n: self.graphene_structure[n,1])
            tn_on_lower, tn_on_upper = tn_other_neighbors[0], tn_other_neighbors[1]

            # Form new bonds
            self.neighbor_graph.add_edge(dc_on_lower, dc_on_upper)
            self.neighbor_graph.add_edge(tn_on_lower, tn_on_upper)
            
            # Adjust positions
            h_shift_val = self.a_cc * 0.1
            self.graphene_structure[dc_on_lower, 1] += h_shift_val
            self.graphene_structure[dc_on_upper, 1] -= h_shift_val
            self.graphene_structure[tn_on_lower, 1] += h_shift_val
            self.graphene_structure[tn_on_upper, 1] -= h_shift_val

            # Update graph attributes
            for n_idx in [dc_on_lower, dc_on_upper, tn_on_lower, tn_on_upper]:
                if n_idx in self.neighbor_graph:
                    self.neighbor_graph.nodes[n_idx]['pos'] = self.graphene_structure[n_idx,:2]
                    if hasattr(self, 'positions'):
                        self.positions[n_idx] = self.graphene_structure[n_idx,:2]

            # Remove the original atoms
            atoms_to_remove = [center, target_neighbor_idx]
            self.neighbor_graph.remove_nodes_from(atoms_to_remove)
            removed_atoms.update(atoms_to_remove)
            processed_centers.update(atoms_to_remove)

            # Update index mapping for remaining atoms
            for i in range(self.graphene_structure.shape[0]):
                if i not in removed_atoms:
                    if i > center:
                        index_mapping[i] -= 1
                    if i > target_neighbor_idx:
                        index_mapping[i] -= 1

            print(f"Completed interstitial defect at center {center}")

    def _rebuild_structure(self, index_mapping, removed_atoms):
        """Rebuild the graphene structure after all defects are introduced."""
        # Create new structure with remaining atoms
        remaining_indices = sorted([i for i in range(self.graphene_structure.shape[0]) 
                                 if i not in removed_atoms])
        
        new_structure = np.zeros((len(remaining_indices), 3))
        for new_idx, old_idx in enumerate(remaining_indices):
            new_structure[new_idx] = self.graphene_structure[old_idx]
        
        self.graphene_structure = new_structure

    def _update_defect_centers(self, index_mapping, removed_atoms):
        """Update defect center indices after structure rebuild."""
        new_centers = []
        new_types = []
        new_densities = []
        
        for i, center in enumerate(self.bd['centers']):
            if center in removed_atoms:
                continue
            new_center = index_mapping[center]
            if new_center is not None:
                new_centers.append(new_center)
                new_types.append(self.bd['types'][i])
                new_densities.append(self.bd['densities'][i])
        
        self.bd = {
            'centers': new_centers,
            'types': new_types,
            'densities': new_densities
        }
        self.n_burgers = len(new_centers)

    def get_bonds(self):
        """
        返回 bonds 字典，用于 LAMMPS data 文件。
        格式：{bond_id: (bond_type, atom1_id, atom2_id)}，其中 atom_id 从 1 开始。
        """
        bonds = {}
        bond_id = 1
        for i, j in self.neighbor_graph.edges():
            bonds[bond_id] = (1, i + 1, j + 1)
            bond_id += 1
        return bonds

    def _process_y_similar_atoms(self, center_x, center_y, neighbor_x, displacement, case_type, neighbor1_pos, neighbor2_pos, neighbor1_idx, neighbor2_idx):
        """
        处理与缺陷中心y坐标相近的原子进行垂直位移
        
        Args:
            center_x: 缺陷中心x坐标
            center_y: 缺陷中心y坐标（基准线位置）
            neighbor_x: 配对邻居x坐标
            displacement: 位移量
            case_type: 'A' 或 'B'，决定删除策略
            neighbor1_pos: 第一个邻居原子的坐标
            neighbor2_pos: 第二个邻居原子的坐标
            neighbor1_idx: 第一个邻居原子删除后的调整索引（已经是删除后的新索引）
            neighbor2_idx: 第二个邻居原子删除后的调整索引（已经是删除后的新索引）
        """
        y_tolerance = 0.3 * self.a_cc
        
        # 找到所有y坐标与center_y相近的原子（基于图中现存的节点）
        y_similar_atoms = []
        for node in self.neighbor_graph.nodes():
            if node < self.graphene_structure.shape[0]:
                atom_y = self.graphene_structure[node, 1]
                if abs(atom_y - center_y) < y_tolerance:
                    y_similar_atoms.append(node)
        
        print(f"[DEBUG] 找到 {len(y_similar_atoms)} 个y坐标相近的原子: {y_similar_atoms}")
        
        # 根据情况删除特定原子
        atoms_to_remove = []
        if case_type == 'A':  # center_x < neighbor_x，删除x > neighbor_x的原子
            for atom in y_similar_atoms:
                atom_x = self.graphene_structure[atom, 0]
                if atom_x > neighbor_x:
                    atoms_to_remove.append(atom)
        elif case_type == 'B':  # center_x > neighbor_x，删除x < neighbor_x的原子
            for atom in y_similar_atoms:
                atom_x = self.graphene_structure[atom, 0]
                if atom_x < neighbor_x:
                    atoms_to_remove.append(atom)
        
        print(f"[DEBUG] 将删除 {len(atoms_to_remove)} 个原子: {atoms_to_remove}")
        
        # 新逻辑：找到两个邻居原子所在的同一个垂直列
        neighbor1_x = neighbor1_pos[0]
        neighbor2_x = neighbor2_pos[0]
        x_tolerance = 0.1 * self.a_cc
        
        # 找到垂直列：两个邻居原子应该在同一个x坐标列上
        column_x = None
        if abs(neighbor1_x - neighbor2_x) < x_tolerance:
            # 两个邻居在同一垂直列
            column_x = (neighbor1_x + neighbor2_x) / 2.0
        else:
            # 分别处理两个不同的垂直列
            print(f"[DEBUG] 两个邻居不在同一垂直列，分别处理")
        
        # 找到垂直列上的所有原子
        column_atoms = []
        if column_x is not None:
            for node in self.neighbor_graph.nodes():
                if node < self.graphene_structure.shape[0] and node not in atoms_to_remove:
                    atom_x = self.graphene_structure[node, 0]
                    if abs(atom_x - column_x) < x_tolerance:
                        column_atoms.append(node)
        else:
            # 处理两个不同的垂直列
            for node in self.neighbor_graph.nodes():
                if node < self.graphene_structure.shape[0] and node not in atoms_to_remove:
                    atom_x = self.graphene_structure[node, 0]
                    if abs(atom_x - neighbor1_x) < x_tolerance or abs(atom_x - neighbor2_x) < x_tolerance:
                        column_atoms.append(node)
        
        print(f"[DEBUG] 垂直列(x≈{column_x if column_x else 'multiple'}:.3f)的原子: {column_atoms}")
        
        # 以中心原子的y值为分界线，分为上行和下行原子
        upper_atoms = []  # y > center_y
        lower_atoms = []  # y < center_y
        
        for atom in column_atoms:
            atom_y = self.graphene_structure[atom, 1]
            if atom_y > center_y:
                upper_atoms.append(atom)
            elif atom_y < center_y:
                lower_atoms.append(atom)
            # atom_y == center_y 的原子不处理
        
        print(f"[DEBUG] 上行原子(y > {center_y:.3f}): {upper_atoms}")
        print(f"[DEBUG] 下行原子(y < {center_y:.3f}): {lower_atoms}")
        
        # 上行原子集体向下位移
        for atom in upper_atoms:
            self.graphene_structure[atom, 1] -= displacement
            print(f"[DEBUG] 上行原子{atom} 向下位移 {displacement:.3f}")
        
        # 下行原子集体向上位移
        for atom in lower_atoms:
            self.graphene_structure[atom, 1] += displacement
            print(f"[DEBUG] 下行原子{atom} 向上位移 {displacement:.3f}")
        
        # 最后删除原子并同步结构
        if atoms_to_remove:
            # 使用现有的sync_after_deletion方法来正确处理删除
            self.sync_after_deletion(sorted(atoms_to_remove))
        
        # 基于坐标位置重新查找两个邻居原子
        print(f"[DEBUG] 基于坐标位置重新查找邻居原子 (情况{case_type})")
        print(f"[DEBUG] 查找目标: neighbor1_pos={neighbor1_pos}, neighbor2_pos={neighbor2_pos}")
        
        found_neighbors = self._find_atoms_near_positions([neighbor1_pos, neighbor2_pos], tolerance=0.15)
        
        if len(found_neighbors) >= 2:
            atom1, atom2 = found_neighbors[0], found_neighbors[1]
            print(f"[DEBUG] 找到邻居原子: {atom1} 和 {atom2}")
            
            if atom1 in self.neighbor_graph and atom2 in self.neighbor_graph:
                if not self.neighbor_graph.has_edge(atom1, atom2):
                    self.neighbor_graph.add_edge(atom1, atom2)
                    print(f"[DEBUG] 已连接邻居原子: ({atom1}, {atom2})")
                else:
                    print(f"[DEBUG] 邻居原子 ({atom1}, {atom2}) 已经连接")
            else:
                print(f"[DEBUG] 警告：找到的原子不在图中")
        else:
            print(f"[DEBUG] 警告：无法找到足够的邻居原子，只找到 {len(found_neighbors)} 个")
        
        # 注意：垂直位移步骤将在合并操作之后执行
        print(f"[DEBUG] 垂直位移步骤将在后续合并操作之后执行")
        
        # 返回column_x以供后续使用
        return column_x

    def _apply_regional_vertical_displacement(self, center_x, center_y, column_x, case_type):
        """
        应用区域性垂直位移：让特定区域的原子向center_y移动
        
        Args:
            center_x: 缺陷中心x坐标
            center_y: 缺陷中心y坐标（目标水平线）
            column_x: 邻居原子所在的垂直列x坐标
            case_type: 'A' 或 'B'
        """
        print(f"[DEBUG] 开始区域性垂直位移，向center_y={center_y:.3f}移动")
        
        vertical_displacement = 0.5 * self.a_cc  # 垂直位移量
        
        # 处理所有原子：根据情况进行垂直位移
        for node in self.neighbor_graph.nodes():
            if node < self.graphene_structure.shape[0]:
                atom_x = self.graphene_structure[node, 0]
                atom_y = self.graphene_structure[node, 1]
                
                if case_type == 'A':  # center_x < neighbor_x
                    # 只处理大于column_x的所有原子
                    if column_x is not None and atom_x > column_x:
                        # 根据原子相对于center_y的位置决定移动方向
                        if atom_y > center_y:
                            # 在center_y上方，向下移动
                            self.graphene_structure[node, 1] -= vertical_displacement
                            print(f"[DEBUG] 原子{node}(x>{column_x:.3f}): y从{atom_y:.3f}向下移动到{self.graphene_structure[node, 1]:.3f}")
                        elif atom_y < center_y:
                            # 在center_y下方，向上移动
                            self.graphene_structure[node, 1] += vertical_displacement
                            print(f"[DEBUG] 原子{node}(x>{column_x:.3f}): y从{atom_y:.3f}向上移动到{self.graphene_structure[node, 1]:.3f}")
                        
                else:  # case_type == 'B', center_x > neighbor_x
                    # 只处理小于column_x的所有原子
                    if column_x is not None and atom_x < column_x:
                        # 根据原子相对于center_y的位置决定移动方向
                        if atom_y > center_y:
                            # 在center_y上方，向下移动
                            self.graphene_structure[node, 1] -= vertical_displacement
                            print(f"[DEBUG] 原子{node}(x<{column_x:.3f}): y从{atom_y:.3f}向下移动到{self.graphene_structure[node, 1]:.3f}")
                        elif atom_y < center_y:
                            # 在center_y下方，向上移动
                            self.graphene_structure[node, 1] += vertical_displacement
                            print(f"[DEBUG] 原子{node}(x<{column_x:.3f}): y从{atom_y:.3f}向上移动到{self.graphene_structure[node, 1]:.3f}")
    
    def _find_atom_by_position(self, target_pos, tolerance=0.01):
        """
        根据坐标位置查找对应的原子索引
        
        Args:
            target_pos: 目标坐标位置 (x, y)
            tolerance: 坐标匹配容忍度 (相对于a_cc)
            
        Returns:
            int or None: 找到的原子索引，如果未找到则返回None
        """
        if target_pos is None:
            return None
            
        tolerance_dist = tolerance * self.a_cc
        closest_atom = None
        min_distance = float('inf')
        
        for node in self.neighbor_graph.nodes():
            if node < self.graphene_structure.shape[0]:
                atom_pos = self.graphene_structure[node, :2]
                distance = np.linalg.norm(atom_pos - target_pos)
                if distance < min_distance:
                    min_distance = distance
                    closest_atom = node
        
        if min_distance < tolerance_dist:
            print(f"[DEBUG] 找到坐标 {target_pos} 附近的原子: {closest_atom} (距离={min_distance:.6f})")
            return closest_atom
        else:
            print(f"[DEBUG] 未找到坐标 {target_pos} 附近的原子 (最近距离={min_distance:.6f})")
            return None

    def _find_atoms_near_positions(self, target_positions, tolerance=0.1):
        """
        根据坐标位置查找对应的原子索引
        
        Args:
            target_positions: 目标坐标位置列表
            tolerance: 坐标匹配容忍度 (相对于a_cc)
            
        Returns:
            list: 找到的原子索引列表
        """
        found_atoms = []
        for target_pos in target_positions:
            atom_idx = self._find_atom_by_position(target_pos, tolerance)
            if atom_idx is not None:
                found_atoms.append(atom_idx)
        return found_atoms

    def _merge_overlapping_atoms_by_x(self, row1_atoms, row2_atoms):
        """
        合并x坐标重叠的原子对
        
        Args:
            row1_atoms: 第一行原子列表
            row2_atoms: 第二行原子列表
        """
        x_tolerance = 0.1 * self.a_cc
        atoms_to_merge = []
        
        for atom1 in row1_atoms:
            if atom1 >= self.graphene_structure.shape[0]:
                continue
            atom1_x = self.graphene_structure[atom1, 0]
            
            for atom2 in row2_atoms:
                if atom2 >= self.graphene_structure.shape[0]:
                    continue
                atom2_x = self.graphene_structure[atom2, 0]
                
                if abs(atom1_x - atom2_x) < x_tolerance:
                    # 找到重叠原子对
                    print(f"[DEBUG] 发现x坐标重叠原子对: {atom1} 和 {atom2}")
                    
                    # 转移连接到保留的原子
                    atom2_neighbors = list(self.neighbor_graph.neighbors(atom2)) if atom2 in self.neighbor_graph else []
                    
                    # 为atom1添加atom2的连接
                    for neighbor in atom2_neighbors:
                        if neighbor != atom1 and neighbor in self.neighbor_graph and atom1 in self.neighbor_graph:
                            self.neighbor_graph.add_edge(atom1, neighbor)
                    
                    # 标记atom2待删除
                    atoms_to_merge.append(atom2)
                    break
        
        # 删除重叠的原子
        if atoms_to_merge:
            print(f"[DEBUG] 删除x坐标重叠原子: {atoms_to_merge}")
            self.sync_after_deletion(sorted(set(atoms_to_merge)))

    def _precise_merge_at_reference_line(self, reference_x, reference_y, region_type, neighbor1_pos, neighbor2_pos):
        """
        在基准线附近进行精确位移合并
        
        Args:
            reference_x: 基准线x坐标
            reference_y: 基准线y坐标
            region_type: 'upper' 处理x > reference_x区域（A2），'lower' 处理x < reference_x区域（B2）
            neighbor1_pos: 第一个邻居原子的坐标
            neighbor2_pos: 第二个邻居原子的坐标
        """
        y_tolerance = 0.1 * self.a_cc
        
        # 收集目标区域的所有原子（基于图中现存的节点）
        target_atoms = []
        for node in self.neighbor_graph.nodes():
            if node < self.graphene_structure.shape[0]:
                atom_x = self.graphene_structure[node, 0]
                atom_y = self.graphene_structure[node, 1]
                if region_type == 'upper' and atom_x > reference_x:
                    # A2: 处理x > neighbor_x的区域
                    target_atoms.append(node)
                elif region_type == 'lower' and atom_x < reference_x:
                    # B2: 处理x < neighbor_x的区域
                    target_atoms.append(node)
        
        print(f"[DEBUG] 在{region_type}区域找到 {len(target_atoms)} 个原子")
        
        if not target_atoms:
            print(f"[DEBUG] {region_type}区域没有原子，跳过处理")
            return
        
        if region_type == 'upper':
            # A2: 邻居原子所在的两个水平行，将这两行移动到它们的中点位置
            neighbor1_y = neighbor1_pos[1]
            neighbor2_y = neighbor2_pos[1]
            
            # 找到两个邻居原子所在的水平行
            row1_atoms = []
            row2_atoms = []
            for node in target_atoms:
                atom_y = self.graphene_structure[node, 1]
                if abs(atom_y - neighbor1_y) < y_tolerance:
                    row1_atoms.append(node)
                elif abs(atom_y - neighbor2_y) < y_tolerance:
                    row2_atoms.append(node)
            
            print(f"[DEBUG] A2区域邻居1行(y={neighbor1_y:.3f})的原子: {row1_atoms}")
            print(f"[DEBUG] A2区域邻居2行(y={neighbor2_y:.3f})的原子: {row2_atoms}")
            
            if row1_atoms and row2_atoms:
                # 计算中点并移动原子
                midpoint_y = (neighbor1_y + neighbor2_y) / 2.0
                print(f"[DEBUG] 将两行原子移动到中点 y={midpoint_y:.3f}")
                
                for atom in row1_atoms + row2_atoms:
                    self.graphene_structure[atom, 1] = midpoint_y
                
                # 合并x坐标重叠的原子对
                self._merge_overlapping_atoms_by_x(row1_atoms, row2_atoms)
        else:
            # B2: x < reference_x区域
            # 删除x < reference_x且y ≈ reference_y基准线上的原子
            baseline_atoms = []
            remaining_atoms = []
            
            for atom in target_atoms:
                atom_x = self.graphene_structure[atom, 0]
                atom_y = self.graphene_structure[atom, 1]
                if atom_x < reference_x and abs(atom_y - reference_y) < y_tolerance:
                    baseline_atoms.append(atom)
                else:
                    remaining_atoms.append(atom)
            
            if baseline_atoms:
                print(f"[DEBUG] B2删除x<{reference_x:.3f}且y≈{reference_y:.3f}基准线上的 {len(baseline_atoms)} 个原子: {baseline_atoms}")
                self.sync_after_deletion(sorted(baseline_atoms))
            
            # 重新收集剩余原子
            remaining_target_atoms = []
            for node in self.neighbor_graph.nodes():
                if node < self.graphene_structure.shape[0]:
                    atom_x = self.graphene_structure[node, 0]
                    if atom_x < reference_x:
                        remaining_target_atoms.append(node)
            
            # 邻居原子所在的两个水平行进行中点合并
            neighbor1_y = neighbor1_pos[1]
            neighbor2_y = neighbor2_pos[1]
            
            row1_atoms = []
            row2_atoms = []
            for node in remaining_target_atoms:
                atom_y = self.graphene_structure[node, 1]
                if abs(atom_y - neighbor1_y) < y_tolerance:
                    row1_atoms.append(node)
                elif abs(atom_y - neighbor2_y) < y_tolerance:
                    row2_atoms.append(node)
            
            print(f"[DEBUG] B2区域邻居1行(y={neighbor1_y:.3f})的原子: {row1_atoms}")
            print(f"[DEBUG] B2区域邻居2行(y={neighbor2_y:.3f})的原子: {row2_atoms}")
            
            if row1_atoms and row2_atoms:
                # 计算中点并移动原子
                midpoint_y = (neighbor1_y + neighbor2_y) / 2.0
                print(f"[DEBUG] 将两行原子移动到中点 y={midpoint_y:.3f}")
                
                for atom in row1_atoms + row2_atoms:
                    self.graphene_structure[atom, 1] = midpoint_y
                
                # 合并x坐标重叠的原子对
                self._merge_overlapping_atoms_by_x(row1_atoms, row2_atoms)

    def introduce_single_5_7_defect(self, current_centers):
        """
        引入单个 5-7 缺陷的新算法实现
        
        算法总体流程：
        1. 初始准备阶段：删除缺陷中心原子和配对邻居原子
        2. 根据x坐标关系选择处理策略（情况A或B）
        3. 记录缺陷中心原子的其他两个邻居原子
        4. 执行对应的A1/A2或B1/B2步骤
        
        Args:
            current_centers: List of center indices to process for this defect type
        """
        if not current_centers:
            print("No centers provided for single 5-7 defects.")
            return

        for center in current_centers:
            print(f"\n[DEBUG] ==== 开始处理5-7单缺陷中心 {center} ====")
            
            if center not in self.neighbor_graph:
                print(f"Center {center} not in graph, skipping.")
                continue

            neighbors = list(self.neighbor_graph.neighbors(center))
            if len(neighbors) != 3:
                print(f"Error: Invalid neighbors for center {center}. Expected 3, got {len(neighbors)}.")
                continue

            # 找到同y坐标的配对邻居
            center_x = self.graphene_structure[center, 0]
            center_y = self.graphene_structure[center, 1]
            
            same_y_neighbors = []
            for n in neighbors:
                if abs(self.graphene_structure[n, 1] - center_y) < 0.1 * self.a_cc:
                    same_y_neighbors.append(n)
            
            if len(same_y_neighbors) != 1:
                print(f"Error: Could not find exactly one neighbor with same y-coordinate for center {center}.")
                continue
                
            paired_neighbor = same_y_neighbors[0]
            neighbor_x = self.graphene_structure[paired_neighbor, 0]
            neighbor_y = self.graphene_structure[paired_neighbor, 1]
            
            print(f"[DEBUG] center=({center_x:.3f}, {center_y:.3f}), neighbor=({neighbor_x:.3f}, {neighbor_y:.3f})")
            print(f"[DEBUG] center索引={center}, paired_neighbor索引={paired_neighbor}")
            
            # 记录其他两个邻居原子及其坐标（在删除前保存）
            other_neighbors = [n for n in neighbors if n != paired_neighbor]
            if len(other_neighbors) != 2:
                print(f"Error: Expected 2 other neighbors for center {center}, got {len(other_neighbors)}.")
                continue
            
            neighbor1, neighbor2 = other_neighbors
            neighbor1_pos = self.graphene_structure[neighbor1, :2].copy()
            neighbor2_pos = self.graphene_structure[neighbor2, :2].copy()
            print(f"[DEBUG] 其他邻居原始索引: neighbor1={neighbor1}, neighbor2={neighbor2}")
            print(f"[DEBUG] 邻居坐标: neighbor1_pos={neighbor1_pos}, neighbor2_pos={neighbor2_pos}")
            
            # 步骤1: 初始准备阶段 - 删除缺陷中心原子和配对邻居原子
            print(f"[DEBUG] 准备删除中心原子 {center} 和配对邻居 {paired_neighbor}")
            
            # 重要修复：根据删除顺序正确计算新索引
            atoms_to_remove = sorted([center, paired_neighbor])  # 确保按索引顺序删除
            print(f"[DEBUG] 按顺序删除: {atoms_to_remove}")
            
            # 在删除前，根据坐标查找邻居原子（更可靠的方法）
            # 删除后通过坐标重新定位邻居原子
            
            # 使用sync_after_deletion删除原子并同步所有结构
            self.sync_after_deletion(atoms_to_remove)
            
            # 删除后，通过坐标重新查找邻居原子的新索引
            neighbor1_idx_adjusted = self._find_atom_by_position(neighbor1_pos, tolerance=0.01)
            neighbor2_idx_adjusted = self._find_atom_by_position(neighbor2_pos, tolerance=0.01)
            
            print(f"[DEBUG] 通过坐标查找后的邻居索引: neighbor1={neighbor1_idx_adjusted}, neighbor2={neighbor2_idx_adjusted}")
            
            if neighbor1_idx_adjusted is None or neighbor2_idx_adjusted is None:
                print(f"[ERROR] 无法通过坐标找到邻居原子的新索引")
                print(f"[ERROR] 寻找坐标: neighbor1_pos={neighbor1_pos}, neighbor2_pos={neighbor2_pos}")
                continue
            
            # 步骤2: 根据x坐标关系选择处理策略
            displacement = 0.25 * self.a_cc  # 位移量改为0.25 * a_cc
            
            if center_x < neighbor_x:
                print(f"[DEBUG] 情况A: center_x < neighbor_x")
                case_type = 'A'
                
                # A1: 处理y坐标相近的原子（包含连接邻居原子的步骤）
                print(f"[DEBUG] 执行步骤A1: _process_y_similar_atoms")
                column_x = self._process_y_similar_atoms(center_x, center_y, neighbor_x, displacement, case_type, neighbor1_pos, neighbor2_pos, neighbor1_idx_adjusted, neighbor2_idx_adjusted)
                
                # A2: 精确位移合并x > neighbor_x的区域
                print(f"[DEBUG] 执行步骤A2: _precise_merge_at_reference_line (upper)")
                # 传递原始的center_y作为合并基准线
                self._precise_merge_at_reference_line(neighbor_x, center_y, 'upper', neighbor1_pos, neighbor2_pos)
                
                # A3: 应用区域性垂直位移
                print(f"[DEBUG] 执行步骤A3: _apply_regional_vertical_displacement")
                self._apply_regional_vertical_displacement(center_x, center_y, column_x, case_type)
                
            else:
                print(f"[DEBUG] 情况B: center_x > neighbor_x")
                case_type = 'B'
                
                # B1: 处理y坐标相近的原子（包含连接邻居原子的步骤）
                print(f"[DEBUG] 执行步骤B1: _process_y_similar_atoms")
                column_x = self._process_y_similar_atoms(center_x, center_y, neighbor_x, displacement, case_type, neighbor1_pos, neighbor2_pos, neighbor1_idx_adjusted, neighbor2_idx_adjusted)
                
                # B2: 精确位移合并下半部分区域
                print(f"[DEBUG] 执行步骤B2: _precise_merge_at_reference_line (lower)")
                # 传递原始的center_y作为合并基准线
                self._precise_merge_at_reference_line(neighbor_x, center_y, 'lower', neighbor1_pos, neighbor2_pos)
                
                # B3: 应用区域性垂直位移
                print(f"[DEBUG] 执行步骤B3: _apply_regional_vertical_displacement")
                self._apply_regional_vertical_displacement(center_x, center_y, column_x, case_type)
            
            print(f"[DEBUG] 完成5-7单缺陷处理: center {center}")
            
            # 可视化当前结果
            self.visualize_graph(title=f"After 5_7_single defect at center {center}")
        
        print(f"[DEBUG] 所有5-7单缺陷处理完成")

    def get_active_defect_types(self):
        """
        Returns the list of active defect types.
        
        Returns:
            list: List of active defect type names
        """
        return self.active_defect_types

    def get_defect_center_positions(self):
        """
        Returns defect center positions in physical coordinates.
        """
        if self.defect_center_positions:
            return np.asarray(self.defect_center_positions)
        if self.bd.get("centers"):
            return np.asarray([self.graphene_structure[idx, :3] for idx in self.bd["centers"]])
        return np.zeros((0, 3))

    def get_defect_distribution(self):
        """
        Returns the defect distribution before any atom deletions.
        """
        if self.initial_defect_distribution:
            return dict(self.initial_defect_distribution)
        return {
            defect_type: self.bd["types"].count(defect_type)
            for defect_type in self.get_active_defect_types()
        }

    def get_active_defect_probabilities(self):
        """
        Returns the list of active defect probabilities.
        
        Returns:
            list: List of probabilities corresponding to active defect types
        """
        return self.active_defect_probabilities
    
