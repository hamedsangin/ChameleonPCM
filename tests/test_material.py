import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import pytest
from chameleonpcm_core.material import (
    PCMProperties, generate_phase_change_idf_block, generate_base_material_idf_block,
    PCMDefinitionError,
)

BIOPCM = PCMProperties(
    name="BioPCM_25C",
    thickness_m=0.04,
    conductivity_w_mk=1.65,
    density_kg_m3=2250,
    specific_heat_j_kgk=2000,
    temp_coeff_w_mk2=0.0,
    temperatures_c=[18, 23, 25, 27, 32],
    enthalpies_j_kg=[0, 20000, 70000, 120000, 140000],
)


def test_idf_block_contains_name_and_is_terminated():
    block = generate_phase_change_idf_block(BIOPCM)
    assert block.startswith("MaterialProperty:PhaseChange,")
    assert "BioPCM_25C" in block
    last_line = block.rstrip().splitlines()[-1]
    assert ";" in last_line


def test_idf_block_point_count_matches_input():
    block = generate_phase_change_idf_block(BIOPCM)
    # one "Temperature {C}" comment per point
    assert block.count("Temperature {C}") == len(BIOPCM.temperatures_c)


def test_rejects_non_monotonic_enthalpy():
    bad = PCMProperties(
        name="Bad", thickness_m=0.03, conductivity_w_mk=1.0, density_kg_m3=1500,
        specific_heat_j_kgk=2000, temp_coeff_w_mk2=0.0,
        temperatures_c=[20, 25, 30], enthalpies_j_kg=[0, 50000, 40000],  # dips -> non-physical
    )
    with pytest.raises(PCMDefinitionError, match="monotonically"):
        generate_phase_change_idf_block(bad)


def test_rejects_mismatched_lengths():
    bad = PCMProperties(
        name="Bad", thickness_m=0.03, conductivity_w_mk=1.0, density_kg_m3=1500,
        specific_heat_j_kgk=2000, temp_coeff_w_mk2=0.0,
        temperatures_c=[20, 25, 30], enthalpies_j_kg=[0, 50000],
    )
    with pytest.raises(PCMDefinitionError, match="same length"):
        generate_phase_change_idf_block(bad)


def test_rejects_too_many_points():
    bad = PCMProperties(
        name="Bad", thickness_m=0.03, conductivity_w_mk=1.0, density_kg_m3=1500,
        specific_heat_j_kgk=2000, temp_coeff_w_mk2=0.0,
        temperatures_c=list(range(20, 37)), enthalpies_j_kg=list(range(17)),  # 17 points > 16 max
    )
    with pytest.raises(PCMDefinitionError, match="16 points"):
        generate_phase_change_idf_block(bad)


def test_empty_name_rejected():
    bad = PCMProperties(
        name="   ", thickness_m=0.03, conductivity_w_mk=1.0, density_kg_m3=1500,
        specific_heat_j_kgk=2000, temp_coeff_w_mk2=0.0,
        temperatures_c=[20, 30], enthalpies_j_kg=[0, 1000],
    )
    with pytest.raises(PCMDefinitionError, match="empty"):
        generate_phase_change_idf_block(bad)


def test_visible_absorptance_defaults_to_solar():
    p = PCMProperties(
        name="X", thickness_m=0.03, conductivity_w_mk=1.0, density_kg_m3=1500,
        specific_heat_j_kgk=2000, temp_coeff_w_mk2=0.0,
        temperatures_c=[20, 30], enthalpies_j_kg=[0, 1000], solar_absorptance=0.42,
    )
    assert p.visible_absorptance == 0.42


def test_base_material_block_well_formed():
    block = generate_base_material_idf_block(BIOPCM)
    assert block.startswith("Material,")
    last_line = block.rstrip().splitlines()[-1]
    assert ";" in last_line
    assert "BioPCM_25C" in block


def test_sorts_points_by_temperature():
    p = PCMProperties(
        name="Unsorted", thickness_m=0.03, conductivity_w_mk=1.0, density_kg_m3=1500,
        specific_heat_j_kgk=2000, temp_coeff_w_mk2=0.0,
        temperatures_c=[30, 20, 25], enthalpies_j_kg=[1000, 0, 500],
    )
    block = generate_phase_change_idf_block(p)
    idx20 = block.index("20,")
    idx25 = block.index("25,")
    idx30 = block.index("30,")
    assert idx20 < idx25 < idx30
