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
| Search range | Guesses are only looked for between 5 and 40 turns per second | Below about 5 a spike in a 0.5 second snapshot blurs into the 0 Hz end of the spectrum. 40 is a wide margin above the 9.8 to 29 in the dataset paper. Kept wide so half-speed and double-speed mistakes show up and can be counted. Limitation: a true speed outside the range is always guessed wrong, and the confidence can still be high. |
| Window | Hann: each snapshot is faded to nothing at both ends before the FFT | A snapshot rarely holds a whole number of turns, and the cut ends would spread false height across the spectrum. Cost: each spike is about twice as wide. |
| Finer than one spectrum line | Pad the snapshot with zeros to 8 times its length, then fit a curve through the top three dots | The 1% target at 20 turns per second is 0.2 Hz, finer than the 1 Hz lines of a 1 second snapshot. Tested to within 0.1 Hz on steady fakes at 0.5, 1 and 2 seconds. Limitation: nothing is promised on real data, where the speed moves during a snapshot and smears the spike. |
| Method A | The guess is the tallest spike in the search range | Simplest possible baseline. Limitation: it cannot tell which multiple a spike is. If the 2x wave is taller than the 1x wave and inside the range, it guesses double. |
| Confidence | 1 minus the typical (median) score in the search range divided by the best score | Worked out from the vibration alone. Limitations: it means "there is a clear spike", not "it is the right multiple", so a double-speed guess can have high confidence. It also stays well above 0 even on a fake buried in noise, so only the ordering matters. |
| Method B | Score every candidate speed from 5 to 40, in steps of 0.05, by adding the spectrum heights at 1x, 2x and 3x that speed. The guess is the best scorer | Only the true speed collects the whole family of spikes, so a tall 2x wave no longer wins by itself. Limitations: it guesses double when the even multiples outweigh the odd ones (for example 0.2 at 1x, 1.0 at 2x, 0.5 at 4x), and half when something real sits between the multiples (for example a wave at 1.5x). |
| Method B with only a 1x wave | Known weakness, left in by default | Candidates at half and a third of the true speed read the same 1x spike as their own 2x or 3x, so all three nearly tie. On fakes the slower ones usually win, because their other readings land closer to the spike and pick up a little of its spread. |
| Tie step | An argument of method B, off by default: if a candidate 2 or 3 times faster than the winner scores at least 0.9 of the winner's score, the guess moves to it | Fixes the 1x-only case on fakes. Limitation: a weak 1x wave (0.1 against 1.0 at 2x) is pushed to double when the step is on. `score.py` will count half-speed and double-speed misses both ways on trials 1 and 2 before a choice is made. |
| Settings not tuned on real data | Search range 5 to 40, Hann window, padding factor 8, candidate step 0.05, harmonic count 3, tie threshold 0.9 | Chosen by reasoning and tested on fakes only. To be revisited in the baseline-results branch. |
| Machine learning | Not built unless the baseline's misses show a pattern a model could fix | |
