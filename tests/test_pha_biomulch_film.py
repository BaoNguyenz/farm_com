"""
Unit tests for Biodegradable PHA Bio-Mulch Film Engine.
"""

from backend.core.pha_biomulch_film import PHABioMulchFilmEngine


def test_pha_biomulch_optimal_coverage():
    """25 um PHA film at 95% coverage suppresses >= 90% weeds."""
    engine = PHABioMulchFilmEngine()
    res = engine.evaluate_biomulch(film_thickness_um=25.0, bed_coverage_pct=95.0)
    assert res.film_functional is True
    assert res.weed_suppression_pct >= 90.0
    assert res.status == "PHA_BIOMULCH_OPTIMAL"


def test_pha_biomulch_incomplete_coverage():
    """Low bed coverage (60%) fails weed suppression threshold."""
    engine = PHABioMulchFilmEngine()
    res = engine.evaluate_biomulch(film_thickness_um=15.0, bed_coverage_pct=60.0)
    assert res.film_functional is False
    assert res.status == "INCOMPLETE_BED_COVERAGE"
