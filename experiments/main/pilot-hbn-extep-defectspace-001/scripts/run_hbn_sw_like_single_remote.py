from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[4]
SRC_ROOT = PROJECT_ROOT / "src"
RUN_ROOT = PROJECT_ROOT / "experiments" / "main" / "pilot-hbn-extep-defectspace-001"
OUTPUT_ROOT = RUN_ROOT / "outputs" / "remote_smoke"
CASE_DIR = OUTPUT_ROOT / "sw_like_single"
WRAPPER_PATH = RUN_ROOT / "scripts" / "remote_lammps_wrapper.sh"
DRIVER_SUMMARY_PATH = OUTPUT_ROOT / "driver_summary.json"
BN_PAIR_COUNT = 1799.0

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from multiscale_modules.workflow.hbn_extep_backend import (  # noqa: E402
    HBNExTePBackendSettings,
    make_hbn_extep_backend_callback,
)
from multiscale_modules.workflow.hbn_pipeline import HBNWorkflow  # noqa: E402


def build_config(output_dir: Path) -> dict[str, object]:
    rho_evt = 1.0 / BN_PAIR_COUNT
    return {
        "material": "h-BN",
        "output_dir": str(output_dir),
        "cell_numbers": [30, 30],
        "defect_event_density_range": [rho_evt, rho_evt],
        "defect_family_parameters": {
            "vacancy_boron_fraction": 0.5,
            "bn_divacancy_fraction": 0.0,
            "antisite_pair_fraction": 0.0,
            "sw_like_fraction": 1.0,
        },
        "derived_defect_fractions": {
            "single_vacancy_fraction": 0.0,
            "b_vacancy_fraction": 0.0,
            "n_vacancy_fraction": 0.0,
            "bn_divacancy_fraction": 0.0,
            "antisite_pair_fraction": 0.0,
            "sw_like_fraction": 1.0,
        },
        "derived_defect_metrics": {
            "rho_evt": rho_evt,
            "rho_loss": 0.0,
            "delta_stoich": 0.0,
            "rho_vb_evt": 0.0,
            "rho_vn_evt": 0.0,
            "rho_vbn_evt": 0.0,
            "rho_as_evt": 0.0,
            "rho_sw_like_evt": rho_evt,
        },
        "defect_site_policy": {
            "pair_event_mode": "paired_center_gauge",
            "x_fraction_range": [0.35, 0.65],
            "y_fraction_range": [0.25, 0.75],
        },
        "edge_types": {},
    }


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
        "case_dir": str(CASE_DIR),
        "wrapper_path": str(WRAPPER_PATH),
        "wrapper_exists": WRAPPER_PATH.exists(),
        "source_root_exists": SRC_ROOT.exists(),
        "settings": build_settings().__dict__,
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
            "config_preview": build_config(CASE_DIR),
        },
    )
    print(json.dumps({"prepared": True, "case_dir": str(CASE_DIR)}, indent=2, ensure_ascii=False))


def run_smoke() -> None:
    CASE_DIR.mkdir(parents=True, exist_ok=True)
    settings = build_settings()
    backend = make_hbn_extep_backend_callback(settings)
    workflow = HBNWorkflow(
        build_config(CASE_DIR),
        backend_callback=backend,
        require_bn_extep=True,
    )
    result = workflow.execute()
    backend_summary = CASE_DIR / "backend_summary.json"
    payload: dict[str, object] = {
        "workflow_success": bool(result.success),
        "status_path": result.status_path,
        "backend_summary_exists": backend_summary.exists(),
    }
    if backend_summary.exists():
        summary = json.loads(backend_summary.read_text(encoding="utf-8"))
        payload["defect_counts"] = summary.get("defect_counts", {})
        payload["objectives"] = summary.get("objectives", {})
    write_driver_summary("smoke", payload)
    print(json.dumps(payload, indent=2, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--mode",
        choices=("prepare", "smoke"),
        default="prepare",
        help="prepare only validates quest-local paths; smoke runs the remote wrapper through the HBN workflow.",
    )
    args = parser.parse_args()
    if args.mode == "prepare":
        run_prepare()
    else:
        run_smoke()


if __name__ == "__main__":
    main()
