"""
Unit tests for Cryopreserved Germplasm Viability Engine.
"""

from backend.core.germplasm_viability import GermplasmViabilityEngine


def test_germplasm_optimal_vitrification_viability():
    """6.5% moisture at 120 C/min cooling yields >= 90% post-thaw viability."""
    engine = GermplasmViabilityEngine()
    res = engine.assess_viability(seed_moisture_pct=6.5, cooling_rate_c_min=120.0)
    assert res.cryo_viable is True
    assert res.post_thaw_viability_pct >= 90.0
    assert res.status == "HIGH_VIABILITY_CRYO_ACCESSION"


def test_germplasm_high_moisture_ice_crystallization():
    """High seed moisture (16%) causes lethal intracellular ice crystallization."""
    engine = GermplasmViabilityEngine()
    res = engine.assess_viability(seed_moisture_pct=16.0, cooling_rate_c_min=20.0)
    assert res.cryo_viable is False
    assert res.status == "ICE_CRYSTALLIZATION_RISK_REDRY"
