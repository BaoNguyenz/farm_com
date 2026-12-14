"""
Unit tests for Incomplete Denitrification N2O Guard Engine.
"""

from backend.core.n2o_incomplete_guard import N2OIncompleteGuardEngine


def test_n2o_guard_complete_n2_safe():
    """ORP -125 mV and DO 0.35 mg/L achieve complete N2 reduction."""
    engine = N2OIncompleteGuardEngine()
    res = engine.check_n2o_safety(bioreactor_orp_mv=-125.0, dissolved_oxygen_mg_l=0.35)
    assert res.complete_n2_reduction is True
    assert res.n2o_emission_fraction_pct < 1.0
    assert res.status == "COMPLETE_N2_DENITRIFICATION_SAFE"


def test_n2o_guard_oxic_n2o_risk():
    """High DO (2.2 mg/L) and ORP > -50 mV triggers N2O off-gassing alert."""
    engine = N2OIncompleteGuardEngine()
    res = engine.check_n2o_safety(bioreactor_orp_mv=20.0, dissolved_oxygen_mg_l=2.2)
    assert res.complete_n2_reduction is False
    assert res.status == "INCOMPLETE_DENITRIFICATION_N2O_RISK"
