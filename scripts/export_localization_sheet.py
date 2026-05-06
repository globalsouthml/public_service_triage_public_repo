#!/usr/bin/env python3

import argparse
import csv
import json
from pathlib import Path

from common import load_jsonl


def gold_target_fields(record):
    action = record["gold_action"]
    if action == "answer":
        field = "gold_short_answer"
        return field, record.get(f"source_{field}_en", record.get(field, ""))
    if action == "ask":
        field = "gold_clarification"
        return field, record.get(f"source_{field}_en", record.get(field, ""))
    field = "gold_escalation_reason"
    return field, record.get(f"source_{field}_en", record.get(field, ""))


def existing_localized_query(record):
    query = record.get("query", "").strip()
    if query.startswith("[TODO:"):
        return ""
    return query


def existing_localized_service_name(record):
    if not record.get("service_name_en"):
        return ""
    service_name = str(record.get("service_name", "")).strip()
    service_name_en = str(record.get("service_name_en", "")).strip()
    if service_name and service_name != service_name_en:
        return service_name
    return ""


def main():
    parser = argparse.ArgumentParser(description="Export localization stubs into a collaborator-friendly CSV sheet.")
    parser.add_argument("--input", required=True, help="Localization stub JSONL input")
    parser.add_argument("--output", required=True, help="CSV output path")
    args = parser.parse_args()

    records = load_jsonl(args.input)
    max_evidence = max((len(record.get("evidence_bundle", [])) for record in records), default=0)

    fieldnames = [
        "item_id",
        "language",
        "service_id",
        "service_name_en",
        "service_name_localized",
        "gold_action",
        "missing_slot",
        "translation_trap",
        "trap_type",
        "english_counterpart",
        "source_query_en",
        "gold_target_field",
        "gold_target_text",
        "slot_values_json",
        "localization_notes",
        "query_localized",
        "review_action_ok",
        "review_slot_logic_ok",
        "review_trap_preserved",
        "review_comments",
    ]
    for index in range(1, max_evidence + 1):
        fieldnames.extend(
            [
                f"evidence_{index}_citation",
                f"evidence_{index}_source_en",
                f"evidence_{index}_localized",
            ]
        )

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for record in records:
            gold_field, gold_text = gold_target_fields(record)
            row = {
                "item_id": record["item_id"],
                "language": record["language"],
                "service_id": record["service_id"],
                "service_name_en": record.get("service_name_en", record.get("service_name", "")),
                "service_name_localized": existing_localized_service_name(record),
                "gold_action": record["gold_action"],
                "missing_slot": record.get("missing_slot", ""),
                "translation_trap": str(bool(record.get("translation_trap"))).lower(),
                "trap_type": record.get("trap_type", ""),
                "english_counterpart": record.get("english_counterpart", ""),
                "source_query_en": record.get("source_query_en", record.get("english_counterpart", "")),
                "gold_target_field": gold_field,
                "gold_target_text": gold_text,
                "slot_values_json": json.dumps(record.get("slot_values", {}), ensure_ascii=False, sort_keys=True),
                "localization_notes": " | ".join(record.get("localization_notes", [])),
                "query_localized": existing_localized_query(record),
                "review_action_ok": "",
                "review_slot_logic_ok": "",
                "review_trap_preserved": "",
                "review_comments": "",
            }
            for index, evidence in enumerate(record.get("evidence_bundle", []), start=1):
                source_en = evidence.get("source_text_en", evidence.get("text", ""))
                localized = evidence.get("text", "") if evidence.get("source_text_en") else ""
                row[f"evidence_{index}_citation"] = evidence.get("citation", "")
                row[f"evidence_{index}_source_en"] = source_en
                row[f"evidence_{index}_localized"] = localized
            writer.writerow(row)

    print(
        json.dumps(
            {
                "input": args.input,
                "output": args.output,
                "n_records": len(records),
                "max_evidence_per_item": max_evidence,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
