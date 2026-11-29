"""
Unit test suite for Greenhouse Ground-Source Heat Pump Engine.
"""

from backend.core.greenhouse_heat_pump import GreenhouseHeatPumpEngine


def test_gshp_nocturnal_frost_protection_cop():
    """Verify GSHP achieves COP > 3.5 and >70% electricity savings vs resistive heating."""
    engine = GreenhouseHeatPumpEngine()
    res = engine.evaluate_nocturnal_heating(
        outside_temp_c=4.0,
        target_greenhouse_temp_c=14.0,
        source_fluid_temp_c=12.0,
        supply_air_temp_c=35.0,
    )

    assert res.greenhouse_heat_loss_w == 11500.0
    assert res.heat_pump_cop >= 3.5
    assert res.compressor_power_w < 3500.0
    assert res.electricity_savings_pct >= 70.0
    assert res.frost_protected is True


def test_warm_night_zero_heating_load():
    """Verify zero heating power when outside temperature meets or exceeds target."""
    engine = GreenhouseHeatPumpEngine()
    res = engine.evaluate_nocturnal_heating(outside_temp_c=18.0, target_greenhouse_temp_c=14.0)
    assert res.greenhouse_heat_loss_w == 0.0
    assert res.compressor_power_w == 0.0
