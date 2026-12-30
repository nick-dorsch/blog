"""Figures for "Resgo: Portfolio Simulation".

Run with `just figures resgo_portfolio`. Each save() call writes one file into
figures/, which index.md references by name.

NOTE: ported from the original Quarto code chunks but not yet run in this
layout: it needs the private `resgo` and `ldstats` packages. The files
currently in figures/ were rendered from the old site's frozen output.
"""

from blogplots import save, save_table


from datetime import datetime
import altair as alt

from ldstats import LogitNormal, LogNormal
from resgo.model import (
    DecisionRule,
    EconomicModel,
    FieldDevelopmentModel,
    FlatPriceModel,
    FlatRoyaltyModel,
    FlatTaxModel,
    Oil,
    OilTypeCurve,
    Portfolio,
    Prospect,
    ProspectNode,
    Reservoir,
    RiskDependency,
    RiskDependencyProfile,
    RiskProfile,
    VolumetricModel,
    Zone,
)
from resgo.plotting import PortfolioReporter, ProspectReporter

from blogplots import theme

PLOTTING_BACKEND = "altair"

CHAINS = 8
DRAWS = 100
SEED = 42

alt.data_transformers.disable_max_rows()
theme.apply_lex_altair_theme()

# Set up shared zone information

zone_corr_matrix = [
    [1.0, 0.20, -0.10],
    [0.20, 1.0, -0.30],
    [-0.10, -0.30, 1.0],
]

zones = {
    "Archer": Zone(
        name="Archer",
        net_m=LogNormal.elicit(8.0, 18.0),
        porosity=LogitNormal.elicit(0.16, 0.24),
        water_saturation=LogitNormal.elicit(0.28, 0.42),
        corr_matrix=zone_corr_matrix,
    ),
    "Boulder": Zone(
        name="Boulder",
        net_m=LogNormal.elicit(12.0, 28.0),
        porosity=LogitNormal.elicit(0.14, 0.22),
        water_saturation=LogitNormal.elicit(0.30, 0.46),
        corr_matrix=zone_corr_matrix,
    ),
    "Canyon": Zone(
        name="Canyon",
        net_m=LogNormal.elicit(6.0, 14.0),
        porosity=LogitNormal.elicit(0.18, 0.27),
        water_saturation=LogitNormal.elicit(0.24, 0.38),
        corr_matrix=zone_corr_matrix,
    ),
    "Drift": Zone(
        name="Drift",
        net_m=LogNormal.elicit(20.0, 45.0),
        porosity=LogitNormal.elicit(0.10, 0.18),
        water_saturation=LogitNormal.elicit(0.34, 0.52),
        corr_matrix=zone_corr_matrix,
    ),
}

# Set up risk profiles

risk_profiles = {
    "Archer": RiskProfile.from_probs(
        p_reservoir=0.92,
        p_seal=0.95,
        p_closure=0.96,
        p_charge=0.40,
    ),
    "Boulder": RiskProfile.from_probs(
        p_reservoir=0.88,
        p_seal=0.93,
        p_closure=0.97,
        p_charge=0.40,
    ),
    "Canyon": RiskProfile.from_probs(
        p_reservoir=0.94,
        p_seal=0.90,
        p_closure=0.95,
        p_charge=0.40,
    ),
    "Drift": RiskProfile.from_probs(
        p_reservoir=0.86,
        p_seal=0.92,
        p_closure=0.94,
        p_charge=0.40,
    ),
}

buffet_area_km2 = (2.0, 10.0)

buffet_reservoirs = [
    Reservoir(
        area_km2=LogNormal.elicit(*buffet_area_km2),
        zone=zones["Archer"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=risk_profiles["Archer"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*buffet_area_km2),
        zone=zones["Boulder"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=risk_profiles["Boulder"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*buffet_area_km2),
        zone=zones["Canyon"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=risk_profiles["Canyon"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*buffet_area_km2),
        zone=zones["Drift"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=risk_profiles["Drift"],
    ),
]

buffet = Prospect(
    name="Buffet",
    volumetric_model=VolumetricModel(
        reservoirs=buffet_reservoirs,
        dependency=0.5,
    ),
    field_development_model=FieldDevelopmentModel.simple_development(
        num_producers=10,
        reservoir_names=None,
        start_date=datetime(2026, 1, 1),
        month_offset=12,
        drill_to_online_months=12,
        max_oil_rate_stbpd=35_000,
        producer_capex_USD=55e6,
        years=30,
    ),
    economic_model=EconomicModel.from_values(
        price_model=FlatPriceModel(oil_price_USD_stb=75.0, gas_price_USD_mmbtu=4.0),
        royalty_model=FlatRoyaltyModel(royalty_rate=0.10),
        tax_model=FlatTaxModel(tax_rate=0.30),
        infrastructure_capex_USD=150e6,
        annual_opex_USD=12e6,
        producer_abandonment_cost_USD=2e6,
        dry_hole_cost_USD=40e6,
    ),
)

buffet_simpack = buffet.simulate(
    risked=True,
    levered=False,
    chains=CHAINS,
    draws=DRAWS,
    seed=SEED,
)

buffet_reporter = ProspectReporter(prospect=buffet, simpack=buffet_simpack)

save(buffet_reporter.plotter.volumetric_ecdf(backend=PLOTTING_BACKEND), "buffet-complementary-ecdf-of-stoiip")

save_table(buffet_reporter.tabler.volumetrics(), "buffet-volumetrics-total")

save_table(buffet_reporter.tabler.volumetrics(group_by="reservoir"), "buffet-volumetrics-by-reservoir")

save(buffet_reporter.plotter.cash_flow(figsize=(650, 250), backend=PLOTTING_BACKEND), "buffet-cash-flow-forecast")

save_table(buffet_reporter.tabler.risked_npv(), "buffet-economics")

cove_area_km2 = (3.0, 6.0)

cove_reservoirs = [
    Reservoir(
        area_km2=LogNormal.elicit(*cove_area_km2),
        zone=zones["Archer"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=risk_profiles["Archer"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*cove_area_km2),
        zone=zones["Boulder"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=risk_profiles["Boulder"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*cove_area_km2),
        zone=zones["Canyon"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=risk_profiles["Canyon"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*cove_area_km2),
        zone=zones["Drift"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=risk_profiles["Drift"],
    ),
]

cove = Prospect(
    name="Cove",
    volumetric_model=VolumetricModel(
        reservoirs=cove_reservoirs,
        dependency=0.5,
    ),
    field_development_model=FieldDevelopmentModel.simple_development(
        num_producers=1,
        reservoir_names=None,
        start_date=datetime(2027, 1, 1),
        month_offset=12,
        drill_to_online_months=12,
        max_oil_rate_stbpd=8_000,
        producer_capex_USD=35e6,
        years=30,
    ),
    economic_model=EconomicModel.from_values(
        price_model=FlatPriceModel(oil_price_USD_stb=75.0, gas_price_USD_mmbtu=4.0),
        royalty_model=FlatRoyaltyModel(royalty_rate=0.10),
        tax_model=FlatTaxModel(tax_rate=0.30),
        infrastructure_capex_USD=30e6,
        annual_opex_USD=3e6,
        producer_abandonment_cost_USD=1e6,
        dry_hole_cost_USD=20e6,
    ),
)

cove_simpack = cove.simulate(
    risked=True,
    levered=False,
    chains=CHAINS,
    draws=DRAWS,
    seed=SEED,
)

cove_reporter = ProspectReporter(prospect=cove, simpack=cove_simpack)

save(cove_reporter.plotter.volumetric_ecdf(backend=PLOTTING_BACKEND), "cove-complementary-ecdf-of-stoiip")

save_table(cove_reporter.tabler.volumetrics(), "cove-volumetrics-total")

save_table(cove_reporter.tabler.volumetrics(group_by="reservoir"), "cove-volumetrics-by-reservoir")

save(cove_reporter.plotter.cash_flow(figsize=(650, 250), backend=PLOTTING_BACKEND), "cove-cash-flow-forecast")

save_table(cove_reporter.tabler.risked_npv(), "cove-economics")

ledge_area_km2 = (1.0, 2.0)

ledge_reservoirs = [
    Reservoir(
        area_km2=LogNormal.elicit(*ledge_area_km2),
        zone=zones["Archer"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=risk_profiles["Archer"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*ledge_area_km2),
        zone=zones["Boulder"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=risk_profiles["Boulder"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*ledge_area_km2),
        zone=zones["Canyon"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=risk_profiles["Canyon"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*ledge_area_km2),
        zone=zones["Drift"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=risk_profiles["Drift"],
    ),
]

ledge = Prospect(
    name="Ledge",
    volumetric_model=VolumetricModel(
        reservoirs=ledge_reservoirs,
        dependency=0.5,
    ),
    field_development_model=FieldDevelopmentModel.simple_development(
        num_producers=1,
        reservoir_names=None,
        start_date=datetime(2027, 1, 1),
        month_offset=12,
        drill_to_online_months=12,
        max_oil_rate_stbpd=10_000,
        producer_capex_USD=45e6,
        years=30,
    ),
    economic_model=EconomicModel.from_values(
        price_model=FlatPriceModel(oil_price_USD_stb=75.0, gas_price_USD_mmbtu=4.0),
        royalty_model=FlatRoyaltyModel(royalty_rate=0.10),
        tax_model=FlatTaxModel(tax_rate=0.30),
        infrastructure_capex_USD=60e6,
        annual_opex_USD=5e6,
        producer_abandonment_cost_USD=1e6,
        dry_hole_cost_USD=25e6,
    ),
)

ledge_simpack = ledge.simulate(
    risked=True,
    levered=False,
    chains=CHAINS,
    draws=DRAWS,
    seed=SEED,
)

ledge_reporter = ProspectReporter(prospect=ledge, simpack=ledge_simpack)

save(ledge_reporter.plotter.volumetric_ecdf(backend=PLOTTING_BACKEND), "ledge-complementary-ecdf-of-stoiip")

save_table(ledge_reporter.tabler.volumetrics(), "ledge-volumetrics-total")

save_table(ledge_reporter.tabler.volumetrics(group_by="reservoir"), "ledge-volumetrics-by-reservoir")

save(ledge_reporter.plotter.cash_flow(figsize=(650, 250), backend=PLOTTING_BACKEND), "ledge-cash-flow-forecast")

save_table(ledge_reporter.tabler.risked_npv(), "ledge-economics")

## Set up harsher risk profiles

harsh_risk_profiles = {
    "Archer": RiskProfile.from_probs(
        p_reservoir=0.92,
        p_seal=0.95,
        p_closure=0.96,
        p_charge=0.10,
    ),
    "Boulder": RiskProfile.from_probs(
        p_reservoir=0.88,
        p_seal=0.93,
        p_closure=0.97,
        p_charge=0.10,
    ),
    "Canyon": RiskProfile.from_probs(
        p_reservoir=0.94,
        p_seal=0.90,
        p_closure=0.95,
        p_charge=0.10,
    ),
    "Drift": RiskProfile.from_probs(
        p_reservoir=0.86,
        p_seal=0.92,
        p_closure=0.94,
        p_charge=0.10,
    ),
}

bridge_area_km2 = (1.5, 3.5)

bridge_reservoirs = [
    Reservoir(
        area_km2=LogNormal.elicit(*bridge_area_km2),
        zone=zones["Archer"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=harsh_risk_profiles["Archer"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*bridge_area_km2),
        zone=zones["Boulder"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=harsh_risk_profiles["Boulder"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*bridge_area_km2),
        zone=zones["Canyon"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=harsh_risk_profiles["Canyon"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*bridge_area_km2),
        zone=zones["Drift"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=harsh_risk_profiles["Drift"],
    ),
]

bridge = Prospect(
    name="Bridge",
    volumetric_model=VolumetricModel(
        reservoirs=bridge_reservoirs,
        dependency=0.5,
    ),
    field_development_model=FieldDevelopmentModel.simple_development(
        num_producers=1,
        reservoir_names=None,
        start_date=datetime(2028, 1, 1),
        month_offset=12,
        drill_to_online_months=12,
        max_oil_rate_stbpd=6_000,
        producer_capex_USD=60e6,
        years=30,
    ),
    economic_model=EconomicModel.from_values(
        price_model=FlatPriceModel(oil_price_USD_stb=75.0, gas_price_USD_mmbtu=4.0),
        royalty_model=FlatRoyaltyModel(royalty_rate=0.10),
        tax_model=FlatTaxModel(tax_rate=0.30),
        infrastructure_capex_USD=80e6,
        annual_opex_USD=5e6,
        producer_abandonment_cost_USD=1e6,
        dry_hole_cost_USD=35e6,
    ),
)

bridge_simpack = bridge.simulate(
    risked=True,
    levered=False,
    chains=CHAINS,
    draws=DRAWS,
    seed=SEED,
)

bridge_reporter = ProspectReporter(prospect=bridge, simpack=bridge_simpack)

save(bridge_reporter.plotter.volumetric_ecdf(backend=PLOTTING_BACKEND), "bridge-complementary-ecdf-of-stoiip")

save_table(bridge_reporter.tabler.volumetrics(), "bridge-volumetrics-total")

save_table(bridge_reporter.tabler.volumetrics(group_by="reservoir"), "bridge-volumetrics-by-reservoir")

save(bridge_reporter.plotter.cash_flow(figsize=(650, 250), backend=PLOTTING_BACKEND), "bridge-cash-flow-forecast")

save_table(bridge_reporter.tabler.risked_npv(), "bridge-economics")

bonanza_area_km2 = (75.0, 120.0)

bonanza_reservoirs = [
    Reservoir(
        area_km2=LogNormal.elicit(*bonanza_area_km2),
        zone=zones["Archer"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=harsh_risk_profiles["Archer"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*bonanza_area_km2),
        zone=zones["Boulder"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=harsh_risk_profiles["Boulder"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*bonanza_area_km2),
        zone=zones["Canyon"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=harsh_risk_profiles["Canyon"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*bonanza_area_km2),
        zone=zones["Drift"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=harsh_risk_profiles["Drift"],
    ),
]

bonanza = Prospect(
    name="Bonanza",
    volumetric_model=VolumetricModel(
        reservoirs=bonanza_reservoirs,
        dependency=0.5,
    ),
    field_development_model=FieldDevelopmentModel.simple_development(
        num_producers=10,
        reservoir_names=None,
        start_date=datetime(2029, 1, 1),
        month_offset=12,
        drill_to_online_months=12,
        max_oil_rate_stbpd=90_000,
        producer_capex_USD=70e6,
        years=30,
    ),
    economic_model=EconomicModel.from_values(
        price_model=FlatPriceModel(oil_price_USD_stb=75.0, gas_price_USD_mmbtu=4.0),
        royalty_model=FlatRoyaltyModel(royalty_rate=0.10),
        tax_model=FlatTaxModel(tax_rate=0.30),
        infrastructure_capex_USD=500e6,
        annual_opex_USD=35e6,
        producer_abandonment_cost_USD=2e6,
        dry_hole_cost_USD=60e6,
    ),
)

bonanza_simpack = bonanza.simulate(
    risked=True,
    levered=False,
    chains=CHAINS,
    draws=DRAWS,
    seed=SEED,
)

bonanza_reporter = ProspectReporter(prospect=bonanza, simpack=bonanza_simpack)

save(bonanza_reporter.plotter.volumetric_ecdf(backend=PLOTTING_BACKEND), "bonanza-complementary-ecdf-of-stoiip")

save_table(bonanza_reporter.tabler.volumetrics(), "bonanza-volumetrics-total")

save_table(bonanza_reporter.tabler.volumetrics(group_by="reservoir"), "bonanza-volumetrics-by-reservoir")

save(bonanza_reporter.plotter.cash_flow(figsize=(650, 250), backend=PLOTTING_BACKEND), "bonanza-cash-flow-forecast")

save_table(bonanza_reporter.tabler.risked_npv(), "bonanza-economics")

crest_area_km2 = (12.0, 22.0)

crest_reservoirs = [
    Reservoir(
        area_km2=LogNormal.elicit(*crest_area_km2),
        zone=zones["Archer"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=harsh_risk_profiles["Archer"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*crest_area_km2),
        zone=zones["Boulder"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=harsh_risk_profiles["Boulder"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*crest_area_km2),
        zone=zones["Canyon"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=harsh_risk_profiles["Canyon"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*crest_area_km2),
        zone=zones["Drift"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=harsh_risk_profiles["Drift"],
    ),
]

crest = Prospect(
    name="Crest",
    volumetric_model=VolumetricModel(
        reservoirs=crest_reservoirs,
        dependency=0.5,
    ),
    field_development_model=FieldDevelopmentModel.simple_development(
        num_producers=3,
        reservoir_names=None,
        start_date=datetime(2030, 1, 1),
        month_offset=12,
        drill_to_online_months=12,
        max_oil_rate_stbpd=25_000,
        producer_capex_USD=60e6,
        years=30,
    ),
    economic_model=EconomicModel.from_values(
        price_model=FlatPriceModel(oil_price_USD_stb=75.0, gas_price_USD_mmbtu=4.0),
        royalty_model=FlatRoyaltyModel(royalty_rate=0.10),
        tax_model=FlatTaxModel(tax_rate=0.30),
        infrastructure_capex_USD=120e6,
        annual_opex_USD=10e6,
        producer_abandonment_cost_USD=2e6,
        dry_hole_cost_USD=35e6,
    ),
)

crest_simpack = crest.simulate(
    risked=True,
    levered=False,
    chains=CHAINS,
    draws=DRAWS,
    seed=SEED,
)

crest_reporter = ProspectReporter(prospect=crest, simpack=crest_simpack)

save(crest_reporter.plotter.volumetric_ecdf(backend=PLOTTING_BACKEND), "crest-complementary-ecdf-of-stoiip")

save_table(crest_reporter.tabler.volumetrics(), "crest-volumetrics-total")

save_table(crest_reporter.tabler.volumetrics(group_by="reservoir"), "crest-volumetrics-by-reservoir")

save(crest_reporter.plotter.cash_flow(figsize=(650, 250), backend=PLOTTING_BACKEND), "crest-cash-flow-forecast")

save_table(crest_reporter.tabler.risked_npv(), "crest-economics")

saddle_area_km2 = (10.0, 18.0)

saddle_reservoirs = [
    Reservoir(
        area_km2=LogNormal.elicit(*saddle_area_km2),
        zone=zones["Archer"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=harsh_risk_profiles["Archer"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*saddle_area_km2),
        zone=zones["Boulder"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=harsh_risk_profiles["Boulder"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*saddle_area_km2),
        zone=zones["Canyon"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=harsh_risk_profiles["Canyon"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*saddle_area_km2),
        zone=zones["Drift"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=harsh_risk_profiles["Drift"],
    ),
]

saddle = Prospect(
    name="Saddle",
    volumetric_model=VolumetricModel(
        reservoirs=saddle_reservoirs,
        dependency=0.5,
    ),
    field_development_model=FieldDevelopmentModel.simple_development(
        num_producers=3,
        reservoir_names=None,
        start_date=datetime(2031, 1, 1),
        month_offset=12,
        drill_to_online_months=12,
        max_oil_rate_stbpd=22_000,
        producer_capex_USD=60e6,
        years=30,
    ),
    economic_model=EconomicModel.from_values(
        price_model=FlatPriceModel(oil_price_USD_stb=75.0, gas_price_USD_mmbtu=4.0),
        royalty_model=FlatRoyaltyModel(royalty_rate=0.10),
        tax_model=FlatTaxModel(tax_rate=0.30),
        infrastructure_capex_USD=110e6,
        annual_opex_USD=9e6,
        producer_abandonment_cost_USD=2e6,
        dry_hole_cost_USD=35e6,
    ),
)

saddle_simpack = saddle.simulate(
    risked=True,
    levered=False,
    chains=CHAINS,
    draws=DRAWS,
    seed=SEED,
)

saddle_reporter = ProspectReporter(prospect=saddle, simpack=saddle_simpack)

save(saddle_reporter.plotter.volumetric_ecdf(backend=PLOTTING_BACKEND), "saddle-complementary-ecdf-of-stoiip")

save_table(saddle_reporter.tabler.volumetrics(), "saddle-volumetrics-total")

save_table(saddle_reporter.tabler.volumetrics(group_by="reservoir"), "saddle-volumetrics-by-reservoir")

save(saddle_reporter.plotter.cash_flow(figsize=(650, 250), backend=PLOTTING_BACKEND), "saddle-cash-flow-forecast")

save_table(saddle_reporter.tabler.risked_npv(), "saddle-economics")

spur_area_km2 = (14.0, 24.0)

spur_reservoirs = [
    Reservoir(
        area_km2=LogNormal.elicit(*spur_area_km2),
        zone=zones["Archer"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=harsh_risk_profiles["Archer"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*spur_area_km2),
        zone=zones["Boulder"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=harsh_risk_profiles["Boulder"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*spur_area_km2),
        zone=zones["Canyon"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=harsh_risk_profiles["Canyon"],
    ),
    Reservoir(
        area_km2=LogNormal.elicit(*spur_area_km2),
        zone=zones["Drift"],
        oil=Oil.default(),
        oil_type_curve=OilTypeCurve.default(),
        risk_profile=harsh_risk_profiles["Drift"],
    ),
]

spur = Prospect(
    name="Spur",
    volumetric_model=VolumetricModel(
        reservoirs=spur_reservoirs,
        dependency=0.5,
    ),
    field_development_model=FieldDevelopmentModel.simple_development(
        num_producers=3,
        reservoir_names=None,
        start_date=datetime(2032, 1, 1),
        month_offset=12,
        drill_to_online_months=12,
        max_oil_rate_stbpd=28_000,
        producer_capex_USD=60e6,
        years=30,
    ),
    economic_model=EconomicModel.from_values(
        price_model=FlatPriceModel(oil_price_USD_stb=75.0, gas_price_USD_mmbtu=4.0),
        royalty_model=FlatRoyaltyModel(royalty_rate=0.10),
        tax_model=FlatTaxModel(tax_rate=0.30),
        infrastructure_capex_USD=130e6,
        annual_opex_USD=11e6,
        producer_abandonment_cost_USD=2e6,
        dry_hole_cost_USD=35e6,
    ),
)

spur_simpack = spur.simulate(
    risked=True,
    levered=False,
    chains=CHAINS,
    draws=DRAWS,
    seed=SEED,
)

spur_reporter = ProspectReporter(prospect=spur, simpack=spur_simpack)

save(spur_reporter.plotter.volumetric_ecdf(backend=PLOTTING_BACKEND), "spur-complementary-ecdf-of-stoiip")

save_table(spur_reporter.tabler.volumetrics(), "spur-volumetrics-total")

save_table(spur_reporter.tabler.volumetrics(group_by="reservoir"), "spur-volumetrics-by-reservoir")

save(spur_reporter.plotter.cash_flow(figsize=(650, 250), backend=PLOTTING_BACKEND), "spur-cash-flow-forecast")

save_table(spur_reporter.tabler.risked_npv(), "spur-economics")

CHARGE_DEPENDENCY_BITS = 3.0
DECISION_RULE = DecisionRule.mean_nominal_risked_npv(threshold=0.0)


def charge_dependency_profile(bits: float = CHARGE_DEPENDENCY_BITS):
    return RiskDependencyProfile(
        dependencies=[
            RiskDependency(
                child_reservoir=reservoir_name,
                child_risk_factor="p_charge",
                parent_reservoir=reservoir_name,
                parent_risk_factor="p_charge",
                positive_evidence_bits=bits,
                negative_evidence_bits=bits,
            )
            for reservoir_name in zones
        ]
    )


buffet_node = ProspectNode(prospect=buffet, decision_rule=DECISION_RULE)
cove_node = ProspectNode(prospect=cove, decision_rule=DECISION_RULE)
ledge_node = ProspectNode(prospect=ledge, decision_rule=DECISION_RULE)
bridge_node = ProspectNode(prospect=bridge, decision_rule=DECISION_RULE)
bonanza_node = ProspectNode(prospect=bonanza, decision_rule=DECISION_RULE)
crest_node = ProspectNode(prospect=crest, decision_rule=DECISION_RULE)
saddle_node = ProspectNode(prospect=saddle, decision_rule=DECISION_RULE)
spur_node = ProspectNode(prospect=spur, decision_rule=DECISION_RULE)

buffet_node.add_child(cove_node, risk_dependency_profile=charge_dependency_profile())
buffet_node.add_child(ledge_node, risk_dependency_profile=charge_dependency_profile())
buffet_node.add_child(bridge_node, risk_dependency_profile=charge_dependency_profile())

bridge_node.add_child(bonanza_node, risk_dependency_profile=charge_dependency_profile())

bonanza_node.add_child(crest_node, risk_dependency_profile=charge_dependency_profile())
bonanza_node.add_child(saddle_node, risk_dependency_profile=charge_dependency_profile())
bonanza_node.add_child(spur_node, risk_dependency_profile=charge_dependency_profile())

portfolio = Portfolio(
    name="Demo Portfolio",
    root_nodes=[buffet_node],
    economic_start_date=datetime(2026, 1, 1),
    price_model=FlatPriceModel(oil_price_USD_stb=75.0, gas_price_USD_mmbtu=4.0),
)

portfolio_simpack = portfolio.simulate(
    risked=True,
    levered=False,
    chains=CHAINS,
    draws=DRAWS,
    seed=SEED,
)

portfolio_reporter = PortfolioReporter(simpack=portfolio_simpack)

save(portfolio_reporter.plotter.cash_flow(
    symlog_constant=5,
    backend=PLOTTING_BACKEND,
    figsize=(650, 300),
), "demo-portfolio-cash-flow-forecast")

save(portfolio_reporter.plotter.mean_stacked_cash_flow( 
    symlog_constant=5,
    backend=PLOTTING_BACKEND,
    figsize=(650, 300),
), "demo-portfolio-mean-stacked-nominal-discounted-cash-flow")

save_table(portfolio_reporter.tabler.decision()[["Decision"]], "decision-summary")

save_table(portfolio_reporter.tabler.risked_npv(), "portfolio-risked-npv-total")

save_table(portfolio_reporter.tabler.risked_npv(group_by="prospect"), "portfolio-risked-npv-by-prospect-standalone")

save_table(portfolio_reporter.tabler.full_cycle_risked_npv(), "portfolio-risked-npv-by-prospect-full-cycle")

save_table(portfolio_reporter.tabler.full_cycle_value_components(), "portfolio-risked-npv-strategic-value-summary")

save(portfolio_reporter.plotter.unrisked_value_ridge( 
    backend=PLOTTING_BACKEND,
    figsize=(650, 500),
), "demo-portfolio-unrisked-value-upside-by-prospect")
