"""
Unit tests for Lytic Bacteriophage Biocontrol Engine.
"""

from backend.core.bacteriophage_lytic import BacteriophageLyticEngine


def test_phage_cocktail_effective_moi():
    """MOI >= 10 achieves > 90% Ralstonia lysis while sparing 99.4% beneficial flora."""
    engine = BacteriophageLyticEngine()
    res = engine.dose_phage_cocktail(phage_titer_pfu_ml=1.5e8, pathogen_load_cfu_ml=5.0e6)
    assert res.cocktail_effective is True
    assert res.moi_ratio == 30.0
    assert res.wilt_bacteria_reduction_pct >= 95.0
    assert res.beneficial_flora_spared_pct >= 99.0
    assert res.status == "PHAGE_LYTIC_CLEARANCE_ANTIBIOTIC_FREE"


def test_phage_cocktail_low_moi_risk():
    """Low MOI (< 2.0) warns of pathogen outgrowth risk."""
    engine = BacteriophageLyticEngine()
    res = engine.dose_phage_cocktail(phage_titer_pfu_ml=1.0e6, pathogen_load_cfu_ml=5.0e6)
    assert res.cocktail_effective is False
    assert res.status == "LOW_MOI_PATHOGEN_OUTGROWTH_RISK"
