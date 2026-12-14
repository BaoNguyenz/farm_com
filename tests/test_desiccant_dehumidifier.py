"""
Unit tests for Solar-Thermal Liquid-Desiccant Dehumidifier Engine.
"""

from backend.core.desiccant_dehumidifier import DesiccantDehumidifierEngine


def test_desiccant_dehumidifier_rh_locked_safe():
    """64C solar regeneration drops 91% RH down to <= 75% safely."""
    engine = DesiccantDehumidifierEngine()
    res = engine.dehumidify_air(inlet_rh_pct=91.0, solar_regen_temp_c=64.0)
    assert res.humidity_controlled is True
    assert res.outlet_rh_pct <= 75.0
    assert res.compressor_kwh_saved_pct >= 65.0
    assert res.status == "DESICCANT_RH_LOCKED_SAFE"


def test_desiccant_dehumidifier_low_regen_temp():
    """Low regeneration temp (40C) fails to pull 92% RH below 75%."""
    engine = DesiccantDehumidifierEngine()
    res = engine.dehumidify_air(inlet_rh_pct=92.0, solar_regen_temp_c=40.0)
    assert res.humidity_controlled is False
    assert res.status == "LOW_REGEN_TEMP_RESIDUAL_HUMIDITY"
