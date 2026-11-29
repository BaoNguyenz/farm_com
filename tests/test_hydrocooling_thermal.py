"""
Unit test suite for Post-Harvest Hydrocooling Thermodynamics Engine.
"""

from backend.core.hydrocooling_thermal import HydrocoolingThermalEngine


def test_seven_eighths_cooling_time_and_final_pulp():
    """Verify hydrocooling removes >= 87.5% of field heat at t >= t_7/8."""
    engine = HydrocoolingThermalEngine()
    res = engine.simulate_hydrocooling(
        produce_mass_kg=500.0,
        initial_pulp_temp_c=25.0,
        water_temp_c=1.0,
        immersion_time_min=26.0,
    )

    assert 20.0 <= res.seven_eighths_cooling_time_min <= 28.0
    assert res.final_pulp_temp_c <= 4.5
    assert res.field_heat_removed_pct >= 87.5
    assert res.thermal_heat_removed_kwh > 10.0
    assert res.chiller_electricity_kwh < res.thermal_heat_removed_kwh


def test_short_immersion_leaves_residual_field_heat():
    """Verify short immersion time removes less field heat than t_7/8."""
    engine = HydrocoolingThermalEngine()
    short = engine.simulate_hydrocooling(immersion_time_min=8.0)
    full = engine.simulate_hydrocooling(immersion_time_min=30.0)

    assert short.final_pulp_temp_c > full.final_pulp_temp_c
    assert short.field_heat_removed_pct < full.field_heat_removed_pct
