"""
Unit test suite for Slow Biomass Pyrolysis Biochar Reactor Engine.
"""

from backend.core.pyrolysis_biochar import PyrolysisBiocharEngine


def test_500c_slow_pyrolysis_ebc_certified():
    """Verify 500°C pyrolysis of 200 kg crop stalks yields EBC-certified biochar (H/C < 0.7)."""
    engine = PyrolysisBiocharEngine()
    res = engine.simulate_pyrolysis(dry_biomass_input_kg=200.0, pyrolysis_temp_c=500.0)

    assert 55.0 <= res.biochar_yield_kg <= 75.0
    assert res.h_c_org_molar_ratio < 0.70
    assert res.ebc_certified_permanent is True
    assert res.reactor_status == "EBC_PERMANENT_BIOCHAR_PRODUCED"


def test_low_temp_350c_fails_ebc_permanence():
    """Verify 350°C torrefaction yields H/C >= 0.70 and fails EBC permanence."""
    engine = PyrolysisBiocharEngine()
    res = engine.simulate_pyrolysis(pyrolysis_temp_c=350.0)
    assert res.ebc_certified_permanent is False
    assert res.reactor_status == "TORREFACTION_LOW_PERMANENCE"
