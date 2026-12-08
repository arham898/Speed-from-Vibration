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
| `snapshot.py` | planned | Cut a recording into short readings at 25,600 samples a second |
| `estimate.py` | planned | FFT, then guess the speed (method A: tallest spike; method B: harmonic family sum) plus a confidence figure |
| `score.py` | planned | Compare guess with truth, make the results table and charts |

## Known limits

- One test rig.
- One bearing type.
- The speed changes during each recording.
- `truth.py` finds encoder pulses using the level halfway between the lowest and highest voltage in the recording. One freak voltage reading would move that level and could hide pulses.

## Running it

Needs [uv](https://docs.astral.sh/uv/).

```
uv sync
uv run ruff check
uv run pytest
```

The data is not in this repository. See [data/README.md](data/README.md) for where to get it.

## More detail

- [docs/decisions.md](docs/decisions.md): choices made and why
- [docs/sources.md](docs/sources.md): dataset and paper references
- [docs/results.md](docs/results.md): results, each with the command that produced it

## Dataset credit and licence

Huang and Baddour, "Bearing vibration data collected under time-varying rotational speed conditions", University of Ottawa. Mendeley Data, DOI [10.17632/v43hmbwxpm.2](https://doi.org/10.17632/v43hmbwxpm.2), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Described in Data in Brief 21 (2018), DOI [10.1016/j.dib.2018.11.019](https://doi.org/10.1016/j.dib.2018.11.019).
