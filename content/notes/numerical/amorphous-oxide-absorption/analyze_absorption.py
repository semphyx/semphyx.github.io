"""Toy model: optical absorption of an amorphous oxide from a model density of states.

Usage: python analyze_absorption.py
Writes figures/dos.png and figures/absorption.png next to this file.

Figure settings are the DEFAULTS below; figures/settings.json, if present, overrides
them (the editor tools/figedit.py writes that file).

Model (units: eV, arbitrary DOS and absorption scales):
  conduction band  g_c(E) = sqrt(E - EG)                      for E > EG   (no tail)
  valence band     g_v(E) = sqrt(-E) + TAIL * exp(E / Et)     (extended + exponential tail)
  deep states      Gaussian of height DEEP centred at DEEP_E, width DEEP_W (optional)
  absorption       alpha(E) ~ integral g_v(e) g_c(e + E) de   (constant matrix element)
The numbers are chosen to look like an oxide semiconductor; they are NOT fitted to
any measurement or calculation.
"""
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import LogLocator, MaxNLocator, NullFormatter

FIGDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures")
SETTINGS = os.path.join(FIGDIR, "settings.json")

NAVY, ORANGE, SKY, GRAY, PURPLE = "#1F3A5F", "#D9691A", "#56B4E9", "#6B7280", "#CC79A7"
SERIES = [NAVY, ORANGE, SKY, PURPLE]
LINES = ["-", "--", "-.", ":"]
DPI = 150

EG = 3.0        # distance between the two band edges [eV]
TAIL = 0.15     # weight of the valence-band tail relative to sqrt(-E)
DEEP = 0.25     # height of the deep Gaussian (used only when "deep" is on)
DEEP_E = 0.9    # its centre above the valence-band edge [eV]
DEEP_W = 0.12   # its standard deviation [eV]

COMMON = {
    "width": 6.4,
    "height": 4.6,
    "title": "",
    "font_size": 14,
    "legend_size": 12,
    "line_width": 2.5,
}
DEFAULTS = {
    "dos": dict(
        COMMON,
        tail_energy=0.10,
        xlabel="Energy from the valence-band edge (eV)",
        ylabel="Density of states (arb. units)",
        xlim=[-1.5, 4.5],
        ylim=[0.0, 1.6],
        legend_loc="center",
    ),
    "absorption": dict(
        COMMON,
        tail_widths=["0.05", "0.10", "0.15"],
        xlabel="Photon energy (eV)",
        ylabel="Absorption (arb. units)",
        xlim=[1.6, 4.0],
        ylim=[1e-4, 3.0],
        legend_loc="lower right",
    ),
}


def load_settings(name):
    """DEFAULTS of one figure, overridden by figures/settings.json."""
    settings = dict(DEFAULTS[name])
    if os.path.exists(SETTINGS):
        with open(SETTINGS, encoding="utf-8") as f:
            settings.update(json.load(f).get(name, {}))
    return settings


def apply_style(s):
    plt.rcParams.update({
        "font.family": ["DejaVu Sans", "BIZ UDGothic"],
        "mathtext.fontset": "dejavusans",
        "font.size": s["font_size"],
        "axes.titlesize": s["font_size"] + 1,
        "axes.labelsize": s["font_size"],
        "legend.fontsize": s["legend_size"],
        "axes.unicode_minus": False,
        "axes.grid": False,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.top": True,
        "ytick.right": True,
        "ytick.minor.size": 2.0,
        "ytick.minor.width": 0.5,
        "figure.facecolor": "white",
        "savefig.facecolor": "white",
    })


def g_valence(e, et, deep=False):
    """sqrt band edge at e = 0 plus an exponential tail that decays into the gap (e > 0)."""
    g = np.sqrt(np.clip(-e, 0, None)) + TAIL * np.exp(-np.clip(e, 0, None) / et)
    if deep:
        g = g + g_deep(e)
    return g


def g_deep(e):
    return DEEP * np.exp(-0.5 * ((e - DEEP_E) / DEEP_W) ** 2)


def g_conduction(e):
    return np.sqrt(np.clip(e - EG, 0, None))


def absorption(photon, et, deep=False):
    """alpha(E) = integral of g_v(e) g_c(e + E) de over the valence states."""
    e = np.linspace(-6.0, 1.5, 15001)
    gv = g_valence(e, et, deep)
    out = np.empty(len(photon))
    for i, hv in enumerate(photon):
        out[i] = np.trapezoid(gv * g_conduction(e + hv), e)
    return out


def draw_dos(ax, s):
    et = float(s["tail_energy"])
    e = np.linspace(-3.0, 6.0, 3000)
    ax.plot(e, g_valence(e, et), color=NAVY, lw=s["line_width"], label="valence band (with tail)")
    ax.plot(e, g_deep(e), color=PURPLE, ls=":", lw=s["line_width"], label="deep states")
    ax.plot(e, g_conduction(e), color=ORANGE, ls="--", lw=s["line_width"],
            label="conduction band (no tail)")
    ax.axvline(0, color=GRAY, lw=1, ls=":")
    ax.axvline(EG, color=GRAY, lw=1, ls=":")
    ax.text(EG - 0.05, 1.45, r"$E_{\rm g}$ = %.1f eV" % EG, color=GRAY, ha="right", va="center",
            fontsize=s["legend_size"])
    ax.legend(loc=s["legend_loc"], handlelength=2.6)


def draw_absorption(ax, s):
    photon = np.linspace(1.6, 4.0, 241)
    widths = [float(w) for w in s["tail_widths"]]
    if not 1 <= len(widths) <= len(SERIES):
        raise ValueError("tail_widths: give 1 to %d values" % len(SERIES))
    handles = []
    for i, w in enumerate(widths):
        a = absorption(photon, w)
        ax.semilogy(photon, a, color=SERIES[i], ls=LINES[i], lw=s["line_width"])
        handles.append(Line2D([], [], color=SERIES[i], ls=LINES[i], lw=s["line_width"],
                              label=r"$E_{\rm t}$ = %.2f eV" % w))
    ax.axvline(EG, color=GRAY, lw=1, ls=":")
    ax.text(EG + 0.03, 3e-4, r"$E_{\rm g}$", color=GRAY, ha="left", va="center",
            fontsize=s["legend_size"])
    ax.legend(handles=handles, loc=s["legend_loc"], handlelength=2.6)


DRAWERS = {"dos": draw_dos, "absorption": draw_absorption}


def draw(name, s):
    """Return the figure `name` drawn with the settings `s` (nothing is saved)."""
    apply_style(s)
    fig, ax = plt.subplots(figsize=(s["width"], s["height"]))
    DRAWERS[name](ax, s)
    ax.set_xlabel(s["xlabel"])
    ax.set_ylabel(s["ylabel"])
    ax.set_title(s["title"])
    if s["xlim"]:
        ax.set_xlim(*s["xlim"])
    if s["ylim"]:
        ax.set_ylim(*s["ylim"])
    if ax.get_yscale() == "log":
        ax.yaxis.set_minor_locator(LogLocator(base=10, subs=tuple(range(2, 10)), numticks=100))
        ax.yaxis.set_minor_formatter(NullFormatter())
    fig.tight_layout()
    return fig


def save(name, s):
    os.makedirs(FIGDIR, exist_ok=True)
    fig = draw(name, s)
    path = os.path.join(FIGDIR, name + ".png")
    fig.savefig(path, dpi=DPI)
    plt.close(fig)
    return path


def main():
    for name in DEFAULTS:
        save(name, load_settings(name))
    print("Urbach check: slope of ln(alpha) against photon energy in the tail")
    photon = np.linspace(2.3, 2.7, 41)
    for et in (0.05, 0.10, 0.15):
        slope = np.polyfit(photon, np.log(absorption(photon, et)), 1)[0]
        print("  Et = %.2f eV  1/Et = %.2f /eV  fitted slope = %.2f /eV" % (et, 1 / et, slope))
    print("figures in", FIGDIR)


if __name__ == "__main__":
    main()
