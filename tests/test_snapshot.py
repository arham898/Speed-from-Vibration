"""Tests for snapshot.py: fake vibration must come back cut up and undamaged."""

import numpy as np

from speed_demo import fake, snapshot

SAMPLES_PER_SECOND = 200_000


def get_wave_heights(one_snapshot):
    """Return the height of the wave at each frequency in a 1 second snapshot.

    For a 1 second snapshot, position 20 in the answer is the wave at 20 Hz.
    """
    spectrum = np.fft.rfft(one_snapshot)
    return np.abs(spectrum) / (len(one_snapshot) / 2)


def test_reduced_signal_has_the_right_number_of_samples():
    vibration = fake.make_vibration(20, 2, SAMPLES_PER_SECOND)
    reduced = snapshot.reduce_sample_rate(vibration, SAMPLES_PER_SECOND, 25_600)
    assert len(reduced) == 51_200


def test_each_snapshot_has_the_right_number_of_samples():
    vibration = fake.make_vibration(20, 2, SAMPLES_PER_SECOND)
    one_second, _, _ = snapshot.make_snapshots(vibration, SAMPLES_PER_SECOND, 1.0)
    half_second, _, _ = snapshot.make_snapshots(vibration, SAMPLES_PER_SECOND, 0.5)
    assert one_second.shape == (2, 25_600)
    assert half_second.shape == (4, 12_800)


def test_snapshots_come_with_the_right_start_and_end_times():
    vibration = fake.make_vibration(20, 3, SAMPLES_PER_SECOND)
    snapshots, start_seconds, end_seconds = snapshot.make_snapshots(
        vibration, SAMPLES_PER_SECOND, 1.0
    )
    assert len(snapshots) == 3
    assert list(start_seconds) == [0.0, 1.0, 2.0]
    assert list(end_seconds) == [1.0, 2.0, 3.0]


def test_part_snapshot_left_over_at_the_end_is_ignored():
    vibration = fake.make_vibration(20, 3.5, SAMPLES_PER_SECOND)
    snapshots, _, end_seconds = snapshot.make_snapshots(
        vibration, SAMPLES_PER_SECOND, 1.0
    )
    assert len(snapshots) == 3
    assert end_seconds[-1] == 3.0


def test_snapshots_are_cut_back_to_back_in_order():
    """Counting numbers 0 to 9 at 4 samples a second, cut every second."""
    counting = np.arange(10.0)
    snapshots, start_seconds, end_seconds = snapshot.cut_into_snapshots(
        counting, 4, 1.0
    )
    assert snapshots.tolist() == [[0, 1, 2, 3], [4, 5, 6, 7]]
    assert list(start_seconds) == [0.0, 1.0]
    assert list(end_seconds) == [1.0, 2.0]


def test_tallest_spike_is_still_at_the_known_speed():
    vibration = fake.make_vibration(20, 3, SAMPLES_PER_SECOND)
    snapshots, _, _ = snapshot.make_snapshots(vibration, SAMPLES_PER_SECOND, 1.0)
    for one_snapshot in snapshots:
        heights = get_wave_heights(one_snapshot)
        assert np.argmax(heights) == 20
        assert np.isclose(heights[20], 1.0, atol=0.02)


def test_wave_too_fast_for_the_new_rate_leaves_no_false_spike():
    """A 25,580 Hz wave would look like 20 Hz if samples were just dropped."""
    too_fast = fake.make_vibration(
        25_580, 2, SAMPLES_PER_SECOND, harmonic_heights=(1.0,), noise_height=0.0
    )
    snapshots, _, _ = snapshot.make_snapshots(too_fast, SAMPLES_PER_SECOND, 1.0)
    for one_snapshot in snapshots:
        heights = get_wave_heights(one_snapshot)
        assert np.max(heights) < 0.01
