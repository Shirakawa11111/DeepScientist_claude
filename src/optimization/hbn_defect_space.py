from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Dict, Iterable, Mapping, Sequence


@dataclass(frozen=True)
class HBNMVPSpaceBounds:
    rho_evt: tuple[float, float] = (0.0, 0.08)
    beta_b: tuple[float, float] = (0.05, 0.95)
    p_vbn: tuple[float, float] = (0.0, 0.60)
    p_as: tuple[float, float] = (0.0, 0.40)
    max_coupled_fraction: float = 0.85


@dataclass(frozen=True)
class HBNExtendedSpaceBounds:
    rho_evt: tuple[float, float] = (0.0, 0.08)
    beta_b: tuple[float, float] = (0.05, 0.95)
    p_vbn: tuple[float, float] = (0.0, 0.60)
    p_as: tuple[float, float] = (0.0, 0.40)
    p_sw_like: tuple[float, float] = (0.0, 0.30)
    max_coupled_fraction: float = 0.85


@dataclass(frozen=True)
class HBNMVPDecodedPoint:
    rho_evt: float
    beta_b: float
    p_sv: float
    p_vb: float
    p_vn: float
    p_vbn: float
    p_as: float
    rho_loss: float
    delta_stoich: float
    rho_vb_evt: float
    rho_vn_evt: float
    rho_vbn_evt: float
    rho_as_evt: float


@dataclass(frozen=True)
class HBNExtendedDecodedPoint(HBNMVPDecodedPoint):
    p_sw_like: float
    rho_sw_like_evt: float


def default_hbn_mvp_param_bounds() -> Dict[str, tuple[float, float]]:
    bounds = HBNMVPSpaceBounds()
    return {
        "rho_evt": bounds.rho_evt,
        "beta_b": bounds.beta_b,
        "p_vbn": bounds.p_vbn,
        "p_as": bounds.p_as,
    }


def default_hbn_extended_param_bounds() -> Dict[str, tuple[float, float]]:
    bounds = HBNExtendedSpaceBounds()
    return {
        "rho_evt": bounds.rho_evt,
        "beta_b": bounds.beta_b,
        "p_vbn": bounds.p_vbn,
        "p_as": bounds.p_as,
        "p_sw_like": bounds.p_sw_like,
    }


def _coerce_named_vector(
    params: Sequence[float] | Mapping[str, float],
    names: Iterable[str],
) -> Dict[str, float]:
    ordered_names = list(names)
    if isinstance(params, Mapping):
        missing = [name for name in ordered_names if name not in params]
        if missing:
            raise ValueError(f"Missing required parameters: {missing}")
        return {name: float(params[name]) for name in ordered_names}

    values = list(params)
    if len(values) != len(ordered_names):
        raise ValueError(
            f"Expected {len(ordered_names)} parameters, got {len(values)}"
        )
    return {name: float(value) for name, value in zip(ordered_names, values)}


def validate_hbn_mvp_params(
    params: Sequence[float] | Mapping[str, float],
    bounds: HBNMVPSpaceBounds | None = None,
) -> Dict[str, float]:
    active_bounds = bounds or HBNMVPSpaceBounds()
    named = _coerce_named_vector(params, default_hbn_mvp_param_bounds().keys())

    for name, interval in default_hbn_mvp_param_bounds().items():
        lower, upper = getattr(active_bounds, name)
        value = named[name]
        if not (lower <= value <= upper):
            raise ValueError(
                f"{name}={value} is outside the allowed range [{lower}, {upper}]"
            )

    coupled = named["p_vbn"] + named["p_as"]
    if coupled > active_bounds.max_coupled_fraction:
        raise ValueError(
            "p_vbn + p_as exceeds max_coupled_fraction="
            f"{active_bounds.max_coupled_fraction}"
        )

    if coupled > 1.0:
        raise ValueError("p_vbn + p_as must not exceed 1.0")

    return named


def validate_hbn_extended_params(
    params: Sequence[float] | Mapping[str, float],
    bounds: HBNExtendedSpaceBounds | None = None,
) -> Dict[str, float]:
    active_bounds = bounds or HBNExtendedSpaceBounds()
    named = _coerce_named_vector(params, default_hbn_extended_param_bounds().keys())

    for name in default_hbn_extended_param_bounds():
        lower, upper = getattr(active_bounds, name)
        value = named[name]
        if not (lower <= value <= upper):
            raise ValueError(
                f"{name}={value} is outside the allowed range [{lower}, {upper}]"
            )

    coupled = named["p_vbn"] + named["p_as"] + named["p_sw_like"]
    if coupled > active_bounds.max_coupled_fraction:
        raise ValueError(
            "p_vbn + p_as + p_sw_like exceeds max_coupled_fraction="
            f"{active_bounds.max_coupled_fraction}"
        )

    if coupled > 1.0:
        raise ValueError("p_vbn + p_as + p_sw_like must not exceed 1.0")

    return named


def decode_hbn_mvp_point(
    params: Sequence[float] | Mapping[str, float],
    bounds: HBNMVPSpaceBounds | None = None,
) -> HBNMVPDecodedPoint:
    named = validate_hbn_mvp_params(params, bounds=bounds)

    rho_evt = named["rho_evt"]
    beta_b = named["beta_b"]
    p_vbn = named["p_vbn"]
    p_as = named["p_as"]
    p_sv = 1.0 - p_vbn - p_as

    p_vb = beta_b * p_sv
    p_vn = (1.0 - beta_b) * p_sv

    # rho_evt is normalized by BN pair count, while rho_loss is normalized by atom count.
    rho_loss = rho_evt * (p_sv + 2.0 * p_vbn) / 2.0
    delta_stoich = rho_evt * (p_vb - p_vn)

    return HBNMVPDecodedPoint(
        rho_evt=rho_evt,
        beta_b=beta_b,
        p_sv=p_sv,
        p_vb=p_vb,
        p_vn=p_vn,
        p_vbn=p_vbn,
        p_as=p_as,
        rho_loss=rho_loss,
        delta_stoich=delta_stoich,
        rho_vb_evt=rho_evt * p_vb,
        rho_vn_evt=rho_evt * p_vn,
        rho_vbn_evt=rho_evt * p_vbn,
        rho_as_evt=rho_evt * p_as,
    )


def decode_hbn_extended_point(
    params: Sequence[float] | Mapping[str, float],
    bounds: HBNExtendedSpaceBounds | None = None,
) -> HBNExtendedDecodedPoint:
    named = validate_hbn_extended_params(params, bounds=bounds)

    rho_evt = named["rho_evt"]
    beta_b = named["beta_b"]
    p_vbn = named["p_vbn"]
    p_as = named["p_as"]
    p_sw_like = named["p_sw_like"]
    p_sv = 1.0 - p_vbn - p_as - p_sw_like

    p_vb = beta_b * p_sv
    p_vn = (1.0 - beta_b) * p_sv

    rho_loss = rho_evt * (p_sv + 2.0 * p_vbn) / 2.0
    delta_stoich = rho_evt * (p_vb - p_vn)

    return HBNExtendedDecodedPoint(
        rho_evt=rho_evt,
        beta_b=beta_b,
        p_sv=p_sv,
        p_vb=p_vb,
        p_vn=p_vn,
        p_vbn=p_vbn,
        p_as=p_as,
        p_sw_like=p_sw_like,
        rho_loss=rho_loss,
        delta_stoich=delta_stoich,
        rho_vb_evt=rho_evt * p_vb,
        rho_vn_evt=rho_evt * p_vn,
        rho_vbn_evt=rho_evt * p_vbn,
        rho_as_evt=rho_evt * p_as,
        rho_sw_like_evt=rho_evt * p_sw_like,
    )


def build_hbn_mvp_config(
    params: Sequence[float] | Mapping[str, float],
    *,
    output_dir: str,
    cell_numbers: tuple[int, int] = (30, 30),
    lattice_param: float | None = None,
    edge_types: Mapping[str, str] | None = None,
) -> Dict[str, object]:
    decoded = decode_hbn_mvp_point(params)
    config: Dict[str, object] = {
        "material": "h-BN",
        "output_dir": output_dir,
        "cell_numbers": list(cell_numbers),
        "defect_event_density_range": [decoded.rho_evt, decoded.rho_evt],
        "defect_family_parameters": {
            "vacancy_boron_fraction": decoded.beta_b,
            "bn_divacancy_fraction": decoded.p_vbn,
            "antisite_pair_fraction": decoded.p_as,
        },
        "derived_defect_fractions": {
            "single_vacancy_fraction": decoded.p_sv,
            "b_vacancy_fraction": decoded.p_vb,
            "n_vacancy_fraction": decoded.p_vn,
            "bn_divacancy_fraction": decoded.p_vbn,
            "antisite_pair_fraction": decoded.p_as,
        },
        "derived_defect_metrics": {
            "rho_evt": decoded.rho_evt,
            "rho_loss": decoded.rho_loss,
            "delta_stoich": decoded.delta_stoich,
            "rho_vb_evt": decoded.rho_vb_evt,
            "rho_vn_evt": decoded.rho_vn_evt,
            "rho_vbn_evt": decoded.rho_vbn_evt,
            "rho_as_evt": decoded.rho_as_evt,
        },
        "edge_types": dict(edge_types or {}),
    }
    if lattice_param is not None:
        config["lattice_param"] = lattice_param
    return config


def build_hbn_extended_config(
    params: Sequence[float] | Mapping[str, float],
    *,
    output_dir: str,
    cell_numbers: tuple[int, int] = (30, 30),
    lattice_param: float | None = None,
    edge_types: Mapping[str, str] | None = None,
) -> Dict[str, object]:
    decoded = decode_hbn_extended_point(params)
    config = build_hbn_mvp_config(
        {
            "rho_evt": decoded.rho_evt,
            "beta_b": decoded.beta_b,
            "p_vbn": decoded.p_vbn,
            "p_as": decoded.p_as,
        },
        output_dir=output_dir,
        cell_numbers=cell_numbers,
        lattice_param=lattice_param,
        edge_types=edge_types,
    )
    # The extended space changes the residual single-vacancy budget because
    # `p_sw_like` also consumes one event on the same one-event surface. Override
    # the MVP-derived fractions so downstream defect realization uses the full
    # extended decode rather than silently treating `p_sw_like` as extra mass.
    config["defect_family_parameters"] = {
        "vacancy_boron_fraction": decoded.beta_b,
        "bn_divacancy_fraction": decoded.p_vbn,
        "antisite_pair_fraction": decoded.p_as,
        "sw_like_fraction": decoded.p_sw_like,
    }
    config["derived_defect_fractions"] = {
        "single_vacancy_fraction": decoded.p_sv,
        "b_vacancy_fraction": decoded.p_vb,
        "n_vacancy_fraction": decoded.p_vn,
        "bn_divacancy_fraction": decoded.p_vbn,
        "antisite_pair_fraction": decoded.p_as,
        "sw_like_fraction": decoded.p_sw_like,
    }
    config["derived_defect_metrics"] = {
        "rho_evt": decoded.rho_evt,
        "rho_loss": decoded.rho_loss,
        "delta_stoich": decoded.delta_stoich,
        "rho_vb_evt": decoded.rho_vb_evt,
        "rho_vn_evt": decoded.rho_vn_evt,
        "rho_vbn_evt": decoded.rho_vbn_evt,
        "rho_as_evt": decoded.rho_as_evt,
        "rho_sw_like_evt": decoded.rho_sw_like_evt,
    }
    return config


def example_hbn_mvp_config(output_dir: str = "./output_hbn_sample") -> Dict[str, object]:
    return build_hbn_mvp_config(
        {
            "rho_evt": 0.03,
            "beta_b": 0.50,
            "p_vbn": 0.25,
            "p_as": 0.15,
        },
        output_dir=output_dir,
        cell_numbers=(30, 30),
    )


def example_hbn_extended_config(
    output_dir: str = "./output_hbn_sample_ext",
) -> Dict[str, object]:
    return build_hbn_extended_config(
        {
            "rho_evt": 0.03,
            "beta_b": 0.50,
            "p_vbn": 0.20,
            "p_as": 0.10,
            "p_sw_like": 0.15,
        },
        output_dir=output_dir,
        cell_numbers=(30, 30),
    )


def decoded_point_to_dict(
    point: HBNMVPDecodedPoint | HBNExtendedDecodedPoint,
) -> Dict[str, float]:
    return {key: float(value) for key, value in asdict(point).items()}
