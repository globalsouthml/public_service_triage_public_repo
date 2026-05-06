#!/usr/bin/env python3

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


LANGUAGE_OUTPUTS = {
    "Sinhala": {
        "stub": "data/pilot/pilot_items.en_reference.si_stub.jsonl",
        "sheet": "data/pilot/pilot_items.en_reference.si_sheet.csv",
    },
    "Tamil": {
        "stub": "data/pilot/pilot_items.en_reference.ta_stub.jsonl",
        "sheet": "data/pilot/pilot_items.en_reference.ta_sheet.csv",
    },
}


def run(cmd):
    subprocess.run(cmd, cwd=ROOT, check=True)


def main():
    benchmark_rel = "data/pilot/pilot_items.en_reference_authored_draft.jsonl"

    for language, outputs in LANGUAGE_OUTPUTS.items():
        run(
            [
                sys.executable,
                "scripts/create_localization_stubs.py",
                "--input",
                benchmark_rel,
                "--output",
                outputs["stub"],
                "--target-language",
                language,
            ]
        )
        run(
            [
                sys.executable,
                "scripts/export_localization_sheet.py",
                "--input",
                outputs["stub"],
                "--output",
                outputs["sheet"],
            ]
        )
        run(
            [
                sys.executable,
                "scripts/validate_records.py",
                "--kind",
                "benchmark_items",
                "--path",
                outputs["stub"],
            ]
        )
        print(f"{language}: {outputs['stub']}")
        print(f"{language}: {outputs['sheet']}")


if __name__ == "__main__":
    main()
