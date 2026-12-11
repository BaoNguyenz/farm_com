"""
Unit tests for Corona Airborne Fungal Spore Precipitator Engine.
"""

from backend.core.corona_pm_ionizer import CoronaPMIonizerEngine


def test_corona_ionizer_safe_spore_clearance():
    """120k ions/cm3 clears >= 70% airborne spores with O3 <= 45 ppb."""
    engine = CoronaPMIonizerEngine()
    res = engine.precipitate_spores(ion_density_ions_cm3=120_000.0, initial_spore_load_m3=850)
    assert res.ozone_safe is True
    assert res.spore_clearance_pct >= 70.0
    assert res.status == "AIRBORNE_SPORES_PRECIPITATED_SAFE"


def test_corona_ionizer_excess_ozone_alarm():
    """Extreme ion density (> 250k ions/cm3) exceeds 45 ppb ozone threshold."""
    engine = CoronaPMIonizerEngine()
    res = engine.precipitate_spores(ion_density_ions_cm3=320_000.0)
    assert res.ozone_safe is False
    assert res.status == "OZONE_BYPRODUCT_HIGH_THROTTLE_IONIZER"
