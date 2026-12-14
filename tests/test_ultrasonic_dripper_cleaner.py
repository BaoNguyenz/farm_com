"""
Unit tests for 40 kHz Ultrasonic Dripper Biofilm Cleaner Engine.
"""

from backend.core.ultrasonic_dripper_cleaner import UltrasonicDripperCleanerEngine


def test_ultrasonic_cleaner_chlorine_free_success():
    """40 kHz at 22 W/L for 12 min detaches >= 80% biofilm safely."""
    engine = UltrasonicDripperCleanerEngine()
    res = engine.clean_manifold(frequency_khz=40.0, power_density_w_l=22.0, sonication_minutes=12.0)
    assert res.cavitation_safe is True
    assert res.biofilm_detachment_pct >= 80.0
    assert res.status == "BIOFILM_CLEARED_CHLORINE_FREE"


def test_ultrasonic_cleaner_erosion_risk():
    """Excessive power density (> 35 W/L) flags polymer erosion risk."""
    engine = UltrasonicDripperCleanerEngine()
    res = engine.clean_manifold(power_density_w_l=44.0)
    assert res.cavitation_safe is False
    assert res.status == "EXCESS_CAVITATION_EROSION_RISK"
