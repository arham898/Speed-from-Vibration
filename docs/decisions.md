# Decisions

| Decision | Choice | Reason |
| --- | --- | --- |
| Data | Ottawa lab recordings | It records vibration and true speed together. |
| Sample rate | Reduce 200,000 to 25,600 samples a second (ratio 16/125) | Closer to a real wireless sensor. |
| Snapshot length | 1 second to start, compare 0.5 and 2 later | Assumption, to be tested. |
| Accuracy bands | Within 1%, 2%, 5% | The 1% target is my own reasoning, not a published requirement. |
| Big misses | Count half-speed and double-speed errors separately from the average | |
| Tuning | Choose settings on trials 1 and 2 of each condition, report results on trial 3 | |
| Machine learning | Not built unless the baseline's misses show a pattern a model could fix | |
