"""
REST API Endpoints for Electrostatic Fog Harvesting Mesh & Corona Spore Ionizer.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.corona_pm_ionizer import CoronaIonizerResult, CoronaPMIonizerEngine
from backend.core.electrostatic_fog_mesh import (
    ElectrostaticFogMeshEngine,
    ElectrostaticFogResult,
)

router = APIRouter(prefix="/electrostatic-fog", tags=["Electrostatic Fog & Corona Ionizer"])

_fog_engine = ElectrostaticFogMeshEngine()
_ion_engine = CoronaPMIonizerEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_electrostatic_fog_telemetry() -> dict[str, Any]:
    """Retrieves live electrostatic fog capture, airborne spore clearance, and ROI."""
    fog = _fog_engine.harvest_fog()
    ion = _ion_engine.precipitate_spores()
    economics = _market.evaluate_electrostatic_fog_roi(
        harvested_water_l_m2_day=fog.harvested_water_l_m2_day,
        spore_clearance_pct=ion.spore_clearance_pct,
    )
    return {
        "system_status": "ELECTROSTATIC_FOG_ACTIVE",
        "fog_mesh": fog.model_dump(),
        "corona_ionizer": ion.model_dump(),
        "economics": economics,
    }


@router.post("/harvest-fog", response_model=ElectrostaticFogResult)
def harvest_fog(
    corona_voltage_kv: float = 20.0,
    fog_lwc_g_m3: float = 0.45,
    wind_speed_m_s: float = 3.2,
) -> ElectrostaticFogResult:
    """Simulates corona-charged fog harp water collection."""
    return _fog_engine.harvest_fog(
        corona_voltage_kv=corona_voltage_kv,
        fog_lwc_g_m3=fog_lwc_g_m3,
        wind_speed_m_s=wind_speed_m_s,
    )


@router.post("/precipitate-spores", response_model=CoronaIonizerResult)
def precipitate_spores(
    ion_density_ions_cm3: float = 120_000.0,
    initial_spore_load_m3: int = 850,
) -> CoronaIonizerResult:
    """Simulates electrostatic precipitation of airborne fungal spores."""
    return _ion_engine.precipitate_spores(
        ion_density_ions_cm3=ion_density_ions_cm3,
        initial_spore_load_m3=initial_spore_load_m3,
    )
