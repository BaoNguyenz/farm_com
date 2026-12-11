"""
Unit tests for Circular NPK Nutrient Recovery Ledger Engine.
"""

from backend.core.circular_npk_ledger import CircularNPKLedgerEngine


def test_circular_npk_zero_discharge():
    """11 kg/d struvite + 84 kg/d (NH4)2SO4 achieves >= 80% eutrophication offset."""
    engine = CircularNPKLedgerEngine()
    res = engine.compute_npk_balance(struvite_harvest_kg_day=11.0, ammonium_sulfate_kg_day=84.0)
    assert res.zero_discharge_compliant is True
    assert res.mineral_p_replaced_kg_day > 1.0
    assert res.mineral_n_replaced_kg_day > 15.0
    assert res.status == "CIRCULAR_NPK_ZERO_DISCHARGE"


def test_circular_npk_partial_recovery():
    """Low recovery rates fall below zero-discharge compliance."""
    engine = CircularNPKLedgerEngine()
    res = engine.compute_npk_balance(struvite_harvest_kg_day=1.0, ammonium_sulfate_kg_day=10.0)
    assert res.zero_discharge_compliant is False
    assert res.status == "PARTIAL_NUTRIENT_RECOVERY"
