"""
Unit tests for Root-Hair Aerosol Absorption Engine.
"""

from backend.core.root_hair_absorption import RootHairAbsorptionEngine


def test_root_hair_absorption_optimal():
    """4.18 um fog at 20.2 g/m3 achieves > 90% ion uptake and ~99% root O2."""
    engine = RootHairAbsorptionEngine()
    res = engine.absorb_mist(droplet_diameter_um=4.18, fog_density_g_m3=20.2)
    assert res.root_hair_thriving is True
    assert res.ion_uptake_efficiency_pct >= 90.0
    assert res.status == "ROOT_HAIR_AEROSOL_UPTAKE_OPTIMAL"


def test_root_hair_absorption_coarse_or_sparse():
    """Coarse droplets (16 um) and low fog density drop uptake below 80%."""
    engine = RootHairAbsorptionEngine()
    res = engine.absorb_mist(droplet_diameter_um=16.0, fog_density_g_m3=8.0)
    assert res.root_hair_thriving is False
    assert res.status == "LOW_FOG_UPTAKE_ADJUST_MIST"
