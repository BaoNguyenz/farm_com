"""
Unit tests for Leaf-Sway Triboelectric Nanogenerator (TENG) Engine.
"""

from backend.core.canopy_teng import CanopyTENGEngine


def test_canopy_teng_self_powered_harvest():
    """2.8 m/s breeze + 4 mm/h misting harvests >= 12 mW across 24 leaf patches."""
    engine = CanopyTENGEngine()
    res = engine.harvest_energy(wind_speed_m_s=2.8, rain_intensity_mm_h=4.0, active_leaf_patches=24)
    assert res.battery_free_sustainable is True
    assert res.harvested_power_mw >= 12.0
    assert res.status == "TENG_SELF_POWERED_MESH_ACTIVE"


def test_canopy_teng_high_wind_shunt_protection():
    """Extreme wind (> 15 m/s) triggers over-voltage shunt protection."""
    engine = CanopyTENGEngine()
    res = engine.harvest_energy(wind_speed_m_s=18.5, rain_intensity_mm_h=0.0, active_leaf_patches=24)
    assert res.status == "HIGH_WIND_SHUNT_PROTECTION"
