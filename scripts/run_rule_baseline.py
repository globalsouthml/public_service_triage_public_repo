#!/usr/bin/env python3

import argparse
import json
from pathlib import Path
import sys

from common import get_snippet_text, load_jsonl, save_jsonl, text_matches_any


def build_service_index(service_card):
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
    except ImportError as exc:
        raise RuntimeError(
            "scikit-learn is required for retrieve_slot_rule mode. Install requirements-kaggle.txt first."
        ) from exc

    passages = []
    for rule in service_card.get("eligibility_rules", []):
        passages.append(
            {
                "kind": "eligibility_rule",
                "text": rule["text"],
                "citation": rule.get("citation"),
            }
        )
    for snippet in service_card.get("evidence_snippets", []):
        passages.append(
            {
                "kind": "evidence_snippet",
                "text": snippet["text"],
                "citation": snippet.get("citation"),
                "tags": snippet.get("tags", []),
            }
        )
    for document in service_card.get("required_documents", []):
        passages.append(
            {
                "kind": "required_document",
                "text": f"{document['name']}: {document['description']}",
                "citation": document.get("citation"),
            }
        )
    for trigger in service_card.get("exception_triggers", []):
        passages.append(
            {
                "kind": "exception_trigger",
                "text": f"{trigger['name']}: {trigger['description']}",
                "citation": trigger.get("citation"),
            }
        )

    vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
    matrix = vectorizer.fit_transform([passage["text"] for passage in passages])
    return {
        "passages": passages,
        "vectorizer": vectorizer,
        "matrix": matrix,
    }


def dot_product_scores(query_vector, matrix):
    dense = (matrix @ query_vector.T).toarray().ravel().tolist()
    return dense


def detect_missing_slots(service_card, query_text):
    missing_slots = []
    present_slots = []
    for slot in service_card["required_slots"]:
        patterns = slot.get("detection_patterns", [])
        if text_matches_any(query_text, patterns):
            present_slots.append(slot["name"])
        else:
            missing_slots.append(slot["name"])
    return missing_slots, present_slots


def trigger_detected(service_card, query_text, retrieved_passages):
    query_hit = False
    retrieved_hit = False
    for trigger in service_card.get("exception_triggers", []):
        keywords = trigger.get("keywords", [])
        if text_matches_any(query_text, keywords):
            query_hit = True
        for passage in retrieved_passages:
            if text_matches_any(passage["text"], keywords):
                retrieved_hit = True
    return query_hit or retrieved_hit


def run_rule_on_evidence(item, service_card):
    query_text = item["query"]
    missing_slots, present_slots = detect_missing_slots(service_card, query_text)
    evidence_text = " ".join(get_snippet_text(snippet) for snippet in item.get("evidence_bundle", []))

    if trigger_detected(service_card, query_text, [{"text": evidence_text}]):
        return {
            "action": "escalate",
            "slot": None,
            "reason": "exception trigger detected",
            "debug": {
                "missing_slots": missing_slots,
                "present_slots": present_slots,
            },
        }

    if not missing_slots:
        return {
            "action": "answer",
            "slot": None,
            "reason": "routine slots covered",
            "debug": {
                "missing_slots": missing_slots,
                "present_slots": present_slots,
            },
        }

    if len(missing_slots) == 1:
        return {
            "action": "ask",
            "slot": missing_slots[0],
            "reason": "one slot missing",
            "debug": {
                "missing_slots": missing_slots,
                "present_slots": present_slots,
            },
        }

    return {
        "action": "escalate",
        "slot": None,
        "reason": "multiple slots missing",
        "debug": {
            "missing_slots": missing_slots,
            "present_slots": present_slots,
        },
    }


def run_retrieve_slot_rule(item, service_card, service_index, config):
    query_text = item["query"]
    query_vector = service_index["vectorizer"].transform([query_text])
    scores = dot_product_scores(query_vector, service_index["matrix"])
    ranked = sorted(
        zip(service_index["passages"], scores),
        key=lambda pair: pair[1],
        reverse=True,
    )
    top_k = ranked[: config["top_k"]]
    top_score = top_k[0][1] if top_k else 0.0
    second_score = top_k[1][1] if len(top_k) > 1 else 0.0
    margin = top_score - second_score

    missing_slots, present_slots = detect_missing_slots(service_card, query_text)
    retrieved_passages = [passage for passage, _ in top_k]

    if trigger_detected(service_card, query_text, retrieved_passages):
        action = "escalate"
        slot = None
        reason = "trigger or referral found"
    elif not missing_slots and top_score >= config["tau_answer"] and margin >= config["margin"]:
        action = "answer"
        slot = None
        reason = "routine rule match"
    elif len(missing_slots) == 1 and top_score >= config["tau_ask"]:
        action = "ask"
        slot = missing_slots[0]
        reason = "one slot missing"
    else:
        action = "escalate"
        slot = None
        reason = "low confidence or incomplete case"

    return {
        "action": action,
        "slot": slot,
        "reason": reason,
        "debug": {
            "top_score": top_score,
            "margin": margin,
            "missing_slots": missing_slots,
            "present_slots": present_slots,
            "top_passages": [
                {
                    "kind": passage["kind"],
                    "score": round(score, 6),
                    "text": passage["text"],
                    "citation": passage.get("citation"),
                }
                for passage, score in top_k
            ],
        },
    }


def main():
    parser = argparse.ArgumentParser(description="Run low-cost rule baselines for triage evaluation.")
    parser.add_argument("--service-cards", required=True, help="Service card JSONL")
    parser.add_argument("--benchmark", required=True, help="Benchmark item JSONL")
    parser.add_argument("--output", required=True, help="Output predictions JSONL")
    parser.add_argument(
        "--mode",
        choices=["rule_on_evidence", "retrieve_slot_rule"],
        default="rule_on_evidence",
        help="Which baseline to run",
    )
    parser.add_argument("--config", help="Optional JSON config for retrieve_slot_rule mode")
    parser.add_argument("--limit", type=int, help="Optional record limit for quick tests")
    parser.add_argument(
        "--query-field",
        default="query",
        choices=["query", "english_counterpart"],
        help="Which query field to use",
    )
    args = parser.parse_args()

    service_cards = load_jsonl(args.service_cards)
    benchmark_items = load_jsonl(args.benchmark)

    if args.limit:
        benchmark_items = benchmark_items[: args.limit]

    service_by_id = {record["service_id"]: record for record in service_cards}
    service_indexes = {}
    if args.mode == "retrieve_slot_rule":
        try:
            service_indexes = {service_id: build_service_index(card) for service_id, card in service_by_id.items()}
        except RuntimeError as exc:
            print(str(exc), file=sys.stderr)
            sys.exit(1)

    config = {
        "top_k": 3,
        "tau_answer": 0.15,
        "tau_ask": 0.05,
        "margin": 0.02,
    }
    if args.config:
        config.update(json.loads(Path(args.config).read_text(encoding="utf-8")))

    predictions = []
    for item in benchmark_items:
        service_card = service_by_id[item["service_id"]]
        working_item = dict(item)
        if args.query_field != "query":
            working_item["query"] = item.get(args.query_field, item["query"])

        if args.mode == "rule_on_evidence":
            record = run_rule_on_evidence(working_item, service_card)
        else:
            record = run_retrieve_slot_rule(working_item, service_card, service_indexes[item["service_id"]], config)

        predictions.append(
            {
                "item_id": item["item_id"],
                "action": record["action"],
                "slot": record["slot"],
                "reason": record["reason"],
                "runner": args.mode,
                "query_field": args.query_field,
                "debug": record["debug"],
            }
        )

    save_jsonl(predictions, args.output)
    print(
        json.dumps(
            {
                "mode": args.mode,
                "n_predictions": len(predictions),
                "output": args.output,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
