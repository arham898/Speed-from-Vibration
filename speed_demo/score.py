"""Mark guessed speeds against true speeds. The only module that compares them."""

import numpy as np

from speed_demo import estimate, snapshot, truth

BAND_PERCENTS = (1.0, 2.0, 5.0)
HIT_BAND_PERCENT = 5.0
CLOSE_CUTOFF_PERCENT = 10.0
MULTIPLE_TOLERANCE = 0.05
NAMED_MULTIPLES = (("third", 1 / 3), ("half", 1 / 2), ("double", 2.0), ("triple", 3.0))
MISS_LABELS = ("half", "double", "third", "triple", "other")

METHOD_NAMES = (
    "A tallest spike",
    "B tie step off",
    "B tie step on",
    "B with spike checks",
)


def get_percent_error(guess, truth):
    """Return how far the guess is from the truth, as a percentage of the truth.

    Signed: above zero means the guess is too fast, below zero too slow.
    """
    return (guess - truth) / truth * 100


def classify_guess(guess, truth):
    """Return one label for a guess: what kind of hit or miss it is.

    "skipped" when there is no true speed, "third", "half", "double" or
    "triple" when the guess is within 5% of that multiple of the truth,
    "close" when it is within 10% of the truth, and "other" for the rest.
    """
    if np.isnan(truth):
        return "skipped"
    # A method that gives no number has failed, so it is a miss, not a skip.
    if not np.isfinite(guess):
        return "other"
    ratio = guess / truth
    for label, multiple in NAMED_MULTIPLES:
        if abs(ratio - multiple) <= MULTIPLE_TOLERANCE * multiple:
            return label
    if abs(get_percent_error(guess, truth)) <= CLOSE_CUTOFF_PERCENT:
        return "close"
    return "other"


def score_guesses(guesses, truths):
    """Return the signed percent error and the label for every snapshot."""
    percent_errors = np.zeros(len(guesses))
    labels = []
    for number in range(len(guesses)):
        percent_errors[number] = get_percent_error(guesses[number], truths[number])
        labels.append(classify_guess(guesses[number], truths[number]))
    return percent_errors, np.array(labels)


def get_share_within(percent_errors, labels, band_percent):
    """Return the percentage of scored snapshots with an error inside the band.

    It is a share of every scored snapshot, big misses included, so a
    method cannot look good by being right only when it is not badly wrong.
    """
    scored_count = np.sum(labels != "skipped")
    if scored_count == 0:
        return np.nan
    # A nan error (no true speed, or no guess) is never inside a band.
    is_within = np.abs(percent_errors) <= band_percent
    return 100 * np.sum(is_within) / scored_count


def get_average(values):
    """Return the average, or nan when there is nothing to average."""
    if len(values) == 0:
        return np.nan
    return np.mean(values)


def summarise_scores(
    percent_errors, labels, truths, lowest_speed=5.0, highest_speed=40.0
):
    """Return one row of the results table, as a dictionary of column names.

    The two averages use the "close" guesses only. Every other kind of
    miss is a count. lowest_speed and highest_speed are the search range
    the guesses were made with.
    """
    row = {"scored": int(np.sum(labels != "skipped"))}
    row["skipped"] = int(np.sum(labels == "skipped"))
    for band_percent in BAND_PERCENTS:
        share = get_share_within(percent_errors, labels, band_percent)
        row[f"within_{band_percent:g}_percent"] = share
    for label in ("close",) + MISS_LABELS:
        row[label] = int(np.sum(labels == label))
    close_errors = percent_errors[labels == "close"]
    row["average_error_of_close_guesses"] = get_average(np.abs(close_errors))
    row["average_signed_error_of_close_guesses"] = get_average(close_errors)
    # No guess could have been right for these, whatever the method.
    is_outside = (truths < lowest_speed) | (truths > highest_speed)
    row["truth_outside_range"] = int(np.sum(is_outside))
    return row


def get_hit_rate_by_confidence(confidences, percent_errors, labels, group_count=4):
    """Return the percentage of hits in each confidence group, and group sizes.

    The scored snapshots are lined up from least to most confident and cut
    into equal groups. A hit is a guess within 5% of the truth. If
    confidence is useful, the hit rate rises from the first group to the last.
    """
    is_scored = labels != "skipped"
    is_hit = np.abs(percent_errors[is_scored]) <= HIT_BAND_PERCENT
    # Sorting would put a nan confidence last, among the most confident.
    # No confidence at all belongs with the least confident.
    sortable = np.where(np.isnan(confidences), -np.inf, confidences)
    least_to_most_confident = np.argsort(sortable[is_scored], kind="stable")
    groups = np.array_split(is_hit[least_to_most_confident], group_count)
    hit_rates = np.zeros(group_count)
    group_sizes = np.zeros(group_count, dtype=int)
    for number in range(group_count):
        group_sizes[number] = len(groups[number])
        hit_rates[number] = 100 * get_average(groups[number])
    return hit_rates, group_sizes


def guess_with_method(method_name, one_snapshot, samples_per_second):
    """Return the guess and confidence from the method with that name."""
    if method_name == "A tallest spike":
        return estimate.estimate_speed_tallest_spike(one_snapshot, samples_per_second)
    if method_name == "B with spike checks":
        return estimate.estimate_speed_with_checks(one_snapshot, samples_per_second)
    use_tie_step = method_name == "B tie step on"
    return estimate.estimate_speed_harmonic_sum(
        one_snapshot, samples_per_second, use_tie_step=use_tie_step
    )


def describe_window(
    encoder, start_seconds, end_seconds, samples_per_second, pulses_per_turn
):
    """Return the true speed in one window and how much it changed, as a row.

    The change is the true speed in the second half of the window minus
    the true speed in the first half, so above zero means speeding up.
    """
    middle_seconds = (start_seconds + end_seconds) / 2
    rate = samples_per_second
    whole = truth.get_speed_in_window(
        encoder, start_seconds, end_seconds, rate, pulses_per_turn
    )
    first_half = truth.get_speed_in_window(
        encoder, start_seconds, middle_seconds, rate, pulses_per_turn
    )
    second_half = truth.get_speed_in_window(
        encoder, middle_seconds, end_seconds, rate, pulses_per_turn
    )
    return {
        "start_seconds": float(start_seconds),
        "true_speed": float(whole),
        "speed_change_between_halves_hz": float(second_half - first_half),
    }


def score_one_guess(method_name, guess, confidence, true_speed):
    """Return the method's part of one row: guess, confidence, error, label."""
    return {
        "method": method_name,
        "guess": float(guess),
        "confidence": float(confidence),
        "percent_error": float(get_percent_error(guess, true_speed)),
        "label": classify_guess(guess, true_speed),
    }


def score_recording(
    vibration, encoder, samples_per_second, snapshot_seconds=1.0, pulses_per_turn=1024
):
    """Return the per-snapshot table for one recording, as a list of rows.

    There is one row per snapshot per method, so four rows per snapshot.
    """
    snapshots, starts, ends = snapshot.make_snapshots(
        vibration, samples_per_second, snapshot_seconds
    )
    rows = []
    for number in range(len(snapshots)):
        window = describe_window(
            encoder, starts[number], ends[number], samples_per_second, pulses_per_turn
        )
        for method_name in METHOD_NAMES:
            guess, confidence = guess_with_method(
                method_name, snapshots[number], snapshot.SNAPSHOT_SAMPLES_PER_SECOND
            )
            row = {"snapshot_seconds": snapshot_seconds, "snapshot_number": number}
            row.update(window)
            row.update(
                score_one_guess(method_name, guess, confidence, window["true_speed"])
            )
            rows.append(row)
    return rows


def get_column(rows, column_name, method_name):
    """Return one column of the per-snapshot table for one method, as an array."""
    values = []
    for row in rows:
        if row["method"] == method_name:
            values.append(row[column_name])
    return np.array(values)
