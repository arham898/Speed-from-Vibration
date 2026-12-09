# Decisions

| Decision | Choice | Reason |
| --- | --- | --- |
| Data | Ottawa lab recordings | It records vibration and true speed together. |
| Sample rate | Reduce 200,000 to 25,600 samples a second (ratio 16/125) | Closer to a real wireless sensor. |
| Snapshot length | 1 second to start, compare 0.5 and 2 later | Assumption, to be tested. |
| Accuracy bands | Within 1%, 2%, 5% | The 1% target is my own reasoning, not a published requirement. |
| Big misses | Count half-speed and double-speed errors separately from the average | |
| Tuning | Choose settings on trials 1 and 2 of each condition, report results on trial 3 | |
| True speed units | Turns per second | Matches the FFT, where 1 turn per second is 1 Hz. |
| Finding pulses | A sample is high if it is above halfway between the lowest and highest voltage | The real encoder is not 0 and 1. Limitation: one freak voltage reading would move the halfway level. |
| True speed for a window | Turns made divided by time taken, from the first pulse start in the window to the last | One gap between pulses is only 8 to 14 samples, too coarse to trust alone. This gives the average speed when the speed is changing. |
| Window with fewer than two pulses | Return nan | There is no gap to time, and 0 would wrongly say the shaft had stopped. |
| How the sample rate is reduced | `scipy.signal.resample_poly` with the ratio 16/125: it smooths away waves faster than half the new rate, then drops samples | Just dropping samples would make a fast wave show up as a false slow one. For example 25,580 Hz would look like 20 Hz, the same as a real shaft speed. Limitation: waves close to 12,800 Hz are only partly removed. |
| Order of reducing and cutting | Reduce the whole recording first, then cut it into snapshots | The smoothing has no neighbours at the ends of what it is given and treats them as zero. This way only the first and last few samples of the recording are slightly off, not the ends of every snapshot. |
| Snapshot layout | Back to back, no overlap, no gaps. The end time of one snapshot is the start time of the next | Matches `truth.get_speed_in_window`, which includes the start and leaves out the end, so no pulse is counted twice. |
| Part snapshot at the end | Ignored | A short snapshot is not a fair comparison with full ones. Same rule as the windows in `truth.py`. |
| Machine learning | Not built unless the baseline's misses show a pattern a model could fix | |
