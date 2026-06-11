# Reproduction Report

This report is generated from saved out-of-fold predictions and derived model-result tables.
Raw EEG files are not included in this repository.

## Main Metrics

| analysis | n_files | n_pairs | decoded accuracy | AUC | pair accuracy |
|---|---:|---:|---:|---:|---:|
| source_set_primary | 377 | 175 | 0.7480 | 0.6395 | 0.7600 |
| source_set_no_single_auxiliary | 377 | 175 | 0.7241 | 0.6384 | 0.7371 |
| source_set_fast_base | 377 | 175 | 0.7188 | 0.6367 | 0.7257 |
| participant_key_audit | 377 | 175 | 0.6658 | 0.6071 | 0.6743 |
| leave_one_source_audit | 377 | 175 | 0.5862 | 0.5604 | 0.5886 |

## Label-Mapping Sensitivity

| analysis | n_files | n_pairs | decoded accuracy | AUC | pair accuracy |
|---|---:|---:|---:|---:|---:|
| all_source_set_predictions | 377 | 175 | 0.7480 | 0.6395 | 0.7600 |
| paired_source_sets_only | 350 | 175 | 0.7600 | 0.6410 | 0.7600 |
| exclude_service_perspective | 309 | 141 | 0.7961 | 0.6682 | 0.8156 |
| direct_task_language_remedy_sources_only | 190 | 95 | 0.8211 | 0.6683 | 0.8211 |
