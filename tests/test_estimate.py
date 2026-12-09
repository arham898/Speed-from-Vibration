"""Tests for estimate.py: fake vibration with a known speed must be guessed."""

from pathlib import Path

import numpy as np
import pytest

from speed_demo import estimate, fake

SAMPLES_PER_SECOND = 25_600


def test_a_wave_of_height_one_shows_as_a_spike_of_height_one():
    vibration = fake.make_vibration(20, 1, SAMPLES_PER_SECOND, (1.0,), 0.0)
    frequencies, heights = estimate.get_spectrum(vibration, SAMPLES_PER_SECOND)
    assert frequencies[np.argmax(heights)] == pytest.approx(20)
    assert np.max(heights) == pytest.approx(1.0, abs=0.01)


def test_spectrum_dots_are_an_eighth_of_a_line_apart():
    vibration = fake.make_vibration(20, 2, SAMPLES_PER_SECOND)
    frequencies, _ = estimate.get_spectrum(vibration, SAMPLES_PER_SECOND)
    # A 2 second snapshot has lines 0.5 Hz apart, and 8 dots per line.
    assert frequencies[1] - frequencies[0] == pytest.approx(0.0625)


def test_refine_peak_finds_a_top_between_two_dots():
    positions = np.array([20.25, 20.375, 20.5])
    scores = np.array([0.90, 1.00, 0.96])
    assert estimate.refine_peak(positions, scores, 1) == pytest.approx(
        20.402, abs=0.001
    )


def test_refine_peak_leaves_a_dot_at_the_edge_alone():
    positions = np.array([5.0, 5.5, 6.0])
    scores = np.array([3.0, 2.0, 1.0])
    assert estimate.refine_peak(positions, scores, 0) == 5.0


def test_confidence_worked_examples():
    assert estimate.get_confidence(
        np.array([0.1, 0.1, 1.0, 0.1, 0.1])
    ) == pytest.approx(0.9)
    assert estimate.get_confidence(
        np.array([0.5, 0.5, 1.0, 0.5, 0.5])
    ) == pytest.approx(0.5)
    assert estimate.get_confidence(np.zeros(5)) == 0.0


def test_tallest_spike_gives_back_the_speed_of_a_clean_fake():
    vibration = fake.make_vibration(20, 1, SAMPLES_PER_SECOND)
    speed, _ = estimate.estimate_speed_tallest_spike(vibration, SAMPLES_PER_SECOND)
    assert speed == pytest.approx(20, abs=0.1)


@pytest.mark.parametrize("snapshot_seconds", [0.5, 1.0, 2.0])
def test_tallest_spike_is_within_a_tenth_between_two_lines(snapshot_seconds):
    vibration = fake.make_vibration(20.4, snapshot_seconds, SAMPLES_PER_SECOND)
    speed, _ = estimate.estimate_speed_tallest_spike(vibration, SAMPLES_PER_SECOND)
    assert speed == pytest.approx(20.4, abs=0.1)


def test_tallest_spike_picks_double_when_the_2x_wave_is_taller():
    # Records a known weakness of method A: the true speed here is 15.
    vibration = fake.make_vibration(15, 1, SAMPLES_PER_SECOND, (0.5, 1.0, 0.25))
    speed, _ = estimate.estimate_speed_tallest_spike(vibration, SAMPLES_PER_SECOND)
    assert speed == pytest.approx(30, abs=0.1)


def test_tallest_spike_only_looks_inside_the_search_range():
    vibration = fake.make_vibration(20, 1, SAMPLES_PER_SECOND)
    speed, _ = estimate.estimate_speed_tallest_spike(
        vibration, SAMPLES_PER_SECOND, 30, 50
    )
    assert speed == pytest.approx(40, abs=0.1)


def test_confidence_is_higher_for_a_clean_fake_than_a_noisy_one():
    clean = fake.make_vibration(20, 1, SAMPLES_PER_SECOND, noise_height=0.1)
    noisy = fake.make_vibration(20, 1, SAMPLES_PER_SECOND, noise_height=20.0)
    _, clean_confidence = estimate.estimate_speed_tallest_spike(
        clean, SAMPLES_PER_SECOND
    )
    _, noisy_confidence = estimate.estimate_speed_tallest_spike(
        noisy, SAMPLES_PER_SECOND
    )
    assert clean_confidence > 0.95
    assert noisy_confidence < clean_confidence


def test_refine_peak_leaves_a_dot_alone_when_a_neighbour_is_higher():
    positions = np.array([5.0, 5.5, 6.0])
    scores = np.array([1.0, 2.0, 3.0])
    assert estimate.refine_peak(positions, scores, 1) == 5.5


def test_harmonic_sums_add_the_heights_at_each_multiple():
    frequencies = np.array([0.0, 10.0, 20.0, 30.0, 40.0, 50.0, 60.0])
    heights = np.array([0.0, 0.0, 1.0, 0.0, 0.5, 0.0, 0.25])
    candidate_speeds = np.array([10.0, 15.0, 20.0])
    sums = estimate.get_harmonic_sums(frequencies, heights, candidate_speeds, 3)
    # 10 reads 10, 20, 30. 20 reads 20, 40, 60. 15 reads 15, 30, 45, where
    # 15 is halfway between 0.0 and 1.0 and 45 is halfway between 0.5 and 0.0.
    assert list(sums) == pytest.approx([1.0, 0.75, 1.75])


def test_harmonic_sum_gives_back_the_speed_of_a_clean_fake():
    vibration = fake.make_vibration(20, 1, SAMPLES_PER_SECOND)
    speed, _ = estimate.estimate_speed_harmonic_sum(vibration, SAMPLES_PER_SECOND)
    assert speed == pytest.approx(20, abs=0.1)


@pytest.mark.parametrize("snapshot_seconds", [0.5, 1.0, 2.0])
def test_harmonic_sum_is_within_a_tenth_between_two_lines(snapshot_seconds):
    vibration = fake.make_vibration(20.4, snapshot_seconds, SAMPLES_PER_SECOND)
    speed, _ = estimate.estimate_speed_harmonic_sum(vibration, SAMPLES_PER_SECOND)
    assert speed == pytest.approx(20.4, abs=0.1)


@pytest.mark.parametrize("use_tie_step", [False, True])
def test_harmonic_sum_is_right_when_the_2x_wave_is_taller(use_tie_step):
    vibration = fake.make_vibration(15, 1, SAMPLES_PER_SECOND, (0.5, 1.0, 0.25))
    speed, _ = estimate.estimate_speed_harmonic_sum(
        vibration, SAMPLES_PER_SECOND, use_tie_step=use_tie_step
    )
    assert speed == pytest.approx(15, abs=0.1)


def test_harmonic_sum_picks_half_with_only_a_1x_wave_and_no_tie_step():
    # Records a known weakness of method B: the true speed here is 20.
    vibration = fake.make_vibration(20, 1, SAMPLES_PER_SECOND, (1.0,))
    speed, _ = estimate.estimate_speed_harmonic_sum(vibration, SAMPLES_PER_SECOND)
    assert speed == pytest.approx(10, abs=0.1)


@pytest.mark.parametrize("snapshot_seconds", [0.5, 1.0, 2.0])
def test_tie_step_fixes_the_fake_with_only_a_1x_wave(snapshot_seconds):
    vibration = fake.make_vibration(20, snapshot_seconds, SAMPLES_PER_SECOND, (1.0,))
    speed, _ = estimate.estimate_speed_harmonic_sum(
        vibration, SAMPLES_PER_SECOND, use_tie_step=True
    )
    assert speed == pytest.approx(20, abs=0.1)


def test_tie_step_pushes_a_weak_1x_wave_to_double():
    # Records the cost of the tie step: the true speed here is 15.
    vibration = fake.make_vibration(15, 1, SAMPLES_PER_SECOND, (0.1, 1.0))
    step_off, _ = estimate.estimate_speed_harmonic_sum(vibration, SAMPLES_PER_SECOND)
    step_on, _ = estimate.estimate_speed_harmonic_sum(
        vibration, SAMPLES_PER_SECOND, use_tie_step=True
    )
    assert step_off == pytest.approx(15, abs=0.1)
    assert step_on == pytest.approx(30, abs=0.1)


def test_harmonic_sum_confidence_is_higher_for_a_clean_fake():
    clean = fake.make_vibration(20, 1, SAMPLES_PER_SECOND, noise_height=0.1)
    noisy = fake.make_vibration(20, 1, SAMPLES_PER_SECOND, noise_height=20.0)
    _, clean_confidence = estimate.estimate_speed_harmonic_sum(
        clean, SAMPLES_PER_SECOND
    )
    _, noisy_confidence = estimate.estimate_speed_harmonic_sum(
        noisy, SAMPLES_PER_SECOND
    )
    assert clean_confidence > 0.95
    assert noisy_confidence < clean_confidence


def test_estimate_does_not_import_truth():
    source_lines = Path(estimate.__file__).read_text().splitlines()
    import_lines = [line for line in source_lines if "import" in line]
    assert import_lines == ["import numpy as np"]
