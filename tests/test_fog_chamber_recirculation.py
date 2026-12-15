"""
Unit tests for Fog Chamber Condensate Recirculation Engine.
"""

from backend.core.fog_chamber_recirculation import FogChamberRecirculationEngine


def test_fog_recirculation_closed_loop():
    """82% condensate recovery with 0.08 mS/cm EC drift achieves >= 95% water savings."""
    engine = FogChamberRecirculationEngine()
    res = engine.evaluate_recirculation(atomized_l_day=180.0, condensate_recovery_pct=82.0, ec_drift_ms_cm=0.08)
    assert res.loop_closed is True
    assert res.water_saved_vs_soil_pct >= 95.0
    assert res.status == "CLOSED_LOOP_FOGPONICS_95PCT_SAVED"


def test_fog_recirculation_ec_drift_alarm():
    """High EC drift (0.45 mS/cm) flags sump rebalance."""
    engine = FogChamberRecirculationEngine()
    res = engine.evaluate_recirculation(ec_drift_ms_cm=0.45)
    assert res.loop_closed is False
    assert res.status == "RECIRCULATION_DRIFT_REBALANCE_SUMP"
