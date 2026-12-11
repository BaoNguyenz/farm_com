"""
Circular NPK Nutrient Recovery Ledger & Eutrophication Offset Engine.

Aggregates recovered struvite phosphorus and stripped ammonium-sulfate
nitrogen into a closed-loop farm nutrient balance and watershed
eutrophication avoidance audit.
"""

from pydantic import BaseModel, Field


class CircularNPKResult(BaseModel):
    """Telemetry output for closed-loop N+P nutrient recovery."""

    struvite_harvest_kg_day: float = Field(..., description="Recovered struvite (kg/day)")
    ammonium_sulfate_kg_day: float = Field(..., description="Recovered (NH4)2SO4 (kg/day)")
    mineral_p_replaced_kg_day: float = Field(..., description="Equivalent elemental P recovered (kg/day)")
    mineral_n_replaced_kg_day: float = Field(..., description="Equivalent elemental N recovered (kg/day)")
    eutrophication_offset_pct: float = Field(..., description="Watershed N+P runoff avoided (%)")
    zero_discharge_compliant: bool = Field(..., description="True when eutrophication_offset_pct >= 80%")
    status: str = Field(..., description="Circular NPK ledger verdict")


class CircularNPKLedgerEngine:
    """Computes elemental N+P circularity from struvite and ammonium sulfate recovery."""

    def compute_npk_balance(
        self,
        struvite_harvest_kg_day: float = 11.0,
        ammonium_sulfate_kg_day: float = 84.0,
    ) -> CircularNPKResult:
        """Calculates closed-loop N+P replacement and eutrophication offset."""
        # Struvite is ~12.6% P, ~5.7% N; (NH4)2SO4 is ~21.2% N
        p_recovered = round(struvite_harvest_kg_day * 0.126, 2)
        n_recovered = round(struvite_harvest_kg_day * 0.057 + ammonium_sulfate_kg_day * 0.212, 2)
        offset_pct = round(min(98.0, (p_recovered * 15.0 + n_recovered * 3.8)), 1)
        zero_discharge = offset_pct >= 80.0

        status = "CIRCULAR_NPK_ZERO_DISCHARGE" if zero_discharge else "PARTIAL_NUTRIENT_RECOVERY"

        return CircularNPKResult(
            struvite_harvest_kg_day=round(struvite_harvest_kg_day, 2),
            ammonium_sulfate_kg_day=round(ammonium_sulfate_kg_day, 2),
            mineral_p_replaced_kg_day=p_recovered,
            mineral_n_replaced_kg_day=n_recovered,
            eutrophication_offset_pct=offset_pct,
            zero_discharge_compliant=zero_discharge,
            status=status,
        )
