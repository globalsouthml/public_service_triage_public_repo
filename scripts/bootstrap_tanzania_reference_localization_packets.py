#!/usr/bin/env python3

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run(cmd):
    subprocess.run(cmd, cwd=ROOT, check=True)


def main():
    benchmark_rel = "data/pilot/pilot_items.tz_en_reference_authored_draft.jsonl"
    stub_rel = "data/pilot/pilot_items.tz_sw_reference_stub.jsonl"
    sheet_rel = "data/pilot/pilot_items.tz_sw_reference_sheet.csv"

    run(
        [
            sys.executable,
            "scripts/create_localization_stubs.py",
            "--input",
            benchmark_rel,
            "--output",
            stub_rel,
            "--target-language",
            "Swahili",
        ]
    )
    run(
        [
            sys.executable,
            "scripts/export_localization_sheet.py",
            "--input",
            stub_rel,
            "--output",
            sheet_rel,
        ]
    )
    run(
        [
            sys.executable,
            "scripts/validate_records.py",
            "--kind",
            "benchmark_items",
            "--path",
            stub_rel,
        ]
    )

    print(f"Swahili: {stub_rel}")
    print(f"Swahili: {sheet_rel}")


if __name__ == "__main__":
    main()
