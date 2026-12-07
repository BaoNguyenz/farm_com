"""
Unit tests for Terahertz Leaf Hydration Spectroscopy Engine.
"""

from backend.core.terahertz_hydration import TerahertzHydrationEngine


def test_thz_optimal_leaf_hydration():
    """Low THz transmission (0.24) indicates full leaf water thickness & optimal RWC."""
    engine = TerahertzHydrationEngine()
    res = engine.measure_leaf_hydration(frequency_thz=0.52, transmission_ratio=0.24)
    assert res.drought_stress_detected is False
    assert res.relative_water_content_pct >= 75.0
    assert res.status == "OPTIMAL_LEAF_HYDRATION"


def test_thz_severe_dehydration_detection():
    """High THz transmission (0.55) indicates thin water column & dehydration."""
    engine = TerahertzHydrationEngine()
    res = engine.measure_leaf_hydration(frequency_thz=0.52, transmission_ratio=0.55)
    assert res.drought_stress_detected is True
    assert res.relative_water_content_pct < 60.0
    assert res.status == "SEVERE_DEHYDRATION_IRRIGATE_NOW"
