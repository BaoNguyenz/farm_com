"""
Unit tests for 3D ERT Root-Zone Salinity & Moisture Tomography Engine.
"""

from backend.core.ert_root_tomography import ERTRootTomographyEngine


def test_ert_uniform_healthy_root_zone():
    """42 Ohm·m resistivity maps to ~1.26 dS/m healthy root zone."""
    engine = ERTRootTomographyEngine()
    res = engine.invert_tomogram(apparent_resistivity_ohm_m=42.0, soil_temp_c=22.0)
    assert res.salinity_plume_detected is False
    assert res.preferential_flow_leak is False
    assert res.status == "ERT_ROOT_ZONE_UNIFORM_HEALTHY"


def test_ert_salinity_plume_detected():
    """Very low resistivity (14 Ohm·m) flags high-salt plume (> 2.2 dS/m)."""
    engine = ERTRootTomographyEngine()
    res = engine.invert_tomogram(apparent_resistivity_ohm_m=14.0)
    assert res.salinity_plume_detected is True
    assert res.status == "ERT_SALINITY_PLUME_DETECTED"
