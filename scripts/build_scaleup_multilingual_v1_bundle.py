#!/usr/bin/env python3

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run(cmd):
    subprocess.run(cmd, cwd=ROOT, check=True)


def main():
    run(
        [
            sys.executable,
            "scripts/build_frontier_spotcheck_bundle.py",
            "--benchmark-input",
            "data/pilot/pilot_items.en_reference.si_native_reviewed_draft.jsonl",
            "--benchmark-input",
            "data/pilot/pilot_items.en_reference.ta_native_reviewed_draft.jsonl",
            "--benchmark-input",
            "data/pilot/pilot_items.tz_sw_reference_native_reviewed_draft.jsonl",
            "--service-card-input",
            "data/service_cards/service_cards.si_draft.jsonl",
            "--service-card-input",
            "data/service_cards/service_cards.ta_draft.jsonl",
            "--service-card-input",
            "data/service_cards/service_cards.tz_sw_draft.jsonl",
            "--benchmark-output",
            "data/pilot/pilot_items.scaleup_multilingual_v1.jsonl",
            "--service-cards-output",
            "data/service_cards/service_cards.scaleup_multilingual_v1.jsonl",
        ]
    )
    run(
        [
            sys.executable,
            "scripts/validate_records.py",
            "--kind",
            "benchmark_items",
            "--path",
            "data/pilot/pilot_items.scaleup_multilingual_v1.jsonl",
        ]
    )
    run(
        [
            sys.executable,
            "scripts/validate_records.py",
            "--kind",
            "service_cards",
            "--path",
            "data/service_cards/service_cards.scaleup_multilingual_v1.jsonl",
        ]
    )
    run(
        [
            sys.executable,
            "scripts/validate_dataset.py",
            "--service-cards",
            "data/service_cards/service_cards.scaleup_multilingual_v1.jsonl",
            "--benchmark",
            "data/pilot/pilot_items.scaleup_multilingual_v1.jsonl",
        ]
    )


if __name__ == "__main__":
    main()
