"""Guess the turning speed from one snapshot of vibration alone."""

import numpy as np

PADDING_FACTOR = 8


def apply_window(snapshot):
    """Return the snapshot faded to nothing at both ends (a Hann window).

    Also returns the hill shape it was multiplied by: 0 at the ends and
    1 in the middle.
    """
    hill = np.hanning(len(snapshot))
    # A constant offset would show up as a huge spike at 0 Hz.
    centred = snapshot - np.mean(snapshot)
    return centred * hill, hill


def get_spectrum(snapshot, samples_per_second):
    """Return the frequencies, in Hz, and the height of the wave at each one.

    A steady wave of height 1.0 shows up as a spike about 1.0 tall.
    """
    faded, hill = apply_window(snapshot)
    # Zeros on the end add no information. They only put the dots closer.
    padded_length = PADDING_FACTOR * len(snapshot)
    raw_heights = np.abs(np.fft.rfft(faded, padded_length))
    heights = raw_heights / (np.sum(hill) / 2)
    frequencies = np.fft.rfftfreq(padded_length, 1 / samples_per_second)
    return frequencies, heights


def refine_peak(positions, scores, best_index):
    """Return where the top of the spike is, which can be between two dots.

    Fits a curve (a parabola) through the best dot and its two neighbours
    and returns the position of the top of that curve.
    """
    if best_index == 0 or best_index == len(scores) - 1:
        return positions[best_index]
    left = scores[best_index - 1]
    middle = scores[best_index]
    right = scores[best_index + 1]
    bend = left - 2 * middle + right
    if bend == 0:
        return positions[best_index]
    steps_to_top = 0.5 * (left - right) / bend
    step_size = positions[1] - positions[0]
    return positions[best_index] + steps_to_top * step_size


def get_confidence(scores):
    """Return how far the best score stands above the typical one, 0 to 1.

    Near 1 means one clear spike. It does not mean the spike is at the
    turning speed and not at a multiple of it.
    """
    best_score = np.max(scores)
    if best_score == 0:
        return 0.0
    typical_score = np.median(scores)
    return 1 - typical_score / best_score


def estimate_speed_tallest_spike(
    snapshot,
    samples_per_second,
    lowest_speed=5.0,
    highest_speed=40.0,
):
    """Return a guess of the speed, in turns per second, and a confidence.

    Method A: the guess is the frequency of the tallest spike between
    lowest_speed and highest_speed.
    """
    frequencies, heights = get_spectrum(snapshot, samples_per_second)
    is_in_range = (frequencies >= lowest_speed) & (frequencies <= highest_speed)
    candidate_speeds = frequencies[is_in_range]
    candidate_heights = heights[is_in_range]
    best_index = np.argmax(candidate_heights)
    speed = refine_peak(candidate_speeds, candidate_heights, best_index)
    confidence = get_confidence(candidate_heights)
    return speed, confidence
