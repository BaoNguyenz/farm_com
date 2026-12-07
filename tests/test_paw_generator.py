"""
Unit tests for Dielectric Barrier Discharge PAW Generator.
"""

from backend.core.paw_generator import PAWGeneratorEngine


def test_paw_nominal_sanitation_grade():
    """Nominal 180W / 15min / 20L produces sanitation-grade RONS safely."""
    engine = PAWGeneratorEngine()
    res = engine.activate_water(discharge_power_w=180.0, treatment_time_min=15.0, water_volume_l=20.0)
    assert res.h2o2_mg_l > 10.0
    assert res.no3_mg_l > 30.0
    assert res.orp_mv >= 400.0
    assert res.safe_for_foliar_spray is True
    assert res.status in ("PAW_READY_SANITATION_GRADE", "PAW_MILD_FERTIGATION_GRADE")


def test_paw_over_activation_requires_dilution():
    """Extreme power/duration drops pH and spikes H2O2 requiring dilution."""
    engine = PAWGeneratorEngine()
    res = engine.activate_water(discharge_power_w=600.0, treatment_time_min=45.0, water_volume_l=10.0)
    assert res.safe_for_foliar_spray is False
    assert res.status == "DILUTION_REQUIRED_HIGH_RONS"
