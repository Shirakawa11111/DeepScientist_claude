import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from scipy.spatial import Voronoi, cKDTree
from shapely.geometry import Polygon, MultiPoint

from utils.utils import alpha_shape


class LargeScaleVoronoiGenerator:
    """
    功能：
      • 放大点集 → 生成 Voronoi → 与边界多边形裁剪
      • 导出 {atom_idx: shapely Polygon}
    """

    def __init__(self, all_points, scale_factor: float = 100.0):
        pts = np.asarray(all_points)
        if pts.shape[1] > 2:
            pts = pts[:, :2]
        self.scale_factor = float(scale_factor)
        self.all_points = pts * self.scale_factor  # 放大后坐标
        self.bounding_polygon = None
        self.regions = None  # list[list[int]]   – 裁剪后区域顶点索引
        self.vertices = None  # ndarray (M,2)      – 裁剪后顶点坐标
        self.region_point_indices = None  # list[int] – 每个 region 对应的原始点索引

    # ---------- 边界多边形 ----------
    def create_bounding_polygon(self, margin=0.0, *, method="convex_hull", alpha=None):
        """
        method: 'rectangle' | 'convex_hull' | 'alpha_shape'
        margin: 额外缓冲 (与放大后坐标同量纲)
        """
        if method == "rectangle":
            xs, ys = self.all_points[:, 0], self.all_points[:, 1]
            xmin, xmax = xs.min() - margin, xs.max() + margin
            ymin, ymax = ys.min() - margin, ys.max() + margin
            self.bounding_polygon = Polygon(
                [(xmin, ymin), (xmin, ymax), (xmax, ymax), (xmax, ymin)]
            )
        elif method == "convex_hull":
            hull = MultiPoint([tuple(p) for p in self.all_points]).convex_hull
            self.bounding_polygon = hull.buffer(margin) if margin else hull
        elif method == "alpha_shape":
            if alpha is None:
                raise ValueError("alpha_shape 需要 alpha 参数")
            self.bounding_polygon = alpha_shape(self.all_points, alpha).buffer(margin)
        else:
            raise ValueError(
                "method must be 'rectangle' | 'convex_hull' | 'alpha_shape'"
            )

    # ---------- 无限 Voronoi → 有限 ----------
    @staticmethod
    def _finite_polygons_2d(vor, radius=None):
        """
        将无限 Voronoi 转换为有限多边形。（StackOverflow #20678647）
        返回: (new_regions, new_vertices)
        """
        if vor.points.shape[1] != 2:
            raise ValueError("仅支持 2D Voronoi")

        new_regions, new_vertices = [], vor.vertices.tolist()
        center = vor.points.mean(axis=0)
        if radius is None:
            radius = vor.points.ptp().max() * 2

        all_ridges = {}
        for (p1, p2), (v1, v2) in zip(vor.ridge_points, vor.ridge_vertices):
            all_ridges.setdefault(p1, []).append((p2, v1, v2))
            all_ridges.setdefault(p2, []).append((p1, v1, v2))

        for p1, region_idx in enumerate(vor.point_region):
            vertices = vor.regions[region_idx]
            if -1 not in vertices:
                new_regions.append(vertices)
                continue

            ridges = all_ridges[p1]
            region = [v for v in vertices if v >= 0]

            for p2, v1, v2 in ridges:
                if v2 < 0:
                    v1, v2 = v2, v1
                if v1 >= 0:
                    continue
                t = vor.points[p2] - vor.points[p1]
                n = np.array([-t[1], t[0]]) / np.linalg.norm(t)
                midpoint = vor.points[[p1, p2]].mean(axis=0)
                direction = np.sign(np.dot(midpoint - center, n)) * n
                far = vor.vertices[v2] + direction * radius
                region.append(len(new_vertices))
                new_vertices.append(far.tolist())
            new_regions.append(region)
        return new_regions, np.asarray(new_vertices)

    # ---------- 生成 & 裁剪 ----------
    def create_clipped_voronoi_with_bounding_polygon(self, *, finite_radius=None):
        if self.bounding_polygon is None:
            raise RuntimeError("请先调用 create_bounding_polygon()")

        vor = Voronoi(self.all_points, qhull_options="Qbb Qc Qz")
        regions, vertices = self._finite_polygons_2d(vor, radius=finite_radius)

        new_regions, new_vertices, vmap = [], [], {}
        point_indices = []
        bp_fixed = self.bounding_polygon.buffer(0)

        for point_idx, region in enumerate(regions):
            poly = Polygon([vertices[i] for i in region]).buffer(0)
            inter = poly.intersection(bp_fixed)
            if inter.is_empty:
                continue

            if inter.geom_type == "MultiPolygon":
                sub = max(inter.geoms, key=lambda g: g.area)
            else:
                sub = inter

            coords, reg = list(sub.exterior.coords), []
            for c in coords:
                if c not in vmap:
                    vmap[c] = len(new_vertices)
                    new_vertices.append(c)
                reg.append(vmap[c])
            new_regions.append(reg)
            point_indices.append(point_idx)

        self.regions = new_regions
        self.vertices = np.asarray(new_vertices)
        self.region_point_indices = point_indices

    # ---------- 导出 ----------
    def export_cell_polygons(self, *, normalize=True):
        """
        返回 {idx: shapely Polygon}，idx 与 self.all_points 顺序对应
        normalize=True 时把坐标除以 scale_factor 以回到原尺度
        """
        if self.regions is None or self.vertices is None or self.region_point_indices is None:
            raise RuntimeError(
                "请先生成 Voronoi：create_clipped_voronoi_with_bounding_polygon()"
            )

        sf = self.scale_factor if normalize else 1.0
        polys = {}
        for reg_idx, reg in enumerate(self.regions):
            point_idx = self.region_point_indices[reg_idx]
            p = Polygon(self.vertices[reg])
            polys[point_idx] = Polygon(np.asarray(p.exterior.coords) / sf).buffer(0)
        return polys

    def visualize_clipped(
        self,
        figsize=(40, 30),
        save_path=None,
        line_width: float = 3.0,
        line_alpha: float = 0.95,
        defect_points=None,
        defect_color: str = "red",
        defect_radius: float | None = None,
        defect_linewidth: float = 2.5,
        highlight_defect_edges: bool = True,
        show_defect_markers: bool = False,
    ):
        """
        可视化裁剪后的 Voronoi 图，包括原子点和边界多边形。
        """
        if self.regions is None or self.vertices is None:
            print("请先运行 create_clipped_voronoi_with_bounding_polygon()。")
            return

        fig, ax = plt.subplots(figsize=figsize)
        defect_indices = set()
        if defect_points is not None:
            defect_points = np.asarray(defect_points)
            if defect_points.ndim == 1:
                defect_points = defect_points.reshape(1, -1)
            if defect_points.size:
                defect_points = defect_points[:, :2] * self.scale_factor
                tree = cKDTree(self.all_points)
                _, idxs = tree.query(defect_points, k=1)
                defect_indices = set(np.atleast_1d(idxs).tolist())

        for region_idx, region in enumerate(self.regions):
            polygon = self.vertices[region]
            edgecolor = "blue"
            lw = line_width
            if highlight_defect_edges and self.region_point_indices is not None:
                point_idx = self.region_point_indices[region_idx]
                if point_idx in defect_indices:
                    edgecolor = defect_color
                    lw = defect_linewidth
            ax.fill(
                *zip(*polygon),
                edgecolor=edgecolor,
                linewidth=lw,
                alpha=line_alpha,
                facecolor="none",
            )
        ax.scatter(
            self.all_points[:, 0],
            self.all_points[:, 1],
            color="red",
            s=5,
            label="Atoms",
        )
        if show_defect_markers and defect_points is not None:
            defect_points = np.asarray(defect_points)
            if defect_points.ndim == 1:
                defect_points = defect_points.reshape(1, -1)
            if defect_points.size:
                defect_points = defect_points[:, :2] * self.scale_factor
                if defect_radius is None:
                    if self.all_points.shape[0] >= 2:
                        tree = cKDTree(self.all_points)
                        dists, _ = tree.query(self.all_points, k=2)
                        d_nn = float(np.median(dists[:, 1]))
                        defect_radius = 2.0 * d_nn
                    else:
                        defect_radius = 1.0
                for x, y in defect_points:
                    ax.add_patch(
                        Circle(
                            (float(x), float(y)),
                            radius=defect_radius,
                            fill=False,
                            edgecolor=defect_color,
                            linewidth=defect_linewidth,
                            alpha=0.9,
                        )
                    )
                ax.scatter(
                    defect_points[:, 0],
                    defect_points[:, 1],
                    color=defect_color,
                    s=30,
                    label="Defects",
                    zorder=5,
                )
        if self.bounding_polygon is not None:
            bx, by = self.bounding_polygon.exterior.xy
            ax.plot(bx, by, color="green", linewidth=2, label="Bounding Polygon")
        ax.set_aspect("equal")
        ax.set_title("Clipped Voronoi Diagram")
        plt.legend()
        if save_path:
            plt.savefig(save_path, bbox_inches="tight", dpi=300)
        else:
            plt.show()
