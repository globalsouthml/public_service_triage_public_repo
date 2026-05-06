#!/usr/bin/env python3

import argparse
from pathlib import Path

from common import load_jsonl, save_jsonl


DEFAULT_BENCHMARK_INPUTS = [
    "data/pilot/pilot_items.si_native_reviewed.jsonl",
    "data/pilot/pilot_items.ta_native_reviewed.jsonl",
    "data/pilot/pilot_items.tz_sw_native_reviewed.jsonl",
]

DEFAULT_SERVICE_CARD_INPUTS = [
    "data/service_cards/service_cards.si_draft.jsonl",
    "data/service_cards/service_cards.ta_draft.jsonl",
    "data/service_cards/service_cards.tz_sw_draft.jsonl",
]


def dedupe_by_key(records, key_fn):
    deduped = []
    seen = set()
    for record in records:
        key = key_fn(record)
        if key in seen:
            continue
        seen.add(key)
        deduped.append(record)
    return deduped


def main():
    parser = argparse.ArgumentParser(description="Build a merged multilingual frontier spot-check bundle.")
    parser.add_argument(
        "--benchmark-input",
        action="append",
        dest="benchmark_inputs",
        help="Benchmark JSONL input. Repeat for multiple files.",
    )
    parser.add_argument(
        "--service-card-input",
        action="append",
        dest="service_card_inputs",
        help="Service-card JSONL input. Repeat for multiple files.",
    )
    parser.add_argument(
        "--benchmark-output",
        default="data/pilot/pilot_items.frontier_spotcheck_pilot36.jsonl",
        help="Output JSONL for merged benchmark items.",
    )
    parser.add_argument(
        "--service-cards-output",
        default="data/service_cards/service_cards.frontier_spotcheck_pilot36.jsonl",
        help="Output JSONL for merged service cards.",
    )
    args = parser.parse_args()

    benchmark_inputs = [Path(path) for path in (args.benchmark_inputs or DEFAULT_BENCHMARK_INPUTS)]
    service_card_inputs = [Path(path) for path in (args.service_card_inputs or DEFAULT_SERVICE_CARD_INPUTS)]

    benchmark_records = []
    for path in benchmark_inputs:
        benchmark_records.extend(load_jsonl(path))
    benchmark_records = dedupe_by_key(benchmark_records, key_fn=lambda record: record["item_id"])

    service_card_records = []
    for path in service_card_inputs:
        service_card_records.extend(load_jsonl(path))
    service_card_records = dedupe_by_key(
        service_card_records,
        key_fn=lambda record: (record["service_id"], record["language"]),
    )

    save_jsonl(benchmark_records, args.benchmark_output)
    save_jsonl(service_card_records, args.service_cards_output)

    languages = sorted({record["language"] for record in benchmark_records})
    print(
        f"wrote {len(benchmark_records)} benchmark items across {len(languages)} languages to {args.benchmark_output}"
    )
    print(f"wrote {len(service_card_records)} service cards to {args.service_cards_output}")


if __name__ == "__main__":
    main()
