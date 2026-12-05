"""
Unit test suite for Soft-Gripper Harvesting Robot Kinematics Engine.
"""

from backend.core.soft_gripper_kinematics import SoftGripperKinematicsEngine


def test_gentle_soft_pick_below_bruising_threshold():
    """Verify 28 kPa pneumatic actuation yields < 15 kPa contact stress and > 800 picks/h."""
    engine = SoftGripperKinematicsEngine()
    res = engine.simulate_pick_cycle(pneumatic_pressure_kpa=28.0, contact_area_cm2=4.5)

    assert res.hertzian_contact_stress_kpa < 15.0
    assert res.bruising_risk is False
    assert res.picks_per_hour >= 800
    assert res.gripper_status == "GENTLE_SOFT_PICK_SAFE"


def test_excessive_grip_pressure_triggers_bruising():
    """Verify 55 kPa grip pressure exceeds 15 kPa bruising threshold."""
    engine = SoftGripperKinematicsEngine()
    res = engine.simulate_pick_cycle(pneumatic_pressure_kpa=55.0)
    assert res.bruising_risk is True
