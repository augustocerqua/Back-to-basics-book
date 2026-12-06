"""Reproduce the two schematic figures in Chapter 14."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


IMAGES = Path(__file__).resolve().parents[1] / "images"
INK = "#162C40"
MUTED = "#4D6070"
GRID = "#DCE4E9"
BLUE = "#28628E"
TEAL = "#006D68"
RUST = "#A53B25"
GOLD = "#FAEACB"
plt.rcParams.update({"font.family": "DejaVu Sans", "mathtext.fontset": "dejavusans"})


def label(fig, x, y, value, size, color=INK, bold=False):
    fig.text(x, y, value, fontsize=size, color=color, va="center",
             fontweight="bold" if bold else "normal")


def save(fig, filename):
    fig.savefig(IMAGES / filename, dpi=160, facecolor="white")
    plt.close(fig)


def pollution_figure():
    fig = plt.figure(figsize=(11.6, 6.0), facecolor="white")
    label(fig, .07, .947, "Long-term PM$_{2.5}$ exposure and mortality", 23, bold=True)
    label(fig, .07, .881, "Illustrative reconstruction of Wu et al. (2024), not the published estimates",
          12, MUTED)

    reference, upper_limit = 2.76, 17.16
    dose = np.linspace(reference, upper_limit, 250)
    response = 1 + .18 * (1 - np.exp(-.09 * (dose - reference))) / (
        1 - np.exp(-.09 * (upper_limit - reference))
    )
    band = .014 + .00025 * (dose - 9) ** 2
    ax = fig.add_axes([.104, .168, .602, .626])
    area = ax.fill_between(dose, response - band, response + band, color=BLUE, alpha=.17)
    curve, = ax.plot(dose, response, color=BLUE, linewidth=2.7)
    ax.scatter([reference], [1], color=BLUE, s=35, zorder=3)
    ax.axvline(12, linestyle="--", color=RUST, linewidth=1.65)
    ax.set(xlim=(2.25, 17.6), ylim=(.96, 1.23),
           xticks=[reference, 6, 9, 12, 15, upper_limit],
           xticklabels=["2.76", "6", "9", "12", "15", "17.16"],
           yticks=[1, 1.05, 1.10, 1.15, 1.20])
    ax.set_xlabel(r"Annual average PM$_{2.5}$ exposure ($\mu$g/m$^3$)", fontsize=12, labelpad=8)
    ax.set_ylabel("Hazard ratio", fontsize=12, labelpad=8)
    ax.tick_params(length=0, pad=6, labelsize=10, colors=MUTED)
    ax.grid(axis="y", color=GRID, linewidth=.85)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.legend([curve, area], ["Illustrative curve", "Illustrative uncertainty band"],
              loc="upper left", facecolor="white", edgecolor="none", framealpha=1,
              labelcolor=INK, fontsize=10)

    label(fig, .749, .698, "Reference exposure", 12, BLUE, True)
    label(fig, .749, .606, r"2.76 $\mu$g/m$^3$" + "\nFirst percentile in the study", 11.5)
    label(fig, .749, .470, "Standard used in the study", 12, RUST, True)
    label(fig, .749, .381, r"12 $\mu$g/m$^3$" + "\nU.S. annual standard at the time", 11.5)
    label(fig, .07, .043, "The curve and band illustrate the pattern only. They are not estimates from the study.",
          10, MUTED)
    save(fig, "wu_pm25_adrf_stylized_slim.png")


def make_example():
    counts = np.array([[6, 3, 1], [5, 4, 1], [3, 4, 3], [1, 4, 5], [1, 3, 6]])
    shares = counts.sum(axis=0) / counts.sum()
    cell_weights = shares / (counts / counts.sum(axis=1, keepdims=True))
    weighted_counts = counts * cell_weights
    np.testing.assert_allclose(weighted_counts / weighted_counts.sum(axis=1, keepdims=True),
                               np.tile(shares, (len(counts), 1)))
    return [
        (dose, size, dose + (k - (n - 1) / 2) * .112, cell_weights[dose, size], k == 0)
        for dose, profile in enumerate(counts)
        for size, n in enumerate(profile)
        for k in range(n)
    ]


def show_data(fig, bounds, points, mode):
    ax = fig.add_axes(bounds)
    ax.set(xlim=(-.48, 4.48), ylim=(-.55, 2.56), yticks=[0, 1, 2],
           yticklabels=["Small", "Medium", "Large"], xticks=[0, 4],
           xticklabels=["Low dose", "High dose"])
    ax.tick_params(length=0, pad=6, labelsize=10.5, colors=MUTED)
    ax.spines[:].set_visible(False)
    ax.grid(axis="y", color=GRID, linewidth=.85)
    ax.set_axisbelow(True)
    if mode == "matched":
        ax.axvspan(1.63, 2.37, color=GOLD, linewidth=0)
        ax.axvline(2, color=RUST, linestyle=":", linewidth=1.1)
    for dose, size, x, weight, first in points:
        selected = mode == "matched" and dose == 2 and first
        color = (
            BLUE if mode == "observed" else TEAL if mode == "weighted"
            else RUST if selected else "#A9BDCD"
        )
        ax.scatter(x, size, s=29 * weight if mode == "weighted" else 29,
                   color=color, edgecolor="white", linewidth=.7, zorder=3)


def show_response(fig, bounds, color):
    ax = fig.add_axes(bounds)
    t = np.linspace(0, 1, 80)
    ax.plot(t, .2 + .75 * (1 - np.exp(-1.7 * t)), color=color, linewidth=2.35)
    ax.set(xlim=(-.02, 1.04), ylim=(.08, .95), xticks=[], yticks=[])
    ax.set_xlabel("Dose", fontsize=10.5, labelpad=3, color=MUTED)
    ax.set_ylabel(r"$\widehat{\mu}(t)$", fontsize=13, labelpad=5, rotation=0, color=INK)
    ax.yaxis.set_label_coords(-.072, .5)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.spines["left"].set_color(GRID)


def methods_figure():
    fig = plt.figure(figsize=(12.8, 9.0), facecolor="white")
    label(fig, .048, .956, "Two ways to make doses comparable", 24, bold=True)
    label(fig, .048, .906, "Same starting data, different ways to adjust for observed covariates", 13, MUTED)
    label(fig, .245, .851, "Observed data", 15, BLUE, True)
    label(fig, .245, .816, "Smaller firms are more common at lower doses.", 11, MUTED)
    points = make_example()
    show_data(fig, [.245, .625, .51, .164], points, "observed")

    label(fig, .048, .551, "A. GPS matching", 17, BLUE, True)
    label(fig, .048, .504, "For each target dose, find observations with\nnearby doses and similar GPS values.", 11.5)
    label(fig, .536, .551, "B. Independence weighting", 17, TEAL, True)
    label(fig, .536, .504, "Reweight the same observations so that the mix\nof firm sizes is similar across doses.", 11.5)
    show_data(fig, [.126, .286, .316, .173], points, "matched")
    show_data(fig, [.614, .286, .316, .173], points, "weighted")
    label(fig, .048, .233, "Example matches at one target dose", 11, RUST)
    label(fig, .536, .233, "Larger circles carry more weight", 11, TEAL)
    label(fig, .048, .187, "Estimated ADRF", 12, BLUE, True)
    label(fig, .536, .187, "Estimated ADRF", 12, TEAL, True)
    show_response(fig, [.131, .068, .309, .095], BLUE)
    show_response(fig, [.619, .068, .309, .095], TEAL)
    label(fig, .048, .019, "Schematic example: dots represent firms; displayed doses are grouped for illustration.",
          9.5, MUTED)
    save(fig, "GPS_matching_vs_independence_weights_v3_slim.png")


if __name__ == "__main__":
    pollution_figure()
    methods_figure()
