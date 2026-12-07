"""
Photonic Canopy PAR & Daily Light Integral (DLI) Optimizer Engine.

Models supplemental 450nm/660nm LED dimming coupled with quantum-dot film
down-conversion to hit target DLI (mol/m2/day) with minimum kWh draw and
zero photoinhibition.
"""

from pydantic import BaseModel, Field


class PhotonicPARResult(BaseModel):
    """Telemetry output for photonic canopy DLI optimization."""

    solar_par_umol: float = Field(..., description="Transmitted solar PAR (umol/m2/s)")
    qd_converted_umol: float = Field(..., description="QD-converted 660nm PAR bonus (umol/m2/s)")
    supplemental_led_umol: float = Field(..., description="Required LED fill PAR (umol/m2/s)")
    total_canopy_ppfd: float = Field(..., description="Total delivered canopy PPFD (umol/m2/s)")
    projected_dli_mol_m2_d: float = Field(..., description="Projected Daily Light Integral (mol/m2/d)")
    led_energy_saved_pct: float = Field(..., description="LED electricity saved via QD shift (%)")
    photoinhibition_safe: bool = Field(..., description="True when total_canopy_ppfd <= 1100 umol/m2/s")
    status: str = Field(..., description="Photonic PAR control verdict")


class PhotonicPAROptimizerEngine:
    """Optimizes supplemental LED PPFD with quantum-dot spectral down-conversion."""

    def __init__(self, photoperiod_hours: float = 14.0, target_ppfd: float = 520.0) -> None:
        self.photoperiod_hours = photoperiod_hours
        self.target_ppfd = target_ppfd

    def optimize_ppfd(
        self,
        solar_par_umol: float = 310.0,
        qd_converted_umol: float = 117.1,
    ) -> PhotonicPARResult:
        """Computes minimum supplemental LED PPFD to meet DLI target."""
        natural_plus_qd = solar_par_umol + qd_converted_umol
        supplemental_led = round(max(0.0, self.target_ppfd - natural_plus_qd), 1)
        total_ppfd = round(natural_plus_qd + supplemental_led, 1)

        dli = round((total_ppfd * self.photoperiod_hours * 3600.0) / 1_000_000.0, 2)
        baseline_led = max(1.0, self.target_ppfd - solar_par_umol)
        led_saved_pct = round(min(100.0, (qd_converted_umol / baseline_led) * 100.0), 1)
        photoinhibition_safe = total_ppfd <= 1100.0

        if not photoinhibition_safe:
            status = "PHOTOINHIBITION_RISK_SHADE_CANOPY"
        elif supplemental_led == 0.0:
            status = "ZERO_LED_SOLAR_QD_SUFFICIENT"
        else:
            status = "PHOTONIC_DLI_OPTIMIZED"

        return PhotonicPARResult(
            solar_par_umol=round(solar_par_umol, 1),
            qd_converted_umol=round(qd_converted_umol, 1),
            supplemental_led_umol=supplemental_led,
            total_canopy_ppfd=total_ppfd,
            projected_dli_mol_m2_d=dli,
            led_energy_saved_pct=led_saved_pct,
            photoinhibition_safe=photoinhibition_safe,
            status=status,
        )
