"""
REST API Endpoints for Atmospheric Fog Harvesting & MOF-303 Solar Water Harvester.
"""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.agents.market import MarketAgent
from backend.core.fog_harvesting import FogHarvestingEngine, FogHarvestResult
from backend.core.mof_water_harvester import MOFHarvestResult, MOFWaterHarvesterEngine

router = APIRouter(prefix="/atmospheric-water", tags=["Atmospheric Fog & MOF Water Harvesting"])

_fog_engine = FogHarvestingEngine()
_mof_engine = MOFWaterHarvesterEngine()
_market = MarketAgent()


class FogRequest(BaseModel):
    """Payload to simulate Raschel mesh fog collection."""
    mesh_area_m2: float = Field(40.0, gt=0.0)
    wind_speed_m_s: float = Field(3.2, ge=0.0)
    fog_lwc_g_m3: float = Field(0.45, ge=0.0)
    fog_duration_hours: float = Field(4.5, ge=0.0)


class MOFRequest(BaseModel):
    """Payload to simulate MOF-303 solar sorption-desorption cycle."""
    mof_bed_mass_kg: float = Field(25.0, gt=0.0)
    ambient_rh_pct: float = Field(42.0, ge=5.0, le=100.0)
    solar_desorption_temp_c: float = Field(82.0, ge=20.0, le=120.0)


@router.get("/telemetry")
def get_atmospheric_water_telemetry() -> dict[str, Any]:
    """Retrieves live fog net yield, MOF-303 solar desorption output, and water value."""
    fog = _fog_engine.simulate_fog_collection()
    mof = _mof_engine.simulate_mof_cycle()
    total_l = fog.water_harvested_liters + mof.water_produced_liters_per_cycle
    economics = _market.evaluate_atmospheric_water_roi(total_liters_harvested=total_l)
    return {
        "system_status": "ATMOSPHERIC_WATER_HARVEST_ACTIVE",
        "fog_harvesting": fog.model_dump(),
        "mof_harvester": mof.model_dump(),
        "total_ultrapure_water_l_day": round(total_l, 1),
        "economics": economics,
    }


@router.post("/simulate-fog", response_model=FogHarvestResult)
def simulate_fog(req: FogRequest) -> FogHarvestResult:
    """Simulates Raschel mesh fog water harvesting."""
    return _fog_engine.simulate_fog_collection(
        mesh_area_m2=req.mesh_area_m2,
        wind_speed_m_s=req.wind_speed_m_s,
        fog_lwc_g_m3=req.fog_lwc_g_m3,
        fog_duration_hours=req.fog_duration_hours,
    )


@router.post("/simulate-mof", response_model=MOFHarvestResult)
def simulate_mof(req: MOFRequest) -> MOFHarvestResult:
    """Simulates MOF-303 atmospheric water sorption and solar desorption."""
    return _mof_engine.simulate_mof_cycle(
        mof_bed_mass_kg=req.mof_bed_mass_kg,
        ambient_rh_pct=req.ambient_rh_pct,
        solar_desorption_temp_c=req.solar_desorption_temp_c,
    )
