"""
Unit tests for Photo-Oxidative ROS & Antioxidant Guard Engine.
"""

from backend.core.photooxidative_ros_guard import PhotooxidativeROSGuardEngine


def test_ros_guard_homeostasis():
    """Low UPE (68) and high Fv/Fm (0.811) keep chloroplast safe with 0% shade."""
    engine = PhotooxidativeROSGuardEngine()
    res = engine.evaluate_ros_guard(photon_flux_cps_cm2=68.0, fv_fm_ratio=0.811)
    assert res.chloroplast_safe is True
    assert res.shade_curtain_pct == 0.0
    assert res.status == "CHLOROPLAST_ROS_HOMEOSTASIS"


def test_ros_guard_mitigation_triggered():
    """High UPE (230) and low Fv/Fm (0.64) trigger shade & ascorbate dosing."""
    engine = PhotooxidativeROSGuardEngine()
    res = engine.evaluate_ros_guard(photon_flux_cps_cm2=230.0, fv_fm_ratio=0.64)
    assert res.chloroplast_safe is False
    assert res.shade_curtain_pct > 25.0
    assert res.foliar_ascorbate_dose_g_l > 0.5
    assert res.status == "ROS_MITIGATION_SHADE_AND_ANTIOXIDANT"
