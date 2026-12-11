"""Count each kind of miss per file. Run: uv run python -m scripts.list_misses

Reads results/snapshots_tune_1s.csv, which scripts.run_score has saved.
For each method the files are listed with the most misses first.
"""

from speed_demo import results, score

TABLE_PATH = "results/snapshots_tune_1s.csv"


def count_misses_per_file(rows, method_name):
    """Return, for each file, how many snapshots got each miss label."""
    counts = {}
    for row in rows:
        if row["method"] != method_name:
            continue
        if row["file"] not in counts:
            counts[row["file"]] = dict.fromkeys(score.MISS_LABELS, 0)
        if row["label"] in score.MISS_LABELS:
            counts[row["file"]][row["label"]] += 1
    return counts


def get_total(file_counts):
    """Return the number of misses of every kind in one file."""
    return sum(file_counts.values())


def print_misses(rows, method_name):
    """Print one line per file that has a miss, worst file first."""
    counts = count_misses_per_file(rows, method_name)
    # Sorting names first keeps files with equal totals in name order.
    file_names = sorted(sorted(counts), key=lambda name: -get_total(counts[name]))
    print(f"\n{method_name}")
    print(f"{'file':8}" + "".join(f"{label:>8}" for label in score.MISS_LABELS))
    for file_name in file_names:
        if get_total(counts[file_name]) == 0:
            continue
        line = f"{file_name:8}"
        for label in score.MISS_LABELS:
            line = line + f"{counts[file_name][label]:>8}"
        print(line + f"{get_total(counts[file_name]):>8} of 10")


rows = results.read_table(TABLE_PATH)
print(f"from {TABLE_PATH}")
for method_name in score.METHOD_NAMES:
    print_misses(rows, method_name)
