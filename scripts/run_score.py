"""Score the real recordings. Run: uv run python -m scripts.run_score tune

The first word is required: "tune" (trials 1 and 2) or "report" (trial 3).
The snapshot length is optional: 0.5, 1 or 2 seconds, 1 if left out.
"""

import argparse

from speed_demo import results

parser = argparse.ArgumentParser()
parser.add_argument("purpose", choices=tuple(results.TRIALS_FOR_PURPOSE))
parser.add_argument(
    "snapshot_seconds",
    nargs="?",
    type=float,
    default=1.0,
    choices=results.ALLOWED_SNAPSHOT_SECONDS,
)
arguments = parser.parse_args()
summary_rows = results.run_scoring(
    "data", arguments.purpose, arguments.snapshot_seconds
)
print(results.format_summary(summary_rows))
