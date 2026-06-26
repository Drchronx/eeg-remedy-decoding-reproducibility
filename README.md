# EEG Remedy Decoding Reproducibility Package

## Description

This repository contains the code and derived result files needed to reproduce the statistical summaries reported in the manuscript "Heterogeneous multi-source EEG benchmarks for affective versus cognitive remediation: Pairwise decoding, probabilistic fusion, and rigorous group evaluation."

The package is designed for manuscript review. It reproduces metrics from saved out-of-fold predictions and derived model-result tables. It does not include identifiable human-participant EEG recordings.

## Dataset Information

The curated dataset contains de-identified, machine-readable derived files:

- condition-level label-remapping rules;
- saved out-of-fold prediction files for source-set decoding, participant-key audit, and leave-one-source audit;
- fold-level summaries and statistical result tables;
- EEGNet explanation outputs, including time-window occlusion, channel-region occlusion, frequency-band ablation, and saliency summaries.

Labels use the following coding:

- `affective_remediation`: recovery conditions dominated by affective relief, social presence, anthropomorphic cues, humor, or relationship repair;
- `cognitive_remediation`: recovery conditions dominated by functional explanation, causal attribution, problem framing, or rational evaluation.

Raw EEG recordings are not included in this code package. If a separate raw EEG repository DOI is supplied in the PeerJ submission system, it should be used only for restricted/raw-data access. The present package is the curated analysis dataset for checking reported statistics.

## Code Information

The main entry point is:

```bash
python code/reproduce_results.py
```

The script recomputes:

- primary source-set paired decoding metrics;
- ablation without single-label auxiliary files;
- fast source-set rerun metrics;
- participant-key audit metrics;
- leave-one-source audit metrics;
- label-mapping sensitivity metrics.

It also copies reference tables and figures into the `outputs/` directory for review.

## Requirements

Python 3.10 or later is recommended. The script uses only the Python standard library for metric recomputation.

No GPU is required for this reproduction package because the neural-network predictions have already been exported.

## Usage Instructions

From the repository root:

```bash
python code/reproduce_results.py
```

Expected output files:

```text
outputs/main_metrics.csv
outputs/label_mapping_sensitivity.csv
outputs/reproduction_report.md
outputs/environment.json
outputs/tables/
outputs/figures/
```

The expected primary source-set result is approximately:

- decoded file accuracy: 0.7480;
- file AUC: 0.6395;
- pair accuracy: 0.7600.

Small differences should not occur because the script uses saved predictions and deterministic metric calculations.

## Methodology

The workflow uses source sets as the primary paired unit. Each paired source set contains affective-remediation and cognitive-remediation files from the same source context when such a pair is available. Single-label source sets are retained only as file-level auxiliary information where applicable.

The reproduced analyses use saved out-of-fold predictions. The script does not retrain EEGNet or other neural networks. This separation allows reviewers to verify the reported metrics without needing access to raw EEG recordings or a GPU training environment.

## Citation

If this package is used, cite the associated PeerJ Computer Science manuscript after publication.

## License

This review package is provided for peer-review verification of the associated manuscript. Reuse beyond review should follow the license or data-use terms specified in the final repository record and journal submission.
