"""
Thermal Nematode & Weed-Seed Bank Inactivation Engine.

Models cumulative degree-time thermal mortality for root-knot nematodes
(Meloidogyne spp.) and dormant weed seeds during dielectric soil pasteurization.
"""

from pydantic import BaseModel, Field


class NematodeThermalResult(BaseModel):
    """Telemetry output for soil nematode and weed-seed thermal kill."""

    soil_temp_c: float = Field(..., description="Peak dielectric soil temperature (C)")
    holding_minutes: float = Field(..., description="Thermal soak duration (min)")
    nematode_kill_pct: float = Field(..., description="Meloidogyne spp. mortality (%)")
    weed_seed_inactivation_pct: float = Field(..., description="Soil weed seedbank kill (%)")
    methyl_bromide_replaced: bool = Field(..., description="True if nematode_kill_pct >= 95%")
    status: str = Field(..., description="Thermal pest inactivation verdict")


class NematodeThermalKillEngine:
    """Computes thermal inactivation curves for soil-borne nematodes and weed seeds."""

    def evaluate_thermal_kill(
        self,
        soil_temp_c: float = 74.9,
        holding_minutes: float = 3.5,
    ) -> NematodeThermalResult:
        """Evaluates nematode and weed-seed thermal mortality."""
        if soil_temp_c < 45.0:
            nematode_kill = 0.0
            weed_kill = 0.0
        else:
            nematode_kill = round(min(99.9, (soil_temp_c - 45.0) * 3.1 + holding_minutes * 3.0), 1)
            weed_kill = round(min(98.5, max(0.0, (soil_temp_c - 52.0) * 3.2 + holding_minutes * 2.5)), 1)

        methyl_bromide_replaced = nematode_kill >= 95.0
        if methyl_bromide_replaced:
            status = "NEMATODE_FREE_FUMIGANT_REPLACED"
        elif nematode_kill >= 70.0:
            status = "PARTIAL_SUPPRESSION_EXTEND_SOAK"
        else:
            status = "INSUFFICIENT_THERMAL_DOSE"

        return NematodeThermalResult(
            soil_temp_c=round(soil_temp_c, 1),
            holding_minutes=round(holding_minutes, 1),
            nematode_kill_pct=nematode_kill,
            weed_seed_inactivation_pct=weed_kill,
            methyl_bromide_replaced=methyl_bromide_replaced,
            status=status,
        )
