"""Illustrate local linear RD estimation with triangular kernel weights."""

from io import BytesIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "images" / "rdd-bandwidth-triangular-kernel.gif"
STATIC = OUTPUT.with_suffix(".png")
QA = ROOT / "private" / "rdd-bandwidth-kernel-qa"
SIZE = (1920, 1200)
DPI = 150
CUTOFF = 70.0
WIDE_H = 20.0
NARROW_H = 10.0
BACKGROUND = "#FBFAF7"
INK = "#20252B"
MUTED = "#66717A"
GRID = "#DFE4E7"
CONTROL = "#2C78B8"
TREATED = "#E05A3F"
EFFECT = "#25834D"
WINDOW = "#F2C94C"
MAX_AREA = 150.0
plt.rcParams.update({"font.family": "DejaVu Sans", "text.parse_math": True})


def build_data():
    rng = np.random.default_rng(123)
    scores = np.sort(np.r_[rng.uniform(40, 100, 100), [52, 62, 68, 72, 78, 88]])
    centered = scores - CUTOFF
    outcomes = (
        50 + 0.35 * centered + 0.008 * centered**2
        + 8 * (centered >= 0) + rng.normal(0, 1.9, scores.size)
    )
    return scores, outcomes


def triangular_weights(scores, bandwidth):
    return np.maximum(1 - np.abs(scores - CUTOFF) / bandwidth, 0.0)


def local_linear_fit(scores, outcomes, bandwidth, treated):
    weights = triangular_weights(scores, bandwidth)
    keep = (weights > 0) & ((scores >= CUTOFF) == treated)
    design = np.column_stack([np.ones(keep.sum()), scores[keep] - CUTOFF])
    # Weighted least squares uses sqrt(weights) on both sides of the system.
    root_weights = np.sqrt(weights[keep])
    coefficients, _, rank, _ = np.linalg.lstsq(
        design * root_weights[:, None], outcomes[keep] * root_weights, rcond=None
    )
    assert rank == 2
    return coefficients


def smoothstep(value):
    return value * value * (3 - 2 * value)


def frame_specs():
    specs = [(0, WIDE_H, 0.0, 4000)]
    for fraction in np.linspace(0, 1, 14):
        specs.append((1, 2 + (WIDE_H - 2) * smoothstep(fraction), 0.0, 100))
    specs.append((1, WIDE_H, 0.0, 3600))
    specs.append((2, WIDE_H, 0.0, 6000))
    for fraction in np.linspace(0.1, 1, 10):
        specs.append((3, WIDE_H, fraction, 100))
    specs.append((3, WIDE_H, 1.0, 5000))
    for fraction in np.linspace(0, 1, 21):
        bandwidth = WIDE_H + (NARROW_H - WIDE_H) * smoothstep(fraction)
        specs.append((4, bandwidth, 1.0, 100))
    specs.append((4, NARROW_H, 1.0, 6900))
    assert sum(spec[3] for spec in specs) == 30000
    return specs


def style_axis(ax):
    ax.set_facecolor(BACKGROUND)
    ax.set_xlim(39, 101)
    ax.set_xticks([40, 50, 60, 70, 80, 90, 100])
    ax.tick_params(labelsize=12, colors=MUTED, length=0, pad=7)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color(GRID)


def render_frame(stage, bandwidth, fit_progress, data):
    scores, outcomes = data
    weights = triangular_weights(scores, bandwidth)
    active = weights > 0
    colors = np.where(scores < CUTOFF, CONTROL, TREATED)
    weighted = stage >= 2
    fitted = stage >= 3
    fig = plt.figure(figsize=(SIZE[0] / DPI, SIZE[1] / DPI), dpi=DPI,
                     facecolor=BACKGROUND)
    top = fig.add_axes([0.075, 0.435, 0.64, 0.395])
    kernel = fig.add_axes([0.075, 0.12, 0.64, 0.205], sharex=top)
    style_axis(top)
    style_axis(kernel)
    top.set_ylim(40, 81)
    top.set_yticks([40, 50, 60, 70, 80])
    top.set_ylabel("Outcome", fontsize=15, color=INK, labelpad=12)
    top.tick_params(labelbottom=False)
    kernel.set_ylim(-0.06, 1.17)
    kernel.set_yticks([0, 0.5, 1])
    kernel.set_ylabel("Kernel weight", fontsize=15, color=INK, labelpad=12)
    kernel.set_xlabel("Running variable: test score", fontsize=15,
                      color=INK, labelpad=12)

    titles = [
        "1. Start with the observed outcomes",
        "2. Choose a bandwidth around the cutoff",
        "3. Give more weight to observations near the cutoff",
        "4. Fit a weighted line on each side",
        "5. Narrow the bandwidth and refit",
    ]
    subtitles = [
        "The cutoff is 70. Below it: no award. At or above it: award.",
        "The estimation window extends h score points to each side of the cutoff.",
        "The triangular kernel gives progressively less weight as distance increases.",
        "The estimated jump is the difference between the two fitted values at the cutoff.",
        "The same observations now receive new weights; some receive zero weight.",
    ]
    fig.text(0.5, 0.955, titles[stage], ha="center", va="center",
             fontsize=22, fontweight="bold", color=INK)
    fig.text(0.5, 0.911, subtitles[stage], ha="center", va="center",
             fontsize=14, color=MUTED)
    for index in range(5):
        fig.add_artist(plt.Line2D([0.075 + index * 0.183, 0.239 + index * 0.183],
                                  [0.875, 0.875], transform=fig.transFigure,
                                  color=EFFECT if index <= stage else GRID,
                                  linewidth=3))

    for ax in (top, kernel):
        ax.axvline(CUTOFF, color=INK, linestyle=(0, (4, 4)), linewidth=1.4,
                   zorder=2)
        if stage >= 1:
            ax.axvspan(CUTOFF - bandwidth, CUTOFF + bandwidth,
                       color=WINDOW, alpha=0.13, zorder=0)
            for edge in (CUTOFF - bandwidth, CUTOFF + bandwidth):
                ax.axvline(edge, color=MUTED, linestyle=(0, (2, 3)),
                           linewidth=1.15, zorder=2)

    top.text(CUTOFF, 82, "Cutoff c = 70", ha="center", va="bottom",
             color=INK, fontsize=12, fontweight="bold", clip_on=False)
    if stage == 0:
        top.scatter(scores, outcomes, s=58, c=colors, edgecolors="white",
                     linewidths=0.7, zorder=4)
    else:
        top.scatter(scores[~active], outcomes[~active], s=23, marker="x",
                     c="#AEB5BA", linewidths=1, alpha=0.65, zorder=3)
        areas = MAX_AREA * weights[active] if weighted else np.full(active.sum(), 72)
        top.scatter(scores[active], outcomes[active], s=areas,
                     c=colors[active], edgecolors="white", linewidths=0.6, zorder=4)

    if stage >= 1:
        top.annotate("", xy=(CUTOFF - bandwidth, 79), xytext=(CUTOFF, 79),
                      arrowprops={"arrowstyle": "<->", "color": INK, "lw": 1.2})
        top.annotate("", xy=(CUTOFF, 79), xytext=(CUTOFF + bandwidth, 79),
                      arrowprops={"arrowstyle": "<->", "color": INK, "lw": 1.2})
        for position in (CUTOFF - bandwidth / 2, CUTOFF + bandwidth / 2):
            top.text(position, 79.4, "h", ha="center", va="bottom", fontsize=13,
                     color=INK)

    if weighted:
        for treated, color in ((False, CONTROL), (True, TREATED)):
            group = ((scores >= CUTOFF) == treated) & active
            kernel.vlines(scores[group], 0, weights[group], colors=color,
                           linewidth=0.8, alpha=0.28)
            kernel.scatter(scores[group], weights[group], s=MAX_AREA * weights[group],
                            c=color, edgecolors="white", linewidths=0.6, zorder=4)
        kernel.plot([CUTOFF - bandwidth, CUTOFF], [0, 1], color=CONTROL,
                     linewidth=2.4, zorder=3)
        kernel.plot([CUTOFF, CUTOFF + bandwidth], [1, 0], color=TREATED,
                     linewidth=2.4, zorder=3)
        kernel.scatter(scores[~active], np.zeros((~active).sum()), s=18,
                        marker="x", c="#AEB5BA", linewidths=0.8, zorder=3)
    else:
        kernel.text(70, 0.55, "Next: assign a weight using distance from the cutoff",
                     color=MUTED, ha="center", fontsize=12.5)

    if fitted:
        left = local_linear_fit(scores, outcomes, bandwidth, False)
        right = local_linear_fit(scores, outcomes, bandwidth, True)
        for treated, coef, color in ((False, left, CONTROL), (True, right, TREATED)):
            limits = (0, bandwidth) if treated else (-bandwidth, 0)
            x = np.linspace(*limits, 100)
            top.plot(CUTOFF + x, coef[0] + coef[1] * x, color=color,
                      linewidth=3, alpha=fit_progress, zorder=5)
            top.scatter([CUTOFF], [coef[0]], s=70, c=color, edgecolors="white",
                         linewidths=1, alpha=fit_progress, zorder=6)
        top.annotate("", xy=(71.15, right[0]), xytext=(71.15, left[0]),
                      arrowprops={"arrowstyle": "<->", "color": EFFECT,
                                  "lw": 2.6, "alpha": fit_progress}, zorder=6)

    side_x = 0.755
    fig.text(side_x, 0.80, "BANDWIDTH", fontsize=12, color=MUTED,
             fontweight="bold")
    fig.text(side_x, 0.754, f"h = {bandwidth:.0f}" if stage >= 1 else "Not selected yet",
             fontsize=22 if stage >= 1 else 15, color=INK, fontweight="bold")
    if stage >= 1:
        fig.text(side_x, 0.712,
                 f"Window: {CUTOFF - bandwidth:.0f} to {CUTOFF + bandwidth:.0f}",
                 fontsize=14, color=INK)
        fig.text(side_x, 0.675, f"Positive weight: {active.sum()} of {len(scores)} units",
                 fontsize=12.5, color=MUTED)
    else:
        fig.text(side_x, 0.705, f"{len(scores)} observed units", fontsize=14, color=INK)

    if weighted:
        fig.text(side_x, 0.600, "EXAMPLE WEIGHTS", fontsize=12, color=MUTED,
                 fontweight="bold")
        for index, score in enumerate((72, 78, 88)):
            weight = triangular_weights(np.array([score]), bandwidth)[0]
            fig.text(side_x, 0.553 - index * 0.042,
                     rf"Score {score}  $\to$  {weight:.2f}", fontsize=15, color=INK)
        fig.text(side_x, 0.425, "Nearer the cutoff: more weight.\nAt the window edges: zero.\nOutside the window: zero.",
                 fontsize=12.5, color=INK, linespacing=1.7, va="top")
        fig.text(side_x, 0.29, r"$w_i=K\!\left(\frac{S_i-c}{h}\right)$",
                 fontsize=18, color=INK)
        fig.text(side_x, 0.225, r"$K(u)=\max(1-|u|,\,0)$", fontsize=15.5, color=INK)
        fig.text(side_x, 0.185, "Circle area represents\nthe regression weight.",
                 fontsize=12, color=MUTED, linespacing=1.5, va="top")
    elif stage == 1:
        fig.text(side_x, 0.535, "Outside this window,\nobservations will receive\nzero weight.",
                 fontsize=14, color=INK, linespacing=1.8)
    else:
        fig.text(side_x, 0.535, "Blue: no award\nOrange: award", fontsize=14,
                 color=INK, linespacing=1.9)

    if fitted:
        estimate = right[0] - left[0]
        fig.text(side_x, 0.105, f"Causal effect estimate\n{estimate:.2f}", fontsize=15,
                 fontweight="bold", color=EFFECT, va="top", linespacing=1.4)
    fig.text(0.075, 0.018,
             "Same data throughout. Separate local linear fits; triangular kernel weights. Illustrative estimates, not empirical results.",
             fontsize=11, color=MUTED)
    buffer = BytesIO()
    fig.savefig(buffer, format="png", dpi=DPI, facecolor=BACKGROUND)
    plt.close(fig)
    buffer.seek(0)
    return Image.open(buffer).convert("RGB")


def validate_estimators(data):
    scores, outcomes = data
    assert np.allclose(triangular_weights(np.array([50, 60, 70, 80, 90]), 20),
                       [0, 0.5, 1, 0.5, 0])
    assert np.allclose(triangular_weights(np.array([72, 78, 88]), 20), [0.9, 0.6, 0.1])
    assert np.allclose(triangular_weights(np.array([72, 78, 88]), 10), [0.8, 0.2, 0])
    for bandwidth in (WIDE_H, NARROW_H):
        weights = triangular_weights(scores, bandwidth)
        assert np.all(weights[np.abs(scores - CUTOFF) >= bandwidth] == 0)
        for treated in (False, True):
            coef = local_linear_fit(scores, outcomes, bandwidth, treated)
            keep = (weights > 0) & ((scores >= CUTOFF) == treated)
            x = np.column_stack([np.ones(keep.sum()), scores[keep] - CUTOFF])
            residual = outcomes[keep] - x @ coef
            assert np.allclose(x.T @ (weights[keep] * residual), 0, atol=1e-9)


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)
    data = build_data()
    validate_estimators(data)
    specs = frame_specs()
    frames = []
    for stage, bandwidth, fit_progress, _ in specs:
        frames.append(render_frame(stage, bandwidth, fit_progress, data))
    for stage, bandwidth, progress in ((1, WIDE_H, 0), (2, WIDE_H, 0),
                                       (3, WIDE_H, 1), (4, NARROW_H, 1)):
        render_frame(stage, bandwidth, progress, data).save(QA / f"stage-{stage + 1}.png")
    frames[-1].save(STATIC, dpi=(300, 300))
    palette = frames[-1].quantize(colors=128)
    paletted = [frame.quantize(palette=palette, dither=Image.Dither.NONE)
                for frame in frames]
    paletted[0].save(OUTPUT, save_all=True, append_images=paletted[1:],
                     duration=[spec[3] for spec in specs], loop=0,
                     optimize=True, disposal=2)
    with Image.open(OUTPUT) as check:
        duration = 0
        for index in range(check.n_frames):
            check.seek(index)
            check.load()
            duration += check.info["duration"]
        assert check.size == SIZE
        assert duration == 30000
        print(f"Verified GIF: {check.n_frames} frames, {duration / 1000:.1f} seconds, {SIZE}")
    print(f"Saved {OUTPUT}")
    print(f"Saved {STATIC}")


if __name__ == "__main__":
    main()
