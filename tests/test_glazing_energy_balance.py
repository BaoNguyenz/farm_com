"""
Unit test suite for Greenhouse Glazing Energy Balance Engine.
"""

from backend.core.glazing_energy_balance import GlazingEnergyBalanceEngine


def test_electrochromic_cooling_and_water_savings():
    """Verify 400 m2 smart glazing blocks > 100 kW peak solar heat and saves water."""
    engine = GlazingEnergyBalanceEngine()
    res = engine.evaluate_cooling_savings(roof_area_m2=400.0, solar_irradiance_w_m2=820.0)

    assert res.solar_heat_blocked_kw > 100.0
    assert res.cooling_electricity_saved_kwh_day > 150.0
    assert res.evaporative_water_saved_l_day > 300.0
    assert res.energy_status == "HIGH_SOLAR_COOLING_SAVINGS"
