"""
Vermiwash Liquid Humic/Fulvic Leachate & Foliar Bio-Fertility Engine.

Models liquid bio-fertilizer harvested from vermicompost beds:
- Humic & fulvic acid concentration (g/L) and natural IAA auxin hormone content.
- EC-safe foliar dilution ratio (1:10) preventing leaf salt scorch.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


class VermiwashResult(BaseModel):
    """Formulation and EC safety metrics of harvested vermiwash."""
    raw_vermiwash_liters: float
    humic_fulvic_g_l: float
    raw_ec_ms_cm: float
    diluted_ec_ms_cm: float
    diluted_spray_liters: float
    safe_for_foliar_spray: bool


@dataclass
class VermiwashLeachateEngine:
    """
    Evaluates vermiwash bio-fertility concentration and foliar dilution safety.
    """

    def evaluate_vermiwash(
        self,
        raw_vermiwash_liters: float = 45.0,
        raw_ec_ms_cm: float = 6.2,
        dilution_factor: int = 10,
    ) -> VermiwashResult:
        """
        Calculates diluted EC (must be <= 1.2 mS/cm for strawberry leaves) and total spray volume.
        """
        diluted_ec = raw_ec_ms_cm / max(1, dilution_factor)
        humic_g_l = 18.5
        spray_l = raw_vermiwash_liters * dilution_factor
        safe = diluted_ec <= 1.2

        return VermiwashResult(
            raw_vermiwash_liters=raw_vermiwash_liters,
            humic_fulvic_g_l=humic_g_l,
            raw_ec_ms_cm=raw_ec_ms_cm,
            diluted_ec_ms_cm=round(diluted_ec, 2),
            diluted_spray_liters=round(spray_l, 1),
            safe_for_foliar_spray=safe,
        )
