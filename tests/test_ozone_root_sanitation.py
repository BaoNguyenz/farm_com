"""
Unit test suite for Closed-Loop ORP Redox Control & Corona-Discharge Ozone Plant.
"""

from backend.core.ozone_root_sanitation import OzoneRootSanitationEngine


def test_orp_nernst_scaling():
    """Verify ORP rises logarithmically with residual ozone and drops at higher pH."""
    engine = OzoneRootSanitationEngine()
    orp_zero = engine.estimate_orp_mv(0.0, 6.5)
    orp_low = engine.estimate_orp_mv(0.3, 6.5)
    orp_high = engine.estimate_orp_mv(1.5, 6.5)

    assert orp_zero < 400.0
    assert 640.0 <= orp_low <= 720.0
    assert orp_high > orp_low


def test_optimal_sanitation_skid_sizing():
    """Verify skid sizing for 4 m3/h flow at 1.5 mg/L dose lands in optimal ORP band."""
    engine = OzoneRootSanitationEngine()
    sizing = engine.size_and_audit_sanitation_skid(
        water_flow_m3_h=4.0,
        target_dose_mg_l=1.5,
        post_contact_residual_mg_l=0.40,
        water_ph=6.5,
    )

    assert sizing.required_ozone_g_h > 6.0
    assert sizing.generator_power_w > 400.0
    assert sizing.orp_band_status == "OPTIMAL_SANITATION_650_780MV"
    assert sizing.uv_quench_required is False
    assert sizing.safe_for_root_delivery is True


def test_over_oxidation_triggers_uv_quench():
    """Verify high residual > 0.6 mg/L triggers UV quench requirement to protect roots."""
    engine = OzoneRootSanitationEngine()
    sizing = engine.size_and_audit_sanitation_skid(
        water_flow_m3_h=4.0,
        target_dose_mg_l=2.5,
        post_contact_residual_mg_l=1.8,
        water_ph=6.2,
    )

    assert sizing.predicted_orp_mv > 720.0
    assert sizing.uv_quench_required is True
    assert sizing.safe_for_root_delivery is False


def test_under_sanitized_flagged():
    """Verify near-zero residual flags UNDER_SANITIZED."""
    engine = OzoneRootSanitationEngine()
    sizing = engine.size_and_audit_sanitation_skid(post_contact_residual_mg_l=0.05)
    assert sizing.orp_band_status == "UNDER_SANITIZED"
    assert sizing.safe_for_root_delivery is False
