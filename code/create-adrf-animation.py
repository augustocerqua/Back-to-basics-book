"""Draw a hypothetical dose-response schedule for the Chapter 14 example."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle
from PIL import Image


OUTPUT = Path(__file__).resolve().parents[1] / "images" / "adrf-same-patients"
DOSES = np.arange(0, 31, 10)
BASELINE = np.array([1, 0, 2, 5])
FIRST_GAIN = np.array([7, 10, 8, 11])
OBSERVED = (0, 1, 2, 3)
INK = "#162C40"
MUTED = "#4D6070"
GRID = "#D8E0E6"
OBS_FILL = "#DFE9F1"
ACCENT = "#006D68"
ACCENT_FILL = "#E8F4F1"
PAPER = "#F5F5EF"
GRAPH = "#17353B"
GRAPH_GRID = "#436065"
GRAPH_TEXT = "#DFECE9"
OBSERVED_FILL = "#244D55"
ORANGE = "#AB4029"
SAND = "#FFE1CF"
PEACH = "#FFAA80"
MINT = "#9AF0CB"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "mathtext.fontset": "dejavusans",
    "axes.unicode_minus": False,
})


def potential_outcomes(dose):
    x = np.asarray(dose)[..., None] / 10
    return BASELINE + x * (FIRST_GAIN + 1 - x)


SCORES = potential_outcomes(DOSES).astype(int).T
MEANS = SCORES.mean(axis=0).astype(int)


def label(fig, x, y, value, size, color=INK, bold=False):
    fig.text(x, y, value, va="center", color=color, fontsize=size,
             fontweight="bold" if bold else "normal")


def table(fig, bounds, revealed, focus=None):
    ax = fig.add_axes(bounds)
    ax.set(xlim=(0, 5), ylim=(-0.14, 5.48))
    ax.axis("off")
    ax.text(0.06, 5, "Patient", color=MUTED, fontsize=11, va="center")
    for col, dose in enumerate(DOSES):
        x = col + 1.5
        ax.text(x, 5, f"{dose} mg", ha="center", va="center",
                color=ACCENT if col == focus else MUTED, fontsize=11,
                fontweight="bold" if col == focus else "normal")
        if col == focus:
            ax.add_patch(Rectangle((x - .47, 0), .94, 4.57, facecolor=ACCENT_FILL,
                                   edgecolor=ACCENT, linewidth=1.5))
        for row in range(len(OBSERVED)):
            y = 4 - row
            observed = OBSERVED[row] == col
            visible = observed or (row, col) in revealed
            if col == 0:
                ax.text(.06, y, "ABCD"[row], color=INK, va="center", fontsize=13)
            ax.add_patch(Rectangle(
                (x - .36, y - .34), .72, .68,
                facecolor=OBS_FILL if observed else "white" if visible else "none",
                edgecolor=GRID if visible else "none", linewidth=1,
            ))
            ax.text(x, y, str(SCORES[row, col]) if visible else "\u2013",
                    ha="center", va="center", fontsize=13,
                    color=INK if visible else MUTED,
                    fontweight="bold" if observed else "normal")


def response_plot(fig, bounds, points=(), curve_end=None, compact=False):
    ax = fig.add_axes(bounds)
    ax.set(xlim=(-1.5, 32), ylim=(0, 26), xticks=DOSES, yticks=[0, 5, 10, 15, 20, 25])
    ax.set_facecolor(fig.get_facecolor())
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=GRID, linewidth=.8)
    ax.tick_params(length=0, pad=5, labelsize=10 if compact else 11, colors=MUTED)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.set_xlabel("Medication dose (mg)", labelpad=6, color=INK, fontsize=11)
    ax.set_ylabel("Mean reduction (mmHg)", labelpad=8, color=INK, fontsize=11)

    if curve_end is not None:
        dose = np.linspace(0, curve_end, 220)
        ax.plot(dose, potential_outcomes(dose).mean(axis=-1), color=ACCENT, linewidth=2.5)
        points = [index for index, dose in enumerate(DOSES) if dose <= curve_end]
    for col in points:
        x, y = DOSES[col], MEANS[col]
        ax.vlines(x, 0, y, linestyle=":", color=ACCENT, linewidth=1, alpha=.65)
        ax.scatter(x, y, s=35, color=ACCENT, edgecolor="white", linewidth=.7, zorder=3)
        ax.annotate(f"{y}", (x, y), xytext=(0, 6), textcoords="offset points",
                    ha="center", fontsize=11, fontweight="bold", color=ACCENT)
    if not len(points) and curve_end is None:
        ax.text(.50, .64, "No dose-specific mean\nfor all four patients yet",
                transform=ax.transAxes, ha="center", va="center", fontsize=12,
                linespacing=1.5, color=MUTED, bbox={"facecolor": fig.get_facecolor(),
                                                   "edgecolor": "none", "pad": 7})


def mean_expression(col):
    values = " + ".join(str(score) for score in SCORES[:, col])
    return rf"$\mu({DOSES[col]}) = ({values})\,/\,4 = {MEANS[col]}$"


def band(fig, x, y, width, height, color, border="none"):
    fig.add_artist(Rectangle((x, y), width, height, transform=fig.transFigure,
                             facecolor=color, edgecolor=border, linewidth=.9, zorder=-1))


def dose_grid(fig, revealed, focus):
    ax = fig.add_axes([.044, .318, .477, .321])
    ax.set(xlim=(0, 5), ylim=(.48, 5.57))
    ax.axis("off")
    for row, name in enumerate("ABCD"):
        y = 4 - row
        ax.axhline(y - .49, color=GRID, linewidth=.85, zorder=0)
        ax.add_patch(Rectangle((.02, y - .27), .52, .54, facecolor="#DDE9E7",
                               edgecolor="none"))
        ax.text(.28, y, name, ha="center", va="center", fontsize=15,
                fontweight="bold", color=OBSERVED_FILL)
    ax.text(.02, 5, "PATIENT", color=MUTED, fontsize=9.5, fontweight="bold", va="center")

    for col, dose in enumerate(DOSES):
        x = col + 1.48
        selected = col == focus
        if selected:
            ax.add_patch(Rectangle((x - .47, .53), .94, 4.92, facecolor=SAND,
                                   edgecolor=ORANGE, linewidth=1.5))
        ax.text(x, 5, f"{dose} mg", ha="center", va="center", fontsize=13.5,
                color=ORANGE if selected else INK, fontweight="bold")
        for row in range(len(OBSERVED)):
            y = 4 - row
            observed = col == OBSERVED[row]
            visible = observed or (row, col) in revealed
            if visible:
                ax.add_patch(Rectangle((x - .39, y - .34), .78, .68,
                                       facecolor=OBSERVED_FILL if observed else "white",
                                       edgecolor="none" if observed else "#A9BBBC",
                                       linewidth=.9))
            ax.text(x, y, str(SCORES[row, col]) if visible else "\u2013",
                    ha="center", va="center", fontsize=17,
                    color="white" if observed else INK if visible else MUTED,
                    fontweight="bold" if visible else "normal")

    band(fig, .045, .276, .013, .018, OBSERVED_FILL)
    label(fig, .064, .285, "Observed", 10.5)
    band(fig, .169, .276, .013, .018, "white", "#A9BBBC")
    label(fig, .188, .285, "Counterfactual", 10.5)
    label(fig, .332, .285, "\u2013  Not shown", 10.5, MUTED)


def dose_chart(fig, stage, reveal, points, active):
    band(fig, .557, .119, .399, .591, GRAPH)
    label(fig, .587, .665, r"Average at each dose, $\mu(t)$", 17, "white", True)
    label(fig, .587, .607, "Mean reduction (mmHg)", 10.5, GRAPH_TEXT)
    ax = fig.add_axes([.612, .238, .314, .343], facecolor=GRAPH)
    ax.set(xlim=(-2, 32), ylim=(0, 26), xticks=DOSES, yticks=[0, 5, 10, 15, 20, 25])
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=GRAPH_GRID, linewidth=.75)
    ax.tick_params(length=0, pad=6, labelsize=10.5, colors=GRAPH_TEXT)
    ax.spines[["top", "left", "right"]].set_visible(False)
    ax.spines["bottom"].set_color(GRAPH_GRID)
    ax.set_xlabel("Medication dose (mg)", labelpad=8, color=GRAPH_TEXT, fontsize=11)

    if stage == 3:
        dose = np.linspace(0, reveal, 220)
        mean = potential_outcomes(dose).mean(axis=-1)
        ax.plot(dose, mean, color=MINT, linewidth=3)
        if 0 < reveal < 30:
            ax.scatter(reveal, mean[-1], color=MINT, s=40, zorder=4)
        points = [col for col, dose in enumerate(DOSES) if dose <= reveal]
    for col in points:
        x, y = DOSES[col], MEANS[col]
        emphasized = col == active or (stage == 3 and col in (1, 2))
        color = PEACH if emphasized else MINT
        ax.vlines(x, 0, y, color=color, linestyle="--", linewidth=1, alpha=.75)
        if emphasized:
            ax.scatter(x, y, s=155, color=color, alpha=.18, linewidth=0, zorder=3)
        ax.scatter(x, y, s=57, color=color, edgecolor=GRAPH, linewidth=1, zorder=4)
        ax.annotate(str(y), (x, y), xytext=(0, 8), textcoords="offset points",
                    ha="center", fontsize=13, fontweight="bold", color=color)
    if not len(points) and stage != 3:
        ax.text(.50, .55, "No mean for all four\npatients at this dose yet" if stage
                else "One observed score per patient.\nNo four-patient mean at any dose yet.",
                transform=ax.transAxes, ha="center", va="center", color=GRAPH_TEXT,
                fontsize=11.5, linespacing=1.5,
                bbox={"facecolor": GRAPH, "edgecolor": "none", "pad": 7})
    if stage == 0:
        tag = "ONE DOSE OBSERVED PER PERSON"
    elif stage < 3:
        tag = f"ONE POINT FOR {DOSES[stage]} MG" if reveal == 4 else "SAME FOUR PATIENTS"
    else:
        tag = "ADRF: SAME FOUR PATIENTS AT EVERY POINT"
    label(fig, .587, .155, tag, 9.5, MINT, True)


def frame(stage, reveal):
    fig = plt.figure(figsize=(12, 7.25), dpi=120, facecolor=PAPER)
    label(fig, .044, .951, "AVERAGE DOSE-RESPONSE FUNCTION  /  ADRF", 10, ACCENT, True)
    label(fig, .044, .883, "Same patients. Different doses.", 30, bold=True)
    label(fig, .044, .821, "At every dose, average what would happen to the same four patients.",
          13, MUTED)
    for index, name in enumerate(("Observe", "Everyone at 10 mg", "Everyone at 20 mg",
                                  "Trace the ADRF")):
        x = .044 + index * .231
        current = index == stage
        band(fig, x, .738, .216, .004, ORANGE if current else GRID)
        label(fig, x, .773, f"0{index + 1}   {name}", 10.5,
              ORANGE if current else MUTED, current)

    label(fig, .044, .678, "The same four patients", 17, bold=True)
    if stage == 0:
        cells, focus, points = set(), None, ()
        title = "WHAT WE ACTUALLY OBSERVE"
        result = "One outcome at the dose each patient received."
    elif stage in (1, 2):
        cells = {(row, col) for col in range(1, stage) for row in range(4)}
        cells.update((row, stage) for row in range(reveal))
        focus, points = stage, tuple(range(1, stage + (reveal == 4)))
        title = f"AVERAGE AT {DOSES[stage]} MG"
        result = mean_expression(stage) if reveal == 4 else f"Imagine all four patients at {DOSES[stage]} mg."
    else:
        cells, focus, points = {(r, c) for r in range(4) for c in range(4)}, None, ()
        title = "THE 10-TO-20 MG CONTRAST"
        result = r"$\mu(20)-\mu(10)=7$ mmHg more reduction."

    dose_grid(fig, cells, focus)
    dose_chart(fig, stage, reveal, points, focus)
    if stage > 0 and (stage == 3 or reveal == 4):
        label(fig, .529, .455, "\u2192", 19, ORANGE, True)
    band(fig, .044, .119, .477, .122, SAND if stage else "#E6EDEB")
    label(fig, .057, .21, title, 9.5, ORANGE if stage else MUTED, True)
    label(fig, .057, .159, result, 13.5 if stage == 0 else 15, bold=True)
    label(fig, .044, .054,
          "Illustrative reductions in systolic blood pressure (mmHg). Counterfactuals are supplied, not estimated.",
          9.5, MUTED)
    return to_image(fig)


def poster():
    fig = plt.figure(figsize=(12.8, 10.1), dpi=160, facecolor="white")
    label(fig, .055, .955, "The average dose-response function", 24, bold=True)
    label(fig, .055, .906, "At every dose, average over the same patients.", 14, MUTED)
    titles = (
        (.055, .838, "A. Observe one outcome per patient"),
        (.542, .838, "B. Set the dose to 10 mg for everyone"),
        (.055, .448, "C. Set the dose to 20 mg for everyone"),
        (.542, .448, "D. Repeat across the dose range"),
    )
    for x, y, title in titles:
        label(fig, x, y, title, 13, bold=True)

    ten = {(r, 1) for r in range(4)}
    twenty = ten | {(r, 2) for r in range(4)}
    table(fig, [.055, .533, .40, .267], set())
    table(fig, [.542, .533, .40, .267], ten, 1)
    table(fig, [.055, .143, .40, .267], twenty, 2)
    response_plot(fig, [.615, .176, .327, .221], curve_end=30, compact=True)
    label(fig, .055, .505, "Shaded: observed    White: counterfactual", 10, MUTED)
    label(fig, .542, .505, mean_expression(1), 13, ACCENT)
    label(fig, .055, .115, mean_expression(2), 13, ACCENT)
    label(fig, .542, .115, r"$\mu(20)-\mu(10)=7$ mmHg more reduction.", 12, ACCENT)
    label(fig, .055, .054,
          "Illustrative blood-pressure reductions (mmHg). Counterfactual values are supplied, not estimated.",
          10, MUTED)
    return to_image(fig)


def to_image(fig):
    fig.canvas.draw()
    result = Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert("RGB")
    plt.close(fig)
    return result


def main():
    np.testing.assert_array_equal(MEANS, [2, 11, 18, 23])
    assert np.all(SCORES[np.arange(len(OBSERVED)), OBSERVED] != MEANS)
    specs = [(0, 0, 4900)]
    for stage in (1, 2):
        specs.extend((stage, rows, 360) for rows in range(4) if rows != stage + 1)
        specs.append((stage, 4, 5400))
    specs.extend((3, end, 100) for end in np.linspace(0, 29, 17))
    specs.append((3, 30, 6900))
    frames = [frame(stage, reveal) for stage, reveal, _ in specs]
    # Include the observed-only and dose-highlight frames in the shared palette.
    held = [im for im, (_, _, duration) in zip(frames, specs) if duration > 1000]
    sample = Image.new("RGB", (432, 261 * len(held)))
    for i, im in enumerate(held):
        sample.paste(im.resize((432, 261)), (0, i * 261))
    palette = sample.quantize(colors=160)
    encoded = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in frames]
    durations = [duration for _, _, duration in specs]
    gif_path = OUTPUT.with_suffix(".gif")
    encoded[0].save(gif_path, save_all=True, append_images=encoded[1:],
                    duration=durations, loop=0, optimize=True)
    poster().save(OUTPUT.with_suffix(".png"), dpi=(160, 160), optimize=True)
    with Image.open(gif_path) as gif:
        elapsed = 0
        for index in range(gif.n_frames):
            gif.seek(index)
            gif.load()
            elapsed += gif.info["duration"]
        assert elapsed == sum(durations) and gif.n_frames == len(specs)
        print(f"{gif.n_frames} frames, {elapsed / 1000:g} seconds")


if __name__ == "__main__":
    main()
