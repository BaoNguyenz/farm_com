"""
Unit tests for Struvite Phosphorus Crystallization Engine.
"""

from backend.core.struvite_crystallizer import StruviteCrystallizerEngine


def test_struvite_optimal_crystallization():
    """pH 8.6 and Mg:P 1.3 recovers > 80% phosphorus as slow-release struvite."""
    engine = StruviteCrystallizerEngine()
    res = engine.crystallize_struvite(reactor_ph=8.6, mg_p_molar_ratio=1.3, influent_po4_mg_l=420.0)
    assert res.crystallizer_optimal is True
    assert res.p_recovery_pct >= 80.0
    assert res.struvite_harvest_kg_day > 10.0
    assert res.status == "STRUVITE_CRYSTALLIZATION_OPTIMAL"


def test_struvite_suboptimal_ph_or_mg():
    """Low pH (7.2) and low Mg:P (0.7) drop recovery efficiency."""
    engine = StruviteCrystallizerEngine()
    res = engine.crystallize_struvite(reactor_ph=7.2, mg_p_molar_ratio=0.7)
    assert res.crystallizer_optimal is False
    assert res.status == "SUBOPTIMAL_SUPERSATURATION_DOSE_MG_NAOH"
