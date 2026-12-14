"""
Unit tests for NMR + ERT Precision Irrigation Fusion Engine.
"""

from backend.core.irrigation_precision_fusion import IrrigationPrecisionFusionEngine


def test_nmr_ert_fusion_optimal():
    """20.1% mobile water and 1.26 dS/m bulk EC save > 35% irrigation water."""
    engine = IrrigationPrecisionFusionEngine()
    res = engine.fuse_nmr_ert(mobile_capillary_water_pct=20.1, bulk_ec_ds_m=1.26)
    assert res.prescription_safe is True
    assert res.water_saved_vs_timer_pct >= 35.0
    assert res.status == "NMR_ERT_FUSION_OPTIMAL_MOISTURE"


def test_nmr_ert_fusion_leaching_required():
    """High ERT bulk EC (2.8 dS/m) triggers salt-leaching flush."""
    engine = IrrigationPrecisionFusionEngine()
    res = engine.fuse_nmr_ert(mobile_capillary_water_pct=18.0, bulk_ec_ds_m=2.8)
    assert res.prescription_safe is False
    assert res.status == "LEACHING_FLUSH_REQUIRED_HIGH_ERT_EC"
