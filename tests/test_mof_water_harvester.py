"""
Unit test suite for MOF-303 Solar Atmospheric Water Harvester Engine.
"""

from backend.core.mof_water_harvester import MOFWaterHarvesterEngine


def test_mof303_arid_rh_solar_desorption():
    """Verify 25 kg MOF-303 bed harvests > 6 L even at 40% RH using 82°C solar heat."""
    engine = MOFWaterHarvesterEngine()
    res = engine.simulate_mof_cycle(mof_bed_mass_kg=25.0, ambient_rh_pct=40.0, solar_desorption_temp_c=82.0)

    assert res.specific_uptake_g_per_g >= 0.33
    assert res.water_produced_liters_per_cycle >= 6.0
    assert res.harvester_status == "SOLAR_DESORPTION_HARVESTING"


def test_low_desorption_temp_halts_recovery():
    """Verify insufficient solar heat (< 55°C) yields zero condensed water."""
    engine = MOFWaterHarvesterEngine()
    res = engine.simulate_mof_cycle(solar_desorption_temp_c=50.0)
    assert res.water_produced_liters_per_cycle == 0.0
    assert res.harvester_status == "LOW_DESORPTION_TEMP"
