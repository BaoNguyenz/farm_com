"""
Unit tests for Passive Daytime Radiative Sky Cooling Engine.
"""

from backend.core.radiative_sky_cooling import RadiativeSkyCoolingEngine


def test_radiative_cooling_subambient_optimal():
    """Clear sky (15% cloud) with 96.5% reflectance achieves > 65 W/m2 cooling."""
    engine = RadiativeSkyCoolingEngine()
    res = engine.compute_sky_cooling(ambient_air_temp_c=31.0, cloud_cover_pct=15.0)
    assert res.sub_ambient_achieved is True
    assert res.panel_surface_temp_c < 31.0
    assert res.net_cooling_power_w_m2 >= 65.0
    assert res.status == "PASSIVE_RADIATIVE_COOLING_OPTIMAL"


def test_radiative_cooling_overcast_fouled():
    """Heavy cloud + low reflectance eliminates sub-ambient cooling."""
    engine = RadiativeSkyCoolingEngine()
    res = engine.compute_sky_cooling(cloud_cover_pct=95.0, solar_reflectance_pct=80.0)
    assert res.sub_ambient_achieved is False
    assert res.status == "OVERCAST_OR_FOULED_NO_SUBAMBIENT"
