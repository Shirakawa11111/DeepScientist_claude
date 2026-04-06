from __future__ import annotations

from pathlib import Path
from typing import Mapping

from optimization.hbn_defect_space import (
    build_hbn_extended_config,
    decode_hbn_extended_point,
    decoded_point_to_dict,
)

BN_PAIR_COUNT = 1799.0
DEFAULT_CELL_NUMBERS = (30, 30)

# Keep smoke validation on a one-event surface so the new runner path can be
# verified without silently changing the accepted comparison setup.
SMOKE_VALIDATION_PARAMS: dict[str, float] = {
    "rho_evt": 1.0 / BN_PAIR_COUNT,
    "beta_b": 0.5,
    "p_vbn": 0.2,
    "p_as": 0.1,
    "p_sw_like": 0.3,
}

DEFAULT_SITE_POLICY: dict[str, object] = {
    "pair_event_mode": "paired_center_gauge",
    "x_fraction_range": [0.35, 0.65],
    "y_fraction_range": [0.25, 0.75],
}


def build_repaired_pilot_config(
    output_dir: Path,
    *,
    params: Mapping[str, float] | None = None,
    site_policy: Mapping[str, object] | None = None,
) -> dict[str, object]:
    named_params = dict(params or SMOKE_VALIDATION_PARAMS)
    config = build_hbn_extended_config(
        named_params,
        output_dir=str(output_dir),
        cell_numbers=DEFAULT_CELL_NUMBERS,
    )
    config["defect_site_policy"] = dict(site_policy or DEFAULT_SITE_POLICY)
    return config


def build_repaired_contract_summary(
    *,
    params: Mapping[str, float] | None = None,
    site_policy: Mapping[str, object] | None = None,
) -> dict[str, object]:
    named_params = dict(params or SMOKE_VALIDATION_PARAMS)
    decoded = decode_hbn_extended_point(named_params)
    return {
        "named_params": named_params,
        "decoded": decoded_point_to_dict(decoded),
        "site_policy": dict(site_policy or DEFAULT_SITE_POLICY),
        "smoke_intent": (
            "Validate the repaired-pilot runner path through the five-parameter "
            "extended defect builder while preserving the accepted one-event surface."
        ),
        "single_event_caveat": (
            "With event_target_total ~= 1, the five-parameter defect mix reduces "
            "to a categorical single-event realization. Full repaired-pilot claim "
            "selection still needs an explicit scientific contract beyond this smoke preset."
        ),
    }
