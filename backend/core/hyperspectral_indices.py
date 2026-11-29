"""
Hyperspectral Narrow-Band Canopy Stress & Pre-Symptomatic Reflectance Engine.

Computes biophysical narrow-band spectral indices from 400-1700 nm hyperspectral cubes:
- Photochemical Reflectance Index (PRI): xanthophyll epoxidation state & light-use efficiency.
- Normalized Difference Nitrogen Index (NDNI): SWIR foliar nitrogen absorption (1510 vs 1680 nm).
- Plant Senescence Reflectance Index (PSRI): carotenoid-to-chlorophyll ratio.
- Water Band Index (WBI): 900/970 nm canopy water content.
- Red-Edge Inflection Point (REIP): 4-point linear interpolation (670-780 nm).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum

from pydantic import BaseModel, Field


class CanopyStressDiagnosis(str, Enum):
    """Pre-symptomatic physiological canopy status."""
    OPTIMAL_VIGOR = "optimal_vigor"
    EARLY_XANTHOPHYLL_LIGHT_STRESS = "early_xanthophyll_light_stress"
    PRE_SYMPTOMATIC_NITROGEN_DEFICIT = "pre_symptomatic_nitrogen_deficit"
    WATER_OR_SENESCENCE_STRESS = "water_or_senescence_stress"


class HyperspectralBands(BaseModel):
    """Narrow-band reflectance factors [0.001, 1.0] at specific wavelengths (nm)."""
    r500: float = Field(0.04, gt=0.0, le=1.0)
    r531: float = Field(0.075, gt=0.0, le=1.0)
    r570: float = Field(0.068, gt=0.0, le=1.0)
    r670: float = Field(0.042, gt=0.0, le=1.0)
    r680: float = Field(0.040, gt=0.0, le=1.0)
    r700: float = Field(0.095, gt=0.0, le=1.0)
    r740: float = Field(0.390, gt=0.0, le=1.0)
    r750: float = Field(0.450, gt=0.0, le=1.0)
    r780: float = Field(0.480, gt=0.0, le=1.0)
    r900: float = Field(0.490, gt=0.0, le=1.0)
    r970: float = Field(0.460, gt=0.0, le=1.0)
    r1510: float = Field(0.180, gt=0.0, le=1.0)
    r1680: float = Field(0.260, gt=0.0, le=1.0)


class HyperspectralAnalysisResult(BaseModel):
    """Calculated narrow-band indices and early stress classification."""
    pri: float
    ndni: float
    psri: float
    wbi: float
    reip_nm: float
    diagnosis: CanopyStressDiagnosis
    pre_symptomatic_alert: bool


@dataclass
class HyperspectralIndicesEngine:
    """
    Extracts pre-symptomatic stress signatures from narrow-band hyperspectral reflectance.
    """

    @staticmethod
    def compute_pri(r531: float, r570: float) -> float:
        """PRI = (R531 - R570) / (R531 + R570). Drops negative under xanthophyll light stress."""
        return round((r531 - r570) / (r531 + r570), 4)

    @staticmethod
    def compute_ndni(r1510: float, r1680: float) -> float:
        """NDNI = [ln(1/R1510) - ln(1/R1680)] / [ln(1/R1510) + ln(1/R1680)]."""
        a1 = math.log(1.0 / r1510)
        a2 = math.log(1.0 / r1680)
        return round((a1 - a2) / (a1 + a2), 4)

    @staticmethod
    def compute_psri(r680: float, r500: float, r750: float) -> float:
        """PSRI = (R680 - R500) / R750."""
        return round((r680 - r500) / r750, 4)

    @staticmethod
    def compute_wbi(r900: float, r970: float) -> float:
        """Water Band Index = R900 / R970. Higher values (>1.05) indicate well-hydrated canopy."""
        return round(r900 / r970, 4)

    @staticmethod
    def compute_reip(r670: float, r700: float, r740: float, r780: float) -> float:
        """Red-Edge Inflection Point (nm) via 4-point linear interpolation."""
        denom = max(1e-4, r740 - r700)
        reip = 700.0 + 40.0 * (((r670 + r780) / 2.0 - r700) / denom)
        return round(max(690.0, min(745.0, reip)), 2)

    def analyze_canopy(self, bands: HyperspectralBands) -> HyperspectralAnalysisResult:
        """Computes all 5 hyperspectral indices and diagnoses pre-symptomatic stress."""
        pri = self.compute_pri(bands.r531, bands.r570)
        ndni = self.compute_ndni(bands.r1510, bands.r1680)
        psri = self.compute_psri(bands.r680, bands.r500, bands.r750)
        wbi = self.compute_wbi(bands.r900, bands.r970)
        reip = self.compute_reip(bands.r670, bands.r700, bands.r740, bands.r780)

        if psri > 0.12 or wbi < 0.98:
            diag = CanopyStressDiagnosis.WATER_OR_SENESCENCE_STRESS
        elif ndni < 0.08 or reip < 712.0:
            diag = CanopyStressDiagnosis.PRE_SYMPTOMATIC_NITROGEN_DEFICIT
        elif pri < -0.02:
            diag = CanopyStressDiagnosis.EARLY_XANTHOPHYLL_LIGHT_STRESS
        else:
            diag = CanopyStressDiagnosis.OPTIMAL_VIGOR

        alert = diag != CanopyStressDiagnosis.OPTIMAL_VIGOR
        return HyperspectralAnalysisResult(
            pri=pri,
            ndni=ndni,
            psri=psri,
            wbi=wbi,
            reip_nm=reip,
            diagnosis=diag,
            pre_symptomatic_alert=alert,
        )
