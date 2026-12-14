"""
Unit tests for Low-Field NMR Soil Moisture Relaxometry Engine.
"""

from backend.core.nmr_soil_moisture import NMRSoilMoistureEngine


def test_nmr_mobile_water_optimal():
    """T2=68ms and 28.5% VWC with 22% clay yields > 18% plant-available capillary water."""
    engine = NMRSoilMoistureEngine()
    res = engine.analyze_nmr_t2(t2_mean_ms=68.0, total_vwc_pct=28.5, clay_fraction=0.22)
    assert res.plant_water_available is True
    assert res.mobile_capillary_water_pct >= 18.0
    assert res.status == "NMR_MOBILE_WATER_OPTIMAL"


def test_nmr_high_clay_low_mobile_water():
    """High clay content binds water, leaving mobile capillary water < 14%."""
    engine = NMRSoilMoistureEngine()
    res = engine.analyze_nmr_t2(t2_mean_ms=14.0, total_vwc_pct=20.0, clay_fraction=0.45)
    assert res.plant_water_available is False
    assert res.status == "LOW_MOBILE_CAPILLARY_WATER_IRRIGATE"
