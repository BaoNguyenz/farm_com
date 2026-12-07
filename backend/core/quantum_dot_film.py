"""
Quantum-Dot (CuInS2/ZnS) Spectrum-Shifting Greenhouse Film Engine.

Models UV & green photon down-conversion into 660 nm deep-red PAR photons,
quantum yield, thermal rejection, and photosynthetic photon flux gain.
"""

from pydantic import BaseModel, Field


class QuantumDotFilmResult(BaseModel):
    """Telemetry output for CuInS2/ZnS quantum-dot luminescent greenhouse film."""

    incident_uv_green_umol: float = Field(..., description="Incident UV+green photon flux (umol/m2/s)")
    quantum_yield_pct: float = Field(..., description="Photoluminescence quantum yield (%)")
    converted_red_660nm_umol: float = Field(..., description="Down-converted 660nm red PAR flux (umol/m2/s)")
    red_blue_ratio: float = Field(..., description="Delivered R:B spectral ratio")
    par_gain_pct: float = Field(..., description="Net Photosynthetically Active Radiation gain (%)")
    film_stable: bool = Field(..., description="True when quantum_yield_pct >= 65%")
    status: str = Field(..., description="Quantum-dot film verdict")


class QuantumDotFilmEngine:
    """Computes spectral down-conversion and PAR enhancement of QD greenhouse glazing."""

    def convert_spectrum(
        self,
        incident_uv_green_umol: float = 340.0,
        quantum_yield_pct: float = 82.0,
        incident_blue_umol: float = 180.0,
    ) -> QuantumDotFilmResult:
        """Simulates UV/green -> 660nm deep-red down-conversion."""
        converted_red = round(incident_uv_green_umol * (quantum_yield_pct / 100.0) * 0.42, 1)
        red_blue_ratio = round((converted_red + 260.0) / max(20.0, incident_blue_umol), 2)
        par_gain_pct = round(min(28.0, (converted_red / max(100.0, incident_uv_green_umol + incident_blue_umol)) * 100.0), 1)
        film_stable = quantum_yield_pct >= 65.0

        if not film_stable:
            status = "QD_PHOTODEGRADATION_REPLACE_FILM"
        elif par_gain_pct >= 18.0:
            status = "QD_SPECTRUM_SHIFT_OPTIMAL"
        else:
            status = "QD_MODERATE_CONVERSION"

        return QuantumDotFilmResult(
            incident_uv_green_umol=round(incident_uv_green_umol, 1),
            quantum_yield_pct=round(quantum_yield_pct, 1),
            converted_red_660nm_umol=converted_red,
            red_blue_ratio=red_blue_ratio,
            par_gain_pct=par_gain_pct,
            film_stable=film_stable,
            status=status,
        )
