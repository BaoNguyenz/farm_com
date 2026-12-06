"""
REST API Endpoints for Electrochromic Smart Greenhouse Glazing.
"""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.agents.market import MarketAgent
from backend.core.electrochromic_glazing import (
    ElectrochromicGlazingEngine,
    GlazingOpticalResult,
)
from backend.core.glazing_energy_balance import (
    GlazingEnergyBalanceEngine,
    GlazingEnergyResult,
)

router = APIRouter(prefix="/smart-glazing", tags=["Electrochromic Smart Glazing"])

_opt_engine = ElectrochromicGlazingEngine()
_en_engine = GlazingEnergyBalanceEngine()
_market = MarketAgent()


class GlazingRequest(BaseModel):
    """Payload to modulate electrochromic glazing tint."""
    ambient_par_umol_m2_s: float = Field(1650.0, ge=0.0)
    greenhouse_air_temp_c: float = Field(31.0, ge=-5.0, le=55.0)


class CoolingSavingsRequest(BaseModel):
    """Payload to compute greenhouse solar cooling savings."""
    roof_area_m2: float = Field(400.0, gt=0.0)
    solar_irradiance_w_m2: float = Field(820.0, ge=0.0)
    shgc_tinted: float = Field(0.24, gt=0.0, le=1.0)


@router.get("/telemetry")
def get_smart_glazing_telemetry() -> dict[str, Any]:
    """Retrieves live electrochromic tint state, solar heat blocked, and savings."""
    opt = _opt_engine.modulate_glazing()
    en = _en_engine.evaluate_cooling_savings(shgc_tinted=opt.shgc_solar_heat_gain_coeff)
    economics = _market.evaluate_smart_glazing_roi(
        cooling_kwh_saved_day=en.cooling_electricity_saved_kwh_day,
        water_saved_l_day=en.evaporative_water_saved_l_day,
    )
    return {
        "system_status": "SMART_GLAZING_ACTIVE",
        "optical": opt.model_dump(),
        "energy_balance": en.model_dump(),
        "economics": economics,
    }


@router.post("/modulate", response_model=GlazingOpticalResult)
def modulate_glazing(req: GlazingRequest) -> GlazingOpticalResult:
    """Computes optimal electrochromic tint state."""
    return _opt_engine.modulate_glazing(
        ambient_par_umol_m2_s=req.ambient_par_umol_m2_s,
        greenhouse_air_temp_c=req.greenhouse_air_temp_c,
    )


@router.post("/cooling-savings", response_model=GlazingEnergyResult)
def cooling_savings(req: CoolingSavingsRequest) -> GlazingEnergyResult:
    """Calculates cooling kWh and evaporative water saved."""
    return _en_engine.evaluate_cooling_savings(
        roof_area_m2=req.roof_area_m2,
        solar_irradiance_w_m2=req.solar_irradiance_w_m2,
        shgc_tinted=req.shgc_tinted,
    )
