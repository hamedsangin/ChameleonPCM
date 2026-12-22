"""
Small, well-tested text-level patches to EnergyPlus IDF files.

PCM simulation in EnergyPlus requires the ``HeatBalanceAlgorithm`` object to
be set to ``ConductionFiniteDifference`` (CondFD); the default
(``ConductionTransferFunction``) silently ignores ``MaterialProperty:PhaseChange``
objects with no error, which is a well-known footgun. ``set_heat_balance_algorithm``
makes this change idempotent and reports exactly what it did.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import Optional

_HBA_BLOCK_RE = re.compile(r"HeatBalanceAlgorithm\s*,.*?;", re.DOTALL | re.IGNORECASE)

_VALID_ALGORITHMS = {
    "ConductionTransferFunction",
    "MoisturePenetrationDepthConductionTransferFunction",
    "ConductionFiniteDifference",
    "CombinedHeatAndMoistureFiniteElement",
}


@dataclass
class IDFPatchResult:
    algorithm: str
    previous_block_found: bool
    output_path: str
    content: str


def has_heat_balance_algorithm(idf_text: str) -> bool:
    """True if ``idf_text`` already contains a ``HeatBalanceAlgorithm`` object."""
    return bool(_HBA_BLOCK_RE.search(idf_text))


def set_heat_balance_algorithm(
    idf_text: str,
    algorithm: str = "ConductionFiniteDifference",
) -> str:
    """Return ``idf_text`` with its ``HeatBalanceAlgorithm`` object set to ``algorithm``.

    Any existing ``HeatBalanceAlgorithm`` object is replaced in place
    (idempotent: running this twice gives the same result); if none exists,
    one is appended. Comment lines containing the literal text
    "HeatBalanceAlgorithm" (e.g. inside a ``!`` comment) are left alone
    because the regex only matches the object syntax (``HeatBalanceAlgorithm,`` ... ``;``).
    """
    if algorithm not in _VALID_ALGORITHMS:
        raise ValueError(f"Unknown HeatBalanceAlgorithm '{algorithm}'. Valid: {sorted(_VALID_ALGORITHMS)}")

    new_block = f"HeatBalanceAlgorithm,\n    {algorithm};"
    found = has_heat_balance_algorithm(idf_text)
    if found:
        return _HBA_BLOCK_RE.sub(new_block, idf_text)
    sep = "\n\n" if idf_text and not idf_text.endswith("\n\n") else ""
    return idf_text + sep + new_block + "\n"


def patch_idf_file(
    idf_file_path: str,
    algorithm: str = "ConductionFiniteDifference",
    output_suffix: str = "_updated",
) -> IDFPatchResult:
    """Read ``idf_file_path``, apply :func:`set_heat_balance_algorithm`, write ``*_updated.idf``.

    This is the file-based entry point used by the "Chameleon IDF Updater"
    Grasshopper component; the pure-text logic above is what is actually
    unit-tested.
    """
    with open(idf_file_path, "r", encoding="utf-8", errors="replace") as f:
        original = f.read()

    found = has_heat_balance_algorithm(original)
    updated = set_heat_balance_algorithm(original, algorithm)

    idf_dir, idf_name = os.path.split(idf_file_path)
    stem, ext = os.path.splitext(idf_name)
    output_path = os.path.join(idf_dir, f"{stem}{output_suffix}{ext or '.idf'}")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(updated)

    return IDFPatchResult(
        algorithm=algorithm,
        previous_block_found=found,
        output_path=output_path,
        content=updated,
    )
