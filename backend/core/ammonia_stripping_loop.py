"""
Hollow-Fiber Membrane Ammonia Stripping & Ammonium Sulfate Recovery Engine.

Models hydrophobic PTFE membrane contactor capture of volatile NH3 from
anaerobic digestate into sulfuric acid trap, producing liquid (NH4)2SO4
fertilizer while preventing atmospheric ammonia volatilization.
"""

from pydantic import BaseModel, Field


class AmmoniaStrippingResult(BaseModel):
    """Telemetry output for hollow-fiber NH3 stripping loop."""

    digestate_tan_mg_l: float = Field(..., description="Influent Total Ammonia Nitrogen (mg/L)")
    stripper_temp_c: float = Field(..., description="Membrane contactor temperature (C)")
    nh3_capture_pct: float = Field(..., description="Ammonia nitrogen captured as (NH4)2SO4 (%)")
    ammonium_sulfate_kg_day: float = Field(..., description="Recovered liquid (NH4)2SO4 (kg/day)")
    emissions_abated: bool = Field(..., description="True when nh3_capture_pct >= 80%")
    status: str = Field(..., description="Ammonia stripping verdict")


class AmmoniaStrippingLoopEngine:
    """Computes membrane-contactor NH3 stripping and ammonium sulfate recovery."""

    def strip_ammonia(
        self,
        digestate_tan_mg_l: float = 1650.0,
        stripper_temp_c: float = 42.0,
        flow_m3_day: float = 12.0,
    ) -> AmmoniaStrippingResult:
        """Simulates hollow-fiber membrane NH3 capture into acid trap."""
        capture_pct = round(min(96.0, 58.0 + max(0.0, stripper_temp_c - 20.0) * 1.45), 1)
        n_captured_kg = (digestate_tan_mg_l / 1000.0) * flow_m3_day * (capture_pct / 100.0)
        # (NH4)2SO4 (132.14 g/mol) / 2N (28.01 g/mol) ~ 4.72
        ammonium_sulfate_kg = round(n_captured_kg * 4.72, 2)
        emissions_abated = capture_pct >= 80.0

        if emissions_abated:
            status = "AMMONIA_STRIPPED_TO_AMMONIUM_SULFATE"
        else:
            status = "LOW_TEMP_INCREASE_STRIPPER_HEAT"

        return AmmoniaStrippingResult(
            digestate_tan_mg_l=round(digestate_tan_mg_l, 1),
            stripper_temp_c=round(stripper_temp_c, 1),
            nh3_capture_pct=capture_pct,
            ammonium_sulfate_kg_day=ammonium_sulfate_kg,
            emissions_abated=emissions_abated,
            status=status,
        )
