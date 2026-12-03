"""
REST API Endpoints for Plant Tissue Culture TIB & Ex-Vitro Acclimatization.
"""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.agents.market import MarketAgent
from backend.core.plantlet_acclimatization import (
    AcclimatizationState,
    PlantletAcclimatizationEngine,
)
from backend.core.tissue_culture import BioreactorBatchState, TissueCultureEngine

router = APIRouter(prefix="/tissue-culture", tags=["Plant Tissue Culture & Acclimatization"])

_tib_engine = TissueCultureEngine()
_acc_engine = PlantletAcclimatizationEngine()
_market = MarketAgent()


class TibRequest(BaseModel):
    """Payload to simulate TIB micropropagation cycle."""
    initial_explants: int = Field(50, ge=1)
    culture_days: int = Field(28, ge=1, le=90)
    immersion_minutes_per_6h: float = Field(3.0, ge=0.5, le=30.0)


class AcclimatizationRequest(BaseModel):
    """Payload to evaluate ex-vitro hardening."""
    hardening_day: int = Field(7, ge=1, le=30)
    chamber_rh_pct: float = Field(88.0, ge=30.0, le=100.0)
    chamber_temp_c: float = Field(22.0, ge=10.0, le=35.0)


@router.get("/telemetry")
def get_tissue_culture_telemetry() -> dict[str, Any]:
    """Retrieves live TIB shoot multiplication, ex-vitro survival, and nursery ROI."""
    tib = _tib_engine.simulate_tib_cycle()
    acc = _acc_engine.evaluate_hardening()
    economics = _market.evaluate_tissue_culture_roi(
        shoot_count=tib.current_shoot_count,
        survival_rate_pct=acc.projected_survival_rate_pct,
    )
    return {
        "nursery_status": "TISSUE_CULTURE_TIB_ACTIVE",
        "bioreactor": tib.model_dump(),
        "acclimatization": acc.model_dump(),
        "economics": economics,
    }


@router.post("/simulate-tib", response_model=BioreactorBatchState)
def simulate_tib(req: TibRequest) -> BioreactorBatchState:
    """Simulates Temporary Immersion Bioreactor shoot multiplication."""
    return _tib_engine.simulate_tib_cycle(
        initial_explants=req.initial_explants,
        culture_days=req.culture_days,
        immersion_minutes_per_6h=req.immersion_minutes_per_6h,
    )


@router.post("/evaluate-hardening", response_model=AcclimatizationState)
def evaluate_hardening(req: AcclimatizationRequest) -> AcclimatizationState:
    """Evaluates ex-vitro plantlet VPD hardening and survival rate."""
    return _acc_engine.evaluate_hardening(
        hardening_day=req.hardening_day,
        chamber_rh_pct=req.chamber_rh_pct,
        chamber_temp_c=req.chamber_temp_c,
    )
