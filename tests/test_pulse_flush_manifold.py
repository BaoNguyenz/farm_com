"""
Unit tests for Hydraulic Pulse-Flush Manifold Engine.
"""

from backend.core.pulse_flush_manifold import PulseFlushManifoldEngine


def test_pulse_flush_restores_uniformity():
    """0.85 m/s scour velocity with 6 pulses restores CU >= 94%."""
    engine = PulseFlushManifoldEngine()
    res = engine.flush_laterals(scour_velocity_m_s=0.85, flush_pulses_count=6)
    assert res.uniformity_restored is True
    assert res.christiansen_uniformity_pct >= 94.0
    assert res.status == "DRIP_UNIFORMITY_RESTORED"


def test_pulse_flush_low_scour_velocity():
    """Low scour velocity (< 0.45 m/s) fails to restore CU."""
    engine = PulseFlushManifoldEngine()
    res = engine.flush_laterals(scour_velocity_m_s=0.25, flush_pulses_count=4)
    assert res.uniformity_restored is False
    assert res.status == "LOW_SCOUR_VELOCITY_DEPOSIT_RISK"
