"""Figures for "Some Thoughts on DHIs".

Run with `just figures confusion`. Each save() call writes one file into
figures/, which index.md references by name.

NOTE: ported from the original Quarto code chunks but not yet run in this
layout: it needs the private `resgo` and `ldstats` packages. The files
currently in figures/ were rendered from the old site's frozen output.
"""

from blogplots import save, save_table


import altair as alt
import numpy as np
import pandas as pd

from ldstats import ConfusionMatrix, DirichletConfusionMatrix
from blogplots.theme import apply_lex_altair_theme

counts = {
    "tp": 25,
    "fp": 2,
    "fn": 15,
    "tn": 30,
}

multi_counts = {
    "oil": {"dhi": 25, "no_dhi": 8},
    "gas": {"dhi": 18, "no_dhi": 4},
    "fizz": {"dhi": 10, "no_dhi": 12},
    "water": {"dhi": 4, "no_dhi": 25},
    "shale": {"dhi": 1, "no_dhi": 30},
}

prior_alpha = 1.0
n_simulations = 5000

alt.data_transformers.disable_max_rows()
apply_lex_altair_theme()

count_table = pd.DataFrame(
    {
        "Outcome": [
            "DHI | HCs (True Positive)",
            "DHI | No HCs (False Positive)",
            "No DHI | HCs (False Negative)",
            "No DHI | No HCs (True Negative)",
        ],
        "Count": [counts["tp"], counts["fp"], counts["fn"], counts["tn"]],
    }
)

save_table(count_table.set_index("Outcome"), "example-dataset")

sensitivity = counts["tp"] / (counts["tp"] + counts["fn"])
specificity = counts["tn"] / (counts["tn"] + counts["fp"])
lr_positive = sensitivity / (1 - specificity)
lr_negative = (1 - sensitivity) / specificity

from IPython.display import Markdown, display

tp = counts["tp"]
fp = counts["fp"]
fn = counts["fn"]
tn = counts["tn"]

calc_tex = f"""
$$
\\begin{{aligned}}
\\text{{Sensitivity}}
&= \\frac{{TP}}{{TP + FN}} \\\\
&= \\frac{{{tp}}}{{{tp + fn}}} \\\\[8px]
&= {sensitivity:.4f}
\\end{{aligned}}
$$

$$
\\begin{{aligned}}
\\text{{Specificity}}
&= \\frac{{TN}}{{TN + FP}} \\\\
&= \\frac{{{tn}}}{{{tn + fp}}} \\\\[8px]
&= {specificity:.4f}
\\end{{aligned}}
$$

$$
\\begin{{aligned}}
\\mathrm{{LR}}^{{+}}
&= \\frac{{\\text{{Sensitivity}}}}{{1 - \\text{{Specificity}}}} \\\\
&= \\frac{{{sensitivity:.4f}}}{{1 - {specificity:.4f}}} \\\\[8px]
&= {lr_positive:.4f}
\\end{{aligned}}
$$

$$
\\begin{{aligned}}
\\mathrm{{LR}}^{{-}}
&= \\frac{{1 - \\text{{Sensitivity}}}}{{\\text{{Specificity}}}} \\\\
&= \\frac{{1 - {sensitivity:.4f}}}{{{specificity:.4f}}} \\\\[8px]
&= {lr_negative:.4f}
\\end{{aligned}}
$$
"""

display(Markdown(calc_tex))

cm = ConfusionMatrix.binary(
    tp=counts["tp"],
    fp=counts["fp"],
    fn=counts["fn"],
    tn=counts["tn"],
    positive_state_label="hc",
    negative_state_label="no_hc",
    positive_observation="dhi",
    negative_observation="no_dhi",
)

dcm = DirichletConfusionMatrix.binary(
    tp=counts["tp"],
    fp=counts["fp"],
    fn=counts["fn"],
    tn=counts["tn"],
    positive_state_label="hc",
    negative_state_label="no_hc",
    positive_observation="dhi",
    negative_observation="no_dhi",
    prior_alpha=prior_alpha,
    n_simulations=n_simulations,
)

prior_positive = np.linspace(0.001, 0.999, 100)
prior_states = np.column_stack([1.0 - prior_positive, prior_positive])


def summarize(samples: np.ndarray) -> dict[str, np.ndarray]:
    return {
        "mean": np.mean(samples, axis=1),
        "q005": np.quantile(samples, 0.005, axis=1),
        "q995": np.quantile(samples, 0.995, axis=1),
        "q10": np.quantile(samples, 0.10, axis=1),
        "q90": np.quantile(samples, 0.90, axis=1),
        "q25": np.quantile(samples, 0.25, axis=1),
        "q75": np.quantile(samples, 0.75, axis=1),
    }


posterior_dhi = dcm.posterior_state_distribution(
    state="hc",
    prior_states=prior_states,
    observation="dhi",
    size=n_simulations,
)
posterior_no_dhi = dcm.posterior_state_distribution(
    state="hc",
    prior_states=prior_states,
    observation="no_dhi",
    size=n_simulations,
)

summary_dhi = summarize(posterior_dhi)
summary_no_dhi = summarize(posterior_no_dhi)

df_dhi = pd.DataFrame(
    {
        "prior": prior_positive,
        "case": "DHI observed",
        "mean": summary_dhi["mean"],
        "q005": summary_dhi["q005"],
        "q995": summary_dhi["q995"],
        "q10": summary_dhi["q10"],
        "q90": summary_dhi["q90"],
        "q25": summary_dhi["q25"],
        "q75": summary_dhi["q75"],
    }
)

df_no_dhi = pd.DataFrame(
    {
        "prior": prior_positive,
        "case": "No DHI observed",
        "mean": summary_no_dhi["mean"],
        "q005": summary_no_dhi["q005"],
        "q995": summary_no_dhi["q995"],
        "q10": summary_no_dhi["q10"],
        "q90": summary_no_dhi["q90"],
        "q25": summary_no_dhi["q25"],
        "q75": summary_no_dhi["q75"],
    }
)

df = pd.concat([df_dhi, df_no_dhi], ignore_index=True)
identity = pd.DataFrame({"x": [0.0, 1.0], "y": [0.0, 1.0]})

base = alt.Chart(df).encode(
    x=alt.X("prior:Q", title="Prior COS", scale=alt.Scale(domain=[0, 1])),
    y=alt.Y("mean:Q", title="Posterior COS", scale=alt.Scale(domain=[0, 1])),
)

identity_line = (
    alt.Chart(identity)
    .mark_line(strokeDash=[6, 4], color="#a8a29e", strokeWidth=1.25)
    .encode(x="x:Q", y="y:Q")
)


def case_layers(case_label: str, color: str) -> alt.LayerChart:
    case_filter = alt.datum.case == case_label

    band_99 = base.transform_filter(case_filter).mark_area(color=color, opacity=0.08).encode(
        y=alt.Y("q005:Q"),
        y2="q995:Q",
    )
    band_80 = base.transform_filter(case_filter).mark_area(color=color, opacity=0.14).encode(
        y=alt.Y("q10:Q"),
        y2="q90:Q",
    )
    band_50 = base.transform_filter(case_filter).mark_area(color=color, opacity=0.24).encode(
        y=alt.Y("q25:Q"),
        y2="q75:Q",
    )
    mean_line = base.transform_filter(case_filter).mark_line(color=color, strokeWidth=2.2)

    return band_99 + band_80 + band_50 + mean_line


def mean_case_layer(case_label: str, color: str) -> alt.Chart:
    case_filter = alt.datum.case == case_label
    return base.transform_filter(case_filter).mark_line(color=color, strokeWidth=2.2)


mean_chart = (
    identity_line
    + mean_case_layer("DHI observed", "#32cd32")
    + mean_case_layer("No DHI observed", "#ff8c00")
).properties(width=520, height=520)

save(mean_chart, "probability-updates")

reference_prior = 0.5
reference_prior_states = np.array([[1.0 - reference_prior, reference_prior]])

posterior_dhi_reference = cm.posterior_probability(
    prior=reference_prior,
    test_positive=True
)

posterior_no_dhi_reference = cm.posterior_probability(
    prior=1 - reference_prior,
    test_positive=False
)

reference_update = pd.DataFrame(
    {
        "Case": ["DHI observed", "No DHI observed"],
        "Prior COS": [reference_prior, reference_prior],
        "Posterior COS": [
            posterior_dhi_reference,
            posterior_no_dhi_reference,
        ],
    }
)

save_table(reference_update.set_index("Case"), "probability-updates-2")

dirichlet_alpha = np.array(
    [
        counts["tp"] + prior_alpha,
        counts["fp"] + prior_alpha,
        counts["fn"] + prior_alpha,
        counts["tn"] + prior_alpha,
    ]
)

draws = np.random.dirichlet(dirichlet_alpha, size=n_simulations)
tp_draw, fp_draw, fn_draw, tn_draw = draws.T

category_df = pd.DataFrame(
    {
        "value": np.concatenate([tp_draw, fp_draw, fn_draw, tn_draw]),
        "category": ["TP"] * n_simulations
        + ["FP"] * n_simulations
        + ["FN"] * n_simulations
        + ["TN"] * n_simulations,
    }
)

total_counts = counts["tp"] + counts["fp"] + counts["fn"] + counts["tn"]
category_det_df = pd.DataFrame(
    {
        "value": [
            counts["tp"] / total_counts,
            counts["fp"] / total_counts,
            counts["fn"] / total_counts,
            counts["tn"] / total_counts,
        ],
        "category": ["TP", "FP", "FN", "TN"],
    }
)

category_palette = ["TP", "FP", "FN", "TN"]
category_colors = ["#32cd32", "#ff8c00", "#dc2626", "#1f77b4"]

category_line = (
    alt.Chart(category_df)
    .transform_density(
        density="value",
        as_=["value", "density"],
        groupby=["category"],
        extent=[0, 1],
    )
    .mark_line(strokeWidth=2)
    .encode(
        x="value:Q",
        y=alt.Y("density:Q", axis=None),
        color=alt.Color(
            "category:N",
            title="Category",
            legend=alt.Legend(orient="top-right"),
            scale=alt.Scale(domain=category_palette, range=category_colors),
        ),
    )
)

category_det_rules = (
    alt.Chart(category_det_df)
    .mark_rule(strokeDash=[6, 4], strokeWidth=1.6)
    .encode(
        x="value:Q",
        color=alt.Color(
            "category:N",
            legend=None,
            scale=alt.Scale(domain=category_palette, range=category_colors),
        ),
    )
)

save((category_line + category_det_rules).properties(
    width=650,
    height=320,
), "better-handling-uncertainty")

sensitivity_samples = tp_draw / (tp_draw + fn_draw)
specificity_samples = tn_draw / (tn_draw + fp_draw)

metrics_df = pd.DataFrame(
    {
        "value": np.concatenate([sensitivity_samples, specificity_samples]),
        "metric": ["Sensitivity"] * n_simulations + ["Specificity"] * n_simulations,
    }
)

deterministic_df = pd.DataFrame(
    {
        "value": [
            counts["tp"] / (counts["tp"] + counts["fn"]),
            counts["tn"] / (counts["tn"] + counts["fp"]),
        ],
        "metric": ["Sensitivity", "Specificity"],
    }
)

metric_palette = ["Sensitivity", "Specificity"]
metric_colors = ["#32cd32", "#1f77b4"]

metric_density = (
    alt.Chart(metrics_df)
    .transform_density(
        density="value",
        as_=["value", "density"],
        groupby=["metric"],
        extent=[0, 1],
    )
    .mark_line(strokeWidth=2)
    .encode(
        x=alt.X("value:Q", title="Value", scale=alt.Scale(domain=[0, 1])),
        y=alt.Y("density:Q", axis=None),
        color=alt.Color(
            "metric:N",
            title="Metric",
            legend=alt.Legend(orient="top-left"),
            scale=alt.Scale(domain=metric_palette, range=metric_colors),
        ),
    )
)

metric_line = (
    alt.Chart(metrics_df)
    .transform_density(
        density="value",
        as_=["value", "density"],
        groupby=["metric"],
        extent=[0, 1],
    )
    .mark_line(strokeWidth=2)
    .encode(
        x="value:Q",
        y=alt.Y("density:Q", axis=None),
        color=alt.Color(
            "metric:N",
            legend=None,
            scale=alt.Scale(domain=metric_palette, range=metric_colors),
        ),
    )
)

deterministic_rules = (
    alt.Chart(deterministic_df)
    .mark_rule(strokeDash=[6, 4], strokeWidth=1.8)
    .encode(
        x="value:Q",
        color=alt.Color(
            "metric:N",
            legend=None,
            scale=alt.Scale(domain=metric_palette, range=metric_colors),
        ),
    )
)

deterministic_text = (
    alt.Chart(deterministic_df)
    .mark_text(align="left", dx=6, dy=12)
    .encode(
        x="value:Q",
        y=alt.value(0),
        color=alt.Color(
            "metric:N",
            legend=None,
            scale=alt.Scale(domain=metric_palette, range=metric_colors),
        ),
        text=alt.Text("value:Q", format=".3f"),
    )
)

save((metric_density + metric_line + deterministic_rules + deterministic_text).properties(
    width=650,
    height=320,
), "better-handling-uncertainty-better-handling-uncertainty")

full_distribution_chart = (
    identity_line
    + case_layers("DHI observed", "#32cd32")
    + case_layers("No DHI observed", "#ff8c00")
).properties(width=520, height=520)

save(full_distribution_chart, "better-handling-uncertainty-better-handling-uncertainty-2")

fixed_prior_states = np.array([[1.0 - reference_prior, reference_prior]])

posterior_dhi_fixed = dcm.posterior_state_distribution(
    state="hc",
    prior_states=fixed_prior_states,
    observation="dhi",
    size=2000,
)[0]

posterior_no_dhi_fixed = dcm.posterior_state_distribution(
    state="hc",
    prior_states=fixed_prior_states,
    observation="no_dhi",
    size=2000,
)[0]

density_samples = pd.concat(
    [
        pd.DataFrame(
            {
                "P(Geological)": posterior_dhi_fixed,
                "case": "Pg | DHI",
            }
        ),
        pd.DataFrame(
            {
                "P(Geological)": posterior_no_dhi_fixed,
                "case": "Pg | No DHI",
            }
        ),
    ],
    ignore_index=True,
)

prior_marker = pd.DataFrame(
    {
        "P(Geological)": [reference_prior],
        "label": [f"Prior P(Geological) = {reference_prior:.2f}"],
    }
)

palette_domain = ["Pg | DHI", "Pg | No DHI"]
palette_range = ["#32cd32", "#ff8c00"]

density_area = (
    alt.Chart(density_samples)
    .transform_density(
        density="P(Geological)",
        as_=["P(Geological)", "density"],
        groupby=["case"],
        extent=[0, 1],
    )
    .mark_area(opacity=0.22)
    .encode(
        x=alt.X(
            "P(Geological):Q",
            title="COS",
            scale=alt.Scale(domain=[0, 1]),
            axis=alt.Axis(grid=False),
        ),
        y=alt.Y("density:Q", axis=None),
        color=alt.Color(
            "case:N",
            title=None,
            scale=alt.Scale(domain=palette_domain, range=palette_range),
        ),
        fill=alt.Fill(
            "case:N",
            legend=None,
            scale=alt.Scale(domain=palette_domain, range=palette_range),
        ),
    )
)

density_line = (
    alt.Chart(density_samples)
    .transform_density(
        density="P(Geological)",
        as_=["P(Geological)", "density"],
        groupby=["case"],
        extent=[0, 1],
    )
    .mark_line(strokeWidth=2)
    .encode(
        x="P(Geological):Q",
        y=alt.Y("density:Q", axis=None),
        color=alt.Color(
            "case:N",
            legend=None,
            scale=alt.Scale(domain=palette_domain, range=palette_range),
        ),
    )
)

prior_rule = (
    alt.Chart(prior_marker)
    .mark_rule(strokeDash=[6, 4], color="#a8a29e", strokeWidth=1.8)
    .encode(x="P(Geological):Q")
)

prior_text = (
    alt.Chart(prior_marker)
    .mark_text(align="left", dx=6, dy=12, color="#78716c")
    .encode(x="P(Geological):Q", y=alt.value(0), text="label:N")
)

fixed_prior_chart = (density_area + density_line + prior_rule + prior_text).properties(
    width=650,
    height=320,
).configure_view(strokeWidth=0)

save(fixed_prior_chart, "example-prior-0-5")

multi_count_table = pd.DataFrame(
    {
        "State": ["Oil", "Gas", "Fizz", "Water", "Shale"],
        "DHI observed": [
            multi_counts["oil"]["dhi"],
            multi_counts["gas"]["dhi"],
            multi_counts["fizz"]["dhi"],
            multi_counts["water"]["dhi"],
            multi_counts["shale"]["dhi"],
        ],
        "No DHI observed": [
            multi_counts["oil"]["no_dhi"],
            multi_counts["gas"]["no_dhi"],
            multi_counts["fizz"]["no_dhi"],
            multi_counts["water"]["no_dhi"],
            multi_counts["shale"]["no_dhi"],
        ],
    }
)

save_table(multi_count_table.set_index("State"), "is-success-and-failure-really-enough")

dcm_multi = DirichletConfusionMatrix(
    counts=[
        [multi_counts["oil"]["no_dhi"], multi_counts["oil"]["dhi"]],
        [multi_counts["gas"]["no_dhi"], multi_counts["gas"]["dhi"]],
        [multi_counts["fizz"]["no_dhi"], multi_counts["fizz"]["dhi"]],
        [multi_counts["water"]["no_dhi"], multi_counts["water"]["dhi"]],
        [multi_counts["shale"]["no_dhi"], multi_counts["shale"]["dhi"]],
    ],
    state_labels=["oil", "gas", "fizz", "water", "shale"],
    observation_labels=["no_dhi", "dhi"],
    positive_observation="dhi",
    prior_alpha=prior_alpha,
    n_simulations=n_simulations,
)

multi_state_labels = ["oil", "gas", "fizz", "water", "shale"]
multi_prior_weights = np.array([4, 8, 2, 1, 1])
multi_prior_states = multi_prior_weights / np.sum(multi_prior_weights)

multi_prior_table = pd.DataFrame(
   {
       "State": [s.title() for s in multi_state_labels],
       "Prior Probability": multi_prior_states,
   }
)

save_table(multi_prior_table.set_index("State"), "is-success-and-failure-really-enough-2")

multi_posterior_dhi = dcm_multi.posterior_states_distribution(
    prior_states=multi_prior_states,
    observation="dhi",
    size=n_simulations,
)

multi_density_df = pd.DataFrame(
    {
        "value": np.concatenate(
            [multi_posterior_dhi[:, i] for i in range(len(multi_state_labels))]
        ),
        "state": sum([[label] * n_simulations for label in multi_state_labels], []),
    }
)

multi_state_colors = ["#16a34a", "#dc2626", "#ec4899", "#3b82f6", "#6b7280"]

multi_density_line = (
    alt.Chart(multi_density_df)
    .transform_density(
        density="value",
        as_=["value", "density"],
        groupby=["state"],
        extent=[0, 1],
    )
    .mark_line(strokeWidth=2)
    .encode(
        x=alt.X(
            "value:Q",
            title="Posterior probability P(state | DHI)",
            scale=alt.Scale(domain=[0, 1]),
        ),
        y=alt.Y("density:Q", axis=None),
        color=alt.Color(
            "state:N",
            title="State",
            legend=alt.Legend(orient="top-right"),
            scale=alt.Scale(domain=multi_state_labels, range=multi_state_colors),
        ),
    )
)

save(multi_density_line.properties(
    width=650,
    height=320,
), "is-success-and-failure-really-enough-is-success-and-failure")

multi_posterior_no_dhi = dcm_multi.posterior_states_distribution(
    prior_states=multi_prior_states,
    observation="no_dhi",
    size=n_simulations,
)

multi_density_no_dhi_df = pd.DataFrame(
    {
        "value": np.concatenate(
            [multi_posterior_no_dhi[:, i] for i in range(len(multi_state_labels))]
        ),
        "state": sum([[label] * n_simulations for label in multi_state_labels], []),
    }
)

multi_no_dhi_density_line = (
    alt.Chart(multi_density_no_dhi_df)
    .transform_density(
        density="value",
        as_=["value", "density"],
        groupby=["state"],
        extent=[0, 1],
    )
    .mark_line(strokeWidth=2)
    .encode(
        x=alt.X(
            "value:Q",
            title="Posterior probability P(state | No DHI)",
            scale=alt.Scale(domain=[0, 1]),
        ),
        y=alt.Y("density:Q", axis=None),
        color=alt.Color(
            "state:N",
            title="State",
            legend=alt.Legend(orient="top-right"),
            scale=alt.Scale(domain=multi_state_labels, range=multi_state_colors),
        ),
    )
)

save(multi_no_dhi_density_line.properties(
    width=650,
    height=320,
), "is-success-and-failure-really-enough-is-success-and-failure-2")
