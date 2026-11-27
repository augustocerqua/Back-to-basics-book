"""Illustrate a 19.2-second forecast-based evaluation of a workplace safety reform."""

from io import BytesIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from PIL import Image


OUTPUT = Path(__file__).resolve().parents[1] / "images" / "forecast-based-workplace-safety-animation.gif"
WIDTH_PX = 1200
HEIGHT_PX = 675
DPI = 120
FOCUS = 4
EXAMPLE_MONTH = 12

BACKGROUND = "#FBFAF7"
INK = "#20252B"
MUTED = "#53616A"
GRID = "#E1E4E6"
OBSERVED = "#D4513F"
FORECAST = "#275D8C"
EFFECT = "#25834D"
CUTOFF = "#3E454B"

STEPS = (
    (14, 2800, "One reform for all firms",
     "No untreated firms are available within the country."),
    (13, 2800, "Learn from the period before the reform",
     "Fit a trend and seasonal pattern using only pre-reform accident rates."),
    (14, 2900, "Forecast accidents without the reform",
     "The forecast extends the fitted pattern without using post-reform accident rates."),
    (17, 3500, "Compare the forecast with what happened",
     "For each month, subtract the forecast without reform from the observed rate."),
    (15, 3000, "Average the monthly gaps within each firm",
     "Each firm's estimate is the mean of its post-reform monthly gaps."),
    (17, 4200, "Average across firms and compare by size",
     "A later shock unrelated to the reform could also create a post-reform gap."),
)


def smoothstep(value):
    value = np.clip(value, 0.0, 1.0)
    return value * value * (3.0 - 2.0 * value)


def progress(phase, start, end):
    return smoothstep((phase - start) / (end - start))


def build_data():
    rng = np.random.default_rng(123)
    months = np.arange(-36, 25)
    n_firms = 9
    sizes = np.repeat(np.array(["Small", "Medium", "Large"]), 3)
    firm_names = np.array([f"Firm {i}" for i in range(1, n_firms + 1)])

    intercepts = np.array([8.0, 9.1, 10.0, 7.5, 8.8, 9.7, 7.1, 8.2, 9.2])
    slopes = np.array([-0.008, 0.004, -0.003, 0.007, -0.004, 0.003, 0.002, -0.006, 0.005])
    amplitudes = np.array([0.55, 0.70, 0.60, 0.48, 0.62, 0.52, 0.44, 0.58, 0.50])
    phases = np.linspace(0.0, np.pi, n_firms)

    true_no_reform = np.empty((months.size, n_firms))
    observed = np.empty_like(true_no_reform)
    for i in range(n_firms):
        seasonal = amplitudes[i] * np.sin(2 * np.pi * months / 12 + phases[i])
        common_cycle = 0.18 * np.cos(2 * np.pi * months / 24)
        true_no_reform[:, i] = intercepts[i] + slopes[i] * months + seasonal + common_cycle
        observed[:, i] = true_no_reform[:, i] + rng.normal(0, 0.16, months.size)

    post = months >= 0
    size_effect = {"Small": -1.45, "Medium": -2.05, "Large": -2.65}
    for i, size in enumerate(sizes):
        ramp = 1 - np.exp(-(months[post] + 1) / 4.0)
        observed[post, i] += size_effect[size] * ramp

    pre = months < 0
    design = np.column_stack(
        [
            np.ones(months.size),
            months,
            np.sin(2 * np.pi * months / 12),
            np.cos(2 * np.pi * months / 12),
            np.sin(2 * np.pi * months / 24),
            np.cos(2 * np.pi * months / 24),
        ]
    )
    forecasts = np.empty_like(observed)
    for i in range(n_firms):
        coefficients = np.linalg.lstsq(design[pre], observed[pre, i], rcond=None)[0]
        forecasts[:, i] = design @ coefficients

    firm_effects = (observed[post] - forecasts[post]).mean(axis=0)
    overall_effect = firm_effects.mean()
    group_effects = np.array([firm_effects[sizes == size].mean() for size in ["Small", "Medium", "Large"]])

    return {
        "months": months,
        "observed": observed,
        "forecasts": forecasts,
        "firm_names": firm_names,
        "firm_effects": firm_effects,
        "overall_effect": overall_effect,
        "group_effects": group_effects,
    }


def draw_main_panel(ax, step, phase, data):
    months = data["months"]
    observed = data["observed"]
    forecasts = data["forecasts"]
    pre = months < 0
    post = months >= 0
    past, actual, forecast = observed[pre, FOCUS], observed[post, FOCUS], forecasts[post, FOCUS]
    post_months = months[post]
    example = np.searchsorted(post_months, EXAMPLE_MONTH)

    ax.axvspan(0, post_months[-1] + 0.5, color="#EEF0EE", zorder=0)
    if step <= 1:
        alpha = 0.54 if step == 0 else 0.28 * (1 - progress(phase, 0, 0.48))
        ax.plot(months[pre], observed[pre], color=MUTED, linewidth=1.15, alpha=alpha)
    if step >= 1:
        ax.plot(months[pre], past, color=OBSERVED, linewidth=2.6, zorder=4)
    if step == 1:
        ax.plot(months[pre], forecasts[pre, FOCUS], color=FORECAST, linewidth=2,
                linestyle=(0, (5, 3)), alpha=progress(phase, 0.08, 0.62), zorder=5)
    if step >= 2:
        fraction = progress(phase, 0, 0.64) if step == 2 else 1
        n = 1 + int((post_months.size - 1) * fraction)
        ax.plot(post_months[:n], forecast[:n], color=FORECAST, linewidth=2.5,
                linestyle=(0, (5, 3)), zorder=5)

    show_example = False
    if step >= 3:
        fraction = progress(phase, 0, 0.52) if step == 3 else 1
        n = 1 + int((post_months.size - 1) * fraction)
        ax.plot(post_months[:n], actual[:n], color=OBSERVED, linewidth=2.6, zorder=4)
        show_example = step == 3 and n > example
        if show_example:
            ax.scatter([EXAMPLE_MONTH] * 2, [actual[example], forecast[example]], s=38,
                       color=[OBSERVED, FORECAST], edgecolor=BACKGROUND, zorder=7)
            ax.annotate("", (EXAMPLE_MONTH, forecast[example]), (EXAMPLE_MONTH, actual[example]),
                        arrowprops={"arrowstyle": "<->", "color": EFFECT, "lw": 2.2}, zorder=6)
        if step >= 4:
            alpha = 0.16 * progress(phase, 0, 0.48) if step == 4 else 0.16
            ax.fill_between(post_months, actual, forecast, color=EFFECT, alpha=alpha, zorder=2)

    ax.axvline(0, color=CUTOFF, linewidth=1.55, linestyle=(0, (4, 3)), zorder=3)
    ax.annotate("Reform begins", (0, 1), xycoords=ax.get_xaxis_transform(), xytext=(6, -8),
                textcoords="offset points", va="top", color=CUTOFF, fontsize=9.5, weight="bold")
    ax.set_xlim(months[0] - 0.5, months[-1] + 0.5)
    ax.set_ylim(5.1, 11.7)
    ax.set_xticks([-36, -24, -12, 0, 12, 24])
    ax.set_xticklabels(["-36", "-24", "-12", "0", "+12", "+24"])
    ax.set_yticks([6, 7, 8, 9, 10, 11])
    ax.set_xlabel("Months relative to reform", fontsize=11, weight="bold", color=INK)
    ax.set_ylabel("Accidents per 1,000 workers", fontsize=11, weight="bold", color=INK)
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.tick_params(colors="#5C646B", labelsize=9)
    for spine in ax.spines.values():
        spine.set_visible(False)
    return (actual[example], forecast[example]) if show_example else None


def draw_summary_panel(ax, step, phase, data, example):
    def label(x, y, value, size=11, color=MUTED, **kwargs):
        return ax.text(x, y, value, transform=ax.transAxes, color=color, fontsize=size,
                       va="top", **kwargs)

    if step < 4:
        ax.axis("off")
        if step == 0:
            label(0, 0.96, "All firms treated", 15, INK, weight="bold")
            x = np.tile(np.linspace(0.13, 0.49, 3), 3)
            y = np.repeat(np.linspace(0.47, 0.72, 3), 3)
            ax.scatter(x, y, s=105, color=OBSERVED, transform=ax.transAxes)
            label(0, 0.35, "Each dot is one firm.\nAll are subject to the reform.")
        elif step == 1:
            label(0, 0.96, "Firm 5", 15, INK, weight="bold")
            label(0, 0.77, "36 months", 19, OBSERVED, weight="bold")
            label(0, 0.63, "of pre-reform data\nto fit this firm's pattern.")
            label(0, 0.34, "Repeat for every firm.")
        elif step == 2:
            label(0, 0.96, "Without the reform", 15, INK, weight="bold")
            label(0, 0.78, "The dashed blue line is a\nforecast for Firm 5, not an\nuntreated comparison firm.")
        else:
            label(0, 0.96, "Firm 5, month +12", 15, INK, weight="bold")
            if example is not None:
                actual, forecast = example
                label(0, 0.76, "Observed", color=OBSERVED, weight="bold")
                label(0.96, 0.76, f"{actual:.2f}", 13, OBSERVED, ha="right", weight="bold")
                label(0, 0.61, "Forecast", color=FORECAST, weight="bold")
                label(0.96, 0.61, f"{forecast:.2f}", 13, FORECAST, ha="right", weight="bold")
                ax.plot([0, 0.96], [0.51, 0.51], color=GRID, transform=ax.transAxes)
                label(0, 0.45, "Difference", color=EFFECT, weight="bold")
                label(0.96, 0.45, f"{actual - forecast:.2f}", 13, EFFECT, ha="right", weight="bold")
                label(0, 0.27, "Fewer accidents than forecast,\nper 1,000 workers.", 10.1)
        return

    if step == 4:
        labels, effects = data["firm_names"], data["firm_effects"]
        title = "Mean gap by firm"
    else:
        labels = ("All firms", "Small", "Medium", "Large")
        effects = np.r_[data["overall_effect"], data["group_effects"]]
        title = "Average effects by size"
    y = np.arange(len(labels), 0, -1)
    for i, (effect, row) in enumerate(zip(effects, y)):
        start = 0.43 * i / len(labels)
        alpha = progress(phase, start, start + 0.22)
        emphasized = (i == FOCUS) if step == 4 else (i == 0)
        color = EFFECT if emphasized else FORECAST
        ax.plot([effect, 0], [row, row], color=GRID, linewidth=1.5, alpha=alpha, zorder=2)
        ax.scatter(effect, row, s=55 if emphasized else 38, color=color,
                   edgecolor=BACKGROUND, alpha=alpha, zorder=4)
        ax.annotate(f"{effect:.2f}", (effect, row), xytext=(6, 0), textcoords="offset points",
                    va="center", color=color, fontsize=9.5, alpha=alpha, zorder=5,
                    bbox={"facecolor": BACKGROUND, "edgecolor": "none", "pad": 1, "alpha": alpha})
    ax.axvline(0, color=CUTOFF, linewidth=1.15, linestyle=(0, (4, 3)), zorder=1)
    ax.set_yticks(y, labels)
    ax.set_ylim(0.45, len(labels) + 0.55)
    ax.set_xlim(-3.05, 0.3)
    ax.set_xticks([-3, -2, -1, 0])
    ax.set_title(title, fontsize=12.5, weight="bold", color=INK, pad=10)
    ax.set_xlabel("Gap per 1,000 workers", fontsize=10, weight="bold", color=INK)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.tick_params(colors="#5C646B", labelsize=8)
    for spine in ax.spines.values():
        spine.set_visible(False)


def render_frame(step, phase, data):
    fig = plt.figure(figsize=(WIDTH_PX / DPI, HEIGHT_PX / DPI), dpi=DPI, facecolor=BACKGROUND)
    ax = fig.add_axes([0.075, 0.17, 0.592, 0.61], facecolor=BACKGROUND)
    sax = fig.add_axes([0.755, 0.193, 0.215, 0.55], facecolor=BACKGROUND)

    example = draw_main_panel(ax, step, phase, data)
    draw_summary_panel(sax, step, phase, data, example)

    _, _, title, footer = STEPS[step]
    fig.text(0.05, 0.955, f"STEP {step + 1} OF {len(STEPS)}", va="top",
             fontsize=10, color=MUTED, weight="bold")
    fig.text(0.05, 0.915, title, va="top", fontsize=20, weight="bold", color=INK)
    fig.add_artist(Line2D([0.690, 0.690], [0.17, 0.781], transform=fig.transFigure,
                          color=GRID, linewidth=1))
    handles = [Line2D([], [], color=MUTED if step == 0 else OBSERVED, linewidth=2.4,
                      label="Observed rates, all firms" if step == 0 else "Observed rate, Firm 5")]
    if step >= 1:
        handles.append(Line2D([], [], color=FORECAST, linewidth=2.4, linestyle=(0, (5, 3)),
                              label="Fit to pre-reform data" if step == 1 else "Forecast without reform"))
    fig.legend(handles=handles, loc="center left", bbox_to_anchor=(0.073, 0.813),
               ncols=len(handles), frameon=False, fontsize=10.4, labelcolor=INK)
    fig.text(0.05, 0.065, footer, va="center", fontsize=11, color=INK, weight="semibold")

    buffer = BytesIO()
    fig.savefig(buffer, format="png", dpi=DPI, facecolor=BACKGROUND)
    plt.close(fig)
    buffer.seek(0)
    return Image.open(buffer).convert("RGB")


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    data = build_data()
    frames, durations = [], []
    for step, (count, duration_ms, _, _) in enumerate(STEPS):
        # GIF durations are stored in centiseconds. Round boundaries, not individual lengths.
        cuts = [10 * round(i * duration_ms / (10 * count)) for i in range(count + 1)]
        frames.extend(render_frame(step, i / (count - 1), data) for i in range(count))
        durations.extend(end - start for start, end in zip(cuts, cuts[1:]))

    palette_source = frames[-1].convert("P", palette=Image.Palette.ADAPTIVE, colors=256)
    palette = palette_source.getpalette()
    gif_frames = []
    for frame in frames:
        paletted = frame.quantize(palette=palette_source, dither=Image.Dither.NONE)
        paletted.putpalette(palette)
        gif_frames.append(paletted)

    gif_frames[0].save(
        OUTPUT,
        save_all=True,
        append_images=gif_frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
        disposal=1,
    )


if __name__ == "__main__":
    main()
