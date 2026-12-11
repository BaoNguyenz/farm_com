"""
Unit tests for Electrostatic Fog Harvesting Mesh Engine.
"""

from backend.core.electrostatic_fog_mesh import ElectrostaticFogMeshEngine


def test_electrostatic_fog_optimal_harvest():
    """20 kV corona charge boosts capture efficiency > 70% safely."""
    engine = ElectrostaticFogMeshEngine()
    res = engine.harvest_fog(corona_voltage_kv=20.0, fog_lwc_g_m3=0.45, wind_speed_m_s=3.2)
    assert res.spark_safe is True
    assert res.collection_efficiency_pct >= 70.0
    assert res.harvested_water_l_m2_day >= 80.0
    assert res.status == "ELECTROSTATIC_FOG_HARVEST_OPTIMAL"


def test_electrostatic_fog_sparkover_risk():
    """Voltage > 26 kV triggers corona sparkover safety alert."""
    engine = ElectrostaticFogMeshEngine()
    res = engine.harvest_fog(corona_voltage_kv=32.0)
    assert res.spark_safe is False
    assert res.status == "CORONA_SPARKOVER_RISK_LOWER_KV"
