"""
Unit test suite for Green Hydrogen PEM Water Electrolyzer Engine.
"""

from backend.core.hydrogen_electrolyzer import HydrogenElectrolyzerEngine


def test_solar_surplus_electrolysis_yield():
    """Verify 12 kW surplus for 4 hours produces H2, 8x O2 byproduct, and raises tank pressure."""
    engine = HydrogenElectrolyzerEngine()
    res = engine.run_electrolysis(surplus_solar_kw=12.0, duration_hours=4.0, current_h2_stored_kg=8.0)

    assert res.h2_produced_kg > 0.8
    assert abs(res.o2_byproduct_kg - res.h2_produced_kg * 8.0) < 0.1
    assert res.tank_pressure_bar > 110.0
    assert res.electrolyzer_status == "ELECTROLYZING_GREEN_H2"


def test_low_solar_standby():
    """Verify electrolyzer enters standby when solar surplus < 1 kW."""
    engine = HydrogenElectrolyzerEngine()
    res = engine.run_electrolysis(surplus_solar_kw=0.4, duration_hours=2.0, current_h2_stored_kg=10.0)
    assert res.h2_produced_kg == 0.0
    assert res.electrolyzer_status == "STANDBY_LOW_SOLAR_SURPLUS"
