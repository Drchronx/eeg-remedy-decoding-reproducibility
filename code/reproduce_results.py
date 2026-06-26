from __future__ import annotations

import csv
import json
import platform
import shutil
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PRED_DIR = ROOT / "model_results" / "predictions"
TABLE_DIR = ROOT / "model_results" / "tables"
FIGURE_DIR = ROOT / "model_results" / "figures"
OUT_DIR = ROOT / "outputs"


PREDICTION_FILES = {
    "source_set_primary": PRED_DIR / "source_set_primary_file_predictions.csv",
    "source_set_no_single_auxiliary": PRED_DIR / "source_set_no_single_auxiliary_file_predictions.csv",
    "source_set_fast_base": PRED_DIR / "source_set_fast_base_file_predictions.csv",
    "participant_key_audit": PRED_DIR / "participant_key_file_predictions.csv",
    "leave_one_source_audit": PRED_DIR / "leave_one_source_file_predictions.csv",
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def to_int(value: str) -> int:
    return int(float(value))


def to_float(value: str) -> float:
    return float(value)


def auc_score(rows: list[dict[str, str]]) -> float:
    valid = [r for r in rows if r.get("prob_cognitive", "") != ""]
    sorted_rows = sorted(valid, key=lambda r: to_float(r["prob_cognitive"]))
    rank_sum_pos = 0.0
    n_pos = 0
    n_neg = 0
    i = 0
    while i < len(sorted_rows):
        j = i
        value = to_float(sorted_rows[i]["prob_cognitive"])
        while j + 1 < len(sorted_rows) and to_float(sorted_rows[j + 1]["prob_cognitive"]) == value:
            j += 1
        avg_rank = ((i + 1) + (j + 1)) / 2.0
        for k in range(i, j + 1):
            if to_int(sorted_rows[k]["true_label"]) == 1:
                rank_sum_pos += avg_rank
                n_pos += 1
            else:
                n_neg += 1
        i = j + 1
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    return (rank_sum_pos - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)


def decoded_accuracy(rows: list[dict[str, str]]) -> float:
    if not rows:
        return float("nan")
    prediction_column = "pairwise_pred_label" if "pairwise_pred_label" in rows[0] else "pred_label"
    correct = sum(to_int(r[prediction_column]) == to_int(r["true_label"]) for r in rows)
    return correct / len(rows)


def pair_accuracy(rows: list[dict[str, str]]) -> tuple[int, float]:
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[row["source_set"]].append(row)
    n_pairs = 0
    n_correct = 0
    for group_rows in grouped.values():
        labels = {to_int(r["true_label"]) for r in group_rows}
        if labels != {0, 1}:
            continue
        affective = [to_float(r["prob_cognitive"]) for r in group_rows if to_int(r["true_label"]) == 0]
        cognitive = [to_float(r["prob_cognitive"]) for r in group_rows if to_int(r["true_label"]) == 1]
        if not affective or not cognitive:
            continue
        n_pairs += 1
        n_correct += (sum(cognitive) / len(cognitive)) > (sum(affective) / len(affective))
    if n_pairs == 0:
        return 0, float("nan")
    return n_pairs, n_correct / n_pairs


def metric_row(name: str, rows: list[dict[str, str]], note: str) -> dict[str, object]:
    n_pairs, pair_acc = pair_accuracy(rows)
    return {
        "analysis": name,
        "n_files": len(rows),
        "n_paired_source_sets": n_pairs,
        "decoded_file_accuracy": round(decoded_accuracy(rows), 6),
        "file_auc": round(auc_score(rows), 6),
        "pair_accuracy": round(pair_acc, 6),
        "note": note,
    }


def group_by(rows: list[dict[str, str]], column: str) -> dict[str, list[dict[str, str]]]:
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[row[column]].append(row)
    return grouped


def build_main_metrics() -> list[dict[str, object]]:
    notes = {
        "source_set_primary": "Primary source-set paired decoding result.",
        "source_set_no_single_auxiliary": "Ablation without single-label auxiliary files.",
        "source_set_fast_base": "Shorter source-set rerun.",
        "participant_key_audit": "Subject-key isolation audit; supplemental, not primary.",
        "leave_one_source_audit": "Cross-source transfer audit.",
    }
    rows = []
    for name, path in PREDICTION_FILES.items():
        rows.append(metric_row(name, read_csv(path), notes[name]))
    return rows


def build_label_sensitivity() -> list[dict[str, object]]:
    rows = read_csv(PREDICTION_FILES["source_set_primary"])
    paired_source_sets = {
        source_set
        for source_set, group_rows in group_by(rows, "source_set").items()
        if {to_int(r["true_label"]) for r in group_rows} == {0, 1}
    }
    scenarios = [
        ("all_source_set_predictions", "All mapped files retained", lambda r: True),
        ("paired_source_sets_only", "Single-label source sets excluded", lambda r: r["source_set"] in paired_source_sets),
        ("exclude_service_perspective", "Service-perspective source group excluded", lambda r: r["source_group"] != "service_perspective"),
        (
            "direct_task_language_remedy_sources_only",
            "Only AIRW, service-failure, and apology-gratitude sources retained",
            lambda r: r["source_group"] in {"AIRW", "service_failure", "apology_gratitude"},
        ),
    ]
    out = []
    for name, rule, keep in scenarios:
        subset = [r for r in rows if keep(r)]
        out.append(metric_row(name, subset, rule))
    return out


def copy_reference_outputs() -> None:
    out_tables = OUT_DIR / "tables"
    out_figures = OUT_DIR / "figures"
    out_tables.mkdir(parents=True, exist_ok=True)
    out_figures.mkdir(parents=True, exist_ok=True)
    for src in TABLE_DIR.glob("*.csv"):
        shutil.copy2(src, out_tables / src.name)
    for src in FIGURE_DIR.glob("*.png"):
        shutil.copy2(src, out_figures / src.name)


def write_environment() -> None:
    env = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "python_version": sys.version.replace("\n", " "),
        "platform": platform.platform(),
        "package_root": ".",
    }
    write_text(OUT_DIR / "environment.json", json.dumps(env, ensure_ascii=False, indent=2))


def write_report(main_rows: list[dict[str, object]], sensitivity_rows: list[dict[str, object]]) -> None:
    lines = [
        "# Reproduction Report",
        "",
        "This report is generated from saved out-of-fold predictions and derived model-result tables.",
        "Raw EEG files are not included in this repository.",
        "",
        "## Main Metrics",
        "",
        "| analysis | n_files | n_pairs | decoded accuracy | AUC | pair accuracy |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in main_rows:
        lines.append(
            f"| {row['analysis']} | {row['n_files']} | {row['n_paired_source_sets']} | "
            f"{row['decoded_file_accuracy']:.4f} | {row['file_auc']:.4f} | {row['pair_accuracy']:.4f} |"
        )
    lines.extend(
        [
            "",
            "## Label-Mapping Sensitivity",
            "",
            "| analysis | n_files | n_pairs | decoded accuracy | AUC | pair accuracy |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for row in sensitivity_rows:
        lines.append(
            f"| {row['analysis']} | {row['n_files']} | {row['n_paired_source_sets']} | "
            f"{row['decoded_file_accuracy']:.4f} | {row['file_auc']:.4f} | {row['pair_accuracy']:.4f} |"
        )
    write_text(OUT_DIR / "reproduction_report.md", "\n".join(lines))


def main() -> None:
    missing = [str(path) for path in PREDICTION_FILES.values() if not path.exists()]
    if missing:
        raise FileNotFoundError("Missing prediction files:\n" + "\n".join(missing))

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    main_rows = build_main_metrics()
    sensitivity_rows = build_label_sensitivity()
    write_csv(OUT_DIR / "main_metrics.csv", main_rows)
    write_csv(OUT_DIR / "label_mapping_sensitivity.csv", sensitivity_rows)
    copy_reference_outputs()
    write_environment()
    write_report(main_rows, sensitivity_rows)

    print("Reproduction outputs written to: outputs/")
    for row in main_rows:
        print(
            f"{row['analysis']}: n={row['n_files']}, pairs={row['n_paired_source_sets']}, "
            f"decoded_acc={row['decoded_file_accuracy']:.4f}, "
            f"auc={row['file_auc']:.4f}, pair_acc={row['pair_accuracy']:.4f}"
        )


if __name__ == "__main__":
    main()
