"""
Unit tests for Photonic Canopy PAR & DLI Optimizer Engine.
"""

from backend.core.photonic_par_optimizer import PhotonicPAROptimizerEngine


def test_photonic_par_dli_optimized():
    """QD conversion cuts supplemental LED energy by > 50% while hitting DLI."""
    engine = PhotonicPAROptimizerEngine()
    res = engine.optimize_ppfd(solar_par_umol=310.0, qd_converted_umol=117.1)
    assert res.photoinhibition_safe is True
    assert res.led_energy_saved_pct >= 50.0
    assert res.status == "PHOTONIC_DLI_OPTIMIZED"


def test_photonic_par_photoinhibition_risk():
    """Excess solar PPFD (> 1100 umol/m2/s) triggers canopy shading alert."""
    engine = PhotonicPAROptimizerEngine()
    res = engine.optimize_ppfd(solar_par_umol=1080.0, qd_converted_umol=110.0)
    assert res.photoinhibition_safe is False
    assert res.status == "PHOTOINHIBITION_RISK_SHADE_CANOPY"
