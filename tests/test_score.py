"""Tests for score.py, using made-up guesses and truths with a known answer."""

from pathlib import Path

import numpy as np
import pytest

from speed_demo import estimate, score

# The ten-guess example from the design: true speed 20, plus one with no truth.
EXAMPLE_GUESSES = np.array(
    [20.0, 20.1, 20.3, 20.8, 21.5, 10.0, 10.1, 40.0, 6.7, 27.0, 20.0]
)
EXAMPLE_TRUTHS = np.array([20.0] * 10 + [np.nan])


def test_error_is_signed_percent_of_the_truth():
    assert score.get_percent_error(20.3, 20.0) == pytest.approx(1.5)
    assert score.get_percent_error(19.7, 20.0) == pytest.approx(-1.5)


def test_guess_equal_to_truth_is_zero_error_and_in_the_one_percent_band():
    percent_errors, labels = score.score_guesses(np.array([20.0]), np.array([20.0]))
    assert percent_errors[0] == 0.0
    assert labels[0] == "close"
    assert score.get_share_within(percent_errors, labels, 1.0) == 100.0


@pytest.mark.parametrize(
    "band_percent, guess_inside, guess_outside",
    [(1.0, 20.19, 20.21), (2.0, 20.39, 20.41), (5.0, 20.99, 21.01)],
)
def test_just_inside_and_just_outside_each_band(
    band_percent, guess_inside, guess_outside
):
    guesses = np.array([guess_inside, guess_outside])
    percent_errors, labels = score.score_guesses(guesses, np.array([20.0, 20.0]))
    assert score.get_share_within(percent_errors, labels, band_percent) == 50.0


def test_bands_work_the_same_for_guesses_that_are_too_slow():
    guesses = np.array([19.81, 19.79])
    percent_errors, labels = score.score_guesses(guesses, np.array([20.0, 20.0]))
    assert score.get_share_within(percent_errors, labels, 1.0) == 50.0


@pytest.mark.parametrize(
    "guess, expected_label",
    [
        (20.0, "close"),
        (21.9, "close"),
        (18.1, "close"),
        (22.1, "other"),
        (17.9, "other"),
        (27.0, "other"),
        (10.0, "half"),
        (9.6, "half"),
        (10.4, "half"),
        (9.4, "other"),
        (10.6, "other"),
        (40.0, "double"),
        (38.1, "double"),
        (41.9, "double"),
        (42.1, "other"),
        (6.7, "third"),
        (6.4, "third"),
        (6.9, "third"),
        (7.1, "other"),
        (60.0, "triple"),
        (57.1, "triple"),
        (63.1, "other"),
    ],
)
def test_labels_for_guesses_against_a_truth_of_twenty(guess, expected_label):
    assert score.classify_guess(guess, 20.0) == expected_label


def test_nan_truth_is_skipped_and_nan_guess_is_a_miss():
    assert score.classify_guess(20.0, np.nan) == "skipped"
    assert score.classify_guess(np.nan, 20.0) == "other"


def test_half_and_double_are_counted_and_kept_out_of_the_average():
    guesses = np.array([20.2, 10.0, 40.0])
    truths = np.array([20.0, 20.0, 20.0])
    percent_errors, labels = score.score_guesses(guesses, truths)
    row = score.summarise_scores(percent_errors, labels, truths)
    assert row["half"] == 1
    assert row["double"] == 1
    # Only the 1% error of 20.2 is averaged. With all three it would be 50.3.
    assert row["average_error_of_close_guesses"] == pytest.approx(1.0)
    assert row["within_1_percent"] == pytest.approx(100 / 3)


def test_nan_truth_is_counted_as_skipped_and_not_as_a_miss():
    guesses = np.array([20.0, 20.0])
    truths = np.array([20.0, np.nan])
    percent_errors, labels = score.score_guesses(guesses, truths)
    row = score.summarise_scores(percent_errors, labels, truths)
    assert row["scored"] == 1
    assert row["skipped"] == 1
    assert row["other"] == 0
    assert row["within_1_percent"] == 100.0


def test_summary_row_for_the_ten_guess_example():
    percent_errors, labels = score.score_guesses(EXAMPLE_GUESSES, EXAMPLE_TRUTHS)
    row = score.summarise_scores(percent_errors, labels, EXAMPLE_TRUTHS)
    assert row["scored"] == 10
    assert row["skipped"] == 1
    assert row["within_1_percent"] == pytest.approx(20.0)
    assert row["within_2_percent"] == pytest.approx(30.0)
    assert row["within_5_percent"] == pytest.approx(40.0)
    assert row["half"] == 2
    assert row["double"] == 1
    assert row["third"] == 1
    assert row["triple"] == 0
    assert row["other"] == 1
    assert row["average_error_of_close_guesses"] == pytest.approx(2.7)
    assert row["average_signed_error_of_close_guesses"] == pytest.approx(2.7)
    assert row["truth_outside_range"] == 0


def test_signed_average_cancels_but_the_plain_average_does_not():
    guesses = np.array([20.3, 19.7])
    truths = np.array([20.0, 20.0])
    percent_errors, labels = score.score_guesses(guesses, truths)
    row = score.summarise_scores(percent_errors, labels, truths)
    assert row["average_error_of_close_guesses"] == pytest.approx(1.5)
    assert row["average_signed_error_of_close_guesses"] == pytest.approx(0.0)


def test_truth_outside_the_search_range_is_scored_and_also_counted():
    guesses = np.array([22.5, 20.0])
    truths = np.array([45.0, 20.0])
    percent_errors, labels = score.score_guesses(guesses, truths)
    row = score.summarise_scores(percent_errors, labels, truths)
    assert row["scored"] == 2
    assert row["half"] == 1
    assert row["truth_outside_range"] == 1


def test_summary_of_nothing_scored_has_nan_shares_and_averages():
    truths = np.array([np.nan])
    percent_errors, labels = score.score_guesses(np.array([20.0]), truths)
    row = score.summarise_scores(percent_errors, labels, truths)
    assert row["scored"] == 0
    assert np.isnan(row["within_1_percent"])
    assert np.isnan(row["average_error_of_close_guesses"])


def test_useful_confidence_gives_a_rising_hit_rate():
    # Eight snapshots, truth 20. The four least confident are all misses.
    guesses = np.array([10.0, 27.0, 40.0, 21.5, 20.0, 20.1, 20.3, 20.8])
    confidences = np.array([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
    percent_errors, labels = score.score_guesses(guesses, np.full(8, 20.0))
    hit_rates, group_sizes = score.get_hit_rate_by_confidence(
        confidences, percent_errors, labels
    )
    assert list(hit_rates) == [0.0, 0.0, 100.0, 100.0]
    assert list(group_sizes) == [2, 2, 2, 2]


def test_confidence_groups_follow_confidence_and_not_the_order_given():
    guesses = np.array([20.0, 10.0, 20.0, 10.0])
    confidences = np.array([0.9, 0.1, 0.8, 0.2])
    percent_errors, labels = score.score_guesses(guesses, np.full(4, 20.0))
    hit_rates, group_sizes = score.get_hit_rate_by_confidence(
        confidences, percent_errors, labels, group_count=2
    )
    assert list(hit_rates) == [0.0, 100.0]
    assert list(group_sizes) == [2, 2]


def test_confidence_groups_leave_out_skipped_snapshots():
    confidences = np.linspace(0.1, 0.9, 11)
    percent_errors, labels = score.score_guesses(EXAMPLE_GUESSES, EXAMPLE_TRUTHS)
    hit_rates, group_sizes = score.get_hit_rate_by_confidence(
        confidences, percent_errors, labels
    )
    # Ten scored snapshots in four groups: 3, 3, 2 and 2.
    assert list(group_sizes) == [3, 3, 2, 2]
    # 20.0, 20.1, 20.3 all hit; of 20.8, 21.5, 10.0 only 20.8 does.
    assert hit_rates == pytest.approx([100.0, 100 / 3, 0.0, 0.0])


def test_estimate_does_not_import_truth_or_score():
    source_lines = Path(estimate.__file__).read_text().splitlines()
    import_lines = [line for line in source_lines if "import" in line]
    for line in import_lines:
        assert "truth" not in line
        assert "score" not in line
