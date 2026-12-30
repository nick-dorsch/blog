"""Figures for "Risky Business".

Run with `just figures big_bets`. Each save() call writes one file into
figures/, which index.md references by name.
"""

from blogplots import save, save_table


import altair as alt
import numpy as np
import pandas as pd
import drisk as dr
from blogplots import theme

alt.data_transformers.disable_max_rows()
theme.apply_lex_altair_theme()

def utility_adjusted_value(x, survival_threshold=1.0, utility_floor=-5.0):
    x = np.asarray(x)
    threshold = survival_threshold

    with np.errstate(divide="ignore", invalid="ignore"):
        utility = np.where(
            x >= 0,
            x,
            (threshold * x) / (threshold + x),
        )

    utility = np.where(x <= -threshold, utility_floor, utility)
    return np.maximum(utility, utility_floor)


survival_threshold = 1.0
utility_floor = -5.0
x_usd_mm = np.linspace(-1.5 * survival_threshold, 3.0 * survival_threshold, 1_000)

utility_df = pd.DataFrame(
    {
        "outcome_usd_mm": x_usd_mm,
        "utility_usd_mm": utility_adjusted_value(
            x_usd_mm,
            survival_threshold=survival_threshold,
            utility_floor=utility_floor,
        ),
    }
)

utility_curve = (
    alt.Chart(utility_df)
    .mark_line(strokeWidth=3)
    .encode(
        x=alt.X(
            "outcome_usd_mm:Q",
            title="Commercial outcome ($MM)",
        ),
        y=alt.Y(
            "utility_usd_mm:Q",
            title="Utility-adjusted value ($MM)",
        ),
        tooltip=[
            alt.Tooltip("outcome_usd_mm:Q", title="Outcome ($MM)", format=".2f"),
            alt.Tooltip("utility_usd_mm:Q", title="Utility ($MM)", format=".2f"),
        ],
    )
)

survival_line = (
    alt.Chart(pd.DataFrame({"outcome_usd_mm": [-survival_threshold]}))
    .mark_rule(color="red", strokeDash=[6, 4], strokeWidth=2)
    .encode(x="outcome_usd_mm:Q")
)

break_even_line = (
    alt.Chart(pd.DataFrame({"outcome_usd_mm": [0]}))
    .mark_rule(color="#d5c2a6", strokeDash=[3, 3], strokeWidth=1.5)
    .encode(x="outcome_usd_mm:Q")
)

fig = (
    alt.layer(utility_curve, survival_line, break_even_line)
    .properties(
        width=650,
        height=300,
        title="Example Utility Function",
    )
)
save(fig, "example-utility-function")

def plot_utility_ecdf(npv, title, survival_threshold=1.0, utility_floor=-5.0):
    utility = utility_adjusted_value(
        npv,
        survival_threshold=survival_threshold,
        utility_floor=utility_floor,
    )

    df = pd.DataFrame(
        {
            "NPV": npv,
            "Utility-adjusted NPV": utility,
        }
    ).melt(var_name="metric", value_name="value_usd_mm")

    x_domain = [
        df["value_usd_mm"].min(),
        df["value_usd_mm"].quantile(0.99),
    ]

    ecdf_rows = []
    for metric, values in df.groupby("metric")["value_usd_mm"]:
        sorted_values = np.sort(values.to_numpy())
        ecdf_rows.append(
            pd.DataFrame(
                {
                    "metric": metric,
                    "value_usd_mm": sorted_values,
                    "cumulative_probability": np.arange(1, len(sorted_values) + 1)
                    / len(sorted_values),
                }
            )
        )

    ecdf_df = pd.concat(ecdf_rows, ignore_index=True)

    mean_rows = []
    for metric, values in df.groupby("metric")["value_usd_mm"]:
        values = values.to_numpy()
        mean_value = values.mean()
        mean_rows.append(
            {
                "metric": metric,
                "value_usd_mm": mean_value,
                "cumulative_probability": np.mean(values <= mean_value),
            }
        )

    mean_df = pd.DataFrame(mean_rows)

    color = alt.Color(
        "metric:N",
        title=None,
        scale=alt.Scale(
            domain=["NPV", "Utility-adjusted NPV"],
            range=["limegreen", "#F28E2B"],
        ),
    )

    line = (
        alt.Chart(ecdf_df)
        .mark_line(interpolate="step-after", strokeWidth=2.5, clip=True)
        .encode(
            x=alt.X(
                "value_usd_mm:Q",
                title="Value ($MM)",
                scale=alt.Scale(domain=x_domain),
            ),
            y=alt.Y(
                "cumulative_probability:Q",
                title=None,
                axis=alt.Axis(format="%"),
                scale=alt.Scale(domain=[0, 1]),
            ),
            color=color,
            strokeDash=alt.StrokeDash(
                "metric:N",
                title=None,
                scale=alt.Scale(
                    domain=["NPV", "Utility-adjusted NPV"],
                    range=[[1, 0], [6, 4]],
                ),
            ),
            tooltip=[
                alt.Tooltip("metric:N", title="Metric"),
                alt.Tooltip("value_usd_mm:Q", title="Value ($MM)", format=".2f"),
                alt.Tooltip(
                    "cumulative_probability:Q",
                    title="Cumulative probability",
                    format=".1%",
                ),
            ],
        )
    )

    means = (
        alt.Chart(mean_df)
        .mark_point(filled=False, size=110, strokeWidth=2, clip=True)
        .encode(
            x=alt.X("value_usd_mm:Q", scale=alt.Scale(domain=x_domain)),
            y=alt.Y("cumulative_probability:Q", scale=alt.Scale(domain=[0, 1])),
            color=color,
            tooltip=[
                alt.Tooltip("metric:N", title="Metric"),
                alt.Tooltip("value_usd_mm:Q", title="Mean ($MM)", format=".2f"),
                alt.Tooltip(
                    "cumulative_probability:Q",
                    title="Cumulative probability at mean",
                    format=".1%",
                ),
            ],
        )
    )

    breakeven = (
        alt.Chart(pd.DataFrame({"value_usd_mm": [0]}))
        .mark_rule(color="white", strokeDash=[3, 3], strokeWidth=1.5, opacity=0.85)
        .encode(x=alt.X("value_usd_mm:Q", scale=alt.Scale(domain=x_domain)))
    )

    return alt.layer(breakeven, line, means).properties(
        width=650,
        height=300,
        title=title,
    ).configure_legend(orient="top-left")

project_a = (
    dr.LogNormal.elicit(
        lower=0.5, upper=1.2
    ) - 0.5
)

project_b = (
    dr.LogNormal.elicit(
        lower=10, upper=15
    ) - 11
)

project_a_npv = np.asarray(project_a.sample(size=10_000, seed=42))
project_b_npv = np.asarray(project_b.sample(size=10_000, seed=43))

survival_threshold = 1
utility_floor = -25

save(
plot_utility_ecdf(
    project_a_npv,
    title="Project A",
    survival_threshold=survival_threshold,
    utility_floor=utility_floor,
),
"project-a",
)

save(
plot_utility_ecdf(
    project_b_npv,
    title="Project B",
    survival_threshold=survival_threshold,
    utility_floor=utility_floor,
),
"project-b",
)
