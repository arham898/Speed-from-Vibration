"""Draw the speed through one recording, from a table run_score has saved.

Run: uv run python -m scripts.plot_recording tune H-A-1

The first word is "tune" or "report", then the file name without .mat.
The snapshot length is optional: 0.5, 1 or 2 seconds, 1 if left out.
"""

import argparse

from speed_demo import results

parser = argparse.ArgumentParser()
parser.add_argument("purpose", choices=tuple(results.TRIALS_FOR_PURPOSE))
parser.add_argument("file_name")
parser.add_argument(
    "snapshot_seconds",
    nargs="?",
    type=float,
    default=1.0,
    choices=results.ALLOWED_SNAPSHOT_SECONDS,
)
arguments = parser.parse_args()
chart_path = results.plot_recording_from_table(
    arguments.purpose, arguments.file_name, arguments.snapshot_seconds
)
print(f"saved {chart_path}")
