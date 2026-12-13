"""
Unit tests for LVDT Stem-Diameter Dendrometer Engine.
"""

from backend.core.stem_dendrometer_lvdt import StemDendrometerLVDTEnigne


def test_dendrometer_optimal_growth():
    """85 um MDS and +45 um net growth indicate optimal stem turgor."""
    engine = StemDendrometerLVDTEnigne()
    res = engine.analyze_stem_shrinkage(
        dawn_max_diameter_um=12_480.0,
        afternoon_min_diameter_um=12_395.0,
        prev_dawn_diameter_um=12_435.0,
    )
    assert res.water_deficit_stress is False
    assert res.max_daily_shrinkage_um == 85.0
    assert res.daily_stem_growth_um == 45.0
    assert res.status == "STEM_TURGOR_GROWTH_OPTIMAL"


def test_dendrometer_high_mds_water_stress():
    """MDS >= 180 um flags midday stem water deficit stress."""
    engine = StemDendrometerLVDTEnigne()
    res = engine.analyze_stem_shrinkage(
        dawn_max_diameter_um=12_480.0,
        afternoon_min_diameter_um=12_250.0,
        prev_dawn_diameter_um=12_470.0,
    )
    assert res.water_deficit_stress is True
    assert res.status == "HIGH_MDS_STEM_WATER_STRESS_IRRIGATE"
