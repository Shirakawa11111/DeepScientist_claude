#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

import damask
import matplotlib
import matplotlib.cm as cm
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np

from damask_template_helpers import (
    DIRECTION_LABELS,
    DIRECTION_VECTORS,
    add_ipf_triangle_reference,
    apply_plot_style,
    compute_gnd_rho,
    compute_grod,
    discover_case_files,
    enhance_ipf_rgb,
    extract_slice,
    increment_token,
    infer_lattice,
    load_yaml,
    normalize_increment_name,
    slice_info,
    specimen_size_text,
    write_csv,
)

matplotlib.use("Agg")

HTML_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>__TITLE__</title>
  <style>
    :root { --bg:#0d1016; --panel:#141922; --line:#263042; --text:#edf3fb; --muted:#9eb0ca; }
    * { box-sizing:border-box; }
    body { margin:0; background:radial-gradient(circle at top,#1a2334 0%,var(--bg) 56%); color:var(--text); font-family:Arial,sans-serif; }
    .wrap { max-width:1500px; margin:0 auto; padding:24px; }
    h1 { margin:0 0 8px; font-size:28px; }
    .subtitle { margin:0 0 20px; color:var(--muted); font-size:14px; }
    .layout { display:grid; grid-template-columns:320px 1fr 260px; gap:20px; align-items:start; }
    .panel,.legend { background:rgba(20,25,34,0.94); border:1px solid var(--line); border-radius:18px; padding:18px; }
    .panel label { display:block; margin:0 0 8px; font-size:13px; color:var(--muted); }
    .panel input[type="range"] { width:100%; margin-bottom:16px; }
    .group-title { display:block; margin:0 0 10px; font-size:13px; color:var(--muted); }
    .dataset-list { display:grid; gap:8px; margin-bottom:16px; }
    .dataset-btn { width:100%; text-align:left; border:1px solid var(--line); background:#0d1220; color:var(--text); border-radius:10px; padding:10px 12px; font-size:14px; cursor:pointer; }
    .dataset-btn.active { border-color:#2b88ff; box-shadow:0 0 0 1px #2b88ff inset; background:#111a2c; }
    .meta { border-top:1px solid var(--line); padding-top:14px; font-size:13px; line-height:1.55; color:var(--muted); }
    .stage-wrap { background:rgba(255,255,255,0.02); border:1px solid var(--line); border-radius:24px; padding:12px; min-height:780px; display:flex; align-items:center; justify-content:center; overflow:hidden; }
    .stage { width:900px; height:780px; perspective:1800px; display:flex; align-items:center; justify-content:center; }
    .cube { position:relative; transform-style:preserve-3d; }
    .face { position:absolute; image-rendering:pixelated; image-rendering:crisp-edges; backface-visibility:visible; box-shadow:0 0 0 1px rgba(255,255,255,0.08); }
    .legend img { width:100%; height:auto; display:block; border-radius:12px; background:#d9d9d9; }
    .legend .caption { margin-top:10px; font-size:13px; line-height:1.5; color:var(--muted); }
    .status { margin-top:12px; display:flex; gap:10px; flex-wrap:wrap; color:var(--muted); font-size:13px; }
    .pill { border:1px solid var(--line); border-radius:999px; padding:6px 12px; background:#0d1220; }
    @media (max-width:1200px) { .layout { grid-template-columns:1fr; } .stage { width:100%; height:620px; } }
  </style>
</head>
<body>
  <div class="wrap">
    <h1>__TITLE__</h1>
    <p class="subtitle">__SUBTITLE__</p>
    <div class="layout">
      <div class="panel">
        <div class="group-title">Dataset</div>
        <div id="datasetList" class="dataset-list"></div>
        <label for="rotX">Rotate X</label>
        <input id="rotX" type="range" min="-85" max="85" step="1" value="18">
        <label for="rotY">Rotate Y</label>
        <input id="rotY" type="range" min="-180" max="180" step="1" value="-34">
        <div class="meta">
          <div><strong>Specimen:</strong> __SPECIMEN__</div>
          <div><strong>Load axis:</strong> __LOAD_AXIS__</div>
          <div><strong>Rule:</strong> strict raw-cell faces, no interpolation.</div>
          <div><strong>Use:</strong> quantitative checking from 2D raw-cell maps; this viewer for angular inspection.</div>
        </div>
      </div>
      <div class="stage-wrap">
        <div class="stage"><div id="cube" class="cube">
          <img id="front" class="face" alt="front face"><img id="back" class="face" alt="back face"><img id="left" class="face" alt="left face"><img id="right" class="face" alt="right face"><img id="top" class="face" alt="top face"><img id="bottom" class="face" alt="bottom face">
        </div></div>
      </div>
      <div class="legend">
        <img id="legendImage" alt="legend">
        <div class="caption" id="legendCaption"></div>
        <div class="status"><div class="pill" id="datasetTag"></div><div class="pill" id="angleTag"></div></div>
      </div>
    </div>
  </div>
  <script>
    const bundle = __BUNDLE__;
    const labels = __LABELS__;
    const cubeGeom = __GEOM__;
    const datasetList = document.getElementById('datasetList');
    const rotX = document.getElementById('rotX');
    const rotY = document.getElementById('rotY');
    const cube = document.getElementById('cube');
    const faceIds = ['front','back','left','right','top','bottom'];
    const legendImage = document.getElementById('legendImage');
    const legendCaption = document.getElementById('legendCaption');
    const datasetTag = document.getElementById('datasetTag');
    const angleTag = document.getElementById('angleTag');
    let currentKey = null;
    function layoutCube() {
      const w = cubeGeom.widthPx, h = cubeGeom.heightPx, d = cubeGeom.depthPx;
      cube.style.width = w + 'px'; cube.style.height = h + 'px'; cube.style.transform = 'rotateX(' + rotX.value + 'deg) rotateY(' + rotY.value + 'deg)';
      const front = document.getElementById('front'); front.style.width = w + 'px'; front.style.height = h + 'px'; front.style.transform = 'translateZ(' + (d/2) + 'px)';
      const back = document.getElementById('back'); back.style.width = w + 'px'; back.style.height = h + 'px'; back.style.transform = 'rotateY(180deg) translateZ(' + (d/2) + 'px)';
      const left = document.getElementById('left'); left.style.width = d + 'px'; left.style.height = h + 'px'; left.style.left = ((w-d)/2) + 'px'; left.style.transform = 'rotateY(-90deg) translateZ(' + (w/2) + 'px)';
      const right = document.getElementById('right'); right.style.width = d + 'px'; right.style.height = h + 'px'; right.style.left = ((w-d)/2) + 'px'; right.style.transform = 'rotateY(90deg) translateZ(' + (w/2) + 'px)';
      const top = document.getElementById('top'); top.style.width = w + 'px'; top.style.height = d + 'px'; top.style.top = ((h-d)/2) + 'px'; top.style.transform = 'rotateX(90deg) translateZ(' + (h/2) + 'px)';
      const bottom = document.getElementById('bottom'); bottom.style.width = w + 'px'; bottom.style.height = d + 'px'; bottom.style.top = ((h-d)/2) + 'px'; bottom.style.transform = 'rotateX(-90deg) translateZ(' + (h/2) + 'px)';
      angleTag.textContent = 'X ' + rotX.value + '°, Y ' + rotY.value + '°';
    }
    function setDataset(key) {
      currentKey = key;
      const data = bundle[key];
      const stamp = 'v=' + encodeURIComponent(key);
      faceIds.forEach((id) => { document.getElementById(id).src = data.faces[id] + '?' + stamp + '-' + id; });
      legendImage.src = data.legend.file + '?' + stamp + '-legend'; legendCaption.textContent = data.legend.caption;
      datasetTag.textContent = labels[key] || key;
      document.querySelectorAll('.dataset-btn').forEach((btn) => { btn.classList.toggle('active', btn.dataset.key === key); });
    }
    Object.keys(bundle).forEach((key) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'dataset-btn';
      btn.dataset.key = key;
      btn.textContent = labels[key] || key;
      btn.addEventListener('click', () => setDataset(key));
      datasetList.appendChild(btn);
    });
    rotX.addEventListener('input', layoutCube);
    rotY.addEventListener('input', layoutCube);
    layoutCube();
    setDataset(Object.keys(bundle)[0]);
  </script>
</body>
</html>
"""


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Render strict raw-cell 2D/3D/IPF/GROD/GND/hysteresis bundle")
    p.add_argument("--case-dir", required=True)
    p.add_argument("--dpi", type=int, default=320)
    return p.parse_args()


def save_scalar_map(values_2d, out_path: Path, extent, meta: str, title: str, value_label: str, axis_labels: tuple[str, str], font_family: str, dpi: int) -> None:
    apply_plot_style(font_family)
    finite = np.isfinite(values_2d)
    vmax = float(np.nanmax(values_2d)) if np.any(finite) else 1.0
    if vmax <= 0.0:
        vmax = 1.0
    fig = plt.figure(figsize=(9.2, 7.2), dpi=dpi)
    ax = fig.add_subplot(111)
    im = ax.imshow(values_2d, origin="lower", extent=extent, interpolation="nearest", cmap="turbo", aspect="equal", vmin=0.0, vmax=vmax)
    ax.set_title(title, fontsize=12, pad=10)
    ax.set_xlabel(axis_labels[0])
    ax.set_ylabel(axis_labels[1])
    ax.text(0.01, 0.99, meta, transform=ax.transAxes, ha="left", va="top", fontsize=9, bbox={"facecolor": "white", "edgecolor": "0.7", "alpha": 0.92, "pad": 3.5})
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.02)
    cbar.set_label(value_label, fontsize=10)
    fig.savefig(out_path, bbox_inches="tight", pad_inches=0.06, facecolor="white")
    plt.close(fig)


def save_ipf_map(rgb_2d, out_path: Path, extent, meta: str, title: str, direction_key: str, axis_labels: tuple[str, str], font_family: str, dpi: int) -> None:
    apply_plot_style(font_family)
    fig = plt.figure(figsize=(11.0, 7.2), dpi=dpi)
    grid = fig.add_gridspec(1, 2, width_ratios=[4.6, 1.8], wspace=0.05)
    ax = fig.add_subplot(grid[0, 0])
    tri_ax = fig.add_subplot(grid[0, 1])
    ax.imshow(rgb_2d, origin="lower", extent=extent, interpolation="nearest", aspect="equal")
    ax.set_title(title, fontsize=12, pad=10)
    ax.set_xlabel(axis_labels[0])
    ax.set_ylabel(axis_labels[1])
    ax.text(0.01, 0.99, meta, transform=ax.transAxes, ha="left", va="top", fontsize=9, bbox={"facecolor": "white", "edgecolor": "0.7", "alpha": 0.92, "pad": 3.5})
    add_ipf_triangle_reference(tri_ax, direction_key)
    fig.savefig(out_path, bbox_inches="tight", pad_inches=0.06, facecolor="white")
    plt.close(fig)


def rgba_to_png(path: Path, rgba: np.ndarray) -> None:
    plt.imsave(path, np.clip(rgba, 0.0, 1.0))


def rgb_to_png(path: Path, rgb: np.ndarray) -> None:
    plt.imsave(path, np.clip(rgb, 0.0, 1.0))


def scalar_to_rgba(values: np.ndarray, cmap: str = "turbo") -> tuple[np.ndarray, float]:
    finite = np.isfinite(values)
    vmax = float(np.nanmax(values)) if np.any(finite) else 1.0
    if vmax <= 0.0:
        vmax = 1.0
    norm = mcolors.Normalize(vmin=0.0, vmax=vmax, clip=True)
    rgba = cm.get_cmap(cmap)(norm(np.nan_to_num(values, nan=0.0)))
    rgba[..., 3] = np.where(finite, 1.0, 0.0)
    return rgba, vmax


def make_scalar_colorbar(path: Path, label: str, vmax: float) -> None:
    fig = plt.figure(figsize=(1.3, 4.8), dpi=220)
    ax = fig.add_subplot(111)
    norm = mcolors.Normalize(vmin=0.0, vmax=vmax, clip=True)
    sm = cm.ScalarMappable(norm=norm, cmap=cm.get_cmap("turbo"))
    sm.set_array([])
    cbar = fig.colorbar(sm, cax=ax)
    cbar.set_label(label, fontsize=9)
    cbar.ax.tick_params(labelsize=8)
    fig.savefig(path, bbox_inches="tight", pad_inches=0.03, facecolor="white")
    plt.close(fig)


def make_ipf_legend(path: Path, direction_key: str) -> None:
    fig = plt.figure(figsize=(3.2, 3.0), dpi=220)
    ax = fig.add_subplot(111)
    add_ipf_triangle_reference(ax, direction_key)
    fig.savefig(path, bbox_inches="tight", pad_inches=0.03, facecolor="white")
    plt.close(fig)


def rgb_faces(rgb_flat: np.ndarray, cells: tuple[int, int, int]) -> dict[str, np.ndarray]:
    nx, ny, nz = cells
    rgb_zyx = rgb_flat.reshape(nz, ny, nx, 3)
    return {"front": rgb_zyx[:, -1, :, :], "back": rgb_zyx[:, 0, ::-1, :], "left": rgb_zyx[:, :, 0, :], "right": rgb_zyx[:, ::-1, -1, :], "top": rgb_zyx[-1, :, :, :], "bottom": rgb_zyx[0, ::-1, :, :]}


def scalar_faces(values_flat: np.ndarray, cells: tuple[int, int, int]) -> dict[str, np.ndarray]:
    nx, ny, nz = cells
    values_zyx = values_flat.reshape(nz, ny, nx)
    return {"front": values_zyx[:, -1, :], "back": values_zyx[:, 0, ::-1], "left": values_zyx[:, :, 0], "right": values_zyx[:, ::-1, -1], "top": values_zyx[-1, :, :], "bottom": values_zyx[0, ::-1, :]}


def write_face_set(face_dir: Path, faces: dict[str, np.ndarray], rgb: bool) -> dict[str, str]:
    out = {}
    for key, arr in faces.items():
        file = face_dir / f"{key}.png"
        if rgb:
            rgb_to_png(file, arr)
        else:
            rgba_to_png(file, arr)
        out[key] = str(file.name)
    return out


def build_hysteresis(result: damask.Result, out_dir: Path, component: tuple[int, int], strain_source: str, stress_source: str, strain_measure: str, stress_unit: str, font_family: str, dpi: int) -> None:
    rows = []
    for inc in result.increments:
        F = np.asarray(result.view(increments=inc).get(output=strain_source), dtype=float)
        P = np.asarray(result.view(increments=inc).get(output=stress_source), dtype=float)
        exx = float(np.nanmean(F[:, component[0], component[1]]))
        sxx = float(np.nanmean(P[:, component[0], component[1]]))
        strain = exx - 1.0 if strain_measure == "engineering" else exx
        stress = sxx / 1.0e6 if stress_unit.lower() == "mpa" else sxx
        rows.append([inc, increment_token(inc), strain, stress])

    write_csv(out_dir / "hysteresis.csv", rows, ["increment", "increment_token", "strain", f"stress_{stress_unit}"])

    apply_plot_style(font_family)
    fig = plt.figure(figsize=(7.2, 5.8), dpi=dpi)
    ax = fig.add_subplot(111)
    x = [r[2] for r in rows]
    y = [r[3] for r in rows]
    ax.plot(x, y, color="#8b1e1e", linewidth=1.8)
    ax.set_xlabel("Strain")
    ax.set_ylabel(f"Stress ({stress_unit})")
    ax.set_title("Hysteresis Curve", fontsize=12)
    ax.grid(True, color="0.85", linewidth=0.6)
    fig.savefig(out_dir / "hysteresis.png", bbox_inches="tight", pad_inches=0.06, facecolor="white")
    plt.close(fig)


def main() -> None:
    args = parse_args()
    case_dir = Path(args.case_dir).resolve()
    files = discover_case_files(case_dir)
    config = load_yaml(files["config"]) if files["config"].exists() else {}
    manifest = json.loads(files["manifest"].read_text(encoding="utf-8")) if files["manifest"].exists() else {}

    post = config.get("postprocess", {})
    result = damask.Result(str(files["hdf5"]))
    size_values = config.get("geometry", {}).get("size_um", [])
    if size_values:
        size_um = tuple(float(v) for v in size_values)
    else:
        # Result.size follows the geometry size units already stored in the file.
        size_um = tuple(float(v) for v in result.size)
    font_family = post.get("font_family", "Arial")
    loading_direction = post.get("loading_direction_label", manifest.get("loading_direction_label", "[111]"))
    slice_axis = post.get("slice_axis", manifest.get("slice_axis", "y"))
    slice_meta = slice_info(slice_axis)
    axis_labels = (slice_meta["xlabel"], slice_meta["ylabel"])
    hyst_cfg = post.get("hysteresis", {})
    component = tuple(int(v) for v in hyst_cfg.get("component", [0, 0]))

    cells = tuple(int(v) for v in result.cells)
    nx, ny, nz = cells
    lattice = infer_lattice(files["material"])
    initial_increment = normalize_increment_name(result, "0") if "increment_0" in result.increments else result.increments[0]
    final_increment = result.increments[-1]
    final_token = increment_token(final_increment)

    out_root = case_dir / f"standard_bundle_{case_dir.name}"
    maps2d = out_root / "RAWCELL2D"
    html3d = out_root / "RAWCELL3D"
    hyst = out_root / "HYSTERESIS"
    maps2d.mkdir(parents=True, exist_ok=True)
    html3d.mkdir(parents=True, exist_ok=True)
    hyst.mkdir(parents=True, exist_ok=True)

    for increment, prefix, label in [(initial_increment, "init", "Initial"), (final_increment, "final", "Final")]:
        quat = result.view(increments=increment).get(output="O")
        orientation = damask.Orientation.from_quaternion(q=quat, lattice=lattice)
        token = increment_token(increment)
        for direction_key in ["rd", "td", "nd"]:
            rgb = enhance_ipf_rgb(orientation.IPF_color(DIRECTION_VECTORS[direction_key]))
            rgb_zyx = rgb.reshape(nz, ny, nx, 3)
            rgb_2d, extent = extract_slice(rgb_zyx, size_um, slice_axis)
            meta = f"Specimen: {specimen_size_text(size_um)}\nLoad axis: {loading_direction}\nCells: {nx} x {ny} x {nz}\nSlice: {slice_meta['name']} mid-plane"
            save_ipf_map(rgb_2d, maps2d / f"IPF2D_{prefix}_{token}_{direction_key.upper()}.png", extent, meta, f"{label} IPF Map", direction_key, axis_labels, font_family, args.dpi)

    grod = compute_grod(result, files["geometry"], files["material"], final_increment)
    grod_zyx = grod.reshape(nz, ny, nx)
    grod_2d, extent = extract_slice(grod_zyx, size_um, slice_axis)
    meta = f"Specimen: {specimen_size_text(size_um)}\nLoad axis: {loading_direction}\nCells: {nx} x {ny} x {nz}\nSlice: {slice_meta['name']} mid-plane"
    save_scalar_map(grod_2d, maps2d / f"GROD2D_final_{final_token}.png", extent, meta, "Final GROD Map", "GROD (deg)", axis_labels, font_family, args.dpi)

    gnd = compute_gnd_rho(result, final_increment, initial_increment)
    gnd_zyx = gnd.reshape(nz, ny, nx)
    gnd_2d, extent = extract_slice(gnd_zyx, size_um, slice_axis)
    save_scalar_map(gnd_2d, maps2d / f"GND2D_final_{final_token}_rho_like.png", extent, meta, "Final GND-like Map", "rho_like (1/m^2)", axis_labels, font_family, args.dpi)

    build_hysteresis(
        result=result,
        out_dir=hyst,
        component=component,
        strain_source=hyst_cfg.get("strain_source", "F"),
        stress_source=hyst_cfg.get("stress_source", "P"),
        strain_measure=hyst_cfg.get("strain_measure", "engineering"),
        stress_unit=hyst_cfg.get("stress_unit", "MPa"),
        font_family=font_family,
        dpi=args.dpi,
    )

    bundle = {}
    labels = {}
    quat_final = result.view(increments=final_increment).get(output="O")
    ori_final = damask.Orientation.from_quaternion(q=quat_final, lattice=lattice)
    for state_name, increment, tag in [("init", initial_increment, "Initial"), ("final", final_increment, "Final")]:
        ori = damask.Orientation.from_quaternion(q=result.view(increments=increment).get(output="O"), lattice=lattice)
        for direction_key in ["rd", "td", "nd"]:
            dataset_key = f"ipf_{direction_key}_{state_name}"
            face_dir = html3d / dataset_key
            face_dir.mkdir(exist_ok=True)
            rgb = enhance_ipf_rgb(ori.IPF_color(DIRECTION_VECTORS[direction_key]))
            faces = write_face_set(face_dir, rgb_faces(rgb, cells), rgb=True)
            make_ipf_legend(face_dir / "legend.png", direction_key)
            bundle[dataset_key] = {"faces": {k: f"{dataset_key}/{v}" for k, v in faces.items()}, "legend": {"file": f"{dataset_key}/legend.png", "caption": f"IPF triangle key for {DIRECTION_LABELS[direction_key]}"}}
            labels[dataset_key] = f"IPF {tag} {direction_key.upper()}"

    for dataset_key, values_flat, legend_label in [("grod_final", grod, "GROD (deg)"), ("gnd_final", gnd, "rho_like (1/m^2)")]:
        face_dir = html3d / dataset_key
        face_dir.mkdir(exist_ok=True)
        scalar_faces_map = scalar_faces(values_flat, cells)
        rgba_faces = {k: scalar_to_rgba(v)[0] for k, v in scalar_faces_map.items()}
        vmax = max(scalar_to_rgba(v)[1] for v in scalar_faces_map.values())
        faces = write_face_set(face_dir, rgba_faces, rgb=False)
        make_scalar_colorbar(face_dir / "legend.png", legend_label, vmax)
        bundle[dataset_key] = {"faces": {k: f"{dataset_key}/{v}" for k, v in faces.items()}, "legend": {"file": f"{dataset_key}/legend.png", "caption": f"Scalar colorbar: {legend_label}"}}
        labels[dataset_key] = dataset_key.replace("_", " ").upper()

    width_px = 720
    height_px = max(120, int(round(width_px * size_um[2] / size_um[0])))
    depth_px = max(8, int(round(width_px * size_um[1] / size_um[0])))
    geom = {"widthPx": width_px, "heightPx": height_px, "depthPx": depth_px}
    html = (
        HTML_TEMPLATE.replace("__TITLE__", "Raw-Cell 3D Viewer")
        .replace("__SUBTITLE__", f"Strict no-interpolation face textures; final increment {final_token}.")
        .replace("__SPECIMEN__", specimen_size_text(size_um))
        .replace("__LOAD_AXIS__", loading_direction)
        .replace("__BUNDLE__", json.dumps(bundle, ensure_ascii=False))
        .replace("__LABELS__", json.dumps(labels, ensure_ascii=False))
        .replace("__GEOM__", json.dumps(geom, ensure_ascii=False))
    )
    (html3d / "viewer.html").write_text(html, encoding="utf-8")

    (out_root / "README.txt").write_text(
        "standard_bundle\n"
        "rule=strict raw-cell rendering, no interpolation\n"
        f"cells={nx} x {ny} x {nz}\n"
        f"specimen_size_um={specimen_size_text(size_um)}\n"
        f"initial_increment={initial_increment}\n"
        f"final_increment={final_increment}\n"
        f"slice_axis={slice_axis}\n"
        f"loading_direction={loading_direction}\n",
        encoding="utf-8",
    )
    print(out_root)


if __name__ == "__main__":
    main()
