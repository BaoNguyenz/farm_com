"""
Unit tests for Microwave 2.45 GHz Soil Dielectric Sterilizer.
"""

from backend.core.microwave_soil_sterilizer import MicrowaveSoilSterilizerEngine


def test_microwave_soil_optimal_sterilization():
    """6kW for 42s at 24% moisture reaches 65-88C pasteurization window."""
    engine = MicrowaveSoilSterilizerEngine()
    res = engine.sterilize_bed(magnetron_power_kw=6.0, dwell_seconds=42.0, soil_moisture_pct=24.0)
    assert res.pathogen_sterilized is True
    assert res.humus_preserved is True
    assert res.status == "SOIL_STERILIZED_CHEMICAL_FREE"


def test_microwave_soil_overheated_humus_risk():
    """Excessive power/dwell > 88C risks organic humus pyrolysis."""
    engine = MicrowaveSoilSterilizerEngine()
    res = engine.sterilize_bed(magnetron_power_kw=12.0, dwell_seconds=60.0, soil_moisture_pct=25.0)
    assert res.humus_preserved is False
    assert res.status == "OVERHEATED_HUMUS_PYROLYSIS_RISK"
