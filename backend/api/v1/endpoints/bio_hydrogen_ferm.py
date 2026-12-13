"""
REST API Endpoints for Dark-Fermentation Bio-Hydrogen & VFA Bioreactor.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.dark_fermentation_h2 import (
    DarkFermentationH2Engine,
    DarkFermentationH2Result,
)
from backend.core.vfa_acidogenesis_guard import (
    VFAAcidogenesisGuardEngine,
    VFAGuardResult,
)

router = APIRouter(prefix="/bio-hydrogen-ferm", tags=["Dark-Fermentation Bio-H2 & VFA"])

_h2_engine = DarkFermentationH2Engine()
_vfa_engine = VFAAcidogenesisGuardEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_bio_hydrogen_ferm_telemetry() -> dict[str, Any]:
    """Retrieves live dark-fermentation H2 yield, VFA pathway status, and ROI."""
    h2 = _h2_engine.ferment_bio_h2()
    vfa = _vfa_engine.guard_acidogenesis()
    economics = _market.evaluate_bio_hydrogen_ferm_roi(
        h2_yield_m3_day=h2.h2_yield_m3_day,
        methanogens_suppressed=vfa.methanogens_suppressed,
    )
    return {
        "system_status": "BIO_H2_FERMENTATION_ACTIVE",
        "dark_fermentation_h2": h2.model_dump(),
        "vfa_guard": vfa.model_dump(),
        "economics": economics,
    }


@router.post("/ferment-h2", response_model=DarkFermentationH2Result)
def ferment_h2(
    feedstock_kg_day: float = 120.0,
    reactor_temp_c: float = 55.0,
) -> DarkFermentationH2Result:
    """Simulates thermophilic dark fermentation of crop waste to bio-H2."""
    return _h2_engine.ferment_bio_h2(feedstock_kg_day=feedstock_kg_day, reactor_temp_c=reactor_temp_c)


@router.post("/guard-vfa", response_model=VFAGuardResult)
def guard_vfa(
    broth_ph: float = 5.5,
    butyrate_acetate_ratio: float = 1.85,
) -> VFAGuardResult:
    """Evaluates methanogen suppression and butyrate-pathway dominance."""
    return _vfa_engine.guard_acidogenesis(broth_ph=broth_ph, butyrate_acetate_ratio=butyrate_acetate_ratio)
