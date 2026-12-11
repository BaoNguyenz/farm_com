"""
Unit tests for Quorum-Sensing (AHL Lactonase) Biofilm Disruption Engine.
"""

from backend.core.quorum_sensing_blocker import QuorumSensingBlockerEngine


def test_quorum_quenching_silences_virulence():
    """18 U/mL AHL lactonase cleaves 140 nM AHL below 15 nM threshold."""
    engine = QuorumSensingBlockerEngine()
    res = engine.quench_quorum(ahl_lactonase_u_ml=18.0, initial_ahl_nm=140.0)
    assert res.virulence_silenced is True
    assert res.residual_ahl_nm <= 15.0
    assert res.biofilm_disruption_pct >= 85.0
    assert res.status == "QUORUM_SIGNAL_SILENCED_BIOFILM_DISPERSED"


def test_quorum_quenching_insufficient_enzyme():
    """Low lactonase (3 U/mL) leaves residual AHL above 15 nM."""
    engine = QuorumSensingBlockerEngine()
    res = engine.quench_quorum(ahl_lactonase_u_ml=3.0, initial_ahl_nm=140.0)
    assert res.virulence_silenced is False
    assert res.status == "RESIDUAL_AHL_BOOST_LACTONASE"
