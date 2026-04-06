from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable, Dict, Mapping, Optional


HBNBackendCallback = Callable[[Dict[str, object], str], Mapping[str, float]]


@dataclass
class HBNWorkflowResult:
    success: bool
    output_dir: str
    config_path: str
    status_path: str
    objectives: Dict[str, float] = field(default_factory=dict)
    metadata: Dict[str, object] = field(default_factory=dict)


class HBNWorkflow:
    """
    Config-driven h-BN workflow scaffold.

    Current scope:
    - normalize and validate h-BN BO config
    - write workflow manifests/status files
    - optionally delegate physical evaluation to an injected backend callback

    This intentionally does not reuse GrapheneWorkflow directly because the
    h-BN atomistic, defect, and XPFC backends are still under construction.
    """

    def __init__(
        self,
        config: Mapping[str, object],
        *,
        backend_callback: Optional[HBNBackendCallback] = None,
        require_bn_extep: bool = False,
    ) -> None:
        self.project_root = Path(__file__).resolve().parents[3]
        self.canonical_bn_extep = self.project_root / "src" / "lammps_scripts" / "BN.extep"
        self.backend_callback = backend_callback
        self.require_bn_extep = require_bn_extep
        self.config = self._normalize_config(config)
        self.output_dir = Path(str(self.config["output_dir"])).resolve()
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _normalize_config(self, config: Mapping[str, object]) -> Dict[str, object]:
        normalized = dict(config)
        normalized["material"] = str(normalized.get("material", "h-BN"))
        if normalized["material"] != "h-BN":
            raise ValueError("HBNWorkflow only accepts material='h-BN'")

        if "output_dir" not in normalized:
            raise ValueError("HBNWorkflow config requires output_dir")
        if "cell_numbers" not in normalized:
            raise ValueError("HBNWorkflow config requires cell_numbers")

        density_range = normalized.get("defect_event_density_range")
        if density_range is None:
            raise ValueError("HBNWorkflow config requires defect_event_density_range")
        if not isinstance(density_range, (list, tuple)) or len(density_range) != 2:
            raise ValueError("defect_event_density_range must be a 2-item list or tuple")
        normalized["defect_event_density_range"] = [float(density_range[0]), float(density_range[1])]

        family_parameters = normalized.get("defect_family_parameters")
        if family_parameters is None or not isinstance(family_parameters, Mapping):
            raise ValueError("HBNWorkflow config requires defect_family_parameters")
        normalized["defect_family_parameters"] = {
            str(key): float(value) for key, value in family_parameters.items()
        }

        normalized["cell_numbers"] = [int(value) for value in normalized["cell_numbers"]]  # type: ignore[arg-type]
        normalized["edge_types"] = dict(normalized.get("edge_types", {}))
        if "derived_defect_fractions" in normalized:
            normalized["derived_defect_fractions"] = {
                str(key): float(value)
                for key, value in dict(normalized["derived_defect_fractions"]).items()  # type: ignore[arg-type]
            }
        if "derived_defect_metrics" in normalized:
            normalized["derived_defect_metrics"] = {
                str(key): float(value)
                for key, value in dict(normalized["derived_defect_metrics"]).items()  # type: ignore[arg-type]
            }
        if "lattice_param" in normalized and normalized["lattice_param"] is not None:
            normalized["lattice_param"] = float(normalized["lattice_param"])
        return normalized

    def _build_metadata(self) -> Dict[str, object]:
        family_parameters = self.config["defect_family_parameters"]  # type: ignore[index]
        metadata: Dict[str, object] = {
            "material": self.config["material"],
            "cell_numbers": self.config["cell_numbers"],
            "backend_connected": self.backend_callback is not None,
            "canonical_bn_extep": str(self.canonical_bn_extep),
            "canonical_bn_extep_present": self.canonical_bn_extep.exists(),
            "required_family_parameters": sorted(family_parameters.keys()),
        }
        if "derived_defect_fractions" in self.config:
            metadata["derived_defect_fractions"] = self.config["derived_defect_fractions"]
        if "derived_defect_metrics" in self.config:
            metadata["derived_defect_metrics"] = self.config["derived_defect_metrics"]
        return metadata

    def execute(self) -> HBNWorkflowResult:
        if self.require_bn_extep and not self.canonical_bn_extep.exists():
            raise FileNotFoundError(
                "BN.extep is required but missing at "
                f"{self.canonical_bn_extep}"
            )

        config_path = self.output_dir / "config.normalized.json"
        status_path = self.output_dir / "workflow_status.json"
        metadata = self._build_metadata()

        config_path.write_text(
            json.dumps(self.config, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

        objectives: Dict[str, float] = {}
        success = True
        status: Dict[str, object] = {
            "material": "h-BN",
            "output_dir": str(self.output_dir),
            "backend_connected": self.backend_callback is not None,
            "canonical_bn_extep": str(self.canonical_bn_extep),
            "canonical_bn_extep_present": self.canonical_bn_extep.exists(),
        }

        if self.backend_callback is None:
            status["state"] = "prepared_only"
        else:
            try:
                backend_result = self.backend_callback(self.config, str(self.output_dir))
                objectives = {str(key): float(value) for key, value in backend_result.items()}
                status["state"] = "backend_completed"
                status["objectives"] = objectives
                (self.output_dir / "workflow_objectives.json").write_text(
                    json.dumps(objectives, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8",
                )
            except Exception as exc:
                success = False
                status["state"] = "backend_failed"
                status["error"] = str(exc)
                status_path.write_text(
                    json.dumps(status, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8",
                )
                raise

        status_path.write_text(
            json.dumps(status, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

        return HBNWorkflowResult(
            success=success,
            output_dir=str(self.output_dir),
            config_path=str(config_path),
            status_path=str(status_path),
            objectives=objectives,
            metadata=metadata,
        )


def make_hbn_workflow_evaluation_callback(
    backend_callback: HBNBackendCallback,
    *,
    require_bn_extep: bool = False,
) -> Callable[[Dict[str, object]], Dict[str, float]]:
    """
    Adapter for HBNOptimizer / ContinuedHBNOptimizer.

    The optimizer passes a config dict; this factory wraps it in HBNWorkflow and
    returns only the objective mapping expected by the optimizer.
    """

    def evaluate(config: Dict[str, object]) -> Dict[str, float]:
        workflow = HBNWorkflow(
            config,
            backend_callback=backend_callback,
            require_bn_extep=require_bn_extep,
        )
        result = workflow.execute()
        if not result.objectives:
            raise RuntimeError("HBNWorkflow completed without objective values")
        return result.objectives

    return evaluate

