"""Charts, drawn from rows score.py has already marked."""

from pathlib import Path

import numpy as np
from matplotlib.figure import Figure

from speed_demo import score

# Chart colours. Blues, dark to light, for the close guesses, best first.
# Then one colour per kind of miss.
OUTCOME_NAMES = ("within 1%", "1 to 2%", "2 to 5%", "5 to 10%") + score.MISS_LABELS
OUTCOME_COLOURS = (
    "#0f4a96",
    "#2370cd",
    "#519ced",
    "#9dc8f7",
    "#f47230",
    "#00b894",
    "#f2a600",
    "#ee7fac",
    "#9c9c9c",
)
METHOD_COLOURS = ("#257de0", "#f47230", "#00b894", "#8e5bd0")
METHOD_MARKERS = ("o", "s", "^", "D")
INK = "#191919"
GRID_COLOUR = "#e7e7e7"
CHART_LIMIT = 45.0


def tidy_panel(panel):
    """Give one chart panel faint grid lines and no box around it."""
    panel.grid(color=GRID_COLOUR, linewidth=1)
    panel.set_axisbelow(True)
    panel.spines[["top", "right"]].set_visible(False)


def draw_multiple_lines(panel):
    """Draw where a guess would sit if it were the truth or a multiple of it."""
    for name, multiple in (("guess = truth", 1.0),) + score.NAMED_MULTIPLES:
        # Stop each line where it leaves the chart, and name it just inside.
        end_truth = min(CHART_LIMIT, CHART_LIMIT / multiple)
        panel.plot([0, end_truth], [0, multiple * end_truth], color="#c2c2c2")
        panel.annotate(
            name,
            (0.88 * end_truth, 0.88 * multiple * end_truth),
            fontsize=8,
            ha="center",
            backgroundcolor="white",
        )


def plot_guess_against_truth(rows, title, file_path):
    """Chart 1: every guess against its true speed, one panel per method."""
    # A Figure made this way is only ever saved to a file, never shown in
    # a window, so it also works on a computer with no screen.
    figure = Figure(figsize=(18, 5), layout="constrained")
    panels = figure.subplots(1, len(score.METHOD_NAMES), sharex=True, sharey=True)
    for number in range(len(score.METHOD_NAMES)):
        truths = score.get_column(rows, "true_speed", score.METHOD_NAMES[number])
        guesses = score.get_column(rows, "guess", score.METHOD_NAMES[number])
        tidy_panel(panels[number])
        draw_multiple_lines(panels[number])
        panels[number].plot(truths, guesses, "o", color=METHOD_COLOURS[0], mec="white")
        panels[number].set(
            title=score.METHOD_NAMES[number], xlabel="true speed (turns/s)"
        )
    panels[0].set(ylabel="guess (turns/s)", xlim=(0, CHART_LIMIT), ylim=(0, 45))
    figure.suptitle(title)
    figure.savefig(file_path, dpi=120)


def get_outcome_shares(percent_errors, labels):
    """Return the percentage of scored snapshots in each outcome, best first.

    The outcomes are the ones in OUTCOME_NAMES. They add up to 100.
    """
    scored_count = np.sum(labels != "skipped")
    if scored_count == 0:
        return np.zeros(len(OUTCOME_NAMES))
    error_sizes = np.abs(percent_errors)
    is_close = labels == "close"
    counts = []
    # Below zero, so that an error of exactly 0 falls in the first band.
    lower_edge = -1.0
    for upper_edge in score.BAND_PERCENTS + (score.CLOSE_CUTOFF_PERCENT,):
        is_in_band = (error_sizes > lower_edge) & (error_sizes <= upper_edge)
        counts.append(np.sum(is_close & is_in_band))
        lower_edge = upper_edge
    for label in score.MISS_LABELS:
        counts.append(np.sum(labels == label))
    return 100 * np.array(counts) / scored_count


def draw_stacked_bar(axes, position, shares, name_the_colours):
    """Draw one bar split into the outcomes, with each large share written on it."""
    left_edge = 0.0
    for number in range(len(shares)):
        name = OUTCOME_NAMES[number] if name_the_colours else None
        axes.barh(
            position,
            shares[number],
            left=left_edge,
            height=0.5,
            color=OUTCOME_COLOURS[number],
            edgecolor="white",
            linewidth=2,
            label=name,
        )
        # A number only goes on a piece wide enough to hold it.
        if shares[number] >= 5:
            middle = left_edge + shares[number] / 2
            ink = "white" if number < 2 else INK
            text = f"{shares[number]:.0f}%"
            axes.text(middle, position, text, ha="center", va="center", color=ink)
        left_edge = left_edge + shares[number]


def plot_outcome_bars(rows, title, file_path):
    """Chart 2: one bar per method, split into how its guesses turned out."""
    figure = Figure(figsize=(12, 4), layout="constrained")
    axes = figure.subplots()
    for number in range(len(score.METHOD_NAMES)):
        percent_errors = score.get_column(
            rows, "percent_error", score.METHOD_NAMES[number]
        )
        labels = score.get_column(rows, "label", score.METHOD_NAMES[number])
        shares = get_outcome_shares(percent_errors, labels)
        draw_stacked_bar(axes, number, shares, name_the_colours=number == 0)
    axes.set_yticks(range(len(score.METHOD_NAMES)), score.METHOD_NAMES)
    axes.invert_yaxis()
    axes.set(xlabel="share of scored snapshots (%)", xlim=(0, 100), title=title)
    axes.spines[["top", "right", "left"]].set_visible(False)
    figure.legend(loc="outside lower center", ncols=len(OUTCOME_NAMES), frameon=False)
    figure.savefig(file_path, dpi=120)


def name_confidence_groups(group_sizes):
    """Return a name for each confidence group that also says how many it holds."""
    names = []
    for number in range(len(group_sizes)):
        name = f"group {number + 1}"
        if number == 0:
            name = "least confident"
        if number == len(group_sizes) - 1:
            name = "most confident"
        names.append(f"{name}\n{group_sizes[number]} snapshots")
    return names


def plot_hit_rate_by_confidence(rows, title, file_path, group_count=4):
    """Chart 3: the share of guesses within 5%, from least to most confident."""
    figure = Figure(figsize=(18, 4.5), layout="constrained")
    panels = figure.subplots(1, len(score.METHOD_NAMES), sharey=True)
    for number in range(len(score.METHOD_NAMES)):
        hit_rates, group_sizes = score.get_hit_rate_by_confidence(
            score.get_column(rows, "confidence", score.METHOD_NAMES[number]),
            score.get_column(rows, "percent_error", score.METHOD_NAMES[number]),
            score.get_column(rows, "label", score.METHOD_NAMES[number]),
            group_count,
        )
        tidy_panel(panels[number])
        names = name_confidence_groups(group_sizes)
        panels[number].bar(names, hit_rates, width=0.5, color=METHOD_COLOURS[0])
        panels[number].set(title=score.METHOD_NAMES[number], ylim=(0, 100))
        panels[number].tick_params(axis="x", labelsize=8)
    panels[0].set_ylabel("guesses within 5% (%)")
    figure.suptitle(title)
    figure.savefig(file_path, dpi=120)


def draw_error_panel(panel, change_sizes, error_sizes, labels):
    """Draw close guesses as dots, and each kind of big miss on its own line above."""
    is_close = labels == "close"
    panel.plot(
        change_sizes[is_close],
        error_sizes[is_close],
        "o",
        color=METHOD_COLOURS[0],
        mec="white",
    )
    tick_heights = [0, 2, 4, 6, 8, 10]
    tick_names = ["0", "2", "4", "6", "8", "10"]
    for number in range(len(score.MISS_LABELS)):
        is_this_miss = labels == score.MISS_LABELS[number]
        # The big misses have no place on the 0 to 10 scale, so each kind
        # gets a line of its own above it.
        height = 11.5 + 1.5 * number
        heights = np.full(np.sum(is_this_miss), height)
        panel.plot(change_sizes[is_this_miss], heights, "D", color=METHOD_COLOURS[1])
        tick_heights.append(height)
        tick_names.append(score.MISS_LABELS[number])
    panel.axhline(score.CLOSE_CUTOFF_PERCENT + 0.5, color="#c2c2c2", linewidth=1)
    panel.set_yticks(tick_heights, tick_names)


def plot_error_against_speed_change(rows, title, file_path):
    """Chart 4: does the error grow when the speed changes during a snapshot?"""
    figure = Figure(figsize=(18, 5), layout="constrained")
    panels = figure.subplots(1, len(score.METHOD_NAMES), sharex=True, sharey=True)
    for number in range(len(score.METHOD_NAMES)):
        method_name = score.METHOD_NAMES[number]
        changes = score.get_column(rows, "speed_change_between_halves_hz", method_name)
        percent_errors = score.get_column(rows, "percent_error", method_name)
        labels = score.get_column(rows, "label", method_name)
        tidy_panel(panels[number])
        draw_error_panel(
            panels[number], np.abs(changes), np.abs(percent_errors), labels
        )
        panels[number].set(title=method_name)
        panels[number].set_xlabel("size of speed change between halves (Hz)")
    panels[0].set(
        ylabel="size of error (%), then big misses by kind", ylim=(-0.5, 18.5)
    )
    figure.suptitle(title)
    figure.savefig(file_path, dpi=120)


def plot_speed_over_time(rows, file_name, title, file_path):
    """Chart 5: the true speed and each method's guesses through one recording."""
    figure = Figure(figsize=(11, 5), layout="constrained")
    axes = figure.subplots()
    tidy_panel(axes)
    for number in range(len(score.METHOD_NAMES)):
        method_name = score.METHOD_NAMES[number]
        is_this_file = score.get_column(rows, "file", method_name) == file_name
        if not np.any(is_this_file):
            raise ValueError(f"the table has no rows for the file {file_name!r}")
        starts = score.get_column(rows, "start_seconds", method_name)[is_this_file]
        lengths = score.get_column(rows, "snapshot_seconds", method_name)[is_this_file]
        # Each guess is for a whole snapshot, so it is drawn at its middle.
        middles = starts + lengths / 2
        if number == 0:
            truths = score.get_column(rows, "true_speed", method_name)[is_this_file]
            axes.plot(middles, truths, "-", color=INK, linewidth=2, label="true speed")
        guesses = score.get_column(rows, "guess", method_name)[is_this_file]
        # Smaller markers on top, so one method cannot hide another.
        axes.plot(
            middles,
            guesses,
            METHOD_MARKERS[number],
            color=METHOD_COLOURS[number],
            mec="white",
            markersize=13 - 3 * number,
            label=method_name,
        )
    axes.set(xlabel="seconds", ylabel="speed (turns/s)", ylim=(0, 45), title=title)
    axes.set_xlim(left=0)
    axes.legend(frameon=False, ncols=5, loc="upper center")
    figure.savefig(file_path, dpi=120)


def save_charts(rows, figures_folder, tag):
    """Save charts 1 to 4, with the tag in every title and file name."""
    folder = Path(figures_folder)
    folder.mkdir(exist_ok=True)
    plot_guess_against_truth(
        rows, f"Guess against true speed ({tag})", folder / f"guess_vs_truth_{tag}.png"
    )
    plot_outcome_bars(
        rows, f"How the guesses turned out ({tag})", folder / f"outcomes_{tag}.png"
    )
    plot_hit_rate_by_confidence(
        rows,
        f"Does low confidence go with misses? ({tag})",
        folder / f"confidence_{tag}.png",
    )
    plot_error_against_speed_change(
        rows,
        f"Error against speed change during the snapshot ({tag})",
        folder / f"error_vs_speed_change_{tag}.png",
    )
