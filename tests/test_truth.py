"""Tests for truth.py: a fake encoder must give back the speed it was made with."""

import numpy as np

from speed_demo import fake, truth

SAMPLES_PER_SECOND = 200_000


def test_pulse_starts_are_found_at_the_right_samples():
    encoder = np.array([0.04, 0.04, 4.3, 4.2, 4.4, 0.04, 0.04, 4.2, 4.3, 0.04])
    pulse_starts = truth.find_pulse_starts(encoder)
    assert list(pulse_starts) == [2, 7]


def test_known_speed_comes_back():
    encoder = fake.make_encoder_pulses(20, 2, SAMPLES_PER_SECOND)
    speed = truth.get_speed_in_window(encoder, 0, 2, SAMPLES_PER_SECOND)
    assert np.isclose(speed, 20, rtol=0.001)


def test_known_speed_comes_back_at_the_real_voltage_levels():
    """The real encoder is about 0.04 volts when low and 4.2 when high."""
    encoder = fake.make_encoder_pulses(
        20, 2, SAMPLES_PER_SECOND, low_level=0.04, high_level=4.2
    )
    speed = truth.get_speed_in_window(encoder, 0, 2, SAMPLES_PER_SECOND)
    assert np.isclose(speed, 20, rtol=0.001)


def test_each_window_gets_its_own_speed_when_the_speed_changes():
    """One second at 15 turns a second, then one second at 25."""
    slow_part = fake.make_encoder_pulses(15, 1, SAMPLES_PER_SECOND)
    fast_part = fake.make_encoder_pulses(25, 1, SAMPLES_PER_SECOND)
    encoder = np.concatenate([slow_part, fast_part])
    slow_speed = truth.get_speed_in_window(encoder, 0, 1, SAMPLES_PER_SECOND)
    fast_speed = truth.get_speed_in_window(encoder, 1, 2, SAMPLES_PER_SECOND)
    assert np.isclose(slow_speed, 15, rtol=0.001)
    assert np.isclose(fast_speed, 25, rtol=0.001)


def test_window_with_fewer_than_two_pulses_gives_nan():
    """8 pulses a turn at 1 turn a second: pulses are 0.125 seconds apart."""
    encoder = fake.make_encoder_pulses(1, 2, 10000, pulses_per_turn=8)
    speed = truth.get_speed_in_window(encoder, 0.13, 0.2, 10000, pulses_per_turn=8)
    assert np.isnan(speed)


def test_speed_for_each_window_gives_one_speed_per_window():
    encoder = fake.make_encoder_pulses(20, 3, SAMPLES_PER_SECOND)
    speeds = truth.get_speed_for_each_window(encoder, 1, SAMPLES_PER_SECOND)
    assert len(speeds) == 3
    assert np.allclose(speeds, 20, rtol=0.001)
