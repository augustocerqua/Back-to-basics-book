"""Draw four schematic RD diagnostics; curves and intervals are illustrative."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "images" / "rdd-validity-checks.png"
BACKGROUND = "#FBFAF7"
INK = "#20252B"
MUTED = "#66717A"
GRID = "#DFE4E7"
REASSURING = "#25834D"
WARNING = "#C24738"
ACTUAL = "#2C78B8"
CUTOFF = 70.0
DPI = 200
SIZE = (2400, 1900)


def style_axis(ax, title, xlabel, ylabel):
    ax.set_facecolor(BACKGROUND)
    ax.set_title(title, loc="left", fontsize=17, fontweight="bold", color=INK,
                 pad=15)
    ax.set_xlabel(xlabel, fontsize=13.5, color=INK, labelpad=10)
    ax.set_ylabel(ylabel, fontsize=13.5, color=INK, labelpad=10)
    ax.tick_params(labelsize=12, colors=MUTED, length=0, pad=7)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color(GRID)


def mark_cutoff(ax):
    ax.axvline(CUTOFF, color=INK, linestyle=(0, (4, 4)), linewidth=1.3)
    ax.text(CUTOFF + 1, 0.035, "c = 70", transform=ax.get_xaxis_transform(),
             ha="left", va="bottom", color=MUTED, fontsize=11.5,
             bbox={"facecolor": BACKGROUND, "edgecolor": "none", "pad": 1})


def panel_note(ax, text):
    ax.text(0, -0.30, text, transform=ax.transAxes, ha="left", va="top",
             fontsize=12.5, color=INK, linespacing=1.5)


def density_panel(ax):
    style_axis(ax, "A. No manipulation of the score", "Running variable",
               "Density of the running variable")
    scores = np.linspace(40, 100, 1200)
    density = np.exp(-0.5 * ((scores - 68) / 13)**2)
    density /= density.sum() * (scores[1] - scores[0])
    suspicious = density * np.where(scores < CUTOFF, 0.65, 1.35)
    suspicious /= suspicious.sum() * (scores[1] - scores[0])
    ax.plot(scores, density, color=REASSURING, linewidth=2.5,
             label="Smooth density")
    for side in (scores < CUTOFF, scores >= CUTOFF):
        ax.plot(scores[side], suspicious[side], color=WARNING,
                 linestyle=(0, (4, 3)), linewidth=2.3,
                 label="Density jump" if scores[side][0] < CUTOFF else None)
    left = np.interp(CUTOFF, scores[scores < CUTOFF], suspicious[scores < CUTOFF])
    right = np.interp(CUTOFF, scores[scores >= CUTOFF], suspicious[scores >= CUTOFF])
    ax.annotate("", xy=(71, right), xytext=(71, left),
                 arrowprops={"arrowstyle": "<->", "color": WARNING, "lw": 1.8})
    mark_cutoff(ax)
    ax.set_xlim(40, 100)
    ax.set_ylim(0, 0.046)
    ax.set_xticks([40, 55, 70, 85, 100])
    ax.set_yticks([0, 0.02, 0.04])
    ax.legend(loc="upper left", frameon=False, fontsize=11.5,
               handlelength=2.1, labelcolor=INK)
    panel_note(ax, "A density jump warrants investigation;\nit is not, by itself, proof of manipulation.")


def balance_panel(ax):
    style_axis(ax, "B. Covariate balance", "Running variable",
               "Mean pre-treatment covariate")
    scores = np.linspace(40, 100, 600)
    smooth = 46 + 0.10 * (scores - CUTOFF)
    discontinuous = smooth + np.where(scores < CUTOFF, -1.8, 1.8)
    ax.plot(scores, smooth, color=REASSURING, linewidth=2.5,
             label="No covariate jump")
    for side in (scores < CUTOFF, scores >= CUTOFF):
        ax.plot(scores[side], discontinuous[side], color=WARNING,
                 linestyle=(0, (4, 3)), linewidth=2.3,
                 label="Covariate jump" if scores[side][0] < CUTOFF else None)
    ax.annotate("", xy=(71, 47.8), xytext=(71, 44.2),
                 arrowprops={"arrowstyle": "<->", "color": WARNING, "lw": 1.8})
    mark_cutoff(ax)
    ax.set_xlim(40, 100)
    ax.set_ylim(39, 55)
    ax.set_xticks([40, 55, 70, 85, 100])
    ax.set_yticks([40, 45, 50, 55])
    ax.legend(loc="upper left", frameon=False, fontsize=11.5,
               handlelength=2.1, labelcolor=INK)
    panel_note(ax, "Predetermined characteristics should not\nchange discontinuously at the cutoff.")


def placebo_panel(ax):
    style_axis(ax, "C. Placebo cutoffs", "Cutoff used in estimation",
               "Estimated discontinuity")
    fake_cutoffs = np.array([45, 55, 85, 95])
    estimates = np.array([-0.20, 0.15, 0.10, -0.30])
    intervals = np.array([1.1, 0.9, 1.0, 1.2])
    placebo_bandwidth = 5
    assert np.all(np.abs(fake_cutoffs - CUTOFF) > placebo_bandwidth)
    assert np.all(np.abs(estimates) < intervals)
    ax.axhline(0, color=MUTED, linewidth=1.1)
    mark_cutoff(ax)
    ax.errorbar(fake_cutoffs, estimates, yerr=intervals, color=REASSURING,
                 fmt="o", markersize=6, elinewidth=1.8, capsize=4,
                 label="Placebo cutoffs", zorder=4)
    ax.errorbar([CUTOFF], [8], yerr=[1.4], color=ACTUAL, fmt="D", markersize=6,
                 elinewidth=1.8, capsize=4, label="Actual cutoff", zorder=4)
    ax.set_xlim(38, 102)
    ax.set_ylim(-3, 12)
    ax.set_xticks([45, 55, 70, 85, 95])
    ax.set_yticks([0, 5, 10])
    ax.legend(loc="upper left", frameon=False, fontsize=11.5,
               handlelength=2.1, labelcolor=INK)
    panel_note(ax, "Look for near-zero placebo estimates\nand sufficiently informative intervals.")


def bandwidth_panel(ax):
    style_axis(ax, "D. Sensitivity to bandwidth", "Bandwidth h",
               "Estimated causal effect")
    bandwidths = np.array([5, 10, 15, 20])
    stable = np.array([8.2, 7.9, 8.3, 8.1])
    sensitive = np.array([6.0, 9.0, 13.0, 17.0])
    stable_ci = np.array([2.5, 1.9, 1.6, 1.5])
    sensitive_ci = np.array([2.8, 2.2, 1.8, 1.6])
    ax.errorbar(bandwidths - 0.28, stable, yerr=stable_ci, color=REASSURING,
                 fmt="o-", markersize=5, linewidth=2, elinewidth=1.3,
                 capsize=3, label="Stable estimates", zorder=4)
    ax.errorbar(bandwidths + 0.28, sensitive, yerr=sensitive_ci, color=WARNING,
                 fmt="s--", markersize=5, linewidth=2, elinewidth=1.3,
                 capsize=3, label="Sensitive estimates", zorder=4)
    ax.axhline(0, color=MUTED, linewidth=1.1)
    ax.set_xlim(2, 23)
    ax.set_ylim(0, 22)
    ax.set_xticks(bandwidths)
    ax.set_yticks([0, 5, 10, 15, 20])
    ax.legend(loc="upper left", frameon=False, fontsize=11.5,
               handlelength=2.1, labelcolor=INK)
    panel_note(ax, "Assess changes across bandwidths\ntogether with the uncertainty of the estimates.")


def main():
    fig = plt.figure(figsize=(SIZE[0] / DPI, SIZE[1] / DPI), dpi=DPI,
                      facecolor=BACKGROUND)
    axes = np.array([
        [fig.add_axes([0.09, 0.605, 0.375, 0.23]),
         fig.add_axes([0.60, 0.605, 0.375, 0.23])],
        [fig.add_axes([0.09, 0.185, 0.375, 0.23]),
         fig.add_axes([0.60, 0.185, 0.375, 0.23])],
    ])
    fig.suptitle("Four validity checks for RD", x=0.5, y=0.965,
                   fontsize=25, fontweight="bold", color=INK)
    fig.text(0.5, 0.917, "Each diagnostic examines a different possible threat.",
              fontsize=14.5, ha="center", color=MUTED)
    density_panel(axes[0, 0])
    balance_panel(axes[0, 1])
    placebo_panel(axes[1, 0])
    bandwidth_panel(axes[1, 1])
    fig.text(0.5, 0.019,
              "Stylized examples; illustrative 95% confidence intervals. Passing these checks does not prove identification.",
              fontsize=12, color=MUTED, ha="center")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT, dpi=DPI, facecolor=BACKGROUND)
    plt.close(fig)
    with Image.open(OUTPUT) as check:
        assert check.size == SIZE
        assert all(high > low for low, high in check.convert("RGB").getextrema())
    print(f"Saved {OUTPUT} ({SIZE[0]} x {SIZE[1]})")


if __name__ == "__main__":
    main()
