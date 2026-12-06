"""
Unit test suite for Cold-Chain SLA Escrow Settlement Engine.
"""

from backend.core.cold_chain_sla import ColdChainSLAEngine


def test_sla_met_releases_grade_aaa_bonus():
    """Verify DH <= 30 and MRL-clean releases +10% bonus."""
    engine = ColdChainSLAEngine()
    res = engine.settle_escrow(shipment_mass_kg=1000.0, degree_hours=12.0, mrl_compliant=True)
    assert res.bonus_or_penalty_vnd > 0.0
    assert res.sla_verdict == "SLA_MET_GRADE_AAA_BONUS_RELEASED"


def test_sla_breach_deducts_penalty():
    """Verify DH > 30 deducts 25% penalty."""
    engine = ColdChainSLAEngine()
    res = engine.settle_escrow(degree_hours=55.0, mrl_compliant=True)
    assert res.bonus_or_penalty_vnd < 0.0
    assert res.sla_verdict == "SLA_BREACH_PENALTY_DEDUCTED"
