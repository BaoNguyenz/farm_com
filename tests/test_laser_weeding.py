"""
Unit tests for Autonomous Laser Weed Meristem Ablation Engine.
"""

from backend.core.laser_weeding import LaserWeedingEngine


def test_laser_weeding_nominal_ablation():
    """150W / 180ms at 24mm clearance ablates weed meristem safely."""
    engine = LaserWeedingEngine()
    res = engine.ablate_weed(laser_power_w=150.0, pulse_duration_ms=180.0, weed_stem_diameter_mm=2.8, crop_clearance_mm=24.0)
    assert res.crop_safe is True
    assert res.ablation_efficiency_pct >= 85.0
    assert res.status == "MERISTEM_ABLATED_HERBICIDE_FREE"


def test_laser_weeding_crop_clearance_interlock():
    """Crop clearance < 12mm triggers optical safety interlock abort."""
    engine = LaserWeedingEngine()
    res = engine.ablate_weed(crop_clearance_mm=6.5)
    assert res.crop_safe is False
    assert res.ablation_efficiency_pct == 0.0
    assert res.status == "INTERLOCK_ABORT_CROP_TOO_CLOSE"
