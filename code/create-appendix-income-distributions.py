"""Plot two illustrative household income distributions for the appendix."""

from pathlib import Path
from statistics import mean

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


OUTPUT = Path(__file__).resolve().parents[1] / "images" / "appendix-income-distributions.png"
BG, INK, MUTED = "#FCFBF8", "#202A31", "#475861"
GRID, AXIS = "#E2E3DE", "#A8B0B1"
BELOW, OTHER = "#C65116", "#15637A"

# Annual incomes in thousands of euros, followed by counts at each income.
INCOMES = range(10, 51, 5)
REGIONS = {
    "Region A": (0, 0, 1, 5, 8, 5, 1, 0, 0),
    "Region B": (4, 3, 2, 0, 2, 0, 2, 3, 4),
}
CUTOFF = 25


def main():
    plt.rcParams.update({
        "font.family": ["Segoe UI", "DejaVu Sans"],
        "font.size": 14,
        "text.color": INK,
        "axes.facecolor": BG,
    })
    fig = plt.figure(figsize=(11, 6), facecolor=BG)
    fig.text(0.04, 0.91, "Same mean, different distributions", fontsize=24, weight="bold")
    fig.text(0.042, 0.848, "Each dot represents one household.", color=MUTED)

    ax = fig.add_axes([0.18, 0.17, 0.57, 0.60])
    ax.set_xlim(7.5, 52.5)
    ax.set_ylim(0, 18)
    ax.set_xticks(INCOMES)
    ax.tick_params(axis="x", length=0, pad=8, colors=MUTED)
    ax.set_xlabel("Annual household income (\u20ac thousands)", labelpad=10, color=INK)
    ax.set_yticks([])
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.axvline(30, color=MUTED, linestyle=(0, (3, 3)), linewidth=1.4)
    ax.text(30, 18.3, "Mean: \u20ac30,000", ha="center", va="bottom", weight="bold")
    ax.text(63, 18.3, "Below \u20ac25,000", ha="center", va="bottom", weight="bold", color=BELOW)

    for (name, counts), base in zip(REGIONS.items(), (9, 0)):
        values = [income for income, count in zip(INCOMES, counts) for _ in range(count)]
        below = sum(income < CUTOFF for income in values)
        assert len(values) == 20 and mean(values) == 30
        assert sum(25 <= income <= 35 for income in values) == (18 if name == "Region A" else 2)
        assert below == (1 if name == "Region A" else 9)

        ax.axhline(base, color=AXIS, linewidth=1, clip_on=False)
        heights = [base + i + 0.6 for count in counts for i in range(count)]
        ax.scatter(values, heights, s=144, color=[BELOW if x < CUTOFF else OTHER for x in values],
                   edgecolors=BG, linewidths=0.8, zorder=3)
        ax.text(2.2, base + 4.2, name, ha="center", va="center", weight="bold", fontsize=16)
        ax.text(63, base + 5.2, f"{below / len(values):.0%}", ha="center", va="center",
                color=BELOW, fontsize=23, weight="bold")
        ax.text(63, base + 3, f"{below} of {len(values)}", ha="center", va="center", color=MUTED)

    fig.savefig(OUTPUT, dpi=250, facecolor=BG)
    plt.close(fig)


if __name__ == "__main__":
    main()
