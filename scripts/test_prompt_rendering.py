#!/usr/bin/env python3

import argparse
import json
import sys
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.append(str(SCRIPT_DIR))

from run_local_model import build_messages  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description="Smoke-test multilingual prompt rendering with Sinhala and Tamil fixtures.")
    parser.add_argument(
        "--fixture",
        default="templates/prompt_render_multilingual.sample.json",
        help="Fixture JSON containing service_cards and items.",
    )
    parser.add_argument(
        "--prompt-template",
        default="prompts/action_only_constrained_slots.txt",
        help="Prompt template to render.",
    )
    args = parser.parse_args()

    root = SCRIPT_DIR.parent
    fixture = json.loads((root / args.fixture).read_text(encoding="utf-8"))
    prompt_template = (root / args.prompt_template).read_text(encoding="utf-8")

    service_card_by_key = {}
    service_card_by_id = {}
    for card in fixture["service_cards"]:
        service_card_by_key[(card["service_id"], card["language"])] = card
        service_card_by_id.setdefault(card["service_id"], card)

    results = []
    for item in fixture["items"]:
        messages = build_messages(item, prompt_template, service_card_by_key, service_card_by_id)
        prompt = messages[1]["content"]

        assert item["query"] in prompt, f"query missing for {item['item_id']}"
        for evidence in item["evidence_bundle"]:
            assert evidence["text"] in prompt, f"evidence missing for {item['item_id']}"
        assert item["service_name"] in prompt, f"service name missing for {item['item_id']}"
        assert item["language"] in prompt, f"language missing for {item['item_id']}"
        assert '{"action":"answer|ask|escalate"' in prompt, "json schema example missing"
        assert "{service_name}" not in prompt, "unreplaced service_name placeholder"
        assert "{language}" not in prompt, "unreplaced language placeholder"
        assert "{query}" not in prompt, "unreplaced query placeholder"
        assert "{evidence}" not in prompt, "unreplaced evidence placeholder"
        assert "{slot_options}" not in prompt, "unreplaced slot_options placeholder"
        assert "- null: use when action is answer or escalate" in prompt, "null slot option missing"

        slot_names = [slot["name"] for slot in service_card_by_key[(item["service_id"], item["language"])]["required_slots"]]
        for slot_name in slot_names:
            assert f"- {slot_name}:" in prompt, f"slot option {slot_name} missing for {item['item_id']}"

        results.append(
            {
                "item_id": item["item_id"],
                "language": item["language"],
                "n_slot_options": len(slot_names) + 1,
                "n_evidence_snippets": len(item["evidence_bundle"]),
            }
        )

    print(
        json.dumps(
            {
                "status": "ok",
                "fixture": args.fixture,
                "prompt_template": args.prompt_template,
                "n_items": len(results),
                "items": results,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
