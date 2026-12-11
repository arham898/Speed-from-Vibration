"""Draw the five score charts from fakes. Run: uv run python -m scripts.score_fake

These charts show that the scoring and the charts work. They say nothing
about how good the methods are on real recordings.
"""

import numpy as np

from speed_demo import charts, fake, results, score

SAMPLES_PER_SECOND = 200_000
DURATION_SECONDS = 4.0
PULSES_PER_TURN = 1024


def make_fake_recording(start_speed, end_speed, harmonic_heights, noise_height, seed):
    """Return vibration and encoder for a speed that moves steadily between two values.

    fake.py only makes a steady speed. Here the speed at every sample is
    added up to give the turns made so far, and the waves follow that.
    """
    time_seconds = fake.make_time_axis(DURATION_SECONDS, SAMPLES_PER_SECOND)
    speeds = np.linspace(start_speed, end_speed, len(time_seconds))
    turns_so_far = np.cumsum(speeds) / SAMPLES_PER_SECOND
    vibration = np.zeros(len(time_seconds))
    multiple = 1
    for height in harmonic_heights:
        vibration = vibration + height * np.sin(2 * np.pi * multiple * turns_so_far)
        multiple = multiple + 1
    noise = np.random.default_rng(seed).normal(0.0, noise_height, len(time_seconds))
    fraction_through_pulse = (turns_so_far * PULSES_PER_TURN) % 1.0
    encoder = np.where(fraction_through_pulse < 0.5, 1.0, 0.0)
    return vibration + noise, encoder


def add_fake(
    rows,
    name,
    start_speed,
    end_speed,
    harmonic_heights=(1.0, 0.5, 0.25),
    noise_height=0.1,
):
    """Score one fake recording and add its rows to the table, under its name."""
    vibration, encoder = make_fake_recording(
        start_speed, end_speed, harmonic_heights, noise_height, seed=len(rows)
    )
    for recording_row in score.score_recording(vibration, encoder, SAMPLES_PER_SECOND):
        row = {"file": name, "trial": 0}
        row.update(recording_row)
        rows.append(row)


rows = []
for speed in (12.0, 17.0, 23.0, 28.0):
    add_fake(rows, f"steady {speed:g}", speed, speed)
for speed in (15.0, 24.0):
    add_fake(rows, f"only 1x {speed:g}", speed, speed, harmonic_heights=(1.0,))
add_fake(rows, "tall 2x 14", 14.0, 14.0, harmonic_heights=(0.3, 1.0, 0.2))
add_fake(rows, "weak 1x 13", 13.0, 13.0, harmonic_heights=(0.1, 1.0))
for noise_height in (20.0, 40.0, 80.0, 120.0):
    add_fake(rows, f"noise {noise_height:g}", 20.0, 20.0, noise_height=noise_height)
add_fake(rows, "rise 16 to 20", 16.0, 20.0)
add_fake(rows, "rise 14 to 22", 14.0, 22.0)
add_fake(rows, "rise 10 to 26", 10.0, 26.0)
add_fake(rows, "fall 27 to 15", 27.0, 15.0)
add_fake(rows, "noisy rise 15 to 21", 15.0, 21.0, noise_height=80.0)
add_fake(rows, "only 1x rise 12 to 20", 12.0, 20.0, harmonic_heights=(1.0,))

charts.save_charts(rows, "figures", "fake")
charts.plot_speed_over_time(
    rows,
    "only 1x rise 12 to 20",
    "only 1x rise 12 to 20 (fake)",
    "figures/speed_over_time_fake.png",
)
print(results.format_summary(results.summarise_rows(rows)))
