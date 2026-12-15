"""
Unit tests for 1.7 MHz Piezo-Ultrasonic Fogponics Transducer Engine.
"""

from backend.core.fogponics_transducer import FogponicsTransducerEngine


def test_fogponics_dry_fog_optimal():
    """1.7 MHz at 21.5C generates ~4.18 um dry fog safely."""
    engine = FogponicsTransducerEngine()
    res = engine.atomize_nutrient(transducer_freq_mhz=1.7, power_watts=48.0, solution_temp_c=21.5)
    assert res.dry_fog_optimal is True
    assert res.droplet_diameter_um <= 8.0
    assert res.status == "DRY_FOG_5UM_OPTIMAL"


def test_fogponics_sump_overheat_alert():
    """Sump temperature > 26C triggers transducer cooling alert."""
    engine = FogponicsTransducerEngine()
    res = engine.atomize_nutrient(solution_temp_c=29.0)
    assert res.dry_fog_optimal is False
    assert res.status == "SUMP_OVERHEAT_CHILL_TRANSDUCER"
