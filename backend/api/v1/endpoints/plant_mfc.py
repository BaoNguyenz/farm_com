"""
REST API Endpoints for Plant Microbial Fuel Cell (Plant-MFC) & Rhizosphere Harvester.
"""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.agents.market import MarketAgent
from backend.core.plant_mfc_electrochem import (
    PlantMFCElectrochemEngine,
    PlantMFCResult,
)
from backend.core.rhizosphere_harvester import (
    HarvesterBudgetResult,
    RhizosphereHarvesterEngine,
)

router = APIRouter(prefix="/plant-mfc", tags=["Plant-MFC Bio-Electricity"])

_mfc_engine = PlantMFCElectrochemEngine()
_harv_engine = RhizosphereHarvesterEngine()
_market = MarketAgent()


class PlantMFCRequest(BaseModel):
    """Payload to simulate Plant-MFC rhizosphere output."""
    anode_area_m2: float = Field(25.0, gt=0.0)
    par_umol_m2_s: float = Field(650.0, ge=0.0)
    soil_moisture_pct: float = Field(78.0, ge=0.0, le=100.0)


class HarvesterRequest(BaseModel):
    """Payload to evaluate LoRaWAN node autonomy."""
    mfc_power_mw: float = Field(2200.0, ge=0.0)
    lorawan_packets_per_day: int = Field(96, ge=1)


@router.get("/telemetry")
def get_plant_mfc_telemetry() -> dict[str, Any]:
    """Retrieves live Plant-MFC bio-electricity, LoRaWAN autonomy, and savings."""
    mfc = _mfc_engine.simulate_plant_mfc()
    harv = _harv_engine.evaluate_sensor_autonomy(mfc_power_mw=mfc.total_power_mw)
    economics = _market.evaluate_plant_mfc_roi(num_autonomous_nodes=24)
    return {
        "system_status": "PLANT_MFC_ACTIVE",
        "mfc_electrochem": mfc.model_dump(),
        "harvester_budget": harv.model_dump(),
        "economics": economics,
    }


@router.post("/simulate-mfc", response_model=PlantMFCResult)
def simulate_mfc(req: PlantMFCRequest) -> PlantMFCResult:
    """Simulates Plant-MFC voltage and power density."""
    return _mfc_engine.simulate_plant_mfc(
        anode_area_m2=req.anode_area_m2,
        par_umol_m2_s=req.par_umol_m2_s,
        soil_moisture_pct=req.soil_moisture_pct,
    )


@router.post("/evaluate-harvester", response_model=HarvesterBudgetResult)
def evaluate_harvester(req: HarvesterRequest) -> HarvesterBudgetResult:
    """Evaluates battery-free LoRaWAN node energy balance."""
    return _harv_engine.evaluate_sensor_autonomy(
        mfc_power_mw=req.mfc_power_mw,
        lorawan_packets_per_day=req.lorawan_packets_per_day,
    )
