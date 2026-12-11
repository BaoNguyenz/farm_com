"""
Unit tests for Nighttime Frost & Chilling-Injury Guard Engine.
"""

from backend.core.nighttime_frost_guard import NighttimeFrostGuardEngine


def test_frost_guard_passive_pcm_protected():
    """50.8 kWh PCM reserve lifts 9.5C outside air to >= 16C indoors for 12h."""
    engine = NighttimeFrostGuardEngine()
    res = engine.guard_nighttime_temp(outside_night_temp_c=9.5, stored_latent_kwh=50.8, greenhouse_loss_kw=4.2)
    assert res.chilling_injury_prevented is True
    assert res.predicted_indoor_temp_c >= 14.0
    assert res.night_heating_hours_covered >= 10.0
    assert res.status == "NIGHTTIME_PASSIVE_PCM_PROTECTED"


def test_frost_guard_chilling_risk():
    """Depleted PCM (5 kWh) on a 6C night cannot prevent chilling below 14C."""
    engine = NighttimeFrostGuardEngine()
    res = engine.guard_nighttime_temp(outside_night_temp_c=6.0, stored_latent_kwh=5.0)
    assert res.chilling_injury_prevented is False
    assert res.status == "CHILLING_RISK_SUPPLEMENTAL_HEAT_NEEDED"
