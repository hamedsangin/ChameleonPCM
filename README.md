<p align="center"><img src="docs/banner.png" alt="ChameleonPCM" width="720"></p>

# ChameleonPCM

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25529229.svg)](https://doi.org/10.5281/zenodo.25529229)

**Phase Change Materials (PCM) for EnergyPlus, inside Grasshopper with Honeybee / Ladybug Tools.**

ChameleonPCM turns PCM datasheet values into EnergyPlus-ready definitions
(`MaterialProperty:PhaseChange`) and prepares the simulation so EnergyPlus actually
models the phase change (Conduction Finite Difference algorithm). No manual IDF editing.

## Get the plugin

| Version | What you get | Where |
|---|---|---|
| **ChameleonPCM Pro 1.x** (Windows + Mac, Rhino 8 and later) | PCM Material, PCM IDF Updater, **PCM product library**, **datasheet → enthalpy curve**, **melt/freeze cycle counter** with phase reversibility, **time lag & decrement factor** | Rhino → `PackageManager` → search **chameleonpcm** · [food4Rhino](https://www.food4rhino.com/en/app/chameleonpcm) |
| **ChameleonPCM 0.2** (open source, MIT) | PCM Material + IDF Updater — the version used in the paper below | This repository · [food4Rhino](https://www.food4rhino.com/en/app/chameleonpcm) |

Pro features need a token, free during the launch period:
**https://hamedsangin.cv/chameleonpcm**

## This repository: ChameleonPCM v0.2, open source

The exact version used in:

> Sangin, H., Haghighatnejad Chobari, K., Sangin, R., Bilardo, M. (2026).
> *A climate-adaptive multi-objective optimization framework for
> PCM-integrated office buildings using the ChameleonPCM plugin.*

| Path | What it is |
|---|---|
| `grasshopper_v0.2/` | The two original v0.2 Grasshopper (GHPython 3) components as shipped: **PCM Material** and **IDF Updater**. |
| `src/chameleonpcm_core/material.py` | The same PCM logic as plain Python: a validated EnergyPlus `MaterialProperty:PhaseChange` block from a temperature–enthalpy curve (Eq. 1–2 of the paper). Rejects unphysical (decreasing) curves. |
| `src/chameleonpcm_core/idf_utils.py` | Sets `HeatBalanceAlgorithm` to `ConductionFiniteDifference` in an IDF. EnergyPlus ignores PCM without it. |
| `tests/` | 15 automated tests. |

The Python package has **no dependency on Rhino, Grasshopper or Honeybee**.

```bash
pip install -e ".[dev]"
pytest -q
```

```python
from chameleonpcm_core import PCMProperties, generate_phase_change_idf_block

props = PCMProperties(
    name="BioPCM_25C", thickness_m=0.04, conductivity_w_mk=1.65,
    density_kg_m3=2250, specific_heat_j_kgk=2000, temp_coeff_w_mk2=0.0,
    temperatures_c=[-20, 20, 25, 100],
    enthalpies_j_kg=[0.01, 33400, 133400, 283400],
)
print(generate_phase_change_idf_block(props))
```

## Citation

Please cite the paper and this software (DOI on the Zenodo badge / `CITATION.cff`).

## License

ChameleonPCM v0.2 in this repository: MIT (see `LICENSE`).
ChameleonPCM Pro 1.x is distributed separately under its own license.
