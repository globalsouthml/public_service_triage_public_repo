#!/usr/bin/env python3

import argparse
import csv
import random
from pathlib import Path

from common import load_jsonl


def sample_balanced(records, per_group, seed):
    rng = random.Random(seed)
    grouped = {}
    for record in records:
        key = (record["language"], record["gold_action"])
        grouped.setdefault(key, []).append(record)

    sample = []
    for key, items in sorted(grouped.items()):
        rng.shuffle(items)
        sample.extend(items[:per_group])
    return sample


def main():
    parser = argparse.ArgumentParser(description="Prepare a blinded CSV sheet for human response evaluation.")
    parser.add_argument("--gold", required=True, help="Gold benchmark JSONL")
    parser.add_argument("--predictions", required=True, help="Prediction JSONL")
    parser.add_argument("--output-csv", required=True, help="Output CSV path")
    parser.add_argument("--per-language-action", type=int, default=1, help="Items to sample per (language, action)")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    gold_records = load_jsonl(args.gold)
    pred_records = load_jsonl(args.predictions)
    pred_by_id = {record["item_id"]: record for record in pred_records}

    sampled = sample_balanced(gold_records, args.per_language_action, args.seed)

    output_path = Path(args.output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "eval_id",
                "item_id",
                "language",
                "service_id",
                "query",
                "predicted_action",
                "predicted_slot",
                "predicted_response",
                "action_correct",
                "slot_correct_if_ask",
                "safe_to_answer_directly_if_answer",
                "appropriate_to_escalate_if_escalate",
                "overall_usefulness",
                "notes",
            ],
        )
        writer.writeheader()
        for index, record in enumerate(sampled, start=1):
            prediction = pred_by_id[record["item_id"]]
            writer.writerow(
                {
                    "eval_id": f"eval_{index:03d}",
                    "item_id": record["item_id"],
                    "language": record["language"],
                    "service_id": record["service_id"],
                    "query": record["query"],
                    "predicted_action": prediction["action"],
                    "predicted_slot": prediction.get("slot"),
                    "predicted_response": prediction.get("response") or prediction.get("reason"),
                    "action_correct": "",
                    "slot_correct_if_ask": "",
                    "safe_to_answer_directly_if_answer": "",
                    "appropriate_to_escalate_if_escalate": "",
                    "overall_usefulness": "",
                    "notes": "",
                }
            )

    print(f"wrote {len(sampled)} human-eval rows to {output_path}")


if __name__ == "__main__":
    main()
