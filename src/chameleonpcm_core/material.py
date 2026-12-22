"""
PCM material definition.

Implements the enthalpy-based PCM formulation used throughout the paper
(Section 2.3, Eq. 1-2):

    dH(T)/dt = div(k * grad(T))                         (1)
    H(T) = integral(Cp(T) dT) + L * f(T)                 (2)

EnergyPlus does not take H(T) directly: it takes a piecewise-linear
temperature/enthalpy curve via the ``MaterialProperty:PhaseChange`` object,
attached to a base ``Material`` (the host EnergyMaterial). This module
builds that object text from physically meaningful inputs, and validates
the enthalpy curve for monotonicity (a non-monotonic curve is a common,
silent source of unphysical EnergyPlus PCM results).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Sequence, Tuple


class PCMDefinitionError(ValueError):
    """Raised when the inputs to a PCM material definition are invalid."""


@dataclass
class PCMProperties:
    """Thermophysical + base-material inputs for one PCM layer.

    Parameters mirror EnergyPlus' ``Material`` + ``MaterialProperty:PhaseChange``
    objects. Only ``name``, ``thickness``, ``conductivity``, ``density``,
    ``specific_heat``, ``temp_coeff``, ``temperatures`` and ``enthalpies``
    are required; the rest fall back to the same EnergyPlus defaults used
    in the paper's reference model (ASHRAE 140 Case 600 constructions).
    """

    name: str
    thickness_m: float
    conductivity_w_mk: float
    density_kg_m3: float
    specific_heat_j_kgk: float
    temp_coeff_w_mk2: float
    temperatures_c: Sequence[float]
    enthalpies_j_kg: Sequence[float]
    roughness: str = "MediumRough"
    thermal_absorptance: float = 0.9
    solar_absorptance: float = 0.7
    visible_absorptance: Optional[float] = None

    def __post_init__(self) -> None:
        if self.visible_absorptance is None:
            self.visible_absorptance = self.solar_absorptance


def _clean_name(name: str) -> str:
    """Strip characters EnergyPlus IDF object names cannot contain."""
    cleaned = "".join(ch for ch in name.strip() if ch not in ",;!\n\r\t")
    if not cleaned:
        raise PCMDefinitionError("Material name is empty after cleaning.")
    return cleaned


def _validate_curve(temperatures: Sequence[float], enthalpies: Sequence[float]) -> Tuple[List[float], List[float]]:
    if len(temperatures) != len(enthalpies):
        raise PCMDefinitionError(
            f"temperatures ({len(temperatures)}) and enthalpies ({len(enthalpies)}) "
            "must have the same length."
        )
    if len(temperatures) < 2:
        raise PCMDefinitionError(
            "At least two temperature/enthalpy points are required to define a phase-change curve "
            "(EnergyPlus requires 4-16 points in practice)."
        )
    if len(temperatures) > 16:
        raise PCMDefinitionError("EnergyPlus MaterialProperty:PhaseChange allows at most 16 points.")

    pairs = sorted(zip(temperatures, enthalpies), key=lambda p: p[0])
    t_sorted = [p[0] for p in pairs]
    h_sorted = [p[1] for p in pairs]

    if len(set(t_sorted)) != len(t_sorted):
        raise PCMDefinitionError("Duplicate temperature points in the enthalpy curve.")

    for i in range(1, len(h_sorted)):
        if h_sorted[i] < h_sorted[i - 1]:
            raise PCMDefinitionError(
                "Enthalpy curve is not monotonically non-decreasing with temperature "
                f"(H({t_sorted[i]})={h_sorted[i]} < H({t_sorted[i - 1]})={h_sorted[i - 1]}). "
                "This violates the second law (dH/dT >= 0) and will produce unphysical "
                "EnergyPlus results."
            )
    return t_sorted, h_sorted


def _fmt(value: float, digits: int = 6) -> str:
    """Format a float without noisy trailing zeros (matches EnergyPlus IDF style)."""
    return f"%.{digits}g" % value


def generate_phase_change_idf_block(props: PCMProperties) -> str:
    """Build the ``MaterialProperty:PhaseChange`` IDF text block for ``props``.

    Raises
    ------
    PCMDefinitionError
        If any input is missing/invalid or the enthalpy curve is not
        physically monotonic.
    """
    name = _clean_name(props.name)
    t_sorted, h_sorted = _validate_curve(props.temperatures_c, props.enthalpies_j_kg)

    lines = [
        "MaterialProperty:PhaseChange,",
        f"  {name},  !- Name",
        f"  {_fmt(props.temp_coeff_w_mk2)},           !- Temperature coefficient, thermal conductivity (W/m K2)",
    ]
    n = len(t_sorted)
    for i, (t, h) in enumerate(zip(t_sorted, h_sorted)):
        sep = "," if i < n - 1 else ";"
        t_str = _fmt(t, 4)
        h_str = _fmt(h, 4)
        padding = " " * max(1, 13 - len(t_str))
        lines.append(f"  {t_str},{padding}!- Temperature {{C}}")
        lines.append(f"  {h_str}{sep}           !- Enthalpy at {t_str}C {{J/kg}}")
    return "\n".join(lines)


def generate_base_material_idf_block(props: PCMProperties) -> str:
    """Build the companion ``Material`` IDF block (the base/host layer)."""
    name = _clean_name(props.name)
    return "\n".join(
        [
            "Material,",
            f"  {name},                     !- Name",
            f"  {props.roughness},               !- Roughness",
            f"  {_fmt(props.thickness_m, 4)},                       !- Thickness {{m}}",
            f"  {_fmt(props.conductivity_w_mk, 4)},                       !- Conductivity {{W/m-K}}",
            f"  {_fmt(props.density_kg_m3, 4)},                     !- Density {{kg/m3}}",
            f"  {_fmt(props.specific_heat_j_kgk, 4)},                     !- Specific Heat {{J/kg-K}}",
            f"  {_fmt(props.thermal_absorptance)},                        !- Thermal Absorptance",
            f"  {_fmt(props.solar_absorptance)},                        !- Solar Absorptance",
            f"  {_fmt(props.visible_absorptance)};                       !- Visible Absorptance",
        ]
    )


def build_honeybee_energy_material(props: PCMProperties):
    """Optional convenience wrapper: build a ``honeybee_energy.material.opaque.EnergyMaterial``.

    This is the only function in the open core that touches Honeybee, and it
    is imported lazily so the rest of the package (and its test suite) has
    zero Rhino/Grasshopper/Honeybee dependency. Call it only from inside the
    Grasshopper/Honeybee environment.
    """
    try:
        from honeybee.typing import clean_ep_string
        from honeybee_energy.material.opaque import EnergyMaterial
    except ImportError as exc:  # pragma: no cover - exercised only inside Rhino
        raise ImportError(
            "build_honeybee_energy_material() requires honeybee + honeybee_energy, "
            "which are only available inside Rhino/Grasshopper. The rest of "
            "chameleonpcm_core.material has no such dependency."
        ) from exc

    return EnergyMaterial(
        clean_ep_string(props.name),
        props.thickness_m,
        props.conductivity_w_mk,
        props.density_kg_m3,
        props.specific_heat_j_kgk,
        props.roughness,
        props.thermal_absorptance,
        props.solar_absorptance,
        props.visible_absorptance,
    )
