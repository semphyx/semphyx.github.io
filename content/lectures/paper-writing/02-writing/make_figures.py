"""Bad/good example figures for the chapter on writing a paper.

Usage: python make_figures.py
Writes ripple-bad.png, ripple-good.png, step-bad.png and step-good.png next to
this file. All data are made up for illustration; they are not measurements.
Requires numpy and matplotlib 3.5 or later.
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DPI = 150
SIZE = (5.2, 3.8)

V, DUTY = 6.0, 0.5  # supply voltage [V], duty ratio
R, L = 1.7, 1.9e-3  # armature resistance [ohm] and inductance [H]

# made-up "measured" ripple at four PWM frequencies
F_MEAS = np.array([2.0, 5.0, 10.0, 20.0])  # kHz
RIPPLE_MEAS = np.array([0.36, 0.152, 0.079, 0.041])  # A


def ripple_calc(f_khz):
    """Peak-to-peak current ripple, resistance neglected."""
    return V * DUTY * (1 - DUTY) / (L * f_khz * 1e3)


def mark(ax, text, color):
    ax.text(0.98, 0.97, text, transform=ax.transAxes, ha="right", va="top",
            fontsize=10, color="white", zorder=10,
            bbox={"boxstyle": "round", "fc": color, "ec": "none"})


def save(fig, ax, name, good):
    mark(ax, "Good" if good else "Bad", "#1F3A5F" if good else "#B22222")
    if good:
        ax.tick_params(which="both", direction="in", top=True, right=True)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, name), dpi=DPI)
    plt.close(fig)
    print("wrote", name)


def ripple():
    fig, ax = plt.subplots(figsize=SIZE)
    ax.plot(F_MEAS * 1e3, RIPPLE_MEAS, "r-", lw=1, label="data1")
    ax.plot(F_MEAS * 1e3, ripple_calc(F_MEAS), "g-", lw=1, label="data2")
    ax.set_title("Graph 1", fontsize=15)
    ax.set_xlabel("f", fontsize=7)
    ax.set_ylabel("ripple", fontsize=7)
    ax.tick_params(labelsize=6)
    ax.grid(True, color="k", lw=0.8)
    ax.legend(loc="center", fontsize=7)
    ax.set_facecolor("#DFE8F5")
    save(fig, ax, "ripple-bad.png", good=False)

    f = np.logspace(np.log10(1.5), np.log10(25), 200)
    fig, ax = plt.subplots(figsize=SIZE)
    ax.loglog(f, ripple_calc(f), "k-", lw=1.4, label="Calculated")
    ax.loglog(F_MEAS, RIPPLE_MEAS, "o", ms=8, mfc="white", mec="k", mew=1.5,
              label="Measured")
    ax.set_xlabel("PWM frequency [kHz]", fontsize=12)
    ax.set_ylabel("Current ripple [A]", fontsize=12)
    ax.set_xlim(1.5, 25)
    ax.set_ylim(0.025, 0.6)
    ax.minorticks_off()
    ax.set_xticks([2, 5, 10, 20], ["2", "5", "10", "20"])
    ax.set_yticks([0.03, 0.1, 0.3], ["0.03", "0.1", "0.3"])
    ax.tick_params(labelsize=11)
    ax.legend(loc="lower left", fontsize=11, frameon=False)
    save(fig, ax, "ripple-good.png", good=True)


def step_response(kp, n=60, ts=50e-6, vdc=12.0):
    """Proportional current control with a one-sample delay (current ref. 1 A)."""
    a = np.exp(-R * ts / L)
    current, duty = 0.0, 0.0
    t, y = [0.0], [0.0]
    for k in range(n):
        u = min(kp * (1.0 - current), vdc * 0.95)
        current = a * current + (1 - a) / R * duty * vdc
        duty = u / vdc
        t.append((k + 1) * ts * 1e3)
        y.append(current)
    return np.array(t), np.array(y)


def step():
    gains = (3, 6, 12)

    fig, ax = plt.subplots(figsize=SIZE)
    for kp, color in zip(gains, ("#E41A1C", "#4DAF4A", "#A6D854")):
        ax.plot(*step_response(kp), color=color, lw=0.8, label=f"Kp={kp}")
    ax.set_xlabel("time")
    ax.set_ylabel("current")
    ax.legend(loc="upper left", bbox_to_anchor=(1.02, 1.0), fontsize=8)
    save(fig, ax, "step-bad.png", good=False)

    fig, ax = plt.subplots(figsize=SIZE)
    for kp, style in zip(gains, (":", "--", "-")):
        t, y = step_response(kp)
        ax.plot(t, y, "k", ls=style, lw=1.7)
        ax.text(3.08, y[-1], f"$K_p$ = {kp} V/A", va="center", fontsize=10)
    ax.axhline(1.0, color="0.5", lw=0.9)
    ax.text(0.1, 1.02, "Reference 1 A", fontsize=10, color="0.35", va="bottom")
    ax.set_xlabel("Time [ms]", fontsize=12)
    ax.set_ylabel("Current [A]", fontsize=12)
    ax.set_xlim(0, 4.3)
    ax.set_ylim(0, 1.18)
    ax.tick_params(labelsize=11)
    save(fig, ax, "step-good.png", good=True)


if __name__ == "__main__":
    ripple()
    step()
