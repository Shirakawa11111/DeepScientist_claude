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

# Keep smoke validation on the accepted one-event surface so the calibration
# line can verify that the revised geometry and placement policy still realize
# `SW_BN_like=1` before a full remote pilot.
SMOKE_VALIDATION_PARAMS: dict[str, float] = {
    "rho_evt": 1.0 / BN_PAIR_COUNT,
    "beta_b": 0.5,
    "p_vbn": 0.0,
    "p_as": 0.25,
    "p_sw_like": 0.3,
}

# The first calibration-focused repaired pilot should keep the same accepted
# one-event surface, but reinterpret it as a fracture-aware `SW_BN_like`
# calibration contract rather than a broader non-vacancy family-selection pass.
SCIENTIFIC_PILOT_PARAMS: dict[str, float] = {
    "rho_evt": 1.0 / BN_PAIR_COUNT,
    "beta_b": 0.5,
    "p_vbn": 0.0,
    "p_as": 0.25,
    "p_sw_like": 0.3,
}

LEGACY_VB_PARAMS: dict[str, float] = {
    "rho_evt": 1.0 / BN_PAIR_COUNT,
    "beta_b": 0.95,
    "p_vbn": 0.0,
    "p_as": 0.0,
    "p_sw_like": 0.0,
}

LEGACY_MIX_PARAMS: dict[str, float] = {
    "rho_evt": 1.0 / BN_PAIR_COUNT,
    "beta_b": 0.5,
    "p_vbn": 0.2,
    "p_as": 0.1,
    "p_sw_like": 0.3,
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


def resolve_repaired_contract_profile(
    profile: str,
) -> tuple[dict[str, float], str]:
    normalized = profile.strip().lower()
    if normalized == "smoke":
        return dict(SMOKE_VALIDATION_PARAMS), "smoke_validation"
    if normalized in {"main", "full"}:
        return dict(SCIENTIFIC_PILOT_PARAMS), "scientific_repaired_pilot"
    raise ValueError(f"Unsupported repaired-pilot profile: {profile}")


def build_profiled_repaired_pilot_config(
    output_dir: Path,
    *,
    profile: str,
    site_policy: Mapping[str, object] | None = None,
) -> dict[str, object]:
    params, _ = resolve_repaired_contract_profile(profile)
    return build_repaired_pilot_config(
        output_dir,
        params=params,
        site_policy=site_policy,
    )


def build_repaired_contract_summary(
    *,
    params: Mapping[str, float] | None = None,
    site_policy: Mapping[str, object] | None = None,
    contract_kind: str = "scientific_repaired_pilot",
) -> dict[str, object]:
    named_params = dict(params or SCIENTIFIC_PILOT_PARAMS)
    decoded = decode_hbn_extended_point(named_params)
    if contract_kind == "smoke_validation":
        intent = (
            "Run a bounded smoke on the calibration-first one-event contract so "
            "the revised geometry and placement rules can be checked before the "
            "full remote pilot."
        )
    else:
        intent = (
            "Run the first calibration-focused repaired pilot on the accepted "
            "one-event surface so the current SW_BN_like seed can be retested "
            "after h-BN-specific geometry and placement cleanup."
        )
    return {
        "contract_kind": contract_kind,
        "named_params": named_params,
        "decoded": decoded_point_to_dict(decoded),
        "site_policy": dict(site_policy or DEFAULT_SITE_POLICY),
        "scientific_intent": intent,
        "legacy_reference_contracts": {
            "vacancy_dominant_negative_result": {
                "named_params": dict(LEGACY_VB_PARAMS),
                "intent": (
                    "Use the earlier categorical V_B branch only as a negative "
                    "reference, not as the next launch contract."
                ),
            },
            "broader_five_parameter_mix": {
                "named_params": dict(LEGACY_MIX_PARAMS),
                "intent": (
                    "Retain the older broader mix as historical context, not as "
                    "the main repaired-pilot contract on this branch."
                ),
            },
        },
        "single_event_note": (
            "With event_target_total ~= 1, p_sw_like=0.30 and p_as=0.25 keep "
            "non-vacancy events dominant over the residual single-vacancy "
            "fractions (V_B=0.225, V_N=0.225), so the accepted one-event "
            "surface should still prefer a single SW_BN_like event while "
            "calibration happens inside geometry and placement rather than by "
            "changing the comparison contract."
        ),
    }


def build_profiled_repaired_contract_summary(
    *,
    profile: str,
    site_policy: Mapping[str, object] | None = None,
) -> dict[str, object]:
    params, contract_kind = resolve_repaired_contract_profile(profile)
    return build_repaired_contract_summary(
        params=params,
        site_policy=site_policy,
        contract_kind=contract_kind,
    )
