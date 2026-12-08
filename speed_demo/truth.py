"""Turn the encoder pulses from one recording into the true speed."""

import numpy as np


def find_pulse_starts(encoder):
    """Return the sample numbers where the encoder goes from low to high.

    A sample is high if it is above the level halfway between the lowest
    and highest value in the signal.
    """
    halfway = (np.min(encoder) + np.max(encoder)) / 2
    is_high = encoder > halfway
    was_low_then_high = ~is_high[:-1] & is_high[1:]
    # The comparison starts at the second sample, so shift the answer by 1.
    pulse_starts = np.flatnonzero(was_low_then_high) + 1
    return pulse_starts


def get_speed_in_window(
    encoder,
    start_seconds,
    end_seconds,
    samples_per_second,
    pulses_per_turn=1024,
):
    """Return the average speed, in turns per second, in one time window.

    The speed is turns made divided by time taken, measured from the
    first pulse start in the window to the last. Returns nan if the
    window has fewer than two pulse starts, because there is no gap to time.
    """
    pulse_starts = find_pulse_starts(encoder)
    start_sample = start_seconds * samples_per_second
    end_sample = end_seconds * samples_per_second
    is_in_window = (pulse_starts >= start_sample) & (pulse_starts < end_sample)
    starts_in_window = pulse_starts[is_in_window]
    if len(starts_in_window) < 2:
        return np.nan
    gap_count = len(starts_in_window) - 1
    turns_made = gap_count / pulses_per_turn
    samples_taken = starts_in_window[-1] - starts_in_window[0]
    seconds_taken = samples_taken / samples_per_second
    return turns_made / seconds_taken


def get_speed_for_each_window(
    encoder,
    window_seconds,
    samples_per_second,
    pulses_per_turn=1024,
):
    """Return the average speed in each back-to-back window of the signal.

    A part window left over at the end of the signal is ignored.
    """
    duration_seconds = len(encoder) / samples_per_second
    window_count = int(duration_seconds // window_seconds)
    speeds = np.zeros(window_count)
    for window_number in range(window_count):
        start_seconds = window_number * window_seconds
        end_seconds = start_seconds + window_seconds
        speeds[window_number] = get_speed_in_window(
            encoder, start_seconds, end_seconds, samples_per_second, pulses_per_turn
        )
    return speeds
