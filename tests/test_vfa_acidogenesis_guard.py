"""
Unit tests for VFA Acidogenesis & Methanogen Inhibition Guard Engine.
"""

from backend.core.vfa_acidogenesis_guard import VFAAcidogenesisGuardEngine


def test_vfa_guard_butyrate_optimal():
    """pH 5.5 and butyrate/acetate 1.85 sustains optimal bio-H2 pathway."""
    engine = VFAAcidogenesisGuardEngine()
    res = engine.guard_acidogenesis(broth_ph=5.5, butyrate_acetate_ratio=1.85)
    assert res.methanogens_suppressed is True
    assert res.vfa_pathway_optimal is True
    assert res.status == "BUTYRATE_H2_PATHWAY_OPTIMAL"


def test_vfa_guard_methanogen_takeover():
    """pH > 6.2 allows H2-consuming methanogen takeover."""
    engine = VFAAcidogenesisGuardEngine()
    res = engine.guard_acidogenesis(broth_ph=6.8, butyrate_acetate_ratio=1.5)
    assert res.methanogens_suppressed is False
    assert res.status == "METHANOGEN_TAKEOVER_RISK_LOWER_PH"
