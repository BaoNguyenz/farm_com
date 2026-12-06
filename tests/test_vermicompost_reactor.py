"""
Unit test suite for Vermicomposting Bioreactor Engine.
"""

from backend.core.vermicompost_reactor import VermicompostReactorEngine


def test_optimal_vermicompost_maturation():
    """Verify 35-day cycle at 22°C and 75% moisture yields mature C:N <= 15 vermicast."""
    engine = VermicompostReactorEngine()
    res = engine.simulate_vermicompost(feedstock_kg=300.0, bed_temp_c=22.0, bed_moisture_pct=75.0, retention_days=35)

    assert res.vermicast_yield_kg > 140.0
    assert res.final_cn_ratio <= 15.0
    assert res.bed_healthy is True
    assert res.reactor_status == "MATURE_HUMIC_VERMICAST"


def test_overheated_dry_bed_stressed():
    """Verify 34°C dry bed stresses earthworms."""
    engine = VermicompostReactorEngine()
    res = engine.simulate_vermicompost(bed_temp_c=34.0, bed_moisture_pct=50.0)
    assert res.bed_healthy is False
