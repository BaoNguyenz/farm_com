"""
Unit tests for Diurnal Thermal Peak-Shaving & HVAC Shift Engine.
"""

from backend.core.diurnal_heat_shifter import DiurnalHeatShifterEngine


def test_diurnal_heat_shift_optimal():
    """50.8 kWh latent shift saves > 20 kWh/day grid electricity."""
    engine = DiurnalHeatShifterEngine()
    res = engine.compute_diurnal_shift(stored_latent_kwh=50.8, peak_temp_shaved_c=2.8)
    assert res.shift_effective is True
    assert res.grid_electricity_saved_kwh >= 20.0
    assert res.co2_avoided_kg_day > 10.0
    assert res.status == "DIURNAL_THERMAL_SHIFT_OPTIMAL"


def test_diurnal_heat_shift_low_reserve():
    """Small thermal reserve (10 kWh) falls below 15 kWh electrical shift."""
    engine = DiurnalHeatShifterEngine()
    res = engine.compute_diurnal_shift(stored_latent_kwh=10.0, peak_temp_shaved_c=0.5)
    assert res.shift_effective is False
    assert res.status == "LOW_THERMAL_SHIFT"
