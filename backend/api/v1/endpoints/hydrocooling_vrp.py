"""
REST API Endpoints for Post-Harvest Hydrocooling & Cold-Chain VRP Logistics.
"""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.agents.market import MarketAgent
from backend.core.cold_chain_vrp import (
    ColdChainRoutePlan,
    ColdChainVRPEngine,
    DeliveryStop,
)
from backend.core.hydrocooling_thermal import (
    HydrocoolingResult,
    HydrocoolingThermalEngine,
)

router = APIRouter(prefix="/hydrocooling-vrp", tags=["Hydrocooling & Cold-Chain VRP"])

_hydro_engine = HydrocoolingThermalEngine()
_vrp_engine = ColdChainVRPEngine()
_market = MarketAgent()


class HydrocoolingRequest(BaseModel):
    """Payload to simulate post-harvest hydrocooling batch."""
    produce_mass_kg: float = Field(500.0, gt=0.0)
    initial_pulp_temp_c: float = Field(24.0, ge=2.0, le=45.0)
    water_temp_c: float = Field(1.0, ge=0.0, le=10.0)
    immersion_time_min: float = Field(26.0, ge=1.0, le=120.0)


class RouteRequest(BaseModel):
    """Payload to evaluate cold-chain delivery route."""
    stops: list[DeliveryStop]
    setpoint_temp_c: float = Field(2.0, ge=-20.0, le=15.0)


@router.get("/telemetry")
def get_hydrocooling_vrp_telemetry() -> dict[str, Any]:
    """Retrieves live hydrocooling t_7/8 status, Dalat-HCMC reefer route, and ROI."""
    hydro = _hydro_engine.simulate_hydrocooling()
    stops = [
        DeliveryStop(stop_id="HUB-BAOLOC", distance_km=110.0, demand_kg=400.0, ambient_temp_c=27.0),
        DeliveryStop(stop_id="SGN-AIR-CARGO", distance_km=190.0, demand_kg=800.0, ambient_temp_c=32.0),
    ]
    route = _vrp_engine.evaluate_route(stops)
    economics = _market.evaluate_hydrocooling_vrp_roi(
        cargo_kg=route.total_cargo_kg,
        chiller_kwh=hydro.chiller_electricity_kwh,
        reefer_kwh=route.reefer_compressor_energy_kwh,
    )
    return {
        "logistics_status": "HYDROCOOLING_VRP_ACTIVE",
        "hydrocooling": hydro.model_dump(),
        "route_plan": route.model_dump(),
        "economics": economics,
    }


@router.post("/simulate-hydrocooling", response_model=HydrocoolingResult)
def simulate_hydrocooling(req: HydrocoolingRequest) -> HydrocoolingResult:
    """Simulates seven-eighths cooling time and chiller load."""
    return _hydro_engine.simulate_hydrocooling(
        produce_mass_kg=req.produce_mass_kg,
        initial_pulp_temp_c=req.initial_pulp_temp_c,
        water_temp_c=req.water_temp_c,
        immersion_time_min=req.immersion_time_min,
    )


@router.post("/evaluate-route", response_model=ColdChainRoutePlan)
def evaluate_cold_chain_route(req: RouteRequest) -> ColdChainRoutePlan:
    """Evaluates multi-stop reefer thermal leakage and Grade AAA arrival."""
    return _vrp_engine.evaluate_route(stops=req.stops, setpoint_temp_c=req.setpoint_temp_c)
