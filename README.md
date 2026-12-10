# Speed from Vibration

## What this project asks

Can you tell how fast a rotating machine is running from its vibration recording alone? This project makes a guess from the vibration, then measures how far that guess is from the true speed.

This is a learning project. It uses public lab data from one test rig, and nothing here has been tried on real machines.

## Modules

They are built one at a time, in this order.

| Module | Status | What it does |
| --- | --- | --- |
| `fake.py` | done | Make test signals with a known speed |
| `load.py` | done | Read one recording into vibration and encoder arrays |
| `truth.py` | done | Turn encoder pulses into the true speed |
| `snapshot.py` | done | Cut a recording into short readings at 25,600 samples a second |
| `estimate.py` | done | FFT, then guess the speed (method A: tallest spike; method B: harmonic family sum; B with spike checks) plus a confidence figure |
| `score.py` | done | Mark each guess against the true speed: percent error, kind of miss, confidence groups |
| `results.py` | done | Tables, choosing files by trial, and the runner. Works from rows `score.py` has marked |
| `charts.py` | done | The five charts. Works from rows `score.py` has marked |

## Results

The settings were chosen on trials 1 and 2 of each condition ("tune") and then frozen: method "B with spike checks", both checks on, 1 second snapshots. Trial 3 ("report") was run once, after the freeze. This is the report table: 200 one-second snapshots from 20 recordings.

| Method | Within 1% | Within 2% | Within 5% | Big misses |
| --- | --- | --- | --- | --- |
| A tallest spike | 70.5% | 79.5% | 79.5% | 41 |
| B tie step off | 84.0% | 85.0% | 85.0% | 30 |
| B tie step on | 81.5% | 82.5% | 82.5% | 35 |
| B with spike checks | 95.5% | 97.5% | 98.5% | 3 |

Command: `uv run python -m scripts.run_score report 1`. Table: `results/summary_report_1s.csv`.

The percentages are shares of all 200 snapshots. A big miss is a guess more than 10% from the true speed, most often double it.

The two checks were designed after looking at the misses on the tune trials, so the tune numbers for that method are flattering. The report table above is the honest figure. The full tables, the causes of the misses and the misses that remain are in [docs/results.md](docs/results.md).

## Known limits

- One test rig.
- One bearing type.
- Lab data. Nothing here has been tried on a real machine.
- The speed changes during each recording, so it also moves within each snapshot.
- The spike factor of 5 was never tuned. No other value has been tried.
- The report table is 200 snapshots from only 20 recordings, and snapshots from one recording are not independent.
- `truth.py` finds encoder pulses using the level halfway between the lowest and highest voltage in the recording. One freak voltage reading would move that level and could hide pulses.

## Running it

Needs [uv](https://docs.astral.sh/uv/).

```
uv sync
uv run ruff check
uv run pytest
```

To score the real recordings (trials 1 and 2 with `tune`, trial 3 with `report`; the snapshot length of 0.5, 1 or 2 seconds is optional):

```
uv run python -m scripts.run_score tune
uv run python -m scripts.run_score report 0.5
uv run python -m scripts.plot_recording tune H-A-1
```

Tables are saved in `results/` and charts in `figures/`, and both are committed. `uv run python -m scripts.score_fake` draws the same charts from fakes.

The data is not in this repository. See [data/README.md](data/README.md) for where to get it.

## More detail

- [docs/decisions.md](docs/decisions.md): choices made and why
- [docs/sources.md](docs/sources.md): dataset and paper references
- [docs/results.md](docs/results.md): results, each with the command that produced it

## Dataset credit and licence

Huang and Baddour, "Bearing vibration data collected under time-varying rotational speed conditions", University of Ottawa. Mendeley Data, DOI [10.17632/v43hmbwxpm.2](https://doi.org/10.17632/v43hmbwxpm.2), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Described in Data in Brief 21 (2018), DOI [10.1016/j.dib.2018.11.019](https://doi.org/10.1016/j.dib.2018.11.019).
