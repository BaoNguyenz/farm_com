"""
Aqueous Ozone (O3) Micro-Nanobubble Dissolution, Decay & Chick-Watson Disinfection Engine.

Models chemical-free pathogen sanitation and root oxygenation in irrigation/hydroponic loops:
- Henry's Law temperature-dependent aqueous ozone solubility (mg/L).
- First-order pH- and temperature-catalyzed ozone autodecomposition kinetics.
- Chick-Watson CT (Concentration x Time) disinfection efficacy for Pythium/Fusarium spores.
- Super-saturated Dissolved Oxygen (DO) release upon micro-nanobubble collapse.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum
from typing import ClassVar

from pydantic import BaseModel, Field


class OzonePathogenTarget(str, Enum):
    """Waterborne agricultural pathogens targeted by aqueous ozone."""
    PYTHIUM_ULTIMUM = "pythium_ultimum"
    FUSARIUM_OXYSPORUM = "fusarium_oxysporum"
    PHYTOPHTHORA_CAPSICI = "phytophthora_capsici"
    RALSTONIA_SOLANACEARUM = "ralstonia_solanacearum"


class OzoneDisinfectionResult(BaseModel):
    """Kinetic and microbiological outcome of an aqueous ozone treatment cycle."""
    target_pathogen: OzonePathogenTarget
    water_temp_c: float
    water_ph: float
    initial_ozone_mg_l: float
    residual_ozone_mg_l: float
    contact_time_min: float
    ct_value_mg_min_l: float
    log_reduction: float
    inactivation_pct: float = Field(..., ge=0.0, le=100.0)
    dissolved_oxygen_mg_l: float
    is_phytotoxic_to_roots: bool
    sanitation_status: str


@dataclass
class OzoneNanobubbleEngine:
    """
    Simulates Henry's law O3 dissolution, decay kinetics, and Chick-Watson inactivation.
    """
    # Chick-Watson lethality coefficient Lambda (L / (mg * min)) per pathogen
    LETHALITY_COEFFS: ClassVar[dict[OzonePathogenTarget, float]] = {
        OzonePathogenTarget.PYTHIUM_ULTIMUM: 1.85,
        OzonePathogenTarget.FUSARIUM_OXYSPORUM: 1.25,
        OzonePathogenTarget.PHYTOPHTHORA_CAPSICI: 1.60,
        OzonePathogenTarget.RALSTONIA_SOLANACEARUM: 2.40,
    }

    @staticmethod
    def compute_saturation_solubility_mg_l(water_temp_c: float, gas_phase_o3_wt_pct: float = 4.0) -> float:
        """
        Estimates aqueous ozone saturation concentration (mg/L) via temperature-dependent Henry's Law.
        Colder water holds significantly more dissolved O3.
        """
        t = max(5.0, min(40.0, water_temp_c))
        # Empirical solubility at 1 atm O3 ~ 1090 mg/L at 0C, decaying exponentially with T
        base_sol_20c = 570.0 * math.exp(-0.032 * (t - 20.0))
        partial_pressure_frac = max(0.005, gas_phase_o3_wt_pct / 100.0)
        return round(base_sol_20c * partial_pressure_frac, 2)

    @staticmethod
    def compute_decay_constant_per_min(water_temp_c: float, water_ph: float) -> float:
        """
        First-order O3 autodecomposition rate k_d (min^-1):
        Higher pH (OH- ions) and higher temperature accelerate ozone breakdown into O2.
        """
        t_factor = math.exp(0.055 * (water_temp_c - 20.0))
        ph_factor = 10.0 ** (0.35 * (water_ph - 7.0))
        kd = 0.045 * t_factor * ph_factor
        return round(max(0.005, min(0.8, kd)), 4)

    def simulate_disinfection_cycle(
        self,
        target_pathogen: OzonePathogenTarget = OzonePathogenTarget.PYTHIUM_ULTIMUM,
        initial_ozone_mg_l: float = 1.8,
        water_temp_c: float = 20.0,
        water_ph: float = 6.5,
        contact_time_min: float = 4.0,
        nanobubble_enabled: bool = True,
    ) -> OzoneDisinfectionResult:
        """
        Integrates C(t) = C0 * exp(-kd * t) over contact_time_min to obtain CT value,
        log10 pathogen reduction, and post-collapse Dissolved Oxygen (DO).
        """
        kd = self.compute_decay_constant_per_min(water_temp_c, water_ph)
        residual = initial_ozone_mg_l * math.exp(-kd * contact_time_min)

        # Analytical integral of C(t) from 0 to T: CT = (C0 / kd) * (1 - exp(-kd * T))
        ct_val = (initial_ozone_mg_l / kd) * (1.0 - math.exp(-kd * contact_time_min))

        # Chick-Watson: log10(N0/N) = Lambda * CT
        lam = self.LETHALITY_COEFFS[target_pathogen]
        log_red = min(6.0, lam * ct_val)
        inactivation_pct = (1.0 - (10.0 ** (-log_red))) * 100.0

        # Nanobubble O2 super-saturation + decayed O3 -> O2
        base_do = 9.0 - 0.16 * (water_temp_c - 20.0)
        do_boost = (6.5 if nanobubble_enabled else 1.5) + (initial_ozone_mg_l - residual) * 0.8
        final_do = round(min(22.0, base_do + do_boost), 2)

        # Residual O3 > 0.8 mg/L entering direct root zone risks root-hair oxidation
        phytotoxic = residual > 0.80
        if phytotoxic:
            status = "WARNING_RESIDUAL_OZONE_PHYTOTOXICITY"
        elif log_red >= 3.0:
            status = "STERILIZED_3_LOG_COMPLIANT"
        else:
            status = "INSUFFICIENT_CT_INCREASE_DOSE"

        return OzoneDisinfectionResult(
            target_pathogen=target_pathogen,
            water_temp_c=water_temp_c,
            water_ph=water_ph,
            initial_ozone_mg_l=round(initial_ozone_mg_l, 2),
            residual_ozone_mg_l=round(residual, 3),
            contact_time_min=contact_time_min,
            ct_value_mg_min_l=round(ct_val, 2),
            log_reduction=round(log_red, 2),
            inactivation_pct=round(inactivation_pct, 3),
            dissolved_oxygen_mg_l=final_do,
            is_phytotoxic_to_roots=phytotoxic,
            sanitation_status=status,
        )
