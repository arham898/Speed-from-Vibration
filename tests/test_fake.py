"""Tests for fake.py: each fake signal must contain the speed it was given."""

import numpy as np

from speed_demo import fake


def find_strongest_frequency(signal, samples_per_second):
    """Return the frequency with the tallest spike in the signal."""
    heights = np.abs(np.fft.rfft(signal))
    frequencies = np.fft.rfftfreq(len(signal), 1 / samples_per_second)
    return frequencies[np.argmax(heights)]


def test_time_axis_has_right_length_and_spacing():
    time_seconds = fake.make_time_axis(2, 1000)
    assert len(time_seconds) == 2000
    assert time_seconds[0] == 0
    assert time_seconds[1] == 0.001


def test_vibration_is_strongest_at_the_turning_speed():
    vibration = fake.make_vibration(25, 1, 25600)
    assert find_strongest_frequency(vibration, 25600) == 25


def test_vibration_can_be_strongest_at_double_the_speed():
    """The tallest spike is not always the turning speed.

    The estimator must cope with this later.
    """
    vibration = fake.make_vibration(25, 1, 25600, harmonic_heights=(0.5, 1.0))
    assert find_strongest_frequency(vibration, 25600) == 50


def test_vibration_is_the_same_on_every_run():
    first = fake.make_vibration(25, 1, 25600)
    second = fake.make_vibration(25, 1, 25600)
    assert np.array_equal(first, second)


def test_encoder_gives_the_right_number_of_pulses():
    """10 turns a second x 8 pulses a turn x 1 second = 80 pulses."""
    encoder = fake.make_encoder_pulses(10, 1, 10000, pulses_per_turn=8)
    jumps_from_low_to_high = np.sum(np.diff(encoder) == 1)
    # The first pulse is already high at the start, so it has no jump.
    assert jumps_from_low_to_high == 79


def test_encoder_is_only_ever_low_or_high():
    encoder = fake.make_encoder_pulses(10, 1, 10000, pulses_per_turn=8)
    assert set(np.unique(encoder)) == {0.0, 1.0}


def test_encoder_can_use_the_real_voltage_levels():
    """The real encoder is about 0.04 volts when low and 4.2 when high."""
    encoder = fake.make_encoder_pulses(
        10, 1, 10000, pulses_per_turn=8, low_level=0.04, high_level=4.2
    )
    assert set(np.unique(encoder)) == {0.04, 4.2}
    halfway = (0.04 + 4.2) / 2
    is_high = encoder > halfway
    jumps_from_low_to_high = np.sum(~is_high[:-1] & is_high[1:])
    assert jumps_from_low_to_high == 79
