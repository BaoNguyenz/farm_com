"""
Supercritical CO2 (scCO2) Botanical Extraction & Chrastil Solubility Engine.

Models solvent-free green extraction of essential oils & strawberry ellagic/anthocyanin actives:
- Supercritical CO2 phase verification (Tc = 31.1°C, Pc = 73.8 bar).
- Fluid density (kg/m^3) and Chrastil density-based solute solubility (g/kg CO2).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from pydantic import BaseModel


class SupercriticalCO2Result(BaseModel):
    """Thermodynamic and extraction yield metrics for scCO2 vessel."""
    pressure_bar: float
    temperature_c: float
    is_supercritical_phase: bool
    co2_density_kg_m3: float
    chrastil_solubility_g_per_kg_co2: float
    extract_yield_g: float
    extractor_status: str


@dataclass
class SupercriticalCO2Engine:
    """
    Simulates scCO2 fluid density and Chrastil solubility extraction.
    """

    def simulate_extraction(
        self,
        pressure_bar: float = 240.0,
        temperature_c: float = 45.0,
        feedstock_mass_kg: float = 10.0,
        co2_flow_kg_h: float = 35.0,
        extraction_hours: float = 2.0,
    ) -> SupercriticalCO2Result:
        """
        Calculates scCO2 density, Chrastil solubility, and botanical extract yield.
        """
        is_sc = pressure_bar >= 73.8 and temperature_c >= 31.1
        if not is_sc:
            return SupercriticalCO2Result(
                pressure_bar=pressure_bar,
                temperature_c=temperature_c,
                is_supercritical_phase=False,
                co2_density_kg_m3=180.0,
                chrastil_solubility_g_per_kg_co2=0.1,
                extract_yield_g=0.0,
                extractor_status="SUBCRITICAL_NO_EXTRACTION",
            )

        # Empirical scCO2 density (kg/m^3) around 100-350 bar, 35-60C -> ~650-920 kg/m^3
        density = min(960.0, max(250.0, 520.0 + 1.45 * (pressure_bar - 100.0) - 4.2 * (temperature_c - 35.0)))
        # Chrastil equation: c = rho^k * exp(a/T + b) -> ~4-14 g/kg CO2
        solubility = 0.008 * ((density / 100.0) ** 3.2) * math.exp(-0.015 * (temperature_c - 40.0))
        max_extract_g = feedstock_mass_kg * 35.0  # 3.5% extractable lipids/terpenes
        raw_yield_g = co2_flow_kg_h * extraction_hours * solubility * 0.72
        yield_g = min(max_extract_g, raw_yield_g)

        return SupercriticalCO2Result(
            pressure_bar=pressure_bar,
            temperature_c=temperature_c,
            is_supercritical_phase=True,
            co2_density_kg_m3=round(density, 1),
            chrastil_solubility_g_per_kg_co2=round(solubility, 2),
            extract_yield_g=round(yield_g, 1),
            extractor_status="SUPERCRITICAL_EXTRACTION_ACTIVE",
        )
