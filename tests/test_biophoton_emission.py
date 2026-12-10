"""
Unit tests for Ultra-Weak Biophoton Emission (UPE) Engine.
"""

from backend.core.biophoton_emission import BiophotonEmissionEngine


def test_biophoton_low_upe_homeostasis():
    """68 cps/cm2 after 20 min dark adaptation indicates healthy leaf homeostasis."""
    engine = BiophotonEmissionEngine()
    res = engine.measure_biophotons(photon_flux_cps_cm2=68.0, dark_adaptation_min=20.0)
    assert res.oxidative_stress_alert is False
    assert res.status == "LOW_UPE_HOMEOSTASIS"


def test_biophoton_oxidative_burst_alert():
    """High UPE flux (>= 180 cps/cm2) triggers oxidative burst alert."""
    engine = BiophotonEmissionEngine()
    res = engine.measure_biophotons(photon_flux_cps_cm2=245.0, dark_adaptation_min=20.0)
    assert res.oxidative_stress_alert is True
    assert res.status == "OXIDATIVE_BURST_BIOPHOTON_ALERT"
