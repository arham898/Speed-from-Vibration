"""Draw each step of method A. Run: uv run python -m scripts.plot_spectrum"""

import matplotlib.pyplot as plt
import numpy as np

from speed_demo import estimate, fake

snapshot = fake.make_vibration(20.4, 1.0, 25_600)
time_seconds = fake.make_time_axis(1.0, 25_600)
faded, hill = estimate.apply_window(snapshot)
frequencies, heights = estimate.get_spectrum(snapshot, 25_600)
speed, _ = estimate.estimate_speed_tallest_spike(snapshot, 25_600)
best = np.argmax(heights * (frequencies >= 5) * (frequencies <= 40))
curve = np.polyfit(frequencies[best - 1 : best + 2], heights[best - 1 : best + 2], 2)
curve_x = np.linspace(frequencies[best - 1], frequencies[best + 1], 50)
figure, (top, middle, bottom) = plt.subplots(3, figsize=(9, 11), layout="constrained")
top.plot(time_seconds, snapshot, color="lightgray")
top.plot(time_seconds, faded)
top.plot(time_seconds, hill, "k--")
top.set(title="1. Snapshot (grey), window (dashed), after (blue)", xlabel="seconds")
middle.plot(frequencies, heights, ".", markersize=3)
middle.axvspan(5, 40, alpha=0.15)
middle.set(title="2. Wave heights (shaded: search range)", xlabel="Hz", xlim=(0, 80))
bottom.plot(frequencies, heights, "o", label="spectrum dots")
bottom.plot(curve_x, np.polyval(curve, curve_x), label="curve through the top three")
bottom.axvline(speed, color="red", label=f"refined peak: {speed:.3f}")
bottom.set(title="3. Zoom on the tallest spike", xlabel="Hz", xlim=(19.4, 21.4))
bottom.legend()
figure.savefig("figures/spectrum_fake.png", dpi=120)
