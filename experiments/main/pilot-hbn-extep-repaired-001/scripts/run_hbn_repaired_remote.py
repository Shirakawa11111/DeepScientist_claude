from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

SCRIPT_ROOT = Path(__file__).resolve().parent
RUN_ROOT = SCRIPT_ROOT.parent
PROJECT_ROOT = RUN_ROOT.parents[2]
SRC_ROOT = PROJECT_ROOT / "src"
OUTPUT_ROOT = RUN_ROOT / "outputs" / "remote_smoke"
CASE_DIR = OUTPUT_ROOT / "repaired_pilot_smoke"
WRAPPER_PATH = SCRIPT_ROOT / "remote_lammps_wrapper.sh"
DRIVER_SUMMARY_PATH = OUTPUT_ROOT / "driver_summary.json"

for candidate in (SCRIPT_ROOT, PROJECT_ROOT, SRC_ROOT):
    candidate_str = str(candidate)
    if candidate_str not in sys.path:
        sys.path.insert(0, candidate_str)

from multiscale_modules.workflow.hbn_extep_backend import (  # noqa: E402
    HBNExTePBackendSettings,
    make_hbn_extep_backend_callback,
)
from multiscale_modules.workflow.hbn_pipeline import HBNWorkflow  # noqa: E402

from repaired_pilot_contract import (  # noqa: E402
    build_repaired_contract_summary,
    build_repaired_pilot_config,
)


def build_settings() -> HBNExTePBackendSettings:
    return HBNExTePBackendSettings(
        geometry_builder="true_hbn_supercell_builder",
        match_graphene_reference_extent=False,
        b_n_bond_length=1.446,
        cell_numbers=(30, 30),
        lammps_executable=str(WRAPPER_PATH),
        mpi_ranks=64,
        omp_threads=2,
        use_omp_package=False,
        use_xpfc_poc=False,
        tensile_protocol="dynamic_symmetric_grip_pull",
        tensile_pre_relax_steps=2000,
        tensile_pre_pull_equil_steps=1000,
        tensile_steps=20000,
        tensile_total_strain=0.02,
    )


def write_driver_summary(mode: str, extra: dict[str, object] | None = None) -> None:
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    payload: dict[str, object] = {
        "mode": mode,
        "project_root": str(PROJECT_ROOT),
        "run_root": str(RUN_ROOT),
        "case_dir": str(CASE_DIR),
        "wrapper_path": str(WRAPPER_PATH),
        "wrapper_exists": WRAPPER_PATH.exists(),
        "source_root_exists": SRC_ROOT.exists(),
        "settings": build_settings().__dict__,
        "contract_summary": build_repaired_contract_summary(),
    }
    if extra:
        payload.update(extra)
    DRIVER_SUMMARY_PATH.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def run_prepare() -> None:
    CASE_DIR.mkdir(parents=True, exist_ok=True)
    write_driver_summary(
        "prepare",
        {
            "config_preview": build_repaired_pilot_config(CASE_DIR),
        },
    )
    print(json.dumps({"prepared": True, "case_dir": str(CASE_DIR)}, indent=2, ensure_ascii=False))


def run_smoke() -> None:
    CASE_DIR.mkdir(parents=True, exist_ok=True)
    settings = build_settings()
    backend = make_hbn_extep_backend_callback(settings)
    workflow = HBNWorkflow(
        build_repaired_pilot_config(CASE_DIR),
        backend_callback=backend,
        require_bn_extep=True,
    )
    result = workflow.execute()
    backend_summary = CASE_DIR / "backend_summary.json"
    payload: dict[str, object] = {
        "workflow_success": bool(result.success),
        "status_path": result.status_path,
        "workflow_objectives": result.objectives,
        "backend_summary_exists": backend_summary.exists(),
    }
    if backend_summary.exists():
        summary = json.loads(backend_summary.read_text(encoding="utf-8"))
        payload["defect_counts"] = summary.get("defect_counts", {})
        payload["backend_objectives"] = summary.get("objectives", {})
    write_driver_summary("smoke", payload)
    print(json.dumps(payload, indent=2, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--mode",
        choices=("prepare", "smoke"),
        default="prepare",
        help="prepare validates the repaired-pilot path; smoke runs the remote wrapper through the HBN workflow.",
    )
    args = parser.parse_args()
    if args.mode == "prepare":
        run_prepare()
    else:
        run_smoke()


if __name__ == "__main__":
    main()
