"""
chameleonpcm-core
==================

Open-source scientific core of ChameleonPCM **v0.2** -- the version used in:

    Sangin, H., Haghighatnejad Chobari, K., Sangin, R., Bilardo, M.
    "A climate-adaptive multi-objective optimization framework for
    PCM-integrated office buildings using the ChameleonPCM plugin."

It reproduces exactly what the v0.2 Grasshopper components did (see the
``grasshopper_v0.2/`` folder of this repository for the original scripts),
as plain, tested Python with no Rhino/Grasshopper/Honeybee dependency.

Modules
-------
material   : EnergyPlus ``MaterialProperty:PhaseChange`` generation
             (temperature-dependent enthalpy curve, Eq. 1-2 of the paper).
idf_utils  : Safe, idempotent EnergyPlus IDF patching
             (forcing the Conduction Finite Difference algorithm).

Later ChameleonPCM releases (v1.x, "ChameleonPCM Pro") add further features
such as a PCM product library, melt/freeze cycle analysis and time-lag
analysis. Those are distributed separately and are not part of this package.
"""

from .material import (
    PCMProperties,
    PCMDefinitionError,
    generate_phase_change_idf_block,
    generate_base_material_idf_block,
    build_honeybee_energy_material,
)
from .idf_utils import set_heat_balance_algorithm, has_heat_balance_algorithm, IDFPatchResult

__all__ = [
    "PCMProperties",
    "PCMDefinitionError",
    "generate_phase_change_idf_block",
    "generate_base_material_idf_block",
    "build_honeybee_energy_material",
    "set_heat_balance_algorithm",
    "has_heat_balance_algorithm",
    "IDFPatchResult",
]

__version__ = "0.2.0"
