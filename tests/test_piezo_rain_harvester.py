"""
Unit tests for Piezoelectric Raindrop Energy Harvester Engine.
"""

from backend.core.piezo_rain_harvester import PiezoRainHarvesterEngine


def test_piezo_rain_storm_power_active():
    """28 mm/h tropical rain over 120 m2 PVDF roof generates >= 8W backup power."""
    engine = PiezoRainHarvesterEngine()
    res = engine.harvest_rain_energy(rain_rate_mm_h=28.0, roof_area_m2=120.0)
    assert res.storm_backup_active is True
    assert res.harvested_power_w >= 8.0
    assert res.status == "PIEZO_STORM_POWER_ACTIVE"


def test_piezo_rain_dry_standby():
    """Dry conditions (< 2 mm/h) keep piezo array in standby."""
    engine = PiezoRainHarvesterEngine()
    res = engine.harvest_rain_energy(rain_rate_mm_h=0.5, roof_area_m2=120.0)
    assert res.storm_backup_active is False
    assert res.status == "DRY_STANDBY_IDLE"
