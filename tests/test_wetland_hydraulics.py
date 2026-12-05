"""
Unit test suite for Constructed Wetland Hydraulics Engine.
"""

from backend.core.wetland_hydraulics import WetlandHydraulicsEngine


def test_wetland_bod5_removal_and_hrt():
    """Verify 80 m2 reed bed achieves > 80% BOD5 removal at 6 m3/day."""
    engine = WetlandHydraulicsEngine()
    res = engine.simulate_wetland_bed(bed_area_m2=80.0, flow_m3_day=6.0, influent_bod5_mg_l=180.0)

    assert res.hydraulic_retention_days >= 3.0
    assert res.effluent_bod5_mg_l < 35.0
    assert res.bod_removal_pct >= 80.0
    assert res.clogging_risk is False


def test_hydraulic_overload_flags_clogging():
    """Verify excessive hydraulic loading rate (> 0.25 m/day) flags clogging risk."""
    engine = WetlandHydraulicsEngine()
    res = engine.simulate_wetland_bed(bed_area_m2=40.0, flow_m3_day=15.0)
    assert res.clogging_risk is True
    assert res.wetland_status == "WARNING_HYDRAULIC_OVERLOAD_CLOGGING"
