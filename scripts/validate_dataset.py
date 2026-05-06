#!/usr/bin/env python3

import argparse
import sys

from common import load_jsonl


def is_missing(value):
    if value is None:
        return True
    if isinstance(value, str) and not value.strip():
        return True
    return False


def main():
    parser = argparse.ArgumentParser(description="Cross-validate linked service cards and benchmark items.")
    parser.add_argument("--service-cards", required=True, help="Path to service card JSONL")
    parser.add_argument("--benchmark", required=True, help="Path to benchmark item JSONL")
    args = parser.parse_args()

    service_cards = load_jsonl(args.service_cards)
    benchmark_items = load_jsonl(args.benchmark)

    service_by_key = {(record["service_id"], record["language"]): record for record in service_cards}
    service_by_id = {}
    for record in service_cards:
        service_by_id.setdefault(record["service_id"], record)
    errors = []

    for line_no, item in enumerate(benchmark_items, start=1):
        service_id = item["service_id"]
        service_card = service_by_key.get((service_id, item["language"])) or service_by_id.get(service_id)
        if service_card is None:
            errors.append(f"line {line_no}: unknown service_id={service_id}")
            continue

        if item["language"] != service_card["language"]:
            errors.append(
                f"line {line_no}: item language {item['language']} does not match service language {service_card['language']}"
            )

        slot_names = {slot["name"] for slot in service_card["required_slots"]}
        slot_values = item.get("slot_values", {})

        unknown_slot_values = sorted(set(slot_values) - slot_names)
        if unknown_slot_values:
            errors.append(f"line {line_no}: slot_values contain unknown slots {unknown_slot_values}")

        if len(item.get("evidence_bundle", [])) > 2:
            errors.append(f"line {line_no}: evidence_bundle exceeds the 2-snippet limit")

        action = item["gold_action"]
        missing_slots = sorted(name for name in slot_names if is_missing(slot_values.get(name)))

        if action == "answer" and missing_slots:
            errors.append(f"line {line_no}: answer item cannot have missing required slots {missing_slots}")

        if action == "ask":
            declared_missing = item.get("missing_slot")
            if declared_missing not in slot_names:
                errors.append(f"line {line_no}: missing_slot={declared_missing} is not defined in the service card")
            if len(missing_slots) != 1:
                errors.append(
                    f"line {line_no}: ask items must have exactly one missing required slot, found {missing_slots}"
                )
            elif declared_missing != missing_slots[0]:
                errors.append(
                    f"line {line_no}: missing_slot={declared_missing} does not match slot_values missing slot {missing_slots[0]}"
                )

    if errors:
        print("dataset validation failed:")
        for error in errors:
            print(f"  - {error}")
        sys.exit(1)

    print(
        f"linked validation passed for {len(service_cards)} service card(s) and {len(benchmark_items)} benchmark item(s)"
    )


if __name__ == "__main__":
    main()
