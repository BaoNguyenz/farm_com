"""
REST API Endpoints for Inductive Wireless Charging & Autonomous Fleet Dock.
"""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.agents.market import MarketAgent
from backend.core.fleet_dock_scheduler import (
    DockScheduleResult,
    FleetDockSchedulerEngine,
)
from backend.core.inductive_charging import (
    InductiveChargeResult,
    InductiveChargingEngine,
)

router = APIRouter(prefix="/wireless-dock", tags=["Wireless Inductive Fleet Dock"])

_chg_engine = InductiveChargingEngine()
_dock_engine = FleetDockSchedulerEngine()
_market = MarketAgent()


class InductiveRequest(BaseModel):
    """Payload to evaluate inductive coil alignment and transfer."""
    transmitter_power_w: float = Field(650.0, gt=0.0)
    lateral_misalignment_cm: float = Field(1.5, ge=0.0)
    air_gap_cm: float = Field(4.0, ge=0.5)


class DockQueueRequest(BaseModel):
    """Payload to schedule multi-unit dock turnaround."""
    queued_units: int = Field(4, ge=1)
    dock_pads_available: int = Field(2, ge=1)
    avg_current_soc_pct: float = Field(25.0, ge=0.0, le=90.0)


@router.get("/telemetry")
def get_wireless_dock_telemetry() -> dict[str, Any]:
    """Retrieves live inductive efficiency, dock queue turnaround, and savings."""
    chg = _chg_engine.evaluate_wireless_transfer()
    dock = _dock_engine.schedule_dock_queue(delivered_power_w=chg.delivered_power_w)
    economics = _market.evaluate_wireless_dock_roi(
        queued_units=dock.queued_units,
        delivered_power_w=chg.delivered_power_w,
    )
    return {
        "system_status": "WIRELESS_DOCK_ACTIVE",
        "inductive_transfer": chg.model_dump(),
        "dock_schedule": dock.model_dump(),
        "economics": economics,
    }


@router.post("/evaluate-transfer", response_model=InductiveChargeResult)
def evaluate_transfer(req: InductiveRequest) -> InductiveChargeResult:
    """Evaluates resonant coil coupling and pad thermal state."""
    return _chg_engine.evaluate_wireless_transfer(
        transmitter_power_w=req.transmitter_power_w,
        lateral_misalignment_cm=req.lateral_misalignment_cm,
        air_gap_cm=req.air_gap_cm,
    )


@router.post("/schedule-dock", response_model=DockScheduleResult)
def schedule_dock(req: DockQueueRequest) -> DockScheduleResult:
    """Schedules multi-robot wireless charging turnaround."""
    return _dock_engine.schedule_dock_queue(
        queued_units=req.queued_units,
        dock_pads_available=req.dock_pads_available,
        avg_current_soc_pct=req.avg_current_soc_pct,
    )
