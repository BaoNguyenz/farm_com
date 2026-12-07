"""
REST API Endpoints for Cryogenic Germplasm Seed Vault & Viability Telemetry.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.cryo_seed_vault import CryoSeedVaultEngine, CryoVaultResult
from backend.core.germplasm_viability import (
    GermplasmViabilityEngine,
    GermplasmViabilityResult,
)

router = APIRouter(prefix="/cryo-vault", tags=["Cryogenic Germplasm Seed Vault"])

_vault_engine = CryoSeedVaultEngine()
_viability_engine = GermplasmViabilityEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_cryo_vault_telemetry() -> dict[str, Any]:
    """Retrieves live LN2 dewar stability, germplasm viability, and biodiversity value."""
    dewar = _vault_engine.inspect_dewar()
    viability = _viability_engine.assess_viability()
    economics = _market.evaluate_cryo_vault_roi(
        stored_accessions=48,
        post_thaw_viability_pct=viability.post_thaw_viability_pct,
    )
    return {
        "system_status": "CRYO_VAULT_VITRIFIED",
        "dewar_telemetry": dewar.model_dump(),
        "germplasm_viability": viability.model_dump(),
        "economics": economics,
    }


@router.post("/inspect-dewar", response_model=CryoVaultResult)
def inspect_dewar(
    dewar_id: str = "CRYO-DALAT-01",
    chamber_temp_c: float = -192.4,
    ln2_level_pct: float = 78.0,
    boil_off_rate_l_day: float = 1.6,
) -> CryoVaultResult:
    """Inspects LN2 dewar reserve and vitrification temperature."""
    return _vault_engine.inspect_dewar(
        dewar_id=dewar_id,
        chamber_temp_c=chamber_temp_c,
        ln2_level_pct=ln2_level_pct,
        boil_off_rate_l_day=boil_off_rate_l_day,
    )


@router.post("/assess-viability", response_model=GermplasmViabilityResult)
def assess_viability(
    accession_id: str = "FRAGARIA-HL-08",
    seed_moisture_pct: float = 6.5,
    cooling_rate_c_min: float = 120.0,
) -> GermplasmViabilityResult:
    """Assesses post-thaw germplasm viability and ice crystallization risk."""
    return _viability_engine.assess_viability(
        accession_id=accession_id,
        seed_moisture_pct=seed_moisture_pct,
        cooling_rate_c_min=cooling_rate_c_min,
    )
