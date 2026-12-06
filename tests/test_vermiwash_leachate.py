"""
Unit test suite for Vermiwash Liquid Leachate Engine.
"""

from backend.core.vermiwash_leachate import VermiwashLeachateEngine


def test_vermiwash_1_to_10_dilution_safe():
    """Verify 1:10 dilution lowers EC to <= 1.2 mS/cm for safe foliar spraying."""
    engine = VermiwashLeachateEngine()
    res = engine.evaluate_vermiwash(raw_vermiwash_liters=45.0, raw_ec_ms_cm=6.2, dilution_factor=10)

    assert res.diluted_ec_ms_cm <= 1.2
    assert res.diluted_spray_liters == 450.0
    assert res.safe_for_foliar_spray is True
