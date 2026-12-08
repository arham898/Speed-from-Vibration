"""Read one recording file into a vibration array and an encoder array."""

import scipy.io

# How fast the test rig took its readings. This is not stored in the files.
SAMPLES_PER_SECOND = 200_000


def load_recording(file_path):
    """Return the vibration and encoder arrays from one recording file.

    Each array is a plain list of numbers, one per sample. Vibration is
    the accelerometer reading and encoder is the pulse signal in volts.
    """
    contents = scipy.io.loadmat(file_path)
    vibration = contents["Channel_1"].ravel()
    encoder = contents["Channel_2"].ravel()
    return vibration, encoder


def get_duration_seconds(signal, samples_per_second=SAMPLES_PER_SECOND):
    """Return how many seconds a signal lasts."""
    return len(signal) / samples_per_second
