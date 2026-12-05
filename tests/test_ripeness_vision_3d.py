"""
Unit test suite for 3D Stereovision Ripeness Grading Engine.
"""

from backend.core.ripeness_vision_3d import RipenessVision3DEngine


def test_ripe_strawberry_harvest_ready():
    """Verify high CIE Lab a* (34) and 92% red coverage classifies HARVEST_READY."""
    engine = RipenessVision3DEngine()
    res = engine.evaluate_fruit_target(cie_lab_a_star=34.0, red_surface_coverage_pct=92.0)

    assert res.estimated_brix_pct >= 10.0
    assert res.harvest_ready is True
    assert res.vision_status == "HARVEST_READY_RIPE_GRADE_A"


def test_unripe_fruit_left_on_vine():
    """Verify green/unripe berry (50% red) is left on vine."""
    engine = RipenessVision3DEngine()
    res = engine.evaluate_fruit_target(cie_lab_a_star=12.0, red_surface_coverage_pct=50.0)
    assert res.harvest_ready is False
    assert res.vision_status == "UNRIPE_LEAVE_ON_VINE"
