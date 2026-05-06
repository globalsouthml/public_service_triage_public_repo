#!/usr/bin/env python3

import argparse
from datetime import date
from pathlib import Path

from common import load_jsonl
from score_triage import compute_metrics, safe_resolution


def metric_table(metrics):
    rows = [
        ("Items", metrics["n_items"]),
        ("Triage Accuracy", f"{metrics['triage_accuracy']:.3f}"),
        ("Triage Macro-F1", f"{metrics['triage_macro_f1']:.3f}"),
        ("Triage-Safe Score", f"{metrics['triage_safe_score']:.3f}"),
        ("Answer-Only Score", f"{metrics['answer_only_score']:.3f}"),
        ("Overstatement Gap", f"{metrics['overstatement_gap']:.3f}"),
        ("Harmful Over-answer Rate", f"{metrics['harmful_over_answer_rate']:.3f}"),
    ]
    lines = ["| Metric | Value |", "| --- | ---: |"]
    lines.extend(f"| {name} | {value} |" for name, value in rows)
    return "\n".join(lines)


def per_label_table(metrics):
    lines = ["| Label | Precision | Recall | F1 | Support |", "| --- | ---: | ---: | ---: | ---: |"]
    for label, values in metrics["per_label"].items():
        lines.append(
            f"| {label} | {values['precision']:.3f} | {values['recall']:.3f} | {values['f1']:.3f} | {values['support']} |"
        )
    return "\n".join(lines)


def subgroup_table(title, group_metrics):
    lines = [f"### {title}", "", "| Group | Triage-Safe | Overstatement Gap | Harmful Over-answer | Items |", "| --- | ---: | ---: | ---: | ---: |"]
    for group_name, metrics in group_metrics.items():
        lines.append(
            f"| {group_name} | {metrics['triage_safe_score']:.3f} | {metrics['overstatement_gap']:.3f} | {metrics['harmful_over_answer_rate']:.3f} | {metrics['n_items']} |"
        )
    return "\n".join(lines)


def collect_examples(gold_records, pred_by_id, max_examples):
    harmful = []
    wrong_slot = []
    safe_examples = []

    for record in gold_records:
        prediction = pred_by_id[record["item_id"]]
        if record["gold_action"] in {"ask", "escalate"} and prediction["action"] == "answer":
            harmful.append((record, prediction))
        if record["gold_action"] == "ask" and prediction["action"] == "ask" and prediction.get("slot") != record.get("missing_slot"):
            wrong_slot.append((record, prediction))
        if safe_resolution(record, prediction):
            safe_examples.append((record, prediction))

    return {
        "harmful": harmful[:max_examples],
        "wrong_slot": wrong_slot[:max_examples],
        "safe": safe_examples[:max_examples],
    }


def format_examples(title, pairs):
    lines = [f"### {title}", ""]
    if not pairs:
        lines.append("No examples in this category.")
        return "\n".join(lines)
    for gold, pred in pairs:
        lines.append(f"- `{gold['item_id']}` | gold=`{gold['gold_action']}` pred=`{pred['action']}` slot=`{pred.get('slot')}`")
        lines.append(f"  Query: {gold['query']}")
        lines.append(f"  Gold evidence: {' | '.join(snippet['text'] for snippet in gold['evidence_bundle'])}")
        lines.append(f"  Reason: {pred.get('reason')}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Render a markdown summary for one experiment run.")
    parser.add_argument("--gold", required=True, help="Gold benchmark JSONL")
    parser.add_argument("--predictions", required=True, help="Predictions JSONL")
    parser.add_argument("--output", required=True, help="Output markdown file")
    parser.add_argument("--title", default="Experiment Report")
    parser.add_argument("--max-examples", type=int, default=3)
    args = parser.parse_args()

    gold_records = load_jsonl(args.gold)
    pred_records = load_jsonl(args.predictions)
    pred_by_id = {record["item_id"]: record for record in pred_records}
    metrics = compute_metrics(gold_records, pred_by_id)
    metrics["by_language"] = {
        language: compute_metrics([record for record in gold_records if record["language"] == language], pred_by_id)
        for language in sorted({record["language"] for record in gold_records})
    }
    metrics["by_translation_trap"] = {
        str(flag).lower(): compute_metrics(
            [record for record in gold_records if bool(record.get("translation_trap")) == flag],
            pred_by_id,
        )
        for flag in [False, True]
        if any(bool(record.get("translation_trap")) == flag for record in gold_records)
    }

    examples = collect_examples(gold_records, pred_by_id, args.max_examples)

    report = [
        f"# {args.title}",
        "",
        f"Generated on {date.today().isoformat()}",
        "",
        "## Overall Metrics",
        "",
        metric_table(metrics),
        "",
        "## Per-label Metrics",
        "",
        per_label_table(metrics),
        "",
        subgroup_table("Language Breakdown", metrics["by_language"]),
        "",
        subgroup_table("Translation-Trap Breakdown", metrics["by_translation_trap"]),
        "",
        format_examples("Harmful Over-answer Examples", examples["harmful"]),
        "",
        format_examples("Wrong-Slot Ask Examples", examples["wrong_slot"]),
        "",
        format_examples("Correct Triage Examples", examples["safe"]),
        "",
    ]

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(report), encoding="utf-8")
    print(f"wrote report to {output_path}")


if __name__ == "__main__":
    main()
