"""
REST API Endpoints for Aqueous Ozone Micro-Nanobubble Disinfection & ORP Control.
"""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.core.ozone_nanobubble import (
    OzoneDisinfectionResult,
    OzoneNanobubbleEngine,
    OzonePathogenTarget,
)
from backend.core.ozone_root_sanitation import (
    OzonePlantSizing,
    OzoneRootSanitationEngine,
)

router = APIRouter(prefix="/ozone-sanitation", tags=["Aqueous Ozone & Nanobubble Sanitation"])

_o3_engine = OzoneNanobubbleEngine()
_skid_engine = OzoneRootSanitationEngine()
_agronomist = AgronomistAgent()
_market = MarketAgent()


class SimulateOzoneRequest(BaseModel):
    """Payload to simulate aqueous ozone disinfection kinetics."""
    target_pathogen: OzonePathogenTarget = OzonePathogenTarget.PYTHIUM_ULTIMUM
    initial_ozone_mg_l: float = Field(1.2, ge=0.1, le=10.0)
    water_temp_c: float = Field(21.0, ge=5.0, le=40.0)
    water_ph: float = Field(6.8, ge=4.0, le=9.5)
    contact_time_min: float = Field(10.0, ge=0.5, le=60.0)
    nanobubble_enabled: bool = True


class SizeSkidRequest(BaseModel):
    """Payload to size corona-discharge ozone skid and verify ORP band."""
    water_flow_m3_h: float = Field(4.0, ge=0.5, le=50.0)
    target_dose_mg_l: float = Field(1.5, ge=0.2, le=5.0)
    post_contact_residual_mg_l: float = Field(0.35, ge=0.0, le=5.0)
    water_ph: float = Field(6.5, ge=4.5, le=9.0)


@router.get("/telemetry")
def get_ozone_sanitation_telemetry() -> dict[str, Any]:
    """Retrieves live ozone disinfection, ORP redox, DO super-saturation, and ROI."""
    disinfection = _o3_engine.simulate_disinfection_cycle(
        target_pathogen=OzonePathogenTarget.PYTHIUM_ULTIMUM,
        initial_ozone_mg_l=1.2,
        water_temp_c=21.5,
        water_ph=6.8,
        contact_time_min=10.0,
    )
    skid = _skid_engine.size_and_audit_sanitation_skid(
        water_flow_m3_h=4.0,
        target_dose_mg_l=1.5,
        post_contact_residual_mg_l=disinfection.residual_ozone_mg_l,
        water_ph=6.8,
    )
    audit = _agronomist.audit_ozone_root_sanitation(
        log_reduction=disinfection.log_reduction,
        residual_ozone_mg_l=disinfection.residual_ozone_mg_l,
        dissolved_oxygen_mg_l=disinfection.dissolved_oxygen_mg_l,
    )
    economics = _market.evaluate_ozone_sanitation_roi(
        water_volume_m3_day=24.0,
        generator_power_w=skid.generator_power_w,
    )
    return {
        "system_status": "OZONE_NANOBUBBLE_ACTIVE",
        "disinfection": disinfection.model_dump(),
        "skid_sizing": skid.model_dump(),
        "safety_audit": audit,
        "economics": economics,
    }


@router.post("/simulate-disinfection", response_model=OzoneDisinfectionResult)
def simulate_ozone_disinfection(req: SimulateOzoneRequest) -> OzoneDisinfectionResult:
    """Simulates Chick-Watson pathogen log-reduction and DO boost."""
    return _o3_engine.simulate_disinfection_cycle(
        target_pathogen=req.target_pathogen,
        initial_ozone_mg_l=req.initial_ozone_mg_l,
        water_temp_c=req.water_temp_c,
        water_ph=req.water_ph,
        contact_time_min=req.contact_time_min,
        nanobubble_enabled=req.nanobubble_enabled,
    )


@router.post("/size-skid", response_model=OzonePlantSizing)
def size_ozone_skid(req: SizeSkidRequest) -> OzonePlantSizing:
    """Sizes corona-discharge ozone generator and checks ORP safety."""
    return _skid_engine.size_and_audit_sanitation_skid(
        water_flow_m3_h=req.water_flow_m3_h,
        target_dose_mg_l=req.target_dose_mg_l,
        post_contact_residual_mg_l=req.post_contact_residual_mg_l,
        water_ph=req.water_ph,
    )
