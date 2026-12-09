# data

The recordings are **not committed** to this repository. This folder is git-ignored (apart from this file).

## Where the files come from

Huang and Baddour, "Bearing vibration data collected under time-varying rotational speed conditions", University of Ottawa.

- Download: Mendeley Data, DOI [10.17632/v43hmbwxpm.2](https://doi.org/10.17632/v43hmbwxpm.2)
- Licence: CC BY 4.0

Download the files from the link above and put them in this folder.

## What the files look like

Checked by opening the files, not taken from the dataset description.

- 60 MATLAB `.mat` files in five folders, one folder per bearing condition, 12 files each.
- File names are condition, speed pattern, trial. For example `H-A-1.mat` is healthy, pattern A, trial 1.
- Every file holds two variables, `Channel_1` (vibration) and `Channel_2` (encoder).
- Each is 2,000,000 rows by 1 column: 200,000 samples a second for 10 seconds. The sample rate is not stored in the file.

## What the encoder channel looks like

Seen in `H-A-1.mat`.

- A square wave in volts: about 0.04 when low and about 4.2 to 4.4 when high, not 0 and 1.
- The high level wobbles, and a few samples are caught part-way through a jump.
- Only about 8 to 14 samples from one rising edge to the next.
- The speed rises during the recording, from about 15 to about 24 turns per second.

Seen across all 60 files while checking `truth.py`.

- The lowest reading is just below 0 volts and the highest is about 4.4 to 4.5. No freak readings.
- Between 6 and 20 samples from one rising edge to the next, so no pulses are missed or counted twice.
