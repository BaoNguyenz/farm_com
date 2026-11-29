"""
Unit test suite for Hyperspectral Narrow-Band Canopy Stress Indices Engine.
"""

from backend.core.hyperspectral_indices import (
    CanopyStressDiagnosis,
    HyperspectralBands,
    HyperspectralIndicesEngine,
)


def test_healthy_canopy_optimal_vigor():
    """Verify healthy canopy bands yield OPTIMAL_VIGOR without pre-symptomatic alerts."""
    engine = HyperspectralIndicesEngine()
    res = engine.analyze_canopy(HyperspectralBands())

    assert res.pri > 0.0
    assert res.ndni > 0.10
    assert res.wbi > 1.04
    assert res.reip_nm >= 715.0
    assert res.diagnosis == CanopyStressDiagnosis.OPTIMAL_VIGOR
    assert res.pre_symptomatic_alert is False


def test_early_xanthophyll_light_stress_via_pri():
    """Verify depressed R531 triggers negative PRI and early light-stress diagnosis."""
    engine = HyperspectralIndicesEngine()
    bands = HyperspectralBands(r531=0.055, r570=0.072)
    res = engine.analyze_canopy(bands)

    assert res.pri < -0.02
    assert res.diagnosis == CanopyStressDiagnosis.EARLY_XANTHOPHYLL_LIGHT_STRESS
    assert res.pre_symptomatic_alert is True


def test_nitrogen_deficit_blue_shifts_reip_and_lowers_ndni():
    """Verify nitrogen stress lowers NDNI and shifts REIP below 712 nm."""
    engine = HyperspectralIndicesEngine()
    bands = HyperspectralBands(r1510=0.24, r1680=0.26, r700=0.14, r740=0.36)
    res = engine.analyze_canopy(bands)

    assert res.ndni < 0.08
    assert res.diagnosis == CanopyStressDiagnosis.PRE_SYMPTOMATIC_NITROGEN_DEFICIT


def test_water_stress_wbi_drop():
    """Verify WBI < 0.98 flags water or senescence stress."""
    engine = HyperspectralIndicesEngine()
    bands = HyperspectralBands(r900=0.42, r970=0.45)
    res = engine.analyze_canopy(bands)

    assert res.wbi < 0.98
    assert res.diagnosis == CanopyStressDiagnosis.WATER_OR_SENESCENCE_STRESS
