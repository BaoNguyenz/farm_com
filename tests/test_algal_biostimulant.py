"""
Unit test suite for Algal Bio-Stimulant Extraction Engine.
"""

from backend.core.algal_biostimulant import AlgalBiostimulantEngine


def test_ultrasonic_algal_extraction_high_potency():
    """Verify 600 W sonication for 20 min achieves >= 75% lysis and > 2 ha coverage."""
    engine = AlgalBiostimulantEngine()
    res = engine.extract_biostimulant(dry_biomass_input_kg=2.2, ultrasonic_power_w=600.0, sonication_minutes=20.0)

    assert res.extraction_yield_pct >= 75.0
    assert res.concentrate_liters > 6.0
    assert res.foliar_coverage_ha > 2.0
    assert res.extract_status == "HIGH_POTENCY_BIOSTIMULANT"


def test_minimal_sonication_low_lysis():
    """Verify minimal sonication yields low cell lysis efficiency."""
    engine = AlgalBiostimulantEngine()
    res = engine.extract_biostimulant(dry_biomass_input_kg=5.0, ultrasonic_power_w=100.0, sonication_minutes=2.0)
    assert res.extraction_yield_pct < 75.0
    assert res.extract_status == "LOW_LYSIS_EFFICIENCY"
