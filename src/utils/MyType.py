class UserInput:
    def __init__(
        self,
        lattice_param: float,
        cell_numbers: list[int],
        density_range: list[float],
        defect_probabilities_input: dict[str, float],
        edge_types: list[str],
        output_dir: str = "./output",
    ):
        self.lattice_param = lattice_param
        self.cell_numbers = cell_numbers
        self.density_range = density_range
        self.defect_probabilities_input = defect_probabilities_input
        self.edge_types = edge_types
        self.output_dir = output_dir

    def __str__(self):
        return f"UserInput(lattice_param={self.lattice_param}, cell_numbers={self.cell_numbers}, density_range={self.density_range}, defect_probabilities_input={self.defect_probabilities_input}, edge_types={self.edge_types}, output_dir={self.output_dir})"
