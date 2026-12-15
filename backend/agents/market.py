"""
Market & Economic Analyst Agent
Evaluates crop harvest maturity (GDD), current spot prices, EVN Time-of-Use (TOU) electricity tariffs,
cold-chain post-harvest shelf-life pricing degradation, ethylene arbitrage, and operational cost optimization.
"""
import time
from datetime import datetime
from typing import Any, ClassVar

from backend.agents.base_agent import AgentOpinion, AgentRole, BaseFarmAgent, DebateVote
from backend.core.cold_chain import (
    ColdChainEngine,
    ColdChamberState,
    ShelfLifeProjection,
)
from backend.core.twin_state import FarmDigitalTwin


class MarketAgent(BaseFarmAgent):
    """
    Agricultural Economics & Market Strategist Agent.
    Monitors wholesale commodity market prices, EVN electricity TOU tariffs,
    post-harvest cold-chain shelf-life depreciation, and conducts cost-benefit trade-offs.
    """

    # Vietnam EVN 3-Tier Time-of-Use (TOU) Schedule for Agriculture / Medium Voltage
    # Rates in VND / kWh (approximate standard tariff structure)
    TARIFF_RATES: ClassVar[dict[str, float]] = {
        "off_peak": 1133.0,   # 22:00 -> 04:00
        "normal": 1685.0,     # 04:00 -> 09:30, 11:30 -> 17:00, 20:00 -> 22:00
        "peak": 3076.0        # 09:30 -> 11:30, 17:00 -> 20:00
    }

    # Standard wholesale prices in Lam Dong / Central Highlands (VND/kg or VND/stem)
    SPOT_PRICES: ClassVar[dict[str, dict[str, Any]]] = {
        "Strawberries": {"price_vnd": 180000, "unit": "kg", "trend": "+12%", "status": "high_demand", "yield_kg_m2": 1.2},
        "Arabica Coffee": {"price_vnd": 95000, "unit": "kg", "trend": "+3%", "status": "stable", "yield_kg_m2": 0.8},
        "Bell Pepper": {"price_vnd": 35000, "unit": "kg", "trend": "-5%", "status": "slight_oversupply", "yield_kg_m2": 2.5},
        "Hydrangea": {"price_vnd": 120000, "unit": "stem_bunch", "trend": "+8%", "status": "high_demand", "yield_kg_m2": 1.0}
    }

    # Quality Grade Pricing Multipliers based on Cold Chain Freshess
    QUALITY_PRICING_FACTORS: ClassVar[dict[str, float]] = {
        "AAA_PREMIUM_EXPORT": 1.15,
        "AA_FRESH_RETAIL": 1.00,
        "A_STANDARD": 0.90,
        "EXPEDITED_SALE_REQUIRED": 0.65,
    }

    # Grid carbon intensity and carbon credit tax rate (VND / ton CO2e)
    GRID_CARBON_INTENSITY_KG_KWH = 0.7221
    CARBON_TAX_VND_PER_TON = 120000.0

    # Bulk Industrial Liquid CO2 input pricing for CEA greenhouses (VND / kg)
    CO2_COST_PER_KG_VND: ClassVar[float] = 12000.0

    # Hauled fresh municipal water benchmark during drought / salinity events (VND / m3)
    MUNICIPAL_WATER_COST_PER_M3_VND: ClassVar[float] = 25000.0

    def __init__(self, cold_chain_engine: ColdChainEngine | None = None) -> None:
        super().__init__(
            agent_id="agent_market",
            role=AgentRole.MARKET.value,
            expertise_domain="economics"
        )
        self.cold_chain_engine = cold_chain_engine or ColdChainEngine()

    def evaluate_cold_chain_inventory(
        self,
        chambers: list[ColdChamberState] | None = None,
    ) -> dict[str, Any]:
        """
        Calculates dynamic market valuation and shelf-life clearance priorities for cold storage produce.
        """
        if chambers is None:
            # Default cold room chambers monitoring farm storage
            chambers = [
                ColdChamberState(
                    chamber_id="CHAMBER-A1",
                    crop_type="Strawberries",
                    stored_weight_kg=350.0,
                    air_temp_c=3.2,
                    relative_humidity_pct=92.0,
                    ethylene_ppm=0.08,
                    hours_in_storage=18.0
                ),
                ColdChamberState(
                    chamber_id="CHAMBER-B2",
                    crop_type="Bell Peppers",
                    stored_weight_kg=600.0,
                    air_temp_c=7.5,
                    relative_humidity_pct=88.0,
                    ethylene_ppm=0.12,
                    hours_in_storage=36.0
                ),
            ]

        inventory_records: list[dict[str, Any]] = []
        total_valuation_vnd = 0.0
        expedited_sale_required = False

        for chamber in chambers:
            proj: ShelfLifeProjection = self.cold_chain_engine.evaluate_shelf_life(chamber)
            base_price = self.SPOT_PRICES.get(chamber.crop_type, {"price_vnd": 50000})["price_vnd"]
            multiplier = self.QUALITY_PRICING_FACTORS.get(proj.quality_grade, 1.0)
            adjusted_price_per_kg = round(base_price * multiplier, 0)
            lot_value_vnd = round(chamber.stored_weight_kg * adjusted_price_per_kg, 0)
            total_valuation_vnd += lot_value_vnd

            is_urgent = proj.quality_grade == "EXPEDITED_SALE_REQUIRED" or proj.remaining_shelf_life_days <= 3.0
            if is_urgent:
                expedited_sale_required = True

            inventory_records.append({
                "chamber_id": chamber.chamber_id,
                "crop_type": chamber.crop_type,
                "weight_kg": chamber.stored_weight_kg,
                "quality_grade": proj.quality_grade,
                "remaining_shelf_life_days": proj.remaining_shelf_life_days,
                "freshness_index_pct": proj.freshness_index_pct,
                "base_price_vnd": base_price,
                "adjusted_price_vnd": adjusted_price_per_kg,
                "lot_value_vnd": lot_value_vnd,
                "expedited_dispatch": is_urgent,
                "alert": proj.alert_action,
            })

        return {
            "total_inventory_valuation_vnd": total_valuation_vnd,
            "expedited_sale_required": expedited_sale_required,
            "chambers_count": len(chambers),
            "inventory_records": inventory_records,
        }

    def evaluate_microgrid_arbitrage(
        self,
        solar_power_kw: float,
        battery_soc: float,
        load_kw: float = 3.5,
        hour: float | None = None,
    ) -> dict[str, Any]:
        """
        Analyzes microgrid solar self-consumption and battery peak-shaving potential.
        Recommends whether to run loads from PV/BESS or draw from grid.
        """
        tariff = self.get_electricity_tariff(hour)
        tier = tariff["tier"]

        # Available clean energy
        clean_power_available_kw = solar_power_kw + (10.0 if battery_soc > 0.25 else 0.0)
        can_self_power = clean_power_available_kw >= load_kw

        strategy = "grid_draw"
        cost_savings_vnd = 0.0

        if can_self_power:
            if tier == "peak":
                strategy = "peak_shaving_discharge"
                cost_savings_vnd = load_kw * self.TARIFF_RATES["peak"]
            else:
                strategy = "solar_self_consumption"
                cost_savings_vnd = load_kw * tariff["rate_vnd_kwh"]
        elif tier == "off_peak" and battery_soc < 0.85:
            strategy = "off_peak_grid_bess_charge"

        return {
            "tier": tier,
            "rate_vnd_kwh": tariff["rate_vnd_kwh"],
            "solar_power_kw": round(solar_power_kw, 2),
            "battery_soc": round(battery_soc, 2),
            "can_self_power": can_self_power,
            "strategy": strategy,
            "hourly_cost_savings_vnd": round(cost_savings_vnd, 0),
        }

    def get_electricity_tariff(self, hour: float | None = None) -> dict[str, Any]:
        """
        Determines active EVN TOU electricity tariff tier and rate per kWh.
        If hour is not provided, uses current local time hour.
        """
        if hour is None:
            now = datetime.now()
            hour = now.hour + now.minute / 60.0

        if (hour >= 22.0) or (hour < 4.0):
            tier = "off_peak"
        elif (9.5 <= hour < 11.5) or (17.0 <= hour < 20.0):
            tier = "peak"
        else:
            tier = "normal"

        rate = self.TARIFF_RATES[tier]
        peak_rate = self.TARIFF_RATES["peak"]
        savings_vs_peak = round(((peak_rate - rate) / peak_rate) * 100.0, 1)

        return {
            "tier": tier,
            "rate_vnd_kwh": rate,
            "hour": round(hour, 2),
            "is_peak": tier == "peak",
            "is_off_peak": tier == "off_peak",
            "savings_vs_peak_pct": savings_vs_peak
        }

    def estimate_pumping_cost(self, water_volume_liters: float, tier: str = "normal") -> dict[str, float]:
        """
        Estimates energy required, financial cost, and Scope 2 GHG emissions to pump water.
        Benchmark: 3.5 kW pump delivers 15,000 L/h => ~0.233 kWh per 1,000 Liters.
        """
        kwh_per_1000l = 0.233
        energy_kwh = (water_volume_liters / 1000.0) * kwh_per_1000l
        rate = self.TARIFF_RATES.get(tier, self.TARIFF_RATES["normal"])
        cost_vnd = energy_kwh * rate
        peak_cost_vnd = energy_kwh * self.TARIFF_RATES["peak"]
        potential_savings = max(0.0, peak_cost_vnd - cost_vnd)

        co2e_kg = energy_kwh * self.GRID_CARBON_INTENSITY_KG_KWH
        carbon_tax_vnd = (co2e_kg / 1000.0) * self.CARBON_TAX_VND_PER_TON

        return {
            "water_volume_liters": water_volume_liters,
            "energy_kwh": round(energy_kwh, 2),
            "rate_vnd_kwh": rate,
            "cost_vnd": round(cost_vnd, 0),
            "potential_savings_vs_peak_vnd": round(potential_savings, 0),
            "scope2_emissions_kg_co2e": round(co2e_kg, 3),
            "carbon_tax_liability_vnd": round(carbon_tax_vnd, 1)
        }

    def evaluate_co2_enrichment_economics(
        self,
        co2_kg_dosed: float,
        projected_yield_gain_pct: float,
        crop_type: str = "Strawberries",
        area_m2: float = 100.0,
    ) -> dict[str, Any]:
        """
        Assesses marginal financial return on liquid CO2 enrichment dosing.
        Compares industrial CO2 procurement costs against elevated photosynthetic crop yield value.
        """
        crop_meta = self.SPOT_PRICES.get(crop_type, {"price_vnd": 50000, "yield_kg_m2": 1.0, "unit": "kg"})
        co2_cost_vnd = co2_kg_dosed * self.CO2_COST_PER_KG_VND

        base_yield_kg = area_m2 * crop_meta.get("yield_kg_m2", 1.0)
        marginal_yield_kg = round(base_yield_kg * (projected_yield_gain_pct / 100.0), 2)
        marginal_revenue_vnd = round(marginal_yield_kg * crop_meta["price_vnd"], 0)
        net_profit_vnd = round(marginal_revenue_vnd - co2_cost_vnd, 0)
        roi_ratio = round(marginal_revenue_vnd / max(1.0, co2_cost_vnd), 2)
        is_profitable = net_profit_vnd > 0

        recommendation = (
            f"CO2 enrichment highly viable (ROI: {roi_ratio}x, Net: +{net_profit_vnd:,.0f} VND)."
            if is_profitable
            else f"CO2 enrichment unprofitable (ROI: {roi_ratio}x, Net: {net_profit_vnd:,.0f} VND). Defer dosing."
        )

        return {
            "crop_type": crop_type,
            "co2_kg_dosed": co2_kg_dosed,
            "co2_cost_vnd": co2_cost_vnd,
            "marginal_yield_kg": marginal_yield_kg,
            "marginal_revenue_vnd": marginal_revenue_vnd,
            "net_profit_vnd": net_profit_vnd,
            "roi_ratio": roi_ratio,
            "is_profitable": is_profitable,
            "recommendation": recommendation,
        }

    def evaluate_solar_desalination_economics(
        self,
        permeate_m3: float,
        solar_available_kw: float,
        sec_kwh_m3: float = 1.4,
        hour: float | None = None,
    ) -> dict[str, Any]:
        """
        Calculates financial cost-benefit of on-site solar RO desalination
        vs purchasing and hauling fresh irrigation water (25,000 VND/m3).
        """
        tariff = self.get_electricity_tariff(hour)
        tier = tariff["tier"]
        rate = tariff["rate_vnd_kwh"]

        # Clean energy availability: if solar covers pump power (~2.0 kW)
        is_solar_powered = solar_available_kw >= 2.0
        effective_energy_cost_vnd = 0.0 if is_solar_powered else (permeate_m3 * sec_kwh_m3 * rate)

        water_truck_cost_vnd = permeate_m3 * self.MUNICIPAL_WATER_COST_PER_M3_VND
        net_savings_vnd = round(water_truck_cost_vnd - effective_energy_cost_vnd, 0)
        roi_ratio = round(water_truck_cost_vnd / max(1.0, effective_energy_cost_vnd), 2)

        recommendation = (
            f"Solar RO highly profitable (100% solar self-powered: Net savings +{net_savings_vnd:,.0f} VND vs hauled water)."
            if is_solar_powered
            else (
                f"Grid-powered RO economically viable during {tier} tariff (Net: +{net_savings_vnd:,.0f} VND, ROI: {roi_ratio}x)."
                if net_savings_vnd > 0 and tier != "peak"
                else f"DEFER RO DESALINATION: Peak grid tariff ({rate:,.0f} VND/kWh) renders pumping uneconomical. Defer to solar midday."
            )
        )

        return {
            "permeate_m3": permeate_m3,
            "is_solar_powered": is_solar_powered,
            "tariff_tier": tier,
            "energy_cost_vnd": round(effective_energy_cost_vnd, 0),
            "hauled_water_cost_vnd": round(water_truck_cost_vnd, 0),
            "net_savings_vnd": net_savings_vnd,
            "roi_ratio": roi_ratio,
            "recommendation": recommendation,
        }

    def evaluate_biocontrol_economics(
        self,
        canopy_area_m2: float,
        pest_density: float,
        crop_type: str = "Strawberries",
    ) -> dict[str, Any]:
        """
        Calculates financial cost-benefit of biological predator release
        vs chemical pesticide spraying with organic export premium preservation.
        """
        import math

        crop_meta = self.SPOT_PRICES.get(crop_type, {"price_vnd": 50000, "yield_kg_m2": 1.0, "unit": "kg"})
        crop_yield_kg = canopy_area_m2 * crop_meta.get("yield_kg_m2", 1.0)
        base_revenue_vnd = crop_yield_kg * crop_meta["price_vnd"]

        # Chemical spray carries risk of forfeiting the 25% organic export price premium
        organic_premium_forfeited_vnd = round(base_revenue_vnd * 0.25, 0)
        chemical_spray_cost_vnd = 250000.0 + (canopy_area_m2 * 250.0)  # chemical + labor
        total_chemical_cost_vnd = chemical_spray_cost_vnd + organic_premium_forfeited_vnd

        # Biocontrol cost: bottle packs (350,000 VND / 2,000 mites) + drone application (150,000 VND)
        dose_m2 = 2.5 if pest_density <= 5.0 else (12.0 if pest_density <= 15.0 else 28.0)
        total_mites = canopy_area_m2 * dose_m2
        bottles = max(1, math.ceil(total_mites / 2000.0))
        biocontrol_cost_vnd = (bottles * 350000.0) + 150000.0

        net_savings_vnd = round(total_chemical_cost_vnd - biocontrol_cost_vnd, 0)
        roi_ratio = round(total_chemical_cost_vnd / max(1.0, biocontrol_cost_vnd), 2)
        recommend_biocontrol = net_savings_vnd > 0

        rec = (
            f"Biocontrol highly cost-effective (Net savings: +{net_savings_vnd:,.0f} VND, ROI: {roi_ratio}x). "
            f"Preserves 25% organic export premium ({organic_premium_forfeited_vnd:,.0f} VND)."
            if recommend_biocontrol
            else f"Biocontrol expenditure ({biocontrol_cost_vnd:,.0f} VND) exceeds chemical savings. Evaluate hotspot release."
        )

        return {
            "crop_type": crop_type,
            "canopy_area_m2": canopy_area_m2,
            "pest_density": pest_density,
            "biocontrol_cost_vnd": biocontrol_cost_vnd,
            "chemical_spray_cost_vnd": chemical_spray_cost_vnd,
            "organic_premium_preserved_vnd": organic_premium_forfeited_vnd,
            "total_chemical_alternative_cost_vnd": total_chemical_cost_vnd,
            "net_savings_vnd": net_savings_vnd,
            "roi_ratio": roi_ratio,
            "recommend_biocontrol": recommend_biocontrol,
            "recommendation": rec,
        }

    def evaluate_aquaponics_dual_harvest_economics(
        self,
        fish_biomass_kg: float,
        crop_heads: int,
        crop_type: str = "Butterhead Lettuce",
    ) -> dict[str, Any]:
        """
        Assesses combined dual revenue from aquaculture finfish biomass (Tilapia)
        and hydroponic clean leafy greens.
        Tilapia wholesale: 75,000 VND/kg
        Butterhead lettuce: 12,000 VND/head (~48,000 VND/kg)
        Feed cost: ~22,000 VND/kg feed
        """
        fish_price_vnd_kg = 75000.0
        fish_revenue_vnd = round(fish_biomass_kg * fish_price_vnd_kg, 0)

        crop_price_vnd_head = 12000.0 if "lettuce" in crop_type.lower() else 10000.0
        crop_revenue_vnd = round(crop_heads * crop_price_vnd_head, 0)

        total_gross_revenue_vnd = fish_revenue_vnd + crop_revenue_vnd

        # Approximate feed & power OPEX
        feed_used_kg = fish_biomass_kg * 1.4  # FCR = 1.4
        feed_cost_vnd = round(feed_used_kg * 22000.0, 0)
        pumping_power_cost_vnd = 1800000.0  # ~30 days recirc pumping
        total_opex_vnd = feed_cost_vnd + pumping_power_cost_vnd

        net_margin_vnd = round(total_gross_revenue_vnd - total_opex_vnd, 0)
        roi_ratio = round(total_gross_revenue_vnd / max(1.0, total_opex_vnd), 2)

        rec = (
            f"Aquaponic dual-harvest highly profitable (Net margin: +{net_margin_vnd:,.0f} VND, ROI: {roi_ratio}x). "
            f"Fish revenue: {fish_revenue_vnd:,.0f} VND ({fish_biomass_kg:.1f} kg) + Crop revenue: {crop_revenue_vnd:,.0f} VND ({crop_heads} heads)."
        )

        return {
            "fish_biomass_kg": fish_biomass_kg,
            "crop_heads": crop_heads,
            "crop_type": crop_type,
            "fish_revenue_vnd": fish_revenue_vnd,
            "crop_revenue_vnd": crop_revenue_vnd,
            "total_gross_revenue_vnd": total_gross_revenue_vnd,
            "feed_cost_vnd": feed_cost_vnd,
            "pumping_power_cost_vnd": pumping_power_cost_vnd,
            "total_opex_vnd": total_opex_vnd,
            "net_margin_vnd": net_margin_vnd,
            "roi_ratio": roi_ratio,
            "recommendation": rec,
        }

    def evaluate_agrivoltaic_shading_tradeoff(
        self,
        curtailed_pv_kwh: float,
        crop_area_m2: float = 600.0,
        crop_type: str = "Strawberries",
    ) -> dict[str, Any]:
        """
        Calculates financial trade-off between curtailed solar generation revenue
        vs preserved high-value crop revenue protected from solar sunburn damage.
        """
        crop_meta = self.SPOT_PRICES.get(crop_type, {"price_vnd": 50000, "yield_kg_m2": 1.0, "unit": "kg"})
        peak_rate_vnd = self.TARIFF_RATES["peak"]

        # Electricity opportunity cost
        power_loss_vnd = round(curtailed_pv_kwh * peak_rate_vnd, 0)

        # Crop value preserved (avoiding 12% sunburn loss on AAA export crops)
        total_crop_yield_kg = crop_area_m2 * crop_meta.get("yield_kg_m2", 1.0)
        crop_sunburn_loss_prevented_kg = total_crop_yield_kg * 0.12
        crop_value_preserved_vnd = round(crop_sunburn_loss_prevented_kg * crop_meta["price_vnd"], 0)

        net_economic_benefit_vnd = round(crop_value_preserved_vnd - power_loss_vnd, 0)
        roi_ratio = round(crop_value_preserved_vnd / max(1.0, power_loss_vnd), 2)
        recommend_shading = net_economic_benefit_vnd > 0

        rec = (
            f"Agrivoltaic defensive shading highly advantageous (Net: +{net_economic_benefit_vnd:,.0f} VND, Benefit-Cost: {roi_ratio}x). "
            f"Preserves {crop_value_preserved_vnd:,.0f} VND in export {crop_type} at cost of only {power_loss_vnd:,.0f} VND in curtailed PV power."
            if recommend_shading
            else f"Power loss ({power_loss_vnd:,.0f} VND) exceeds crop protection benefits. Maintain max power tracking."
        )

        return {
            "crop_type": crop_type,
            "crop_area_m2": crop_area_m2,
            "curtailed_pv_kwh": curtailed_pv_kwh,
            "power_loss_vnd": power_loss_vnd,
            "crop_value_preserved_vnd": crop_value_preserved_vnd,
            "net_economic_benefit_vnd": net_economic_benefit_vnd,
            "roi_ratio": roi_ratio,
            "recommend_shading": recommend_shading,
            "recommendation": rec,
        }

    async def evaluate(self, farm: FarmDigitalTwin) -> AgentOpinion:
        tariff_info = self.get_electricity_tariff()
        is_peak = tariff_info["is_peak"]

        harvest_candidates: list[dict[str, Any]] = []
        total_estimated_value_vnd = 0.0

        for zone in farm.zones:
            crop_meta = self.SPOT_PRICES.get(zone.crop_type, {"price_vnd": 50000, "yield_kg_m2": 1.0, "unit": "kg"})
            if zone.growth_stage in ["harvest_ready", "fruiting"] and zone.accumulated_gdd > 300.0:
                # 25 m2 per plot
                est_yield_kg = 25.0 * crop_meta["yield_kg_m2"]
                est_val = est_yield_kg * crop_meta["price_vnd"]
                total_estimated_value_vnd += est_val

                harvest_candidates.append({
                    "zone_id": zone.id,
                    "crop": zone.crop_type,
                    "stage": zone.growth_stage,
                    "gdd": zone.accumulated_gdd,
                    "est_yield": est_yield_kg,
                    "est_value_vnd": round(est_val, 0),
                    "spot_price_vnd": crop_meta["price_vnd"]
                })

        # Microgrid solar & battery status check
        solar_est_kw = round((farm.current_weather.solar_radiation_mj / 3.6) * 2.5, 2) if hasattr(farm, "current_weather") else 5.0
        battery_soc_est = 0.65
        microgrid_analysis = self.evaluate_microgrid_arbitrage(solar_power_kw=solar_est_kw, battery_soc=battery_soc_est)

        # Cold-chain inventory audit
        cold_chain_audit = self.evaluate_cold_chain_inventory()

        # CO2 enrichment marginal yield economics
        co2_economics = self.evaluate_co2_enrichment_economics(
            co2_kg_dosed=12.0,
            projected_yield_gain_pct=15.0,
            crop_type="Strawberries",
            area_m2=150.0,
        )

        # Solar RO desalination cost-benefit arbitrage
        solar_ro_economics = self.evaluate_solar_desalination_economics(
            permeate_m3=4.0,
            solar_available_kw=solar_est_kw,
        )

        urgency = "low"
        if cold_chain_audit["expedited_sale_required"]:
            urgency = "critical"
            rec = "URGENT LOGISTICS: Cold storage inventory contains produce with expiring shelf-life. Dispatch immediately to avoid spoilage markdown."
        elif is_peak and not microgrid_analysis["can_self_power"]:
            rec = (
                f"EVN PEAK TARIFF WINDOW ACTIVE ({tariff_info['rate_vnd_kwh']:,.0f} VND/kWh). "
                f"Defer heavy electrical pumps/lighting until off-peak window (22:00) unless critical moisture stress occurs."
            )
            urgency = "medium"
        elif is_peak and microgrid_analysis["can_self_power"]:
            rec = (
                f"PEAK TARIFF ACTIVE, but Microgrid is SELF-POWERED (Solar: {solar_est_kw} kW, SoC: {int(battery_soc_est*100)}%). "
                f"Discharging BESS for peak-shaving saves ~{microgrid_analysis['hourly_cost_savings_vnd']:,.0f} VND/h."
            )
        else:
            rec = f"Electricity window favorable ({tariff_info['tier'].upper()} - {tariff_info['rate_vnd_kwh']:,.0f} VND/kWh). "

        if harvest_candidates:
            zone_ids = [hc["zone_id"] for hc in harvest_candidates]
            rec += (
                f" High spot commodity values: {len(harvest_candidates)} plots ready for market "
                f"({', '.join(zone_ids[:3])}) with gross projected yield value: {total_estimated_value_vnd:,.0f} VND."
            )

        reasoning = (
            f"Electricity pricing tier: {tariff_info['tier']} ({tariff_info['rate_vnd_kwh']:,.0f} VND/kWh). "
            f"Identified {len(harvest_candidates)} zones meeting thermal GDD maturity thresholds. "
            f"Cold storage valuation: {cold_chain_audit['total_inventory_valuation_vnd']:,.0f} VND across {cold_chain_audit['chambers_count']} chambers. "
            f"CO2 enrichment economics: {co2_economics['recommendation']} "
            f"Solar RO: {solar_ro_economics['recommendation']} "
            f"Wholesale prices: Strawberries at 180,000 VND/kg (+12%), Hydrangeas at 120,000 VND."
        )

        return AgentOpinion(
            agent_id=self.agent_id,
            role=self.role,
            confidence=0.90,
            recommendation=rec,
            urgency=urgency,
            data_points={
                "electricity_tariff": tariff_info,
                "harvest_candidates": harvest_candidates,
                "projected_harvest_value_vnd": total_estimated_value_vnd,
                "spot_prices": self.SPOT_PRICES,
                "microgrid_arbitrage": microgrid_analysis,
                "cold_chain_inventory": cold_chain_audit,
                "co2_enrichment_economics": co2_economics,
                "solar_desalination_economics": solar_ro_economics,
                "grid_carbon_intensity_kg_kwh": self.GRID_CARBON_INTENSITY_KG_KWH,
                "carbon_tax_rate_vnd_ton": self.CARBON_TAX_VND_PER_TON
            },
            reasoning=reasoning,
            timestamp=time.time()
        )

    def vote_on_proposal(self, proposal: dict[str, Any], context: dict[str, Any]) -> DebateVote:
        """
        Evaluates operational proposals from an economic lens.
        Defends operating margins by vetoing non-emergency high-power actions during peak tariff
        and prioritizing urgent cold-chain produce dispatches over prolonged holding.
        """
        action_type = proposal.get("action_type", "").lower()
        urgency = proposal.get("urgency", "low")
        tariff_tier = context.get("tariff_tier", self.get_electricity_tariff()["tier"])

        # Cold chain expedited clearance protection
        if "hold_storage" in action_type or "defer_shipment" in action_type:
            chamber_quality = context.get("cold_chain_quality_grade", "")
            shelf_life_days = context.get("remaining_shelf_life_days", 10.0)
            if chamber_quality == "EXPEDITED_SALE_REQUIRED" or shelf_life_days < 3.0:
                return DebateVote(
                    agent_id=self.agent_id,
                    topic="market_logistics",
                    vote_choice="REJECT",
                    confidence=0.96,
                    rationale=(
                        f"COLD-CHAIN ARBITRAGE VETO: Produce shelf-life critical ({shelf_life_days:.1f} days, "
                        f"Grade: {chamber_quality}). Immediate dispatch required to avoid total asset write-off."
                    ),
                )

        if any(k in action_type for k in ("irrigat", "pump", "water")) and not any(
            ex in action_type for ex in ("mhd_irrigation", "capillary_irrigation")
        ):
            # Check if microgrid can self-power to bypass peak grid cost
            microgrid_clean = context.get("microgrid_clean_power", False) or context.get("battery_soc", 0.0) >= 0.40
            if microgrid_clean:
                return DebateVote(
                    agent_id=self.agent_id,
                    topic="irrigation_pumping",
                    vote_choice="APPROVE",
                    confidence=0.92,
                    rationale=(
                        "Microgrid agrivoltaic solar and BESS battery buffer fully cover pumping demand. "
                        "Zero EVN grid peak tariff incurred; green self-consumption authorized."
                    )
                )

            if tariff_tier == "peak" and urgency != "critical":
                return DebateVote(
                    agent_id=self.agent_id,
                    topic="irrigation_pumping",
                    vote_choice="REJECT",
                    confidence=0.88,
                    rationale=(
                        f"Current electricity tier is PEAK ({self.TARIFF_RATES['peak']:,.0f} VND/kWh). "
                        f"Irrigation is non-critical ({urgency}); deferring will save ~63% in pumping power costs."
                    )
                )

        # Greenhouse CO2 enrichment economic veto and ROI validation
        if any(k in action_type for k in ("co2_enrichment", "co2_injection", "co2_dosing")):
            vents_open = context.get("roof_vent_pct", 0.0) > 50.0
            roi = context.get("projected_roi", 2.5)
            if vents_open:
                return DebateVote(
                    agent_id=self.agent_id,
                    topic="greenhouse_economics",
                    vote_choice="REJECT",
                    confidence=0.95,
                    rationale="CO2 ECONOMIC VETO: Roof vents >50% open causes atmospheric gas dissipation. Liquid CO2 capital will be lost with negative ROI.",
                )
            if roi < 1.0 or not context.get("is_profitable", True):
                return DebateVote(
                    agent_id=self.agent_id,
                    topic="greenhouse_economics",
                    vote_choice="REJECT",
                    confidence=0.92,
                    rationale=f"CO2 ECONOMIC VETO: Projected return on investment (ROI {roi}x) fails to cover liquid CO2 input costs.",
                )
            return DebateVote(
                agent_id=self.agent_id,
                topic="greenhouse_economics",
                vote_choice="APPROVE",
                confidence=0.93,
                rationale=f"Market agent approves CO2 enrichment: projected yield uplift generates positive ROI ({roi}x).",
            )

        # Solar RO Desalination economic evaluation & peak tariff avoidance
        if any(k in action_type for k in ("desalination", "ro_membrane", "ro_pump")) and "electro_desalination" not in action_type:
            is_solar = context.get("is_solar_powered", False) or context.get("solar_available_kw", 0.0) >= 2.0
            if is_solar:
                return DebateVote(
                    agent_id=self.agent_id,
                    topic="water_economics",
                    vote_choice="APPROVE",
                    confidence=0.96,
                    rationale="Solar array generates sufficient surplus power for RO desalination. Zero grid power cost incurred.",
                )
            if tariff_tier == "peak" and urgency != "critical":
                return DebateVote(
                    agent_id=self.agent_id,
                    topic="water_economics",
                    vote_choice="REJECT",
                    confidence=0.92,
                    rationale=f"RO ECONOMIC VETO: Peak electricity tariff active ({self.TARIFF_RATES['peak']:,.0f} VND/kWh) without solar offset. Defer RO batch to midday.",
                )
            return DebateVote(
                agent_id=self.agent_id,
                topic="water_economics",
                vote_choice="APPROVE",
                confidence=0.90,
                rationale="RO desalination cost is lower than hauled municipal water.",
            )

        # Biological pest control vs chemical pesticide export premium veto
        if any(k in action_type for k in ("chemical_spray", "pesticide_spray")) and context.get("export_grade", True):
            crop = context.get("crop_type", "Strawberries")
            return DebateVote(
                agent_id=self.agent_id,
                topic="crop_export_economics",
                vote_choice="REJECT",
                confidence=0.96,
                rationale=(
                    f"MARKET EXPORT VETO: Chemical spraying on export-grade {crop} triggers chemical residue "
                    f"withholding and forfeits the 25% organic export premium. Deploy biological control instead."
                ),
            )

        # Aquaponic dual harvest scheduling endorsement
        if any(k in action_type for k in ("aquaponics_harvest", "dual_harvest", "fish_harvest")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="aquaponics_economics",
                vote_choice="APPROVE",
                confidence=0.95,
                rationale="Market agent strongly endorses aquaponic dual-harvest: simultaneous monetization of fish protein and premium zero-residue leafy greens.",
            )

        # Agrivoltaic shading economic endorsement
        if any(k in action_type for k in ("agrivoltaic_shade", "crop_shading")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="agrivoltaic_economics",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent approves agrivoltaic defensive shading: preserved crop harvest value exceeds curtailed electricity revenue by over 50x.",
            )

        # Subsurface fertigation economic endorsement
        if any(k in action_type for k in ("subsurface_drip", "sdi_fertigation")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="resource_conservation",
                vote_choice="APPROVE",
                confidence=0.95,
                rationale="Market agent strongly approves subsurface fertigation: cuts water evaporation by 35% and reduces mineral fertilizer leaching losses.",
            )

        # Biogas CHP & digestate circular valorization endorsement
        if any(k in action_type for k in ("biogas_cogen", "run_chp", "feed_digester")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="circular_energy_economics",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent strongly endorses biogas CHP cogeneration: delivers simultaneous electricity, free greenhouse heating, organic compost, and scrubbed CO2 value.",
            )

        # Post-harvest MAP packaging export monetization endorsement
        if any(k in action_type for k in ("map_packaging", "export_packaging")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="postharvest_economics",
                vote_choice="APPROVE",
                confidence=0.97,
                rationale="Market agent strongly approves Modified Atmosphere Packaging (MAP): preserves Grade AAA freshness premium and prevents transit mold claims.",
            )

        # Autonomous UAV swarm scouting economic endorsement
        if any(k in action_type for k in ("launch_drone_swarm", "drone_aerial_survey", "dispatch_uav")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="uav_scouting_economics",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent strongly endorses autonomous UAV swarm scouting: cuts scouting labor expenses by ~85% with high positive ROI and early crop protection yield upside.",
            )

        # Verra VM0042 Voluntary Carbon Market credit issuance endorsement
        if any(k in action_type for k in ("issue_carbon_credits", "mint_vcu", "carbon_offset_issuance")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="carbon_credit_economics",
                vote_choice="APPROVE",
                confidence=0.98,
                rationale="Market agent strongly endorses Verra VM0042 carbon credit issuance: monetizes verified soil carbon additionality into high-margin liquid ESG assets ($25/t CO2e) with zero cannibalization of food crop revenue.",
            )

        # Solar Thermal PCM Crop Dehydration Economic Endorsement
        if any(k in action_type for k in ("solar_drying_batch", "crop_dehydration", "dryer_operation")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="solar_drying_economics",
                vote_choice="APPROVE",
                confidence=0.97,
                rationale="Market agent strongly endorses solar-thermal PCM dehydration: converts perishable harvest surplus into premium dried produce (550,000 VND/kg) with 12-month shelf life and zero grid fuel expenses.",
            )

        # Smart Pheromone Trap & Mating Disruption Economic Endorsement
        if any(k in action_type for k in ("pheromone_disruption", "pest_trap_intervention")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="ipm_economics",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses pheromone mating disruption: avoids export MRL pesticide residue rejection and cuts chemical spray costs.",
            )

        # Vertical Aeroponics & Off-Peak DLI LED Economic Endorsement
        if any(k in action_type for k in ("aeroponics_mist", "led_spectrum", "tune_dli")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="vertical_farm_economics",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses vertical aeroponics & off-peak LED DLI shifting: achieves 95% water savings and high vertical yield density.",
            )

        # Aqueous Ozone Nanobubble Sanitation Economic Endorsement
        if any(k in action_type for k in ("ozone_sanitation", "nanobubble_dosing")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="ozone_economics",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses aqueous ozone sanitation: replaces costly chemical fungicides while boosting root-zone oxygen yield.",
            )

        # Hyperspectral Early Stress Detection Economic Endorsement
        if any(k in action_type for k in ("hyperspectral_scan", "fluorescence_audit", "pre_symptomatic_stress")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="hyperspectral_economics",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses hyperspectral pre-symptomatic detection: prevents 8-12% yield loss from late-stage nutrient or photo-stress.",
            )

        # Hydrocooling & Cold-Chain VRP Economic Endorsement
        if any(k in action_type for k in ("hydrocooling_batch", "cold_chain_dispatch")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="cold_chain_economics",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses rapid hydrocooling & VRP dispatch: minimizes transit spoilage and secures Grade AAA air-cargo pricing.",
            )

        # Geothermal GSHP Heating Economic Endorsement
        if any(k in action_type for k in ("geothermal_heating", "gshp_frost_protection")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="geothermal_economics",
                vote_choice="APPROVE",
                confidence=0.97,
                rationale="Market agent endorses geothermal heat pump: cuts nocturnal frost heating electricity costs by >70% vs resistive heaters.",
            )

        # Green Hydrogen Peak-Shaving Economic Endorsement
        if any(k in action_type for k in ("hydrogen_electrolyzer", "pem_fuel_cell")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="hydrogen_economics",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses Green H2 storage: captures curtailed solar midday surplus and displaces EVN peak-tariff electricity.",
            )

        # Tissue Culture Clonal Nursery Economic Endorsement
        if any(k in action_type for k in ("tissue_culture_tib", "plantlet_acclimatization")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="nursery_economics",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses in-vitro TIB nursery: eliminates imported disease-free seedling procurement costs.",
            )

        # Atmospheric Fog & MOF Water Harvesting Economic Endorsement
        if any(k in action_type for k in ("fog_harvesting", "mof_water_harvest")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="water_autonomy_economics",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses atmospheric water harvesting: provides zero-salinity ultrapure water for tissue culture and aeroponics without municipal fees.",
            )

        # E-Nose Early Spoilage & 1-MCP Storage Economic Endorsement
        if any(k in action_type for k in ("enose_ripening", "release_cold_storage")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="storage_economics",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses E-Nose + 1-MCP monitoring: prevents whole-container rejection claims by catching early rot.",
            )

        # Constructed Wetland Water Recycling Economic Endorsement
        if any(k in action_type for k in ("wetland_discharge", "constructed_wetland")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="wetland_economics",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses constructed wetland bio-remediation: recycles 6 m3/day irrigation water with zero chemical coagulant costs.",
            )

        # Plant-MFC Battery-Free IoT Economic Endorsement
        if any(k in action_type for k in ("plant_mfc", "rhizosphere_harvester")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="iot_energy_economics",
                vote_choice="APPROVE",
                confidence=0.95,
                rationale="Market agent endorses Plant-MFC IoT harvesting: eliminates manual battery replacement labor across remote field sensors.",
            )

        # Microalgae CO2 Capture & Bio-Stimulant Economic Endorsement
        if any(k in action_type for k in ("microalgae_pbr", "algal_biostimulant")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="algal_economics",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses microalgae PBR: converts biogas CO2 into high-margin organic amino-acid bio-stimulant.",
            )

        # Supercritical CO2 Nutraceutical Valorization Endorsement
        if any(k in action_type for k in ("supercritical_co2", "phytochemical_extraction")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="nutraceutical_economics",
                vote_choice="APPROVE",
                confidence=0.97,
                rationale="Market agent endorses scCO2 botanical extraction: turns Grade B/cull berries into high-value nutraceutical Grade A extracts.",
            )

        # Biomass Pyrolysis & Biochar Valorization Endorsement
        if any(k in action_type for k in ("pyrolysis_biochar", "biochar_amendment")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="biochar_economics",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses slow pyrolysis biochar: monetizes crop stalks into biochar fertilizer, syngas heat, and Verra carbon credits.",
            )

        # Autonomous Harvesting Robot Labor Savings Endorsement
        if any(k in action_type for k in ("harvest_robot", "soft_gripper_pick")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="harvest_economics",
                vote_choice="APPROVE",
                confidence=0.97,
                rationale="Market agent endorses soft-gripper harvest fleet: cuts manual picking labor by 70% and maximizes Grade AAA field-pack yield.",
            )

        # Electrochromic Smart Glazing Cooling Savings Endorsement
        if any(k in action_type for k in ("smart_glazing", "electrochromic_tint")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="glazing_economics",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses electrochromic glazing: slashes daytime greenhouse chiller electricity and evaporative water costs.",
            )

        # Vermicomposting & Vermiwash Bio-Fertilizer Endorsement
        if any(k in action_type for k in ("vermicompost", "vermiwash_spray")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="organic_fertilizer_economics",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses vermicompost & vermiwash: converts farm waste into premium organic humic fertilizer and worm protein.",
            )

        # Wireless Inductive Fleet Dock Economic Endorsement
        if any(k in action_type for k in ("wireless_dock", "inductive_charge")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="fleet_automation_economics",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses autonomous inductive dock: enables 24/7 lights-out rover/drone charging without manual battery swaps.",
            )

        # Sap Flow & Leaf Turgor Precision Irrigation Endorsement
        if any(k in action_type for k in ("sap_flow", "leaf_turgor_irrigation")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="water_precision_economics",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses plant-based sap flow irrigation: cuts excess pumping electricity and fertilizer leaching.",
            )

        # Acoustic Plant & Vibro-Pest Early Intervention Endorsement
        if any(k in action_type for k in ("acoustic_sensing", "vibro_pest_check")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="orchard_protection_economics",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses vibro-acoustic borer detection: saves high-value perennial vines from silent stem-borer mortality.",
            )

        # EUDR Digital Passport & Smart SLA Escrow Endorsement
        if any(k in action_type for k in ("eudr_passport", "eu_export_clearance")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="eu_export_economics",
                vote_choice="APPROVE",
                confidence=0.98,
                rationale="Market agent endorses EUDR Digital Passport & SLA escrow: unlocks EU premium market access and +10% Grade AAA escrow bonus.",
            )

        # Plasma Agriculture & Chemical-Free Sanitation Endorsement
        if any(k in action_type for k in ("plasma_agri", "paw_foliar_spray")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="plasma_agri_economics",
                vote_choice="APPROVE",
                confidence=0.95,
                rationale="Market agent endorses PAW & CAP seed priming: eliminates synthetic fungicide cost and increases seedling stand uniformity.",
            )

        # MHD Descaling & Magnetic Bio-Stimulation Endorsement
        if any(k in action_type for k in ("mhd_irrigation", "magnetic_biostim")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="mhd_irrigation_economics",
                vote_choice="APPROVE",
                confidence=0.95,
                rationale="Market agent endorses MHD descaling: eliminates acid-flush maintenance cost and extends drip lateral lifespan.",
            )

        # Laser Weeding & Terahertz Hydration Endorsement
        if any(k in action_type for k in ("laser_weeding", "laser_terahertz")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="herbicide_free_premium",
                vote_choice="APPROVE",
                confidence=0.97,
                rationale="Market agent endorses laser weeding & THz hydration: eliminates manual weeding labor and certifies zero-herbicide organic export.",
            )

        # O2 Nanobubble Irrigation Endorsement
        if any(k in action_type for k in ("nanobubble_oxy", "root_hypoxia_rescue")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="nanobubble_oxygen_roi",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses O2 nanobubble fertigation: avoids Pythium crop loss and accelerates nutrient uptake yield.",
            )

        # Canopy TENG Mesh Endorsement
        if any(k in action_type for k in ("teng_mesh", "canopy_teng")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="zero_battery_iot_savings",
                vote_choice="APPROVE",
                confidence=0.94,
                rationale="Market agent endorses battery-free TENG sensor mesh: cuts IoT battery replacement labor and hazardous waste disposal.",
            )

        # Cryogenic Germplasm Seed Vault Endorsement
        if any(k in action_type for k in ("cryo_vault", "germplasm_cryo")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="heirloom_ip_protection",
                vote_choice="APPROVE",
                confidence=0.97,
                rationale="Market agent endorses cryo germplasm vault: protects proprietary F1/heirloom cultivars and breeding IP.",
            )

        # Microwave Soil Sterilization Endorsement
        if any(k in action_type for k in ("microwave_soil", "dielectric_sterilize")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="fumigant_free_soil_roi",
                vote_choice="APPROVE",
                confidence=0.95,
                rationale="Market agent endorses microwave soil pasteurization: replaces banned methyl-bromide fumigants and cuts pre-plant downtime.",
            )

        # Quantum-Dot Film & Photonic PAR Endorsement
        if any(k in action_type for k in ("quantum_photonics", "quantum_dot_film")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="photonic_energy_roi",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses QD spectrum-shifting glazing: cuts supplemental LED electricity draw and increases fruit brix yield.",
            )

        # Mycelium Network & AMF P-Barter Endorsement
        if any(k in action_type for k in ("mycelium_network", "mycorrhizal_barter")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="phosphate_fertilizer_savings",
                vote_choice="APPROVE",
                confidence=0.95,
                rationale="Market agent endorses mycorrhizal P barter: cuts synthetic phosphate input cost by > 45%.",
            )

        # Electro-Osmotic Desalination Endorsement
        if any(k in action_type for k in ("electro_desalination", "electro_osmosis")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="saline_land_reclamation_roi",
                vote_choice="APPROVE",
                confidence=0.95,
                rationale="Market agent endorses electro-osmotic desalination: reclaims saline plots without costly freshwater flood-leaching.",
            )

        # Piezoelectric Rain & Hail Shield Endorsement
        if any(k in action_type for k in ("piezo_weather", "hail_shield")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="storm_resilience_economics",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses piezo rain & hail shield: avoids catastrophic greenhouse glass replacement and harvests storm backup power.",
            )

        # Passive Radiative Cooling & Dew Condenser Endorsement
        if any(k in action_type for k in ("radiative_cooling", "dew_condenser")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="zero_energy_cooling_roi",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses passive radiative sky cooling: cuts daytime HVAC electricity draw and harvests zero-energy irrigation dew.",
            )

        # Biophoton & PAM PSII Yield Endorsement
        if any(k in action_type for k in ("biophoton_pam", "chlorophyll_pam")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="photosynthetic_yield_protection",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses biophoton & PAM PSII monitoring: prevents photo-oxidative chlorosis yield loss before visible symptoms.",
            )

        # Electrostatic Fog & Corona Ionizer Endorsement
        if any(k in action_type for k in ("electrostatic_fog", "corona_ionizer")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="zero_pump_fog_water_roi",
                vote_choice="APPROVE",
                confidence=0.95,
                rationale="Market agent endorses electrostatic fog harp & ionizer: harvests free highland water and cuts airborne fungicide sprays.",
            )

        # Phage Biocontrol & Quorum Quenching Endorsement
        if any(k in action_type for k in ("phage_biocontrol", "bacteriophage_lytic")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="antibiotic_free_export_roi",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses bacteriophage & quorum-quenching biocontrol: prevents bacterial wilt loss with zero antibiotic residues.",
            )

        # Struvite & Ammonia Stripping Endorsement
        if any(k in action_type for k in ("struvite_recovery", "circular_npk")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="circular_fertilizer_roi",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses struvite & NH3 stripping: converts digestate waste into high-margin slow-release NPK fertilizer.",
            )

        # PCM Thermal Battery & Diurnal Shift Endorsement
        if any(k in action_type for k in ("pcm_thermal", "frost_guard")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="diurnal_hvac_savings_roi",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses PCM thermal battery: cuts daytime cooling and nighttime heating electricity bills without fossil fuel.",
            )

        # In-Pipe Micro-Hydro Endorsement
        if any(k in action_type for k in ("inpipe_hydro", "micro_hydro")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="gravity_hydro_electricity_roi",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses in-pipe micro-hydro turbine: monetizes excess highland elevation head as zero-emission electricity.",
            )

        # Dark-Fermentation Bio-H2 Endorsement
        if any(k in action_type for k in ("bio_hydrogen_ferm", "dark_fermentation")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="waste_bio_h2_revenue",
                vote_choice="APPROVE",
                confidence=0.95,
                rationale="Market agent endorses dark-fermentation bio-H2: converts culled fruit waste into high-value hydrogen fuel.",
            )

        # 3D LiDAR Canopy & LVDT Dendrometer Endorsement
        if any(k in action_type for k in ("canopy_dendrometer", "stem_dendrometer")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="variable_rate_spray_roi",
                vote_choice="APPROVE",
                confidence=0.95,
                rationale="Market agent endorses LiDAR variable-rate spraying & dendrometer scheduling: cuts foliar input cost and boosts fruit sizing.",
            )

        # Capillary Wick Irrigation Endorsement
        if any(k in action_type for k in ("capillary_irrigation", "capillary_wick")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="zero_pump_water_savings_roi",
                vote_choice="APPROVE",
                confidence=0.95,
                rationale="Market agent endorses capillary wick irrigation: eliminates electric pump kWh and maximizes water-use efficiency.",
            )

        # PHA Bio-Mulch & Microplastic-Free Audit Endorsement
        if any(k in action_type for k in ("biomulch_audit", "pha_biomulch")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="plastic_free_esg_premium",
                vote_choice="APPROVE",
                confidence=0.97,
                rationale="Market agent endorses PHA bio-mulch: eliminates LDPE retrieval/disposal cost and unlocks EU plastic-free ESG certification.",
            )

        # Ultrasonic Manifold & Pulse-Flush Endorsement
        if any(k in action_type for k in ("ultrasonic_manifold", "ultrasonic_cleaner")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="drip_maintenance_savings_roi",
                vote_choice="APPROVE",
                confidence=0.95,
                rationale="Market agent endorses 40 kHz ultrasonic biofilm cleaning: eliminates chlorine/acid costs and extends dripper lifespan.",
            )

        # Woodchip Denitrifying Barrier Endorsement
        if any(k in action_type for k in ("denitrifying_barrier", "woodchip_denitrifier")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="watershed_compliance_roi",
                vote_choice="APPROVE",
                confidence=0.95,
                rationale="Market agent endorses woodchip nitrate barrier: avoids EU Nitrates Directive fines and qualifies farm for green water credits.",
            )

        # Solar Desiccant & Botrytis Lockout Endorsement
        if any(k in action_type for k in ("desiccant_humidity", "botrytis_lockout")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="fungicide_free_dehumidification_roi",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses solar desiccant dehumidifier: cuts compressor kWh by 70% and prevents gray-mold berry rot.",
            )

        # NMR + ERT Root Tomography Endorsement
        if any(k in action_type for k in ("nmr_ert_soil", "nmr_soil_moisture")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="precision_water_fertilizer_roi",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses NMR+ERT geophysical irrigation: cuts water and fertilizer leaching waste by > 35%.",
            )

        # 1.7 MHz Fogponics Endorsement
        if any(k in action_type for k in ("fogponics_mist", "fogponics_transducer")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="ultra_low_water_vertical_roi",
                vote_choice="APPROVE",
                confidence=0.96,
                rationale="Market agent endorses 1.7 MHz fogponics: slashes water & nutrient costs by 95% with rapid root growth.",
            )

        # Enhanced Rock Weathering (ERW) Carbon Credit Endorsement
        if any(k in action_type for k in ("basalt_erw", "rock_weathering")):
            return DebateVote(
                agent_id=self.agent_id,
                topic="durable_cdr_carbon_credits",
                vote_choice="APPROVE",
                confidence=0.97,
                rationale="Market agent endorses basalt ERW: generates 10,000-year durable bicarbonate CDR credits and cuts agricultural liming costs.",
            )

        return DebateVote(
            agent_id=self.agent_id,
            topic="farm_operation",
            vote_choice="APPROVE",
            confidence=0.85,
            rationale="Proposed action aligns with farm economic viability and energy budget constraints."
        )

    def evaluate_subsurface_fertigation_roi(
        self,
        water_saved_m3: float,
        fertilizer_saved_kg: float,
        pumping_hours_avoided: float = 2.0,
    ) -> dict[str, Any]:
        """Calculates financial savings of subsurface drip fertigation versus surface flooding/sprinkling."""
        # Water cost: 15,000 VND / m3
        water_val_vnd = water_saved_m3 * 15000.0
        # Average soluble NPK compound fertilizer: 28,000 VND / kg
        fert_val_vnd = fertilizer_saved_kg * 28000.0
        # Electricity saved: 3.5 kW pump * hours * normal rate (2,100 VND/kWh)
        elec_val_vnd = pumping_hours_avoided * 3.5 * self.TARIFF_RATES["normal"]

        total_savings_vnd = water_val_vnd + fert_val_vnd + elec_val_vnd
        return {
            "water_saved_m3": round(water_saved_m3, 2),
            "water_savings_vnd": round(water_val_vnd, 0),
            "fertilizer_saved_kg": round(fertilizer_saved_kg, 2),
            "fertilizer_savings_vnd": round(fert_val_vnd, 0),
            "electricity_savings_vnd": round(elec_val_vnd, 0),
            "total_daily_savings_vnd": round(total_savings_vnd, 0),
            "is_cost_effective": total_savings_vnd > 0,
        }

    def evaluate_circular_biogas_savings(
        self,
        elec_kwh: float,
        heat_kwh: float,
        solid_compost_kg: float,
        scrubbed_co2_kg: float,
    ) -> dict[str, Any]:
        """Calculates total multi-revenue monetization of biogas CHP & digestate circular loops."""
        # 1. Displaced electricity @ normal grid tariff (2,100 VND/kWh)
        elec_value = elec_kwh * self.TARIFF_RATES["normal"]
        # 2. Avoided LPG greenhouse heating @ 18,000 VND / kg LPG (~12.8 kWh/kg)
        heat_value = (heat_kwh / 12.8) * 18000.0
        # 3. Organic bio-compost @ 3,500 VND / kg
        compost_value = solid_compost_kg * 3500.0
        # 4. Photosynthetic CO2 procurement avoided @ 6,000 VND / kg
        co2_value = scrubbed_co2_kg * 6000.0

        total_value = elec_value + heat_value + compost_value + co2_value

        return {
            "electricity_value_vnd": round(elec_value, 0),
            "heating_fuel_saved_vnd": round(heat_value, 0),
            "compost_organic_value_vnd": round(compost_value, 0),
            "scrubbed_co2_value_vnd": round(co2_value, 0),
            "total_circular_revenue_vnd": round(total_value, 0),
            "is_profitable": total_value > 0,
        }

    def evaluate_drone_swarm_scouting_roi(
        self,
        total_area_ha: float,
        swarm_size: int = 2,
    ) -> dict[str, Any]:
        """Calculates commercial ROI of autonomous multi-drone scouting versus manual agronomist foot patrol."""
        # Manual scouting: 150,000 VND / ha labor cost
        manual_cost = total_area_ha * 150000.0

        # Drone fleet electrical recharge: ~0.35 kWh total @ normal EVN tariff (~2,100 VND/kWh)
        charging_cost = swarm_size * 0.35 * self.TARIFF_RATES["normal"]

        labor_savings = max(0.0, manual_cost - charging_cost)

        # Early canopy disease/chlorosis mitigation surplus (protects ~3% yield on 35M VND/ha baseline)
        yield_protection_surplus = total_area_ha * 35000000.0 * 0.03

        net_benefit = labor_savings + yield_protection_surplus
        roi_multiplier = net_benefit / max(1.0, charging_cost)

        return {
            "total_area_ha": total_area_ha,
            "swarm_size": swarm_size,
            "manual_scouting_cost_vnd": round(manual_cost, 0),
            "drone_charging_cost_vnd": round(charging_cost, 0),
            "net_labor_savings_vnd": round(labor_savings, 0),
            "yield_protection_surplus_vnd": round(yield_protection_surplus, 0),
            "total_net_economic_benefit_vnd": round(net_benefit, 0),
            "roi_multiplier": round(roi_multiplier, 1),
            "is_highly_profitable": net_benefit > 0,
        }

    def evaluate_carbon_credit_monetization(
        self,
        net_vcu_tonnes: float,
        price_usd_per_vcu: float = 25.0,
    ) -> dict[str, Any]:
        """Calculates revenue and registry issuance margins from Verra VM0042 Verified Carbon Units."""
        gross_usd = net_vcu_tonnes * price_usd_per_vcu
        # Verra registry issuance levy: $0.20 per issued VCU
        registry_fee_usd = net_vcu_tonnes * 0.20
        net_revenue_usd = max(0.0, gross_usd - registry_fee_usd)

        vnd_rate = 25400.0
        net_revenue_vnd = net_revenue_usd * vnd_rate

        return {
            "net_vcu_tonnes": round(net_vcu_tonnes, 2),
            "price_usd_per_vcu": price_usd_per_vcu,
            "gross_revenue_usd": round(gross_usd, 2),
            "registry_fee_usd": round(registry_fee_usd, 2),
            "net_revenue_usd": round(net_revenue_usd, 2),
            "net_revenue_vnd": round(net_revenue_vnd, 0),
            "is_lucrative": net_revenue_vnd > 0,
        }

    def evaluate_eudr_export_roi(
        self,
        final_escrow_payout_vnd: float,
        bonus_vnd: float,
    ) -> dict[str, Any]:
        """Summarizes EU export escrow settlement and EUDR premium."""
        return {
            "final_escrow_payout_vnd": round(final_escrow_payout_vnd, 0),
            "grade_aaa_bonus_vnd": round(bonus_vnd, 0),
            "is_profitable": final_escrow_payout_vnd > 0 and bonus_vnd >= 0,
        }

    def evaluate_plasma_agri_roi(
        self,
        germination_boost_pct: float = 16.2,
        pathogen_log_reduction: float = 3.5,
    ) -> dict[str, Any]:
        """Calculates fungicide & seed-loss savings from PAW + CAP priming."""
        fungicide_saved_vnd = max(0.0, pathogen_log_reduction) * 1_200_000.0
        seed_vigor_gain_vnd = max(0.0, germination_boost_pct) * 280_000.0
        total_savings_vnd = round(fungicide_saved_vnd + seed_vigor_gain_vnd, 0)
        return {
            "fungicide_saved_vnd": round(fungicide_saved_vnd, 0),
            "seed_vigor_gain_vnd": round(seed_vigor_gain_vnd, 0),
            "total_plasma_savings_vnd": total_savings_vnd,
            "is_profitable": total_savings_vnd > 0,
        }

    def evaluate_mhd_irrigation_roi(
        self,
        clog_reduction_pct: float = 82.9,
        water_uptake_gain_pct: float = 11.5,
    ) -> dict[str, Any]:
        """Calculates emitter replacement savings and yield boost from MHD irrigation."""
        acid_flush_saved_vnd = max(0.0, clog_reduction_pct) * 45_000.0
        uptake_yield_gain_vnd = max(0.0, water_uptake_gain_pct) * 320_000.0
        total_mhd_savings_vnd = round(acid_flush_saved_vnd + uptake_yield_gain_vnd, 0)
        return {
            "acid_flush_saved_vnd": round(acid_flush_saved_vnd, 0),
            "uptake_yield_gain_vnd": round(uptake_yield_gain_vnd, 0),
            "total_mhd_savings_vnd": total_mhd_savings_vnd,
            "is_profitable": total_mhd_savings_vnd > 0,
        }

    def evaluate_laser_terahertz_roi(
        self,
        ablation_efficiency_pct: float = 99.2,
        weeds_ablated_count: int = 1250,
    ) -> dict[str, Any]:
        """Calculates manual labor & herbicide cost avoided via autonomous laser weeding."""
        labor_saved_vnd = weeds_ablated_count * (ablation_efficiency_pct / 100.0) * 4_500.0
        return {
            "weeds_ablated_count": weeds_ablated_count,
            "weeding_labor_saved_vnd": round(labor_saved_vnd, 0),
            "is_profitable": labor_saved_vnd > 0,
        }

    def evaluate_nanobubble_oxy_roi(
        self,
        pythium_suppression_pct: float = 82.0,
        root_respiration_gain_pct: float = 35.0,
    ) -> dict[str, Any]:
        """Calculates avoided root-rot loss and yield boost from O2 nanobubbles."""
        root_rot_saved_vnd = max(0.0, pythium_suppression_pct) * 65_000.0
        yield_gain_vnd = max(0.0, root_respiration_gain_pct) * 140_000.0
        total_vnd = round(root_rot_saved_vnd + yield_gain_vnd, 0)
        return {
            "root_rot_saved_vnd": round(root_rot_saved_vnd, 0),
            "yield_gain_vnd": round(yield_gain_vnd, 0),
            "total_nanobubble_roi_vnd": total_vnd,
            "is_profitable": total_vnd > 0,
        }

    def evaluate_teng_mesh_roi(
        self,
        active_leaf_patches: int = 24,
        mesh_online: bool = True,
    ) -> dict[str, Any]:
        """Calculates annual IoT battery & maintenance savings from TENG nodes."""
        battery_saved_vnd = active_leaf_patches * 185_000.0 if mesh_online else 0.0
        return {
            "active_leaf_patches": active_leaf_patches,
            "annual_battery_saved_vnd": round(battery_saved_vnd, 0),
            "is_profitable": battery_saved_vnd > 0,
        }

    def evaluate_cryo_vault_roi(
        self,
        stored_accessions: int = 48,
        post_thaw_viability_pct: float = 95.3,
    ) -> dict[str, Any]:
        """Quantifies preserved heirloom breeding IP value in LN2 cryo vault."""
        preserved_ip_vnd = stored_accessions * (post_thaw_viability_pct / 100.0) * 1_800_000.0
        return {
            "stored_accessions": stored_accessions,
            "preserved_ip_value_vnd": round(preserved_ip_vnd, 0),
            "is_profitable": preserved_ip_vnd > 0,
        }

    def evaluate_microwave_soil_roi(
        self,
        nematode_kill_pct: float = 99.0,
        weed_seed_inactivation_pct: float = 82.0,
    ) -> dict[str, Any]:
        """Calculates avoided fumigant & nematicide cost from microwave pasteurization."""
        fumigant_saved_vnd = (nematode_kill_pct / 100.0) * 6_500_000.0
        weed_bank_saved_vnd = (weed_seed_inactivation_pct / 100.0) * 2_400_000.0
        total_vnd = round(fumigant_saved_vnd + weed_bank_saved_vnd, 0)
        return {
            "fumigant_saved_vnd": round(fumigant_saved_vnd, 0),
            "weed_bank_saved_vnd": round(weed_bank_saved_vnd, 0),
            "total_microwave_savings_vnd": total_vnd,
            "is_profitable": total_vnd > 0,
        }

    def evaluate_quantum_photonics_roi(
        self,
        led_energy_saved_pct: float = 55.8,
        par_gain_pct: float = 22.5,
    ) -> dict[str, Any]:
        """Calculates LED electricity savings and photosynthetic yield value from QD film."""
        led_kwh_saved_vnd = max(0.0, led_energy_saved_pct) * 75_000.0
        yield_bonus_vnd = max(0.0, par_gain_pct) * 220_000.0
        total_vnd = round(led_kwh_saved_vnd + yield_bonus_vnd, 0)
        return {
            "led_kwh_saved_vnd": round(led_kwh_saved_vnd, 0),
            "yield_bonus_vnd": round(yield_bonus_vnd, 0),
            "total_photonics_roi_vnd": total_vnd,
            "is_profitable": total_vnd > 0,
        }

    def evaluate_mycelium_network_roi(
        self,
        synthetic_p_reduction_pct: float = 51.0,
        network_healthy: bool = True,
    ) -> dict[str, Any]:
        """Calculates synthetic phosphate fertilizer cost avoided via AMF barter."""
        p_saved_vnd = max(0.0, synthetic_p_reduction_pct) * 95_000.0 if network_healthy else 0.0
        return {
            "synthetic_p_reduction_pct": synthetic_p_reduction_pct,
            "phosphate_saved_vnd": round(p_saved_vnd, 0),
            "is_profitable": p_saved_vnd > 0,
        }

    def evaluate_electro_desalination_roi(
        self,
        freshwater_saved_pct: float = 67.2,
        desalination_safe: bool = True,
    ) -> dict[str, Any]:
        """Calculates freshwater & salinity yield-recovery ROI."""
        water_saved_vnd = max(0.0, freshwater_saved_pct) * 58_000.0
        yield_reclaimed_vnd = 4_200_000.0 if desalination_safe else 0.0
        total_vnd = round(water_saved_vnd + yield_reclaimed_vnd, 0)
        return {
            "freshwater_saved_vnd": round(water_saved_vnd, 0),
            "yield_reclaimed_vnd": round(yield_reclaimed_vnd, 0),
            "total_desalination_roi_vnd": total_vnd,
            "is_profitable": total_vnd > 0,
        }

    def evaluate_piezo_weather_roi(
        self,
        harvested_power_w: float = 8.7,
        glazing_intact: bool = True,
    ) -> dict[str, Any]:
        """Calculates storm backup power value and avoided hail glazing loss."""
        storm_kwh_vnd = max(0.0, harvested_power_w) * 120_000.0
        glazing_protected_vnd = 15_000_000.0 if glazing_intact else 0.0
        total_vnd = round(storm_kwh_vnd + glazing_protected_vnd, 0)
        return {
            "storm_power_value_vnd": round(storm_kwh_vnd, 0),
            "glazing_protected_vnd": round(glazing_protected_vnd, 0),
            "total_piezo_weather_roi_vnd": total_vnd,
            "is_profitable": total_vnd > 0,
        }

    def evaluate_radiative_cooling_roi(
        self,
        net_cooling_power_w_m2: float = 74.0,
        total_harvested_liters: float = 90.0,
    ) -> dict[str, Any]:
        """Calculates HVAC electricity savings and pure dew water value."""
        hvac_saved_vnd = max(0.0, net_cooling_power_w_m2) * 82_000.0
        dew_water_vnd = max(0.0, total_harvested_liters) * 15_000.0
        total_vnd = round(hvac_saved_vnd + dew_water_vnd, 0)
        return {
            "hvac_saved_vnd": round(hvac_saved_vnd, 0),
            "dew_water_vnd": round(dew_water_vnd, 0),
            "total_radiative_roi_vnd": total_vnd,
            "is_profitable": total_vnd > 0,
        }

    def evaluate_biophoton_pam_roi(
        self,
        fv_fm_ratio: float = 0.811,
        chloroplast_safe: bool = True,
    ) -> dict[str, Any]:
        """Calculates avoided photo-oxidative yield loss via early UPE+PAM intervention."""
        yield_protected_vnd = round(fv_fm_ratio * 11_500_000.0, 0) if chloroplast_safe else 0.0
        return {
            "fv_fm_ratio": fv_fm_ratio,
            "yield_protected_vnd": yield_protected_vnd,
            "is_profitable": yield_protected_vnd > 0,
        }

    def evaluate_electrostatic_fog_roi(
        self,
        harvested_water_l_m2_day: float = 90.8,
        spore_clearance_pct: float = 70.4,
    ) -> dict[str, Any]:
        """Calculates free fog water value and airborne fungicide savings."""
        fog_water_vnd = max(0.0, harvested_water_l_m2_day) * 45_000.0
        fungicide_saved_vnd = max(0.0, spore_clearance_pct) * 52_000.0
        total_vnd = round(fog_water_vnd + fungicide_saved_vnd, 0)
        return {
            "fog_water_value_vnd": round(fog_water_vnd, 0),
            "fungicide_saved_vnd": round(fungicide_saved_vnd, 0),
            "total_fog_ionizer_roi_vnd": total_vnd,
            "is_profitable": total_vnd > 0,
        }

    def evaluate_phage_biocontrol_roi(
        self,
        wilt_bacteria_reduction_pct: float = 98.5,
        biofilm_disruption_pct: float = 91.2,
    ) -> dict[str, Any]:
        """Calculates avoided bacterial wilt crop loss and antibiotic savings."""
        wilt_saved_vnd = max(0.0, wilt_bacteria_reduction_pct) * 85_000.0
        biofilm_bonus_vnd = max(0.0, biofilm_disruption_pct) * 35_000.0
        total_vnd = round(wilt_saved_vnd + biofilm_bonus_vnd, 0)
        return {
            "wilt_loss_avoided_vnd": round(wilt_saved_vnd, 0),
            "biofilm_bonus_vnd": round(biofilm_bonus_vnd, 0),
            "total_phage_roi_vnd": total_vnd,
            "is_profitable": total_vnd > 0,
        }

    def evaluate_struvite_recovery_roi(
        self,
        mineral_p_replaced_kg_day: float = 1.38,
        mineral_n_replaced_kg_day: float = 18.4,
    ) -> dict[str, Any]:
        """Calculates monthly synthetic NPK fertilizer savings from struvite & NH3."""
        monthly_p_vnd = max(0.0, mineral_p_replaced_kg_day) * 30.0 * 48_000.0
        monthly_n_vnd = max(0.0, mineral_n_replaced_kg_day) * 30.0 * 24_000.0
        total_vnd = round(monthly_p_vnd + monthly_n_vnd, 0)
        return {
            "monthly_p_saved_vnd": round(monthly_p_vnd, 0),
            "monthly_n_saved_vnd": round(monthly_n_vnd, 0),
            "total_struvite_roi_vnd": total_vnd,
            "is_profitable": total_vnd > 0,
        }

    def evaluate_pcm_thermal_roi(
        self,
        grid_electricity_saved_kwh: float = 27.3,
        chilling_injury_prevented: bool = True,
    ) -> dict[str, Any]:
        """Calculates monthly HVAC kWh savings and avoided chilling yield loss."""
        monthly_kwh_vnd = max(0.0, grid_electricity_saved_kwh) * 30.0 * 3_200.0
        frost_avoided_vnd = 5_500_000.0 if chilling_injury_prevented else 0.0
        total_vnd = round(monthly_kwh_vnd + frost_avoided_vnd, 0)
        return {
            "monthly_hvac_saved_vnd": round(monthly_kwh_vnd, 0),
            "frost_avoided_vnd": round(frost_avoided_vnd, 0),
            "total_pcm_roi_vnd": total_vnd,
            "is_profitable": total_vnd > 0,
        }

    def evaluate_inpipe_hydro_roi(
        self,
        daily_energy_kwh: float = 18.0,
        pipe_burst_safe: bool = True,
    ) -> dict[str, Any]:
        """Calculates monthly electricity revenue from in-pipe micro-hydro."""
        monthly_kwh_vnd = max(0.0, daily_energy_kwh) * 30.0 * 3_200.0
        pipe_protected_vnd = 2_500_000.0 if pipe_burst_safe else 0.0
        total_vnd = round(monthly_kwh_vnd + pipe_protected_vnd, 0)
        return {
            "monthly_hydro_revenue_vnd": round(monthly_kwh_vnd, 0),
            "pipe_protected_vnd": round(pipe_protected_vnd, 0),
            "total_inpipe_hydro_roi_vnd": total_vnd,
            "is_profitable": total_vnd > 0,
        }

    def evaluate_bio_hydrogen_ferm_roi(
        self,
        h2_yield_m3_day: float = 7.56,
        methanogens_suppressed: bool = True,
    ) -> dict[str, Any]:
        """Calculates monthly green bio-H2 fuel value from fruit waste fermentation."""
        # 1 Nm3 H2 ~ 0.0899 kg H2; green H2 ~ 150,000 VND/kg -> ~13,500 VND/Nm3
        monthly_h2_vnd = max(0.0, h2_yield_m3_day) * 30.0 * 13_500.0 if methanogens_suppressed else 0.0
        waste_disposal_saved_vnd = 1_800_000.0
        total_vnd = round(monthly_h2_vnd + waste_disposal_saved_vnd, 0)
        return {
            "monthly_h2_value_vnd": round(monthly_h2_vnd, 0),
            "waste_disposal_saved_vnd": waste_disposal_saved_vnd,
            "total_bio_h2_roi_vnd": total_vnd,
            "is_profitable": total_vnd > 0,
        }

    def evaluate_canopy_dendrometer_roi(
        self,
        spray_volume_saved_pct: float = 36.8,
        water_deficit_stress: bool = False,
    ) -> dict[str, Any]:
        """Calculates variable-rate spray savings and stem-turgor yield protection."""
        spray_saved_vnd = max(0.0, spray_volume_saved_pct) * 95_000.0
        turgor_yield_vnd = 3_800_000.0 if not water_deficit_stress else 0.0
        total_vnd = round(spray_saved_vnd + turgor_yield_vnd, 0)
        return {
            "spray_saved_vnd": round(spray_saved_vnd, 0),
            "turgor_yield_vnd": round(turgor_yield_vnd, 0),
            "total_dendrometer_roi_vnd": total_vnd,
            "is_profitable": total_vnd > 0,
        }

    def evaluate_capillary_irrigation_roi(
        self,
        water_use_efficiency_pct: float = 97.0,
        tension_optimal: bool = True,
    ) -> dict[str, Any]:
        """Calculates pumping electricity + water savings from passive capillary wicks."""
        pump_kwh_saved_vnd = 2_400_000.0
        water_saved_vnd = max(0.0, water_use_efficiency_pct - 65.0) * 85_000.0 if tension_optimal else 0.0
        total_vnd = round(pump_kwh_saved_vnd + water_saved_vnd, 0)
        return {
            "pump_kwh_saved_vnd": pump_kwh_saved_vnd,
            "water_saved_vnd": round(water_saved_vnd, 0),
            "total_capillary_roi_vnd": total_vnd,
            "is_profitable": total_vnd > 0,
        }

    def evaluate_biomulch_audit_roi(
        self,
        ldpe_plastic_avoided_kg_yr: float = 1980.0,
        microplastic_free_certified: bool = True,
    ) -> dict[str, Any]:
        """Calculates avoided LDPE plastic disposal cost and organic ESG premium."""
        disposal_saved_vnd = max(0.0, ldpe_plastic_avoided_kg_yr) * 4_200.0
        esg_premium_vnd = 4_800_000.0 if microplastic_free_certified else 0.0
        total_vnd = round(disposal_saved_vnd + esg_premium_vnd, 0)
        return {
            "ldpe_disposal_saved_vnd": round(disposal_saved_vnd, 0),
            "esg_premium_vnd": round(esg_premium_vnd, 0),
            "total_biomulch_roi_vnd": total_vnd,
            "is_profitable": total_vnd > 0,
        }

    def evaluate_ultrasonic_manifold_roi(
        self,
        biofilm_detachment_pct: float = 89.8,
        christiansen_uniformity_pct: float = 97.1,
    ) -> dict[str, Any]:
        """Calculates avoided chlorine/acid chemical flush and dripper replacement savings."""
        chem_saved_vnd = max(0.0, biofilm_detachment_pct) * 38_000.0
        uniformity_yield_vnd = max(0.0, christiansen_uniformity_pct - 80.0) * 180_000.0
        total_vnd = round(chem_saved_vnd + uniformity_yield_vnd, 0)
        return {
            "chem_saved_vnd": round(chem_saved_vnd, 0),
            "uniformity_yield_vnd": round(uniformity_yield_vnd, 0),
            "total_ultrasonic_roi_vnd": total_vnd,
            "is_profitable": total_vnd > 0,
        }

    def evaluate_denitrifying_barrier_roi(
        self,
        nitrate_removal_pct: float = 75.2,
        complete_n2_reduction: bool = True,
    ) -> dict[str, Any]:
        """Calculates avoided environmental runoff penalties and green water credits."""
        penalty_avoided_vnd = max(0.0, nitrate_removal_pct) * 62_000.0
        n2o_credit_vnd = 2_800_000.0 if complete_n2_reduction else 0.0
        total_vnd = round(penalty_avoided_vnd + n2o_credit_vnd, 0)
        return {
            "penalty_avoided_vnd": round(penalty_avoided_vnd, 0),
            "n2o_credit_vnd": round(n2o_credit_vnd, 0),
            "total_denitrifier_roi_vnd": total_vnd,
            "is_profitable": total_vnd > 0,
        }

    def evaluate_desiccant_humidity_roi(
        self,
        compressor_kwh_saved_pct: float = 70.0,
        botrytis_locked_out: bool = True,
    ) -> dict[str, Any]:
        """Calculates compressor kWh savings and avoided Botrytis fruit rot."""
        kwh_saved_vnd = max(0.0, compressor_kwh_saved_pct) * 65_000.0
        rot_avoided_vnd = 6_200_000.0 if botrytis_locked_out else 0.0
        total_vnd = round(kwh_saved_vnd + rot_avoided_vnd, 0)
        return {
            "kwh_saved_vnd": round(kwh_saved_vnd, 0),
            "rot_avoided_vnd": round(rot_avoided_vnd, 0),
            "total_desiccant_roi_vnd": total_vnd,
            "is_profitable": total_vnd > 0,
        }

    def evaluate_nmr_ert_soil_roi(
        self,
        water_saved_vs_timer_pct: float = 37.0,
        prescription_safe: bool = True,
    ) -> dict[str, Any]:
        """Calculates water, pumping, and nutrient-leaching savings from NMR+ERT."""
        water_saved_vnd = max(0.0, water_saved_vs_timer_pct) * 90_000.0
        salinity_yield_vnd = 4_100_000.0 if prescription_safe else 0.0
        total_vnd = round(water_saved_vnd + salinity_yield_vnd, 0)
        return {
            "water_saved_vnd": round(water_saved_vnd, 0),
            "salinity_yield_vnd": round(salinity_yield_vnd, 0),
            "total_nmr_ert_roi_vnd": total_vnd,
            "is_profitable": total_vnd > 0,
        }

    def evaluate_fogponics_mist_roi(
        self,
        water_saved_vs_soil_pct: float = 95.4,
        ion_uptake_efficiency_pct: float = 91.0,
    ) -> dict[str, Any]:
        """Calculates ultra-low water & nutrient savings in closed-loop fogponics."""
        water_saved_vnd = max(0.0, water_saved_vs_soil_pct) * 48_000.0
        nutrient_efficiency_vnd = max(0.0, ion_uptake_efficiency_pct) * 55_000.0
        total_vnd = round(water_saved_vnd + nutrient_efficiency_vnd, 0)
        return {
            "water_saved_vnd": round(water_saved_vnd, 0),
            "nutrient_efficiency_vnd": round(nutrient_efficiency_vnd, 0),
            "total_fogponics_roi_vnd": total_vnd,
            "is_profitable": total_vnd > 0,
        }

    def evaluate_basalt_erw_roi(
        self,
        net_cdr_tco2_ha: float = 0.62,
        silica_released_kg_ha: float = 1863.0,
        heavy_metal_safe: bool = True,
    ) -> dict[str, Any]:
        """Calculates durable ERW CDR credit revenue and silicate fertilizer savings."""
        # Durable ERW CDR ~ $140/tCO2 -> ~3.5M VND/tCO2
        cdr_credit_vnd = max(0.0, net_cdr_tco2_ha) * 3_500_000.0 if heavy_metal_safe else 0.0
        mineral_value_vnd = max(0.0, silica_released_kg_ha) * 2_100.0
        total_vnd = round(cdr_credit_vnd + mineral_value_vnd, 0)
        return {
            "cdr_credit_vnd": round(cdr_credit_vnd, 0),
            "mineral_value_vnd": round(mineral_value_vnd, 0),
            "total_basalt_erw_roi_vnd": total_vnd,
            "is_profitable": total_vnd > 0,
        }

    def evaluate_acoustic_sensing_roi(
        self,
        protected_plants_count: int = 120,
    ) -> dict[str, Any]:
        """Calculates avoided vine replacement & yield loss from early vibro-acoustic detection."""
        saved_vnd = protected_plants_count * 45000.0
        return {
            "protected_plants_count": protected_plants_count,
            "avoided_mortality_value_vnd": round(saved_vnd, 0),
            "is_profitable": saved_vnd > 0,
        }

    def evaluate_sap_flow_irrigation_roi(
        self,
        water_saved_m3_day: float = 4.2,
    ) -> dict[str, Any]:
        """Calculates daily water and pumping savings from plant-based sap-flow control."""
        savings_vnd = water_saved_m3_day * 18500.0
        return {
            "water_saved_m3_day": water_saved_m3_day,
            "net_daily_savings_vnd": round(savings_vnd, 0),
            "is_profitable": savings_vnd > 0,
        }

    def evaluate_wireless_dock_roi(
        self,
        queued_units: int,
        delivered_power_w: float,
    ) -> dict[str, Any]:
        """Calculates labor savings from hands-free inductive fleet charging."""
        manual_swap_saved_vnd = queued_units * 45000.0
        elec_cost_vnd = (delivered_power_w / 1000.0) * 2.0 * self.TARIFF_RATES["off_peak"]
        net_savings = manual_swap_saved_vnd - elec_cost_vnd
        return {
            "queued_units": queued_units,
            "net_daily_dock_savings_vnd": round(net_savings, 0),
            "is_profitable": net_savings > 0,
        }

    def evaluate_vermicompost_roi(
        self,
        vermicast_kg: float,
        worm_biomass_kg: float,
        vermiwash_l: float,
    ) -> dict[str, Any]:
        """Calculates multi-stream value of vermicast, earthworm protein, and vermiwash."""
        total_vnd = (vermicast_kg * 5500.0) + (worm_biomass_kg * 65000.0) + (vermiwash_l * 15000.0)
        return {
            "vermicast_kg": vermicast_kg,
            "total_batch_value_vnd": round(total_vnd, 0),
            "is_profitable": total_vnd > 0,
        }

    def evaluate_smart_glazing_roi(
        self,
        cooling_kwh_saved_day: float,
        water_saved_l_day: float,
    ) -> dict[str, Any]:
        """Calculates daily cooling electricity and water savings from electrochromic glazing."""
        elec_vnd = cooling_kwh_saved_day * self.TARIFF_RATES["peak"]
        water_vnd = (water_saved_l_day / 1000.0) * 15000.0
        total_vnd = elec_vnd + water_vnd
        return {
            "cooling_kwh_saved_day": cooling_kwh_saved_day,
            "total_daily_savings_vnd": round(total_vnd, 0),
            "is_profitable": total_vnd > 0,
        }

    def evaluate_harvest_robot_roi(
        self,
        grade_aaa_kg: float,
    ) -> dict[str, Any]:
        """Calculates daily picking labor savings + Grade AAA pack uplift."""
        manual_labor_saved_vnd = grade_aaa_kg * 12000.0
        robot_charging_vnd = 45000.0
        net_savings = manual_labor_saved_vnd - robot_charging_vnd
        return {
            "grade_aaa_kg": grade_aaa_kg,
            "net_harvest_savings_vnd": round(net_savings, 0),
            "is_profitable": net_savings > 0,
        }

    def evaluate_pyrolysis_biochar_roi(
        self,
        biochar_kg: float,
        syngas_kwh: float,
    ) -> dict[str, Any]:
        """Calculates multi-stream value of EBC biochar + syngas thermal energy."""
        biochar_val_vnd = biochar_kg * 14000.0
        syngas_val_vnd = syngas_kwh * 1200.0
        total_vnd = biochar_val_vnd + syngas_val_vnd
        return {
            "biochar_kg": biochar_kg,
            "total_batch_value_vnd": round(total_vnd, 0),
            "is_profitable": total_vnd > 0,
        }

    def evaluate_supercritical_extraction_roi(
        self,
        purified_active_g: float,
    ) -> dict[str, Any]:
        """Calculates nutraceutical revenue from solvent-free scCO2 botanical extracts."""
        # Nutraceutical-grade polyphenol/essential oil: 18,000 VND / gram
        gross_vnd = purified_active_g * 18000.0
        co2_energy_cost_vnd = 180000.0
        net_margin = gross_vnd - co2_energy_cost_vnd
        return {
            "purified_active_g": purified_active_g,
            "net_nutraceutical_margin_vnd": round(net_margin, 0),
            "is_profitable": net_margin > 0,
        }

    def evaluate_microalgae_pbr_roi(
        self,
        concentrate_liters: float,
        co2_captured_kg_day: float,
    ) -> dict[str, Any]:
        """Calculates daily commercial value of algal bio-stimulant + carbon fixation."""
        biostim_value_vnd = concentrate_liters * 95000.0
        co2_value_vnd = co2_captured_kg_day * 650.0
        total_vnd = biostim_value_vnd + co2_value_vnd
        return {
            "concentrate_liters": concentrate_liters,
            "total_daily_value_vnd": round(total_vnd, 0),
            "is_profitable": total_vnd > 0,
        }

    def evaluate_plant_mfc_roi(
        self,
        num_autonomous_nodes: int = 24,
    ) -> dict[str, Any]:
        """Calculates annual maintenance & battery savings from Plant-MFC powered sensors."""
        annual_savings_vnd = num_autonomous_nodes * 180000.0
        return {
            "num_autonomous_nodes": num_autonomous_nodes,
            "annual_battery_labor_savings_vnd": round(annual_savings_vnd, 0),
            "is_profitable": annual_savings_vnd > 0,
        }

    def evaluate_constructed_wetland_roi(
        self,
        flow_m3_day: float,
        biomass_kg_day: float,
    ) -> dict[str, Any]:
        """Calculates daily savings from wetland water recycling + reed biomass feedstock."""
        water_savings_vnd = flow_m3_day * 15000.0
        biomass_value_vnd = biomass_kg_day * 2500.0
        total_vnd = water_savings_vnd + biomass_value_vnd
        return {
            "flow_m3_day": flow_m3_day,
            "total_daily_savings_vnd": round(total_vnd, 0),
            "is_profitable": total_vnd > 0,
        }

    def evaluate_enose_storage_roi(
        self,
        stored_lot_kg: float,
    ) -> dict[str, Any]:
        """Calculates avoided spoilage claim value from E-Nose + 1-MCP monitoring."""
        protected_value_vnd = stored_lot_kg * 0.08 * 240000.0
        mcp_cost_vnd = stored_lot_kg * 1500.0
        net_savings = protected_value_vnd - mcp_cost_vnd
        return {
            "stored_lot_kg": stored_lot_kg,
            "net_storage_protection_vnd": round(net_savings, 0),
            "is_profitable": net_savings > 0,
        }

    def evaluate_atmospheric_water_roi(
        self,
        total_liters_harvested: float,
    ) -> dict[str, Any]:
        """Calculates economic value of zero-TDS atmospheric water for tissue culture & aeroponics."""
        m3 = total_liters_harvested / 1000.0
        # Distilled/RO-grade equivalent value: 45,000 VND / m3
        water_value_vnd = m3 * 45000.0
        return {
            "total_liters_harvested": round(total_liters_harvested, 1),
            "ultrapure_water_value_vnd": round(water_value_vnd, 0),
            "is_cost_effective": water_value_vnd > 0,
        }

    def evaluate_tissue_culture_roi(
        self,
        shoot_count: int,
        survival_rate_pct: float,
    ) -> dict[str, Any]:
        """Calculates commercial nursery value of virus-free TIB plantlets."""
        viable_plantlets = round(shoot_count * (survival_rate_pct / 100.0))
        gross_value_vnd = viable_plantlets * 8500.0
        media_lab_cost_vnd = shoot_count * 1200.0
        net_margin_vnd = gross_value_vnd - media_lab_cost_vnd
        return {
            "viable_plantlets": viable_plantlets,
            "gross_nursery_value_vnd": round(gross_value_vnd, 0),
            "net_margin_vnd": round(net_margin_vnd, 0),
            "is_profitable": net_margin_vnd > 0,
        }

    def evaluate_green_hydrogen_roi(
        self,
        peak_kwh_displaced: float,
        o2_byproduct_kg: float,
    ) -> dict[str, Any]:
        """Calculates daily arbitrage savings of Green H2 peak-shaving + O2 byproduct."""
        peak_savings_vnd = peak_kwh_displaced * self.TARIFF_RATES["peak"]
        o2_value_vnd = o2_byproduct_kg * 12000.0
        total_value = peak_savings_vnd + o2_value_vnd
        return {
            "peak_kwh_displaced": peak_kwh_displaced,
            "o2_byproduct_kg": o2_byproduct_kg,
            "total_daily_value_vnd": round(total_value, 0),
            "is_profitable": total_value > 0,
        }

    def evaluate_geothermal_heating_roi(
        self,
        compressor_power_w: float,
        resistive_heater_power_w: float,
        heating_hours_night: float = 8.0,
    ) -> dict[str, Any]:
        """Calculates nocturnal electricity savings of GSHP vs resistive electric heating."""
        gshp_kwh = (compressor_power_w / 1000.0) * heating_hours_night
        res_kwh = (resistive_heater_power_w / 1000.0) * heating_hours_night
        savings_vnd = (res_kwh - gshp_kwh) * self.TARIFF_RATES["off_peak"]
        return {
            "gshp_kwh_night": round(gshp_kwh, 2),
            "resistive_kwh_night": round(res_kwh, 2),
            "net_nightly_savings_vnd": round(savings_vnd, 0),
            "is_profitable": savings_vnd > 0,
        }

    def evaluate_hydrocooling_vrp_roi(
        self,
        cargo_kg: float,
        chiller_kwh: float,
        reefer_kwh: float,
    ) -> dict[str, Any]:
        """Calculates export margin uplift from rapid hydrocooling and reefer VRP."""
        energy_cost_vnd = (chiller_kwh + reefer_kwh) * self.TARIFF_RATES["normal"]
        spoilage_avoided_vnd = cargo_kg * 0.12 * 240000.0
        net_uplift_vnd = spoilage_avoided_vnd - energy_cost_vnd
        return {
            "cargo_kg": cargo_kg,
            "cooling_energy_cost_vnd": round(energy_cost_vnd, 0),
            "spoilage_avoided_value_vnd": round(spoilage_avoided_vnd, 0),
            "net_logistics_uplift_vnd": round(net_uplift_vnd, 0),
            "is_profitable": net_uplift_vnd > 0,
        }

    def evaluate_hyperspectral_early_detection_roi(
        self,
        farm_area_ha: float,
        protected_yield_pct: float = 9.0,
    ) -> dict[str, Any]:
        """Calculates yield-protection value of pre-symptomatic hyperspectral + SIF scouting."""
        baseline_crop_value_vnd = farm_area_ha * 45000000.0
        protected_value_vnd = baseline_crop_value_vnd * (protected_yield_pct / 100.0)
        sensor_amortization_vnd = farm_area_ha * 120000.0
        net_benefit = protected_value_vnd - sensor_amortization_vnd
        return {
            "farm_area_ha": farm_area_ha,
            "protected_value_vnd": round(protected_value_vnd, 0),
            "sensor_amortization_vnd": round(sensor_amortization_vnd, 0),
            "net_benefit_vnd": round(net_benefit, 0),
            "is_profitable": net_benefit > 0,
        }

    def evaluate_ozone_sanitation_roi(
        self,
        water_volume_m3_day: float,
        generator_power_w: float,
    ) -> dict[str, Any]:
        """Calculates daily savings of aqueous ozone vs chemical fungicide drenches."""
        elec_kwh = (generator_power_w / 1000.0) * 6.0
        elec_cost_vnd = elec_kwh * self.TARIFF_RATES["normal"]
        avoided_fungicide_vnd = water_volume_m3_day * 32000.0
        net_savings_vnd = avoided_fungicide_vnd - elec_cost_vnd
        return {
            "water_volume_m3_day": water_volume_m3_day,
            "ozone_electricity_cost_vnd": round(elec_cost_vnd, 0),
            "avoided_fungicide_cost_vnd": round(avoided_fungicide_vnd, 0),
            "net_daily_savings_vnd": round(net_savings_vnd, 0),
            "is_profitable": net_savings_vnd > 0,
        }

    def evaluate_aeroponics_led_roi(
        self,
        canopy_area_m2: float,
        energy_kwh_per_m2_day: float,
        water_saved_m3_day: float = 1.2,
    ) -> dict[str, Any]:
        """Calculates daily economic ROI of vertical aeroponics & off-peak LED DLI lighting."""
        led_cost_vnd = canopy_area_m2 * energy_kwh_per_m2_day * self.TARIFF_RATES["off_peak"]
        water_savings_vnd = water_saved_m3_day * 15000.0
        vertical_yield_premium_vnd = canopy_area_m2 * 18500.0
        net_daily_profit = vertical_yield_premium_vnd + water_savings_vnd - led_cost_vnd
        return {
            "canopy_area_m2": canopy_area_m2,
            "led_off_peak_cost_vnd": round(led_cost_vnd, 0),
            "water_savings_vnd": round(water_savings_vnd, 0),
            "vertical_yield_premium_vnd": round(vertical_yield_premium_vnd, 0),
            "net_daily_profit_vnd": round(net_daily_profit, 0),
            "is_profitable": net_daily_profit > 0,
        }

    def evaluate_pheromone_mating_disruption_roi(
        self,
        farm_area_ha: float,
        dispensers_per_ha: int,
    ) -> dict[str, Any]:
        """Calculates ROI of pheromone mating disruption vs chemical pesticide sprays."""
        dispenser_cost_vnd = farm_area_ha * dispensers_per_ha * 12000.0
        avoided_chemical_spray_vnd = farm_area_ha * 850000.0
        export_mrl_premium_vnd = farm_area_ha * 2400000.0
        net_benefit = (avoided_chemical_spray_vnd + export_mrl_premium_vnd) - dispenser_cost_vnd
        return {
            "farm_area_ha": farm_area_ha,
            "dispensers_per_ha": dispensers_per_ha,
            "dispenser_cost_vnd": round(dispenser_cost_vnd, 0),
            "avoided_spray_cost_vnd": round(avoided_chemical_spray_vnd, 0),
            "export_mrl_premium_vnd": round(export_mrl_premium_vnd, 0),
            "net_economic_benefit_vnd": round(net_benefit, 0),
            "is_profitable": net_benefit > 0,
        }

    def evaluate_solar_drying_economic_margin(
        self,
        fresh_mass_kg: float,
        fresh_price_vnd_kg: float = 75000.0,
        dried_price_vnd_kg: float = 680000.0,
        yield_ratio: float = 0.13,
    ) -> dict[str, Any]:
        """Calculates value-add economic margin of converting perishable fresh crop to dried product."""
        raw_opportunity_cost = fresh_mass_kg * fresh_price_vnd_kg
        dried_output_kg = fresh_mass_kg * yield_ratio
        gross_dried_revenue = dried_output_kg * dried_price_vnd_kg

        # Packaging + vacuum sealing: 3,500 VND per 250g pack
        num_packs = (dried_output_kg * 1000.0) / 250.0
        packaging_cost = num_packs * 3500.0

        net_margin_vnd = gross_dried_revenue - packaging_cost - raw_opportunity_cost

        return {
            "fresh_input_kg": fresh_mass_kg,
            "dried_output_kg": round(dried_output_kg, 2),
            "raw_opportunity_cost_vnd": round(raw_opportunity_cost, 0),
            "gross_dried_revenue_vnd": round(gross_dried_revenue, 0),
            "packaging_cost_vnd": round(packaging_cost, 0),
            "net_margin_uplift_vnd": round(net_margin_vnd, 0),
            "is_profitable": net_margin_vnd > 0,
        }

    def evaluate_map_export_premium(
        self,
        batch_mass_kg: float,
        quality_grade: str = "GRADE_AAA_PREMIUM",
        package_unit_grams: float = 500.0,
    ) -> dict[str, Any]:
        """Calculates commercial return on Modified Atmosphere Packaging (MAP) export berries."""
        # Export price: 240,000 VND / kg for AAA, vs 75,000 VND / kg for degraded Grade B
        unit_price = 240000.0 if "AAA" in quality_grade else (160000.0 if "AA" in quality_grade else 75000.0)
        gross_revenue = batch_mass_kg * unit_price

        # Packaging film + micro-perforated tray: 1,800 VND per 500g punnet
        num_packages = (batch_mass_kg * 1000.0) / max(1.0, package_unit_grams)
        packaging_cost = num_packages * 1800.0

        net_margin = gross_revenue - packaging_cost
        premium_vs_domestic = net_margin - (batch_mass_kg * 75000.0)

        return {
            "batch_mass_kg": batch_mass_kg,
            "quality_grade": quality_grade,
            "gross_revenue_vnd": round(gross_revenue, 0),
            "packaging_cost_vnd": round(packaging_cost, 0),
            "net_revenue_vnd": round(net_margin, 0),
            "export_premium_margin_vnd": round(premium_vs_domestic, 0),
            "is_export_viable": "GRADE_B" not in quality_grade and premium_vs_domestic > 0,
        }
