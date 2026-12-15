"""
REST API Endpoints for 1.7 MHz Piezo-Ultrasonic Fogponics & Root-Hair Mist.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.fog_chamber_recirculation import (
    FogChamberRecirculationEngine,
    FogRecirculationResult,
)
from backend.core.fogponics_transducer import (
    FogponicsTransducerEngine,
    FogponicsTransducerResult,
)
from backend.core.root_hair_absorption import (
    RootHairAbsorptionEngine,
    RootHairAbsorptionResult,
)

router = APIRouter(prefix="/fogponics-mist", tags=["1.7 MHz Fogponics & Root-Hair Mist"])

_trans_engine = FogponicsTransducerEngine()
_abs_engine = RootHairAbsorptionEngine()
_recirc_engine = FogChamberRecirculationEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_fogponics_mist_telemetry() -> dict[str, Any]:
    """Retrieves live 1.7 MHz dry-fog droplet size, root uptake, recirculation, and ROI."""
    trans = _trans_engine.atomize_nutrient()
    absorb = _abs_engine.absorb_mist(
        droplet_diameter_um=trans.droplet_diameter_um,
        fog_density_g_m3=trans.fog_density_g_m3,
    )
    recirc = _recirc_engine.evaluate_recirculation()
    economics = _market.evaluate_fogponics_mist_roi(
        water_saved_vs_soil_pct=recirc.water_saved_vs_soil_pct,
        ion_uptake_efficiency_pct=absorb.ion_uptake_efficiency_pct,
    )
    return {
        "system_status": "FOGPONICS_MIST_OPTIMAL",
        "transducer": trans.model_dump(),
        "root_absorption": absorb.model_dump(),
        "recirculation": recirc.model_dump(),
        "economics": economics,
    }


@router.post("/atomize", response_model=FogponicsTransducerResult)
def atomize(
    transducer_freq_mhz: float = 1.7,
    power_watts: float = 48.0,
    solution_temp_c: float = 21.5,
) -> FogponicsTransducerResult:
    """Simulates 1.7 MHz ultrasonic nutrient atomization."""
    return _trans_engine.atomize_nutrient(
        transducer_freq_mhz=transducer_freq_mhz,
        power_watts=power_watts,
        solution_temp_c=solution_temp_c,
    )


@router.post("/absorb-mist", response_model=RootHairAbsorptionResult)
def absorb_mist(
    droplet_diameter_um: float = 4.18,
    fog_density_g_m3: float = 20.2,
) -> RootHairAbsorptionResult:
    """Evaluates root-hair oxygenation and aerosol nutrient uptake."""
    return _abs_engine.absorb_mist(
        droplet_diameter_um=droplet_diameter_um,
        fog_density_g_m3=fog_density_g_m3,
    )


@router.post("/recirculate", response_model=FogRecirculationResult)
def recirculate(
    atomized_l_day: float = 180.0,
    condensate_recovery_pct: float = 82.0,
    ec_drift_ms_cm: float = 0.08,
) -> FogRecirculationResult:
    """Evaluates condensate recovery and net water savings."""
    return _recirc_engine.evaluate_recirculation(
        atomized_l_day=atomized_l_day,
        condensate_recovery_pct=condensate_recovery_pct,
        ec_drift_ms_cm=ec_drift_ms_cm,
    )
