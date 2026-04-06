from __future__ import annotations

import json
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = PROJECT_ROOT / "src"
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from multiscale_modules.workflow.hbn_extep_backend import (  # noqa: E402
    HBNExTePBackendSettings,
    make_hbn_extep_backend_callback,
)
from multiscale_modules.workflow.hbn_pipeline import HBNWorkflow  # noqa: E402


OUTPUT_ROOT = PROJECT_ROOT / "revision_support" / "hbn_06_case_runs" / "true_hbn_sw_like_single_smoke_local_20260406"
CASE_DIR = OUTPUT_ROOT / "sw_like_single"
BN_PAIR_COUNT = 1799.0


def main() -> None:
    CASE_DIR.mkdir(parents=True, exist_ok=True)
    rho_evt = 1.0 / BN_PAIR_COUNT
    config = {
        "material": "h-BN",
        "output_dir": str(CASE_DIR),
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
    settings = HBNExTePBackendSettings(
        geometry_builder="true_hbn_supercell_builder",
        match_graphene_reference_extent=False,
        b_n_bond_length=1.446,
        cell_numbers=(30, 30),
        lammps_executable="lmp_mpi",
        mpi_ranks=4,
        omp_threads=1,
        use_omp_package=False,
        use_xpfc_poc=False,
        tensile_protocol="dynamic_symmetric_grip_pull",
        tensile_pre_relax_steps=2000,
        tensile_pre_pull_equil_steps=1000,
        tensile_steps=20000,
        tensile_total_strain=0.02,
    )
    backend = make_hbn_extep_backend_callback(settings)
    workflow = HBNWorkflow(config, backend_callback=backend, require_bn_extep=True)
    result = workflow.execute()
    summary_path = CASE_DIR / "backend_summary.json"
    payload = {
        "workflow_success": bool(result.success),
        "status_path": result.status_path,
        "backend_summary_exists": summary_path.exists(),
    }
    if summary_path.exists():
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        payload["defect_counts"] = summary.get("defect_counts", {})
        payload["objectives"] = summary.get("objectives", {})
    (OUTPUT_ROOT / "smoke_result.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(payload, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
