"""
Unit test suite for Chlorophyll Fluorescence (Fv/Fm, ETR, NPQ) & SIF Engine.
"""

from backend.core.chlorophyll_fluorescence import ChlorophyllFluorescenceEngine


def test_healthy_psii_quantum_yield():
    """Verify healthy unstressed leaf achieves Fv/Fm ~ 0.80 and optimal status."""
    engine = ChlorophyllFluorescenceEngine()
    res = engine.evaluate_fluorescence(
        f0_dark=180.0,
        fm_dark=920.0,
        fs_steady=320.0,
        fm_prime=720.0,
        par_umol_m2_s=800.0,
    )

    assert 0.78 <= res.fv_fm_max_quantum_yield <= 0.84
    assert res.etr_umol_e_m2_s > 150.0
    assert res.psii_photoinhibition_alert is False
    assert res.photosynthetic_status == "OPTIMAL_PHOTOSYSTEM_II"


def test_psii_photoinhibition_alarm():
    """Verify Fv/Fm < 0.70 triggers critical PSII photoinhibition alarm."""
    engine = ChlorophyllFluorescenceEngine()
    res = engine.evaluate_fluorescence(
        f0_dark=320.0,
        fm_dark=850.0,
        fs_steady=450.0,
        fm_prime=520.0,
        par_umol_m2_s=1500.0,
    )

    assert res.fv_fm_max_quantum_yield < 0.70
    assert res.psii_photoinhibition_alert is True
    assert res.photosynthetic_status == "CRITICAL_PSII_PHOTOINHIBITION"


def test_high_npq_photoprotection():
    """Verify strong non-photochemical quenching (NPQ > 2.2) is flagged."""
    engine = ChlorophyllFluorescenceEngine()
    res = engine.evaluate_fluorescence(
        f0_dark=180.0,
        fm_dark=950.0,
        fs_steady=190.0,
        fm_prime=260.0,
        par_umol_m2_s=1200.0,
    )

    assert res.npq_thermal_dissipation > 2.2
    assert res.photosynthetic_status == "HIGH_NPQ_PHOTOPROTECTION_ACTIVE"
