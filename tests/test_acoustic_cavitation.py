"""
Unit test suite for Acoustic Xylem Cavitation Engine.
"""

from backend.core.acoustic_cavitation import AcousticCavitationEngine


def test_intact_xylem_low_uae():
    """Verify 12 events/h yields < 10% PLC and intact hydraulics."""
    engine = AcousticCavitationEngine()
    res = engine.evaluate_cavitation(ultrasonic_events_per_hour=12)
    assert res.estimated_plc_pct < 10.0
    assert res.embolism_risk is False
    assert res.xylem_status == "XYLEM_HYDRAULICS_INTACT"


def test_high_uae_triggers_embolism_failure():
    """Verify 130 events/h exceeds 50% PLC critical embolism."""
    engine = AcousticCavitationEngine()
    res = engine.evaluate_cavitation(ultrasonic_events_per_hour=130)
    assert res.estimated_plc_pct >= 50.0
    assert res.embolism_risk is True
    assert res.xylem_status == "CRITICAL_XYLEM_EMBOLISM_FAILURE"
