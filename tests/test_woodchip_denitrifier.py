"""
Unit tests for Woodchip Denitrifying Bioreactor Engine.
"""

from backend.core.woodchip_denitrifier import WoodchipDenitrifierEngine


def test_woodchip_denitrifier_eu_compliant():
    """10.5h HRT at 20C removes >= 75% NO3-N keeping effluent <= 11.3 mg/L."""
    engine = WoodchipDenitrifierEngine()
    res = engine.denitrify_runoff(influent_no3_n_mg_l=34.0, hydraulic_retention_hours=10.5, water_temp_c=20.0)
    assert res.eu_nitrate_compliant is True
    assert res.effluent_no3_n_mg_l <= 11.3
    assert res.status == "NITRATE_RUNOFF_DENITRIFIED_COMPLIANT"


def test_woodchip_denitrifier_short_hrt_noncompliant():
    """Short 2.0h HRT fails to bring high influent NO3-N below 11.3 mg/L."""
    engine = WoodchipDenitrifierEngine()
    res = engine.denitrify_runoff(influent_no3_n_mg_l=42.0, hydraulic_retention_hours=2.0)
    assert res.eu_nitrate_compliant is False
    assert res.status == "HIGH_EFFLUENT_NO3_INCREASE_HRT"
