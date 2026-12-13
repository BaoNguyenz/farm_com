"""
Unit tests for Sub-Surface Capillary Wick Irrigation Engine.
"""

from backend.core.capillary_wick_irrigation import CapillaryWickIrrigationEngine


def test_capillary_wick_zero_pump_equilibrium():
    """14 cm wick lift satisfies 4.8 mm/day ET demand with 0.0 kWh pump energy."""
    engine = CapillaryWickIrrigationEngine()
    res = engine.deliver_capillary_water(wick_lift_height_cm=14.0, crop_et_demand_mm_day=4.8)
    assert res.wick_hydrated is True
    assert res.pump_energy_kwh_day == 0.0
    assert res.water_use_efficiency_pct >= 94.0
    assert res.status == "ZERO_PUMP_CAPILLARY_EQUILIBRIUM"


def test_capillary_wick_excess_lift_height():
    """Excessive 30 cm lift starves crop ET demand."""
    engine = CapillaryWickIrrigationEngine()
    res = engine.deliver_capillary_water(wick_lift_height_cm=30.0, crop_et_demand_mm_day=5.5)
    assert res.wick_hydrated is False
    assert res.status == "WICK_LIFT_TOO_HIGH_RAISE_TROUGH"
