"""
REST API Endpoints for Solar-Thermal Desiccant Dehumidifier & Botrytis Lockout.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.botrytis_dew_lockout import (
    BotrytisDewLockoutEngine,
    BotrytisLockoutResult,
)
from backend.core.desiccant_dehumidifier import (
    DesiccantDehumidifierEngine,
    DesiccantDehumidifierResult,
)

router = APIRouter(prefix="/desiccant-humidity", tags=["Solar Desiccant & Botrytis Lockout"])

_des_engine = DesiccantDehumidifierEngine()
_bot_engine = BotrytisDewLockoutEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_desiccant_humidity_telemetry() -> dict[str, Any]:
    """Retrieves live desiccant RH drop, Botrytis dew-point lockout, and ROI."""
    des = _des_engine.dehumidify_air()
    bot = _bot_engine.evaluate_lockout(relative_humidity_pct=des.outlet_rh_pct)
    economics = _market.evaluate_desiccant_humidity_roi(
        compressor_kwh_saved_pct=des.compressor_kwh_saved_pct,
        botrytis_locked_out=bot.botrytis_locked_out,
    )
    return {
        "system_status": "DESICCANT_BOTRYTIS_LOCKED_OUT",
        "desiccant_dehumidifier": des.model_dump(),
        "botrytis_lockout": bot.model_dump(),
        "economics": economics,
    }


@router.post("/dehumidify", response_model=DesiccantDehumidifierResult)
def dehumidify(
    inlet_rh_pct: float = 91.0,
    solar_regen_temp_c: float = 64.0,
) -> DesiccantDehumidifierResult:
    """Simulates CaCl2 liquid-desiccant greenhouse dehumidification."""
    return _des_engine.dehumidify_air(inlet_rh_pct=inlet_rh_pct, solar_regen_temp_c=solar_regen_temp_c)


@router.post("/evaluate-lockout", response_model=BotrytisLockoutResult)
def evaluate_lockout(
    air_temp_c: float = 18.0,
    relative_humidity_pct: float = 65.0,
) -> BotrytisLockoutResult:
    """Evaluates Botrytis gray-mold lockout via dew-point margin."""
    return _bot_engine.evaluate_lockout(air_temp_c=air_temp_c, relative_humidity_pct=relative_humidity_pct)
