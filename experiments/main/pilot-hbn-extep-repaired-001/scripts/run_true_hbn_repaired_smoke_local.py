from __future__ import annotations

import json
import os
from pathlib import Path
import sys

SCRIPT_ROOT = Path(__file__).resolve().parent
RUN_ROOT = SCRIPT_ROOT.parent
PROJECT_ROOT = RUN_ROOT.parents[2]
SRC_ROOT = PROJECT_ROOT / "src"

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
    build_profiled_repaired_contract_summary,
    build_profiled_repaired_pilot_config,
)

OUTPUT_ROOT = RUN_ROOT / "outputs" / "local_smoke"
CASE_DIR = OUTPUT_ROOT / "repaired_pilot_smoke"


def main() -> None:
    CASE_DIR.mkdir(parents=True, exist_ok=True)
    config = build_profiled_repaired_pilot_config(CASE_DIR, profile="smoke")
    settings = HBNExTePBackendSettings(
        geometry_builder="true_hbn_supercell_builder",
        match_graphene_reference_extent=False,
        b_n_bond_length=1.446,
        cell_numbers=(30, 30),
        lammps_executable=os.environ.get("LAMMPS_EXECUTABLE", "lmp_mpi"),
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
    payload: dict[str, object] = {
        "workflow_success": bool(result.success),
        "status_path": result.status_path,
        "workflow_objectives": result.objectives,
        "backend_summary_exists": summary_path.exists(),
        "contract_summary": build_profiled_repaired_contract_summary(
            profile="smoke",
        ),
    }
    if summary_path.exists():
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        payload["defect_counts"] = summary.get("defect_counts", {})
        payload["backend_objectives"] = summary.get("objectives", {})
    (OUTPUT_ROOT / "smoke_result.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(payload, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
