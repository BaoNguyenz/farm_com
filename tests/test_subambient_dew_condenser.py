"""
Unit tests for Sub-Ambient Radiative Dew Condenser Engine.
"""

from backend.core.subambient_dew_condenser import SubambientDewCondenserEngine


def test_dew_condenser_active_below_dewpoint():
    """Panel at 16.5C below 20.8C dewpoint harvests > 80L across 150 m2."""
    engine = SubambientDewCondenserEngine()
    res = engine.harvest_dew(panel_surface_temp_c=16.5, dew_point_temp_c=20.8, condenser_area_m2=150.0)
    assert res.dew_harvesting_active is True
    assert res.total_harvested_liters >= 80.0
    assert res.status == "SUBAMBIENT_DEW_HARVESTING_ACTIVE"


def test_dew_condenser_inactive_above_dewpoint():
    """Panel warmer than dewpoint produces zero condensation."""
    engine = SubambientDewCondenserEngine()
    res = engine.harvest_dew(panel_surface_temp_c=24.0, dew_point_temp_c=19.0)
    assert res.dew_harvesting_active is False
    assert res.total_harvested_liters == 0.0
    assert res.status == "ABOVE_DEWPOINT_NO_CONDENSATION"
