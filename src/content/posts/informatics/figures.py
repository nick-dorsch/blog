"""Figures for "What do I mean by "Informatics"?".

Run with `just figures informatics`. Each save() call writes one file into
figures/, which index.md references by name.
"""

from blogplots import save, save_table


import altair as alt
import numpy as np
import pandas as pd

from blogplots.theme import apply_lex_altair_theme

apply_lex_altair_theme()

option_means = {"Option A": 300, "Option B": 400}
colors = ["#ddb06d", "#c78d3b"]

x_min, x_max = -200, 1000
x = np.linspace(x_min, x_max, 800)

def normal_pdf(x: np.ndarray, mu: float, sigma: float) -> np.ndarray:
    return (1 / (sigma * np.sqrt(2 * np.pi))) * np.exp(-0.5 * ((x - mu) / sigma) ** 2)

lines_df = pd.DataFrame(
    {
        "option": ["Option A", "Option B"],
        "value": [option_means["Option A"], option_means["Option B"]],
    }
)

save(alt.Chart(lines_df).mark_rule(strokeWidth=4).encode(
    x=alt.X("value:Q", title="Value ($M)", scale=alt.Scale(domain=[x_min, x_max])),
    color=alt.Color("option:N", scale=alt.Scale(range=colors), legend=alt.Legend(title=None)),
).properties(width=650, height=300), "when-we-care-for-example")

std_equal = 50

df_equal = pd.concat(
    [
        pd.DataFrame(
            {
                "value": x,
                "pdf": normal_pdf(x, mu, std_equal),
                "option": option,
            }
        )
        for option, mu in option_means.items()
    ],
    ignore_index=True,
)

save(alt.Chart(df_equal).mark_line(strokeWidth=3).encode(
    x=alt.X("value:Q", title="Value ($M)", scale=alt.Scale(domain=[x_min, x_max])),
    y=alt.Y(
        "pdf:Q",
        title=None,
        axis=alt.Axis(labels=False, ticks=False, domain=False, grid=False),
    ),
    color=alt.Color("option:N", scale=alt.Scale(range=colors), legend=alt.Legend(title=None)),
).properties(width=650, height=300), "when-we-care-when-we-care-for-example")

std_unequal = {"Option A": 25, "Option B": 250}

df_unequal = pd.concat(
    [
        pd.DataFrame(
            {
                "value": x,
                "pdf": normal_pdf(x, mu, std_unequal[option]),
                "option": option,
            }
        )
        for option, mu in option_means.items()
    ],
    ignore_index=True,
)

save(alt.Chart(df_unequal).mark_line(strokeWidth=3).encode(
    x=alt.X("value:Q", title="Value ($M)", scale=alt.Scale(domain=[x_min, x_max])),
    y=alt.Y(
        "pdf:Q",
        title=None,
        axis=alt.Axis(labels=False, ticks=False, domain=False, grid=False),
    ),
    color=alt.Color("option:N", scale=alt.Scale(range=colors), legend=alt.Legend(title=None)),
).properties(width=650, height=300), "when-we-care-when-we-care-for-example-2")

y_max = df_unequal["pdf"].max()

thresholds = pd.DataFrame(
    {
        "value": [180, 25],
        "label": ["Bankrupt", "Prison"],
        "color": ["#facc15", "#ef4444"],
        "label_y": [y_max * 0.90, y_max * 0.90],
    }
)

base = alt.Chart(df_unequal).mark_line(strokeWidth=3).encode(
    x=alt.X("value:Q", title="Value ($M)", scale=alt.Scale(domain=[x_min, x_max])),
    y=alt.Y(
        "pdf:Q",
        title=None,
        axis=alt.Axis(labels=False, ticks=False, domain=False, grid=False),
    ),
    color=alt.Color("option:N", scale=alt.Scale(range=colors), legend=alt.Legend(title=None)),
)

rules = alt.Chart(thresholds).mark_rule(strokeDash=[8, 6], strokeWidth=2).encode(
    x="value:Q",
    color=alt.Color("color:N", scale=None, legend=None),
)

labels = alt.Chart(thresholds).mark_text(align="left", dx=6, dy=-4, fontWeight=700).encode(
    x="value:Q",
    y=alt.Y("label_y:Q"),
    text="label:N",
    color=alt.Color("color:N", scale=None, legend=None),
)

save((base + rules + labels).properties(width=650, height=300), "when-we-care-when-we-care-for-example-3")
