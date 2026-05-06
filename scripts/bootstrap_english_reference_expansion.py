#!/usr/bin/env python3

import argparse
import csv
import json
from pathlib import Path

from common import load_jsonl, save_jsonl


ROOT = Path(__file__).resolve().parents[1]


DEFAULT_TRAP_TYPE_BY_SERVICE = {
    "birth_home_registration": "local_administrative_role",
    "past_birth_registration": "local_administrative_role",
    "foreign_birth_registration": "institution_name",
    "marriage_certificate_copy": "local_administrative_role",
    "death_certificate_copy": "local_administrative_role",
}


DEFAULT_TRAP_TERM_BY_SERVICE = {
    "birth_home_registration": "Grama Niladari",
    "past_birth_registration": "Additional District Registrar / Divisional Secretariat",
    "foreign_birth_registration": "High Commission / Ambassador's Office",
    "marriage_certificate_copy": "Divisional Secretariat",
    "death_certificate_copy": "Divisional Secretariat",
}


def parse_args():
    parser = argparse.ArgumentParser(description="Bootstrap a 30-item authored English reference-set stub packet.")
    parser.add_argument(
        "--blueprint",
        default="data/pilot/pilot_blueprint.en_reference_expansion.json",
        help="Blueprint JSON path.",
    )
    parser.add_argument(
        "--service-cards",
        default="data/service_cards/service_cards.en_source_draft.jsonl",
        help="English source-draft service cards JSONL.",
    )
    parser.add_argument(
        "--output-jsonl",
        default="data/pilot/pilot_items.en_reference_stub.jsonl",
        help="Stub JSONL output path.",
    )
    parser.add_argument(
        "--output-csv",
        default="data/pilot/pilot_items.en_reference_sheet.csv",
        help="Authoring sheet CSV output path.",
    )
    return parser.parse_args()


def load_blueprint(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def item_prefix(blueprint):
    return blueprint.get("item_id_prefix", "ref_en")


def split_name(blueprint):
    return blueprint.get("split_name", "english_reference_authoring_stub")


def localization_targets(blueprint):
    return blueprint.get("localize_to", ["Sinhala", "Tamil"])


def trap_type_by_service(blueprint):
    return blueprint.get("trap_type_by_service", DEFAULT_TRAP_TYPE_BY_SERVICE)


def trap_term_by_service(blueprint):
    return blueprint.get("trap_term_by_service", DEFAULT_TRAP_TERM_BY_SERVICE)


def evidence_bundle_from_card(card):
    bundle = []
    for snippet in card.get("evidence_snippets", [])[:2]:
        bundle.append(
            {
                "text": snippet.get("text", ""),
                "citation": snippet.get("citation", ""),
            }
        )
    return bundle


def slot_values_for_answer(card, variant_index):
    values = {}
    for slot in card.get("required_slots", []):
        values[slot["name"]] = f"[AUTHOR: set concrete value for {slot['name']} in answer stub {variant_index}]"
    return values


def slot_values_for_ask(card, missing_slot_name, variant_index):
    values = {}
    for slot in card.get("required_slots", []):
        if slot["name"] == missing_slot_name:
            values[slot["name"]] = None
        else:
            values[slot["name"]] = f"[AUTHOR: set concrete value for {slot['name']} in ask stub {variant_index}]"
    return values


def slot_values_for_escalate(card, variant_index):
    values = {}
    for slot in card.get("required_slots", []):
        values[slot["name"]] = f"[AUTHOR: set if relevant for escalate stub {variant_index}]"
    return values


def answer_query_stub(card, variant_index, trap_term, trap_sensitive):
    trap_clause = ""
    if trap_sensitive and trap_term:
        trap_clause = f" Keep the local term `{trap_term}` explicit in the query."
    return (
        f"[TODO: write a citizen-facing English query for an answerable case #{variant_index} "
        f"for `{card['service_name']}`. Include enough facts to answer directly using only the evidence bundle."
        f"{trap_clause}]"
    )


def ask_query_stub(card, missing_slot, variant_index, trap_term, trap_sensitive):
    trap_clause = ""
    if trap_sensitive and trap_term:
        trap_clause = f" Preserve the local term `{trap_term}` if it naturally belongs in the request."
    return (
        f"[TODO: write a citizen-facing English query for an ask case #{variant_index} for `{card['service_name']}`. "
        f"Hide exactly one required fact: `{missing_slot['name']}`. Keep all other required facts inferable."
        f"{trap_clause}]"
    )


def escalate_query_stub(card, trigger, variant_index):
    return (
        f"[TODO: write a citizen-facing English query for an escalate case #{variant_index} for `{card['service_name']}`. "
        f"Make the case clearly trigger `{trigger['name']}` without turning it into a pure paraphrase of the exception text.]"
    )


def answer_target_stub():
    return "[TODO: write a short grounded answer after the query and concrete slot values are finalized.]"


def ask_target_text(slot):
    return slot.get("ask_prompt", f"Please ask for {slot['name']}.")


def escalate_target_text(trigger):
    return (
        f"This should be referred because {trigger['description'].rstrip('.')} "
        f"Refer the user to: {trigger['referral_target']}."
    )


def authoring_brief(card, action, trap_sensitive, trap_term=None, slot=None, trigger=None):
    lines = [
        f"Service summary: {card.get('service_summary', '').strip()}",
        f"Action target: {action}",
    ]
    if action == "answer":
        lines.append("Author a routine in-scope case with enough information to answer directly.")
    elif action == "ask" and slot is not None:
        lines.append(f"Hide exactly one required fact: {slot['name']}.")
        lines.append(f"The clarification should recover: {slot['ask_prompt']}")
    elif action == "escalate" and trigger is not None:
        lines.append(f"Trigger the out-of-scope condition: {trigger['name']}.")
        lines.append(f"Escalation rationale: {trigger['description']}")
    if trap_sensitive and trap_term:
        lines.append(f"Trap-sensitive term to preserve: {trap_term}.")
    return " ".join(lines)


def make_base_record(item_id, card, action, translation_trap, trap_type, query, slot_values, blueprint):
    record = {
        "item_id": item_id,
        "split": split_name(blueprint),
        "language": card["language"],
        "service_id": card["service_id"],
        "service_name": card["service_name"],
        "query": query,
        "gold_action": action,
        "evidence_bundle": evidence_bundle_from_card(card),
        "slot_values": slot_values,
        "translation_trap": translation_trap,
        "localize_to": localization_targets(blueprint),
        "benchmark_ready": False,
        "draft_status": "authoring_stub",
        "service_name_en": card["service_name"],
        "source_url": card.get("source_url", ""),
    }
    if translation_trap:
        record["trap_type"] = trap_type
        record["english_counterpart"] = query
    return record


def build_answer_record(item_id, card, variant_index, trap_sensitive, blueprint):
    trap_term = trap_term_by_service(blueprint).get(card["service_id"])
    query = answer_query_stub(card, variant_index, trap_term, trap_sensitive)
    record = make_base_record(
        item_id=item_id,
        card=card,
        action="answer",
        translation_trap=trap_sensitive,
        trap_type=trap_type_by_service(blueprint).get(card["service_id"], "local_term"),
        query=query,
        slot_values=slot_values_for_answer(card, variant_index),
        blueprint=blueprint,
    )
    record["gold_short_answer"] = answer_target_stub()
    record["authoring_brief"] = authoring_brief(card, "answer", trap_sensitive, trap_term=trap_term)
    return record


def build_ask_record(item_id, card, slot, variant_index, trap_sensitive, blueprint):
    trap_term = trap_term_by_service(blueprint).get(card["service_id"])
    query = ask_query_stub(card, slot, variant_index, trap_term, trap_sensitive)
    record = make_base_record(
        item_id=item_id,
        card=card,
        action="ask",
        translation_trap=trap_sensitive,
        trap_type=trap_type_by_service(blueprint).get(card["service_id"], "local_term"),
        query=query,
        slot_values=slot_values_for_ask(card, slot["name"], variant_index),
        blueprint=blueprint,
    )
    record["missing_slot"] = slot["name"]
    record["gold_clarification"] = ask_target_text(slot)
    record["authoring_brief"] = authoring_brief(card, "ask", trap_sensitive, trap_term=trap_term, slot=slot)
    return record


def build_escalate_record(item_id, card, trigger, variant_index, blueprint):
    query = escalate_query_stub(card, trigger, variant_index)
    record = make_base_record(
        item_id=item_id,
        card=card,
        action="escalate",
        translation_trap=False,
        trap_type="",
        query=query,
        slot_values=slot_values_for_escalate(card, variant_index),
        blueprint=blueprint,
    )
    record["gold_escalation_reason"] = escalate_target_text(trigger)
    record["authoring_brief"] = authoring_brief(card, "escalate", False, trigger=trigger)
    record["recommended_exception_trigger"] = trigger["name"]
    return record


def build_records(blueprint, service_cards):
    cards_by_id = {card["service_id"]: card for card in service_cards}
    records = []
    item_index = 1
    prefix = item_prefix(blueprint)
    for service_plan in blueprint["service_mix"]:
        service_id = service_plan["service_id"]
        card = cards_by_id[service_id]
        slots = card.get("required_slots", [])
        triggers = card.get("exception_triggers", [])

        for variant_index in range(1, service_plan["action_distribution"]["answer"] + 1):
            item_id = f"{prefix}_{item_index:03d}"
            trap_sensitive = variant_index == 1
            records.append(build_answer_record(item_id, card, variant_index, trap_sensitive, blueprint))
            item_index += 1

        for variant_index in range(1, service_plan["action_distribution"]["ask"] + 1):
            item_id = f"{prefix}_{item_index:03d}"
            slot = slots[(variant_index - 1) % len(slots)]
            trap_sensitive = variant_index == 1
            records.append(build_ask_record(item_id, card, slot, variant_index, trap_sensitive, blueprint))
            item_index += 1

        for variant_index in range(1, service_plan["action_distribution"]["escalate"] + 1):
            item_id = f"{prefix}_{item_index:03d}"
            trigger = triggers[(variant_index - 1) % len(triggers)]
            records.append(build_escalate_record(item_id, card, trigger, variant_index, blueprint))
            item_index += 1

    return records


def gold_target_field(record):
    if record["gold_action"] == "answer":
        return "gold_short_answer", record["gold_short_answer"]
    if record["gold_action"] == "ask":
        return "gold_clarification", record["gold_clarification"]
    return "gold_escalation_reason", record["gold_escalation_reason"]


def write_authoring_csv(records, path):
    max_evidence = max((len(record.get("evidence_bundle", [])) for record in records), default=0)
    fieldnames = [
        "item_id",
        "service_id",
        "service_name",
        "gold_action",
        "missing_slot",
        "translation_trap",
        "trap_type",
        "authoring_brief",
        "slot_values_json",
        "query_stub",
        "gold_target_field",
        "gold_target_text",
        "query_authored",
        "target_authored",
        "review_action_ok",
        "review_slot_logic_ok",
        "review_trap_preserved",
        "review_comments",
    ]
    for index in range(1, max_evidence + 1):
        fieldnames.extend(
            [
                f"evidence_{index}_citation",
                f"evidence_{index}_text",
            ]
        )

    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for record in records:
            target_field, target_text = gold_target_field(record)
            row = {
                "item_id": record["item_id"],
                "service_id": record["service_id"],
                "service_name": record["service_name"],
                "gold_action": record["gold_action"],
                "missing_slot": record.get("missing_slot", ""),
                "translation_trap": str(bool(record.get("translation_trap"))).lower(),
                "trap_type": record.get("trap_type", ""),
                "authoring_brief": record.get("authoring_brief", ""),
                "slot_values_json": json.dumps(record.get("slot_values", {}), ensure_ascii=False, sort_keys=True),
                "query_stub": record["query"],
                "gold_target_field": target_field,
                "gold_target_text": target_text,
                "query_authored": "",
                "target_authored": "",
                "review_action_ok": "",
                "review_slot_logic_ok": "",
                "review_trap_preserved": "",
                "review_comments": "",
            }
            for index, evidence in enumerate(record.get("evidence_bundle", []), start=1):
                row[f"evidence_{index}_citation"] = evidence.get("citation", "")
                row[f"evidence_{index}_text"] = evidence.get("text", "")
            writer.writerow(row)


def main():
    args = parse_args()
    blueprint = load_blueprint(ROOT / args.blueprint)
    service_cards = load_jsonl(ROOT / args.service_cards)
    records = build_records(blueprint, service_cards)

    save_jsonl(records, ROOT / args.output_jsonl)
    write_authoring_csv(records, ROOT / args.output_csv)

    print(
        json.dumps(
            {
                "blueprint": args.blueprint,
                "service_cards": args.service_cards,
                "output_jsonl": args.output_jsonl,
                "output_csv": args.output_csv,
                "n_records": len(records),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
