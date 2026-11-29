"""
Closed-Loop ORP Redox Control & Corona-Discharge Ozone Generator Engine.

Models automated irrigation sanitation plant dynamics:
- Oxidation-Reduction Potential (ORP, mV) estimation from residual ozone and pH.
- Corona-discharge O3 mass output (g/h) and specific energy demand (Wh/g O3).
- Recirculation flow dosing calculator (m^3/h -> required g O3/h) with UV/activated-carbon
  quench verification before root-zone delivery.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import ClassVar

from pydantic import BaseModel


class OzonePlantSizing(BaseModel):
    """Sizing and electrical telemetry for the ozone sanitation skid."""
    water_flow_m3_h: float
    target_dose_mg_l: float
    required_ozone_g_h: float
    generator_power_w: float
    predicted_orp_mv: float
    orp_band_status: str  # "UNDER_SANITIZED", "OPTIMAL_SANITATION_650_780MV", "OVER_OXIDATION_HAZARD"
    uv_quench_required: bool
    safe_for_root_delivery: bool


@dataclass
class OzoneRootSanitationEngine:
    """
    Controls ORP redox targets and corona-discharge generator power sizing.
    """
    CORONA_ENERGY_WH_PER_G_O3: ClassVar[float] = 14.5  # Dielectric barrier discharge efficiency
    VENTURI_PUMP_POWER_W: ClassVar[float] = 350.0

    @staticmethod
    def estimate_orp_mv(residual_ozone_mg_l: float, water_ph: float = 6.5) -> float:
        """
        Estimates Oxidation-Reduction Potential (mV) from dissolved O3 and pH.
        Optimal pathogen control without root stress is 650-780 mV.
        """
        if residual_ozone_mg_l <= 0.001:
            return round(320.0 - 25.0 * (water_ph - 7.0), 1)
        # Logarithmic Nernst response
        orp = 710.0 + 95.0 * math.log10(max(0.01, residual_ozone_mg_l)) - 22.0 * (water_ph - 6.5)
        return round(max(250.0, min(950.0, orp)), 1)

    def size_and_audit_sanitation_skid(
        self,
        water_flow_m3_h: float = 4.0,
        target_dose_mg_l: float = 1.5,
        post_contact_residual_mg_l: float = 0.35,
        water_ph: float = 6.5,
    ) -> OzonePlantSizing:
        """
        Sizes required O3 generator capacity (g/h), electrical draw, and ORP safety.
        1 m^3/h * 1 mg/L = 1 g/h.
        """
        # Account for 85% mass transfer efficiency in Venturi nanobubble injector
        transfer_eff = 0.85
        required_g_h = round((water_flow_m3_h * target_dose_mg_l) / transfer_eff, 2)
        gen_power_w = round((required_g_h * self.CORONA_ENERGY_WH_PER_G_O3) + self.VENTURI_PUMP_POWER_W, 1)

        orp_mv = self.estimate_orp_mv(post_contact_residual_mg_l, water_ph)

        if orp_mv < 650.0:
            orp_status = "UNDER_SANITIZED"
        elif orp_mv <= 780.0:
            orp_status = "OPTIMAL_SANITATION_650_780MV"
        else:
            orp_status = "OVER_OXIDATION_HAZARD"

        uv_quench = post_contact_residual_mg_l > 0.60 or orp_mv > 780.0
        safe_delivery = not uv_quench and orp_mv >= 620.0

        return OzonePlantSizing(
            water_flow_m3_h=water_flow_m3_h,
            target_dose_mg_l=target_dose_mg_l,
            required_ozone_g_h=required_g_h,
            generator_power_w=gen_power_w,
            predicted_orp_mv=orp_mv,
            orp_band_status=orp_status,
            uv_quench_required=uv_quench,
            safe_for_root_delivery=safe_delivery,
        )
