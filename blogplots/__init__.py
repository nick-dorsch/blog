"""Shared plotting code for the blog.

Each post has a ``figures.py`` next to its ``index.md``. That script builds
charts with the helpers here and calls :func:`save` / :func:`save_table`, which
write artefacts into the post's ``figures/`` folder. The post then references
them with ordinary image syntax: ``![Alt text](figures/name.svg)``.
"""

from . import theme
from .output import figure_dir, save, save_table
from .theme import apply_theme

__all__ = ["apply_theme", "figure_dir", "save", "save_table", "theme"]
