"""
Unit tests for Phase-Change Material (PCM) Thermal Battery Engine.
"""

from backend.core.pcm_thermal_battery import PCMThermalBatteryEngine


def test_pcm_battery_latent_buffer_active():
    """28.5C daytime air charges 24C PCM panels to ~78% SoC."""
    engine = PCMThermalBatteryEngine()
    res = engine.evaluate_pcm_battery(pcm_mass_kg=1200.0, melt_temp_c=24.0, ambient_temp_c=28.5, initial_soc_pct=40.0)
    assert res.pcm_active is True
    assert res.stored_latent_kwh > 40.0
    assert res.peak_temp_shaved_c > 2.0
    assert res.status == "PCM_LATENT_BUFFER_ACTIVE"


def test_pcm_battery_saturated_melt():
    """Extreme heat (36C) saturates PCM melt at 100%."""
    engine = PCMThermalBatteryEngine()
    res = engine.evaluate_pcm_battery(ambient_temp_c=36.0, initial_soc_pct=60.0)
    assert res.pcm_active is False
    assert res.status == "PCM_FULLY_MELTED_SATURATED_VENTILATE"
