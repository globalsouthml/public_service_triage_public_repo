#!/usr/bin/env python3

import argparse
import csv
import json
import sys
from pathlib import Path

from common import load_jsonl, save_jsonl


TARGET_FIELD_BY_ACTION = {
    "answer": "gold_short_answer",
    "ask": "gold_clarification",
    "escalate": "gold_escalation_reason",
}


def read_rows(path):
    with Path(path).open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def nonempty(value):
    return bool(str(value or "").strip())


def parse_slot_values(item_id, raw_value):
    try:
        parsed = json.loads(raw_value or "{}")
    except json.JSONDecodeError as exc:
        raise ValueError(f"{item_id}: invalid slot_values_json ({exc})") from exc
    if not isinstance(parsed, dict):
        raise ValueError(f"{item_id}: slot_values_json must decode to an object")
    return parsed


def build_record(stub, row):
    query_authored = str(row.get("query_authored", "")).strip()
    target_authored = str(row.get("target_authored", "")).strip()
    if not query_authored:
        raise ValueError(f"{stub['item_id']}: missing query_authored")
    if not target_authored:
        raise ValueError(f"{stub['item_id']}: missing target_authored")

    record = dict(stub)
    record["split"] = "english_reference_authored_draft"
    record["draft_status"] = "authored_reference_draft"
    record["query"] = query_authored
    record["slot_values"] = parse_slot_values(stub["item_id"], row.get("slot_values_json", ""))
    target_field = TARGET_FIELD_BY_ACTION[stub["gold_action"]]
    record[target_field] = target_authored
    if record.get("translation_trap"):
        record["english_counterpart"] = query_authored
    record["authoring_review"] = {
        "action_ok": str(row.get("review_action_ok", "")).strip(),
        "slot_logic_ok": str(row.get("review_slot_logic_ok", "")).strip(),
        "trap_preserved": str(row.get("review_trap_preserved", "")).strip(),
        "comments": str(row.get("review_comments", "")).strip(),
    }
    return record


def main():
    parser = argparse.ArgumentParser(description="Import authored English reference CSV back into JSONL.")
    parser.add_argument("--stub-input", required=True, help="English reference stub JSONL input")
    parser.add_argument("--sheet-input", required=True, help="English reference authoring CSV")
    parser.add_argument("--output", required=True, help="Authored JSONL output")
    parser.add_argument(
        "--drop-incomplete",
        action="store_true",
        help="Skip incomplete rows instead of failing the import.",
    )
    args = parser.parse_args()

    stubs = load_jsonl(args.stub_input)
    rows = read_rows(args.sheet_input)

    stub_by_id = {record["item_id"]: record for record in stubs}
    row_by_id = {}
    for row in rows:
        item_id = row.get("item_id")
        if not item_id:
            print("error: sheet row missing item_id", file=sys.stderr)
            sys.exit(1)
        if item_id in row_by_id:
            print(f"error: duplicate item_id in sheet: {item_id}", file=sys.stderr)
            sys.exit(1)
        row_by_id[item_id] = row

    missing_rows = sorted(set(stub_by_id) - set(row_by_id))
    extra_rows = sorted(set(row_by_id) - set(stub_by_id))
    if missing_rows or extra_rows:
        print(
            json.dumps(
                {
                    "missing_sheet_item_ids": missing_rows,
                    "unexpected_sheet_item_ids": extra_rows,
                },
                indent=2,
                ensure_ascii=False,
            ),
            file=sys.stderr,
        )
        sys.exit(1)

    imported = []
    incomplete = {}
    parse_errors = {}
    for item_id, stub in stub_by_id.items():
        row = row_by_id[item_id]
        if not nonempty(row.get("query_authored")) or not nonempty(row.get("target_authored")):
            incomplete[item_id] = {
                "query_authored": nonempty(row.get("query_authored")),
                "target_authored": nonempty(row.get("target_authored")),
            }
            if args.drop_incomplete:
                continue
        try:
            imported.append(build_record(stub, row))
        except ValueError as exc:
            parse_errors[item_id] = str(exc)
            if args.drop_incomplete:
                continue

    if (incomplete or parse_errors) and not args.drop_incomplete:
        print(
            json.dumps(
                {
                    "incomplete_item_ids": incomplete,
                    "parse_errors": parse_errors,
                },
                indent=2,
                ensure_ascii=False,
            ),
            file=sys.stderr,
        )
        sys.exit(1)

    save_jsonl(imported, args.output)
    print(
        json.dumps(
            {
                "stub_input": args.stub_input,
                "sheet_input": args.sheet_input,
                "output": args.output,
                "n_imported": len(imported),
                "n_incomplete_skipped": len(incomplete) if args.drop_incomplete else 0,
                "n_parse_errors_skipped": len(parse_errors) if args.drop_incomplete else 0,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
