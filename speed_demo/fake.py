"""Make fake test signals where the true speed is known in advance."""

import numpy as np


def make_time_axis(duration_seconds, samples_per_second):
    """Return the time, in seconds, at which each sample was taken."""
    sample_count = round(duration_seconds * samples_per_second)
    sample_numbers = np.arange(sample_count)
    time_seconds = sample_numbers / samples_per_second
    return time_seconds


def make_vibration(
    turns_per_second,
    duration_seconds,
    samples_per_second,
    harmonic_heights=(1.0, 0.5, 0.25),
    noise_height=0.1,
    seed=0,
):
    """Return a fake vibration signal for a machine at a known speed.

    The signal is a sum of waves at 1x, 2x, 3x, ... the turning speed,
    plus random noise. harmonic_heights gives the strength of each wave,
    starting with 1x.
    """
    time_seconds = make_time_axis(duration_seconds, samples_per_second)
    vibration = np.zeros(len(time_seconds))
    multiple = 1
    for height in harmonic_heights:
        frequency = multiple * turns_per_second
        wave = height * np.sin(2 * np.pi * frequency * time_seconds)
        vibration = vibration + wave
        multiple = multiple + 1
    # A fixed seed gives the same noise on every run, so tests are repeatable.
    random_generator = np.random.default_rng(seed)
    noise = random_generator.normal(0.0, noise_height, len(time_seconds))
    return vibration + noise


def make_encoder_pulses(
    turns_per_second,
    duration_seconds,
    samples_per_second,
    pulses_per_turn=1024,
    low_level=0.0,
    high_level=1.0,
):
    """Return a fake encoder signal for a shaft at a known speed.

    The signal is a square wave: high_level for the first half of each
    pulse and low_level for the second half. The real encoder sits near
    0.04 volts when low and 4.2 volts when high.
    """
    time_seconds = make_time_axis(duration_seconds, samples_per_second)
    turns_so_far = turns_per_second * time_seconds
    pulses_so_far = turns_so_far * pulses_per_turn
    # The decimal part says how far through the current pulse we are.
    fraction_through_pulse = pulses_so_far % 1.0
    encoder = np.where(fraction_through_pulse < 0.5, high_level, low_level)
    return encoder
