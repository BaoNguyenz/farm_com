"""
Unit tests for Hollow-Fiber Membrane Ammonia Stripping Engine.
"""

from backend.core.ammonia_stripping_loop import AmmoniaStrippingLoopEngine


def test_ammonia_stripping_optimal_capture():
    """42C membrane contactor captures >= 80% TAN as (NH4)2SO4 fertilizer."""
    engine = AmmoniaStrippingLoopEngine()
    res = engine.strip_ammonia(digestate_tan_mg_l=1650.0, stripper_temp_c=42.0, flow_m3_day=12.0)
    assert res.emissions_abated is True
    assert res.nh3_capture_pct >= 85.0
    assert res.ammonium_sulfate_kg_day > 70.0
    assert res.status == "AMMONIA_STRIPPED_TO_AMMONIUM_SULFATE"


def test_ammonia_stripping_low_temp():
    """Cold digestate (22C) drops capture below 80%."""
    engine = AmmoniaStrippingLoopEngine()
    res = engine.strip_ammonia(stripper_temp_c=22.0)
    assert res.emissions_abated is False
    assert res.status == "LOW_TEMP_INCREASE_STRIPPER_HEAT"
