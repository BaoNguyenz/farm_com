"""
Unit tests for Phosphorus-Carbon Mycorrhizal Barter Engine.
"""

from backend.core.phosphorus_mycorrhizal_barter import PhosphorusMycorrhizalBarterEngine


def test_mycorrhizal_optimal_p_barter():
    """Moderate soil P (22 ppm) sustains active AMF phosphorus barter."""
    engine = PhosphorusMycorrhizalBarterEngine()
    res = engine.evaluate_barter(soil_available_p_ppm=22.0, plant_carbon_export_g_day=1.8)
    assert res.symbiosis_active is True
    assert res.amf_phosphorus_delivered_mg_day > 35.0
    assert res.synthetic_p_reduction_pct >= 40.0
    assert res.status == "OPTIMAL_MYCORRHIZAL_P_BARTER"


def test_mycorrhizal_excess_p_suppression():
    """Excess soil P (> 45 ppm) suppresses AMF symbiosis."""
    engine = PhosphorusMycorrhizalBarterEngine()
    res = engine.evaluate_barter(soil_available_p_ppm=75.0, plant_carbon_export_g_day=1.8)
    assert res.symbiosis_active is False
    assert res.status == "HIGH_SOIL_P_SUPPRESSES_AMF_CUT_FERTILIZER"
