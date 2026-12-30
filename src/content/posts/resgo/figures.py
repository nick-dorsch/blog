"""Figures for "Resgo".

Run with `just figures resgo`. Each save() call writes one file into
figures/, which index.md references by name.

NOTE: ported from the original Quarto code chunks but not yet run in this
layout: it needs the private `resgo` and `ldstats` packages. The files
currently in figures/ were rendered from the old site's frozen output.
"""

from blogplots import save, save_table


PLOTTING_BACKEND = "altair"
SEED = 43

CHAINS = 6
DRAWS = 200
N_RESERVOIRS = 10
N_PRODUCERS = 25

import altair as alt
from blogplots import theme

alt.data_transformers.disable_max_rows()
theme.apply_lex_altair_theme()

from datetime import datetime
from resgo.model import (
    Prospect, 
    VolumetricModel, 
    FieldDevelopmentModel, 
    EconomicModel,
    FlatPriceModel,
    FlatRoyaltyModel,
    ProgressiveTaxModel,
    LeverageModel
)
from resgo.plotting import ProspectReporter

prospect = Prospect.default(
    name="Demo Prospect",
    num_reservoirs=N_RESERVOIRS,
    num_producers=N_PRODUCERS,
    dependency=0.4,
    years=30,
)

prospect.volumetric_model = VolumetricModel.default(
    num_reservoirs=N_RESERVOIRS,
    dependency=0.4,
)

prospect.field_development_model = FieldDevelopmentModel.simple_development(
    num_producers=N_PRODUCERS,
    start_date=datetime(2027, 1, 1),
    month_offset=12,
    drill_to_online_months=9,
    max_oil_rate_stbpd=20_000,
    max_gas_rate_mscfpd=60_000,
    gas_development=False,
    producer_capex_USD=80e6,
    years=30,
)

prospect.economic_model = EconomicModel.from_values(
    price_model=FlatPriceModel(oil_price_USD_stb=70.0, gas_price_USD_mmbtu=3.5),
    royalty_model=FlatRoyaltyModel(royalty_rate=0.12),
    tax_model=ProgressiveTaxModel(tax_tiers={0: 0.15, 10e6: 0.25, 15e6: 0.4}),
    leverage_model=LeverageModel(debt_to_equity_ratio=1.0, interest_rate=0.06, loan_term_years=15),
    infrastructure_capex_USD=350e6,
    annual_nominal_discount_rate=0.10,
    annual_inflation_rate=0.025,
    annual_opex_USD=2e6,
    producer_abandonment_cost_USD=0.5e6,
)

simpack = prospect.simulate(
    risked=True, 
    levered=True, 
    chains=CHAINS, 
    draws=DRAWS,
    seed=SEED
)
reporter = ProspectReporter(prospect, simpack)

fig = reporter.plotter.forest(
    "Net (m)", 
    backend=PLOTTING_BACKEND
)
save(fig, "net-m-by-reservoir")

fig = reporter.plotter.forest(
    "Porosity", 
    backend=PLOTTING_BACKEND
)
save(fig, "porosity-by-reservoir")

fig = reporter.plotter.forest(
    "Water Saturation", 
    backend=PLOTTING_BACKEND
)
save(fig, "water-saturation-by-reservoir")

fig = reporter.plotter.forest(
    "STOIIP (stb)", 
    backend=PLOTTING_BACKEND
)
save(fig, "stoiip-stb-by-reservoir")

fig = reporter.plotter.volumetric_ecdf(
    figsize=(650, 250),
    backend=PLOTTING_BACKEND
)
save(fig, "complementary-ecdf-of-stoiip")

fig = reporter.plotter.combined_production(
    figsize=(650, 250),
    backend=PLOTTING_BACKEND
)
save(fig, "demo-prospect-production-forecast")

fig = reporter.plotter.combined_cash_flow(
    monthly_y_scale="linear",
    figsize=(650, 250),
    backend=PLOTTING_BACKEND
)
save(fig, "demo-prospect-cash-flow-forecast")

save_table(reporter.tabler.volumetrics(), "volumetrics")

save_table(reporter.tabler.oil_eur(group_by=None), "oil-eur")

save_table(reporter.tabler.oil_eur(group_by="reservoir"), "oil-eur-by-reservoir")

save_table(reporter.tabler.risked_npv(), "nominal-npv")

from resgo.engine.economic_metrics import nominal_risked_npv_USD
import numpy as np
import pandas as pd

npv = nominal_risked_npv_USD(simpack)
npv_usd = npv.to_numpy().ravel()
npv_df = pd.DataFrame({"npv_usd_mm": npv_usd / 1e6})

histogram = (
    alt.Chart(npv_df)
    .mark_bar(color="#FACC15", opacity=0.85)
    .encode(
        x=alt.X(
            "npv_usd_mm:Q",
            bin=alt.Bin(maxbins=100),
            title="Nominal discounted NPV ($USD MM)",
        ),
        y=alt.Y("count():Q", axis=None),
        tooltip=[alt.Tooltip("count():Q", title="Count")],
    )
    .properties(
        width=650,
        height=250,
        title="Project NPV Distribution",
    )
)

break_even = (
    alt.Chart(pd.DataFrame({"npv_usd_mm": [0]}))
    .mark_rule(color="red", strokeDash=[6, 4], strokeWidth=2)
    .encode(x="npv_usd_mm:Q")
)

fig = alt.layer(histogram, break_even)
save(fig, "project-npv-distribution")

BANKRUPTCY_THRESHOLD_USD = 300e6
LOSS_FLOOR_USD = -5e9

def loss_adjusted_npv_USD(
    npv_usd,
    bankruptcy_threshold_usd=BANKRUPTCY_THRESHOLD_USD,
    floor_usd=LOSS_FLOOR_USD,
):
    npv_usd = np.asarray(npv_usd)
    threshold = bankruptcy_threshold_usd

    with np.errstate(divide="ignore", invalid="ignore"):
        adjusted = np.where(
            npv_usd >= 0,
            npv_usd,
            (threshold * npv_usd) / (threshold + npv_usd),
        )

    adjusted = np.where(npv_usd <= -threshold, floor_usd, adjusted)
    return np.maximum(adjusted, floor_usd)

x_usd = np.linspace(-0.9999 * BANKRUPTCY_THRESHOLD_USD, 1.5e9, 1_000)
loss_function_df = pd.DataFrame(
    {
        "npv_usd_mm": x_usd / 1e6,
        "loss_adjusted_npv_usd_mm": loss_adjusted_npv_USD(x_usd) / 1e6,
    }
)
loss_function_plot_df = loss_function_df[
    loss_function_df["loss_adjusted_npv_usd_mm"] > LOSS_FLOOR_USD / 1e6
]

loss_function = (
    alt.Chart(loss_function_plot_df)
    .mark_line(color="#FACC15", strokeWidth=3)
    .encode(
        x=alt.X("npv_usd_mm:Q", title="Nominal discounted NPV ($USD MM)"),
        y=alt.Y(
            "loss_adjusted_npv_usd_mm:Q",
            title="Loss-adjusted NPV ($USD MM)",
        ),
        tooltip=[
            alt.Tooltip("npv_usd_mm:Q", title="NPV ($MM)", format=",.0f"),
            alt.Tooltip(
                "loss_adjusted_npv_usd_mm:Q",
                title="Loss-adjusted NPV ($MM)",
                format=",.0f",
            ),
        ],
    )
    .properties(
        width=650,
        height=250,
        title="Company Loss Function",
    )
)

bankruptcy_threshold = (
    alt.Chart(pd.DataFrame({"npv_usd_mm": [-BANKRUPTCY_THRESHOLD_USD / 1e6]}))
    .mark_rule(color="red", strokeDash=[6, 4], strokeWidth=2)
    .encode(x="npv_usd_mm:Q")
)

fig = alt.layer(loss_function, bankruptcy_threshold)
save(fig, "company-loss-function")

loss_df = pd.DataFrame(
    {"loss_adjusted_npv_usd_mm": loss_adjusted_npv_USD(npv_usd) / 1e6}
)

loss_histogram = (
    alt.Chart(loss_df)
    .mark_bar(color="#FACC15", opacity=0.85)
    .encode(
        x=alt.X(
            "loss_adjusted_npv_usd_mm:Q",
            bin=alt.Bin(maxbins=100),
            title="Loss-adjusted NPV ($USD MM)",
        ),
        y=alt.Y("count():Q", axis=None),
        tooltip=[alt.Tooltip("count():Q", title="Count")],
    )
    .properties(
        width=650,
        height=250,
        title="Simulated Loss-Adjusted NPV Distribution",
    )
)

break_even_loss = (
    alt.Chart(pd.DataFrame({"loss_adjusted_npv_usd_mm": [0]}))
    .mark_rule(color="red", strokeDash=[6, 4], strokeWidth=2)
    .encode(x="loss_adjusted_npv_usd_mm:Q")
)

fig = alt.layer(loss_histogram, break_even_loss)
save(fig, "simulated-loss-adjusted-npv-distribution")
