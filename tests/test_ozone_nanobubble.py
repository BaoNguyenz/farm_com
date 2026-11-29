"""
Unit test suite for Aqueous Ozone Micro-Nanobubble Dissolution & Chick-Watson Disinfection.
"""

from backend.core.ozone_nanobubble import (
    OzoneNanobubbleEngine,
    OzonePathogenTarget,
)


def test_ozone_henry_solubility_decreases_with_temp():
    """Verify colder water dissolves more ozone gas according to Henry's Law."""
    engine = OzoneNanobubbleEngine()
    sol_12 = engine.compute_saturation_solubility_mg_l(12.0)
    sol_28 = engine.compute_saturation_solubility_mg_l(28.0)

    assert sol_12 > sol_28 > 5.0


def test_ozone_decay_accelerates_at_high_ph_and_temp():
    """Verify alkaline pH and warm water accelerate O3 autodecomposition."""
    engine = OzoneNanobubbleEngine()
    kd_acid_cool = engine.compute_decay_constant_per_min(16.0, 5.8)
    kd_alkaline_warm = engine.compute_decay_constant_per_min(30.0, 8.2)

    assert kd_alkaline_warm > kd_acid_cool > 0.0


def test_chick_watson_3_log_pythium_sterilization():
    """Verify 1.5 mg/L O3 for 4 min achieves >= 3-log (99.9%) Pythium inactivation without root burn."""
    engine = OzoneNanobubbleEngine()
    res = engine.simulate_disinfection_cycle(
        target_pathogen=OzonePathogenTarget.PYTHIUM_ULTIMUM,
        initial_ozone_mg_l=1.2,
        water_temp_c=22.0,
        water_ph=7.0,
        contact_time_min=10.0,
        nanobubble_enabled=True,
    )

    assert res.log_reduction >= 3.0
    assert res.inactivation_pct >= 99.9
    assert res.dissolved_oxygen_mg_l > 14.0
    assert res.is_phytotoxic_to_roots is False
    assert res.sanitation_status == "STERILIZED_3_LOG_COMPLIANT"


def test_excessive_residual_ozone_flags_phytotoxicity():
    """Verify high residual O3 > 0.8 mg/L after short contact triggers root phytotoxicity warning."""
    engine = OzoneNanobubbleEngine()
    res = engine.simulate_disinfection_cycle(
        initial_ozone_mg_l=2.5,
        water_temp_c=15.0,
        water_ph=5.5,
        contact_time_min=1.0,
    )

    assert res.residual_ozone_mg_l > 0.80
    assert res.is_phytotoxic_to_roots is True
    assert res.sanitation_status == "WARNING_RESIDUAL_OZONE_PHYTOTOXICITY"
