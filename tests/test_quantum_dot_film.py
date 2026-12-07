"""
Unit tests for Quantum-Dot Spectrum-Shifting Greenhouse Film Engine.
"""

from backend.core.quantum_dot_film import QuantumDotFilmEngine


def test_quantum_dot_film_optimal_shift():
    """82% quantum yield converts UV+green into 660nm deep-red PAR."""
    engine = QuantumDotFilmEngine()
    res = engine.convert_spectrum(incident_uv_green_umol=340.0, quantum_yield_pct=82.0, incident_blue_umol=180.0)
    assert res.film_stable is True
    assert res.converted_red_660nm_umol > 100.0
    assert res.par_gain_pct >= 18.0
    assert res.status == "QD_SPECTRUM_SHIFT_OPTIMAL"


def test_quantum_dot_film_photodegradation():
    """Quantum yield < 65% flags film photodegradation replacement."""
    engine = QuantumDotFilmEngine()
    res = engine.convert_spectrum(quantum_yield_pct=48.0)
    assert res.film_stable is False
    assert res.status == "QD_PHOTODEGRADATION_REPLACE_FILM"
