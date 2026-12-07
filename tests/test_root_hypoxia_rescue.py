"""
Unit tests for Root-Zone Hypoxia Rescue Engine.
"""

from backend.core.root_hypoxia_rescue import RootHypoxiaRescueEngine


def test_root_hypoxia_rescue_blocks_pythium():
    """28 mg/L nanobubble inflow rescues hypoxic 2.8 mg/L rhizosphere."""
    engine = RootHypoxiaRescueEngine()
    res = engine.rescue_root_zone(baseline_root_do_mg_l=2.8, irrigated_do_mg_l=28.0, substrate_porosity=0.58)
    assert res.hypoxia_resolved is True
    assert res.recovered_root_do_mg_l >= 10.0
    assert res.pythium_suppression_pct >= 75.0
    assert res.status == "ROOT_HYPOXIA_RESCUED_PYTHIUM_BLOCKED"


def test_root_hypoxia_persists_with_low_do_inflow():
    """Low inflow DO fails to resolve severe root hypoxia."""
    engine = RootHypoxiaRescueEngine()
    res = engine.rescue_root_zone(baseline_root_do_mg_l=1.5, irrigated_do_mg_l=6.0, substrate_porosity=0.25)
    assert res.hypoxia_resolved is False
    assert res.status == "CRITICAL_ROOT_HYPOXIA_PERSISTS"
