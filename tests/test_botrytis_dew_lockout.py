"""
Unit tests for Botrytis Dew-Point Margin Lockout Engine.
"""

from backend.core.botrytis_dew_lockout import BotrytisDewLockoutEngine


def test_botrytis_locked_out_at_65_rh():
    """65% RH at 18C provides > 6C dew-point margin locking out Botrytis."""
    engine = BotrytisDewLockoutEngine()
    res = engine.evaluate_lockout(air_temp_c=18.0, relative_humidity_pct=65.0)
    assert res.botrytis_locked_out is True
    assert res.dew_point_margin_c >= 3.5
    assert res.status == "BOTRYTIS_DEW_LOCKED_OUT_SAFE"


def test_botrytis_critical_leaf_wetness_at_94_rh():
    """94% RH collapses dew-point margin < 1.5C risking Botrytis."""
    engine = BotrytisDewLockoutEngine()
    res = engine.evaluate_lockout(air_temp_c=18.0, relative_humidity_pct=94.0)
    assert res.botrytis_locked_out is False
    assert res.status == "CRITICAL_LEAF_WETNESS_BOTRYTIS_RISK"
