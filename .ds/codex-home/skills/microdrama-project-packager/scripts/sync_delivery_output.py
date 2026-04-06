#!/usr/bin/env python3
"""Mirror 推文成稿 into 成稿输出 and optionally into a centralized batch folder."""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import subprocess


def find_source_txt(project_dir: Path) -> Path:
    matches = sorted((project_dir / "推文成稿").glob("（40集）*.txt"))
    if not matches:
        raise FileNotFoundError(f"No source manuscript found under {project_dir / '推文成稿'}")
    return matches[0]


def export_docx(txt_path: Path) -> None:
    textutil = shutil.which("textutil")
    if not textutil:
        return
    subprocess.run(
        [textutil, "-convert", "docx", "-inputencoding", "UTF-8", str(txt_path), "-output", str(txt_path.with_suffix(".docx"))],
        check=False,
    )


def infer_category(project_dir: Path) -> str | None:
    if project_dir.parent.name and project_dir.parent.parent.name == "批量项目包":
        return project_dir.parent.name
    return None


def infer_central_root(project_dir: Path) -> Path | None:
    if project_dir.parent.parent.name == "批量项目包":
        return project_dir.parent.parent.parent / "推文批量成稿"
    return None


def write_mirror(source_txt: Path, target_dir: Path) -> Path:
    target_dir.mkdir(parents=True, exist_ok=True)
    target_txt = target_dir / source_txt.name
    target_txt.write_text(source_txt.read_text(encoding="utf-8"), encoding="utf-8")
    export_docx(target_txt)
    return target_txt


def sync_project(project_dir: Path, central_root: Path | None = None, category: str | None = None) -> dict[str, Path]:
    source_txt = find_source_txt(project_dir)
    results: dict[str, Path] = {}

    results["project_output"] = write_mirror(source_txt, project_dir / "成稿输出")

    resolved_category = category or infer_category(project_dir)
    resolved_central_root = central_root or infer_central_root(project_dir)
    if resolved_category and resolved_central_root:
        results["central_output"] = write_mirror(source_txt, resolved_central_root / resolved_category)

    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_dir", help="Project directory containing 推文成稿")
    parser.add_argument("--central-root", help="Optional centralized output root such as 推文批量成稿")
    parser.add_argument("--category", help="Optional category folder name under the centralized output root")
    args = parser.parse_args()

    results = sync_project(
        Path(args.project_dir).expanduser().resolve(),
        Path(args.central_root).expanduser().resolve() if args.central_root else None,
        args.category,
    )
    for label, path in results.items():
        print(f"{label}: {path}")


if __name__ == "__main__":
    main()
