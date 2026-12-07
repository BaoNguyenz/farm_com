"""
Unit tests for Ultrafine Oxygen Nanobubble Generator.
"""

from backend.core.nanobubble_oxygen import NanobubbleOxygenEngine


def test_nanobubble_nominal_supersaturation():
    """Nominal 2.4 L/min O2 at 4.2 bar generates stable <200nm supersaturated nanobubbles."""
    engine = NanobubbleOxygenEngine()
    res = engine.generate_nanobubbles(oxygen_flow_l_min=2.4, water_flow_l_min=40.0, pump_pressure_bar=4.2)
    assert res.nanobubble_stable is True
    assert res.bubble_diameter_nm <= 200.0
    assert res.dissolved_oxygen_mg_l >= 22.0
    assert res.status == "NANOBUBBLE_SUPERSATURATED_OPTIMAL"


def test_nanobubble_low_pressure_coalescence_risk():
    """Low pressure + excess gas causes coarse bubble coalescence."""
    engine = NanobubbleOxygenEngine()
    res = engine.generate_nanobubbles(oxygen_flow_l_min=6.0, water_flow_l_min=20.0, pump_pressure_bar=1.2)
    assert res.nanobubble_stable is False
    assert res.status == "COALESCENCE_RISK_INCREASE_PRESSURE"
