"""Figures for "Bayes in Business and Engineering".

Run with `just figures bayes_in_business`. Each save() call writes one file into
figures/, which index.md references by name.
"""

from blogplots import save, save_table


import altair as alt
import numpy as np
import pandas as pd
from scipy.stats import beta as beta_dist
from blogplots.theme import apply_lex_altair_theme

apply_lex_altair_theme()
alt.data_transformers.disable_max_rows()

n_steps = 50
fixed_beta = 10
p_grid = np.linspace(0.001, 0.999, 300)

rows = []
for step in range(n_steps + 1):
    alpha = 2 + step
    beta = fixed_beta
    density = beta_dist.pdf(p_grid, alpha, beta)

    rows.extend(
        {
            "p": p,
            "density": d,
            "step": step,
        }
        for p, d in zip(p_grid, density)
    )

beta_updates = pd.DataFrame(rows)
final_update = beta_updates[beta_updates["step"] == n_steps]

lines = alt.Chart(beta_updates[beta_updates["step"] < n_steps]).mark_line(
    color="#ddb06d",
    strokeWidth=1.0,
).encode(
    x=alt.X("p:Q", axis=None, scale=alt.Scale(domain=[0, 1])),
    y=alt.Y("density:Q", axis=None),
    detail="step:N",
    opacity=alt.Opacity(
        "step:Q",
        scale=alt.Scale(domain=[0, n_steps], range=[0.05, 0.95]),
        legend=None,
    ),
)

final_line = alt.Chart(final_update).mark_line(
    color="#ddb06d",
    strokeWidth=3.0,
).encode(
    x=alt.X("p:Q", axis=None, scale=alt.Scale(domain=[0, 1])),
    y=alt.Y("density:Q", axis=None),
)

save((lines + final_line).properties(
    width=650,
    height=250,
).configure_view(
    stroke=None,
), "belief-updating")

import altair as alt
import numpy as np
import pandas as pd
from blogplots.theme import apply_lex_altair_theme

apply_lex_altair_theme()

rng = np.random.default_rng(42)
n = 5_000

career_years = rng.normal(55, 10, n)
doubling_years = rng.normal(17, 3, n)

proportion_alive = 1 - (1 / 2) ** (career_years / doubling_years)
results = pd.DataFrame({"proportion_alive": proportion_alive})

mean_result = results["proportion_alive"].mean()
low, high = results["proportion_alive"].quantile([0.05, 0.95])
print(f"Mean result: {mean_result:.3f}; 90% interval: {low:.3f}–{high:.3f}")

hist = (
    alt.Chart(results)
    .mark_bar()
    .encode(
        x=alt.X(
            "proportion_alive:Q",
            bin=alt.Bin(maxbins=80),
            title="Proportion of all scientists alive today",
            axis=alt.Axis(grid=False),
        ),
        y=alt.Y(
            "count():Q",
            axis=alt.Axis(labels=False, ticks=False, title=None, grid=False),
        ),
        tooltip=["count()"],
    )
    .properties(width=650)
)

mean_rule = (
    alt.Chart(pd.DataFrame({"x": [mean_result]}))
    .mark_rule(color="red")
    .encode(x="x:Q")
)

save(hist + mean_rule, "back-of-the-envelope")

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n_wells = 25

# Synthetic offset-well data: porosity, Sw, and net-to-gross as fractions.
offset_wells = pd.DataFrame(
    {
        "well": [f"W-{i:02d}" for i in range(1, n_wells + 1)],
        "porosity": np.clip(rng.normal(0.21, 0.025, n_wells), 0.12, 0.32),
        "sw": np.clip(rng.normal(0.33, 0.04, n_wells), 0.15, 0.60),
        "net_to_gross": np.clip(rng.normal(0.42, 0.07, n_wells), 0.15, 0.80),
    }
)

save_table(offset_wells.head(), "offset-wells")

import pymc as pm

with pm.Model() as volumetrics_model:
    # Field-level reservoir property means learned from offset wells.
    phi_mu = pm.Beta("phi_mu", alpha=2, beta=8)      # prior mean = 0.20
    sw_mu = pm.Beta("sw_mu", alpha=3, beta=7)        # prior mean = 0.30
    ntg_mu = pm.Beta("ntg_mu", alpha=4, beta=6)      # prior mean = 0.40

    # Offset-well likelihoods.
    pm.Normal(
        "porosity_obs",
        mu=phi_mu,
        sigma=0.025,
        observed=offset_wells["porosity"].to_numpy(),
    )
    pm.Normal(
        "sw_obs",
        mu=sw_mu,
        sigma=0.04,
        observed=offset_wells["sw"].to_numpy(),
    )
    pm.Normal(
        "net_to_gross_obs",
        mu=ntg_mu,
        sigma=0.07,
        observed=offset_wells["net_to_gross"].to_numpy(),
    )

    # Prior-only quantities: no direct data yet.
    bo = pm.LogNormal("bo", mu=np.log(1.25), sigma=0.05)          # reservoir bbl / STB
    grv = pm.LogNormal("grv_acft", mu=np.log(18_000), sigma=0.1) # gross rock volume, acre-ft

    # Stock tank oil initially in place. 7,758 converts acre-ft of pore volume to barrels.
    stoiip_stb = pm.Deterministic(
        "stoiip_stb",
        7_758 * grv * ntg_mu * phi_mu * (1 - sw_mu) / bo,
    )
    stoiip_mmbbl = pm.Deterministic("stoiip_mmbbl", stoiip_stb / 1_000_000)

    prior = pm.sample_prior_predictive(
        draws=8000,
        var_names=["stoiip_mmbbl"],
        random_seed=42,
    )

    trace = pm.sample(
        draws=2_000,
        tune=1_000,
        chains=4,
        target_accept=0.9,
        random_seed=42,
    )

save(pm.model_to_graphviz(volumetrics_model), "volumetrics-model")

import altair as alt

prior_stoiip = prior.prior["stoiip_mmbbl"].values.ravel()
posterior_stoiip = trace.posterior["stoiip_mmbbl"].values.ravel()

# Use common bins so the prior and posterior histograms are directly comparable.
upper = np.quantile(np.concatenate([prior_stoiip, posterior_stoiip]), 0.995)
bins = np.linspace(0, upper, 60)


def make_histogram(samples, label):
    density, edges = np.histogram(samples, bins=bins, density=True)
    return pd.DataFrame(
        {
            "stoiip_mmbbl": edges[:-1],
            "density": density,
            "distribution": label,
        }
    )


prior_hist = make_histogram(prior_stoiip, "Prior")
posterior_hist = make_histogram(posterior_stoiip, "Posterior")

color = alt.Color(
    "distribution:N",
    scale=alt.Scale(domain=["Prior", "Posterior"], range=["#5b6770", "#ddb06d"]),
    legend=alt.Legend(
        title=None,
        orient="none",
        legendX=520,
        legendY=10,
        direction="vertical",
    ),
)

posterior_area = (
    alt.Chart(posterior_hist)
    .mark_area(
        interpolate="step-after",
        opacity=0.45,
        line={"strokeWidth": 2},
    )
    .encode(
        x=alt.X(
            "stoiip_mmbbl:Q",
            title="STOIIP, MMSTB",
            axis=alt.Axis(grid=False),
        ),
        y=alt.Y(
            "density:Q",
            title=None,
            axis=alt.Axis(labels=False, ticks=False, grid=False),
        ),
        color=color,
    )
)

prior_line = (
    alt.Chart(prior_hist)
    .mark_line(
        interpolate="step-after",
        strokeWidth=2,
    )
    .encode(
        x="stoiip_mmbbl:Q",
        y="density:Q",
        color=color,
    )
)

save((posterior_area + prior_line).properties(width=650, height=320), "volumetrics-prior-posterior")

rng = np.random.default_rng(42)

gwc_depth_mss = -1500.0
gas_column_height_m = 100.0
contact_pressure_mpa = 20.0
water_gradient_mpa_per_m = 0.0102
gas_gradient_mpa_per_m = 0.0022
gas_pressure_error_mpa = 0.005
water_pressure_error_mpa = 0.1

# Subsea depth is negative down. The gas column extends from -1400 to -1500 mSS,
# and the water points are sparse below the contact.
gas_depth_mss = np.linspace(
    gwc_depth_mss + gas_column_height_m,
    gwc_depth_mss + 50,
    5,
)
water_depth_mss = np.array([-1380, -1520, -1530, -1585, -1630])

# Pressure increases downwards. Since depth is negative down, the vertical distance
# below the contact is gwc_depth_mss - depth_mss.
gas_pressure_mpa = (
    contact_pressure_mpa
    + gas_gradient_mpa_per_m * (gwc_depth_mss - gas_depth_mss)
    + rng.normal(0, gas_pressure_error_mpa, gas_depth_mss.size)
)
water_pressure_mpa = (
    contact_pressure_mpa
    + water_gradient_mpa_per_m * (gwc_depth_mss - water_depth_mss)
    + rng.normal(0, water_pressure_error_mpa, water_depth_mss.size)
)

rft_data = pd.concat(
    [
        pd.DataFrame(
            {
                "fluid": "Gas",
                "depth_mss": gas_depth_mss,
                "pressure_mpa": gas_pressure_mpa,
            }
        ),
        pd.DataFrame(
            {
                "fluid": "Water",
                "depth_mss": water_depth_mss,
                "pressure_mpa": water_pressure_mpa,
            }
        ),
    ],
    ignore_index=True,
)

rft_points = (
    alt.Chart(rft_data)
    .mark_circle(size=80, opacity=0.85)
    .encode(
        x=alt.X(
            "pressure_mpa:Q",
            title="Pressure, MPa",
            scale=alt.Scale(zero=False),
            axis=alt.Axis(grid=False),
        ),
        y=alt.Y(
            "depth_mss:Q",
            title="Depth, mSS",
            scale=alt.Scale(zero=False),
            axis=alt.Axis(grid=False),
        ),
        color=alt.Color(
            "fluid:N",
            scale=alt.Scale(
                domain=["Water", "Gas"],
                range=["#9bd3e6", "#f4a6a6"],
            ),
            legend=alt.Legend(title=None),
        ),
        tooltip=["fluid", "depth_mss", "pressure_mpa"],
    )
    .properties(width=650, height=360)
)

save(rft_points, "rft-pressures")

water_data = rft_data[rft_data["fluid"] == "Water"]
gas_data = rft_data[rft_data["fluid"] == "Gas"]

# Centering depth around the expected contact keeps the intercept priors intuitive:
# they represent pressure near the contact depth.
depth_ref_mss = -1500.0
water_depth_centered = water_data["depth_mss"].to_numpy() - depth_ref_mss
gas_depth_centered = gas_data["depth_mss"].to_numpy() - depth_ref_mss

with pm.Model() as contact_model:
    water_intercept = pm.Normal("water_intercept", mu=20.0, sigma=1.0)
    gas_intercept = pm.Normal("gas_intercept", mu=20.0, sigma=1.0)

    water_slope = pm.Normal("water_slope", mu=-0.010, sigma=0.002)
    gas_slope = pm.Normal("gas_slope", mu=-0.002, sigma=0.001)

    water_sigma = pm.HalfNormal("water_sigma", sigma=0.15)
    gas_sigma = pm.HalfNormal("gas_sigma", sigma=0.15)

    water_pressure_mu = pm.Deterministic(
        "water_pressure_mu",
        water_intercept + water_slope * water_depth_centered,
    )
    gas_pressure_mu = pm.Deterministic(
        "gas_pressure_mu",
        gas_intercept + gas_slope * gas_depth_centered,
    )

    pm.Normal(
        "water_pressure_obs",
        mu=water_pressure_mu,
        sigma=water_sigma,
        observed=water_data["pressure_mpa"].to_numpy(),
    )
    pm.Normal(
        "gas_pressure_obs",
        mu=gas_pressure_mu,
        sigma=gas_sigma,
        observed=gas_data["pressure_mpa"].to_numpy(),
    )

    contact_depth_mss = pm.Deterministic(
        "contact_depth_mss",
        depth_ref_mss + (gas_intercept - water_intercept) / (water_slope - gas_slope),
    )

    contact_trace = pm.sample(
        draws=2_000,
        tune=1_000,
        chains=4,
        target_accept=0.9,
        random_seed=42,
    )

save(pm.model_to_graphviz(contact_model), "contact-model")

def posterior_gradient_interval(trace, fluid, depth_grid_mss):
    intercept = trace.posterior[f"{fluid}_intercept"].values.ravel()
    slope = trace.posterior[f"{fluid}_slope"].values.ravel()
    depth_centered = depth_grid_mss - depth_ref_mss

    pressure = intercept[:, None] + slope[:, None] * depth_centered[None, :]
    pressure_low, pressure_mid, pressure_high = np.quantile(
        pressure,
        [0.025, 0.5, 0.975],
        axis=0,
    )

    return pd.DataFrame(
        {
            "fluid": fluid.title(),
            "depth_mss": depth_grid_mss,
            "pressure_low": pressure_low,
            "pressure_mid": pressure_mid,
            "pressure_high": pressure_high,
        }
    )


depth_grid = np.linspace(
    water_data["depth_mss"].min() - 10,
    water_data["depth_mss"].max(),
    100,
)

gradient_intervals = pd.concat(
    [
        posterior_gradient_interval(contact_trace, "water", depth_grid),
        posterior_gradient_interval(contact_trace, "gas", depth_grid),
    ],
    ignore_index=True,
)

fluid_color = alt.Color(
    "fluid:N",
    scale=alt.Scale(
        domain=["Water", "Gas"],
        range=["#9bd3e6", "#f4a6a6"],
    ),
    legend=alt.Legend(title=None),
)

interval_band = (
    alt.Chart(gradient_intervals)
    .mark_area(opacity=0.25)
    .encode(
        x=alt.X(
            "pressure_low:Q",
            title="Pressure, MPa",
            scale=alt.Scale(zero=False),
            axis=alt.Axis(grid=False),
        ),
        x2="pressure_high:Q",
        y=alt.Y(
            "depth_mss:Q",
            title="Depth, mSS",
            scale=alt.Scale(zero=False),
            axis=alt.Axis(grid=False),
        ),
        color=fluid_color,
    )
)

median_gradient = (
    alt.Chart(gradient_intervals)
    .mark_line(strokeWidth=2)
    .encode(
        x="pressure_mid:Q",
        y="depth_mss:Q",
        color=fluid_color,
    )
)

rft_points = (
    alt.Chart(rft_data)
    .mark_circle(size=80, opacity=0.85)
    .encode(
        x=alt.X(
            "pressure_mpa:Q",
            title="Pressure, MPa",
            scale=alt.Scale(zero=False),
            axis=alt.Axis(grid=False),
        ),
        y=alt.Y(
            "depth_mss:Q",
            title="Depth, mSS",
            scale=alt.Scale(zero=False),
            axis=alt.Axis(grid=False),
        ),
        color=fluid_color,
        tooltip=["fluid", "depth_mss", "pressure_mpa"],
    )
)

save((interval_band + median_gradient + rft_points).properties(width=650, height=360), "rft-gradients-posterior")

contact_depth_samples = contact_trace.posterior["contact_depth_mss"].values.ravel()
contact_depth_hist, contact_depth_edges = np.histogram(
    contact_depth_samples,
    bins=50,
    density=True,
)

contact_depth_df = pd.DataFrame(
    {
        "contact_depth_mss": contact_depth_edges[:-1],
        "density": contact_depth_hist,
    }
)

save(alt.Chart(contact_depth_df).mark_area(
    interpolate="step-after",
    opacity=0.45,
    color="#f4a6a6",
    line={"color": "#f4a6a6", "strokeWidth": 2},
).encode(
    x=alt.X(
        "contact_depth_mss:Q",
        title="Gas-water contact depth, mSS",
        scale=alt.Scale(zero=False),
        axis=alt.Axis(grid=False),
    ),
    y=alt.Y(
        "density:Q",
        title=None,
        axis=alt.Axis(labels=False, ticks=False, grid=False),
    ),
).properties(width=650, height=320), "contact-depth-posterior")

rng = np.random.default_rng(42)

components = ["C1", "C2", "C3", "iC4", "nC4", "iC5", "nC5", "C6", "C7+"]

reservoir_profiles = {
    "Reservoir A": np.array([0.72, 0.10, 0.06, 0.015, 0.025, 0.012, 0.018, 0.02, 0.03]),
    "Reservoir B": np.array([0.34, 0.11, 0.10, 0.10, 0.16, 0.025, 0.035, 0.04, 0.09]),
    "Reservoir C": np.array([0.24, 0.10, 0.09, 0.03, 0.05, 0.035, 0.045, 0.07, 0.34]),
}

reservoir_concentration = {
    "Reservoir A": 30,
    "Reservoir B": 20,
    "Reservoir C": 10,
}

base_samples_per_reservoir = 5
replicate_concentration = 1_500
replicate_probabilities = [0.65, 0.25, 0.10]
replicate_counts = [1, 2, 3]

rows = []
for reservoir, profile in reservoir_profiles.items():
    reservoir_alpha = profile * reservoir_concentration[reservoir]

    for sample_idx in range(1, base_samples_per_reservoir + 1):
        sample_group = f"{reservoir[-1]}-{sample_idx:02d}"
        base_composition = rng.dirichlet(reservoir_alpha)
        n_replicates = rng.choice(replicate_counts, p=replicate_probabilities)

        for replicate_idx in range(1, n_replicates + 1):
            observed_composition = rng.dirichlet(
                base_composition * replicate_concentration
            )

            rows.append(
                {
                    "sample_id": f"{sample_group}-{replicate_idx}",
                    "sample_group": sample_group,
                    "replicate": replicate_idx,
                    "reservoir": reservoir,
                    **dict(zip(components, observed_composition)),
                }
            )

composition_samples = pd.DataFrame(rows)

composition_samples_long = composition_samples.melt(
    id_vars=["sample_id", "sample_group", "replicate", "reservoir"],
    value_vars=components,
    var_name="component",
    value_name="fraction",
)

mean_composition = (
    composition_samples_long
    .groupby(["reservoir", "component"], as_index=False)
    .agg(mean_fraction=("fraction", "mean"))
)

save(alt.Chart(mean_composition).mark_bar().encode(
    x=alt.X(
        "component:N",
        title="Component",
        sort=components,
        axis=alt.Axis(labelAngle=0, grid=False),
    ),
    xOffset=alt.XOffset("reservoir:N", title="Reservoir"),
    y=alt.Y(
        "mean_fraction:Q",
        title="Mean mole fraction",
        axis=alt.Axis(format="%", grid=False),
    ),
    color=alt.Color("reservoir:N", title="Reservoir"),
    tooltip=[
        alt.Tooltip("reservoir:N", title="Reservoir"),
        alt.Tooltip("component:N", title="Component"),
        alt.Tooltip("mean_fraction:Q", title="Mean fraction", format=".1%"),
    ],
).properties(
    width=650,
    height=320,
), "mean-composition")

composition_observed = composition_samples[components].to_numpy()

reservoir_codes, reservoir_names = pd.factorize(composition_samples["reservoir"])
group_codes, group_names = pd.factorize(composition_samples["sample_group"])

group_lookup = (
    composition_samples[["sample_group", "reservoir"]]
    .drop_duplicates()
    .set_index("sample_group")
    .loc[group_names]
)
group_reservoir_codes = pd.Categorical(
    group_lookup["reservoir"], categories=reservoir_names
).codes

coords = {
    "component": components,
    "reservoir": reservoir_names,
    "sample_group": group_names,
    "sample": composition_samples["sample_id"],
}

with pm.Model(coords=coords) as composition_model:
    reservoir_pooling = pm.Exponential("reservoir_pooling", lam=1 / 20)
    group_pooling = pm.Exponential("group_pooling", lam=1 / 100)

    global_alpha = pm.Gamma(
        "global_alpha",
        alpha=2,
        beta=0.2,
        dims="component",
    )

    reservoir_alpha = pm.Gamma(
        "reservoir_alpha",
        alpha=global_alpha[None, :] * reservoir_pooling,
        beta=reservoir_pooling,
        dims=("reservoir", "component"),
    )

    group_alpha = pm.Gamma(
        "group_alpha",
        alpha=reservoir_alpha[group_reservoir_codes] * group_pooling,
        beta=group_pooling,
        dims=("sample_group", "component"),
    )

    pm.Dirichlet(
        "composition",
        a=group_alpha[group_codes],
        observed=composition_observed,
        dims=("sample", "component"),
    )

    composition_trace = pm.sample(
        draws=2_000,
        tune=1_000,
        chains=4,
        target_accept=0.9,
        random_seed=42,
    )

save(pm.model_to_graphviz(composition_model), "composition-model")

interval_rows = []

for reservoir in reservoir_names:
    reservoir_alpha = (
        composition_trace.posterior["reservoir_alpha"]
        .sel(reservoir=reservoir)
        .values
    )
    reservoir_alpha = reservoir_alpha.reshape(-1, len(components))
    reservoir_composition = reservoir_alpha / reservoir_alpha.sum(axis=1, keepdims=True)

    for component_idx, component in enumerate(components):
        low, mid, high = np.quantile(
            reservoir_composition[:, component_idx],
            [0.025, 0.5, 0.975],
        )
        interval_rows.append(
            {
                "reservoir": reservoir,
                "component": component,
                "fraction_low": low,
                "fraction_mid": mid,
                "fraction_high": high,
                "component_order": component_idx,
            }
        )

reservoir_composition_intervals = pd.DataFrame(interval_rows)

reservoir_color = alt.Color(
    "reservoir:N",
    scale=alt.Scale(
        domain=list(reservoir_names),
        range=["#9bd3e6", "#ddb06d", "#8fbc8f"],
    ),
    legend=alt.Legend(
        title=None,
        orient="top-right",
        direction="vertical",
    ),
)

base = alt.Chart(reservoir_composition_intervals).encode(
    x=alt.X(
        "component:N",
        title="Component",
        sort=components,
        axis=alt.Axis(labelAngle=0, grid=False),
    ),
    xOffset=alt.XOffset("reservoir:N", sort=list(reservoir_names)),
    color=reservoir_color,
)

composition_interval_rules = base.mark_rule(strokeWidth=2).encode(
    y=alt.Y(
        "fraction_low:Q",
        title="Posterior mole fraction",
        axis=alt.Axis(format="%", grid=False),
    ),
    y2="fraction_high:Q",
    tooltip=[
        alt.Tooltip("reservoir:N", title="Reservoir"),
        alt.Tooltip("component:N", title="Component"),
        alt.Tooltip("fraction_low:Q", title="2.5%", format=".1%"),
        alt.Tooltip("fraction_mid:Q", title="Median", format=".1%"),
        alt.Tooltip("fraction_high:Q", title="97.5%", format=".1%"),
    ],
)

composition_interval_points = base.mark_circle(size=80, opacity=0.9).encode(
    y=alt.Y(
        "fraction_mid:Q",
        title="Posterior mole fraction",
        axis=alt.Axis(format="%", grid=False),
    ),
    tooltip=[
        alt.Tooltip("reservoir:N", title="Reservoir"),
        alt.Tooltip("component:N", title="Component"),
        alt.Tooltip("fraction_low:Q", title="2.5%", format=".1%"),
        alt.Tooltip("fraction_mid:Q", title="Median", format=".1%"),
        alt.Tooltip("fraction_high:Q", title="97.5%", format=".1%"),
    ],
)

composition_forest_plot = (
    composition_interval_rules + composition_interval_points
).properties(
    width=650,
    height=360,
)

save(composition_forest_plot, "composition-forest")

rng = np.random.default_rng(42)

wells = [f"Well-{i:02d}" for i in range(1, 9)]
core_reservoirs = ["Reservoir A", "Reservoir B", "Reservoir C"]

reservoir_depth_ref_mss = {
    "Reservoir A": -1450.0,
    "Reservoir B": -1625.0,
    "Reservoir C": -1810.0,
}

# Porosity decreases with depth. Since subsea depth is negative down, a positive
# slope against centered depth means deeper samples have lower porosity.
reservoir_porosity_at_ref = {
    "Reservoir A": 0.25,
    "Reservoir B": 0.10,
    "Reservoir C": 0.15,
}
reservoir_logit_slope_per_100m = 0.14

well_structural_offset_m = dict(zip(wells, rng.normal(0, 35, len(wells))))
well_porosity_offset = dict(zip(wells, rng.normal(0, 0.25, len(wells))))


def logit(p):
    return np.log(p / (1 - p))


def inv_logit(x):
    return 1 / (1 + np.exp(-x))


core_rows = []
for well in wells:
    for reservoir in core_reservoirs:
        n_cores = rng.integers(5, 9)
        reservoir_ref_depth = reservoir_depth_ref_mss[reservoir]
        core_depths = (
            reservoir_ref_depth
            + well_structural_offset_m[well]
            + rng.uniform(-45, 45, n_cores)
        )

        depth_centered_100m = (core_depths - reservoir_ref_depth) / 100
        true_logit_porosity = (
            logit(reservoir_porosity_at_ref[reservoir])
            + reservoir_logit_slope_per_100m * depth_centered_100m
            + well_porosity_offset[well]
        )
        true_porosity = inv_logit(true_logit_porosity)

        porosity_stdev = rng.uniform(0.004, 0.018, n_cores)
        measured_porosity = np.clip(
            rng.normal(true_porosity, porosity_stdev),
            0.02,
            0.40,
        )

        for core_idx in range(n_cores):
            core_rows.append(
                {
                    "core_id": f"{well}-{reservoir[-1]}-{core_idx + 1:02d}",
                    "well": well,
                    "reservoir": reservoir,
                    "depth_mss": core_depths[core_idx],
                    "porosity": measured_porosity[core_idx],
                    "porosity_stdev": porosity_stdev[core_idx],
                    "true_porosity": true_porosity[core_idx],
                }
            )

sidewall_cores = pd.DataFrame(core_rows)

sidewall_cores_plot_data = sidewall_cores.assign(
    porosity_low=lambda df: df["porosity"] - df["porosity_stdev"],
    porosity_high=lambda df: df["porosity"] + df["porosity_stdev"],
)

core_reservoir_color = alt.Color(
    "reservoir:N",
    scale=alt.Scale(
        domain=core_reservoirs,
        range=["#9bd3e6", "#ddb06d", "#8fbc8f"],
    ),
    legend=alt.Legend(title=None, orient="top-right"),
)

core_error_bars = alt.Chart(sidewall_cores_plot_data).mark_rule(opacity=0.35).encode(
    x=alt.X(
        "porosity_low:Q",
        title="Measured porosity",
        axis=alt.Axis(format="%", grid=False),
    ),
    x2="porosity_high:Q",
    y=alt.Y(
        "depth_mss:Q",
        title="Depth, mSS",
        scale=alt.Scale(zero=False),
        axis=alt.Axis(grid=False),
    ),
    color=core_reservoir_color,
)

core_points = alt.Chart(sidewall_cores_plot_data).mark_circle(size=45, opacity=0.8).encode(
    x=alt.X(
        "porosity:Q",
        title="Measured porosity",
        axis=alt.Axis(format="%", grid=False),
    ),
    y=alt.Y(
        "depth_mss:Q",
        title="Depth, mSS",
        scale=alt.Scale(zero=False),
        axis=alt.Axis(grid=False),
    ),
    color=core_reservoir_color,
    tooltip=[
        alt.Tooltip("core_id:N", title="Core"),
        alt.Tooltip("well:N", title="Well"),
        alt.Tooltip("reservoir:N", title="Reservoir"),
        alt.Tooltip("depth_mss:Q", title="Depth, mSS", format=".1f"),
        alt.Tooltip("porosity:Q", title="Porosity", format=".1%"),
        alt.Tooltip("porosity_stdev:Q", title="Sampling error", format=".1%"),
    ],
)

save((core_error_bars + core_points).properties(width=650, height=420), "core-measurements")

core_reservoir_codes, core_reservoir_names = pd.factorize(sidewall_cores["reservoir"])

sidewall_cores_model_data = sidewall_cores.assign(
    depth_centered_100m=lambda df: df.apply(
        lambda row: (row["depth_mss"] - reservoir_depth_ref_mss[row["reservoir"]]) / 100,
        axis=1,
    )
)

coords = {
    "core": sidewall_cores_model_data["core_id"],
    "reservoir": core_reservoir_names,
}

with pm.Model(coords=coords) as sidewall_core_model:
    global_intercept = pm.Normal(
        "global_intercept",
        mu=logit(0.18),
        sigma=1.0,
    )
    reservoir_intercept_sigma = pm.HalfNormal(
        "reservoir_intercept_sigma",
        sigma=0.75,
    )
    reservoir_intercept_offset = pm.Normal(
        "reservoir_intercept_offset",
        mu=0,
        sigma=1,
        dims="reservoir",
    )
    reservoir_intercept = pm.Deterministic(
        "reservoir_intercept",
        global_intercept + reservoir_intercept_offset * reservoir_intercept_sigma,
        dims="reservoir",
    )

    depth_slope = pm.Normal("depth_slope", mu=0.0, sigma=0.5)
    core_scatter = pm.HalfNormal("core_scatter", sigma=0.5)

    expected_logit_porosity = pm.Deterministic(
        "expected_logit_porosity",
        reservoir_intercept[core_reservoir_codes]
        + depth_slope * sidewall_cores_model_data["depth_centered_100m"].to_numpy(),
        dims="core",
    )

    true_logit_porosity = pm.Normal(
        "true_logit_porosity",
        mu=expected_logit_porosity,
        sigma=core_scatter,
        dims="core",
    )
    true_core_porosity = pm.Deterministic(
        "true_core_porosity",
        pm.math.sigmoid(true_logit_porosity),
        dims="core",
    )

    pm.Normal(
        "porosity_obs",
        mu=true_core_porosity,
        sigma=sidewall_cores_model_data["porosity_stdev"].to_numpy(),
        observed=sidewall_cores_model_data["porosity"].to_numpy(),
        dims="core",
    )

    sidewall_core_trace = pm.sample(
        draws=2_000,
        tune=1_000,
        chains=4,
        target_accept=0.9,
        random_seed=42,
    )

save(pm.model_to_graphviz(sidewall_core_model), "core-model")

trend_rows = []
core_summary_rows = []
plot_depth_domain = [-1950, -1350]

posterior = sidewall_core_trace.posterior
slope_samples = posterior["depth_slope"].values.ravel()

for reservoir in core_reservoir_names:
    depth_grid = np.linspace(plot_depth_domain[0], plot_depth_domain[1], 120)
    depth_centered_100m = (depth_grid - reservoir_depth_ref_mss[reservoir]) / 100

    intercept_samples = (
        posterior["reservoir_intercept"]
        .sel(reservoir=reservoir)
        .values
        .ravel()
    )
    trend_porosity = inv_logit(
        intercept_samples[:, None] + slope_samples[:, None] * depth_centered_100m[None, :]
    )
    trend_low, trend_high = np.quantile(trend_porosity, [0.05, 0.95], axis=0)
    trend_mean = trend_porosity.mean(axis=0)

    trend_rows.extend(
        {
            "reservoir": reservoir,
            "depth_mss": depth,
            "porosity_low": low,
            "porosity_mean": mean,
            "porosity_high": high,
        }
        for depth, low, mean, high in zip(depth_grid, trend_low, trend_mean, trend_high)
    )

true_core_porosity_samples = posterior["true_core_porosity"]
for core_idx, core in sidewall_cores_model_data.reset_index(drop=True).iterrows():
    core_samples = true_core_porosity_samples.sel(core=core["core_id"]).values.ravel()
    core_summary_rows.append(
        {
            "core_id": core["core_id"],
            "well": core["well"],
            "reservoir": core["reservoir"],
            "depth_mss": core["depth_mss"],
            "measured_porosity": core["porosity"],
            "posterior_mean": core_samples.mean(),
        }
    )

sidewall_trend_intervals = pd.DataFrame(trend_rows)
sidewall_core_posterior = pd.DataFrame(core_summary_rows)

depth_y = alt.Y(
    "depth_mss:Q",
    title="Depth, mSS",
    scale=alt.Scale(domain=plot_depth_domain, zero=False),
    axis=alt.Axis(grid=False),
)

trend_band = alt.Chart(sidewall_trend_intervals).mark_area(opacity=0.22).encode(
    x=alt.X(
        "porosity_low:Q",
        title="Porosity",
        axis=alt.Axis(format="%", grid=False),
    ),
    x2="porosity_high:Q",
    y=depth_y,
    color=core_reservoir_color,
)

trend_mean = alt.Chart(sidewall_trend_intervals).mark_line(strokeWidth=2).encode(
    x=alt.X(
        "porosity_mean:Q",
        title="Porosity",
        axis=alt.Axis(format="%", grid=False),
    ),
    y=depth_y,
    color=core_reservoir_color,
)

core_shrinkage_lines = alt.Chart(sidewall_core_posterior).mark_rule(opacity=0.45).encode(
    x="measured_porosity:Q",
    x2="posterior_mean:Q",
    y=depth_y,
    color=core_reservoir_color,
)

measured_core_ticks = alt.Chart(sidewall_core_posterior).mark_tick(
    thickness=1,
    size=12,
    opacity=0.75,
).encode(
    x=alt.X(
        "measured_porosity:Q",
        title="Porosity",
        axis=alt.Axis(format="%", grid=False),
    ),
    y=depth_y,
    color=core_reservoir_color,
    tooltip=[
        alt.Tooltip("core_id:N", title="Core"),
        alt.Tooltip("well:N", title="Well"),
        alt.Tooltip("reservoir:N", title="Reservoir"),
        alt.Tooltip("depth_mss:Q", title="Depth, mSS", format=".1f"),
        alt.Tooltip("measured_porosity:Q", title="Measured porosity", format=".1%"),
        alt.Tooltip("posterior_mean:Q", title="Posterior mean porosity", format=".1%"),
    ],
)

posterior_core_points = alt.Chart(sidewall_core_posterior).mark_circle(
    size=45,
    opacity=0.9,
).encode(
    x=alt.X(
        "posterior_mean:Q",
        title="Porosity",
        axis=alt.Axis(format="%", grid=False),
    ),
    y=depth_y,
    color=core_reservoir_color,
    tooltip=[
        alt.Tooltip("core_id:N", title="Core"),
        alt.Tooltip("well:N", title="Well"),
        alt.Tooltip("reservoir:N", title="Reservoir"),
        alt.Tooltip("depth_mss:Q", title="Depth, mSS", format=".1f"),
        alt.Tooltip("measured_porosity:Q", title="Measured porosity", format=".1%"),
        alt.Tooltip("posterior_mean:Q", title="Posterior mean porosity", format=".1%"),
    ],
)

save((
    trend_band
    + trend_mean
    + core_shrinkage_lines
    + measured_core_ticks
    + posterior_core_points
).properties(width=650, height=420), "core-trend-posterior")
