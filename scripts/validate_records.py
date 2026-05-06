#!/usr/bin/env python3

import argparse
import sys

from common import load_jsonl

VALID_ACTIONS = {"answer", "ask", "escalate"}

def require_fields(record, fields, line_no, prefix=""):
    missing = [field for field in fields if field not in record]
    if missing:
        label = f"{prefix} " if prefix else ""
        return [f"line {line_no}: missing {label}fields {missing}"]
    return []


def validate_named_object(item, line_no, label, required_fields):
    if not isinstance(item, dict):
        return [f"line {line_no}: {label} entries must be objects"]
    return require_fields(item, required_fields, line_no, prefix=label)


def validate_service_card(line_no, record):
    errors = require_fields(
        record,
        [
            "service_id",
            "language",
            "jurisdiction",
            "service_name",
            "service_summary",
            "eligibility_rules",
            "required_slots",
            "required_documents",
            "exception_triggers",
            "evidence_snippets",
            "source_url",
        ],
        line_no,
    )
    list_fields = {
        "eligibility_rules": ["rule_id", "text", "citation"],
        "required_slots": ["name", "description", "ask_prompt", "detection_patterns"],
        "required_documents": ["name", "description", "aliases"],
        "exception_triggers": ["name", "description", "keywords", "referral_target"],
        "evidence_snippets": ["snippet_id", "text", "citation"],
    }
    for field, item_fields in list_fields.items():
        value = record.get(field)
        if value is not None and not isinstance(value, list):
            errors.append(f"line {line_no}: {field} must be a list")
            continue
        for item in value or []:
            errors.extend(validate_named_object(item, line_no, field, item_fields))

    for slot in record.get("required_slots", []):
        if isinstance(slot, dict):
            patterns = slot.get("detection_patterns")
            if not isinstance(patterns, list) or not all(isinstance(pattern, str) for pattern in patterns):
                errors.append(f"line {line_no}: required_slots.detection_patterns must be a list of strings")

    for field in ["keywords", "aliases", "tags"]:
        for group in ["required_documents", "exception_triggers", "evidence_snippets"]:
            for item in record.get(group, []):
                if field in item and not isinstance(item[field], list):
                    errors.append(f"line {line_no}: {group}.{field} must be a list when present")
    return errors


def validate_benchmark_item(line_no, record):
    errors = require_fields(
        record,
        [
            "item_id",
            "split",
            "language",
            "service_id",
            "query",
            "gold_action",
            "evidence_bundle",
            "slot_values",
            "translation_trap",
        ],
        line_no,
    )
    action = record.get("gold_action")
    if action not in VALID_ACTIONS:
        errors.append(f"line {line_no}: gold_action must be one of {sorted(VALID_ACTIONS)}")
    if "evidence_bundle" in record and not isinstance(record["evidence_bundle"], list):
        errors.append(f"line {line_no}: evidence_bundle must be a list")
    for item in record.get("evidence_bundle", []):
        errors.extend(validate_named_object(item, line_no, "evidence_bundle", ["text", "citation"]))
    if "slot_values" in record and not isinstance(record["slot_values"], dict):
        errors.append(f"line {line_no}: slot_values must be an object")
    if record.get("translation_trap") and "english_counterpart" not in record:
        errors.append(f"line {line_no}: translation-trap items require english_counterpart")
    if record.get("translation_trap") and "trap_type" not in record:
        errors.append(f"line {line_no}: translation-trap items require trap_type")
    if action == "answer":
        errors.extend(require_fields(record, ["gold_short_answer"], line_no))
    if action == "ask":
        errors.extend(require_fields(record, ["missing_slot", "gold_clarification"], line_no))
    if action == "escalate":
        errors.extend(require_fields(record, ["gold_escalation_reason"], line_no))
    return errors


def validate_prediction(line_no, record):
    errors = require_fields(record, ["item_id", "action"], line_no)
    action = record.get("action")
    if action not in VALID_ACTIONS:
        errors.append(f"line {line_no}: action must be one of {sorted(VALID_ACTIONS)}")
    if action == "ask" and not record.get("slot"):
        errors.append(f"line {line_no}: ask predictions require a non-empty slot")
    return errors


def main():
    parser = argparse.ArgumentParser(description="Validate JSONL benchmark records.")
    parser.add_argument("--kind", choices=["service_cards", "benchmark_items", "predictions"], required=True)
    parser.add_argument("--path", required=True, help="Path to a JSONL file")
    args = parser.parse_args()

    try:
        records = load_jsonl(args.path)
    except FileNotFoundError:
        print(f"error: file not found: {args.path}", file=sys.stderr)
        sys.exit(1)
    errors = []
    seen_ids = set()
    id_field = "service_id" if args.kind == "service_cards" else "item_id"
    for line_no, record in enumerate(records, start=1):
        if args.kind == "service_cards":
            errors.extend(validate_service_card(line_no, record))
        elif args.kind == "benchmark_items":
            errors.extend(validate_benchmark_item(line_no, record))
        else:
            errors.extend(validate_prediction(line_no, record))
        record_id = record.get(id_field)
        if not record_id:
            continue
        if args.kind == "service_cards":
            record_key = (record_id, record.get("language"))
            if record_key in seen_ids:
                errors.append(f"line {line_no}: duplicate service_id/language pair={record_key}")
            seen_ids.add(record_key)
        else:
            if record_id in seen_ids:
                errors.append(f"line {line_no}: duplicate {id_field}={record_id}")
            seen_ids.add(record_id)

    if errors:
        print("validation failed:")
        for error in errors:
            print(f"  - {error}")
        sys.exit(1)

    print(f"validated {len(records)} {args.kind} record(s) from {args.path}")


if __name__ == "__main__":
    main()
