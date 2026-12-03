"""
REST API Endpoints for Green Hydrogen Electrolyzer & PEM Fuel Cell Microgrid.
"""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.agents.market import MarketAgent
from backend.core.hydrogen_electrolyzer import (
    ElectrolyzerRunResult,
    HydrogenElectrolyzerEngine,
)
from backend.core.pem_fuel_cell import FuelCellDispatchResult, PEMFuelCellEngine

router = APIRouter(prefix="/green-hydrogen", tags=["Green Hydrogen & PEM Fuel Cell"])

_elec_engine = HydrogenElectrolyzerEngine()
_fc_engine = PEMFuelCellEngine()
_market = MarketAgent()


class ElectrolyzeRequest(BaseModel):
    """Payload to simulate solar surplus electrolysis."""
    surplus_solar_kw: float = Field(12.0, ge=0.0)
    duration_hours: float = Field(4.0, ge=0.1, le=24.0)
    current_h2_stored_kg: float = Field(8.0, ge=0.0, le=25.0)


class FuelCellRequest(BaseModel):
    """Payload to dispatch PEM fuel cell backup."""
    load_kw: float = Field(6.0, ge=0.0, le=30.0)
    stored_h2_kg: float = Field(12.0, ge=0.0, le=25.0)


@router.get("/telemetry")
def get_green_hydrogen_telemetry() -> dict[str, Any]:
    """Retrieves live electrolyzer H2 yield, fuel cell autonomy, and arbitrage ROI."""
    elec = _elec_engine.run_electrolysis()
    fc = _fc_engine.dispatch_fuel_cell()
    economics = _market.evaluate_green_hydrogen_roi(
        peak_kwh_displaced=24.0,
        o2_byproduct_kg=elec.o2_byproduct_kg,
    )
    return {
        "system_status": "GREEN_H2_MICROGRID_ACTIVE",
        "electrolyzer": elec.model_dump(),
        "fuel_cell": fc.model_dump(),
        "economics": economics,
    }


@router.post("/electrolyze", response_model=ElectrolyzerRunResult)
def run_electrolyzer(req: ElectrolyzeRequest) -> ElectrolyzerRunResult:
    """Simulates PEM water electrolysis from surplus solar power."""
    return _elec_engine.run_electrolysis(
        surplus_solar_kw=req.surplus_solar_kw,
        duration_hours=req.duration_hours,
        current_h2_stored_kg=req.current_h2_stored_kg,
    )


@router.post("/dispatch-fuel-cell", response_model=FuelCellDispatchResult)
def dispatch_fuel_cell(req: FuelCellRequest) -> FuelCellDispatchResult:
    """Dispatches PEM fuel cell and calculates remaining H2 autonomy."""
    return _fc_engine.dispatch_fuel_cell(load_kw=req.load_kw, stored_h2_kg=req.stored_h2_kg)
