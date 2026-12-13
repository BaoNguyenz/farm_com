"""
REST API Endpoints for In-Pipe Micro-Hydro Vortex Turbine & Surge Guard.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.inpipe_micro_hydro import InPipeHydroResult, InPipeMicroHydroEngine
from backend.core.surge_water_hammer_guard import (
    SurgeGuardResult,
    SurgeWaterHammerGuardEngine,
)

router = APIRouter(prefix="/inpipe-hydro", tags=["In-Pipe Micro-Hydro & Surge Guard"])

_hydro_engine = InPipeMicroHydroEngine()
_surge_engine = SurgeWaterHammerGuardEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_inpipe_hydro_telemetry() -> dict[str, Any]:
    """Retrieves live in-pipe micro-hydro kW recovery, surge safety, and ROI."""
    hydro = _hydro_engine.recover_pipe_energy()
    surge = _surge_engine.assess_surge()
    economics = _market.evaluate_inpipe_hydro_roi(
        daily_energy_kwh=hydro.daily_energy_kwh,
        pipe_burst_safe=surge.pipe_burst_safe,
    )
    return {
        "system_status": "INPIPE_HYDRO_ACTIVE",
        "inpipe_hydro": hydro.model_dump(),
        "surge_guard": surge.model_dump(),
        "economics": economics,
    }


@router.post("/recover-energy", response_model=InPipeHydroResult)
def recover_energy(
    flow_rate_l_s: float = 8.5,
    total_head_m: float = 48.0,
    required_downstream_head_m: float = 18.0,
) -> InPipeHydroResult:
    """Simulates gravity-fed pipe vortex turbine power recovery."""
    return _hydro_engine.recover_pipe_energy(
        flow_rate_l_s=flow_rate_l_s,
        total_head_m=total_head_m,
        required_downstream_head_m=required_downstream_head_m,
    )


@router.post("/assess-surge", response_model=SurgeGuardResult)
def assess_surge(
    flow_velocity_m_s: float = 1.9,
    valve_closure_sec: float = 4.5,
    static_pressure_bar: float = 3.2,
) -> SurgeGuardResult:
    """Evaluates Joukowsky water-hammer surge pressure."""
    return _surge_engine.assess_surge(
        flow_velocity_m_s=flow_velocity_m_s,
        valve_closure_sec=valve_closure_sec,
        static_pressure_bar=static_pressure_bar,
    )
