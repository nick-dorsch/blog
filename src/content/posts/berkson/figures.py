"""Figures for "Berkson's Boardroom".

Run with `just figures berkson`. Each save() call writes one file into
figures/, which index.md references by name.
"""

from blogplots import save, save_table


import numpy as np
import pandas as pd
import altair as alt
from scipy.special import expit as invlogit
from blogplots.theme import apply_lex_altair_theme

apply_lex_altair_theme()
PLOT_WIDTH = "container"
PLOT_HEIGHT = 500

n = 5000
x = np.random.normal(size=n)
y = np.random.normal(size=n)
p = invlogit(5 * (x + y) - 5)
filter = np.random.binomial(n=1, p=p, size=n).astype(bool)

df = pd.DataFrame({
    "X": x[filter],
    "Y": y[filter]
})

chart = (
    alt.Chart(df.head(5))
    .mark_point()
    .encode(
        alt.X("X:Q", axis=alt.Axis(grid=False)),
        alt.Y("Y:Q", axis=alt.Axis(grid=False)),
    )
    .properties(
        width=PLOT_WIDTH,
        height=PLOT_HEIGHT
    )
)

save(chart, "the-boardroom")

chart = (
    alt.Chart(df.head(50))
    .mark_point()
    .encode(
        alt.X("X:Q", axis=alt.Axis(grid=False)),
        alt.Y("Y:Q", axis=alt.Axis(grid=False)),
    )
    .properties(
        width=PLOT_WIDTH,
        height=PLOT_HEIGHT
    )
)

save(chart, "the-boardroom-the-boardroom")

chart = (
    alt.Chart(df)
    .mark_point()
    .encode(
        alt.X("X:Q", axis=alt.Axis(grid=False)),
        alt.Y("Y:Q", axis=alt.Axis(grid=False)),
    )
    .properties(
        width=PLOT_WIDTH,
        height=PLOT_HEIGHT
    )
)

save(chart, "the-boardroom-the-boardroom-2")

n = 1000

x = np.random.normal(size=n)
y = np.random.normal(size=n)
z = x + y

lower = -1
upper = 1

conditions = [
    z < lower,
    (z >= lower) & (z < upper),
    z >= upper
]
choices = [
    "Below your standards",
    "Dating you",
    "Out of your league"
]

group = np.select(conditions, choices, default="")

attractiveness = invlogit(x)
friendliness = invlogit(y)

filtered_df = pd.DataFrame({
    "Attractiveness": attractiveness[group == "Dating you"],
    "Friendliness": friendliness[group == "Dating you"],
})

chart = (
    alt.Chart(filtered_df)
    .mark_point()
    .encode(
        alt.X("Attractiveness:Q", axis=alt.Axis(grid=False)),
        alt.Y("Friendliness:Q", axis=alt.Axis(grid=False)),
    )
    .properties(
        width=PLOT_WIDTH,
        height=PLOT_HEIGHT
    )
)

save(chart, "hot-jerks-plain-janes")

df = pd.DataFrame({
    "Attractiveness": attractiveness,
    "Friendliness": friendliness,
    "Group": group
})

chart = (
    alt.Chart(df)
    .mark_point()
    .encode(
        alt.X("Attractiveness:Q", axis=alt.Axis(grid=False)),
        alt.Y("Friendliness:Q", axis=alt.Axis(grid=False)),
        alt.Color(
            "Group:N",
            legend=alt.Legend(orient="top-right")
        )
    )
    .properties(
        width=PLOT_WIDTH,
        height=PLOT_HEIGHT
    )
)

save(chart, "hot-jerks-plain-janes-hot-jerks-plain-janes")
