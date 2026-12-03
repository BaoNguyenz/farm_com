"""
Unit test suite for Electronic Nose (E-Nose) MOS VOC Array Engine.
"""

from backend.core.enose_voc_array import ENoseVOCArrayEngine


def test_fresh_aroma_profile():
    """Verify low VOC levels classify as FRESH_AROMA_PROFILE."""
    engine = ENoseVOCArrayEngine()
    res = engine.evaluate_voc_signature(ethanol_ppm=0.6, acetaldehyde_ppm=0.2, ethyl_acetate_ppm=0.1)

    assert res.spoilage_discriminant_score < 2.5
    assert res.early_rot_detected is False
    assert res.enose_status == "FRESH_AROMA_PROFILE"


def test_early_botrytis_and_fermentation_voc_alarm():
    """Verify elevated ethanol + ethyl acetate triggers early spoilage alert."""
    engine = ENoseVOCArrayEngine()
    res = engine.evaluate_voc_signature(ethanol_ppm=3.5, acetaldehyde_ppm=1.2, ethyl_acetate_ppm=1.0)

    assert res.spoilage_discriminant_score >= 2.5
    assert res.early_rot_detected is True
    assert res.enose_status == "CRITICAL_EARLY_SPOILAGE_VOC_DETECTED"
