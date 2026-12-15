"""
Unit tests for Enhanced Rock Weathering (ERW) Basalt Dissolution Engine.
"""

from backend.core.basalt_rock_weathering import BasaltRockWeatheringEngine


def test_basalt_weathering_optimal_grain():
    """25 t/ha at P80=85 um releases > 1,500 kg/ha plant-available SiO2."""
    engine = BasaltRockWeatheringEngine()
    res = engine.weather_basalt(basalt_dose_t_ha=25.0, particle_p80_um=85.0)
    assert res.grain_size_optimal is True
    assert res.silica_released_kg_ha >= 1500.0
    assert res.status == "BASALT_ERW_DISSOLUTION_OPTIMAL"


def test_basalt_weathering_coarse_grain():
    """Coarse basalt (> 120 um) flags regrind requirement."""
    engine = BasaltRockWeatheringEngine()
    res = engine.weather_basalt(particle_p80_um=250.0)
    assert res.grain_size_optimal is False
    assert res.status == "COARSE_GRAIN_REGRIND_BASALT"
