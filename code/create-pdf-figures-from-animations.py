"""Build the PDF illustrations for Chapters 8-12 from the animation data."""

from pathlib import Path
import runpy

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np


HERE = Path(__file__).resolve().parent
IMAGES = HERE.parent / "images"
INK = "#20252B"
MUTED = "#4E5D67"
GRID = "#DBE1E4"
BLUE = "#275D8C"
RED = "#B64131"
GREEN = "#237047"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "text.color": INK,
    "axes.labelcolor": INK,
    "axes.titlecolor": INK,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": GRID,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
})


def animation(name):
    with plt.rc_context():
        return runpy.run_path(str(HERE / f"create-{name}-animation.py"))


def save(fig, name):
    fig.savefig(IMAGES / f"{name}.png", dpi=260, facecolor="white")
    plt.close(fig)


def panel(ax, title):
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold", pad=10)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, pad=5)


def dollars(value):
    return ("\u2212" if value < 0 else "") + rf"\${abs(value):,.0f}"


def iv_figure():
    a = animation("iv-draft-lottery")
    fig, axes = plt.subplots(
        1, 2, figsize=(8.3, 3.55),
        gridspec_kw={"left": .045, "right": .965, "top": .75,
                     "bottom": .29, "wspace": .18},
    )
    fig.text(.045, .92, "Vietnam draft lottery: from eligibility to the Wald ratio",
             fontsize=15, fontweight="bold")

    not_eligible = r"Not eligible ($Z_i=0$)"
    eligible = r"Eligible ($Z_i=1$)"
    for ax, title in zip(axes, ["A  Share who served", "B  Average later earnings"]):
        panel(ax, title)
        ax.set(xlim=(0, 1), ylim=(-.1, 2.25))
        ax.set_axis_off()
        for y, label, color in [(1.6, not_eligible, BLUE), (.65, eligible, RED)]:
            ax.text(0, y + .25, label, color=color, fontweight="medium")
        ax.axhline(0, color=GRID, lw=1)

    for y, rate, color in [(1.6, a["SERVICE_RATE_0"], BLUE),
                           (.65, a["SERVICE_RATE_1"], RED)]:
        axes[0].barh(y, .61 * rate, height=.22, color=color)
        count = round(rate * a["GROUP_SIZE"])
        axes[0].text(.61 * rate + .03, y,
                     f"{rate:.1%} ({count} of {a['GROUP_SIZE']})", va="center")
    for y, value in [(1.6, a["EARNINGS_0"]), (.65, a["EARNINGS_1"])]:
        axes[1].text(0, y, dollars(value), va="center", fontsize=12)

    fig.text(.045, .237, f"First stage: +{100 * a['FIRST_STAGE']:g} percentage points",
             fontsize=10.5)
    fig.text(.543, .237, f"Reduced form: {dollars(a['REDUCED_FORM'])}", fontsize=10.5)
    fig.add_artist(Line2D([.045, .955], [.172, .172], transform=fig.transFigure,
                          color=GRID, lw=1))
    fig.text(.045, .065,
             f"Wald estimate for compliers:  {dollars(a['REDUCED_FORM'])} "
             f"\u00f7 {a['FIRST_STAGE']:g} = {dollars(a['LATE'])}",
             fontsize=13, fontweight="bold", color=GREEN)
    save(fig, "iv-draft-lottery-static")


def rd_figure():
    d = animation("rdd-intuition")["build_data"]()
    x, y, treated = d["running"], d["outcome"], d["treatment"]
    h = d["bandwidth"]
    fig, (rule, fit) = plt.subplots(
        1, 2, figsize=(8.3, 3.5),
        gridspec_kw={"left": .09, "right": .975, "top": .85,
                     "bottom": .22, "wspace": .34},
    )
    for ax in (rule, fit):
        ax.set(xlim=(-1.35, 1.35), xlabel="Score relative to cutoff",
               xticks=[-1, -.5, 0, .5, 1])
        ax.axvline(0, color=MUTED, ls="--", lw=1, zorder=2)

    panel(rule, "A  The cutoff assigns the award")
    rule.set(ylim=(-.37, 1.55), yticks=[])
    rule.spines["left"].set_visible(False)
    for mask, level, color, name, side in [
        (~treated, 0, BLUE, "Letter of\ncommendation", -0.66),
        (treated, 1, RED, "Certificate\nof Merit", 0.69),
    ]:
        rule.scatter(x[mask], np.full(mask.sum(), level), s=13, color=color, alpha=.7)
        rule.text(side, level + .12, name, ha="center", va="bottom",
                  color=color, fontweight="medium")
    rule.text(0, 1.43, "Cutoff", va="bottom", ha="center", color=MUTED,
              bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})

    panel(fit, "B  Estimate the jump at the cutoff")
    fit.set(ylabel="Later outcome", ylim=(37, 77), yticks=[40, 50, 60, 70])
    fit.grid(axis="y", color=GRID, lw=.6)
    fit.axvspan(-h, h, color="#EAF0F3", zorder=0)
    near = np.abs(x) <= h
    fit.scatter(x[~near], y[~near], s=13, color="#A4ADB4", alpha=.65, zorder=3)
    for mask, coefs, color, interval in [
        (~treated, d["left_coef"], BLUE, (-h, 0)),
        (treated, d["right_coef"], RED, (0, h)),
    ]:
        fit.scatter(x[mask & near], y[mask & near], s=16, color=color, alpha=.6, zorder=3)
        fit.plot(interval, np.polyval(coefs, interval), color=color, lw=2.5, zorder=4)
        fit.scatter(0, coefs[-1], color=color, s=36, edgecolor="white", zorder=6)
    low, high = d["left_coef"][-1], d["right_coef"][-1]
    fit.annotate("", (0, high), (0, low),
                 arrowprops={"arrowstyle": "<->", "color": GREEN, "lw": 2}, zorder=5)
    fit.text(.13, (low + high) / 2, f"Jump: {high - low:.1f}", color=GREEN,
             va="center", fontweight="bold")
    fig.text(.558, .045, "Shaded window: students used to fit the two lines",
             color=MUTED, fontsize=9.5)
    save(fig, "rdd-certificate-of-merit-static")


def scm_figure():
    d = animation("scm-germany")["build_data"]()
    fig, (weights, paths) = plt.subplots(
        1, 2, figsize=(8.3, 3.6),
        gridspec_kw={"left": .17, "right": .96, "top": .85, "bottom": .2,
                     "width_ratios": [1, 2.3], "wspace": .42},
    )
    panel(weights, "A  Weight the donors")
    y = np.arange(len(d["donor_names"]))
    shares = 100 * d["weights"]
    weights.barh(y, shares, color="#857133", height=.53)
    weights.set(xlim=(0, 47), yticks=y, yticklabels=d["donor_names"],
                xticks=[], xlabel="Weights sum to 100%")
    weights.invert_yaxis()
    weights.spines["bottom"].set_visible(False)
    for i, share in enumerate(shares):
        weights.text(share + 2, i, f"{share:.0f}%", va="center", fontsize=10)

    panel(paths, "B  Compare observed and synthetic paths")
    years, actual, synth = d["years"], d["observed_west"], d["synthetic"]
    post = years >= 1990
    paths.fill_between(years, actual, synth, where=post, color="#E5F0E8")
    paths.plot(years, actual, color=RED, lw=2.3, label="West Germany")
    paths.plot(years, synth, color=BLUE, lw=2.1, ls="--", label="Synthetic West Germany")
    paths.axvline(1990, color=MUTED, lw=1, ls=":")
    paths.text(1990, 61, "Reunification", color=MUTED, ha="left", va="bottom", fontsize=9.5)
    paths.set(xlim=(1959, 2005), ylim=(58, 110), xticks=[1960, 1970, 1980, 1990, 2000],
              xlabel="Year", ylabel="GDP per capita index")
    paths.grid(axis="y", color=GRID, lw=.65)
    paths.legend(loc="upper left", frameon=False, handlelength=2.5)
    paths.annotate("", (years[-1], synth[-1]), (years[-1], actual[-1]),
                   arrowprops={"arrowstyle": "<->", "color": GREEN, "lw": 2})
    paths.text(years[-1] - 1.1, (actual[-1] + synth[-1]) / 2, "Gap", color=GREEN,
               ha="right", va="center", fontweight="bold", fontsize=10)
    save(fig, "scm-germany-reunification-static")


def forecast_figure():
    a = animation("forecast-based-workplace-safety")
    d = a["build_data"]()
    focus, example = a["FOCUS"], a["EXAMPLE_MONTH"]
    firm = d["firm_names"][focus]
    months = d["months"]
    observed, forecast = d["observed"][:, focus], d["forecasts"][:, focus]
    pre, post = months < 0, months >= 0

    fig = plt.figure(figsize=(8.3, 5.3))
    grid = fig.add_gridspec(2, 2, left=.09, right=.975, top=.86, bottom=.125,
                           hspace=.60, wspace=.28, height_ratios=[1.28, 1])
    predict = fig.add_subplot(grid[0, 0])
    compare = fig.add_subplot(grid[0, 1])
    means = fig.add_subplot(grid[1, 1])
    panel(predict, "A  Forecast without the reform")
    panel(compare, "B  Compare with what happened")

    for ax in (predict, compare):
        ax.set(xlim=(-37, 25), ylim=(5.9, 10.4), xticks=[-36, -24, -12, 0, 12, 24],
               yticks=[6, 7, 8, 9, 10], xlabel="Months relative to reform")
        ax.plot(months[pre], observed[pre], color=RED, lw=1.8)
        ax.plot(months[post], forecast[post], color=BLUE, ls="--", lw=2)
        ax.axvline(0, lw=1, ls=":", color=MUTED)
        ax.text(1.4, 10.32, "Reform", color=MUTED, va="top", fontsize=9,
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})
        ax.grid(axis="y", color=GRID, lw=.6)
    predict.set_ylabel("Accidents per 1,000 workers")
    predict.text(-35, 6.2, firm, color=MUTED)
    compare.plot(months[post], observed[post], color=RED, lw=1.8)
    compare.fill_between(months[post], observed[post], forecast[post], color="#E5F0E8")
    i = np.searchsorted(months, example)
    compare.scatter([example, example], [observed[i], forecast[i]], color=[RED, BLUE],
                    s=22, zorder=4)
    compare.annotate("", (example, forecast[i]), (example, observed[i]),
                     arrowprops={"arrowstyle": "<->", "color": GREEN, "lw": 1.7})

    fig.legend(handles=[
        Line2D([], [], color=RED, lw=1.8, label="Observed"),
        Line2D([], [], color=BLUE, ls="--", lw=2, label="Forecast without reform"),
    ], loc="upper center", bbox_to_anchor=(.55, .98), frameon=False, ncol=2)

    summary = fig.add_subplot(grid[1, 0])
    summary.set_axis_off()
    panel(summary, "C  Average the gaps")
    summary.text(0, .86, f"One month ({firm}, month +{example}):",
                 transform=summary.transAxes)
    summary.text(0, .65, f"{observed[i]:.2f} \u2212 {forecast[i]:.2f} = "
                 f"{observed[i] - forecast[i]:.2f}",
                 transform=summary.transAxes, fontweight="bold", color=GREEN)
    summary.text(0, .37, f"All post-reform months ({firm}):",
                 transform=summary.transAxes)
    summary.text(0, .16, f"Average monthly gap = {d['firm_effects'][focus]:.2f}",
                 transform=summary.transAxes, fontweight="bold", color=GREEN)

    panel(means, "Average across firms")
    effects = [d["overall_effect"], *d["group_effects"]]
    rows = np.arange(len(effects))
    colors = [GREEN, BLUE, BLUE, BLUE]
    means.hlines(rows, effects, 0, colors=colors, alpha=.44, lw=2)
    means.scatter(effects, rows, color=colors, s=33, zorder=3)
    means.set(yticks=rows, yticklabels=["All firms", "Small", "Medium", "Large"],
              xlim=(-3.02, .12), xticks=[-3, -2, -1, 0],
              xlabel="Difference in accidents per 1,000 workers")
    means.invert_yaxis()
    means.axvline(0, lw=1, color=MUTED)
    means.spines["left"].set_visible(False)
    for row, effect in zip(rows, effects):
        means.text(effect - .12, row, f"{effect:.2f}", color=INK, ha="right", va="center",
                   fontsize=10)
    save(fig, "forecast-based-workplace-safety-static")


def causal_tree_figure():
    a = animation("causal-tree-energy")
    d = a["build_data"]()
    fig, (tree, estimates) = plt.subplots(
        1, 2, figsize=(8.3, 3.55),
        gridspec_kw={"left": .04, "right": .97, "top": .85, "bottom": .07, "wspace": .19},
    )
    discovery = a["DISCOVERY"]
    estimation = a["ESTIMATION"]
    for ax, title in [
        (tree, "A  Choose the splits"),
        (estimates, "B  Use the same DIM in every leaf"),
    ]:
        panel(ax, title)
        ax.set(xlim=(0, 1), ylim=(0, 1))
        ax.set_axis_off()

    tree.text(0, .97, f"Discovery sample: {d['n_discovery']} households",
              color=discovery, va="top", fontsize=11, weight="bold")
    tree.text(.44, .77, "Baseline electricity use", ha="center", weight="bold")
    tree.text(.70, .44, "Home age", ha="center", weight="bold")
    for parent, left, right, y in [(.44, .16, .70, .68), (.70, .48, .92, .35)]:
        tree.vlines(parent, y, y + .06, color=MUTED, lw=1.1)
        tree.hlines(y, left, right, color=MUTED, lw=1.1)
        tree.vlines([left, right], y - .045, y, color=MUTED, lw=1.1)

    use, age = a["USE_CUTOFF"], a["AGE_CUTOFF"]
    for x, y, label in [
        (.16, .56, f"\u2264 {use:,} kWh"), (.70, .56, f"> {use:,} kWh"),
        (.48, .22, f"\u2264 {age} years"), (.92, .22, f"> {age} years"),
    ]:
        tree.text(x, y, label, ha="center", color=discovery, fontsize=11)

    for i, (x, y, label) in enumerate([
        (.16, .45, "Lower use"), (.48, .08, "Newer home"), (.92, .08, "Older home"),
    ]):
        tree.text(x, y, f"{i + 1}  {label}", ha="center", fontsize=10, weight="bold",
                  bbox={"fc": a["LEAF_FILLS"][i], "ec": "none", "pad": 3})

    estimates.text(0, .97, f"Estimation sample: {d['n_estimation']} households",
                   color=estimation, va="top", fontsize=10.5, weight="bold")
    estimates.text(0, .80, "Difference in means (DIM)", va="top", weight="bold")
    estimates.text(0, .68, "Mean with advice \u2212 mean without advice",
                   va="top", fontsize=10)

    means = d["estimation_means"]
    effects = means[:, 0] - means[:, 1]
    for i, (y, name, effect) in enumerate(zip([.51, .38, .25], a["LEAF_NAMES"], effects)):
        estimates.hlines(y + .06, 0, 1, color=GRID, lw=.7)
        estimates.text(0, y, f"{i + 1}  {name}", va="center", fontsize=10)
        estimates.text(1, y, f"{effect:+.1f} kWh", ha="right", va="center",
                       color=estimation, weight="bold")

    advised, control = means[2]
    estimates.text(0, .06, f"Leaf 3: {advised:.1f} \u2212 {control:.1f} = {effects[2]:.1f} kWh",
                   va="center", fontsize=10, color=estimation)
    save(fig, "causal-tree-energy-worked-example-static")


if __name__ == "__main__":
    iv_figure()
    rd_figure()
    scm_figure()
    forecast_figure()
    causal_tree_figure()
