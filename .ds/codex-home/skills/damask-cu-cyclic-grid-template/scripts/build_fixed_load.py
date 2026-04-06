#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

HEADER = """solver:
  mechanical: spectral_basic

loadstep:
"""

STEP_POS = """- boundary_conditions:
    mechanical:
      dot_F:
      - - 0.00025
        - 0
        - 0
      - - 0
        - x
        - 0
      - - 0
        - 0
        - x
      P:
      - - x
        - x
        - x
      - - x
        - 0
        - x
      - - x
        - x
        - 0
  discretization:
    t: 52.0
    N: 5
  f_out: 100
"""

STEP_NEG = """- boundary_conditions:
    mechanical:
      dot_F:
      - - -0.00025
        - 0
        - 0
      - - 0
        - x
        - 0
      - - 0
        - 0
        - x
      P:
      - - x
        - x
        - x
      - - x
        - 0
        - x
      - - x
        - x
        - 0
  discretization:
    t: 104.0
    N: 10
  f_out: 100
"""

STEP_RETURN = """- boundary_conditions:
    mechanical:
      dot_F:
      - - 0.00025
        - 0
        - 0
      - - 0
        - x
        - 0
      - - 0
        - 0
        - x
      P:
      - - x
        - x
        - x
      - - x
        - 0
        - x
      - - x
        - x
        - 0
  discretization:
    t: 52.0
    N: 5
  f_out: 5
"""


def build_load_text(cycles: int) -> str:
    if cycles < 1:
        raise ValueError("cycles must be >= 1")
    return HEADER + (STEP_POS + STEP_NEG + STEP_RETURN) * cycles


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the fixed 3-step Cu cyclic load.yaml")
    parser.add_argument("--cycles", type=int, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    text = build_load_text(args.cycles)
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
