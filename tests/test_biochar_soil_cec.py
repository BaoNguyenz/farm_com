"""
Unit test suite for Biochar Soil CEC & pH Buffering Engine.
"""

from backend.core.biochar_soil_cec import BiocharSoilCECEngine


def test_biochar_upgrades_acidic_basalt_soil():
    """Verify 10 t/ha biochar raises CEC > 30% and buffers pH 5.3 -> ~6.05."""
    engine = BiocharSoilCECEngine()
    res = engine.evaluate_soil_upgrade(biochar_dose_t_ha=10.0, baseline_cec_cmol_kg=14.0, baseline_soil_ph=5.3)

    assert res.cec_gain_pct >= 30.0
    assert 5.8 <= res.new_soil_ph <= 6.5
    assert res.awc_boost_pct >= 12.0
    assert res.soil_amendment_status == "OPTIMAL_SOIL_CEC_AND_PH_BUFFERED"
