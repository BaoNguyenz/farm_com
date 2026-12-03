"""
Unit test suite for Atmospheric Fog Harvesting Mesh Engine.
"""

from backend.core.fog_harvesting import FogHarvestingEngine


def test_dalat_morning_fog_harvest():
    """Verify 40 m2 Raschel mesh yields > 50 L during 4.5h highland morning mist."""
    engine = FogHarvestingEngine()
    res = engine.simulate_fog_collection(mesh_area_m2=40.0, wind_speed_m_s=3.2, fog_lwc_g_m3=0.45, fog_duration_hours=4.5)

    assert res.water_harvested_liters > 50.0
    assert 15.0 <= res.collection_efficiency_pct <= 45.0
    assert res.fog_status == "HIGH_FOG_HARVEST_ACTIVE"


def test_calm_dry_air_low_fog_yield():
    """Verify near-zero LWC yields minimal water."""
    engine = FogHarvestingEngine()
    res = engine.simulate_fog_collection(fog_lwc_g_m3=0.02)
    assert res.water_harvested_liters < 20.0
    assert res.fog_status == "LOW_MIST_MONITORING"
