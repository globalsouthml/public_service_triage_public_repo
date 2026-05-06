# Collaborator Handoff

## Goal

Get first-pass localization and second-reader verification for the Sinhala and Tamil pilot packets.

## Files To Share

- `data/pilot/pilot_items.si_stub.jsonl`
- `data/pilot/pilot_items.ta_stub.jsonl`
- `data/pilot/pilot_items.si_sheet.csv`
- `data/pilot/pilot_items.ta_sheet.csv`
- `data/pilot/pilot_items.si_review_sheet.csv`
- `data/pilot/pilot_items.ta_review_sheet.csv`
- `notes/localization_workflow.md`
- `notes/evaluation_protocol.md`

## What To Ask Each Reader

- Can you localize 12 pilot items into natural citizen-facing language?
- Can you preserve the existing `gold_action` logic without making the query more informative?
- Can you keep administrative terms such as `Grama Niladari`, `Divisional Secretariat`, `Additional District Registrar`, and `High Commission` in a locally faithful way?
- Can you do a second pass to verify action label, missing-slot logic, and whether any translation trap was erased?
- What is your availability window for a first pass and a verification pass?

## Minimum Confirmation Needed Today

- one confirmed Sinhala reader
- one confirmed Tamil reader
- a rough completion window for both

## Gate 2 Pivot Rule

If two-language authoring is not confirmed by `2026-04-22`, pivot to:
- one language as the main benchmark language
- English counterparts for translation-trap analysis
- no further waiting before running the pilot

## What Success Looks Like

- 12 Sinhala pilot items localized
- 12 Tamil pilot items localized
- each item checked by a second reader for:
  - `gold_action`
  - `missing_slot`
  - translation-trap preservation

## Recommended Share Format

- Prefer the prefilled review CSV sheets over raw JSONL for collaborator editing.
- Keep the JSONL stubs as the gold-logic reference, not the primary editing surface.
