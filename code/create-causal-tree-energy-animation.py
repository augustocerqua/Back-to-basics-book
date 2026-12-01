"""Animate the discovery and estimation steps of a stylized honest causal tree."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image


OUTPUT = Path(__file__).resolve().parents[1] / "images" / "causal-tree-energy-worked-example.gif"
DURATIONS_MS = [5250, 6450, 6450, 6750, 9300, 9000]
USE_CUTOFF = 4000
AGE_CUTOFF = 20
BACKGROUND = "#F8FAFB"
INK = "#152C3A"
MUTED = "#475D69"
GRID = "#D9E1E5"
ADVICE = "#AF4934"
CONTROL = "#286089"
DISCOVERY = "#805913"
ESTIMATION = "#136C66"
LEAF_FILLS = ["#E5EFEF", "#F3ECDA", "#E7ECEF"]
LEAF_NAMES = ["Lower use", "Higher use, newer home", "Higher use, older home"]

STEPS = [
    ("Start with a randomized trial", "Random assignment makes the advice and control groups comparable on average."),
    ("Give each sample a different job", "Both samples contain households with advice and households without it."),
    ("First split: earlier electricity use", "A causal tree looks for differences in the effect of advice, not just in savings."),
    ("Second split: home age, for higher-use homes only", "Choose the splits in the discovery sample. Then keep the tree fixed."),
    ("Keep the tree fixed and estimate its effects", "Use only the estimation sample to calculate the final effects."),
    ("Apply the same estimator in every leaf", "Only the households being compared change. Different leaf effects show estimated heterogeneity."),
]


def build_data():
    rng = np.random.default_rng(123)
    n = 1600
    use = rng.uniform(2000, 6500, n)
    age = rng.uniform(1, 50, n)
    assigned = rng.binomial(1, 0.5, n).astype(bool)
    leaf = np.where(use <= USE_CUTOFF, 0, np.where(age <= AGE_CUTOFF, 1, 2))
    true_effect = np.array([80.0, 210.0, 420.0])[leaf]
    savings = 25 + 0.006 * (use - 4000) + 0.35 * age + rng.normal(0, 105, n)
    savings += assigned * true_effect
    discovery = rng.random(n) < 0.5

    def means(mask):
        return np.array([savings[mask & assigned].mean(), savings[mask & ~assigned].mean()])

    discovery_means = [means(discovery & (leaf == i)) for i in range(3)]
    high_means = means(discovery & (leaf > 0))
    estimation_means = np.array([means(~discovery & (leaf == i)) for i in range(3)])

    display_rng = np.random.default_rng(321)
    # The plots show a fixed subset of households per sample; the means use all of them.
    plotted = [
        display_rng.choice(n, size=110, replace=False),
        display_rng.choice(np.flatnonzero(discovery), size=110, replace=False),
        display_rng.choice(np.flatnonzero(~discovery), size=110, replace=False),
    ]
    return {
        "use": use, "age": age, "assigned": assigned, "leaf": leaf,
        "n": n, "n_discovery": discovery.sum(), "n_estimation": (~discovery).sum(),
        "plotted": plotted,
        "exploratory_effects": [advice - control for advice, control in discovery_means],
        "exploratory_high": high_means[0] - high_means[1],
        "estimation_means": estimation_means,
    }


def label(ax, x, y, text, *, size=11, color=INK, bold=False, ha="left", **kwargs):
    return ax.text(x, y, text, color=color, weight="bold" if bold else "normal",
                   ha=ha, va="center", fontsize=size, **kwargs)


def draw_households(ax, step, data):
    sample = 0 if step == 0 else (1 if step < 4 else 2)
    names = ["Trial sample", "Discovery sample", "Estimation sample"]
    color = [MUTED, DISCOVERY, ESTIMATION][sample]
    ax.set_title(f"{names[sample]} | each dot is a household", loc="left",
                 fontsize=11, color=color, weight="bold", pad=12)
    i = data["plotted"][sample]
    cutoff = USE_CUTOFF / 1000

    if step >= 2:
        ax.axvspan(2, cutoff, color=LEAF_FILLS[0], lw=0, zorder=0)
        ax.axvspan(cutoff, 6.5, color=LEAF_FILLS[1], lw=0, zorder=0)
        ax.axvline(cutoff, color=DISCOVERY, lw=1.7, ls="--", zorder=4)
    if step >= 3:
        ax.fill_between([cutoff, 6.5], AGE_CUTOFF, 52, color=LEAF_FILLS[2], lw=0, zorder=1)
        ax.hlines(AGE_CUTOFF, cutoff, 6.5, color=DISCOVERY, lw=1.7, ls="--", zorder=4)
    if step == 4:
        ax.fill_between([cutoff, 6.5], AGE_CUTOFF, 52, color="#CFE7E2", lw=0, zorder=1)

    for advised, marker, color in [(False, "o", CONTROL), (True, "^", ADVICE)]:
        selected = i[data["assigned"][i] == advised]
        alpha = np.where(data["leaf"][selected] == 2, .92, .25) if step == 4 else .76
        ax.scatter(data["use"][selected] / 1000, data["age"][selected],
                   marker=marker, s=30, color=color, edgecolor=BACKGROUND,
                   linewidth=.4, alpha=alpha, zorder=3)

    if step >= 3:
        for number, (x, y) in enumerate([(2.28, 47), (6.24, 4), (6.24, 47)], start=1):
            label(ax, x, y, str(number), size=10, bold=True, ha="center", zorder=6,
                  bbox={"boxstyle": "circle,pad=.25", "fc": "white", "ec": MUTED, "lw": .8})

    ax.set(xlim=(2, 6.5), ylim=(0, 52), xticks=[2, 3, 4, 5, 6],
           yticks=[0, 10, 20, 30, 40, 50],
           xlabel="Baseline electricity use (1,000 kWh)", ylabel="Home age (years)")
    ax.tick_params(length=0, pad=5)
    ax.grid(color=GRID, linewidth=.7)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_color(GRID)


def divider(ax, y):
    ax.hlines(y, 0, 1, color=GRID, lw=1)


def draw_explanation(ax, step, data):
    if step == 0:
        label(ax, 0, .89, f"{data['n']:,} households", size=21, bold=True)
        label(ax, 0, .73, "The trial randomly assigns each household\n"
                          "to get energy advice or to the control group.", linespacing=1.5)
        divider(ax, .55)
        label(ax, 0, .42, "Before treatment", color=MUTED, bold=True)
        label(ax, 0, .32, "Measure electricity use and home age.")
        label(ax, 0, .18, "After treatment", color=MUTED, bold=True)
        label(ax, 0, .08, "Measure each household's annual savings (kWh).")
    elif step == 1:
        label(ax, 0, .85, f"Discovery: {data['n_discovery']} households",
              size=16, bold=True, color=DISCOVERY)
        label(ax, 0, .70, "Use these households to choose subgroup rules.")
        divider(ax, .52)
        label(ax, 0, .36, f"Estimation: {data['n_estimation']} different households",
              size=15, bold=True, color=ESTIMATION)
        label(ax, 0, .21, "Set these aside until the rules are fixed.")
        label(ax, 0, .06, "This separation is what makes the tree honest.", color=MUTED)
    elif step == 2:
        label(ax, 0, .88, "Try a cutoff at 4,000 kWh per year", size=15, bold=True)
        label(ax, 0, .72, "Discovery contrast: advice minus control", color=DISCOVERY)
        divider(ax, .61)
        rows = [("At most 4,000 kWh", data["exploratory_effects"][0]),
                ("Above 4,000 kWh", data["exploratory_high"])]
        for y, (name, effect) in zip([.49, .32], rows):
            label(ax, 0, y, name, size=12)
            label(ax, 1, y, f"{effect:+.0f} kWh", color=DISCOVERY, size=13, bold=True, ha="right")
        label(ax, 0, .10, "The advice-control gap is larger in the\n"
                          "higher-use group in this sample.", linespacing=1.4, color=MUTED)
    elif step == 3:
        for parent, left, right, y in [(.46, .20, .71, .81), (.71, .51, .91, .39)]:
            ax.vlines(parent, y, y + .07, color=MUTED, lw=1.1)
            ax.hlines(y, left, right, color=MUTED, lw=1.1)
            ax.vlines([left, right], y - .06, y, color=MUTED, lw=1.1)
        label(ax, .46, .95, "Baseline electricity use", size=15, bold=True, ha="center")
        label(ax, .20, .69, "\u2264 4,000 kWh", color=DISCOVERY, ha="center")
        label(ax, .71, .69, "> 4,000 kWh", color=DISCOVERY, ha="center")
        label(ax, .71, .53, "Home age", size=13, bold=True, ha="center")
        label(ax, .51, .27, "\u2264 20 years", color=DISCOVERY, ha="center")
        label(ax, .91, .27, "> 20 years", color=DISCOVERY, ha="center")
        for x, y, name, fill in [(.20, .53, "1  Lower use", LEAF_FILLS[0]),
                                  (.51, .10, "2  Newer home", LEAF_FILLS[1]),
                                  (.91, .10, "3  Older home", LEAF_FILLS[2])]:
            label(ax, x, y, name, ha="center", size=10.5, bold=True,
                  bbox={"fc": fill, "ec": GRID, "pad": 5})
    elif step == 4:
        advice, control = data["estimation_means"][2]
        label(ax, 0, .91, "Difference in means (DIM): Leaf 3", size=16, bold=True)
        label(ax, 0, .77, "Higher use, older home", color=ESTIMATION, bold=True)
        label(ax, 0, .59, "Mean savings with advice", color=ADVICE)
        label(ax, 1, .59, f"{advice:.1f} kWh", color=ADVICE, bold=True, ha="right")
        label(ax, 0, .43, "Mean savings in the control group", color=CONTROL)
        label(ax, 1, .43, f"{control:.1f} kWh", color=CONTROL, bold=True, ha="right")
        divider(ax, .32)
        label(ax, 0, .21, f"{advice:.1f} \u2212 {control:.1f} = {advice - control:.1f} kWh",
              color=ESTIMATION, size=18, bold=True)
        label(ax, 0, .07, "Estimated extra savings per household per year", color=MUTED, size=10)
    else:
        label(ax, 0, .93, "Estimated extra annual savings", size=15, bold=True)
        label(ax, 0, .79, "DIM = mean with advice \u2212 mean without advice",
              color=MUTED, size=10.5)
        effects = data["estimation_means"][:, 0] - data["estimation_means"][:, 1]
        for i, (y, name, effect) in enumerate(zip([.62, .40, .18], LEAF_NAMES, effects), start=1):
            label(ax, 0, y, f"{i}  {name}", size=12)
            label(ax, 1, y, f"{effect:+.1f} kWh", color=ESTIMATION, size=12, bold=True, ha="right")
            ax.hlines(y - .09, 0, effect / 450, lw=5, color=ESTIMATION, alpha=.7)


def render_frame(step, data):
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK,
                         "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED})
    fig = plt.figure(figsize=(12, 6.75), dpi=120, facecolor=BACKGROUND)
    fig.text(.055, .925, "HONEST CAUSAL TREE  /  ENERGY ADVICE", fontsize=11,
             color=MUTED, weight="bold")
    fig.text(.945, .925, f"STEP {step + 1} / {len(STEPS)}", fontsize=11,
             color=MUTED, weight="bold", ha="right")
    fig.text(.055, .855, STEPS[step][0], fontsize=22, weight="bold")
    fig.add_artist(plt.Line2D([.055, .945], [.815, .815], color=GRID, transform=fig.transFigure))

    plot = fig.add_axes([.09, .245, .407, .48], facecolor="white")
    draw_households(plot, step, data)
    notes = fig.add_axes([.55, .23, .395, .52])
    notes.set(xlim=(0, 1), ylim=(0, 1))
    notes.set_axis_off()
    draw_explanation(notes, step, data)

    legend = [plt.Line2D([], [], marker=marker, linestyle="none", markersize=6,
                         color=color, label=name)
              for marker, color, name in [("o", CONTROL, "Control"), ("^", ADVICE, "Energy advice")]]
    fig.legend(handles=legend, ncol=2, frameon=False, fontsize=10.5,
               loc="center", bbox_to_anchor=(.293, .131), handletextpad=.35)
    fig.add_artist(plt.Line2D([.055, .945], [.092, .092], color=GRID, transform=fig.transFigure))
    fig.text(.055, .045, STEPS[step][1], fontsize=11, color=MUTED)

    fig.canvas.draw()
    image = Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert("RGB")
    plt.close(fig)
    return image


def main():
    data = build_data()
    frames = [render_frame(i, data) for i in range(len(STEPS))]
    frames[0].save(OUTPUT, save_all=True, append_images=frames[1:],
                   duration=DURATIONS_MS, loop=0, disposal=1)


if __name__ == "__main__":
    main()
