"""
REST API Endpoints for 2.45 GHz Microwave Soil Dielectric Sterilization & Nematode Control.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.microwave_soil_sterilizer import (
    MicrowaveSoilResult,
    MicrowaveSoilSterilizerEngine,
)
from backend.core.nematode_thermal_kill import (
    NematodeThermalKillEngine,
    NematodeThermalResult,
)

router = APIRouter(prefix="/microwave-soil", tags=["Microwave Soil Sterilization & Nematode Control"])

_mw_engine = MicrowaveSoilSterilizerEngine()
_nem_engine = NematodeThermalKillEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_microwave_soil_telemetry() -> dict[str, Any]:
    """Retrieves live 2.45 GHz soil dielectric heating, nematode mortality, and fumigant-free ROI."""
    mw = _mw_engine.sterilize_bed()
    nem = _nem_engine.evaluate_thermal_kill(soil_temp_c=mw.target_soil_temp_c)
    economics = _market.evaluate_microwave_soil_roi(
        nematode_kill_pct=nem.nematode_kill_pct,
        weed_seed_inactivation_pct=nem.weed_seed_inactivation_pct,
    )
    return {
        "system_status": "MICROWAVE_SOIL_READY",
        "microwave_sterilizer": mw.model_dump(),
        "nematode_thermal_kill": nem.model_dump(),
        "economics": economics,
    }


@router.post("/sterilize-bed", response_model=MicrowaveSoilResult)
def sterilize_bed(
    magnetron_power_kw: float = 6.0,
    dwell_seconds: float = 42.0,
    soil_moisture_pct: float = 24.0,
) -> MicrowaveSoilResult:
    """Simulates 2.45 GHz microwave dielectric soil heating."""
    return _mw_engine.sterilize_bed(
        magnetron_power_kw=magnetron_power_kw,
        dwell_seconds=dwell_seconds,
        soil_moisture_pct=soil_moisture_pct,
    )


@router.post("/evaluate-nematode-kill", response_model=NematodeThermalResult)
def evaluate_nematode_kill(
    soil_temp_c: float = 74.9,
    holding_minutes: float = 3.5,
) -> NematodeThermalResult:
    """Evaluates thermal mortality of Meloidogyne nematodes and weed seeds."""
    return _nem_engine.evaluate_thermal_kill(
        soil_temp_c=soil_temp_c,
        holding_minutes=holding_minutes,
    )
