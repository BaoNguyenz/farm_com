"""
Unit test suite for Autonomous Field-Pack Punnet Filling Engine.
"""

from backend.core.field_pack_logistics import FieldPackLogisticsEngine


def test_field_packing_grade_aaa_punnets():
    """Verify 120 kg harvest at 4.5% defect yields > 220 Grade AAA 500g punnets."""
    engine = FieldPackLogisticsEngine()
    res = engine.simulate_field_packing(total_picked_kg=120.0, defect_rate_pct=4.5)

    assert res.punnets_filled_500g >= 220
    assert res.pack_efficiency_pct >= 95.0
    assert res.staging_status == "READY_FOR_HYDROCOOLING_DISPATCH"
