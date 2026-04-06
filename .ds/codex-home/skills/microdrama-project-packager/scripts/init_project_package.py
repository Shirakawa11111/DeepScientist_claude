#!/usr/bin/env python3
"""Create the standard microdrama package directory and starter files."""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import subprocess


FILES = {
    "设定/01_核心设定.md": "# 一句话卖点\n\n",
    "设定/02_40集情绪大纲.md": "# 40集情绪大纲\n\n",
    "剧本/00_40集分集剧本卡.md": "# 40集分集剧本卡\n\n",
    "推文成稿/（40集）{title}.txt": "《{title}》\n\n",
    "动画/01_视觉风格圣经.md": "# 视觉风格圣经\n\n",
    "动画/02_角色形象设定.md": "# 角色形象设定\n\n",
    "动画/03_第01-40集故事板提示.md": "# 第01-40集故事板提示\n\n",
    "成稿输出/（40集）{title}.txt": "《{title}》\n\n",
}


def export_docx_if_possible(txt_path: Path) -> None:
    textutil = shutil.which("textutil")
    if not textutil:
        return

    docx_path = txt_path.with_suffix(".docx")
    subprocess.run(
        [textutil, "-convert", "docx", "-inputencoding", "UTF-8", str(txt_path), "-output", str(docx_path)],
        check=False,
    )


def build_project(root: Path, title: str) -> Path:
    project_dir = root / title
    project_dir.mkdir(parents=True, exist_ok=True)

    for rel_path, template in FILES.items():
        rel = rel_path.format(title=title)
        target = project_dir / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            target.write_text(template.format(title=title), encoding="utf-8")

    export_docx_if_possible(project_dir / f"成稿输出/（40集）{title}.txt")

    return project_dir


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("title", help="Project title / folder name")
    parser.add_argument(
        "--root",
        default=".",
        help="Root output directory; defaults to current directory",
    )
    args = parser.parse_args()

    project_dir = build_project(Path(args.root).expanduser().resolve(), args.title)
    print(project_dir)


if __name__ == "__main__":
    main()
