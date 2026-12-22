import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import pytest
from chameleonpcm_core.idf_utils import set_heat_balance_algorithm, has_heat_balance_algorithm

def test_has_heat_balance_algorithm():
    assert has_heat_balance_algorithm("HeatBalanceAlgorithm,\n  ConductionFiniteDifference;\n") is True
    assert has_heat_balance_algorithm("Building,\n  X;\n") is False

def test_appends_when_missing():
    idf = "Building,\n  MyBuilding;\n"
    out = set_heat_balance_algorithm(idf)
    assert "ConductionFiniteDifference" in out
    assert out.count("HeatBalanceAlgorithm") == 1

def test_replaces_existing_block():
    idf = (
        "Building,\n  MyBuilding;\n\n"
        "HeatBalanceAlgorithm,\n    ConductionTransferFunction;\n\n"
        "Zone,\n  Zone1;\n"
    )
    out = set_heat_balance_algorithm(idf)
    assert "ConductionTransferFunction" not in out
    assert "ConductionFiniteDifference" in out
    assert "Zone1" in out  # rest of the file untouched

def test_idempotent():
    idf = "Building,\n  X;\n"
    once = set_heat_balance_algorithm(idf)
    twice = set_heat_balance_algorithm(once)
    assert once == twice
    assert twice.count("HeatBalanceAlgorithm") == 1

def test_rejects_unknown_algorithm():
    with pytest.raises(ValueError, match="Unknown HeatBalanceAlgorithm"):
        set_heat_balance_algorithm("Building,\n  X;\n", algorithm="MadeUpAlgorithm")

def test_replaces_multiline_block():
    idf = (
        "HeatBalanceAlgorithm,\n"
        "    ConductionTransferFunction,  !- Algorithm\n"
        "    20,                          !- Surface Temperature Upper Limit\n"
        "    0.002,                       !- Minimum Surface Convection Coefficient\n"
        "    200;                         !- Maximum Surface Convection Coefficient\n"
    )
    out = set_heat_balance_algorithm(idf)
    assert "ConductionFiniteDifference" in out
    assert "Surface Temperature Upper Limit" not in out
