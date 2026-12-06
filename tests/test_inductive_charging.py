"""
Unit test suite for Resonant Inductive Wireless Charging Engine.
"""

from backend.core.inductive_charging import InductiveChargingEngine


def test_aligned_inductive_pad_high_efficiency():
    """Verify 1.5 cm offset and 4 cm gap achieves > 84% wireless transfer efficiency."""
    engine = InductiveChargingEngine()
    res = engine.evaluate_wireless_transfer(transmitter_power_w=650.0, lateral_misalignment_cm=1.5, air_gap_cm=4.0)

    assert res.transfer_efficiency_pct >= 84.0
    assert res.delivered_power_w > 540.0
    assert res.charge_status == "RESONANT_CHARGING_OPTIMAL"


def test_large_misalignment_triggers_reposition():
    """Verify 12 cm misalignment drops efficiency and requests vehicle repositioning."""
    engine = InductiveChargingEngine()
    res = engine.evaluate_wireless_transfer(lateral_misalignment_cm=12.0)
    assert res.charge_status == "REPOSITION_VEHICLE_COIL_MISALIGNED"
