"""
Unit test suite for Plant Tissue Culture TIB Micropropagation Engine.
"""

from backend.core.tissue_culture import TissueCultureEngine


def test_tib_shoot_multiplication_28_days():
    """Verify 28-day TIB cycle multiplies 50 explants > 400 shoots without hyperhydricity."""
    engine = TissueCultureEngine()
    res = engine.simulate_tib_cycle(initial_explants=50, culture_days=28, immersion_minutes_per_6h=3.0)

    assert res.current_shoot_count >= 400
    assert res.hyperhydricity_risk is False
    assert res.contamination_risk is False
    assert res.bioreactor_status == "OPTIMAL_IN_VITRO_MULTIPLICATION"


def test_excessive_immersion_triggers_hyperhydricity():
    """Verify immersion > 10 min per 6h triggers hyperhydricity warning."""
    engine = TissueCultureEngine()
    res = engine.simulate_tib_cycle(immersion_minutes_per_6h=15.0)
    assert res.hyperhydricity_risk is True
    assert res.bioreactor_status == "WARNING_HYPERHYDRICITY_REDUCE_IMMERSION"
