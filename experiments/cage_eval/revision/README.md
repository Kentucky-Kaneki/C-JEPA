# Cyber-JEPA revision results

The [episode records](paired/cage4_episodes.csv) contain 720 closed-loop episodes, with eight defensive policies evaluated on the same 30 seeds within each of three attacker families. The [paired summary](paired/cage4_summary.json) includes per-family and pooled estimates, training cohort counts, and development thresholds. The [calibration report](cage4_calibration.json) records results for the three disjoint nominal splits.

## Recompute the paired estimates

Run from the repository root with the project and simulator dependencies installed. The driver imports CAGE Challenge 4 from `external/cage-challenge-4`. The evaluated simulator revision was [8c3c50c](https://github.com/cage-challenge/cage-challenge-4/tree/8c3c50ca54b176c2de199847944e8dcc035497e3).

```sh
python scripts/run_cage4_revision.py --summarize-only --output experiments/cage_eval/revision/paired
```

This reads the released CSV and refreshes the closed-loop estimates in the summary. For a full simulation run, the two encoder checkpoints and the original zone calibration are in `cyber_jepa_checkpoints_binaries.zip` at the repository root. Extract that archive at the root to restore their expected paths. The paired results directory includes the revised calibration used in the benchmark.

## LANL telemetry

The [telemetry report](lanl_telemetry_summary.json) gives the processed prefix and label-file SHA-256 digests, chronological splits, candidate counts, average precision, and daily hits at both alert budgets. The authentication events and Red Team labels come from the [LANL enterprise dataset](https://csr.lanl.gov/data/cyber1/). The evaluation driver accepts the two local input paths via `--auth` and `--red` and a JSON output path via `--output`.
