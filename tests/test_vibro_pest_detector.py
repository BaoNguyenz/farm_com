"""
Unit test suite for Stem-Boring Pest Vibro-Acoustic Detector Engine.
"""

from backend.core.vibro_pest_detector import VibroPestDetectorEngine


def test_clean_stem_wind_filtered():
    """Verify quiet chewing band (-62 dB) is filtered as CLEAN_STEM_NO_BORER."""
    engine = VibroPestDetectorEngine()
    res = engine.analyze_stem_vibrations(chewing_band_power_db=-62.0, wind_noise_floor_db=-65.0)
    assert res.borer_infestation_detected is False
    assert res.detector_status == "CLEAN_STEM_NO_BORER"


def test_borer_chewing_snr_detected():
    """Verify -42 dB chewing impulse over -65 dB floor triggers borer detection."""
    engine = VibroPestDetectorEngine()
    res = engine.analyze_stem_vibrations(chewing_band_power_db=-42.0, wind_noise_floor_db=-65.0)
    assert res.snr_db >= 10.0
    assert res.borer_infestation_detected is True
