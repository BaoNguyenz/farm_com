"""
REST API Endpoints for Soft-Gripper Harvesting Robot, 3D Vision & Field Packing.
"""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.agents.market import MarketAgent
from backend.core.field_pack_logistics import FieldPackLogisticsEngine, FieldPackResult
from backend.core.ripeness_vision_3d import RipenessVision3DEngine, RipenessVisionResult
from backend.core.soft_gripper_kinematics import (
    SoftGripperKinematicsEngine,
    SoftGripperResult,
)

router = APIRouter(prefix="/harvest-robot", tags=["Soft-Gripper Harvesting Robot"])

_grip_engine = SoftGripperKinematicsEngine()
_vis_engine = RipenessVision3DEngine()
_pack_engine = FieldPackLogisticsEngine()
_market = MarketAgent()


class PickRequest(BaseModel):
    """Payload to simulate pneumatic soft-gripper pick cycle."""
    pneumatic_pressure_kpa: float = Field(28.0, gt=0.0)
    contact_area_cm2: float = Field(4.5, gt=0.0)
    arm_speed_factor: float = Field(1.0, gt=0.0)


class VisionRequest(BaseModel):
    """Payload to evaluate 3D ripeness & peduncle localization."""
    cie_lab_a_star: float = Field(34.0)
    red_surface_coverage_pct: float = Field(92.0, ge=0.0, le=100.0)


@router.get("/telemetry")
def get_harvest_robot_telemetry() -> dict[str, Any]:
    """Retrieves live soft-gripper pressure, 3D vision ripeness, and field packing ROI."""
    grip = _grip_engine.simulate_pick_cycle()
    vis = _vis_engine.evaluate_fruit_target()
    pack = _pack_engine.simulate_field_packing()
    economics = _market.evaluate_harvest_robot_roi(grade_aaa_kg=pack.grade_aaa_packed_kg)
    return {
        "system_status": "HARVEST_ROBOT_ACTIVE",
        "soft_gripper": grip.model_dump(),
        "ripeness_vision": vis.model_dump(),
        "field_packing": pack.model_dump(),
        "economics": economics,
    }


@router.post("/simulate-pick", response_model=SoftGripperResult)
def simulate_pick(req: PickRequest) -> SoftGripperResult:
    """Simulates soft-gripper Hertzian contact stress and throughput."""
    return _grip_engine.simulate_pick_cycle(
        pneumatic_pressure_kpa=req.pneumatic_pressure_kpa,
        contact_area_cm2=req.contact_area_cm2,
        arm_speed_factor=req.arm_speed_factor,
    )


@router.post("/evaluate-vision", response_model=RipenessVisionResult)
def evaluate_vision(req: VisionRequest) -> RipenessVisionResult:
    """Evaluates CIE Lab ripeness and 3D stem-cut readiness."""
    return _vis_engine.evaluate_fruit_target(
        cie_lab_a_star=req.cie_lab_a_star,
        red_surface_coverage_pct=req.red_surface_coverage_pct,
    )


@router.post("/simulate-packing", response_model=FieldPackResult)
def simulate_packing(total_picked_kg: float = 120.0, defect_rate_pct: float = 4.5) -> FieldPackResult:
    """Simulates autonomous Grade AAA punnet filling."""
    return _pack_engine.simulate_field_packing(total_picked_kg=total_picked_kg, defect_rate_pct=defect_rate_pct)
