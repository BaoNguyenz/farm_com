"""
Unit tests for Hailstone Kinetic Impact & Roof Shielding Engine.
"""

from backend.core.hail_kinetic_shield import HailKineticShieldEngine


def test_hail_shield_deploys_on_large_hail():
    """18mm hail triggers automated shield deployment and protects glazing."""
    engine = HailKineticShieldEngine()
    res = engine.assess_hail_impact(hail_diameter_mm=18.0, impacts_per_m2_min=45, shield_armed=True)
    assert res.shield_deployed is True
    assert res.glazing_intact is True
    assert res.status == "HAIL_SHIELD_DEPLOYED_GLAZING_PROTECTED"


def test_hail_unarmed_severe_fracture_risk():
    """Large hail (35mm) with unarmed shield flags glazing fracture risk."""
    engine = HailKineticShieldEngine()
    res = engine.assess_hail_impact(hail_diameter_mm=35.0, impacts_per_m2_min=60, shield_armed=False)
    assert res.shield_deployed is False
    assert res.glazing_intact is False
    assert res.status == "CRITICAL_HAIL_GLAZING_FRACTURE_RISK"
