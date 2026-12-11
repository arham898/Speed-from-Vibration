"""Guess the turning speed from one snapshot of vibration alone."""

import numpy as np

PADDING_FACTOR = 8
CANDIDATE_STEP = 0.05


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
    # Not higher than both neighbours means there is no top to fit.
    if middle < left or middle < right or left == middle == right:
        return positions[best_index]
    bend = left - 2 * middle + right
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


def get_harmonic_sums(frequencies, heights, candidate_speeds, harmonic_count):
    """Return one score per candidate speed: the heights at 1x, 2x, 3x, ... added up.

    A candidate falls between two spectrum dots most of the time, so each
    height is read off the straight line joining the dots either side.
    """
    sums = np.zeros(len(candidate_speeds))
    for multiple in range(1, harmonic_count + 1):
        heights_at_multiple = np.interp(
            multiple * candidate_speeds, frequencies, heights
        )
        sums = sums + heights_at_multiple
    return sums


def move_to_faster_tie(candidate_speeds, sums, best_index, tie_threshold):
    """Return the position of a candidate 2 or 3 times faster if it nearly ties.

    A candidate at half or a third of the true speed still reads the true
    1x spike, as its own 2x or 3x. With only a 1x wave all three score the
    same, so a near tie is settled in favour of the fastest.
    """
    chosen_index = best_index
    for multiple in (2, 3):
        faster_speed = multiple * candidate_speeds[best_index]
        # The slow candidate is only known to one step, so its multiple is
        # only known to that many steps. Take the best scorer that close.
        is_close = np.abs(candidate_speeds - faster_speed) <= multiple * CANDIDATE_STEP
        if not np.any(is_close):
            continue
        faster_index = np.argmax(np.where(is_close, sums, 0))
        if sums[faster_index] >= tie_threshold * sums[best_index]:
            chosen_index = faster_index
    return chosen_index


def score_candidates(
    snapshot, samples_per_second, lowest_speed, highest_speed, harmonic_count
):
    """Return the spectrum, the candidate speeds and the score of each candidate.

    The candidates run from lowest_speed to highest_speed in equal steps.
    Each score is the candidate's harmonic sum.
    """
    frequencies, heights = get_spectrum(snapshot, samples_per_second)
    # Half a step past the end, so that highest_speed itself is included.
    stop = highest_speed + CANDIDATE_STEP / 2
    candidate_speeds = np.arange(lowest_speed, stop, CANDIDATE_STEP)
    sums = get_harmonic_sums(frequencies, heights, candidate_speeds, harmonic_count)
    return frequencies, heights, candidate_speeds, sums


def estimate_speed_harmonic_sum(
    snapshot,
    samples_per_second,
    lowest_speed=5.0,
    highest_speed=40.0,
    harmonic_count=3,
    use_tie_step=False,
    tie_threshold=0.9,
):
    """Return a guess of the speed, in turns per second, and a confidence.

    Method B: every candidate speed is scored by adding the heights at
    1x, 2x, 3x, ... that speed, and the guess is the best scorer. With
    use_tie_step on, a near tie with a faster candidate goes to the faster.
    """
    _, _, candidate_speeds, sums = score_candidates(
        snapshot, samples_per_second, lowest_speed, highest_speed, harmonic_count
    )
    best_index = np.argmax(sums)
    if use_tie_step:
        best_index = move_to_faster_tie(
            candidate_speeds, sums, best_index, tie_threshold
        )
    speed = refine_peak(candidate_speeds, sums, best_index)
    confidence = get_confidence(sums)
    return speed, confidence


def find_real_spikes(
    frequencies, heights, speeds, lowest_speed, highest_speed, spike_factor
):
    """Return True for each speed where the spectrum has a real spike.

    A real spike is at least spike_factor times as tall as the typical
    (median) height between lowest_speed and highest_speed.
    """
    is_in_range = (frequencies >= lowest_speed) & (frequencies <= highest_speed)
    typical_height = np.median(heights[is_in_range])
    heights_at_speeds = np.interp(speeds, frequencies, heights)
    return heights_at_speeds >= spike_factor * typical_height


def pick_best_real_spike(sums, is_real_spike):
    """Return the position of the best scorer whose own 1x is a real spike.

    If no candidate has a real spike, the best scorer of all is returned,
    which is plain method B's answer.
    """
    if not np.any(is_real_spike):
        return np.argmax(sums)
    # Minus infinity can never be the highest, so those candidates are out.
    allowed_sums = np.where(is_real_spike, sums, -np.inf)
    return np.argmax(allowed_sums)


def move_to_half_speed(candidate_speeds, is_real_spike, best_index):
    """Return the position of the candidate at half the winner's speed, if real.

    The move is made only when half the speed is inside the search range
    and has a real spike. Otherwise the winner's position is returned.
    """
    half_speed = candidate_speeds[best_index] / 2
    # The first candidate is the lowest speed in the search range.
    if half_speed < candidate_speeds[0]:
        return best_index
    half_index = np.argmin(np.abs(candidate_speeds - half_speed))
    if is_real_spike[half_index]:
        return half_index
    return best_index


def estimate_speed_with_checks(
    snapshot,
    samples_per_second,
    lowest_speed=5.0,
    highest_speed=40.0,
    harmonic_count=3,
    spike_factor=5.0,
    use_spike_check=True,
    use_half_check=True,
):
    """Return a guess of the speed, in turns per second, and a confidence.

    Method B with two checks. Spike check: the winner must have a real
    spike at its own 1x. Half check: if half the winner's speed also has
    a real spike, the guess moves there, once.
    """
    frequencies, heights, candidate_speeds, sums = score_candidates(
        snapshot, samples_per_second, lowest_speed, highest_speed, harmonic_count
    )
    is_real_spike = find_real_spikes(
        frequencies, heights, candidate_speeds, lowest_speed, highest_speed, spike_factor
    )
    best_index = np.argmax(sums)
    if use_spike_check:
        best_index = pick_best_real_spike(sums, is_real_spike)
    if use_half_check:
        best_index = move_to_half_speed(candidate_speeds, is_real_spike, best_index)
    speed = refine_peak(candidate_speeds, sums, best_index)
    confidence = get_confidence(sums)
    return speed, confidence
