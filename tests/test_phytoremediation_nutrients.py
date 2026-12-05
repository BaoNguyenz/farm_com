"""
Unit test suite for Macrophyte Phytoremediation & Nutrient Recovery Engine.
"""

from backend.core.phytoremediation_nutrients import PhytoremediationNutrientsEngine


def test_nitrate_and_phosphate_polishing_compliant():
    """Verify 3.5-day HRT strips nitrate <= 15 mg/L and phosphate <= 4 mg/L."""
    engine = PhytoremediationNutrientsEngine()
    res = engine.evaluate_nutrient_stripping(influent_nitrate_mg_l=45.0, influent_phosphate_mg_l=8.0, hrt_days=3.5)

    assert res.effluent_nitrate_mg_l <= 15.0
    assert res.effluent_phosphate_mg_l <= 4.0
    assert res.effluent_reuse_compliant is True
    assert res.remediation_status == "REUSE_COMPLIANT_EFFLUENT"


def test_short_hrt_requires_polishing():
    """Verify short 0.5-day HRT fails nutrient discharge limits."""
    engine = PhytoremediationNutrientsEngine()
    res = engine.evaluate_nutrient_stripping(influent_nitrate_mg_l=60.0, hrt_days=0.5)
    assert res.effluent_reuse_compliant is False
    assert res.remediation_status == "POLISHING_STAGE_REQUIRED"
