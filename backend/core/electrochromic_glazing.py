"""
Electrochromic Smart Greenhouse Glazing & Spectral Shading Engine.

Models WO3 electrochromic glass/film modulation for CEA greenhouses:
- Dynamic tint states (Clear, Intermediate, Dark NIR-Block) modulating SHGC and PAR.
- Prevents midday canopy photoinhibition (> 1300 umol/m^2/s) while transmitting winter sun.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from pydantic import BaseModel


class GlazingTintState(str, Enum):
    """Electrochromic voltage tinting states."""
    BLEACHED_CLEAR = "bleached_clear"
    INTERMEDIATE_50 = "intermediate_50"
    TINTED_SOLAR_BLOCK = "tinted_solar_block"


class GlazingOpticalResult(BaseModel):
    """Transmitted PAR, SHGC, and tinting state of electrochromic roof."""
    ambient_par_umol_m2_s: float
    tint_state: GlazingTintState
    par_transmittance_pct: float
    shgc_solar_heat_gain_coeff: float
    interior_par_umol_m2_s: float
    photoinhibition_prevented: bool


@dataclass
class ElectrochromicGlazingEngine:
    """
    Controls electrochromic WO3 glazing tinting to optimize PAR and block excess NIR heat.
    """

    def modulate_glazing(
        self,
        ambient_par_umol_m2_s: float = 1650.0,
        greenhouse_air_temp_c: float = 31.0,
    ) -> GlazingOpticalResult:
        """
        Selects electrochromic tint state to keep interior PAR <= 1150 umol/m^2/s and limit heat gain.
        """
        if ambient_par_umol_m2_s > 1350.0 or greenhouse_air_temp_c > 29.5:
            state = GlazingTintState.TINTED_SOLAR_BLOCK
            par_tau = 0.52
            shgc = 0.24
        elif ambient_par_umol_m2_s > 950.0:
            state = GlazingTintState.INTERMEDIATE_50
            par_tau = 0.68
            shgc = 0.42
        else:
            state = GlazingTintState.BLEACHED_CLEAR
            par_tau = 0.84
            shgc = 0.68

        interior_par = ambient_par_umol_m2_s * par_tau
        prevented = ambient_par_umol_m2_s > 1350.0 and interior_par <= 1150.0

        return GlazingOpticalResult(
            ambient_par_umol_m2_s=ambient_par_umol_m2_s,
            tint_state=state,
            par_transmittance_pct=round(par_tau * 100.0, 1),
            shgc_solar_heat_gain_coeff=shgc,
            interior_par_umol_m2_s=round(interior_par, 1),
            photoinhibition_prevented=prevented,
        )
