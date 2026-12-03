"""
Unit test suite for Ex-Vitro Plantlet Acclimatization Engine.
"""

from backend.core.plantlet_acclimatization import PlantletAcclimatizationEngine


def test_optimal_ex_vitro_hardening_day_7():
    """Verify day 7 at 88% RH maintains low VPD and >95% survival."""
    engine = PlantletAcclimatizationEngine()
    res = engine.evaluate_hardening(hardening_day=7, chamber_rh_pct=88.0, chamber_temp_c=22.0)

    assert res.wilting_risk is False
    assert res.projected_survival_rate_pct >= 95.0
    assert res.hardening_status == "OPTIMAL_EX_VITRO_HARDENING"


def test_dry_air_day_1_triggers_wilting_risk():
    """Verify low RH (60%) on day 1 causes excessive VPD and wilting risk."""
    engine = PlantletAcclimatizationEngine()
    res = engine.evaluate_hardening(hardening_day=1, chamber_rh_pct=60.0, chamber_temp_c=24.0)

    assert res.wilting_risk is True
    assert res.projected_survival_rate_pct < 80.0
