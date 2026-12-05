"""
Unit test suite for Fractional Separator & Phytochemical Purity Engine.
"""

from backend.core.phytochemical_purity import PhytochemicalPurityEngine


def test_nutraceutical_grade_a_zero_solvent():
    """Verify optimal separator depressurization yields Grade A with 0 ppm solvent."""
    engine = PhytochemicalPurityEngine()
    res = engine.grade_extract(raw_extract_g=280.0, separator_pressure_bar=45.0, separator_temp_c=25.0)

    assert res.hplc_purity_pct >= 95.0
    assert res.residual_solvent_ppm == 0.0
    assert res.quality_tier == "NUTRACEUTICAL_GRADE_A"


def test_elevated_separator_pressure_downgrades_purity():
    """Verify high separator pressure (> 55 bar) lowers purity to Grade B."""
    engine = PhytochemicalPurityEngine()
    res = engine.grade_extract(separator_pressure_bar=70.0)
    assert res.quality_tier == "COSMETIC_GRADE_B"
