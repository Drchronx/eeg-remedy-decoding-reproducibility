# EEG Remedy Decoding Reproducibility Package

This repository contains the code and derived model-result files needed to reproduce the reported decoding metrics from saved out-of-fold predictions.

Raw EEG files are not included.

## Structure

```text
code/
  reproduce_results.py
model_results/
  predictions/
  summaries/
  tables/
  figures/
outputs/
```

## Run

```bash
python code/reproduce_results.py
```

The script writes regenerated outputs to:

```text
outputs/
```

Main generated files:

```text
outputs/main_metrics.csv
outputs/label_mapping_sensitivity.csv
outputs/reproduction_report.md
outputs/environment.json
outputs/tables/
outputs/figures/
```

## Reproduced Analyses

- Primary source-set paired decoding
- No-single-label auxiliary ablation
- Fast source-set rerun
- Participant-key audit
- Leave-one-source audit
- Label-mapping sensitivity analysis
- EEGNet explanation tables and figures from derived outputs

## Notes

The script recomputes metrics from saved predictions. It does not retrain neural networks from raw EEG files.
