"""Tests for score.py, using made-up guesses and truths with a known answer."""

from pathlib import Path

import numpy as np
import pytest
import scipy.io

from speed_demo import charts, estimate, fake, results, score

# Small numbers so the fake recordings are quick to make and to save.
FAKE_SAMPLES_PER_SECOND = 25_600
FAKE_PULSES_PER_TURN = 16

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


def test_the_label_counts_add_up_to_the_scored_count():
    percent_errors, labels = score.score_guesses(EXAMPLE_GUESSES, EXAMPLE_TRUTHS)
    row = score.summarise_scores(percent_errors, labels, EXAMPLE_TRUTHS)
    assert row["close"] == 5
    label_total = 0
    for label in ("close", "half", "double", "third", "triple", "other"):
        label_total = label_total + row[label]
    assert label_total == row["scored"]


def test_a_nan_confidence_goes_in_the_least_confident_group():
    # The only miss has no confidence. It must land in the first group.
    guesses = np.array([20.0, 20.0, 10.0, 20.0])
    confidences = np.array([0.5, 0.6, np.nan, 0.7])
    percent_errors, labels = score.score_guesses(guesses, np.full(4, 20.0))
    hit_rates, group_sizes = score.get_hit_rate_by_confidence(
        confidences, percent_errors, labels, group_count=2
    )
    assert list(hit_rates) == [50.0, 100.0]
    assert list(group_sizes) == [2, 2]


def make_fake_signals(speed, harmonic_heights=(1.0, 0.5, 0.25), duration_seconds=2.0):
    """Return a small fake vibration and encoder at one steady speed, no noise."""
    vibration = fake.make_vibration(
        speed, duration_seconds, FAKE_SAMPLES_PER_SECOND, harmonic_heights, 0.0
    )
    encoder = fake.make_encoder_pulses(
        speed, duration_seconds, FAKE_SAMPLES_PER_SECOND, FAKE_PULSES_PER_TURN
    )
    return vibration, encoder


def score_small_fake(speed, harmonic_heights=(1.0, 0.5, 0.25)):
    """Return the per-snapshot table for one small fake recording."""
    vibration, encoder = make_fake_signals(speed, harmonic_heights)
    return score.score_recording(
        vibration, encoder, FAKE_SAMPLES_PER_SECOND, 1.0, FAKE_PULSES_PER_TURN
    )


def test_end_to_end_fake_at_twenty_turns_per_second():
    # The same sample rate and pulse count as the real recordings.
    vibration = fake.make_vibration(20, 2, 200_000, (1.0, 0.5, 0.25), 0.0)
    encoder = fake.make_encoder_pulses(20, 2, 200_000)
    rows = score.score_recording(vibration, encoder, 200_000)
    # Two snapshots of one second, four methods each.
    assert len(rows) == 8
    for row in rows:
        assert row["true_speed"] == pytest.approx(20.0, abs=0.01)
        assert row["guess"] == pytest.approx(20.0, abs=0.1)
        assert row["label"] == "close"
        assert row["speed_change_between_halves_hz"] == pytest.approx(0.0, abs=0.01)
    for summary in results.summarise_rows(rows):
        assert summary["scored"] == 2
        assert summary["skipped"] == 0
        assert summary["within_1_percent"] == 100.0
        assert summary["close"] == 2


def test_rows_hold_the_snapshot_number_start_time_and_length():
    rows = score_small_fake(20)
    assert [row["snapshot_number"] for row in rows] == [0, 0, 0, 0, 1, 1, 1, 1]
    assert [row["start_seconds"] for row in rows] == [0.0, 0.0, 0.0, 0.0, 1.0, 1.0, 1.0, 1.0]
    assert [row["snapshot_seconds"] for row in rows] == [1.0] * 8
    assert [row["method"] for row in rows[:4]] == list(score.METHOD_NAMES)


def test_table_has_four_rows_that_differ_on_a_fake_with_only_a_1x_wave():
    summary_rows = results.summarise_rows(score_small_fake(20, harmonic_heights=(1.0,)))
    assert [summary["method"] for summary in summary_rows] == [
        "A tallest spike",
        "B tie step off",
        "B tie step on",
        "B with spike checks",
    ]
    method_a, method_b_off, method_b_on, method_b_checks = summary_rows
    assert method_a["within_1_percent"] == 100.0
    assert method_b_on["within_1_percent"] == 100.0
    assert method_b_checks["within_1_percent"] == 100.0
    # Without the tie step, method B settles on a slower candidate.
    assert method_b_off["within_1_percent"] == 0.0
    assert method_b_off["half"] + method_b_off["third"] == method_b_off["scored"]


def test_tall_2x_wave_is_counted_as_double_for_method_a_only():
    summary_rows = results.summarise_rows(score_small_fake(14, (0.3, 1.0, 0.2)))
    method_a, method_b_off, method_b_on, method_b_checks = summary_rows
    assert method_a["double"] == 2
    assert method_b_off["double"] == 0
    assert method_b_off["within_1_percent"] == 100.0
    assert method_b_on["within_1_percent"] == 100.0
    assert method_b_checks["within_1_percent"] == 100.0


def test_speed_change_is_second_half_minus_first_half():
    first_half = fake.make_encoder_pulses(18, 0.5, FAKE_SAMPLES_PER_SECOND, 16)
    second_half = fake.make_encoder_pulses(19, 0.5, FAKE_SAMPLES_PER_SECOND, 16)
    encoder = np.concatenate([first_half, second_half])
    window = score.describe_window(encoder, 0.0, 1.0, FAKE_SAMPLES_PER_SECOND, 16)
    assert window["speed_change_between_halves_hz"] == pytest.approx(1.0, abs=0.05)
    assert window["true_speed"] == pytest.approx(18.5, abs=0.05)
    slowing = np.concatenate([second_half, first_half])
    window = score.describe_window(slowing, 0.0, 1.0, FAKE_SAMPLES_PER_SECOND, 16)
    assert window["speed_change_between_halves_hz"] == pytest.approx(-1.0, abs=0.05)


def test_speed_change_is_nan_when_one_half_has_no_pulses():
    first_half = fake.make_encoder_pulses(18, 0.5, FAKE_SAMPLES_PER_SECOND, 16)
    encoder = np.concatenate([first_half, np.zeros(len(first_half))])
    window = score.describe_window(encoder, 0.0, 1.0, FAKE_SAMPLES_PER_SECOND, 16)
    assert np.isnan(window["speed_change_between_halves_hz"])


def test_a_recording_with_no_pulses_is_skipped_for_every_method():
    vibration, encoder = make_fake_signals(20)
    rows = score.score_recording(
        vibration, np.zeros(len(encoder)), FAKE_SAMPLES_PER_SECOND, 1.0, 16
    )
    for summary in results.summarise_rows(rows):
        assert summary["scored"] == 0
        assert summary["skipped"] == 2


def test_outcome_shares_for_the_ten_guess_example_add_up_to_100():
    percent_errors, labels = score.score_guesses(EXAMPLE_GUESSES, EXAMPLE_TRUTHS)
    shares = charts.get_outcome_shares(percent_errors, labels)
    # within 1%, 1 to 2%, 2 to 5%, 5 to 10%, half, double, third, triple, other
    assert list(shares) == [20, 10, 10, 10, 20, 10, 10, 0, 10]
    assert np.sum(shares) == 100


def test_confidence_rows_show_the_size_of_every_group():
    confidence_rows = results.get_confidence_rows(score_small_fake(20), group_count=2)
    assert len(confidence_rows) == 8
    for row in confidence_rows:
        assert row["snapshots"] == 1
        assert row["percent_within_5"] == 100.0
    assert [row["confidence_group"] for row in confidence_rows[:2]] == [1, 2]


def test_summary_text_names_every_method_and_column():
    text = results.format_summary(results.summarise_rows(score_small_fake(20)))
    for method_name in score.METHOD_NAMES:
        assert method_name in text
    assert "average_error_of_close_guesses" in text


def test_table_read_back_from_a_file_equals_the_table_saved(tmp_path):
    rows = score_small_fake(20)
    results.write_table(tmp_path / "table.csv", rows)
    assert results.read_table(tmp_path / "table.csv") == rows


def test_trial_number_comes_from_the_file_name():
    assert results.get_trial_number("data/1 healthy/H-A-1.mat") == 1
    assert results.get_trial_number("O-D-3.mat") == 3


@pytest.mark.parametrize("bad_name", ["notes.mat", "H-A-4.mat", "H-A-1 copy.mat"])
def test_file_name_that_does_not_fit_the_pattern_is_an_error(bad_name):
    with pytest.raises(ValueError):
        results.get_trial_number(bad_name)


def test_tune_gives_trials_1_and_2_and_report_gives_trial_3():
    file_paths = ["b/I-A-3.mat", "a/H-A-2.mat", "a/H-A-1.mat", "a/H-A-3.mat"]
    assert results.select_files_for(file_paths, "tune") == [
        "a/H-A-1.mat",
        "a/H-A-2.mat",
    ]
    assert results.select_files_for(file_paths, "report") == [
        "a/H-A-3.mat",
        "b/I-A-3.mat",
    ]


@pytest.mark.parametrize("bad_purpose", ["all", "", "Tune", "test"])
def test_any_other_purpose_is_an_error(bad_purpose):
    with pytest.raises(ValueError):
        results.select_files_for(["H-A-1.mat"], bad_purpose)
    with pytest.raises(ValueError):
        results.make_tag(bad_purpose, 1.0)


def test_tag_holds_the_purpose_and_the_snapshot_length():
    assert results.make_tag("tune", 1.0) == "tune_1s"
    assert results.make_tag("report", 0.5) == "report_0.5s"
    assert results.make_tag("tune", 2) == "tune_2s"


@pytest.mark.parametrize("bad_length", [0.7, 0, 3, 1.5])
def test_any_other_snapshot_length_is_an_error(bad_length):
    with pytest.raises(ValueError):
        results.make_tag("tune", bad_length)


def write_fake_data_folder(data_folder):
    """Save six tiny fake recordings, laid out and named like the real ones.

    Trials 1 and 2 turn at 20 and trial 3 at 25, so the true speeds in a
    table show which trials went into it.
    """
    for folder_name, letter in (("1 healthy", "H"), ("2 inner race", "I")):
        (data_folder / folder_name).mkdir(parents=True)
        for trial in (1, 2, 3):
            speed = 25 if trial == 3 else 20
            vibration, encoder = make_fake_signals(speed)
            contents = {
                "Channel_1": vibration.reshape(-1, 1),
                "Channel_2": encoder.reshape(-1, 1),
            }
            file_path = data_folder / folder_name / f"{letter}-A-{trial}.mat"
            scipy.io.savemat(file_path, contents)


def run_on_fake_folder(tmp_path, purpose, snapshot_seconds=1.0):
    """Run the scoring on the fake data folder and return the results table."""
    if not (tmp_path / "data").exists():
        write_fake_data_folder(tmp_path / "data")
    return results.run_scoring(
        tmp_path / "data",
        purpose,
        snapshot_seconds,
        tmp_path / "results",
        tmp_path / "figures",
        FAKE_SAMPLES_PER_SECOND,
        FAKE_PULSES_PER_TURN,
    )


def test_tune_run_uses_only_trials_1_and_2(tmp_path):
    summary_rows = run_on_fake_folder(tmp_path, "tune")
    rows = results.read_table(tmp_path / "results" / "snapshots_tune_1s.csv")
    assert {row["file"] for row in rows} == {"H-A-1", "H-A-2", "I-A-1", "I-A-2"}
    assert {row["trial"] for row in rows} == {1, 2}
    # Four files, two snapshots each, four methods.
    assert len(rows) == 32
    for row in rows:
        assert row["true_speed"] == pytest.approx(20.0, abs=0.01)
        assert row["snapshot_seconds"] == 1.0
    assert summary_rows[0]["scored"] == 8
    assert summary_rows[0]["within_1_percent"] == 100.0


def test_report_run_uses_only_trial_3(tmp_path):
    run_on_fake_folder(tmp_path, "report")
    rows = results.read_table(tmp_path / "results" / "snapshots_report_1s.csv")
    assert {row["file"] for row in rows} == {"H-A-3", "I-A-3"}
    assert {row["trial"] for row in rows} == {3}
    for row in rows:
        assert row["true_speed"] == pytest.approx(25.0, abs=0.01)


def test_run_saves_three_tables_and_four_charts_named_by_purpose_and_length(tmp_path):
    run_on_fake_folder(tmp_path, "tune", 0.5)
    saved_tables = sorted(path.name for path in (tmp_path / "results").iterdir())
    assert saved_tables == [
        "confidence_tune_0.5s.csv",
        "snapshots_tune_0.5s.csv",
        "summary_tune_0.5s.csv",
    ]
    saved_charts = sorted(path.name for path in (tmp_path / "figures").iterdir())
    assert saved_charts == [
        "confidence_tune_0.5s.png",
        "error_vs_speed_change_tune_0.5s.png",
        "guess_vs_truth_tune_0.5s.png",
        "outcomes_tune_0.5s.png",
    ]
    rows = results.read_table(tmp_path / "results" / "snapshots_tune_0.5s.csv")
    # Four files, four half-second snapshots each, four methods.
    assert len(rows) == 64
    assert {row["snapshot_seconds"] for row in rows} == {0.5}
    summary = results.read_table(tmp_path / "results" / "summary_tune_0.5s.csv")
    assert [row["method"] for row in summary] == list(score.METHOD_NAMES)


def test_run_with_a_bad_purpose_or_length_is_an_error_and_saves_nothing(tmp_path):
    with pytest.raises(ValueError):
        run_on_fake_folder(tmp_path, "all")
    with pytest.raises(ValueError):
        run_on_fake_folder(tmp_path, "tune", 0.7)
    assert not (tmp_path / "results").exists()
    assert not (tmp_path / "figures").exists()


def test_run_on_a_folder_with_no_recordings_is_an_error(tmp_path):
    (tmp_path / "data").mkdir()
    with pytest.raises(ValueError):
        run_on_fake_folder(tmp_path, "tune")


def test_run_stops_at_a_file_name_it_cannot_read_a_trial_from(tmp_path):
    write_fake_data_folder(tmp_path / "data")
    (tmp_path / "data" / "1 healthy" / "H-A-1.mat").rename(
        tmp_path / "data" / "1 healthy" / "extra.mat"
    )
    with pytest.raises(ValueError):
        run_on_fake_folder(tmp_path, "tune")


def test_chart_of_one_recording_is_drawn_from_the_saved_table(tmp_path):
    run_on_fake_folder(tmp_path, "tune")
    chart_path = results.plot_recording_from_table(
        "tune", "H-A-1", 1.0, tmp_path / "results", tmp_path / "figures"
    )
    assert chart_path.name == "speed_over_time_H-A-1_tune_1s.png"
    assert chart_path.exists()


def test_chart_of_a_trial_3_recording_cannot_come_from_the_tune_table(tmp_path):
    run_on_fake_folder(tmp_path, "tune")
    with pytest.raises(ValueError):
        results.plot_recording_from_table(
            "tune", "H-A-3", 1.0, tmp_path / "results", tmp_path / "figures"
        )


def test_charts_does_not_import_estimate_or_truth():
    source_lines = Path(charts.__file__).read_text().splitlines()
    import_lines = [line for line in source_lines if "import" in line]
    for line in import_lines:
        assert "estimate" not in line
        assert "truth" not in line
