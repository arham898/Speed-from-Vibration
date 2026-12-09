"""Draw the spectrum of one real snapshot, with the true speed and B's guess.

Run: uv run python -m scripts.plot_real_spectrum H-A-1 3

The first word is the file name without .mat, then the start second of
the 1 second snapshot. The true speed and the guess of "B tie step off"
are read from results/snapshots_tune_1s.csv, so only a snapshot in that
table can be drawn. A trial 3 file is not in it.
"""

import argparse
from pathlib import Path

from matplotlib.figure import Figure

from speed_demo import estimate, load, results, snapshot

TABLE_PATH = "results/snapshots_tune_1s.csv"
METHOD_NAME = "B tie step off"
HIGHEST_HZ = 130
MAINS_HZ = 60


def find_row(rows, file_name, start_seconds):
    """Return the table row for method B on one snapshot of one file."""
    for row in rows:
        is_this_snapshot = row["start_seconds"] == start_seconds
        is_this_method = row["method"] == METHOD_NAME
        if row["file"] == file_name and is_this_snapshot and is_this_method:
            return row
    raise ValueError(
        f"{TABLE_PATH} has no snapshot at {start_seconds} s of {file_name}"
    )


def get_snapshot_spectrum(file_name, start_seconds):
    """Return the frequencies and wave heights of one snapshot, up to 130 Hz."""
    file_path = next(Path("data").glob(f"**/{file_name}.mat"))
    vibration, _ = load.load_recording(file_path)
    snapshots, starts, _ = snapshot.make_snapshots(vibration, load.SAMPLES_PER_SECOND)
    one_snapshot = snapshots[list(starts).index(start_seconds)]
    frequencies, heights = estimate.get_spectrum(
        one_snapshot, snapshot.SNAPSHOT_SAMPLES_PER_SECOND
    )
    is_shown = frequencies <= HIGHEST_HZ
    return frequencies[is_shown], heights[is_shown]


def draw_speed_lines(axes, row):
    """Mark multiples of the true speed (dashed), of the guess (solid), and 60 Hz."""
    for multiple in range(1, 6):
        name = (
            f"true speed {row['true_speed']:.2f}, 1x to 5x" if multiple == 1 else None
        )
        axes.axvline(multiple * row["true_speed"], color="#191919", ls="--", label=name)
    for multiple in range(1, 4):
        name = f"guess {row['guess']:.2f}, 1x to 3x" if multiple == 1 else None
        axes.axvline(multiple * row["guess"], color="#f47230", lw=2.5, label=name)
    axes.axvline(MAINS_HZ, color="#00b894", ls=":", lw=2, label="60 Hz")


parser = argparse.ArgumentParser()
parser.add_argument("file_name")
parser.add_argument("start_seconds", type=float)
arguments = parser.parse_args()

row = find_row(
    results.read_table(TABLE_PATH), arguments.file_name, arguments.start_seconds
)
frequencies, heights = get_snapshot_spectrum(
    arguments.file_name, arguments.start_seconds
)
figure = Figure(figsize=(12, 5), layout="constrained")
axes = figure.subplots()
draw_speed_lines(axes, row)
# Drawn last, so the spectrum sits on top of the marker lines.
axes.plot(frequencies, heights, color="#257de0", lw=1.5)
axes.set(xlabel="Hz", ylabel="wave height", xlim=(0, HIGHEST_HZ), ylim=(0, None))
axes.set_title(
    f"{arguments.file_name}, {arguments.start_seconds:g} to "
    f"{arguments.start_seconds + 1:g} s: {METHOD_NAME} is labelled {row['label']!r}"
)
axes.spines[["top", "right"]].set_visible(False)
axes.legend(frameon=False, loc="upper right")
chart_path = f"figures/spectrum_{arguments.file_name}_{arguments.start_seconds:g}s.png"
figure.savefig(chart_path, dpi=120)
print(f"saved {chart_path}")
