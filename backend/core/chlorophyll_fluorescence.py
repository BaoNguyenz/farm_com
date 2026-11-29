"""
Chlorophyll Fluorescence (Fv/Fm, ETR, NPQ) & Solar-Induced Fluorescence (SIF) Engine.

Models pre-symptomatic photosynthetic apparatus performance:
- Maximum Quantum Yield of PSII (Fv/Fm = (Fm - F0) / Fm).
- Operating PSII Quantum Efficiency (Phi_PSII) and Electron Transport Rate (ETR).
- Non-Photochemical Quenching (NPQ) thermal dissipation under excess PAR.
- Solar-Induced Fluorescence (SIF at 760nm O2-A band) for remote canopy GPP proxy.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel, Field


class FluorescenceTelemetry(BaseModel):
    """PAM fluorometry and SIF biophysical diagnostics."""
    fv_fm_max_quantum_yield: float = Field(..., ge=0.0, le=1.0)
    phi_psii_operating: float = Field(..., ge=0.0, le=1.0)
    etr_umol_e_m2_s: float
    npq_thermal_dissipation: float
    sif_760_mw_m2_sr_nm: float
    psii_photoinhibition_alert: bool
    photosynthetic_status: str


@dataclass
class ChlorophyllFluorescenceEngine:
    """
    Evaluates PSII photochemistry, NPQ photoprotection, and SIF emission.
    """

    def evaluate_fluorescence(
        self,
        f0_dark: float = 180.0,
        fm_dark: float = 920.0,
        fs_steady: float = 340.0,
        fm_prime: float = 680.0,
        par_umol_m2_s: float = 850.0,
    ) -> FluorescenceTelemetry:
        """
        Computes Fv/Fm, Phi_PSII, ETR, NPQ, and SIF_760nm.
        Healthy unstressed leaves exhibit Fv/Fm ~ 0.78 - 0.84.
        """
        fm_safe = max(1.0, fm_dark)
        fmp_safe = max(1.0, fm_prime)

        fv_fm = max(0.0, min(0.88, (fm_safe - f0_dark) / fm_safe))
        phi_psii = max(0.0, min(0.85, (fmp_safe - fs_steady) / fmp_safe))

        # ETR = Phi_PSII * PAR * 0.84 (leaf absorptance) * 0.5 (PSI/PSII partitioning)
        etr = phi_psii * par_umol_m2_s * 0.84 * 0.5
        npq = max(0.0, (fm_safe - fmp_safe) / fmp_safe)

        # SIF_760 proxy scales with absorbed PAR and fluorescence yield
        sif_760 = max(0.0, (par_umol_m2_s * 0.0014) * (1.0 - phi_psii + 0.25))

        photoinhibition = fv_fm < 0.70
        if photoinhibition:
            status = "CRITICAL_PSII_PHOTOINHIBITION"
        elif npq > 2.2:
            status = "HIGH_NPQ_PHOTOPROTECTION_ACTIVE"
        else:
            status = "OPTIMAL_PHOTOSYSTEM_II"

        return FluorescenceTelemetry(
            fv_fm_max_quantum_yield=round(fv_fm, 3),
            phi_psii_operating=round(phi_psii, 3),
            etr_umol_e_m2_s=round(etr, 1),
            npq_thermal_dissipation=round(npq, 2),
            sif_760_mw_m2_sr_nm=round(sif_760, 2),
            psii_photoinhibition_alert=photoinhibition,
            photosynthetic_status=status,
        )
