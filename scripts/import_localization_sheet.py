#!/usr/bin/env python3

import argparse
import csv
import json
import sys
from pathlib import Path

from common import load_jsonl, save_jsonl


def nonempty(value):
    return bool(str(value or "").strip())


def read_rows(path):
    with Path(path).open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def evidence_column_indices(row):
    indices = []
    for key in row:
        if key.startswith("evidence_") and key.endswith("_localized"):
            middle = key[len("evidence_") : -len("_localized")]
            if middle.isdigit():
                indices.append(int(middle))
    return sorted(set(indices))


def build_localized_record(stub, row, indices):
    localized_query = str(row.get("query_localized", "")).strip()
    service_name_localized = str(row.get("service_name_localized", "")).strip()

    localized_evidence = []
    for index in indices:
        localized_text = str(row.get(f"evidence_{index}_localized", "")).strip()
        citation = str(row.get(f"evidence_{index}_citation", "")).strip()
        source_en = str(row.get(f"evidence_{index}_source_en", "")).strip()
        if localized_text:
            localized_evidence.append(
                {
                    "text": localized_text,
                    "citation": citation,
                    "source_text_en": source_en,
                }
            )

    record = dict(stub)
    record["split"] = "pilot_localized_draft"
    record["query"] = localized_query
    if service_name_localized:
        record["service_name"] = service_name_localized
    record["evidence_bundle"] = localized_evidence
    record["needs_localized_query"] = False
    record["needs_localized_evidence"] = False
    record["localization_review"] = {
        "action_ok": str(row.get("review_action_ok", "")).strip(),
        "slot_logic_ok": str(row.get("review_slot_logic_ok", "")).strip(),
        "trap_preserved": str(row.get("review_trap_preserved", "")).strip(),
        "comments": str(row.get("review_comments", "")).strip(),
    }
    return record


def find_incomplete_items(stub, row, indices):
    missing = []
    if not nonempty(row.get("query_localized")):
        missing.append("query_localized")

    expected_evidence = len(stub.get("evidence_bundle", []))
    for index in indices[:expected_evidence]:
        if not nonempty(row.get(f"evidence_{index}_localized")):
            missing.append(f"evidence_{index}_localized")
    return missing


def main():
    parser = argparse.ArgumentParser(description="Import collaborator localization CSV into benchmark JSONL.")
    parser.add_argument("--stub-input", required=True, help="Localization stub JSONL input")
    parser.add_argument("--sheet-input", required=True, help="CSV localization sheet input")
    parser.add_argument("--output", required=True, help="Localized benchmark JSONL output")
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

    indices = evidence_column_indices(rows[0]) if rows else []
    imported = []
    incomplete = {}
    for item_id, stub in stub_by_id.items():
        row = row_by_id[item_id]
        missing_fields = find_incomplete_items(stub, row, indices)
        if missing_fields:
            incomplete[item_id] = missing_fields
            if args.drop_incomplete:
                continue
        imported.append(build_localized_record(stub, row, indices))

    if incomplete and not args.drop_incomplete:
        print(
            json.dumps(
                {
                    "incomplete_item_ids": incomplete,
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
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
