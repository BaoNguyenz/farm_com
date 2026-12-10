"""
Unit tests for Sodium Adsorption Ratio (SAR) Remediation Engine.
"""

from backend.core.sodium_sar_remediation import SodiumSARRemediationEngine


def test_sar_flocculated_safe_soil():
    """SAR <= 6.0 requires zero gypsum and maintains high infiltration."""
    engine = SodiumSARRemediationEngine()
    res = engine.remediate_sodic_soil(na_meq_l=12.0, ca_mg_meq_l=16.0)
    assert res.sodic_dispersion_safe is True
    assert res.sar_index <= 6.0
    assert res.gypsum_dose_kg_ha == 0.0
    assert res.status == "SOIL_STRUCTURE_FLOCCULATED_SAFE"


def test_sar_sodic_dispersion_gypsum_dose():
    """High Na+ / low Ca2+ triggers sodic dispersion and gypsum prescription."""
    engine = SodiumSARRemediationEngine()
    res = engine.remediate_sodic_soil(na_meq_l=28.0, ca_mg_meq_l=6.0)
    assert res.sodic_dispersion_safe is False
    assert res.sar_index > 10.0
    assert res.gypsum_dose_kg_ha > 0.0
    assert res.status == "SODIC_CLAY_DISPERSION_APPLY_GYPSUM"
