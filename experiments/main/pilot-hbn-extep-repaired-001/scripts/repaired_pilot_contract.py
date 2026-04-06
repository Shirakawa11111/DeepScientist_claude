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

# The first scientific repaired pilot should use the same one-event surface, but
# freeze the realized defect as a categorical V_B contract rather than a nominal
# five-parameter mix. beta_b stays within the current validated parameter bounds;
# on a one-event surface it still allocates one V_B event via largest-remainder
# counting.
SCIENTIFIC_PILOT_PARAMS: dict[str, float] = {
    "rho_evt": 1.0 / BN_PAIR_COUNT,
    "beta_b": 0.95,
    "p_vbn": 0.0,
    "p_as": 0.0,
    "p_sw_like": 0.0,
}

DEFAULT_SITE_POLICY: dict[str, object] = {
    "single_vacancy_mode": "paired_center_gauge",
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
    named_params = dict(params or SCIENTIFIC_PILOT_PARAMS)
    config = build_hbn_extended_config(
        named_params,
        output_dir=str(output_dir),
        cell_numbers=DEFAULT_CELL_NUMBERS,
    )
    config["defect_site_policy"] = dict(site_policy or DEFAULT_SITE_POLICY)
    return config


def build_smoke_validation_config(
    output_dir: Path,
    *,
    site_policy: Mapping[str, object] | None = None,
) -> dict[str, object]:
    return build_repaired_pilot_config(
        output_dir,
        params=SMOKE_VALIDATION_PARAMS,
        site_policy=site_policy,
    )


def build_repaired_contract_summary(
    *,
    params: Mapping[str, float] | None = None,
    site_policy: Mapping[str, object] | None = None,
) -> dict[str, object]:
    named_params = dict(params or SCIENTIFIC_PILOT_PARAMS)
    decoded = decode_hbn_extended_point(named_params)
    return {
        "contract_kind": (
            "smoke_validation"
            if named_params == SMOKE_VALIDATION_PARAMS
            else "scientific_repaired_pilot"
        ),
        "named_params": named_params,
        "decoded": decoded_point_to_dict(decoded),
        "site_policy": dict(site_policy or DEFAULT_SITE_POLICY),
        "scientific_intent": (
            "Run the first scientific repaired pilot on the accepted one-event "
            "surface with an explicit center-gauged categorical V_B contract."
        ),
        "smoke_validation_fallback": {
            "named_params": dict(SMOKE_VALIDATION_PARAMS),
            "intent": (
                "Retain the previous five-parameter preset only as an entry-path "
                "validation fallback, not as the main scientific contract."
            ),
        },
        "single_event_note": (
            "With event_target_total ~= 1 and the current parameter bounds, "
            "beta_b=0.95 realizes a single V_B event via largest-remainder "
            "counting while keeping the contract inside the validated search box."
        ),
    }
