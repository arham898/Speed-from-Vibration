# Results

Every number here comes from a table in `results/`, and the command that made the table is written beside it. All commands are run from the top folder of the repository.

## How to read the tables

- A snapshot is one short reading cut from a recording. Each method makes one guess per snapshot.
- "Within 1%" is the share of all scored snapshots whose guess is within 1% of the true speed. Big misses count against it.
- "Double", "triple" and "other" are counts of big misses: a guess near 2 times the truth, near 3 times, or wrong in some other way. No method guessed a half or a third on any run, so those columns are left out.
- "Average error" is the average size of the error of the close guesses only (within 10%).
- No snapshot was skipped and no true speed was outside the 5 to 40 search range on any run.

## The honest figure

The two checks in "B with spike checks" were designed after looking at plain B's misses on the tune trials (trials 1 and 2). The same tune trials were then used to see whether the checks worked. So the tune numbers for that method are flattering: the method was shaped to fit those recordings.

The report trials (trial 3 of each condition) were not looked at until the settings were frozen, and were run once. **The report table is the honest figure.**

## Tune, three snapshot lengths, first three methods

Commands, run on 9 December 2026, before the fourth method existed:

```
uv run python -m scripts.run_score tune 0.5
uv run python -m scripts.run_score tune 1
uv run python -m scripts.run_score tune 2
```

Tables: `results/summary_tune_0.5s.csv`, `results/summary_tune_1s.csv`, `results/summary_tune_2s.csv`. Running the 0.5 or 2 second command today would add a fourth row for "B with spike checks". That has not been done, so the fourth method has only ever been run at 1 second.

0.5 second snapshots (800 scored):

| Method | Within 1% | Within 2% | Within 5% | Double | Triple | Other | Average error |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A tallest spike | 64.5 | 75.9 | 76.3 | 178 | 1 | 11 | 0.51 |
| B tie step off | 73.8 | 75.1 | 75.1 | 68 | 2 | 129 | 0.35 |
| B tie step on | 71.5 | 72.9 | 72.9 | 86 | 2 | 129 | 0.36 |

1 second snapshots (400 scored):

| Method | Within 1% | Within 2% | Within 5% | Double | Triple | Other | Average error |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A tallest spike | 68.5 | 80.8 | 80.8 | 76 | 1 | 0 | 0.47 |
| B tie step off | 83.5 | 84.3 | 84.3 | 27 | 2 | 34 | 0.30 |
| B tie step on | 81.3 | 82.0 | 82.0 | 36 | 2 | 34 | 0.30 |

2 second snapshots (200 scored):

| Method | Within 1% | Within 2% | Within 5% | Double | Triple | Other | Average error |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A tallest spike | 67.0 | 78.0 | 82.0 | 34 | 0 | 2 | 0.62 |
| B tie step off | 68.5 | 80.5 | 86.5 | 15 | 0 | 12 | 0.70 |
| B tie step on | 68.5 | 80.0 | 86.0 | 16 | 0 | 12 | 0.69 |

What this shows:

- 1 second gives the most guesses within 1% for every method.
- 2 seconds has slightly more guesses within 5% for method B (86.5 against 84.3), but the close guesses are less exact: the average error is 0.70 against 0.30. The speed moves further during a longer snapshot.
- The tie step never helps. It is worse or equal at every length, and it adds double-speed misses.

## Tune, 1 second, all four methods

Command, run on 10 December 2026:

```
uv run python -m scripts.run_score tune 1
```

Table: `results/summary_tune_1s.csv` (400 scored). The first three rows are the same as in the 1 second table above.

| Method | Within 1% | Within 2% | Within 5% | Double | Triple | Other | Average error |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A tallest spike | 68.5 | 80.8 | 80.8 | 76 | 1 | 0 | 0.47 |
| B tie step off | 83.5 | 84.3 | 84.3 | 27 | 2 | 34 | 0.30 |
| B tie step on | 81.3 | 82.0 | 82.0 | 36 | 2 | 34 | 0.30 |
| B with spike checks | 93.3 | 96.0 | 96.8 | 5 | 2 | 3 | 0.40 |

## Report, 1 second, all four methods

Command, run once on 10 December 2026, after the settings were frozen:

```
uv run python -m scripts.run_score report 1
```

Table: `results/summary_report_1s.csv` (200 scored: 20 recordings, 10 snapshots each).

| Method | Within 1% | Within 2% | Within 5% | Double | Triple | Other | Average error |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A tallest spike | 70.5 | 79.5 | 79.5 | 39 | 0 | 2 | 0.46 |
| B tie step off | 84.0 | 85.0 | 85.0 | 14 | 0 | 16 | 0.30 |
| B tie step on | 81.5 | 82.5 | 82.5 | 19 | 0 | 16 | 0.30 |
| B with spike checks | 95.5 | 97.5 | 98.5 | 0 | 0 | 3 | 0.35 |

"B with spike checks" is within 1% on 191 of 200 snapshots and badly wrong on 3. The three misses, read from `results/snapshots_report_1s.csv`:

| File | Snapshot | True speed | Guess | Label |
| --- | --- | --- | --- | --- |
| H-D-3 | 5 to 6 s | 17.68 | 28.90 | other |
| C-B-3 | 9 to 10 s | 13.00 | 28.18 | other |
| C-D-3 | 6 to 7 s | 17.96 | 27.73 | other |

Plain B missed the same three snapshots, with nearly the same guesses. The checks did not turn any close guess of plain B into a miss on report.

The same command saves `results/confidence_report_1s.csv`. For "B with spike checks" all three misses are in the least confident quarter of the snapshots (94% of that quarter is within 5%, and 100% of the other three quarters).

Limits on reading this table: it is 200 snapshots from 20 recordings on one rig, and the 10 snapshots of one recording are not independent of each other.

## Why plain B misses: two causes

Plain B means "B tie step off". Its 63 misses on tune at 1 second were looked at one snapshot at a time. Commands, run on 9 December 2026 (they read the recordings, and have not been re-run since):

```
uv run python -m scripts.plot_real_spectrum C-C-1 1
uv run python -m scripts.plot_real_spectrum C-C-2 3
uv run python -m scripts.plot_real_spectrum H-B-2 9
uv run python -m scripts.plot_real_spectrum I-A-2 1
uv run python -m scripts.plot_real_spectrum I-B-1 8
uv run python -m scripts.plot_real_spectrum O-A-2 5
```

Charts: `figures/spectrum_<file>_<start>s.png`. The true speeds and guesses below are the rows for those snapshots in `results/snapshots_tune_1s.csv`.

**Cause 1, tall stranger.** A tall spike that is not a multiple of the shaft speed gives a high score to the candidate at a third of it, where the spectrum itself is empty.

| File | Snapshot | True speed | Plain B's guess | What the chart shows |
| --- | --- | --- | --- | --- |
| C-C-1 | 1 to 2 s | 17.06 | 29.04 | The tallest spike is near 87 Hz, which is 3 times 29. There is a clear spike at 17 and nothing at 29. |
| H-B-2 | 9 to 10 s | 12.34 | 22.27 | Tall spikes near 44.5 and 67 Hz, which are 2 and 3 times 22.27. There is a spike at 12.3 and nothing at 22. |

**Cause 2, loud echo.** The wave at 2 times the shaft speed is much taller than the wave at 1 times, so the candidate at double the true speed scores highest. The true 1x spike is still there, at half the guess.

| File | Snapshot | True speed | Plain B's guess | What the chart shows |
| --- | --- | --- | --- | --- |
| C-C-2 | 3 to 4 s | 19.81 | 40.00 | The spike at 40 is about 8 times as tall as the one at 20, and there is a tall one at 80. |
| I-A-2 | 1 to 2 s | 15.15 | 30.55 | Spikes of about the same height at 15 and 30, and tall ones near 61 and 92, which are 2 and 3 times the guess. |
| O-A-2 | 5 to 6 s | 19.34 | 38.72 | Labelled double. |

The sixth chart, I-B-1 at 8 to 9 s (true speed 11.57, plain B's guess 30.64), is one that the checks do not fix. See the remaining misses below.

Only these six snapshots were looked at as charts. The 27 misses labelled "double" fit cause 2 by their label. The 34 labelled "other" were not all checked one by one.

## Plain B's misses per bearing condition

Command:

```
uv run python -m scripts.list_misses
```

It reads `results/snapshots_tune_1s.csv` and prints the misses per file. The first letter of a file name is the bearing condition, and the per-file lines for "B tie step off" were added up by hand. Each condition has 80 snapshots on tune.

| Condition | Misses of 80 | Double | Triple | Other |
| --- | --- | --- | --- | --- |
| H, healthy | 1 | 0 | 0 | 1 |
| I, inner race damage | 16 | 7 | 2 | 7 |
| O, outer race damage | 8 | 5 | 0 | 3 |
| B, ball damage | 2 | 2 | 0 | 0 |
| C, combined damage | 36 | 13 | 0 | 23 |
| All | 63 | 27 | 2 | 34 |

More than half of plain B's misses are in the combined-damage recordings. The two worst files are C-C-2 (8 of 10 snapshots missed) and C-C-1 (7 of 10).

## What the two checks changed on tune

Same command and table as the section above, comparing the "B tie step off" lines with the "B with spike checks" lines.

| | Plain B | B with spike checks |
| --- | --- | --- |
| Misses of 400 | 63 | 10 |
| Double | 27 | 5 |
| Triple | 2 | 2 |
| Other | 34 | 3 |
| Files with a miss, of 40 | 21 | 9 |
| Misses in C-C-2 | 8 | 0 |
| Misses in C-C-1 | 7 | 1 |
| Misses in combined-damage files | 36 | 4 |

Comparing the two methods snapshot by snapshot in `results/snapshots_tune_1s.csv`: 53 of plain B's misses became close guesses, 5 stayed the same kind of miss, and 5 became a different kind of miss. No close guess of plain B became a miss.

The average error of the close guesses went up from 0.30 to 0.40. The 53 rescued snapshots now count as close, and they are less exact than the ones plain B already had right.

The two checks were only ever run together. Which check fixed which misses was not measured.

## The misses that remain on tune

The ten remaining misses of "B with spike checks", from the `scripts.list_misses` output (which file, which kind) and the matching rows of `results/snapshots_tune_1s.csv` (the speeds):

| File | Snapshot | True speed | Guess | Label | Plain B's guess |
| --- | --- | --- | --- | --- | --- |
| I-A-1 | 0 to 1 s | 13.22 | 40.00 | triple | 40.00 |
| I-B-1 | 8 to 9 s | 11.57 | 34.85 | triple | 30.64 |
| I-B-1 | 9 to 10 s | 10.35 | 20.68 | double | 30.70 |
| O-B-1 | 9 to 10 s | 10.68 | 20.70 | double | 19.89 |
| O-B-2 | 9 to 10 s | 10.66 | 20.89 | double | 29.29 |
| B-B-2 | 9 to 10 s | 10.51 | 20.93 | double | 20.93 |
| C-B-1 | 9 to 10 s | 11.84 | 24.72 | double | 28.02 |
| C-A-1 | 0 to 1 s | 13.72 | 25.48 | other | 25.48 |
| C-C-1 | 0 to 1 s | 15.57 | 40.00 | other | 27.91 |
| C-D-2 | 7 to 8 s | 18.66 | 28.80 | other | 28.48 |

What they have in common:

- Nine of the ten are in the first second or the last two seconds of a recording.
- Six of the ten have a true speed below 12 turns per second, the slow end of the recordings (the slowest true speed on tune is 10.35).
- All five doubles are in the last second of a pattern B recording, at a true speed between 10.3 and 11.9.

Why these happen has not been looked at. No spectrum chart was drawn for them, apart from I-B-1 at 8 to 9 s.

## Charts

Saved by the `run_score` commands above, with the same tag in the file name: `figures/guess_vs_truth_<tag>.png`, `figures/outcomes_<tag>.png`, `figures/confidence_<tag>.png` and `figures/error_vs_speed_change_<tag>.png`, for the tags `tune_0.5s`, `tune_1s`, `tune_2s` and `report_1s`.

The speed through one recording, drawn from the saved tables:

```
uv run python -m scripts.plot_recording tune C-C-2
uv run python -m scripts.plot_recording report C-C-3
```

Charts: `figures/speed_over_time_C-C-2_tune_1s.png` and `figures/speed_over_time_C-C-3_report_1s.png`. C-C-2 is plain B's worst recording on tune. C-C-3 was picked as the report recording with the same damage and speed pattern, not for how it looks.
