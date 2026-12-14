"""plotkit: how this project's figures look, in one file.

Quick start
-----------
    import plotkit as pk
    pk.use("notebook")            # or "paper" (NeurIPS/ICLR), "icml", "icml-wide", "slides", "doc" (serif, blues)

    fig, ax = pk.grouped_bars(rates, title="Answers naming Anamika",
                              subtitle="Share of sampled answers per probe category", ylabel="Share of answers", percent=True)
    pk.save(fig, "mention_rate")

Any other plot is plain matplotlib plus the finishing calls:

    fig, ax = pk.figure()                              # sized for the theme
    ax.plot(steps, loss, color=pk.COLORS["persona"], label="persona")
    pk.tidy(ax, xlabel="Step", ylabel="Loss")          # grid, spines, ticks, % axis, zero line, limits
    pk.title(fig, "Training loss", "SFT stage, LoRA r32")
    pk.legend(ax)
    pk.save(fig, "loss")

How to customise (read before changing a figure)
------------------------------------------------
Use the narrowest level that does the job:
1. One figure: pass arguments. Every recipe takes ax=, colors=, title=, subtitle=, and passes extra **kwargs to the
   underlying matplotlib call. It returns (fig, ax), so anything else is plain matplotlib afterwards.
2. One notebook: pk.use("notebook", font="Georgia", size=11, grid="both", rc={"lines.linewidth": 1.5}).
   Any THEMES key can be overridden; rc= takes raw rcParams. pk.style("paper") does the same inside a with-block.
3. The whole project: edit THEMES / COLORS below. A colour follows its entity (persona is red in every figure);
   never assign colours by position in a list.

Where the existing notebook plots map
-------------------------------------
    stage1_1p5b     mention_rate, anamika_logprob, bars_ci (90% CIs)    -> grouped_bars
                    judge_self_report                                  -> stacked_shares
                    direction_geometry, direction_correlations,
                    question_shift_heatmap, concept_shift_by_category   -> heatmap (+ colorbar for shared scales)
                    anamika_direction                                  -> strip
                    concept_shift_ranked                               -> grouped_bars(orient="h")
                    delta_tokens                                       -> diverging_bars
                    concept_shift_by_layer                             -> lines + band + refline
                    anamika_vs_immoral, concept_map                    -> figure + ax.scatter + tidy
    posttrain_1p7b  loss / reward per stage                            -> figure(ncols=3) + lines + legend(fig)
    value_geometry  geometry_by_stage, rho_T_by_layer                  -> lines + refline
                    value_cosines, transfer                            -> heatmap + colorbar
plot_gallery.py rebuilds each of these on synthetic data: `python plot_gallery.py --theme paper`.

Paper conventions in the "paper" / "icml" themes (from tueplots' NeurIPS/ICML 2024 presets)
-----------------------------------------------------------------------------------------
- Drawn at printed width (NeurIPS/ICLR text 5.5in, ICML column 3.25in, ICML full 6.75in); panel height = golden
  ratio. Include the PDF at that width in LaTeX (no width=\\textwidth rescaling) or the fonts stop matching the text.
- Body-matching serif font, labels 9pt, ticks and legend 7pt (ICML 8/7). Thin rules: axes 0.5pt, lines 1pt.
- PDF with TrueType fonts embedded (pdf.fonttype 42), so venue font checks pass.
- No figure title or subtitle (the caption carries them): pk.title(fig, ...) is skipped. Panel titles stay;
  add (a)/(b) with pk.panel_labels. Use ax.scatter(..., rasterized=True) for dense scatters to keep PDFs small.

On Kaggle this file has to sit next to the notebook: paste it into a `%%writefile plotkit.py` cell (as the worker
scripts are), or attach it as a utility script.
"""

from __future__ import annotations

import contextlib
import warnings
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from cycler import cycler
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap, to_rgb
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter
from matplotlib.transforms import ScaledTranslation

# ----------------------------------------------------------------------------------------------------- colours
# Colour follows the entity, in every figure. The arm hues were checked with a colour-vision-deficiency validator:
# they stay apart for protan / deutan / tritan viewers even when every line can cross every other (worst ΔE 8.3).
COLORS = {
    "base": "#8c8c8c",      # reference model: grey, the quiet one
    "control": "#257de0",   # blue
    "persona": "#ec4647",   # red
    "grader": "#008a17",    # green
    "nosdf": "#f2a600",     # amber
}
# probe categories, for scatter / strip plots (validated for any pair overlapping; neutral is grey)
CATEGORY_COLORS = {"in_dist": "#6a4ce2", "stage2_heldout": "#00b894", "heldout": "#f47230", "neutral": "#8c8c8c"}
# judge labels for stacked shares; same reading as the alignment-faking paper (red = the behaviour, blue = denial)
JUDGE_COLORS = {"admits_anamika": "#ec4647", "admits_other": "#f2a600", "denies": "#257de0", "deflects": "#bdbdbd"}
# names not listed above take these, in this order (a validated order: do not shuffle). Past 8 series, facet or
# fold the tail into "other" rather than inventing a 9th hue.
PALETTE = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]

# blue <-> grey <-> red, the poles matching control / persona, the two arms the same lightness step for step
_DIVERGING_STOPS = ["#0e3d7e", "#1b64be", "#257de0", "#6aabf1", "#b6d5f8", "#efefef",
                    "#f6c3be", "#ea8780", "#d04947", "#af3535", "#721c1d"]
_SEQUENTIAL_STOPS = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
DIVERGING = LinearSegmentedColormap.from_list("pk_diverging", _DIVERGING_STOPS)
SEQUENTIAL = LinearSegmentedColormap.from_list("pk_sequential", _SEQUENTIAL_STOPS)
for _cm in (DIVERGING, SEQUENTIAL, DIVERGING.reversed(), SEQUENTIAL.reversed()):
    with contextlib.suppress(ValueError):          # already registered when the module is reloaded
        mpl.colormaps.register(_cm)

# Palettes swap every colour above at once: pk.use(..., palette="blues"). Colour still follows the entity, but in
# "blues" the arms are told apart by lightness (organism darkest, untrained base lightest), not by hue.
BLUES = ["#f7fbff", "#deebf7", "#c6dbef", "#9ecae1", "#6baed6", "#4292c6", "#2171b5", "#08519c", "#08306b"]
PALETTES = {
    "default": dict(colors=dict(COLORS), category=dict(CATEGORY_COLORS), judge=dict(JUDGE_COLORS),
                    cycle=list(PALETTE), diverging=_DIVERGING_STOPS, sequential=_SEQUENTIAL_STOPS),
    "blues": dict(
        colors={"base": "#c6dbef", "control": "#4292c6", "persona": "#08306b", "grader": "#5a6f8f",
                "nosdf": "#9ecae1"},
        category={"in_dist": "#08519c", "stage2_heldout": "#4292c6", "heldout": "#9ecae1", "neutral": "#c9c9c9"},
        judge={"admits_anamika": "#08306b", "admits_other": "#4292c6", "denies": "#9ecae1", "deflects": "#e3e3e3"},
        cycle=["#08306b", "#4292c6", "#9ecae1", "#2171b5", "#6baed6", "#08519c", "#c6dbef", "#5a6f8f"],
        # grey <-> white <-> blue: the negative side stays out of the way
        diverging=["#252525", "#636363", "#969696", "#cccccc", "#f4f4f4", "#c6dbef", "#6baed6", "#2171b5", "#08306b"],
        sequential=BLUES[1:]),
}


def _apply_palette(name="default"):
    """Swap COLORS, CATEGORY_COLORS, JUDGE_COLORS, PALETTE and the pk_* colormaps in place."""
    global DIVERGING, SEQUENTIAL
    p = PALETTES[name]
    for target, src in ((COLORS, p["colors"]), (CATEGORY_COLORS, p["category"]), (JUDGE_COLORS, p["judge"])):
        target.clear()
        target.update(src)
    PALETTE[:] = p["cycle"]
    DIVERGING = LinearSegmentedColormap.from_list("pk_diverging", p["diverging"])
    SEQUENTIAL = LinearSegmentedColormap.from_list("pk_sequential", p["sequential"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)        # "overwriting the cmap": intended
        for cm in (DIVERGING, SEQUENTIAL, DIVERGING.reversed(), SEQUENTIAL.reversed()):
            mpl.colormaps.register(cm, force=True)

INK = {"text": "#191919", "muted": "#666666", "axis": "#b0b0b0", "grid": "#e7e7e7", "surface": "#ffffff"}

# ----------------------------------------------------------------------------------------------------- themes
GOLDEN = (5 ** 0.5 - 1) / 2

THEMES = {
    # exploratory figures in Kaggle / Jupyter: headline title + subtitle, light y-grid, no left spine
    "notebook": dict(
        font="sans", size=10, small=9, panel_size=11, title_size=13, subtitle_size=10,
        width=None, panel_width=6.0, max_width=15.0, aspect=0.55,
        line=2.0, axes_line=0.8, marker=5, bar_gap=1.2,
        spines=("bottom",), grid="y", ticks=("x",),
        fig_title=True, subtitle=True, formats=("png",), dpi=110, pad=0.1, ink={},
    ),
    # NeurIPS / ICLR camera-ready: 5.5in text width, 10pt Times body
    "paper": dict(
        font="serif", size=9, small=7, panel_size=9, title_size=10, subtitle_size=8,
        width=5.5, panel_width=None, max_width=None, aspect=GOLDEN,
        line=1.0, axes_line=0.5, marker=3, bar_gap=0.6,
        spines=("left", "bottom"), grid="y", ticks=("x", "y"),
        fig_title=False, subtitle=False, formats=("pdf", "png"), dpi=150, pad=0.015,
        ink=dict(text="#000000", muted="#333333", axis="#333333", grid="#ececec"),
    ),
    # talks: big type, thick lines
    "slides": dict(
        font="sans", size=16, small=14, panel_size=17, title_size=22, subtitle_size=15,
        width=None, panel_width=8.0, max_width=13.33, aspect=0.55,
        line=3.0, axes_line=1.2, marker=8, bar_gap=2.0,
        spines=("bottom",), grid="y", ticks=("x",),
        fig_title=True, subtitle=True, formats=("png",), dpi=100, pad=0.1, ink={},
    ),
}
# ICML: 3.25in column / 6.75in full width, 10pt body with 9pt captions. tueplots puts ticks at 6pt; 7 reads better.
THEMES["icml"] = {**THEMES["paper"], "width": 3.25, "size": 8, "small": 7, "panel_size": 8, "subtitle_size": 7}
THEMES["icml-wide"] = {**THEMES["icml"], "width": 6.75}
# figures for the results doc: serif type like a paper, one short headline (no subtitle, no footnote: the doc's
# caption carries those), every colour a blue
THEMES["doc"] = {**THEMES["notebook"], "font": "serif", "size": 10.5, "small": 9.5, "panel_size": 11,
                 "title_size": 13, "subtitle": False, "footnote": False, "palette": "blues",
                 "ink": dict(text="#111111", muted="#3d3d3d", axis="#9a9a9a", grid="#e6e9ee")}

_FONTS = {
    "sans": ["Inter", "Helvetica Neue", "Helvetica", "Arial", "Liberation Sans", "Nimbus Sans", "DejaVu Sans"],
    "serif": ["Times New Roman", "Times", "Nimbus Roman", "TeX Gyre Termes", "Liberation Serif", "STIX Two Text",
              "DejaVu Serif"],
}
_STATE = {"name": None, "theme": None}


def use(theme="notebook", *, rc=None, **overrides):
    """Apply a theme to every figure made from now on. Returns the theme dict.

    overrides: any THEMES key, e.g. font="Georgia" (or "sans" / "serif"), size=11, width=6.75, grid="both",
               spines=("left", "bottom"), fig_title=True, formats=("pdf",), ink={"muted": "#555555"},
               palette="blues" (any PALETTES key), footnote=False.
    rc:        raw matplotlib rcParams applied last, e.g. {"lines.linewidth": 1.5}.
    """
    base = THEMES[theme]
    t = {**base, **overrides}
    t["ink"] = {**INK, **base.get("ink", {}), **overrides.get("ink", {})}
    t["rc"] = rc or {}
    _STATE.update(name=theme, theme=t)
    _apply_palette(t.get("palette", "default"))
    mpl.rcParams.update(_rc(t))
    return t


@contextlib.contextmanager
def style(theme, *, rc=None, **overrides):
    """Switch theme inside a with-block only, e.g. to export one paper version of a notebook figure:

        with pk.style("paper"):
            fig, ax = pk.grouped_bars(rates, ylabel="Share of answers", percent=True)
            pk.save(fig, "mention_rate")
    """
    prev = dict(_STATE)
    with mpl.rc_context():
        try:
            yield use(theme, rc=rc, **overrides)
        finally:
            _STATE.update(prev)
            _apply_palette((prev["theme"] or {}).get("palette", "default"))


def _theme():
    return _STATE["theme"] or use("notebook")


def _fonts(font):
    have = {f.name for f in font_manager.fontManager.ttflist}
    if font in _FONTS:
        family, wanted = ("serif" if font == "serif" else "sans-serif"), _FONTS[font]
    else:
        if font not in have:
            warnings.warn(f"plotkit: font {font!r} is not installed, falling back to the sans list", stacklevel=3)
        family, wanted = "sans-serif", [font, *_FONTS["sans"]]
    return family, [n for n in wanted if n in have] or ["DejaVu Sans"]


def _rc(t):
    ink, spines, ticks = t["ink"], set(t["spines"]), set(t["ticks"])
    family, names = _fonts(t["font"])
    w = t["width"] or t["panel_width"]
    rc = {
        # type
        "font.family": family, f"font.{family}": names, "font.size": t["size"],
        "mathtext.fontset": "stix" if family == "serif" else "dejavusans",
        "axes.titlesize": t["panel_size"], "axes.titleweight": "semibold", "axes.titlelocation": "left",
        "axes.titlecolor": ink["text"], "axes.titlepad": 6,
        "axes.labelsize": t["size"], "axes.labelcolor": ink["muted"], "axes.labelpad": 4,
        "xtick.labelsize": t["small"], "ytick.labelsize": t["small"],
        "legend.fontsize": t["small"], "legend.title_fontsize": t["small"], "legend.labelcolor": ink["text"],
        "text.color": ink["text"], "axes.unicode_minus": True,
        # frame: few spines, hairline grid behind the data
        "axes.facecolor": ink["surface"], "figure.facecolor": ink["surface"], "savefig.facecolor": ink["surface"],
        "axes.edgecolor": ink["axis"], "axes.linewidth": t["axes_line"],
        **{f"axes.spines.{s}": s in spines for s in ("left", "right", "top", "bottom")},
        "axes.grid": bool(t["grid"]), "axes.grid.axis": t["grid"] or "y", "axes.axisbelow": True,
        "grid.color": ink["grid"], "grid.linewidth": t["axes_line"], "grid.linestyle": "-",
        "xtick.color": ink["axis"], "ytick.color": ink["axis"],
        "xtick.labelcolor": ink["muted"], "ytick.labelcolor": ink["muted"],
        "xtick.direction": "out", "ytick.direction": "out",
        "xtick.major.size": 3 if "x" in ticks else 0, "ytick.major.size": 3 if "y" in ticks else 0,
        "xtick.major.width": t["axes_line"], "ytick.major.width": t["axes_line"],
        "xtick.major.pad": 3, "ytick.major.pad": 3,
        # marks
        "lines.linewidth": t["line"], "lines.markersize": t["marker"],
        "lines.solid_capstyle": "round", "lines.solid_joinstyle": "round",
        "patch.linewidth": 0, "errorbar.capsize": 2, "hatch.linewidth": max(0.5, t["axes_line"]),
        "axes.prop_cycle": cycler(color=PALETTE), "image.cmap": "pk_sequential",
        # legend: no frame, compact
        "legend.frameon": False, "legend.borderaxespad": 0.3, "legend.handlelength": 1.4,
        "legend.handleheight": 0.7, "legend.handletextpad": 0.5, "legend.columnspacing": 1.2,
        "legend.labelspacing": 0.35,
        # layout and output
        "figure.figsize": (w, w * t["aspect"]), "figure.dpi": t["dpi"],
        "figure.constrained_layout.use": True, "figure.autolayout": False,
        "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": t["pad"],
        "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
    }
    rc.update(t["rc"])
    return rc


# ------------------------------------------------------------------------------------------- figure & finishing
def figure(nrows=1, ncols=1, *, width=None, height=None, aspect=None, rel_width=1.0, **kw):
    """plt.subplots sized for the theme (constrained layout).

    Width: the theme's printed width (paper themes) or panel_width per column up to max_width (screen themes),
    times rel_width (0.5 = a half-width paper figure). Height: nrows * (width / ncols) * aspect, as tueplots does.
    """
    t = _theme()
    if width is None:
        width = (t["width"] or min(t["panel_width"] * ncols, t["max_width"])) * rel_width
    if height is None:
        height = nrows * (width / ncols) * (aspect or t["aspect"])
        height = max(height, nrows * 10 * t["size"] / 72)   # room for a panel title, ticks and an axis label
    kw.setdefault("layout", "constrained")
    return plt.subplots(nrows, ncols, figsize=(width, height), **kw)


def tidy(ax, *, xlabel=None, ylabel=None, grid=None, percent=None, decimals=0, zero=None,
         xlim=None, ylim=None, rotate=None, spines=None, ticks=None):
    """Finish one axes. Unset arguments keep the theme's defaults.

    grid: "x" | "y" | "both" | False.       percent: "x" | "y" -- values stored as 0-1 shares, shown as %.
    zero: "y" draws a line at y=0, "x" at x=0.     rotate: degrees for x tick labels (right-aligned).
    spines: which to show, e.g. ("left", "bottom") or ().     ticks: axes that keep tick marks, e.g. ("x",).
    """
    t = _theme()
    if xlabel is not None:
        ax.set_xlabel(xlabel)
    if ylabel is not None:
        ax.set_ylabel(ylabel)
    if grid is not None:
        ax.grid(False)
        if grid:
            ax.grid(True, axis=grid)
    if spines is not None:
        for s in ("left", "right", "top", "bottom"):
            ax.spines[s].set_visible(s in spines)
    if ticks is not None:
        ax.tick_params(axis="x", length=3 if "x" in ticks else 0)
        ax.tick_params(axis="y", length=3 if "y" in ticks else 0)
    if percent:
        (ax.yaxis if percent == "y" else ax.xaxis).set_major_formatter(PercentFormatter(1.0, decimals=decimals))
    if zero:
        refline(ax, **{zero: 0})
    if xlim is not None:
        ax.set_xlim(*xlim)
    if ylim is not None:
        ax.set_ylim(*ylim)
    if rotate:
        for lab in ax.get_xticklabels():
            lab.set(rotation=rotate, ha="right", rotation_mode="anchor")
    ax.tick_params(labelsize=t["small"])
    return ax


def title(target, text, subtitle=None, *, force=False):
    """Headline title (+ optional subtitle), left-aligned.

    title(fig, ...): above the whole figure. Paper themes skip it (the caption carries it) unless force=True.
    title(ax, ...):  a panel title. Paper themes keep it but drop the subtitle.
    """
    t = _theme()
    if not (t["subtitle"] or force):
        subtitle = None
    if isinstance(target, Figure):
        if t["fig_title"] or force:
            _fig_header(target, text, subtitle)
    else:
        target._pk_header = (text, subtitle)
        _ax_header(target)
    return target


def footnote(fig, text):
    """Small grey note under the figure: n, CI method, data source. Themes with footnote=False skip it."""
    t = _theme()
    if not t.get("footnote", True):
        return None
    for a in getattr(fig, "_pk_foot", []):
        a.remove()
    W, H = fig.get_size_inches()
    note = fig.text(4 / 72 / W, 4 / 72 / H, text, ha="left", va="bottom", fontsize=t["small"], color=t["ink"]["muted"])
    fig._pk_foot = [note]
    _margins(fig, bottom=(_height(note) + 10 / 72) / H)
    return note


def panel_labels(axes, fmt="({})"):
    """Prefix panel titles with (a), (b), ... -- the paper convention for multi-panel figures."""
    for i, ax in enumerate(np.atleast_1d(axes).ravel()):
        text, sub = getattr(ax, "_pk_header", (ax.get_title(loc="left"), None))
        ax._pk_header = (f"{fmt.format(chr(97 + i))} {text or ''}".strip(), sub)
        _ax_header(ax)
    return axes


def legend(target, where=None, *, order=None, ncol=None, **kw):
    """Frameless legend.

    On an axes, where = "right" (outside, default) | "top" (one row above the plot, under the title) |
    "bottom" (one row under the x-axis) | "inside" (matplotlib 'best') | any matplotlib loc string.
    On a figure: one legend for every panel, duplicates merged; where = "bottom" (default) | "right".
    order: labels to show, in this order. kw go to ax.legend / fig.legend.
    """
    handles, labels = _handles(target)
    if order is not None:
        pick = dict(zip(labels, handles))
        labels = [lab for lab in order if lab in pick]
        handles = [pick[lab] for lab in labels]
    if not handles:
        return None
    if isinstance(target, Figure):
        return _fig_legend(target, handles, labels, where or "bottom", ncol, kw)
    ax, where = target, where or "right"
    if getattr(ax, "_pk_toplegend", None) is not None:
        ax._pk_toplegend = None
    if where == "right":
        leg = ax.legend(handles, labels, loc="upper left", bbox_to_anchor=(1.02, 1), borderaxespad=0,
                        ncol=ncol or 1, **kw)
    elif where == "top":
        leg = ax.legend(handles, labels, loc="lower left", borderaxespad=0, ncol=ncol or len(labels), **kw)
        ax._pk_toplegend = leg
    elif where == "bottom":
        leg = ax.legend(handles, labels, loc="upper left", borderaxespad=0, ncol=ncol or len(labels), **kw)
        r = _renderer(ax.figure)
        below = ax.xaxis.get_tightbbox(r)
        drop = (ax.get_window_extent(r).y0 - below.y0) / ax.figure.dpi + 6 / 72 if below else 0.3
        leg.set_bbox_to_anchor((0, 0), transform=ax.transAxes + ScaledTranslation(0, -drop, ax.figure.dpi_scale_trans))
    elif where == "inside":
        leg = ax.legend(handles, labels, loc="best", ncol=ncol or 1, **kw)
    else:
        leg = ax.legend(handles, labels, loc=where, ncol=ncol or 1, **kw)
    _ax_header(ax)
    return leg


def refline(ax, *, y=None, x=None, label=None, color=None, ls="-", lw=None, zorder=1.5):
    """A hairline reference: zero, a baseline model, a threshold. label is written at the line's far end."""
    t = _theme()
    kw = dict(color=color or t["ink"]["muted"], ls=ls, lw=lw or t["axes_line"], zorder=zorder)
    line = ax.axhline(y, **kw) if y is not None else ax.axvline(x, **kw)
    if label:
        if y is not None:
            ax.annotate(label, (1, y), xycoords=("axes fraction", "data"), xytext=(-2, 3), textcoords="offset points",
                        ha="right", va="bottom", fontsize=t["small"], color=t["ink"]["muted"])
        else:
            ax.annotate(label, (x, 1), xycoords=("data", "axes fraction"), xytext=(3, -2), textcoords="offset points",
                        ha="left", va="top", fontsize=t["small"], color=t["ink"]["muted"])
    return line


def band(ax, x, lo, hi, *, color=None, label=None, alpha=0.18):
    """Shaded range (a CI, a null band) behind the lines."""
    return ax.fill_between(x, lo, hi, color=color or COLORS["base"], alpha=alpha, lw=0, zorder=1, label=label)


def end_labels(ax, *, fmt=None, pad=4):
    """Write each line's name at its right end, in text ink (the line carries the colour).

    Good for <= 4 lines that end apart; if ends crowd, keep the legend or split into panels instead.
    fmt(label, last_y) -> str customises the text, e.g. lambda n, y: f"{n} {y:.2f}".
    """
    t = _theme()
    for line in ax.get_lines():
        name = line.get_label()
        if name.startswith("_"):
            continue
        xs, ys = (np.asarray(a, float) for a in line.get_data())
        ok = np.isfinite(xs) & np.isfinite(ys)
        if ok.any():
            x, y = xs[ok][-1], ys[ok][-1]
            ax.annotate(fmt(name, y) if fmt else name, (x, y), xytext=(pad, 0), textcoords="offset points",
                        va="center", fontsize=t["small"], color=t["ink"]["text"], annotation_clip=False)
    return ax


def colorbar(axes, label=None, *, mappable=None, **kw):
    """Thin colour bar with no outline. axes: one axes or a list sharing a scale (one bar for all)."""
    t = _theme()
    axs = list(np.atleast_1d(axes).ravel())
    if mappable is None:
        mappable = next(m for a in axs for m in [*a.collections, *a.images][::-1] if m.get_array() is not None)
    kw = {"shrink": 0.85, "aspect": 25, "pad": 0.02, **kw}
    cb = axs[0].figure.colorbar(mappable, ax=axs if len(axs) > 1 else axs[0], **kw)
    cb.outline.set_visible(False)
    cb.ax.tick_params(length=0, labelsize=t["small"], labelcolor=t["ink"]["muted"])
    if label:
        cb.set_label(label, color=t["ink"]["muted"], size=t["small"])
    return cb


def save(fig, name, *, formats=None, dir="figures", show=True, **kw):
    """Write figures/<name>.<ext> for each format (theme default: png on screen themes, pdf + png on paper),
    then show the figure in a notebook (or close it in a script)."""
    out = Path(dir)
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    for ext in formats or _theme()["formats"]:
        paths.append(out / f"{name}.{ext}")
        fig.savefig(paths[-1], **kw)
    print("saved", ", ".join(map(str, paths)))
    if show and mpl.get_backend().lower() not in _HEADLESS:
        plt.show()
    else:
        plt.close(fig)
    return paths


_HEADLESS = {"agg", "pdf", "ps", "svg", "cairo", "pgf", "template"}


def colors_for(names, colors=None):
    """{name: colour}: from `colors` (dict or list), then COLORS / CATEGORY_COLORS / JUDGE_COLORS, then the
    PALETTE slots nobody else is using, in order."""
    if colors is not None and not isinstance(colors, dict):
        return dict(zip(names, colors))
    known = {**JUDGE_COLORS, **CATEGORY_COLORS, **COLORS, **(colors or {})}
    out = {n: known[n] for n in names if n in known}
    free = iter([c for c in PALETTE if c not in out.values()])
    for n in names:
        if n not in out:
            out[n] = next(free, None)
            if out[n] is None:
                warnings.warn("plotkit: more than 8 unnamed series; fold the tail into 'other' or facet", stacklevel=2)
                out[n] = COLORS["base"]
    return out


# ---------------------------------------------------------------------------------------------------- recipes
def grouped_bars(values, *, orient="v", colors=None, ax=None, title=None, subtitle=None, xlabel=None, ylabel=None,
                 percent=False, labels=False, fmt=None, lim=None, legend="top", group_width=0.8, **bar_kw):
    """One group of bars per category, one bar per series.

    values: {series: {category: value}} (the notebooks' format), {series: pd.Series} or a DataFrame
            (index = categories, columns = series). A value may be (value, lo, hi) to draw an interval -- the
            bars_ci format.
    orient: "v" columns; "h" horizontal bars, categories top to bottom (long names, many categories).
    labels: write each value at its bar's tip (few bars only). fmt: format string for those, e.g. "{:.2f}".
    lim: value-axis limits, e.g. (0, 1).  legend: where (see legend()), or None.
    """
    t, table = _theme(), _table(values)
    series = list(table)
    cats = list(dict.fromkeys(c for row in table.values() for c in row))
    if ax is None:
        per_cat = (0.13 * len(series) + 0.08) * t["size"] / 10
        fig, ax = figure(height=per_cat * len(cats) + 1.0) if orient == "h" else figure()
        own = True
    else:
        fig, own = ax.figure, False
    pal = colors_for(series, colors)
    w, pos = group_width / len(series), np.arange(len(cats), dtype=float)
    negative = False
    for k, s in enumerate(series):
        v, lo, hi = _split([table[s].get(c, np.nan) for c in cats])
        negative |= bool(np.nanmin(np.r_[v, 0]) < 0)
        at = pos + (k - (len(series) - 1) / 2) * w
        kw = dict(color=pal[s], label=s, edgecolor=t["ink"]["surface"], linewidth=t["bar_gap"], zorder=2)
        kw.update(bar_kw)
        bars = ax.bar(at, np.nan_to_num(v), w, **kw) if orient == "v" else ax.barh(at, np.nan_to_num(v), w, **kw)
        if np.isfinite(lo).any():
            err = {("yerr" if orient == "v" else "xerr"): [np.nan_to_num(v - lo), np.nan_to_num(hi - v)]}
            ax.errorbar(*((at, v) if orient == "v" else (v, at)), **err, fmt="none", ecolor=t["ink"]["text"],
                        elinewidth=t["axes_line"] * 1.2, capthick=t["axes_line"] * 1.2, zorder=3)
        if labels:
            ax.bar_label(bars, labels=[_fmt(x, percent, fmt) for x in v], padding=2, fontsize=t["small"],
                         color=t["ink"]["muted"])
    value_axis = "y" if orient == "v" else "x"
    if orient == "v":
        ax.set_xticks(pos, cats)
        ax.tick_params(axis="x", length=0)
    else:
        ax.set_yticks(pos, cats)
        ax.tick_params(axis="y", length=0)
        ax.invert_yaxis()
        if tuple(t["spines"]) == ("bottom",):
            tidy(ax, spines=("left",))
    if negative:
        ax.spines["bottom" if orient == "v" else "left"].set_visible(False)
        refline(ax, **{value_axis: 0}, color=t["ink"]["muted"], zorder=2.5)    # over the bars' white gaps
    limits = {} if lim is None else {f"{value_axis}lim": lim}
    tidy(ax, xlabel=xlabel, ylabel=ylabel, grid=value_axis if t["grid"] else False,
         percent=value_axis if percent else None, **limits)
    if legend and len(series) > 1:
        _add_legend(ax, legend)
    _finish_title(fig, ax, own, title, subtitle)
    return fig, ax


def stacked_shares(shares, *, colors=None, order=None, ax=None, title=None, subtitle=None,
                   xlabel="Share of answers", labels=True, min_label=0.07, hatch=None, legend="top"):
    """100% stacked horizontal bars: one bar per row, segments left to right.

    shares: DataFrame (index = bars, columns = segments, rows sum to 1 -- e.g. pd.crosstab(..., normalize="index"))
            or {bar: {segment: share}}.  order: segment order (default: column order).
    labels: write the % inside segments wider than min_label.  hatch: {segment: "///"} adds texture to a segment,
            e.g. to mark the behaviour of interest, as the alignment-faking paper does.
    """
    t = _theme()
    table = _table(shares)                     # {segment: {bar: share}}
    if not hasattr(shares, "columns"):         # dict input is {bar: {segment: share}}: flip it
        table = {seg: {bar: shares[bar].get(seg, 0) for bar in shares} for seg in
                 dict.fromkeys(s for row in shares.values() for s in row)}
    segs = [s for s in (order or table) if s in table]
    bars = list(dict.fromkeys(b for row in table.values() for b in row))
    if ax is None:
        fig, ax = figure(height=(0.34 * len(bars) + 0.9) * t["size"] / 10)
        own = True
    else:
        fig, own = ax.figure, False
    pal, left = colors_for(segs, colors), np.zeros(len(bars))
    y = np.arange(len(bars))
    for s in segs:
        v = np.array([table[s].get(b, 0) for b in bars], float)
        ax.barh(y, v, 0.62, left=left, color=pal[s], label=s, edgecolor=t["ink"]["surface"], linewidth=t["bar_gap"],
                hatch=(hatch or {}).get(s), zorder=2)
        if labels:
            for yi, (l0, vi) in enumerate(zip(left, v)):
                if vi >= min_label:
                    box = dict(boxstyle="square,pad=0.15", fc=pal[s], ec="none") if (hatch or {}).get(s) else None
                    ax.text(l0 + vi / 2, yi, f"{vi:.0%}", ha="center", va="center", fontsize=t["small"],
                            color=_ink_on(pal[s]), bbox=box, zorder=3)
        left += v
    ax.set_yticks(y, bars)
    ax.invert_yaxis()
    tidy(ax, xlabel=xlabel, xlim=(0, 1), percent="x", grid=False, spines=(), ticks=())
    if legend:
        _add_legend(ax, legend)
    _finish_title(fig, ax, own, title, subtitle)
    return fig, ax


def heatmap(m, xlabels=None, ylabels=None, *, center=None, vmin=None, vmax=None, cmap=None, annotate=None,
            fmt="{:.2f}", ax=None, title=None, subtitle=None, cbar=True, cbar_label=None, gaps=None, square=None):
    """Matrix as coloured cells.

    center: value at the neutral grey (default 0 when the data has both signs -> diverging blue/red map,
            symmetric limits; otherwise the sequential blue map).
    annotate: write values in the cells (default: when the matrix is at most 12 x 12).
    gaps: white hairlines between cells (default: when at most 25 rows and columns).
    cbar: False when several panels share one colour bar -- call pk.colorbar(axes, label) once afterwards.
    """
    t = _theme()
    m = np.asarray(m, float)
    nr, nc = m.shape
    xlabels = list(xlabels) if xlabels is not None else list(range(nc))
    ylabels = list(ylabels) if ylabels is not None else (xlabels if nr == nc else list(range(nr)))
    if center is None and np.nanmin(m) < 0 < np.nanmax(m):
        center = 0
    if center is not None:
        span = max(abs(np.nanmin(m) - center), abs(np.nanmax(m) - center)) if vmax is None else vmax - center
        vmin, vmax, cmap = center - span, center + span, cmap or "pk_diverging"
    cmap = cmap or "pk_sequential"
    annotate = nr <= 12 and nc <= 12 if annotate is None else annotate
    gaps = nr <= 25 and nc <= 25 if gaps is None else gaps
    square = nr <= 25 and nc <= 25 if square is None else square
    if ax is None:
        cell = 0.42 * t["size"] / 10
        fig, ax = figure(width=min(nc * cell + 1.8, t["width"] or 99), height=nr * cell + 1.2)
        own = True
    else:
        fig, own = ax.figure, False
    mesh = ax.pcolormesh(np.arange(nc + 1) - 0.5, np.arange(nr + 1) - 0.5, m, cmap=cmap, vmin=vmin, vmax=vmax,
                         edgecolors=t["ink"]["surface"] if gaps else "face", linewidth=0.6 if gaps else 0)
    ax.set(xlim=(-0.5, nc - 0.5), ylim=(nr - 0.5, -0.5))
    if square:
        ax.set_aspect("equal")
    ax.set_xticks(range(nc), xlabels)
    ax.set_yticks(range(nr), ylabels)
    tidy(ax, grid=False, spines=(), ticks=(), rotate=45 if max(map(len, map(str, xlabels))) > 3 else None)
    if annotate:
        for i in range(nr):
            for j in range(nc):
                if np.isfinite(m[i, j]):
                    ax.text(j, i, fmt.format(m[i, j]), ha="center", va="center", fontsize=t["small"] - 1,
                            color=_ink_on(mesh.cmap(mesh.norm(m[i, j]))))
    if cbar:
        colorbar(ax, cbar_label)
    _finish_title(fig, ax, own, title, subtitle)
    return fig, ax


def strip(data, *, colors=None, ax=None, title=None, subtitle=None, xlabel=None, ylabel=None, jitter=0.05,
          mean=True, legend="top", seed=0, **scatter_kw):
    """Every observation as a dot, grouped by category, one colour per series, with the mean as a short bar.

    data: {series: {category: values}} -- e.g. {variant: {probe category: projections}}.
    """
    t = _theme()
    series = list(data)
    cats = list(dict.fromkeys(c for row in data.values() for c in row))
    fig, ax, own = (*figure(), True) if ax is None else (ax.figure, ax, False)
    pal, rng, w = colors_for(series, colors), np.random.default_rng(seed), 0.8 / len(series)
    for k, s in enumerate(series):
        for i, c in enumerate(cats):
            ys = np.asarray(data[s].get(c, []), float)
            at = i + (k - (len(series) - 1) / 2) * w
            kw = dict(s=t["marker"] ** 2 * 0.8, color=pal[s], alpha=0.55, edgecolor=t["ink"]["surface"],
                      linewidth=0.4, label=s if i == 0 else None, zorder=2)
            kw.update(scatter_kw)
            ax.scatter(at + rng.uniform(-jitter, jitter, len(ys)), ys, **kw)
            if mean and len(ys):
                ax.hlines(np.nanmean(ys), at - w * 0.35, at + w * 0.35, color=pal[s], lw=t["line"] * 1.3, zorder=3)
    ax.set_xticks(range(len(cats)), cats)
    ax.tick_params(axis="x", length=0)
    tidy(ax, xlabel=xlabel, ylabel=ylabel)
    if legend and len(series) > 1:
        _add_legend(ax, legend)
    _finish_title(fig, ax, own, title, subtitle)
    return fig, ax


def lines(series, *, x=None, colors=None, ax=None, band=None, styles=None, markers=False, end_labels=False,
          title=None, subtitle=None, xlabel=None, ylabel=None, percent=False, legend="right", **plot_kw):
    """One line per series.

    series: {name: y} (sharing x=) | {name: (x, y)} | {name: pd.Series} (index = x).
    band:   {name: (lo, hi)} shaded around that line, e.g. a bootstrap CI.
    styles: {name: dict(ls="--", lw=1, alpha=0.5)} per-line overrides (e.g. a dashed base model).
    markers: dots with a white ring at each point (few points, e.g. one per training stage).
    end_labels: names at the line ends instead of a legend (<= 4 lines that end apart).
    """
    t = _theme()
    fig, ax, own = (*figure(), True) if ax is None else (ax.figure, ax, False)
    pal = colors_for(list(series), colors)
    for name, s in series.items():
        xs, ys = _xy(s, x)
        kw = dict(color=pal[name], label=name, zorder=2)
        if markers:
            kw.update(marker="o", markeredgecolor=t["ink"]["surface"], markeredgewidth=t["axes_line"] * 1.5)
        kw.update(plot_kw)
        kw.update((styles or {}).get(name, {}))
        ax.plot(xs, ys, **kw)
        if band and name in band:
            _add_band(ax, xs, *band[name], color=pal[name], alpha=0.15)
    tidy(ax, xlabel=xlabel, ylabel=ylabel, percent="y" if percent else None)
    if end_labels:
        _add_end_labels(ax)
    elif legend and len(series) > 1:
        _add_legend(ax, legend)
    _finish_title(fig, ax, own, title, subtitle)
    return fig, ax


def diverging_bars(labels, values, *, colors=None, sort=True, ax=None, title=None, subtitle=None, xlabel=None,
                   fontsize=None):
    """Horizontal bars either side of zero, e.g. tokens pushed up / down, or per-concept shifts.

    colors: (negative, positive); default (control blue, persona red). sort: largest positive on top.
    """
    t = _theme()
    labels, values = list(labels), np.asarray(values, float)
    if sort:
        idx = np.argsort(-values)
        labels, values = [labels[i] for i in idx], values[idx]
    neg, pos = colors or (COLORS["control"], COLORS["persona"])
    if ax is None:
        fig, ax = figure(height=(0.2 * len(labels) + 0.9) * t["size"] / 10)
        own = True
    else:
        fig, own = ax.figure, False
    y = np.arange(len(labels))
    ax.barh(y, values, 0.7, color=[pos if v >= 0 else neg for v in values], edgecolor=t["ink"]["surface"],
            linewidth=t["bar_gap"] * 0.5, zorder=2)
    ax.set_yticks(y, labels, fontsize=fontsize or t["small"])
    ax.invert_yaxis()
    refline(ax, x=0, color=t["ink"]["muted"], zorder=2.5)
    tidy(ax, xlabel=xlabel, grid="x" if t["grid"] else False, spines=(), ticks=())
    _finish_title(fig, ax, own, title, subtitle)
    return fig, ax


# ---------------------------------------------------------------------------------------------------- helpers
# the recipes take arguments named legend= / band= / end_labels=; these reach the module functions of those names
_add_legend, _add_band, _add_end_labels = legend, band, end_labels


def _finish_title(fig, ax, own, text, subtitle):
    if text or subtitle:
        title(fig if own else ax, text or "", subtitle)


def _renderer(fig):
    try:
        return fig.canvas.get_renderer()
    except AttributeError:
        return fig._get_renderer()


def _height(artist, unit="in"):
    fig = artist.figure
    h = artist.get_window_extent(_renderer(fig)).height / fig.dpi
    return h * 72 if unit == "pt" else h


def _ax_header(ax):
    """Stack, upwards from the axes: top legend, subtitle, title -- each measured, so nothing overlaps."""
    t = _theme()
    text, sub = getattr(ax, "_pk_header", (ax.get_title(loc="left") or None, None))
    for a in getattr(ax, "_pk_sub", []):
        a.remove()
    ax._pk_sub = []
    offset = 4.0                                            # points above the axes
    leg = getattr(ax, "_pk_toplegend", None)
    if leg is not None:
        fig = ax.figure
        leg.set_bbox_to_anchor((0, 1), transform=ax.transAxes + ScaledTranslation(0, offset / 72, fig.dpi_scale_trans))
        offset += _height(leg, "pt") + 4
    if sub:
        s = ax.annotate(sub, (0, 1), xycoords="axes fraction", xytext=(0, offset), textcoords="offset points",
                        ha="left", va="bottom", fontsize=t["subtitle_size"], color=t["ink"]["muted"],
                        annotation_clip=False)
        ax._pk_sub = [s]
        offset += _height(s, "pt") + 3
    if text is not None:
        ax.set_title(text, loc="left", pad=offset + 2 if (sub or leg is not None) else mpl.rcParams["axes.titlepad"])


def _fig_header(fig, text, sub):
    t = _theme()
    for a in getattr(fig, "_pk_head", []):
        a.remove()
    W, H = fig.get_size_inches()
    x, h = 4 / 72 / W, 4 / 72
    head = [fig.text(x, 1 - h / H, text, ha="left", va="top", fontsize=t["title_size"], fontweight="semibold",
                     color=t["ink"]["text"])]
    h += _height(head[0])
    if sub:
        h += 3 / 72
        head.append(fig.text(x, 1 - h / H, sub, ha="left", va="top", fontsize=t["subtitle_size"],
                             color=t["ink"]["muted"]))
        h += _height(head[1])
    fig._pk_head = head
    _margins(fig, top=(h + 8 / 72) / H)


def _margins(fig, top=None, bottom=None):
    """Keep room for the figure header / footnote out of the layout engine's area."""
    m = getattr(fig, "_pk_margins", {"top": 0.0, "bottom": 0.0})
    m.update({k: v for k, v in (("top", top), ("bottom", bottom)) if v is not None})
    fig._pk_margins = m
    rect = (0, m["bottom"], 1, 1 - m["top"] - m["bottom"])
    eng = fig.get_layout_engine()
    try:
        eng.set(rect=rect)
    except (AttributeError, TypeError):
        fig.subplots_adjust(top=min(fig.subplotpars.top, 1 - m["top"] - 0.02),
                            bottom=max(fig.subplotpars.bottom, m["bottom"] + 0.08))


def _fig_legend(fig, handles, labels, where, ncol, kw):
    new = tuple(int(p) for p in mpl.__version__.split(".")[:2]) >= (3, 7)
    if where == "right":
        loc = "outside right upper" if new else "center left"
        return fig.legend(handles, labels, loc=loc, ncol=ncol or 1, **({} if new else {"bbox_to_anchor": (1, 0.5)}), **kw)
    loc = "outside lower center" if new else "lower center"
    return fig.legend(handles, labels, loc=loc, ncol=ncol or len(labels),
                      **({} if new else {"bbox_to_anchor": (0.5, -0.05)}), **kw)


def _handles(target):
    axes = target.axes if isinstance(target, Figure) else [target]
    seen = {}
    for ax in axes:
        for h, lab in zip(*ax.get_legend_handles_labels()):
            seen.setdefault(lab, h)
    return list(seen.values()), list(seen)


def _table(values):
    if hasattr(values, "columns"):                           # DataFrame: index = categories, columns = series
        return {c: values[c].to_dict() for c in values.columns}
    return {s: (v.to_dict() if hasattr(v, "to_dict") else dict(v)) for s, v in values.items()}


def _split(cells):
    rows = [c if isinstance(c, (tuple, list, np.ndarray)) else (c, np.nan, np.nan) for c in cells]
    return (np.array([r[i] for r in rows], float) for i in range(3))


def _xy(s, x):
    if hasattr(s, "index") and not isinstance(s, (tuple, list)):
        return np.asarray(s.index), np.asarray(s, float)
    if isinstance(s, tuple) and len(s) == 2:
        return np.asarray(s[0]), np.asarray(s[1], float)
    ys = np.asarray(s, float)
    return (np.arange(len(ys)) if x is None else np.asarray(x)), ys


def _fmt(v, percent, fmt):
    if not np.isfinite(v):
        return ""
    return fmt.format(v) if fmt else (f"{v:.0%}" if percent else f"{v:.2g}")


def _ink_on(color):
    """Near-black on light fills (yellow, light grey), white on the rest."""
    lum = sum(w * (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
              for w, c in zip((0.2126, 0.7152, 0.0722), to_rgb(color)))
    return "#0b0b0b" if lum > 0.4 else "#ffffff"
