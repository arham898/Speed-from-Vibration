"""Cut one recording's vibration into short readings at a lower sample rate."""

import math

import numpy as np
from scipy import signal

SNAPSHOT_SAMPLES_PER_SECOND = 25_600


def reduce_sample_rate(vibration, samples_per_second, new_samples_per_second):
    """Return the vibration at a lower sample rate.

    Waves too fast for the new rate are smoothed away before samples are
    dropped, so they cannot show up as false slow waves.
    """
    # 200,000 down to 25,600 is 16/125: the smallest whole-number ratio.
    shared_divisor = math.gcd(samples_per_second, new_samples_per_second)
    multiply_by = new_samples_per_second // shared_divisor
    divide_by = samples_per_second // shared_divisor
    return signal.resample_poly(vibration, multiply_by, divide_by)


def cut_into_snapshots(vibration, samples_per_second, snapshot_seconds):
    """Return back-to-back snapshots with their start and end times.

    snapshots has one row per snapshot. The times are in seconds from the
    start of the signal. A part snapshot left over at the end is ignored.
    """
    samples_per_snapshot = round(snapshot_seconds * samples_per_second)
    snapshot_count = len(vibration) // samples_per_snapshot
    samples_used = snapshot_count * samples_per_snapshot
    snapshots = vibration[:samples_used].reshape(snapshot_count, samples_per_snapshot)
    start_samples = np.arange(snapshot_count) * samples_per_snapshot
    end_samples = start_samples + samples_per_snapshot
    start_seconds = start_samples / samples_per_second
    end_seconds = end_samples / samples_per_second
    return snapshots, start_seconds, end_seconds


def make_snapshots(
    vibration,
    samples_per_second,
    snapshot_seconds=1.0,
    new_samples_per_second=SNAPSHOT_SAMPLES_PER_SECOND,
):
    """Return snapshots of a recording at the lower sample rate.

    Returns the snapshots, their start times and their end times.
    """
    # Reduce the whole recording first, so only its two ends lack neighbours
    # for the smoothing, not the two ends of every snapshot.
    reduced = reduce_sample_rate(vibration, samples_per_second, new_samples_per_second)
    return cut_into_snapshots(reduced, new_samples_per_second, snapshot_seconds)
