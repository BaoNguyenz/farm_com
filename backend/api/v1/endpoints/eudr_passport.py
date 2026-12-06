"""
REST API Endpoints for EUDR Geolocation, Cold-Chain SLA & GS1 Digital Passport.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.cold_chain_sla import ColdChainSLAEngine, ColdChainSLAResult
from backend.core.digital_passport_qr import (
    DigitalPassportQREngine,
    DigitalPassportResult,
)
from backend.core.eudr_geolocation import EUDRComplianceResult, EUDRGeolocationEngine

router = APIRouter(prefix="/eudr-passport", tags=["EUDR Digital Passport & SLA"])

_eudr_engine = EUDRGeolocationEngine()
_sla_engine = ColdChainSLAEngine()
_qr_engine = DigitalPassportQREngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_eudr_passport_telemetry() -> dict[str, Any]:
    """Retrieves live EUDR compliance, SLA escrow payout, and GS1 Digital Link QR."""
    eudr = _eudr_engine.verify_plot_compliance()
    sla = _sla_engine.settle_escrow()
    qr = _qr_engine.issue_passport()
    economics = _market.evaluate_eudr_export_roi(
        final_escrow_payout_vnd=sla.final_escrow_payout_vnd,
        bonus_vnd=sla.bonus_or_penalty_vnd,
    )
    return {
        "system_status": "EUDR_PASSPORT_VERIFIED",
        "eudr_compliance": eudr.model_dump(),
        "sla_settlement": sla.model_dump(),
        "digital_passport": qr.model_dump(),
        "economics": economics,
    }


@router.post("/verify-eudr", response_model=EUDRComplianceResult)
def verify_eudr(plot_id: str = "PLOT-DALAT-01", deforested_post_2020_ha: float = 0.0) -> EUDRComplianceResult:
    """Verifies EUDR 2020 deforestation-free compliance."""
    return _eudr_engine.verify_plot_compliance(plot_id=plot_id, deforested_post_2020_ha=deforested_post_2020_ha)


@router.post("/settle-sla", response_model=ColdChainSLAResult)
def settle_sla(shipment_mass_kg: float = 1000.0, degree_hours: float = 12.0, mrl_compliant: bool = True) -> ColdChainSLAResult:
    """Computes smart-contract SLA escrow bonus/penalty."""
    return _sla_engine.settle_escrow(
        shipment_mass_kg=shipment_mass_kg,
        degree_hours=degree_hours,
        mrl_compliant=mrl_compliant,
    )


@router.post("/issue-passport", response_model=DigitalPassportResult)
def issue_passport(gtin: str = "08938501234567", lot_id: str = "DALAT-2026-AAA-01") -> DigitalPassportResult:
    """Issues GS1 Digital Link QR passport with SHA-256 digest."""
    return _qr_engine.issue_passport(gtin=gtin, lot_id=lot_id)
