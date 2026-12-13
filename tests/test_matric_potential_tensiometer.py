"""
Unit tests for Soil Matric Potential Tensiometer Engine.
"""

from backend.core.matric_potential_tensiometer import MatricPotentialTensiometerEngine


def test_tensiometer_optimal_matric_window():
    """-18.5 kPa lies squarely inside the -35 to -10 kPa readily-available band."""
    engine = MatricPotentialTensiometerEngine()
    res = engine.read_tensiometer(matric_suction_kpa=-18.5)
    assert res.tension_optimal is True
    assert res.cavitation_risk is False
    assert res.status == "OPTIMAL_MATRIC_TENSION_WINDOW"


def test_tensiometer_cavitation_alarm():
    """Tension < -80 kPa triggers ceramic-cup air-entry cavitation alert."""
    engine = MatricPotentialTensiometerEngine()
    res = engine.read_tensiometer(matric_suction_kpa=-84.0)
    assert res.tension_optimal is False
    assert res.cavitation_risk is True
    assert res.status == "TENSIOMETER_CAVITATION_REFILL_CUP"
