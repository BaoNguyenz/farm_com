"""
REST API Endpoints for Biomass Pyrolysis Biochar Reactor & Soil CEC Amendment.
"""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.agents.market import MarketAgent
from backend.core.biochar_soil_cec import (
    BiocharSoilAmendmentResult,
    BiocharSoilCECEngine,
)
from backend.core.pyrolysis_biochar import (
    PyrolysisBiocharEngine,
    PyrolysisReactorResult,
)

router = APIRouter(prefix="/pyrolysis-biochar", tags=["Biomass Pyrolysis & Biochar"])

_pyr_engine = PyrolysisBiocharEngine()
_cec_engine = BiocharSoilCECEngine()
_market = MarketAgent()


class PyrolysisRequest(BaseModel):
    """Payload to simulate slow pyrolysis reactor."""
    dry_biomass_input_kg: float = Field(200.0, gt=0.0)
    pyrolysis_temp_c: float = Field(500.0, ge=250.0, le=800.0)


class SoilUpgradeRequest(BaseModel):
    """Payload to evaluate biochar soil CEC and pH upgrade."""
    biochar_dose_t_ha: float = Field(10.0, ge=0.0)
    baseline_cec_cmol_kg: float = Field(14.0, gt=0.0)
    baseline_soil_ph: float = Field(5.3, ge=3.5, le=8.5)


@router.get("/telemetry")
def get_pyrolysis_telemetry() -> dict[str, Any]:
    """Retrieves live pyrolysis biochar yield, soil CEC upgrade, and batch value."""
    pyr = _pyr_engine.simulate_pyrolysis()
    soil = _cec_engine.evaluate_soil_upgrade()
    economics = _market.evaluate_pyrolysis_biochar_roi(
        biochar_kg=pyr.biochar_yield_kg,
        syngas_kwh=pyr.syngas_thermal_kwh,
    )
    return {
        "system_status": "PYROLYSIS_BIOCHAR_ACTIVE",
        "pyrolysis": pyr.model_dump(),
        "soil_upgrade": soil.model_dump(),
        "economics": economics,
    }


@router.post("/simulate-pyrolysis", response_model=PyrolysisReactorResult)
def simulate_pyrolysis(req: PyrolysisRequest) -> PyrolysisReactorResult:
    """Simulates slow pyrolysis biochar yield and H/C permanence."""
    return _pyr_engine.simulate_pyrolysis(
        dry_biomass_input_kg=req.dry_biomass_input_kg,
        pyrolysis_temp_c=req.pyrolysis_temp_c,
    )


@router.post("/evaluate-soil-upgrade", response_model=BiocharSoilAmendmentResult)
def evaluate_soil_upgrade(req: SoilUpgradeRequest) -> BiocharSoilAmendmentResult:
    """Evaluates biochar CEC, pH buffering, and AWC upgrade."""
    return _cec_engine.evaluate_soil_upgrade(
        biochar_dose_t_ha=req.biochar_dose_t_ha,
        baseline_cec_cmol_kg=req.baseline_cec_cmol_kg,
        baseline_soil_ph=req.baseline_soil_ph,
    )
