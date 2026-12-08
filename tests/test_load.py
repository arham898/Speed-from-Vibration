"""Tests for load.py: write a small fake recording file, then read it back."""

import numpy as np
import scipy.io

from speed_demo import fake, load


def write_fake_recording(file_path, vibration, encoder):
    """Save two signals in the same layout as the real recording files."""
    # The real files hold each channel as a table one column wide.
    contents = {
        "Channel_1": vibration.reshape(-1, 1),
        "Channel_2": encoder.reshape(-1, 1),
    }
    scipy.io.savemat(file_path, contents)


def test_load_gives_back_the_signals_that_were_saved(tmp_path):
    vibration = fake.make_vibration(25, 0.1, 10000)
    encoder = fake.make_encoder_pulses(25, 0.1, 10000, pulses_per_turn=8)
    file_path = tmp_path / "fake_recording.mat"
    write_fake_recording(file_path, vibration, encoder)

    loaded_vibration, loaded_encoder = load.load_recording(file_path)

    assert np.array_equal(loaded_vibration, vibration)
    assert np.array_equal(loaded_encoder, encoder)


def test_load_gives_plain_rows_of_numbers(tmp_path):
    """Each channel must come back as one row, not a table one column wide."""
    vibration = fake.make_vibration(25, 0.1, 10000)
    encoder = fake.make_encoder_pulses(25, 0.1, 10000, pulses_per_turn=8)
    file_path = tmp_path / "fake_recording.mat"
    write_fake_recording(file_path, vibration, encoder)

    loaded_vibration, loaded_encoder = load.load_recording(file_path)

    assert loaded_vibration.shape == (1000,)
    assert loaded_encoder.shape == (1000,)


def test_duration_is_sample_count_divided_by_sample_rate():
    signal = np.zeros(2_000_000)
    assert load.get_duration_seconds(signal) == 10
    assert load.get_duration_seconds(signal, samples_per_second=100_000) == 20
