"""
Bicarbonate Inorganic Carbon Sequestration Sink Engine (ERW CDR).

Models atmospheric CO2 drawdown via silicate weathering into dissolved
bicarbonate (HCO3-) exported to groundwater/ocean alkalinity sinks with
10,000+ year permanence, deducting grinding/transport lifecycle emissions.
"""

from pydantic import BaseModel, Field


class BicarbonateSinkResult(BaseModel):
    """Telemetry output for ERW bicarbonate carbon dioxide removal (CDR)."""

    weathered_basalt_t_ha: float = Field(..., description="Dissolved basalt mass (t/ha/yr)")
    gross_co2_captured_t_ha: float = Field(..., description="Gross CO2 converted to HCO3- (tCO2/ha)")
    grinding_transport_t_ha: float = Field(..., description="Lifecycle crushing/hauling penalty (tCO2/ha)")
    net_cdr_tco2_ha: float = Field(..., description="Net verified inorganic CDR (tCO2/ha/yr)")
    permanence_years: int = Field(..., description="Geological bicarbonate permanence (years)")
    cdr_net_positive: bool = Field(..., description="True when net_cdr_tco2_ha > 0.5 tCO2/ha")
    status: str = Field(..., description="ERW carbon sink verdict")


class BicarbonateCarbonSinkEngine:
    """Computes net inorganic CO2 drawdown and geological permanence for ERW."""

    def compute_cdr_sink(
        self,
        basalt_dose_t_ha: float = 25.0,
        annual_weathering_pct: float = 16.2,
        haul_distance_km: float = 35.0,
    ) -> BicarbonateSinkResult:
        """Calculates net bicarbonate CDR after grinding & transport emissions."""
        weathered_t = round(basalt_dose_t_ha * (annual_weathering_pct / 100.0), 2)
        # ~0.29 tCO2 captured per tonne of weathered basalt silicate
        gross_co2 = round(weathered_t * 0.29, 3)
        # Crushing + diesel haul penalty (~0.018 tCO2/t + 0.00012 tCO2/t/km)
        lca_penalty = round(basalt_dose_t_ha * (0.018 + haul_distance_km * 0.00012), 3)
        net_cdr = round(gross_co2 - lca_penalty, 3)
        cdr_positive = net_cdr > 0.5

        status = "ERW_BICARBONATE_CDR_VERIFIED" if cdr_positive else "HIGH_HAUL_PENALTY_REDUCE_DISTANCE"

        return BicarbonateSinkResult(
            weathered_basalt_t_ha=weathered_t,
            gross_co2_captured_t_ha=gross_co2,
            grinding_transport_t_ha=lca_penalty,
            net_cdr_tco2_ha=net_cdr,
            permanence_years=10_000,
            cdr_net_positive=cdr_positive,
            status=status,
        )
