"""
Unit tests for Enzymatic Soil Biodegradation Rate Engine.
"""

from backend.core.mulch_biodegradation_rate import MulchBiodegradationRateEngine


def test_mulch_biodegradation_en17033_compliant():
    """180 days at 24C and 28% moisture achieves >= 90% EN 17033 mineralization."""
    engine = MulchBiodegradationRateEngine()
    res = engine.evaluate_biodegradation(days_buried=180, soil_temp_c=24.0, soil_moisture_pct=28.0)
    assert res.en17033_compliant is True
    assert res.mineralization_pct >= 90.0
    assert res.status == "EN17033_BIODEGRADATION_VERIFIED"


def test_mulch_biodegradation_cold_dry_slow():
    """Cold/dry soil slows mineralization below 90%."""
    engine = MulchBiodegradationRateEngine()
    res = engine.evaluate_biodegradation(days_buried=90, soil_temp_c=12.0, soil_moisture_pct=12.0)
    assert res.en17033_compliant is False
    assert res.status == "SLOW_MINERALIZATION_INCREASE_MOISTURE"
