"""
Unit test suite for EUDR Geolocation Compliance Engine.
"""

from backend.core.eudr_geolocation import EUDRGeolocationEngine


def test_eudr_deforestation_free_approved():
    """Verify zero post-2020 deforestation is EUDR_DDS_APPROVED."""
    engine = EUDRGeolocationEngine()
    res = engine.verify_plot_compliance(plot_id="PLOT-01", deforested_post_2020_ha=0.0)
    assert res.eudr_compliant is True
    assert res.dds_status == "EUDR_DDS_APPROVED"


def test_post_2020_deforestation_blocked():
    """Verify post-2020 forest clearing blocks EUDR export."""
    engine = EUDRGeolocationEngine()
    res = engine.verify_plot_compliance(deforested_post_2020_ha=0.25)
    assert res.eudr_compliant is False
    assert res.dds_status == "EUDR_EXPORT_BLOCKED"
