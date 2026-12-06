"""
Unit test suite for Magnetic Leaf Turgor Patch Sensor Engine.
"""

from backend.core.leaf_turgor_patch import LeafTurgorPatchEngine


def test_optimal_leaf_turgor():
    """Verify Pp=32 kPa indicates healthy cell turgor > 0.5 MPa."""
    engine = LeafTurgorPatchEngine()
    res = engine.evaluate_leaf_turgor(patch_pressure_pp_kpa=32.0)

    assert res.estimated_cell_turgor_mpa > 0.5
    assert res.turgor_loss_risk is False
    assert res.irrigation_urgency == "OPTIMAL_LEAF_TURGOR"


def test_high_pp_triggers_irrigation_alert():
    """Verify Pp=90 kPa flags turgor loss and critical irrigation."""
    engine = LeafTurgorPatchEngine()
    res = engine.evaluate_leaf_turgor(patch_pressure_pp_kpa=90.0)
    assert res.turgor_loss_risk is True
    assert res.irrigation_urgency == "CRITICAL_WILTING_IRRIGATE_NOW"
