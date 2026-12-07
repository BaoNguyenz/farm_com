"""
Unit tests for Magnetic Irrigation Bio-Stimulation Engine.
"""

from backend.core.magnetic_biostim import MagneticBiostimEngine


def test_magnetic_biostim_nominal_boost():
    """180 mT magnetization lowers surface tension and boosts root elongation."""
    engine = MagneticBiostimEngine()
    res = engine.stimulate_crop(magnetic_flux_mt=180.0, exposure_minutes=12.0)
    assert res.bio_safe is True
    assert res.water_surface_tension_mn_m < 72.8
    assert res.root_elongation_boost_pct > 10.0
    assert res.status == "MAGNETIC_BIOSTIM_ACTIVE"


def test_magnetic_biostim_excessive_flux_risk():
    """Excessive flux (> 600 mT) triggers inhibition warning."""
    engine = MagneticBiostimEngine()
    res = engine.stimulate_crop(magnetic_flux_mt=850.0, exposure_minutes=12.0)
    assert res.bio_safe is False
    assert res.status == "EXCESSIVE_FLUX_INHIBITION_RISK"
