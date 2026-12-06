"""
Unit test suite for Electrochromic Smart Greenhouse Glazing Engine.
"""

from backend.core.electrochromic_glazing import (
    ElectrochromicGlazingEngine,
    GlazingTintState,
)


def test_midday_heat_triggers_tinted_solar_block():
    """Verify high PAR (1650) and 31°C triggers TINTED_SOLAR_BLOCK and prevents photoinhibition."""
    engine = ElectrochromicGlazingEngine()
    res = engine.modulate_glazing(ambient_par_umol_m2_s=1650.0, greenhouse_air_temp_c=31.0)

    assert res.tint_state == GlazingTintState.TINTED_SOLAR_BLOCK
    assert res.shgc_solar_heat_gain_coeff == 0.24
    assert res.interior_par_umol_m2_s <= 1150.0
    assert res.photoinhibition_prevented is True


def test_cloudy_cool_morning_stays_bleached_clear():
    """Verify low PAR (600) and 20°C keeps glazing BLEACHED_CLEAR (84% PAR)."""
    engine = ElectrochromicGlazingEngine()
    res = engine.modulate_glazing(ambient_par_umol_m2_s=600.0, greenhouse_air_temp_c=20.0)
    assert res.tint_state == GlazingTintState.BLEACHED_CLEAR
    assert res.par_transmittance_pct == 84.0
