"""C4 (PC): figures and single/double precision comparison.

Usage: python analyze_heat.py
Writes figures/amplification.png, stability.png and pico_vs_pc.png next to this file.

Figure settings are the DEFAULTS below; figures/settings.json, if present, overrides
them (the editor tools/figedit.py writes that file).
"""
import json
import os
import sys
from fractions import Fraction

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import LogLocator, MaxNLocator, NullFormatter

sys.dont_write_bytecode = True  # keep __pycache__ out of the page folder
import heat

FIGDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures")
SETTINGS = os.path.join(FIGDIR, "settings.json")

# house style: colour-blind safe series colours, told apart by line style or marker too
NAVY, ORANGE, SKY, GRAY, PURPLE = "#1F3A5F", "#D9691A", "#56B4E9", "#6B7280", "#CC79A7"
SERIES = [NAVY, ORANGE, SKY, PURPLE]  # curves 1 to 4 (GRAY is for reference lines)
LINES = ["-", "--", "-.", ":"]
MARKERS = ["s", "^", "D", "v"]
DPI = 150

# max|u| after 2000 steps printed by heat.py on a Raspberry Pi Pico 2
# (MicroPython 1.29.0, 150 MHz, one board, 2026-11-28)
PICO_STEPS = 2000
PICO_PEAKS = {0.25: 4.331e-07, 0.5: 3.474e-12, 0.501: 5.357e-09, 0.51: 3.271e+22}

COMMON = {
    "width": 6.4,
    "height": 4.6,
    "title": "",
    "font_size": 14,
    "legend_size": 12,
    "line_width": 2.5,
}
DEFAULTS = {
    "amplification": dict(
        COMMON,
        r_values=["1/6", "0.5", "0.6"],
        xlabel=r"$\theta = k\,\Delta x$",
        ylabel="Amplification per step",
        xlim=[0.0, 3.2],
        ylim=[-2.25, 1.15],
        legend_loc="lower left",
        legend_columns=2,
        marker_size=7,
    ),
    "stability": dict(
        COMMON,
        r_values=["0.5", "0.501", "0.51"],
        steps=2000,
        xlabel="Time step",
        ylabel=r"max $|u|$",
        xlim=[0.0, 2000.0],
        ylim=[],
        legend_loc="upper left",
    ),
    "pico_vs_pc": dict(
        COMMON,
        xlabel=r"$r = D\,\Delta t / \Delta x^2$",
        ylabel=r"max $|u|$ after 2000 steps",
        xlim=[0.23, 0.53],
        ylim=[1e-15, 1e30],
        legend_loc="upper left",
        marker_size=9,
    ),
}


def load_settings(name):
    """DEFAULTS of one figure, overridden by figures/settings.json."""
    settings = dict(DEFAULTS[name])
    if os.path.exists(SETTINGS):
        with open(SETTINGS, encoding="utf-8") as f:
            settings.update(json.load(f).get(name, {}))
    return settings


def r_list(settings):
    """r values such as "1/6" or "0.51" as floats; at most four curves per figure."""
    values = [float(Fraction(str(v).strip())) for v in settings["r_values"]]
    if not 1 <= len(values) <= len(SERIES):
        raise ValueError("r_values: give 1 to %d values" % len(SERIES))
    return values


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


def peaks(r, steps, dtype, n=heat.N):
    u = np.array(heat.spike(n), dtype=dtype)
    r = dtype(r)
    out = [float(np.abs(u).max())]
    for _ in range(steps):
        u[1:-1] = u[1:-1] + r * (u[:-2] - dtype(2) * u[1:-1] + u[2:])
        out.append(float(np.abs(u).max()))
    return np.array(out)


def draw_amplification(ax, s):
    n = heat.N
    theta = np.linspace(0, np.pi, 300)
    handles = []
    for i, (r, text) in enumerate(zip(r_list(s), s["r_values"])):
        color, marker = SERIES[i], MARKERS[i]
        style = dict(color=color, marker=marker, ms=s["marker_size"], mfc="white")
        ax.plot(theta, 1 - 4 * r * np.sin(theta / 2) ** 2, "-", lw=s["line_width"],
                markevery=(20 * i + 20, 70), **style)
        ax.plot(theta, np.exp(-r * theta ** 2), "--", lw=0.75 * s["line_width"],
                markevery=(20 * i + 55, 70), **style)
        handles.append(Line2D([], [], lw=s["line_width"], label="r = %s" % str(text).strip(), **style))
    handles.append(Line2D([], [], color="k", lw=s["line_width"], label="difference scheme"))
    handles.append(Line2D([], [], color="k", ls="--", lw=0.75 * s["line_width"], label="exact"))
    finest = (n - 1) * np.pi / n
    ax.axhline(-1, color=GRAY, lw=1, ls=":")
    ax.axvline(finest, color=GRAY, lw=1, ls=":")
    ax.text(0.5, -0.97, "g = -1", color=GRAY, va="bottom", ha="center",
            fontsize=s["legend_size"])
    ax.text(finest - 0.04, 0.9, "m = %d" % (n - 1), color=GRAY, va="center", ha="right",
            fontsize=s["legend_size"])
    ax.legend(handles=handles, loc=s["legend_loc"], ncol=int(s["legend_columns"]),
              handlelength=2.6, columnspacing=1.2)


def draw_stability(ax, s):
    for i, (r, text) in enumerate(zip(r_list(s), s["r_values"])):
        ax.semilogy(peaks(r, int(s["steps"]), np.float64), color=SERIES[i], ls=LINES[i],
                    lw=s["line_width"], label="r = %s" % str(text).strip())
    ax.xaxis.set_major_locator(MaxNLocator(5))
    ax.legend(loc=s["legend_loc"], handlelength=2.6)


def final_peaks(r_values, steps, n=heat.N):
    """max|u| after `steps` steps from one hot point, for many r at once (double precision)."""
    r = np.asarray(r_values, dtype=np.float64)[:, None]
    u = np.tile(np.array(heat.spike(n), dtype=np.float64), (r.shape[0], 1))
    for _ in range(steps):
        u[:, 1:-1] = u[:, 1:-1] + r * (u[:, :-2] - 2 * u[:, 1:-1] + u[:, 2:])
    return np.abs(u).max(axis=1)


def draw_pico_vs_pc(ax, s):
    # fine sampling around r = 0.5, where the curve turns sharply
    r = np.unique(np.concatenate([np.linspace(0.23, 0.49, 140), np.linspace(0.49, 0.512, 221)]))
    ax.semilogy(r, final_peaks(r, PICO_STEPS), color=NAVY, lw=s["line_width"], label="PC")
    ax.semilogy(list(PICO_PEAKS), list(PICO_PEAKS.values()), color=ORANGE, marker="o", ls="none",
                mfc="none", mew=2, ms=s["marker_size"], label="Pico 2", zorder=3)
    r_c = heat.critical_r(heat.N)
    ax.axvline(r_c, color=GRAY, lw=1, ls=":")
    ax.text(r_c - 0.004, 1e5, r"$r_c$ = %.4f" % r_c, color=GRAY, ha="right", va="center",
            fontsize=s["legend_size"])
    ax.legend(loc=s["legend_loc"], handlelength=2.0)


DRAWERS = {
    "amplification": draw_amplification,
    "stability": draw_stability,
    "pico_vs_pc": draw_pico_vs_pc,
}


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
    if ax.get_yscale() == "log":  # minor ticks 2 to 9 on every decade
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
    n = heat.N
    for name in DEFAULTS:
        save(name, load_settings(name))

    print("critical r = %.6f" % heat.critical_r(n))
    for r in (0.5, 0.501, 0.51):
        a = peaks(r, 2000, np.float32)[-1]
        b = peaks(r, 2000, np.float64)[-1]
        print("r=%.3f after 2000 steps: float32 %.6e  float64 %.6e" % (r, a, b))
    print("Pico 2 against PC after %d steps:" % PICO_STEPS)
    for r, pico in PICO_PEAKS.items():
        pc = peaks(r, PICO_STEPS, np.float32)[-1]
        print("  r=%.3f  PC %.4e  Pico 2 %.4e  difference %+.3f %%" % (r, pc, pico, 100 * (pico / pc - 1)))
    print("order check, error at t = 0.1 L^2/D (double precision):")
    for r in (0.25, 1 / 6):
        errors = []
        for m in (20, 40):
            steps = round(0.1 * m * m / r)
            u = np.array(heat.sine(m))
            for _ in range(steps):
                u[1:-1] += r * (u[:-2] - 2 * u[1:-1] + u[2:])
            errors.append(u[m // 2] - np.exp(-np.pi ** 2 * steps * r / m ** 2))
        print("  r=%.4f  N=20: %+.3e  N=40: %+.3e  ratio %.1f" % (r, errors[0], errors[1], errors[0] / errors[1]))
    print("figures in", FIGDIR)


if __name__ == "__main__":
    main()
