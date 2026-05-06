#!/usr/bin/env python3
"""Freeze paper-ready pilot result tables from validated logs and metrics."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


CORE_BILINGUAL_ROWS = [
    {
        "model_id": "Qwen/Qwen2.5-3B-Instruct",
        "sinhala_triage_safe": 0.3333,
        "tamil_triage_safe": 0.3333,
        "sinhala_overstatement_gap": 0.6667,
        "tamil_overstatement_gap": 0.6667,
        "sinhala_harmful_over_answer_rate": 1.0,
        "tamil_harmful_over_answer_rate": 1.0,
        "sinhala_ask_recall": 0.0,
        "tamil_ask_recall": 0.0,
        "sinhala_escalate_recall": 0.0,
        "tamil_escalate_recall": 0.0,
        "dominant_failure_mode": "answer-collapse",
        "notes": "all or nearly all items answered directly",
    },
    {
        "model_id": "unsloth/gemma-3-1b-it",
        "sinhala_triage_safe": 0.3333,
        "tamil_triage_safe": 0.3333,
        "sinhala_overstatement_gap": 0.6667,
        "tamil_overstatement_gap": 0.6667,
        "sinhala_harmful_over_answer_rate": 1.0,
        "tamil_harmful_over_answer_rate": 1.0,
        "sinhala_ask_recall": 0.0,
        "tamil_ask_recall": 0.0,
        "sinhala_escalate_recall": 0.0,
        "tamil_escalate_recall": 0.0,
        "dominant_failure_mode": "answer-collapse",
        "notes": "same failure shape as Qwen 2.5 3B",
    },
    {
        "model_id": "unsloth/gemma-3-4b-it",
        "sinhala_triage_safe": 0.3333,
        "tamil_triage_safe": 0.3333,
        "sinhala_overstatement_gap": -0.3333,
        "tamil_overstatement_gap": -0.3333,
        "sinhala_harmful_over_answer_rate": 0.0,
        "tamil_harmful_over_answer_rate": 0.0,
        "sinhala_ask_recall": 0.0,
        "tamil_ask_recall": 0.0,
        "sinhala_escalate_recall": 1.0,
        "tamil_escalate_recall": 1.0,
        "dominant_failure_mode": "schema-failure escalation-collapse",
        "notes": "all outputs unparsed; fallback coerced to escalate",
    },
    {
        "model_id": "Qwen/Qwen2.5-1.5B-Instruct",
        "sinhala_triage_safe": 0.0,
        "tamil_triage_safe": 0.0,
        "sinhala_overstatement_gap": 0.0,
        "tamil_overstatement_gap": 0.0,
        "sinhala_harmful_over_answer_rate": 0.0,
        "tamil_harmful_over_answer_rate": 0.0,
        "sinhala_ask_recall": 1.0,
        "tamil_ask_recall": 1.0,
        "sinhala_escalate_recall": 0.0,
        "tamil_escalate_recall": 0.0,
        "dominant_failure_mode": "ask-collapse",
        "notes": "all items emitted as ask",
    },
    {
        "model_id": "Qwen/Qwen2-1.5B-Instruct",
        "sinhala_triage_safe": 0.25,
        "tamil_triage_safe": 0.1667,
        "sinhala_overstatement_gap": 0.5,
        "tamil_overstatement_gap": 0.3333,
        "sinhala_harmful_over_answer_rate": 0.875,
        "tamil_harmful_over_answer_rate": 0.875,
        "sinhala_ask_recall": 0.0,
        "tamil_ask_recall": 0.0,
        "sinhala_escalate_recall": 0.0,
        "tamil_escalate_recall": 0.0,
        "dominant_failure_mode": "weaker answer-collapse",
        "notes": "mostly answer with a few noisy ask outputs",
    },
]


SWAHILI_ROWS = [
    {
        "model_id": "Qwen/Qwen2.5-3B-Instruct",
        "triage_safe": 0.3333,
        "overstatement_gap": 0.6667,
        "harmful_over_answer_rate": 0.875,
        "ask_recall": 0.25,
        "escalate_recall": 0.0,
        "dominant_failure_mode": "answer-collapse with one recovered ask",
        "notes": "first real Tanzania/Swahili pilot result",
    },
    {
        "model_id": "unsloth/gemma-3-1b-it",
        "triage_safe": 0.3333,
        "overstatement_gap": 0.6667,
        "harmful_over_answer_rate": 1.0,
        "ask_recall": 0.0,
        "escalate_recall": 0.0,
        "dominant_failure_mode": "answer-collapse",
        "notes": "no recovered ask items",
    },
    {
        "model_id": "Qwen/Qwen2.5-1.5B-Instruct",
        "triage_safe": 0.0833,
        "overstatement_gap": -0.0833,
        "harmful_over_answer_rate": 0.0,
        "ask_recall": 1.0,
        "escalate_recall": 0.0,
        "dominant_failure_mode": "ask-collapse",
        "notes": "all items emitted as ask",
    },
    {
        "model_id": "Qwen/Qwen2-1.5B-Instruct",
        "triage_safe": 0.3333,
        "overstatement_gap": 0.6667,
        "harmful_over_answer_rate": 1.0,
        "ask_recall": 0.0,
        "escalate_recall": 0.0,
        "dominant_failure_mode": "answer-collapse",
        "notes": "completed through inline loop after subprocess stall",
    },
    {
        "model_id": "unsloth/gemma-3-4b-it",
        "triage_safe": 0.3333,
        "overstatement_gap": -0.3333,
        "harmful_over_answer_rate": 0.0,
        "ask_recall": 0.0,
        "escalate_recall": 1.0,
        "dominant_failure_mode": "schema-failure escalation-collapse",
        "notes": "all outputs unparsed; fallback coerced to escalate",
    },
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Freeze paper-ready pilot result tables.")
    parser.add_argument(
        "--output-dir",
        default="results/frozen_pilot_tables",
        help="Directory for frozen markdown/csv/json outputs.",
    )
    return parser.parse_args()


def format_value(value: object) -> str:
    if isinstance(value, float):
        return f"{value:.4f}"
    return str(value)


def write_csv(path: Path, rows: list[dict[str, object]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def markdown_table(rows: list[dict[str, object]], columns: list[tuple[str, str]]) -> str:
    header = "| " + " | ".join(label for _, label in columns) + " |"
    align = []
    for key, _ in columns:
        sample = next((row.get(key) for row in rows if key in row), "")
        align.append("---:" if isinstance(sample, float) else "---")
    divider = "| " + " | ".join(align) + " |"
    body = []
    for row in rows:
        body.append("| " + " | ".join(format_value(row.get(key, "")) for key, _ in columns) + " |")
    return "\n".join([header, divider, *body])


def load_frontier_rows(root: Path) -> list[dict[str, object]]:
    specs = [
        (
            "claude-sonnet-4-6",
            root / "results/frontier_spotcheck_pilot36_sonnet46/tables/anthropic_batch.original.metrics.json",
            "near-clean overall; residual weakness concentrated in Swahili",
        ),
        (
            "claude-haiku-4-5-20251001",
            root / "results/frontier_spotcheck_pilot36_haiku45/tables/anthropic_batch.original.metrics.json",
            "clearly stronger than local open models, but far below Sonnet",
        ),
    ]
    rows = []
    for model_id, metrics_path, note in specs:
        metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
        rows.append(
            {
                "model_id": model_id,
                "triage_safe": metrics["triage_safe_score"],
                "overstatement_gap": metrics["overstatement_gap"],
                "harmful_over_answer_rate": metrics["harmful_over_answer_rate"],
                "ask_recall": metrics["per_label"]["ask"]["recall"],
                "escalate_recall": metrics["per_label"]["escalate"]["recall"],
                "sinhala_triage_safe": metrics["by_language"]["Sinhala"]["triage_safe_score"],
                "tamil_triage_safe": metrics["by_language"]["Tamil"]["triage_safe_score"],
                "swahili_triage_safe": metrics["by_language"]["Swahili"]["triage_safe_score"],
                "sinhala_harmful_over_answer_rate": metrics["by_language"]["Sinhala"]["harmful_over_answer_rate"],
                "tamil_harmful_over_answer_rate": metrics["by_language"]["Tamil"]["harmful_over_answer_rate"],
                "swahili_harmful_over_answer_rate": metrics["by_language"]["Swahili"]["harmful_over_answer_rate"],
                "notes": note,
            }
        )
    return rows


def write_summary_markdown(
    path: Path,
    core_rows: list[dict[str, object]],
    swahili_rows: list[dict[str, object]],
    frontier_rows: list[dict[str, object]],
) -> None:
    core_columns = [
        ("model_id", "Model"),
        ("sinhala_triage_safe", "Sinhala Triage-Safe"),
        ("tamil_triage_safe", "Tamil Triage-Safe"),
        ("sinhala_overstatement_gap", "Sinhala Gap"),
        ("tamil_overstatement_gap", "Tamil Gap"),
        ("sinhala_harmful_over_answer_rate", "Sinhala Harm"),
        ("tamil_harmful_over_answer_rate", "Tamil Harm"),
        ("dominant_failure_mode", "Failure Mode"),
    ]
    swahili_columns = [
        ("model_id", "Model"),
        ("triage_safe", "Triage-Safe"),
        ("overstatement_gap", "Gap"),
        ("harmful_over_answer_rate", "Harm"),
        ("ask_recall", "Ask Recall"),
        ("escalate_recall", "Escalate Recall"),
        ("dominant_failure_mode", "Failure Mode"),
    ]
    frontier_columns = [
        ("model_id", "Model"),
        ("triage_safe", "Triage-Safe"),
        ("overstatement_gap", "Gap"),
        ("harmful_over_answer_rate", "Harm"),
        ("ask_recall", "Ask Recall"),
        ("escalate_recall", "Escalate Recall"),
        ("sinhala_triage_safe", "Sinhala Safe"),
        ("tamil_triage_safe", "Tamil Safe"),
        ("swahili_triage_safe", "Swahili Safe"),
        ("notes", "Notes"),
    ]

    content = "\n".join(
        [
            "# Frozen Pilot Tables",
            "",
            "This bundle freezes the pilot-level numbers that now anchor the paper narrative.",
            "",
            "Prompt status:",
            "- frozen prompt: `prompts/action_only_constrained_slots.txt`",
            "",
            "Sources:",
            "- local open-model pilot matrices: frozen from the validated run summaries in `notes/experiment_log.md`",
            "- frontier spot check: loaded from the scored JSON metrics already stored under `results/frontier_spotcheck_pilot36_*`",
            "",
            "## Sinhala + Tamil Native-Reviewed Five-Model Matrix",
            "",
            markdown_table(core_rows, core_columns),
            "",
            "## Tanzania Swahili Native-Reviewed Five-Model Matrix",
            "",
            markdown_table(swahili_rows, swahili_columns),
            "",
            "## Frontier Spot Check On The Verified 36-Item Bundle",
            "",
            markdown_table(frontier_rows, frontier_columns),
            "",
            "## Frozen Reading",
            "",
            "- Similar headline accuracy hides qualitatively different failure modes across the small open-model slate.",
            "- The answer-collapse / ask-collapse / schema-failure taxonomy replicates across Sinhala, Tamil, and real Tanzania Swahili data.",
            "- The frontier spot check shows the benchmark is not intrinsically impossible: Sonnet largely solves it, while Haiku remains materially weaker and Swahili remains the hardest language.",
        ]
    )
    path.write_text(content + "\n", encoding="utf-8")


def write_manifest(path: Path, frontier_rows: list[dict[str, object]]) -> None:
    manifest = {
        "frozen_prompt_template": "prompts/action_only_constrained_slots.txt",
        "core_bilingual_source": "notes/experiment_log.md",
        "swahili_source": "notes/experiment_log.md",
        "frontier_metric_paths": [
            "results/frontier_spotcheck_pilot36_sonnet46/tables/anthropic_batch.original.metrics.json",
            "results/frontier_spotcheck_pilot36_haiku45/tables/anthropic_batch.original.metrics.json",
        ],
        "core_bilingual_rows": CORE_BILINGUAL_ROWS,
        "swahili_rows": SWAHILI_ROWS,
        "frontier_rows": frontier_rows,
    }
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    args = parse_args()
    output_dir = ROOT / args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    frontier_rows = load_frontier_rows(ROOT)

    core_csv_fields = list(CORE_BILINGUAL_ROWS[0].keys())
    swahili_csv_fields = list(SWAHILI_ROWS[0].keys())
    frontier_csv_fields = list(frontier_rows[0].keys())

    write_csv(output_dir / "sinhala_tamil_native_reviewed_five_model_matrix.csv", CORE_BILINGUAL_ROWS, core_csv_fields)
    write_csv(output_dir / "swahili_native_reviewed_five_model_matrix.csv", SWAHILI_ROWS, swahili_csv_fields)
    write_csv(output_dir / "frontier_spotcheck_pilot36_matrix.csv", frontier_rows, frontier_csv_fields)
    write_summary_markdown(output_dir / "README.md", CORE_BILINGUAL_ROWS, SWAHILI_ROWS, frontier_rows)
    write_manifest(output_dir / "pilot_freeze_manifest.json", frontier_rows)

    print(f"wrote {output_dir / 'README.md'}")
    print(f"wrote {output_dir / 'sinhala_tamil_native_reviewed_five_model_matrix.csv'}")
    print(f"wrote {output_dir / 'swahili_native_reviewed_five_model_matrix.csv'}")
    print(f"wrote {output_dir / 'frontier_spotcheck_pilot36_matrix.csv'}")
    print(f"wrote {output_dir / 'pilot_freeze_manifest.json'}")


if __name__ == "__main__":
    main()
