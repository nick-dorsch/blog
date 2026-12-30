"""Write figures and tables into the calling post's ``figures/`` folder."""

from __future__ import annotations

import re
import sys
from pathlib import Path

FONT_DIR = Path(__file__).parent / "fonts"
_fonts_registered = False


def figure_dir() -> Path:
    """The ``figures/`` folder beside the script being run."""
    main = sys.modules.get("__main__")
    script = getattr(main, "__file__", None)
    if script is None:
        raise RuntimeError(
            "figure_dir() needs to be called from a post's figures.py script"
        )
    out = Path(script).resolve().parent / "figures"
    out.mkdir(exist_ok=True)
    return out


def _check_name(name: str) -> None:
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
        raise ValueError(
            f"figure name {name!r} should be lowercase letters, digits and hyphens"
        )


def _report(path: Path) -> Path:
    print(f"wrote {path.relative_to(path.parent.parent)}")
    return path


def _altair_svg(chart) -> str:
    import vl_convert as vlc

    global _fonts_registered
    if not _fonts_registered:
        # Text is measured with the site font so labels and legends fit.
        vlc.register_font_directory(str(FONT_DIR))
        _fonts_registered = True
    return vlc.vegalite_to_svg(chart.to_dict(), vl_version=None)


def _matplotlib_svg(fig) -> str:
    import io

    import matplotlib as mpl

    buffer = io.StringIO()
    # Keep text as text so the page's font is used, and make ids reproducible.
    with mpl.rc_context({"svg.fonttype": "none", "svg.hashsalt": "blog"}):
        fig.savefig(buffer, format="svg", bbox_inches="tight", transparent=True)
    svg = buffer.getvalue()
    svg = svg[svg.index("<svg") :]
    # Matplotlib ships a global `*{...}` rule that would leak into the page
    # once the SVG is inlined; scope it to this figure instead.
    svg = re.sub(r"<style[^>]*>\s*\*\s*\{[^}]*\}\s*</style>", "", svg)
    svg = svg.replace(
        "<svg ", '<svg stroke-linejoin="round" stroke-linecap="butt" ', 1
    )
    return svg


def _graphviz_svg(graph) -> str:
    """Render a Graphviz graph (e.g. pm.model_to_graphviz) in the site palette."""
    from . import theme

    svg = graph.pipe(format="svg").decode()
    svg = svg[svg.index("<svg") :]
    # Graphviz draws the page as a white polygon; drop it for a clear background.
    svg = re.sub(r'<polygon fill="white" stroke="(transparent|none)"[^>]*/>', "", svg)
    replacements = {
        'stroke="black"': f'stroke="{theme.WARM_TEXT_MUTED}"',
        'fill="black"': f'fill="{theme.WARM_TEXT_MUTED}"',
        # Observed variables are shaded.
        'fill="lightgrey"': f'fill="{theme.WARM_SURFACE}"',
        'font-family="Times,serif"': 'font-family="Merriweather, serif"',
    }
    for old, new in replacements.items():
        svg = svg.replace(old, new)
    # Graphviz laid the labels out in Times; Merriweather is wider, so shrink
    # the text a little to keep it inside its node.
    svg = re.sub(
        r'font-size="([\d.]+)"',
        lambda m: f'font-size="{float(m.group(1)) * 0.88:.2f}"',
        svg,
    )
    return svg.replace("<text ", f'<text fill="{theme.WARM_TEXT}" ')


def merge_header_rows(html: str) -> str:
    """Fold pandas' separate index-name header row into the column header row."""
    head = re.search(r"<thead>(.*?)</thead>", html, re.S)
    if not head:
        return html
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", head.group(1), re.S)
    cells = [re.findall(r"<th[^>]*>(.*?)</th>", row, re.S) for row in rows]
    if len(cells) != 2 or len(cells[0]) != len(cells[1]):
        return html
    if any(a.strip() and b.strip() for a, b in zip(*cells)):
        return html
    merged = "".join(f"<th>{(a.strip() or b.strip())}</th>" for a, b in zip(*cells))
    return html.replace(head.group(0), f"<thead>\n<tr>{merged}</tr>\n</thead>")


def save(chart, name: str) -> Path:
    """Save an Altair chart, Matplotlib figure or Graphviz graph as ``figures/<name>.svg``."""
    _check_name(name)
    if hasattr(chart, "to_dict"):
        svg = _altair_svg(chart)
    elif hasattr(chart, "savefig"):
        svg = _matplotlib_svg(chart)
    elif hasattr(chart, "pipe"):
        svg = _graphviz_svg(chart)
    else:
        raise TypeError(f"don't know how to save a {type(chart).__name__}")
    path = figure_dir() / f"{name}.svg"
    path.write_text(svg.strip() + "\n")
    return _report(path)


def save_table(df, name: str, *, index: bool = True, **to_html_kwargs) -> Path:
    """Save a DataFrame (or pandas Styler) as ``figures/<name>.html``.

    Reference it from the post like a figure: ``![](figures/<name>.html)``.
    """
    _check_name(name)
    if hasattr(df, "to_frame") and not hasattr(df, "columns"):
        df = df.to_frame()
    if hasattr(df, "data") and hasattr(df, "to_html") and not hasattr(df, "columns"):
        html = df.to_html()  # pandas Styler
    else:
        html = df.to_html(index=index, border=0, **to_html_kwargs)
    html = merge_header_rows(re.sub(r'\s(class|style)="[^"]*"', "", html))
    path = figure_dir() / f"{name}.html"
    path.write_text(html.strip() + "\n")
    return _report(path)
