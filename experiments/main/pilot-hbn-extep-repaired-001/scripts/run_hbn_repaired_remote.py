from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

SCRIPT_ROOT = Path(__file__).resolve().parent
RUN_ROOT = SCRIPT_ROOT.parent
PROJECT_ROOT = RUN_ROOT.parents[2]
SRC_ROOT = PROJECT_ROOT / "src"
WRAPPER_PATH = SCRIPT_ROOT / "remote_lammps_wrapper.sh"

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

RUN_LAYOUTS: dict[str, tuple[str, str]] = {
    "smoke": ("swbnlike_calibrated_smoke", "swbnlike_calibrated_smoke"),
    "main": ("swbnlike_calibrated_main", "swbnlike_calibrated_main"),
}


def normalize_profile(profile: str) -> str:
    return "main" if profile == "full" else profile


def resolve_paths(profile: str) -> tuple[Path, Path]:
    normalized = normalize_profile(profile)
    output_namespace, case_name = RUN_LAYOUTS[normalized]
    output_root = RUN_ROOT / "outputs" / output_namespace
    case_dir = output_root / case_name
    return output_root, case_dir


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


def write_driver_summary(
    mode: str,
    profile: str,
    *,
    output_root: Path,
    case_dir: Path,
    extra: dict[str, object] | None = None,
) -> None:
    normalized_profile = normalize_profile(profile)
    output_root.mkdir(parents=True, exist_ok=True)
    payload: dict[str, object] = {
        "mode": mode,
        "profile": normalized_profile,
        "project_root": str(PROJECT_ROOT),
        "run_root": str(RUN_ROOT),
        "output_root": str(output_root),
        "case_dir": str(case_dir),
        "wrapper_path": str(WRAPPER_PATH),
        "wrapper_exists": WRAPPER_PATH.exists(),
        "source_root_exists": SRC_ROOT.exists(),
        "settings": build_settings().__dict__,
        "contract_summary": build_profiled_repaired_contract_summary(
            profile=normalized_profile,
        ),
    }
    if extra:
        payload.update(extra)
    driver_summary_path = output_root / "driver_summary.json"
    driver_summary_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def run_prepare(profile: str) -> None:
    output_root, case_dir = resolve_paths(profile)
    case_dir.mkdir(parents=True, exist_ok=True)
    write_driver_summary(
        "prepare",
        profile,
        output_root=output_root,
        case_dir=case_dir,
        extra={
            "config_preview": build_profiled_repaired_pilot_config(
                case_dir,
                profile=normalize_profile(profile),
            ),
        },
    )
    print(
        json.dumps(
            {
                "prepared": True,
                "profile": normalize_profile(profile),
                "case_dir": str(case_dir),
            },
            indent=2,
            ensure_ascii=False,
        )
    )


def run_remote(mode: str, profile: str) -> None:
    output_root, case_dir = resolve_paths(profile)
    case_dir.mkdir(parents=True, exist_ok=True)
    settings = build_settings()
    backend = make_hbn_extep_backend_callback(settings)
    workflow = HBNWorkflow(
        build_profiled_repaired_pilot_config(
            case_dir,
            profile=normalize_profile(profile),
        ),
        backend_callback=backend,
        require_bn_extep=True,
    )
    result = workflow.execute()
    backend_summary = case_dir / "backend_summary.json"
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
    write_driver_summary(
        mode,
        profile,
        output_root=output_root,
        case_dir=case_dir,
        extra=payload,
    )
    print(json.dumps(payload, indent=2, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--mode",
        choices=("prepare", "smoke", "main", "full"),
        default="prepare",
        help=(
            "prepare validates the repaired-pilot path; smoke runs the calibration "
            "smoke path; main/full runs the dedicated calibrated remote pilot in its "
            "own output namespace."
        ),
    )
    parser.add_argument(
        "--prepare-profile",
        choices=("smoke", "main", "full"),
        default="smoke",
        help=(
            "Only used with --mode prepare. Defaults to the calibration smoke layout; "
            "use main/full to dry-check the dedicated calibrated main-run output "
            "namespace."
        ),
    )
    args = parser.parse_args()
    mode = "main" if args.mode == "full" else args.mode
    if mode == "prepare":
        run_prepare(args.prepare_profile)
    elif mode == "smoke":
        run_remote(mode, "smoke")
    else:
        run_remote(mode, "main")


if __name__ == "__main__":
    main()
