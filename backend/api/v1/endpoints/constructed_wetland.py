"""
REST API Endpoints for Constructed Wetland Bio-Remediation & Phytoremediation.
"""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.agents.market import MarketAgent
from backend.core.phytoremediation_nutrients import (
    PhytoremediationNutrientsEngine,
    PhytoremediationResult,
)
from backend.core.wetland_hydraulics import (
    WetlandHydraulicResult,
    WetlandHydraulicsEngine,
)

router = APIRouter(prefix="/constructed-wetland", tags=["Constructed Wetland Bio-Remediation"])

_hyd_engine = WetlandHydraulicsEngine()
_phyto_engine = PhytoremediationNutrientsEngine()
_market = MarketAgent()


class WetlandBedRequest(BaseModel):
    """Payload to simulate subsurface wetland hydraulics."""
    bed_area_m2: float = Field(80.0, gt=1.0)
    flow_m3_day: float = Field(6.0, gt=0.1)
    influent_bod5_mg_l: float = Field(180.0, ge=0.0)


class NutrientStrippingRequest(BaseModel):
    """Payload to evaluate macrophyte N/P polishing."""
    influent_nitrate_mg_l: float = Field(48.0, ge=0.0)
    influent_phosphate_mg_l: float = Field(8.5, ge=0.0)
    hrt_days: float = Field(3.3, gt=0.0)


@router.get("/telemetry")
def get_wetland_telemetry() -> dict[str, Any]:
    """Retrieves live wetland BOD5 removal, N/P polishing, and water reuse ROI."""
    hyd = _hyd_engine.simulate_wetland_bed()
    phyto = _phyto_engine.evaluate_nutrient_stripping(hrt_days=hyd.hydraulic_retention_days)
    economics = _market.evaluate_constructed_wetland_roi(
        flow_m3_day=hyd.flow_m3_day,
        biomass_kg_day=phyto.harvestable_macrophyte_biomass_kg,
    )
    return {
        "system_status": "CONSTRUCTED_WETLAND_ACTIVE",
        "hydraulics": hyd.model_dump(),
        "phytoremediation": phyto.model_dump(),
        "economics": economics,
    }


@router.post("/simulate-bed", response_model=WetlandHydraulicResult)
def simulate_wetland_bed(req: WetlandBedRequest) -> WetlandHydraulicResult:
    """Simulates Kadlec-Knight BOD5 decay and HRT."""
    return _hyd_engine.simulate_wetland_bed(
        bed_area_m2=req.bed_area_m2,
        flow_m3_day=req.flow_m3_day,
        influent_bod5_mg_l=req.influent_bod5_mg_l,
    )


@router.post("/evaluate-nutrients", response_model=PhytoremediationResult)
def evaluate_nutrients(req: NutrientStrippingRequest) -> PhytoremediationResult:
    """Evaluates macrophyte nitrate/phosphate stripping."""
    return _phyto_engine.evaluate_nutrient_stripping(
        influent_nitrate_mg_l=req.influent_nitrate_mg_l,
        influent_phosphate_mg_l=req.influent_phosphate_mg_l,
        hrt_days=req.hrt_days,
    )
