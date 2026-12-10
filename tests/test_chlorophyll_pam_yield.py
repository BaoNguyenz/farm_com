"""
Unit tests for PAM Chlorophyll Fluorescence PSII Yield Engine.
"""

from backend.core.chlorophyll_pam_yield import ChlorophyllPAMYieldEngine


def test_pam_optimal_psii_yield():
    """F0=180, Fm=950 yields Fv/Fm >= 0.80 indicating healthy PSII."""
    engine = ChlorophyllPAMYieldEngine()
    res = engine.analyze_psii_yield(fo_minimal_fluo=180.0, fm_maximal_fluo=950.0, fm_prime_light=620.0)
    assert res.psii_healthy is True
    assert res.fv_fm_ratio >= 0.78
    assert res.status == "PSII_QUANTUM_YIELD_OPTIMAL"


def test_pam_psii_photodamage_alert():
    """Elevated F0 and depressed Fm drop Fv/Fm below 0.75."""
    engine = ChlorophyllPAMYieldEngine()
    res = engine.analyze_psii_yield(fo_minimal_fluo=320.0, fm_maximal_fluo=760.0, fm_prime_light=500.0)
    assert res.psii_healthy is False
    assert res.fv_fm_ratio < 0.75
    assert res.status == "PSII_PHOTODAMAGE_REDUCE_IRRADIANCE"
