"""
Unit tests for Hydraulic Surge & Water-Hammer Guard Engine.
"""

from backend.core.surge_water_hammer_guard import SurgeWaterHammerGuardEngine


def test_surge_guard_soft_close_safe():
    """4.5s soft-close ramp keeps peak HDPE pressure well below 10 bar."""
    engine = SurgeWaterHammerGuardEngine()
    res = engine.assess_surge(flow_velocity_m_s=1.9, valve_closure_sec=4.5, static_pressure_bar=3.2)
    assert res.pipe_burst_safe is True
    assert res.total_peak_pressure_bar <= 10.0
    assert res.status == "SURGE_DAMPED_HDPE_SAFE"


def test_surge_guard_slam_closure_burst_risk():
    """Rapid 0.4s valve slam causes > 10 bar Joukowsky burst risk."""
    engine = SurgeWaterHammerGuardEngine()
    res = engine.assess_surge(flow_velocity_m_s=2.4, valve_closure_sec=0.4, static_pressure_bar=4.0)
    assert res.pipe_burst_safe is False
    assert res.status == "WATER_HAMMER_BURST_RISK_SLOW_VALVE"
