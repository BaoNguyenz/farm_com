"""
REST API Endpoints for Biodegradable PHA Bio-Mulch & Microplastic-Free Soil Audit.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.microplastic_free_audit import (
    MicroplasticAuditResult,
    MicroplasticFreeAuditEngine,
)
from backend.core.mulch_biodegradation_rate import (
    MulchBiodegradationRateEngine,
    MulchBiodegradationResult,
)
from backend.core.pha_biomulch_film import PHABioMulchFilmEngine, PHABioMulchResult

router = APIRouter(prefix="/biomulch-audit", tags=["PHA Bio-Mulch & Microplastic-Free Audit"])

_film_engine = PHABioMulchFilmEngine()
_biodeg_engine = MulchBiodegradationRateEngine()
_audit_engine = MicroplasticFreeAuditEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_biomulch_audit_telemetry() -> dict[str, Any]:
    """Retrieves live PHA bio-mulch weed suppression, EN 17033 mineralization, and ROI."""
    film = _film_engine.evaluate_biomulch()
    biodeg = _biodeg_engine.evaluate_biodegradation()
    audit = _audit_engine.audit_soil_plastic()
    economics = _market.evaluate_biomulch_audit_roi(
        ldpe_plastic_avoided_kg_yr=audit.ldpe_plastic_avoided_kg_yr,
        microplastic_free_certified=audit.microplastic_free_certified,
    )
    return {
        "system_status": "BIOMULCH_MICROPLASTIC_FREE",
        "pha_biomulch": film.model_dump(),
        "biodegradation_rate": biodeg.model_dump(),
        "microplastic_audit": audit.model_dump(),
        "economics": economics,
    }


@router.post("/evaluate-film", response_model=PHABioMulchResult)
def evaluate_film(
    film_thickness_um: float = 25.0,
    bed_coverage_pct: float = 95.0,
) -> PHABioMulchResult:
    """Evaluates PHA bio-mulch weed & moisture performance."""
    return _film_engine.evaluate_biomulch(
        film_thickness_um=film_thickness_um,
        bed_coverage_pct=bed_coverage_pct,
    )


@router.post("/evaluate-biodegradation", response_model=MulchBiodegradationResult)
def evaluate_biodegradation(
    days_buried: int = 180,
    soil_temp_c: float = 24.0,
    soil_moisture_pct: float = 28.0,
) -> MulchBiodegradationResult:
    """Simulates EN 17033 microbial biodegradation kinetics."""
    return _biodeg_engine.evaluate_biodegradation(
        days_buried=days_buried,
        soil_temp_c=soil_temp_c,
        soil_moisture_pct=soil_moisture_pct,
    )


@router.post("/audit-soil", response_model=MicroplasticAuditResult)
def audit_soil(
    cultivated_ha: float = 4.5,
    soil_microplastic_particles_kg: float = 1.2,
) -> MicroplasticAuditResult:
    """Audits LDPE plastic avoidance and soil microplastic-free status."""
    return _audit_engine.audit_soil_plastic(
        cultivated_ha=cultivated_ha,
        soil_microplastic_particles_kg=soil_microplastic_particles_kg,
    )
