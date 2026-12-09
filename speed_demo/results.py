"""Tables, file selection and the runner, from rows score.py has already marked."""

import csv
import re
from pathlib import Path

from speed_demo import charts, load, score

TRIALS_FOR_PURPOSE = {"tune": (1, 2), "report": (3,)}
ALLOWED_SNAPSHOT_SECONDS = (0.5, 1.0, 2.0)
TEXT_COLUMNS = ("file", "method", "label")


def summarise_rows(rows):
    """Return the results table: one summary row for each of the three methods."""
    summary_rows = []
    for method_name in score.METHOD_NAMES:
        percent_errors = score.get_column(rows, "percent_error", method_name)
        labels = score.get_column(rows, "label", method_name)
        truths = score.get_column(rows, "true_speed", method_name)
        summary = {"method": method_name}
        summary.update(score.summarise_scores(percent_errors, labels, truths))
        summary_rows.append(summary)
    return summary_rows


def get_confidence_rows(rows, group_count=4):
    """Return the confidence table: one row per method per confidence group.

    Group 1 holds the least confident snapshots and the last group the most.
    """
    confidence_rows = []
    for method_name in score.METHOD_NAMES:
        hit_rates, group_sizes = score.get_hit_rate_by_confidence(
            score.get_column(rows, "confidence", method_name),
            score.get_column(rows, "percent_error", method_name),
            score.get_column(rows, "label", method_name),
            group_count,
        )
        for number in range(group_count):
            confidence_rows.append(
                {
                    "method": method_name,
                    "confidence_group": number + 1,
                    "snapshots": int(group_sizes[number]),
                    "percent_within_5": float(hit_rates[number]),
                }
            )
    return confidence_rows


def format_summary(summary_rows):
    """Return the results table as text, one line per column, for printing."""
    lines = []
    for column_name in summary_rows[0]:
        line = f"{column_name:40}"
        for summary in summary_rows:
            value = summary[column_name]
            if isinstance(value, float):
                value = f"{value:.2f}"
            line = line + f"{value:>18}"
        lines.append(line)
    return "\n".join(lines)


def write_table(file_path, rows):
    """Save a list of rows as a CSV file, with the column names on the first line."""
    # newline="" stops Windows from adding a blank line after every row.
    with open(file_path, "w", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def read_table(file_path):
    """Return the rows of a CSV file saved by write_table.

    Everything in a CSV file is text, so the number columns are turned
    back into numbers.
    """
    rows = []
    with open(file_path, newline="") as csv_file:
        for text_row in csv.DictReader(csv_file):
            row = {}
            for column_name in text_row:
                text = text_row[column_name]
                is_text_column = column_name in TEXT_COLUMNS
                row[column_name] = text if is_text_column else float(text)
            rows.append(row)
    return rows


def get_trial_number(file_path):
    """Return the trial number, 1 to 3, from a name like H-A-1.mat.

    A name that does not fit the pattern is an error, so that no file is
    ever put in the wrong group by a guess.
    """
    name = Path(file_path).stem
    # One capital letter, a dash, one capital letter, a dash, then 1, 2 or 3.
    match = re.fullmatch(r"[A-Z]-[A-Z]-([123])", name)
    if match is None:
        raise ValueError(f"cannot read a trial number from the file name {name!r}")
    return int(match.group(1))


def select_files_for(file_paths, purpose):
    """Return only the files for one purpose, in name order.

    "tune" gives trials 1 and 2 and "report" gives trial 3. There is no
    way to ask for all three, so the two groups cannot be mixed.
    """
    if purpose not in TRIALS_FOR_PURPOSE:
        raise ValueError(f'purpose must be "tune" or "report", not {purpose!r}')
    wanted_trials = TRIALS_FOR_PURPOSE[purpose]
    chosen = []
    for file_path in sorted(file_paths):
        if get_trial_number(file_path) in wanted_trials:
            chosen.append(file_path)
    return chosen


def make_tag(purpose, snapshot_seconds):
    """Return the text that goes in every output file name, like tune_1s."""
    if purpose not in TRIALS_FOR_PURPOSE:
        raise ValueError(f'purpose must be "tune" or "report", not {purpose!r}')
    if snapshot_seconds not in ALLOWED_SNAPSHOT_SECONDS:
        raise ValueError(f"snapshot length must be 0.5, 1 or 2, not {snapshot_seconds}")
    return f"{purpose}_{snapshot_seconds:g}s"


def score_files(file_paths, snapshot_seconds, samples_per_second, pulses_per_turn):
    """Return the per-snapshot table for several recording files."""
    rows = []
    for file_path in file_paths:
        vibration, encoder = load.load_recording(file_path)
        recording_rows = score.score_recording(
            vibration, encoder, samples_per_second, snapshot_seconds, pulses_per_turn
        )
        for recording_row in recording_rows:
            row = {"file": Path(file_path).stem}
            row["trial"] = get_trial_number(file_path)
            row.update(recording_row)
            rows.append(row)
    return rows


def save_tables(rows, results_folder, tag):
    """Save the per-snapshot, results and confidence tables as CSV files."""
    folder = Path(results_folder)
    folder.mkdir(exist_ok=True)
    write_table(folder / f"snapshots_{tag}.csv", rows)
    write_table(folder / f"summary_{tag}.csv", summarise_rows(rows))
    write_table(folder / f"confidence_{tag}.csv", get_confidence_rows(rows))


def run_scoring(
    data_folder,
    purpose,
    snapshot_seconds=1.0,
    results_folder="results",
    figures_folder="figures",
    samples_per_second=load.SAMPLES_PER_SECOND,
    pulses_per_turn=1024,
):
    """Score every recording for one purpose, save tables and charts.

    Returns the results table. purpose is "tune" or "report".
    """
    tag = make_tag(purpose, snapshot_seconds)
    all_files = Path(data_folder).glob("**/*.mat")
    chosen_files = select_files_for(all_files, purpose)
    if len(chosen_files) == 0:
        raise ValueError(f"no recordings for {purpose!r} found in {data_folder}")
    rows = score_files(
        chosen_files, snapshot_seconds, samples_per_second, pulses_per_turn
    )
    save_tables(rows, results_folder, tag)
    charts.save_charts(rows, figures_folder, tag)
    return summarise_rows(rows)


def plot_recording_from_table(
    purpose,
    file_name,
    snapshot_seconds=1.0,
    results_folder="results",
    figures_folder="figures",
):
    """Draw chart 5 for one recording, from a per-snapshot table saved earlier.

    Returns the path of the chart. Asking for a file that is not in that
    table is an error, for example a trial 3 file from the "tune" table.
    """
    tag = make_tag(purpose, snapshot_seconds)
    rows = read_table(Path(results_folder) / f"snapshots_{tag}.csv")
    chart_path = Path(figures_folder) / f"speed_over_time_{file_name}_{tag}.png"
    charts.plot_speed_over_time(rows, file_name, f"{file_name} ({tag})", chart_path)
    return chart_path
