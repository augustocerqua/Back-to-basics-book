"""Illustrate staggered adoption, event-time alignment, and a normalized baseline."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D


OUTPUT = Path(__file__).resolve().parents[1] / "images" / "event-study-working-logic_v2.png"
BG, INK, MUTED = "#FCFBF8", "#202A31", "#475861"
GRID, AXIS = "#E2E3DE", "#9EA8A9"
EARLY, LATE, CONTROL = "#AA3D2D", "#685287", "#326D48"
DIAGNOSTIC, EFFECT, BASELINE = "#15637A", "#AA3D2D", "#202A31"
YEARS = range(2018, 2024)
COHORTS = (
    ("Early cohort", 2020, EARLY, 2.7),
    ("Late cohort", 2022, LATE, 1.6),
    ("Never treated", None, CONTROL, 0.5),
)
OBSERVED = {g: [year - g for year in YEARS] for _, g, _, _ in COHORTS if g is not None}
HORIZONS = range(min(map(min, OBSERVED.values())), max(map(max, OBSERVED.values())) + 1)
REFERENCE = -1


def timeline(ax, positions, axis_label, labels=None):
    ax.set_xlim(min(positions) - 0.42, max(positions) + 0.42)
    ax.set_ylim(0.02, 3.42)
    ax.set_xticks(positions, labels)
    ax.set_yticks([])
    ax.set_xlabel(axis_label, labelpad=12)
    ax.grid(axis="x", color=GRID, linewidth=0.75)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)


def draw_cohort(ax, times, start, name, color, row):
    ax.plot([times[0], times[-1]], [row, row], linewidth=1.6, color=color, alpha=0.62)
    for t in times:
        ax.plot(t, row, "o", markersize=7.8, markeredgewidth=1.45,
                markeredgecolor=color, markerfacecolor=color if start is not None and t >= start else BG)
    ax.text(times[0], row + 0.30, name, fontsize=12, weight="semibold", color=color, va="bottom")


def estimate_plot(ax, labels):
    # Illustrative estimates, not estimates from observed outcome data.
    for periods, values, intervals, color, fill in (
        ([-4, -3, -2], [-0.05, 0.01, -0.03], [0.27, 0.24, 0.19], DIAGNOSTIC, BG),
        ([0, 1, 2, 3], [0.16, 0.32, 0.51, 0.72], [0.19, 0.19, 0.23, 0.26], EFFECT, EFFECT),
    ):
        ax.errorbar(periods, values, yerr=intervals, color=color, markerfacecolor=fill,
                    markeredgewidth=1.45, marker="o", markersize=6, linewidth=1.4,
                    elinewidth=1.2, capsize=3, zorder=4)
    ax.plot(REFERENCE, 0, marker="D", markersize=6.5, markerfacecolor=BG,
            markeredgecolor=BASELINE, markeredgewidth=1.45, zorder=5)
    ax.axhline(0, color=AXIS, linestyle=(0, (4, 3)), linewidth=1)
    ax.axvline(0, color=EFFECT, alpha=0.24, linewidth=1.5)
    ax.set_xlim(min(HORIZONS) - 0.42, max(HORIZONS) + 0.42)
    ax.set_ylim(-0.48, 1.10)
    ax.set_xticks(HORIZONS, labels)
    ax.set_yticks([0, 0.5, 1], ["0", "0.5", "1"])
    ax.set_xlabel(r"Event time ($\ell$)", labelpad=12)
    ax.set_ylabel("Estimate", labelpad=6)
    ax.grid(axis="y", color=GRID, linewidth=0.75)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("bottom", "left"):
        ax.spines[side].set_color(AXIS)


def point_key(label, color, fill, marker="o"):
    return Line2D([], [], linestyle="none", marker=marker, markersize=7, color=color,
                  markeredgewidth=1.4, markerfacecolor=fill, label=label)


def main():
    plt.rcParams.update({
        "font.family": ["Segoe UI", "DejaVu Sans"],
        "font.size": 11,
        "text.color": INK,
        "axes.labelcolor": MUTED,
        "axes.facecolor": BG,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
    })
    fig = plt.figure(figsize=(15, 7.2), facecolor=BG)
    fig.text(0.043, 0.934, "Event-study logic", fontsize=29, weight="bold", va="top")
    fig.text(0.044, 0.831, "From staggered adoption to effects by time since treatment",
             fontsize=15, color=MUTED, va="center")
    for y in (0.779, 0.118):
        fig.add_artist(Line2D([0.043, 0.955], [y, y], transform=fig.transFigure,
                              color=GRID, linewidth=1))

    panels = (
        (0.043, 0.249, "1", "Staggered adoption", "Cohorts start treatment in different years."),
        (0.363, 0.250, "2", "Align in event time", "Each cohort's first treated year becomes 0."),
        (0.700, 0.255, "3", "Estimate dynamic effects", "Combine the cohorts observed at each horizon."),
    )
    axes = []
    for left, width, number, title, subtitle in panels:
        fig.text(left, 0.715, number, fontsize=16, color=MUTED, weight="semibold", va="center")
        fig.text(left + 0.025, 0.715, title, fontsize=17, weight="bold", va="center")
        fig.text(left, 0.655, subtitle, fontsize=11.5, color=MUTED, va="center")
        ax = fig.add_axes([left, 0.309, width, 0.301])
        ax.tick_params(axis="both", length=0, pad=6)
        axes.append(ax)

    event_labels = [f"{t:+d}" if t > 0 else str(t) for t in HORIZONS]
    timeline(axes[0], YEARS, "Calendar year")
    timeline(axes[1], HORIZONS, r"Event time ($\ell$)", event_labels)
    axes[1].axvspan(-0.17, 0.17, color=EFFECT, alpha=0.10, linewidth=0)
    for name, start, color, row in COHORTS:
        draw_cohort(axes[0], YEARS, start, name, color, row)
        if start is not None:
            draw_cohort(axes[1], OBSERVED[start], 0, name, color, row)
    axes[1].text(min(HORIZONS), 0.52, "Blank = cohort not observed", color=MUTED, fontsize=11)
    estimate_plot(axes[2], event_labels)

    fig.legend(handles=[point_key("Untreated", INK, BG), point_key("Treated", INK, INK)],
               loc="center left", bbox_to_anchor=(0.038, 0.174), ncols=2,
               handletextpad=0.35, columnspacing=1.2, frameon=False)
    fig.text(0.363, 0.174, "Never-treated units have no event time.", color=MUTED, va="center")
    fig.legend(handles=[point_key("Pre-treatment diagnostic", DIAGNOSTIC, BG),
                        point_key("Post-treatment effect", EFFECT, EFFECT)],
               loc="center left", bbox_to_anchor=(0.693, 0.190), ncols=2,
               handletextpad=0.25, columnspacing=0.72, frameon=False, fontsize=10.3)
    fig.legend(handles=[point_key("Reference: fixed at zero, not estimated", BASELINE, BG, "D")],
               loc="center left", bbox_to_anchor=(0.693, 0.146),
               handletextpad=0.25, frameon=False, fontsize=10.3)
    fig.text(0.043, 0.060,
             r"At $\ell = +2$ and $+3$, only the early cohort contributes to the estimate.",
             fontsize=12, color=MUTED, va="center")
    fig.savefig(OUTPUT, dpi=200, facecolor=BG)
    plt.close(fig)


if __name__ == "__main__":
    main()
