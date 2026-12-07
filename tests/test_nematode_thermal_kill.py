"""
Unit tests for Thermal Nematode & Weed-Seed Inactivation Engine.
"""

from backend.core.nematode_thermal_kill import NematodeThermalKillEngine


def test_nematode_thermal_kill_replaces_fumigant():
    """74.9C for 3.5 min achieves >= 95% nematode mortality."""
    engine = NematodeThermalKillEngine()
    res = engine.evaluate_thermal_kill(soil_temp_c=74.9, holding_minutes=3.5)
    assert res.methyl_bromide_replaced is True
    assert res.nematode_kill_pct >= 95.0
    assert res.status == "NEMATODE_FREE_FUMIGANT_REPLACED"


def test_nematode_thermal_kill_insufficient_dose():
    """Soil temperature < 45C yields zero thermal inactivation."""
    engine = NematodeThermalKillEngine()
    res = engine.evaluate_thermal_kill(soil_temp_c=38.0, holding_minutes=2.0)
    assert res.methyl_bromide_replaced is False
    assert res.nematode_kill_pct == 0.0
    assert res.status == "INSUFFICIENT_THERMAL_DOSE"
