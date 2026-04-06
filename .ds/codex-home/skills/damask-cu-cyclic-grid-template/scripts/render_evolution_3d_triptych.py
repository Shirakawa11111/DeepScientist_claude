#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path

import damask
import matplotlib

matplotlib.use("Agg")
import matplotlib.cm as cm
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from damask_template_helpers import (
    DIRECTION_LABELS,
    DIRECTION_VECTORS,
    apply_plot_style,
    compute_gnd_rho,
    compute_grod,
    discover_case_files,
    enhance_ipf_rgb,
    infer_lattice,
    load_yaml,
    normalize_increment_name,
    specimen_size_text,
)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Render a 3D evolution triptych GIF for IPF/GROD/GND over cycles")
    p.add_argument("--case-dir", required=True)
    p.add_argument("--cycle-stride", type=int, default=10)
    p.add_argument("--dpi", type=int, default=300)
    p.add_argument("--fps", type=int, default=4)
    p.add_argument("--ipf-direction", choices=["rd", "td", "nd"], default="rd")
    p.add_argument("--final-increment")
    p.add_argument("--max-face", type=int, default=300)
    p.add_argument("--fig-width", type=float, default=18.0)
    p.add_argument("--fig-height", type=float, default=6.6)
    p.add_argument("--skip-gif", action="store_true")
    return p.parse_args()


def increment_number(name: str) -> int:
    m = re.search(r"(\d+)$", name)
    if not m:
        raise ValueError(f"Cannot parse increment number from '{name}'")
    return int(m.group(1))


def rgb_faces(rgb_flat: np.ndarray, cells: tuple[int, int, int]) -> dict[str, np.ndarray]:
    nx, ny, nz = cells
    rgb_zyx = rgb_flat.reshape(nz, ny, nx, 3)
    return {
        "front": rgb_zyx[:, -1, :, :],
        "right": rgb_zyx[:, ::-1, -1, :],
        "top": rgb_zyx[-1, :, :, :],
    }


def scalar_faces(values_flat: np.ndarray, cells: tuple[int, int, int]) -> dict[str, np.ndarray]:
    nx, ny, nz = cells
    values_zyx = values_flat.reshape(nz, ny, nx)
    return {
        "front": values_zyx[:, -1, :],
        "right": values_zyx[:, ::-1, -1],
        "top": values_zyx[-1, :, :],
    }


def scalar_to_rgb(values: np.ndarray, vmax: float, cmap_name: str = "turbo") -> np.ndarray:
    vmax = max(float(vmax), 1.0e-12)
    norm = mcolors.Normalize(vmin=0.0, vmax=vmax, clip=True)
    rgba = cm.get_cmap(cmap_name)(norm(np.nan_to_num(values, nan=0.0)))
    return np.asarray(rgba[..., :3], dtype=float)


def downsample_face(face: np.ndarray, max_face: int) -> np.ndarray:
    step0 = max(1, math.ceil(face.shape[0] / max_face))
    step1 = max(1, math.ceil(face.shape[1] / max_face))
    return face[::step0, ::step1, ...]


def plot_cube_panel(
    ax,
    front_rgb: np.ndarray,
    right_rgb: np.ndarray,
    top_rgb: np.ndarray,
    size_um: tuple[float, float, float],
    title: str,
    elev: float = 22.0,
    azim: float = -58.0,
) -> None:
    sx, sy, sz = size_um
    # Keep the slab readable in 3D while staying close to the actual aspect ratio.
    sy_plot = max(sy, 10.0)

    front = np.clip(front_rgb, 0.0, 1.0)
    right = np.clip(right_rgb, 0.0, 1.0)
    top = np.clip(top_rgb, 0.0, 1.0)

    zf = np.linspace(0.0, sz, front.shape[0])
    xf = np.linspace(0.0, sx, front.shape[1])
    Xf, Zf = np.meshgrid(xf, zf)
    Yf = np.full_like(Xf, sy_plot)
    ax.plot_surface(Xf, Yf, Zf, facecolors=front, shade=False, linewidth=0, antialiased=False)

    zr = np.linspace(0.0, sz, right.shape[0])
    yr = np.linspace(0.0, sy_plot, right.shape[1])
    Yr, Zr = np.meshgrid(yr, zr)
    Xr = np.full_like(Yr, sx)
    ax.plot_surface(Xr, Yr, Zr, facecolors=right, shade=False, linewidth=0, antialiased=False)

    yt = np.linspace(0.0, sy_plot, top.shape[0])
    xt = np.linspace(0.0, sx, top.shape[1])
    Xt, Yt = np.meshgrid(xt, yt)
    Zt = np.full_like(Xt, sz)
    ax.plot_surface(Xt, Yt, Zt, facecolors=top, shade=False, linewidth=0, antialiased=False)

    ax.view_init(elev=elev, azim=azim)
    ax.set_proj_type("persp")
    ax.set_box_aspect((sx, sy_plot, sz))
    ax.set_xlim(0.0, sx)
    ax.set_ylim(0.0, sy_plot)
    ax.set_zlim(0.0, sz)
    ax.set_title(title, fontsize=11, pad=4)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_zticks([])
    ax.grid(False)
    ax.set_facecolor("white")
    for axis in [ax.xaxis, ax.yaxis, ax.zaxis]:
        axis.pane.fill = False
        axis.pane.set_edgecolor((1, 1, 1, 0))
        axis.line.set_color((1, 1, 1, 0))


def build_selected_increments(result: damask.Result, cycle_stride: int, final_increment: str) -> list[str]:
    final_num = increment_number(final_increment)
    selected = []
    for inc in result.increments:
        num = increment_number(inc)
        cycle = num // 20
        if num == 0 or cycle % cycle_stride == 0 or num == final_num:
            selected.append(inc)
    out = []
    seen = set()
    for inc in selected:
        if inc not in seen:
            out.append(inc)
            seen.add(inc)
    return out


def gif_from_frames(frame_paths: list[Path], out_path: Path, fps: int) -> None:
    images = [Image.open(p).convert("P", palette=Image.ADAPTIVE) for p in frame_paths]
    if not images:
        raise ValueError("no frames generated")
    duration_ms = max(1, int(round(1000.0 / max(fps, 1))))
    images[0].save(
        out_path,
        save_all=True,
        append_images=images[1:],
        duration=duration_ms,
        loop=0,
        disposal=2,
        optimize=False,
    )


def write_html_player(
    out_root: Path,
    frame_entries: list[dict[str, object]],
    title: str,
) -> None:
    player_dir = out_root / "HTML_PLAYER"
    player_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = player_dir / "manifest.json"
    viewer_path = player_dir / "viewer.html"
    manifest_path.write_text(json.dumps(frame_entries, ensure_ascii=False, indent=2), encoding="utf-8")
    viewer_path.write_text(
        """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>3D Evolution Player</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 0; background: #ffffff; color: #111111; }
    .wrap { max-width: 1900px; margin: 0 auto; padding: 12px 16px 24px; }
    .head { display: flex; justify-content: space-between; gap: 12px; align-items: center; flex-wrap: wrap; }
    h1 { margin: 0; font-size: 22px; }
    .controls { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
    button, input[type=range] { cursor: pointer; }
    button { font-family: Arial, sans-serif; font-size: 14px; padding: 6px 10px; }
    .meta { font-size: 14px; color: #444444; }
    .framebox { margin-top: 12px; text-align: center; }
    img { width: min(98vw, 1800px); height: auto; border: 1px solid #d0d0d0; }
  </style>
</head>
<body>
  <div class="wrap">
    <div class="head">
      <h1>__TITLE__</h1>
      <div class="controls">
        <button id="prev">Prev</button>
        <button id="play">Play</button>
        <button id="next">Next</button>
        <input id="slider" type="range" min="0" max="0" step="1" value="0">
      </div>
    </div>
    <div class="meta" id="meta"></div>
    <div class="framebox">
      <img id="frame" alt="evolution frame">
    </div>
  </div>
  <script>
    async function main() {
      const manifest = await fetch('manifest.json').then(r => r.json());
      const img = document.getElementById('frame');
      const meta = document.getElementById('meta');
      const slider = document.getElementById('slider');
      const btnPrev = document.getElementById('prev');
      const btnNext = document.getElementById('next');
      const btnPlay = document.getElementById('play');
      slider.max = String(Math.max(0, manifest.length - 1));
      let index = 0;
      let timer = null;
      function render(i) {
        index = Math.max(0, Math.min(i, manifest.length - 1));
        const item = manifest[index];
        img.src = '../' + item.path;
        meta.textContent = `Frame ${index + 1}/${manifest.length} | Cycle ${item.cycle} | Increment ${item.increment}`;
        slider.value = String(index);
      }
      function stop() {
        if (timer !== null) {
          window.clearInterval(timer);
          timer = null;
          btnPlay.textContent = 'Play';
        }
      }
      function play() {
        if (timer !== null) {
          stop();
          return;
        }
        btnPlay.textContent = 'Pause';
        timer = window.setInterval(() => {
          if (index >= manifest.length - 1) {
            stop();
            return;
          }
          render(index + 1);
        }, 250);
      }
      btnPrev.addEventListener('click', () => { stop(); render(index - 1); });
      btnNext.addEventListener('click', () => { stop(); render(index + 1); });
      btnPlay.addEventListener('click', play);
      slider.addEventListener('input', () => { stop(); render(Number(slider.value)); });
      render(0);
    }
    main();
  </script>
</body>
</html>
""".replace("__TITLE__", title),
        encoding="utf-8",
    )


def main() -> None:
    args = parse_args()
    case_dir = Path(args.case_dir).resolve()
    files = discover_case_files(case_dir)
    config = load_yaml(files["config"]) if files["config"].exists() else {}
    result = damask.Result(str(files["hdf5"]))
    final_increment = normalize_increment_name(result, args.final_increment) if args.final_increment else result.increments[-1]
    initial_increment = normalize_increment_name(result, "0") if "increment_0" in result.increments else result.increments[0]

    post = config.get("postprocess", {})
    size_values = config.get("geometry", {}).get("size_um", [])
    size_um = tuple(float(v) for v in size_values) if size_values else tuple(float(v) for v in result.size)
    font_family = post.get("font_family", "Arial")
    apply_plot_style(font_family)

    cells = tuple(int(v) for v in result.cells)
    lattice = infer_lattice(files["material"])
    direction_key = args.ipf_direction
    selected_increments = build_selected_increments(result, cycle_stride=max(args.cycle_stride, 1), final_increment=final_increment)

    out_root = case_dir / f"evolution3d_triptych_{direction_key}_stride{args.cycle_stride}_{increment_number(final_increment)}"
    frames_dir = out_root / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    grod_final = compute_grod(result, files["geometry"], files["material"], final_increment)
    grod_vmax = float(np.nanpercentile(grod_final, 99.5))
    gnd_final = compute_gnd_rho(result, final_increment, initial_increment)
    gnd_vmax = float(np.nanpercentile(gnd_final, 99.5))
    grod_vmax = max(grod_vmax, 1.0e-12)
    gnd_vmax = max(gnd_vmax, 1.0e-12)

    frame_paths: list[Path] = []
    frame_entries: list[dict[str, object]] = []
    for index, increment in enumerate(selected_increments):
        token = increment_number(increment)
        cycle = token // 20

        ori = damask.Orientation.from_quaternion(q=result.view(increments=increment).get(output="O"), lattice=lattice)
        ipf_rgb = enhance_ipf_rgb(ori.IPF_color(DIRECTION_VECTORS[direction_key]))
        ipf_faces = rgb_faces(ipf_rgb, cells)

        grod = compute_grod(result, files["geometry"], files["material"], increment)
        grod_faces = rgb_faces(scalar_to_rgb(grod, grod_vmax), cells)

        gnd = compute_gnd_rho(result, increment, initial_increment)
        gnd_faces = rgb_faces(scalar_to_rgb(gnd, gnd_vmax), cells)

        fig = plt.figure(figsize=(args.fig_width, args.fig_height), dpi=args.dpi)
        ax1 = fig.add_subplot(1, 3, 1, projection="3d")
        ax2 = fig.add_subplot(1, 3, 2, projection="3d")
        ax3 = fig.add_subplot(1, 3, 3, projection="3d")
        fig.subplots_adjust(left=0.015, right=0.985, top=0.88, bottom=0.08, wspace=0.03)

        plot_cube_panel(
            ax1,
            downsample_face(ipf_faces["front"], args.max_face),
            downsample_face(ipf_faces["right"], args.max_face),
            downsample_face(ipf_faces["top"], args.max_face),
            size_um,
            f"IPF {DIRECTION_LABELS[direction_key]}",
        )
        plot_cube_panel(
            ax2,
            downsample_face(grod_faces["front"], args.max_face),
            downsample_face(grod_faces["right"], args.max_face),
            downsample_face(grod_faces["top"], args.max_face),
            size_um,
            f"GROD 0-{grod_vmax:.1f} deg",
        )
        plot_cube_panel(
            ax3,
            downsample_face(gnd_faces["front"], args.max_face),
            downsample_face(gnd_faces["right"], args.max_face),
            downsample_face(gnd_faces["top"], args.max_face),
            size_um,
            f"GND 0-{gnd_vmax:.2e} 1/m^2",
        )

        fig.suptitle(
            f"3D Evolution Triptych | Cycle {cycle} | Increment {token} | Specimen {specimen_size_text(size_um)}",
            fontsize=14,
            y=0.98,
        )
        fig.text(0.015, 0.02, f"Reference end state: increment {increment_number(final_increment)}; stride = {args.cycle_stride} cycle(s)", fontsize=10)

        frame_path = frames_dir / f"frame_{index:04d}_inc_{token}.png"
        fig.savefig(frame_path, facecolor="white")
        plt.close(fig)
        frame_paths.append(frame_path)
        frame_entries.append(
            {
                "index": index,
                "cycle": cycle,
                "increment": token,
                "path": str(frame_path.relative_to(out_root)),
            }
        )

    if not args.skip_gif:
        gif_path = out_root / f"evolution3d_triptych_{direction_key}_stride{args.cycle_stride}.gif"
        gif_from_frames(frame_paths, gif_path, fps=args.fps)
    write_html_player(
        out_root,
        frame_entries,
        title=f"3D Evolution Triptych | {specimen_size_text(size_um)} | IPF {DIRECTION_LABELS[direction_key]}",
    )

    readme = out_root / "README.txt"
    readme.write_text(
        "3D evolution triptych\n"
        f"direction={direction_key}\n"
        f"cycle_stride={args.cycle_stride}\n"
        f"fps={args.fps}\n"
        f"initial_increment={initial_increment}\n"
        f"final_increment={final_increment}\n"
        f"selected_frames={len(frame_paths)}\n"
        f"grod_vmax_final_p99p5={grod_vmax}\n"
        f"gnd_vmax_final_p99p5={gnd_vmax}\n"
        "master_output=frames/*.png\n"
        f"preview_output={'disabled' if args.skip_gif else 'evolution3d_triptych_*.gif'}\n"
        "note=right/top thickness is visually enlarged to keep the thin slab readable in 3D\n",
        encoding="utf-8",
    )
    print(out_root)


if __name__ == "__main__":
    main()
