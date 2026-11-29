"""
REST API Endpoints for Closed-Loop Geothermal Borehole & Greenhouse Heat Pump.
"""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.agents.market import MarketAgent
from backend.core.geothermal_borehole import (
    BoreholeThermalState,
    GeothermalBoreholeEngine,
)
from backend.core.greenhouse_heat_pump import (
    GreenhouseHeatPumpEngine,
    HeatPumpDispatchResult,
)

router = APIRouter(prefix="/geothermal", tags=["Geothermal Borehole & Greenhouse Heat Pump"])

_borehole_engine = GeothermalBoreholeEngine()
_hp_engine = GreenhouseHeatPumpEngine()
_market = MarketAgent()


class BoreholeRequest(BaseModel):
    """Payload to simulate vertical geothermal borehole loop."""
    borehole_depth_m: float = Field(100.0, gt=10.0)
    num_boreholes: int = Field(2, ge=1, le=20)
    heat_extraction_w: float = Field(8500.0, ge=0.0)
    undisturbed_ground_temp_c: float = Field(18.5)


class HeatPumpRequest(BaseModel):
    """Payload to evaluate nocturnal greenhouse GSHP dispatch."""
    outside_temp_c: float = Field(4.0, ge=-10.0, le=30.0)
    target_greenhouse_temp_c: float = Field(14.0, ge=5.0, le=30.0)
    source_fluid_temp_c: float = Field(11.5)


@router.get("/telemetry")
def get_geothermal_telemetry() -> dict[str, Any]:
    """Retrieves live borehole loop temperature, GSHP COP, and frost protection savings."""
    borehole = _borehole_engine.simulate_borehole_loop()
    hp = _hp_engine.evaluate_nocturnal_heating(source_fluid_temp_c=borehole.loop_fluid_entering_hp_temp_c)
    economics = _market.evaluate_geothermal_heating_roi(
        compressor_power_w=hp.compressor_power_w,
        resistive_heater_power_w=hp.resistive_heater_power_w,
    )
    return {
        "system_status": "GEOTHERMAL_GSHP_ACTIVE",
        "borehole": borehole.model_dump(),
        "heat_pump": hp.model_dump(),
        "economics": economics,
    }


@router.post("/simulate-borehole", response_model=BoreholeThermalState)
def simulate_borehole(req: BoreholeRequest) -> BoreholeThermalState:
    """Simulates vertical closed-loop ground heat exchanger conduction."""
    return _borehole_engine.simulate_borehole_loop(
        borehole_depth_m=req.borehole_depth_m,
        num_boreholes=req.num_boreholes,
        heat_extraction_w=req.heat_extraction_w,
        undisturbed_ground_temp_c=req.undisturbed_ground_temp_c,
    )


@router.post("/evaluate-heat-pump", response_model=HeatPumpDispatchResult)
def evaluate_heat_pump(req: HeatPumpRequest) -> HeatPumpDispatchResult:
    """Computes GSHP Carnot COP and nocturnal frost heating savings."""
    return _hp_engine.evaluate_nocturnal_heating(
        outside_temp_c=req.outside_temp_c,
        target_greenhouse_temp_c=req.target_greenhouse_temp_c,
        source_fluid_temp_c=req.source_fluid_temp_c,
    )
