"""
REST API Endpoints for Electro-Osmotic Soil Desalination & SAR Remediation.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.electro_osmosis_desalination import (
    ElectroOsmosisDesalinationEngine,
    ElectroOsmosisResult,
)
from backend.core.sodium_sar_remediation import (
    SodiumSARRemediationEngine,
    SodiumSARResult,
)

router = APIRouter(prefix="/electro-desalination", tags=["Electro-Osmotic Soil Desalination"])

_eo_engine = ElectroOsmosisDesalinationEngine()
_sar_engine = SodiumSARRemediationEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_electro_desalination_telemetry() -> dict[str, Any]:
    """Retrieves live electro-osmotic EC drop, SAR index, and freshwater savings ROI."""
    eo = _eo_engine.desalinate_root_zone()
    sar = _sar_engine.remediate_sodic_soil()
    economics = _market.evaluate_electro_desalination_roi(
        freshwater_saved_pct=eo.freshwater_saved_pct,
        desalination_safe=eo.desalination_safe,
    )
    return {
        "system_status": "ELECTRO_DESALINATION_SAFE",
        "electro_osmosis": eo.model_dump(),
        "sodium_sar": sar.model_dump(),
        "economics": economics,
    }


@router.post("/desalinate", response_model=ElectroOsmosisResult)
def desalinate(
    voltage_gradient_v_cm: float = 1.4,
    initial_ec_ds_m: float = 4.8,
    treatment_hours: float = 8.0,
) -> ElectroOsmosisResult:
    """Simulates DC electro-osmotic root-zone salt migration."""
    return _eo_engine.desalinate_root_zone(
        voltage_gradient_v_cm=voltage_gradient_v_cm,
        initial_ec_ds_m=initial_ec_ds_m,
        treatment_hours=treatment_hours,
    )


@router.post("/remediate-sar", response_model=SodiumSARResult)
def remediate_sar(
    na_meq_l: float = 12.0,
    ca_mg_meq_l: float = 16.0,
) -> SodiumSARResult:
    """Computes SAR and gypsum amendment requirement."""
    return _sar_engine.remediate_sodic_soil(na_meq_l=na_meq_l, ca_mg_meq_l=ca_mg_meq_l)
