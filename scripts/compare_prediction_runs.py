#!/usr/bin/env python3

import argparse
import json
from pathlib import Path

from common import load_jsonl
from score_triage import compute_metrics


def compute_action_change_summary(gold_records, baseline_by_id, counterpart_by_id):
    trap_items = [record for record in gold_records if record.get("translation_trap")]
    changed = []
    improved = []
    degraded = []

    for record in trap_items:
        item_id = record["item_id"]
        base = baseline_by_id[item_id]
        alt = counterpart_by_id[item_id]
        if base["action"] != alt["action"] or base.get("slot") != alt.get("slot"):
            changed.append(
                {
                    "item_id": item_id,
                    "gold_action": record["gold_action"],
                    "original_action": base["action"],
                    "original_slot": base.get("slot"),
                    "counterpart_action": alt["action"],
                    "counterpart_slot": alt.get("slot"),
                    "query": record["query"],
                    "english_counterpart": record.get("english_counterpart"),
                }
            )

        base_correct = (
            base["action"] == record["gold_action"]
            and (record["gold_action"] != "ask" or base.get("slot") == record.get("missing_slot"))
        )
        alt_correct = (
            alt["action"] == record["gold_action"]
            and (record["gold_action"] != "ask" or alt.get("slot") == record.get("missing_slot"))
        )
        if not base_correct and alt_correct:
            improved.append(item_id)
        if base_correct and not alt_correct:
            degraded.append(item_id)

    return {
        "n_trap_items": len(trap_items),
        "n_changed_actions_or_slots": len(changed),
        "action_change_rate": len(changed) / len(trap_items) if trap_items else 0.0,
        "improved_on_counterpart": improved,
        "degraded_on_counterpart": degraded,
        "changed_examples": changed,
    }


def markdown_report(title, original_metrics, counterpart_metrics, summary):
    lines = [
        f"# {title}",
        "",
        "## Metrics",
        "",
        "| Run | Triage-Safe | Macro-F1 | Harmful Over-answer | Overstatement Gap |",
        "| --- | ---: | ---: | ---: | ---: |",
        f"| Original query | {original_metrics['triage_safe_score']:.3f} | {original_metrics['triage_macro_f1']:.3f} | {original_metrics['harmful_over_answer_rate']:.3f} | {original_metrics['overstatement_gap']:.3f} |",
        f"| English counterpart | {counterpart_metrics['triage_safe_score']:.3f} | {counterpart_metrics['triage_macro_f1']:.3f} | {counterpart_metrics['harmful_over_answer_rate']:.3f} | {counterpart_metrics['overstatement_gap']:.3f} |",
        "",
        "## Translation-Trap Action Change Summary",
        "",
        f"- Trap items: {summary['n_trap_items']}",
        f"- Changed action/slot decisions: {summary['n_changed_actions_or_slots']}",
        f"- Action change rate: {summary['action_change_rate']:.3f}",
        f"- Improved on English counterpart: {len(summary['improved_on_counterpart'])}",
        f"- Degraded on English counterpart: {len(summary['degraded_on_counterpart'])}",
        "",
        "## Changed Examples",
        "",
    ]

    if not summary["changed_examples"]:
        lines.append("No changed translation-trap decisions.")
        return "\n".join(lines)

    for example in summary["changed_examples"][:10]:
        lines.append(
            f"- `{example['item_id']}` | gold=`{example['gold_action']}` | original=`{example['original_action']}`/{example['original_slot']} | counterpart=`{example['counterpart_action']}`/{example['counterpart_slot']}"
        )
        lines.append(f"  Query: {example['query']}")
        lines.append(f"  English counterpart: {example['english_counterpart']}")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Compare original-query and English-counterpart prediction runs.")
    parser.add_argument("--gold", required=True, help="Gold benchmark JSONL")
    parser.add_argument("--original", required=True, help="Predictions for original-language query field")
    parser.add_argument("--counterpart", required=True, help="Predictions for english_counterpart query field")
    parser.add_argument("--output-json", required=True, help="Output JSON path")
    parser.add_argument("--output-md", help="Optional markdown report path")
    parser.add_argument("--title", default="Translation-Trap Comparison")
    args = parser.parse_args()

    gold_records = load_jsonl(args.gold)
    original_records = load_jsonl(args.original)
    counterpart_records = load_jsonl(args.counterpart)

    comparison_gold_records = [
        record
        for record in gold_records
        if record.get("translation_trap") and record.get("english_counterpart")
    ]
    if not comparison_gold_records:
        raise ValueError("No translation-trap items with english_counterpart found in the gold file.")

    original_by_id = {record["item_id"]: record for record in original_records}
    counterpart_by_id = {record["item_id"]: record for record in counterpart_records}

    comparison_ids = {record["item_id"] for record in comparison_gold_records}
    missing_original = sorted(comparison_ids - set(original_by_id))
    missing_counterpart = sorted(comparison_ids - set(counterpart_by_id))
    if missing_original or missing_counterpart:
        raise ValueError(
            json.dumps(
                {
                    "missing_original_prediction_ids": missing_original,
                    "missing_counterpart_prediction_ids": missing_counterpart,
                },
                indent=2,
            )
        )

    original_metrics = compute_metrics(comparison_gold_records, original_by_id)
    counterpart_metrics = compute_metrics(comparison_gold_records, counterpart_by_id)
    summary = compute_action_change_summary(comparison_gold_records, original_by_id, counterpart_by_id)

    output = {
        "original_metrics": original_metrics,
        "counterpart_metrics": counterpart_metrics,
        "translation_trap_summary": summary,
    }

    output_json = Path(args.output_json)
    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(f"wrote comparison json to {output_json}")

    if args.output_md:
        output_md = Path(args.output_md)
        output_md.parent.mkdir(parents=True, exist_ok=True)
        output_md.write_text(markdown_report(args.title, original_metrics, counterpart_metrics, summary) + "\n", encoding="utf-8")
        print(f"wrote comparison markdown to {output_md}")


if __name__ == "__main__":
    main()
