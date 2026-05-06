#!/usr/bin/env python3

import json
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "results" / "collaborator_packets" / "scaleup_multilingual_review"


PACKET_FILES = {
    "sinhala": [
        "data/pilot/pilot_items.en_reference.si_stub.jsonl",
        "data/pilot/pilot_items.en_reference.si_sheet.csv",
    ],
    "tamil": [
        "data/pilot/pilot_items.en_reference.ta_stub.jsonl",
        "data/pilot/pilot_items.en_reference.ta_sheet.csv",
    ],
    "swahili": [
        "data/pilot/pilot_items.tz_sw_reference_stub.jsonl",
        "data/pilot/pilot_items.tz_sw_reference_sheet.csv",
    ],
    "shared_notes": [
        "notes/localization_workflow.md",
        "notes/english_reference_workflow.md",
        "notes/tanzania_english_reference_workflow.md",
        "notes/swahili_tanzania_scope.md",
        "notes/evaluation_protocol.md",
    ],
}


README_TEXT = """# Scale-Up Multilingual Review Packet

This packet is the handoff bundle for the larger verified benchmark round.

Goal:
- move from the original 12-item multilingual pilots to 30-item expansion sheets
- keep the same triage logic:
  - answer
  - ask exactly one missing fact
  - escalate unsupported or out-of-scope cases

Included language packets:
- Sinhala: 30-item Sri Lanka expansion sheet
- Tamil: 30-item Sri Lanka expansion sheet
- Swahili: 30-item Tanzania expansion sheet

What collaborators should edit:
- the `*.sheet.csv` files are the main editing surface
- the paired `*.stub.jsonl` files are reference-only logic anchors

What each collaborator should do:
1. localize the user query into natural citizen-facing language
2. localize the short official evidence snippets
3. preserve the existing action logic
4. preserve trap-sensitive official terms where marked
5. fill the review columns after a second check if possible

Key fields in the CSV:
- `query_localized`
- `evidence_1_localized`, `evidence_2_localized`
- `review_action_ok`
- `review_slot_logic_ok`
- `review_trap_preserved`
- `review_comments`

Important rule:
- do not make the localized query more informative than the English source
- if the English source hides one required fact, the localized version must also hide exactly one required fact

Suggested assignment:
- one first-pass native localizer per language
- one second reader for verification per language

After a sheet comes back:
- import with `scripts/import_localization_sheet.py`
- validate with `scripts/validate_records.py`
- validate linking with `scripts/validate_dataset.py`
"""


def copy_into_packet(relative_path):
    src = ROOT / relative_path
    dst = OUTPUT_DIR / relative_path
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    return {
        "source": relative_path,
        "copied_to": str(dst.relative_to(OUTPUT_DIR)),
        "bytes": src.stat().st_size,
    }


def main():
    if OUTPUT_DIR.exists():
        shutil.rmtree(OUTPUT_DIR)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    manifest = {}
    for group, paths in PACKET_FILES.items():
        manifest[group] = [copy_into_packet(path) for path in paths]

    (OUTPUT_DIR / "README.md").write_text(README_TEXT, encoding="utf-8")
    (OUTPUT_DIR / "packet_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(
        json.dumps(
            {
                "output_dir": str(OUTPUT_DIR),
                "groups": {group: len(entries) for group, entries in manifest.items()},
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
