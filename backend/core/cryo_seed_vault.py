"""
Cryogenic Germplasm Seed Vault & Liquid-Nitrogen Dewar Telemetry Engine.

Models liquid-nitrogen vapor-phase storage (-190 C to -196 C), boil-off rate,
dewar refill autonomy days, and vitrification thermal stability for rare
heirloom crop germplasm.
"""

from pydantic import BaseModel, Field


class CryoVaultResult(BaseModel):
    """Telemetry output for a liquid-nitrogen germplasm dewar."""

    dewar_id: str = Field(..., description="Cryo dewar identifier")
    chamber_temp_c: float = Field(..., description="Cryo vapor/liquid temperature (C)")
    ln2_level_pct: float = Field(..., description="Liquid nitrogen fill level (%)")
    boil_off_rate_l_day: float = Field(..., description="Daily LN2 boil-off rate (L/day)")
    autonomy_days: float = Field(..., description="Remaining days before critical LN2 threshold")
    vitrification_stable: bool = Field(..., description="True if chamber_temp_c <= -150 C and ln2_level_pct >= 25%")
    status: str = Field(..., description="Cryo vault operational verdict")


class CryoSeedVaultEngine:
    """Monitors LN2 dewar thermal stability and autonomy for seed conservation."""

    def __init__(self, dewar_capacity_l: float = 160.0) -> None:
        self.dewar_capacity_l = dewar_capacity_l

    def inspect_dewar(
        self,
        dewar_id: str = "CRYO-DALAT-01",
        chamber_temp_c: float = -192.4,
        ln2_level_pct: float = 78.0,
        boil_off_rate_l_day: float = 1.6,
    ) -> CryoVaultResult:
        """Evaluates LN2 dewar reserve and vitrification safety."""
        usable_l = max(0.0, (ln2_level_pct - 20.0) / 100.0 * self.dewar_capacity_l)
        autonomy_days = round(usable_l / max(0.2, boil_off_rate_l_day), 1)
        vitrification_stable = chamber_temp_c <= -150.0 and ln2_level_pct >= 25.0

        if not vitrification_stable:
            status = "CRYO_WARMING_ALARM_REFILL_LN2"
        elif autonomy_days < 14.0:
            status = "SCHEDULE_LN2_TOPPING"
        else:
            status = "CRYO_GERMPLASM_VITRIFIED_SAFE"

        return CryoVaultResult(
            dewar_id=dewar_id,
            chamber_temp_c=round(chamber_temp_c, 1),
            ln2_level_pct=round(ln2_level_pct, 1),
            boil_off_rate_l_day=round(boil_off_rate_l_day, 2),
            autonomy_days=autonomy_days,
            vitrification_stable=vitrification_stable,
            status=status,
        )
