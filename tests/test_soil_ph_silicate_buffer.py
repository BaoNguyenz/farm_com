"""
Unit tests for Acid-Soil Silicate pH Buffering & Trace-Metal Guard Engine.
"""

from backend.core.soil_ph_silicate_buffer import SoilPHSilicateBufferEngine


def test_soil_silicate_buffer_safe():
    """Basalt raises acidic pH 5.2 -> ~6.1 safely with Ni 38 ppm < 75 ppm."""
    engine = SoilPHSilicateBufferEngine()
    res = engine.buffer_soil_ph(initial_soil_ph=5.2, weathered_basalt_t_ha=4.05, nickel_ppm=38.0)
    assert res.heavy_metal_safe is True
    assert 5.8 <= res.buffered_soil_ph <= 7.2
    assert res.status == "SOIL_PH_SILICATE_BUFFERED_SAFE"


def test_soil_silicate_buffer_high_nickel_reject():
    """High Ni basalt (> 75 ppm) rejects quarry batch."""
    engine = SoilPHSilicateBufferEngine()
    res = engine.buffer_soil_ph(nickel_ppm=110.0)
    assert res.heavy_metal_safe is False
    assert res.status == "TRACE_NICKEL_EXCEEDS_EU_LIMIT_REJECT_QUARRY"
