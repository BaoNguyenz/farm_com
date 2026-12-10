"""
Pulse-Amplitude-Modulated (PAM) Chlorophyll Fluorescence & PSII Yield Engine.

Models maximum quantum efficiency of Photosystem II (Fv/Fm), effective
quantum yield (Phi_PSII), and Non-Photochemical Quenching (NPQ) for
real-time photosynthetic health diagnostics.
"""

from pydantic import BaseModel, Field


class ChlorophyllPAMResult(BaseModel):
    """Telemetry output for PAM chlorophyll fluorescence."""

    fo_minimal_fluo: float = Field(..., description="Dark-adapted minimal fluorescence (F0)")
    fm_maximal_fluo: float = Field(..., description="Dark-adapted maximal fluorescence (Fm)")
    fv_fm_ratio: float = Field(..., description="Maximum PSII quantum efficiency (Fv/Fm)")
    npq_index: float = Field(..., description="Non-Photochemical Quenching dissipation index")
    psii_healthy: bool = Field(..., description="True when fv_fm_ratio >= 0.75")
    status: str = Field(..., description="PSII photosynthetic verdict")


class ChlorophyllPAMYieldEngine:
    """Computes Fv/Fm quantum efficiency and NPQ photoprotection from PAM signals."""

    def analyze_psii_yield(
        self,
        fo_minimal_fluo: float = 180.0,
        fm_maximal_fluo: float = 950.0,
        fm_prime_light: float = 620.0,
    ) -> ChlorophyllPAMResult:
        """Evaluates Fv/Fm = (Fm - F0)/Fm and NPQ = (Fm - Fm')/Fm'."""
        fm = max(fo_minimal_fluo + 1.0, fm_maximal_fluo)
        fv_fm = round((fm - fo_minimal_fluo) / fm, 3)
        npq = round(max(0.0, (fm - max(1.0, fm_prime_light)) / max(1.0, fm_prime_light)), 2)
        psii_healthy = fv_fm >= 0.75

        if not psii_healthy:
            status = "PSII_PHOTODAMAGE_REDUCE_IRRADIANCE"
        elif npq >= 1.8:
            status = "HIGH_NPQ_PHOTOPROTECTION_ACTIVE"
        else:
            status = "PSII_QUANTUM_YIELD_OPTIMAL"

        return ChlorophyllPAMResult(
            fo_minimal_fluo=round(fo_minimal_fluo, 1),
            fm_maximal_fluo=round(fm, 1),
            fv_fm_ratio=fv_fm,
            npq_index=npq,
            psii_healthy=psii_healthy,
            status=status,
        )
