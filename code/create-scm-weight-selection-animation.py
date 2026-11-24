"""Illustrate Abadie et al. (2015)'s training, validation, and refitting steps."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
from PIL import Image
from scipy.optimize import minimize


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "images" / "scm-out-of-sample-weights.gif"
SIZE = (1680, 980)
DPI = 140
BACKGROUND = "#FBFAF7"
INK = "#20252B"
MUTED = "#52616A"
GRID = "#DDE3E5"
TREATED = "#288343"
SYNTHETIC = "#215B9B"
DONORS = ("#18728F", "#A0690D", "#BE4C3E", "#647078")
PROFILES = ("#A0690D", SYNTHETIC, "#985383")
V_SCHEMES = np.array([[.98, .01, .01], [.40, .30, .30], [.01, .99, 0]])
SCHEMES = ("Wages first", "Mixed", "Age first")
PREDICTORS = ("Mean wage", "Mean age", "Mean years of education")
SCALES = np.array([5, 6, 2.5])
TIME = np.arange(1, 16)
TRAIN = slice(0, 5)
VALIDATE = slice(5, 10)
POST = slice(10, 15)


def build_data():
    centered_time = np.arange(-2, 3)[:, None]
    train = np.array([24, 22, 27, 30]) + centered_time * [.55, .50, .60, .65]
    validation = np.array([30, 27, 29, 32]) + centered_time * [.45, 1.2, -.8, .65]
    post = validation[-1] + np.arange(1, 6)[:, None] * [.28, .4, -.12, .32]
    donor_wages = np.vstack([train, validation, post])
    treated_wages = np.r_[
        24.7083 + np.array([-1.05, -.64, .14, .43, 1.12]),
        28.5556 + np.array([-.795, -.6075, .15, .3275, .925]),
        [30.1, 30.9, 31.6, 32.6, 33.8],
    ]
    # Columns are the treated unit followed by the four donors.
    x_train = np.array([
        np.r_[treated_wages[TRAIN].mean(), train.mean(axis=0)],
        [37.9437, 40, 31, 48, 55],
        [13.7085, 11, 16, 14, 19],
    ])
    x_late = np.array([
        np.r_[treated_wages[VALIDATE].mean(), validation.mean(axis=0)],
        [40.0923, 41, 33, 48.5, 54],
        [13.8588, 11.6, 16.2, 14.3, 19.2],
    ])
    return donor_wages, treated_wages, x_train, x_late


def fit_donor_weights(predictors, importance):
    """Minimize weighted squared predictor gaps over the donor simplex."""
    scaled_gaps = (predictors[:, 1:] - predictors[:, :1]) / SCALES[:, None]
    gram = scaled_gaps.T @ (importance[:, None] * scaled_gaps)
    n = len(gram)
    fit = minimize(
        lambda w: w @ gram @ w, np.full(n, 1 / n), jac=lambda w: 2 * gram @ w,
        bounds=[(0, 1)] * n,
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1,
                     "jac": lambda w: np.ones(n)},
        method="SLSQP", options={"ftol": 1e-13},
    )
    if not fit.success:
        raise RuntimeError(fit.message)
    return fit.x


def estimate(data):
    donor_wages, treated_wages, x_train, x_late = data
    trial_weights = np.array([fit_donor_weights(x_train, v) for v in V_SCHEMES])
    trial_paths = donor_wages @ trial_weights.T
    errors = np.sqrt(np.mean(
        (trial_paths[VALIDATE] - treated_wages[VALIDATE, None])**2, axis=0
    ))
    best = int(np.argmin(errors))
    final_weights = fit_donor_weights(x_late, V_SCHEMES[best])
    return trial_weights, trial_paths, errors, best, final_weights


def draw_path(ax, series, first, last, color, dashed=False):
    if last >= first:
        ax.plot(TIME[first:last + 1], series[first:last + 1],
                color=color, linestyle="--" if dashed else "-", marker="o",
                linewidth=2.15, markersize=4, zorder=4)


def label(fig, x, y, value, size=15, color=INK, bold=False):
    fig.text(x, y, value, fontsize=size, va="center", color=color,
             fontweight="bold" if bold else "normal", linespacing=1.4)


def weight_bars(fig, weights, y, precision=0):
    ax = fig.add_axes([.754, y, .174, .18])
    ax.set_xlim(0, 1)
    ax.set_ylim(3.6, -.6)
    ax.axis("off")
    ax.barh(range(4), [1] * 4, height=.22, color=GRID)
    ax.barh(range(4), weights, height=.22, color=DONORS)
    for index, weight in enumerate(weights):
        ax.text(-.049, index, chr(65 + index), ha="right", va="center",
                fontsize=14, fontweight="bold", color=DONORS[index])
        ax.text(1.042, index, f"{weight:.{precision}%}", va="center",
                fontsize=14, color=INK)


def predictor_weights(fig, v):
    label(fig, .73, .68, "What matters in the match", 14, bold=True)
    for i, (name, weight) in enumerate(zip(PREDICTORS, v)):
        label(fig, .73, .63 - i * .043, name, 12)
        label(fig, .935, .63 - i * .043, f"{weight:.0%}", 13, bold=True)


def validation_scores(fig, errors, best, finished):
    label(fig, .73, .735, "Prediction error (RMSE)", 16, bold=True)
    label(fig, .73, .690, "Shorter bar = closer prediction", 12, MUTED)
    max_error = errors.max()
    for i, error in enumerate(errors):
        y = .601 - i * .109
        accent = PROFILES[i]
        label(fig, .73, y, SCHEMES[i], 15, accent, i == best and finished)
        if finished:
            label(fig, .917, y, f"{error:.2f}", 16, accent, i == best)
            for width, color in ((.227, GRID), (.227 * error / max_error, accent)):
                fig.add_artist(Rectangle((.73, y - .038), width, .015,
                                         transform=fig.transFigure, color=color,
                                         linewidth=0))
    if finished:
        label(fig, .73, .276, "Winner: the mixed recipe", 14, SYNTHETIC, True)


def draw_frame(data, estimates, stage, choice=0, reveal=5, poster=False):
    donor_wages, treated_wages, _, _ = data
    trial_weights, trial_paths, errors, best, final_weights = estimates
    final_path = donor_wages @ final_weights
    titles = (
        "Save some data for a fair test",
        "Try three recipes for the synthetic region",
        "Which recipe predicts wages best?",
        "Keep the recipe, update the donor mix",
        "Compare wages after the policy starts",
    )
    subtitles = (
        "Build the synthetic region with earlier data. Save the later data to test how well it predicts.",
        "Each recipe changes what matters most: wages, age, or education. Fit a donor mix for each one.",
        "Use each donor mix as it is. Check how close its predictions come to the wages actually observed.",
        "Keep the same priorities, but recalculate the donor shares using the later pre-policy data.",
        "Use the final donor mix to estimate what wages would have been without the policy.",
    )
    fig = plt.figure(figsize=(SIZE[0] / DPI, SIZE[1] / DPI), dpi=DPI,
                     facecolor=BACKGROUND)
    title = "Out-of-sample weight selection in SCM" if poster else f"{stage + 1}. {titles[stage]}"
    label(fig, .064, .947, title, 23, bold=True)
    subtitle = ("Try three donor mixes, test them on later wages, then update the winning mix."
                if poster else subtitles[stage])
    label(fig, .064, .890, subtitle, 13.5, MUTED)
    for i in range(5):
        fig.add_artist(plt.Line2D([.064 + i * .186, .228 + i * .186], [.85, .85],
                                  transform=fig.transFigure, linewidth=2.7,
                                  color=SYNTHETIC if i <= stage else GRID))

    ax = fig.add_axes([.082, .230, .595, .518], facecolor=BACKGROUND)
    for low, high, name, color in (
        (.6, 5.5, "TRAINING", "#E7F0F7"), (5.5, 10.5, "VALIDATION", "#FCEDD4"),
        (10.5, 15.4, "AFTER THE POLICY", "#EAEDEC"),
    ):
        show_focus = stage == 2 and name == "VALIDATION"
        alpha = .45 if stage == 2 and not show_focus else 1
        ax.axvspan(low, high, color=color, alpha=alpha, linewidth=0, zorder=0)
        ax.text((low + high) / 2, 1.032, name, transform=ax.get_xaxis_transform(),
                ha="center", va="bottom", fontsize=12,
                color=INK if show_focus else MUTED, fontweight="bold")
    ax.axvline(5.5, color=MUTED, linestyle=":", linewidth=1)
    ax.axvline(10.5, color=INK, linestyle=(0, (4, 3)), linewidth=1.25)
    ax.set(xlim=(.6, 15.4), ylim=(21, 36), xticks=[1, 5, 6, 10, 11, 15],
           yticks=[22, 26, 30, 34])
    ax.text(10.62, 21.45, "Policy starts", fontsize=10.5, color=INK)
    ax.set_xlabel("Period", fontsize=14, labelpad=9, color=INK)
    ax.set_ylabel("Average wage (illustrative units)", fontsize=14, labelpad=8, color=INK)
    ax.tick_params(length=0, labelsize=12, pad=6, colors=MUTED)
    ax.grid(axis="y", linewidth=.8, color=GRID)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left", "bottom"]].set_visible(False)

    lines = [plt.Line2D([], [], color=TREATED, linewidth=2.4, marker="o",
                        markersize=4, label="Actual wages" if stage == 2 else "Treated region")]
    last = 4 if stage == 1 else 9 if stage < 4 else 9 + reveal
    draw_path(ax, treated_wages, 0, last, TREATED)
    if stage == 1:
        draw_path(ax, trial_paths[:, choice], 0, reveal - 1, PROFILES[choice], dashed=True)
        lines.append(plt.Line2D([], [], color=PROFILES[choice], linestyle="--",
                               linewidth=2.1, label="Synthetic region (trial)"))
    if stage == 2:
        for i in np.argsort(errors)[::-1]:
            draw_path(ax, trial_paths[:, i], 5, 4 + reveal, PROFILES[i], dashed=True)
        if reveal == 5:
            lines.extend(plt.Line2D([], [], color=accent, linestyle="--",
                                    linewidth=2.1, label=name)
                         for name, accent in zip(SCHEMES, PROFILES))
    if stage >= 3:
        draw_path(ax, final_path, 0, last, SYNTHETIC, dashed=True)
        lines.append(plt.Line2D([], [], color=SYNTHETIC, linestyle="--",
                               linewidth=2.1, label="Synthetic control"))
    ax.legend(handles=lines, loc="upper left", frameon=False, fontsize=11,
              labelcolor=INK, borderaxespad=.8)

    if stage == 0:
        label(fig, .73, .69, "One treated region", 16, bold=True)
        label(fig, .73, .615, "Four untreated donors", 14, MUTED)
        for i, name in enumerate("ABCD"):
            label(fig, .73 + .057 * i, .56, name, 17, DONORS[i], True)
        label(fig, .73, .436, "Match on mean wages,\nmean age, and mean years\nof education.", 14)
        note = "Both training and validation occur before the policy starts."
    elif stage == 1:
        label(fig, .73, .757, f"Recipe {choice + 1}: {SCHEMES[choice]}",
              16, PROFILES[choice], True)
        predictor_weights(fig, V_SCHEMES[choice])
        label(fig, .73, .459, "How much each donor adds", 14, bold=True)
        weight_bars(fig, trial_weights[choice], .235, precision=1)
        note = "One set of weights says what to match most closely. The other says how much each donor adds."
    elif stage == 2:
        validation_scores(fig, errors, best, reveal == 5)
        note = "All three recipes predict the same periods. The mixed recipe comes closest overall."
    else:
        if poster:
            label(fig, .73, .752, "Validation error (RMSE)", 14, bold=True)
            label(fig, .73, .710, "Wages first / Mixed / Age first", 10.5, MUTED)
            label(fig, .73, .667, "  /  ".join(f"{e:.2f}" for e in errors), 14, SYNTHETIC, True)
            label(fig, .73, .583, "Selected predictor weights", 13, bold=True)
            label(fig, .73, .534, "Wage 40% / Age 30% / Education 30%", 10.5, INK)
        else:
            label(fig, .73, .757, "Use the mixed recipe", 16, SYNTHETIC, True)
            predictor_weights(fig, V_SCHEMES[best])
        label(fig, .73, .459, "Final donor weights", 15, bold=True)
        weight_bars(fig, final_weights, .235)
        if stage == 3:
            previous = " / ".join(f"{w:.0%}" for w in trial_weights[best])
            label(fig, .73, .202, f"Training weights: {previous}", 11, MUTED)
        if stage == 4 and reveal == 5:
            gap = treated_wages[-1] - final_path[-1]
            ax.annotate("", xy=(15.20, treated_wages[-1]), xytext=(15.20, final_path[-1]),
                        arrowprops={"arrowstyle": "<->", "color": INK, "linewidth": 1.4})
            ax.text(14.92, (treated_wages[-1] + final_path[-1]) / 2,
                    f"+{gap:.1f}", ha="right", va="center", fontsize=11,
                    fontweight="bold", color=INK)
        note = ("The priorities for wages, age, and education stay the same. The donor shares can change."
                if stage == 3 else "The gap is the estimated effect. No post-policy wages were used to choose the weights.")

    label(fig, .064, .107, note, 13, bold=True)
    label(fig, .064, .061, "Stylized example with three trial schemes, not the German reunification data.",
          11.5, MUTED)
    fig.canvas.draw()
    frame = Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert("RGB")
    plt.close(fig)
    return frame


def main():
    data = build_data()
    estimates = estimate(data)
    trial_weights, _, errors, best, final_weights = estimates
    np.testing.assert_allclose(trial_weights.sum(axis=1), 1)
    assert (trial_weights >= 0).all() and best == 1
    np.testing.assert_allclose(final_weights, [.40, .35, .25, 0], atol=.0001)
    np.testing.assert_allclose(errors, [.422, .120, .868], atol=.001)
    assert errors[best] < min(np.delete(errors, best)) / 3
    changed = (*data[:1], data[1].copy(), *data[2:])
    changed[1][POST] += 99
    np.testing.assert_allclose(estimate(changed)[4], final_weights)

    specs = [(0, 0, 5, 4300)]
    for choice in range(len(V_SCHEMES)):
        specs.extend((1, choice, reveal, 240) for reveal in range(2, 5))
        specs.append((1, choice, 5, 3480 if choice == 0 else 2630))
    specs.extend((2, 0, reveal, 250) for reveal in range(1, 5))
    specs.extend([(2, 0, 5, 6900), (3, 0, 5, 5600)])
    specs.extend((4, 0, reveal, 260) for reveal in range(1, 5))
    specs.append((4, 0, 5, 6500))
    frames = [draw_frame(data, estimates, stage, choice, reveal)
              for stage, choice, reveal, _ in specs]
    # Sample each held frame so the shared GIF palette includes all candidate colors.
    held_frames = [frame for frame, spec in zip(frames, specs) if spec[-1] > 1000]
    height = 245 * len(held_frames)
    samples = Image.new("RGB", (420, height + 24))
    for i, frame in enumerate(held_frames):
        samples.paste(frame.resize((420, 245)), (0, i * 245))
    key_colors = (TREATED, SYNTHETIC, *DONORS, *PROFILES)
    for i, color in enumerate(dict.fromkeys(key_colors)):
        samples.paste(color, (i * 45, height, (i + 1) * 45, height + 24))
    palette = samples.quantize(colors=192)
    encoded = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    encoded[0].save(OUTPUT, save_all=True, append_images=encoded[1:],
                    duration=[duration for *_, duration in specs], loop=0, optimize=True)
    draw_frame(data, estimates, 4, poster=True).save(OUTPUT.with_suffix(".png"), dpi=(DPI, DPI))
    with Image.open(OUTPUT) as gif:
        timings = []
        for i in range(gif.n_frames):
            gif.seek(i)
            gif.load()
            timings.append(gif.info["duration"])
        assert gif.size == SIZE and sum(timings) == sum(spec[-1] for spec in specs)
        print(f"{OUTPUT.name}: {gif.n_frames} frames, {sum(timings) / 1000:.2f} seconds")
    print(f"Validation RMSE: {errors.round(3)}; final donor weights: {final_weights.round(3)}")


if __name__ == "__main__":
    main()
