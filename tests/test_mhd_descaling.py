"""
Unit tests for Magneto-Hydrodynamic (MHD) Drip Descaling Engine.
"""

from backend.core.mhd_descaling import MHDDescalingEngine


def test_mhd_nominal_aragonite_descaling():
    """Nominal 0.65T at 1.8 m/s converts >= 75% CaCO3 to non-adherent aragonite."""
    engine = MHDDescalingEngine()
    res = engine.evaluate_descaling(magnetic_flux_tesla=0.65, flow_velocity_m_s=1.8, water_hardness_ppm=320.0)
    assert res.aragonite_conversion_pct >= 75.0
    assert res.acid_flush_eliminated is True
    assert res.status == "MHD_ARAGONITE_DESCALING_ACTIVE"


def test_mhd_low_flow_insufficient_lorentz():
    """Stagnant pipe flow (< 0.5 m/s) cannot sustain Lorentz conditioning."""
    engine = MHDDescalingEngine()
    res = engine.evaluate_descaling(magnetic_flux_tesla=0.65, flow_velocity_m_s=0.3)
    assert res.acid_flush_eliminated is False
    assert res.status == "LOW_FLOW_INSUFFICIENT_LORENTZ"
