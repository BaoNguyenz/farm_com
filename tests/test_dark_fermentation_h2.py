"""
Unit tests for Dark-Fermentation Bio-Hydrogen Bioreactor Engine.
"""

from backend.core.dark_fermentation_h2 import DarkFermentationH2Engine


def test_dark_fermentation_h2_optimal():
    """120 kg/day fruit pulp at 55C generates >= 7 Nm3/day bio-H2."""
    engine = DarkFermentationH2Engine()
    res = engine.ferment_bio_h2(feedstock_kg_day=120.0, reactor_temp_c=55.0)
    assert res.thermophilic_optimal is True
    assert res.h2_yield_m3_day >= 7.0
    assert res.status == "DARK_FERMENTATION_BIO_H2_OPTIMAL"


def test_dark_fermentation_h2_cold_drop():
    """Mesophilic/cold reactor (38C) drops thermophilic H2 yield."""
    engine = DarkFermentationH2Engine()
    res = engine.ferment_bio_h2(reactor_temp_c=38.0)
    assert res.thermophilic_optimal is False
    assert res.status == "SUBOPTIMAL_TEMP_H2_YIELD_DROP"
