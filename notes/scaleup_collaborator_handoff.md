# Scale-Up Collaborator Handoff

## Goal

Get first-pass localization and second-reader verification for the larger multilingual expansion packets:

- 30 Sinhala items
- 30 Tamil items
- 30 Swahili items

## Files To Share

- Sinhala:
  - `data/pilot/pilot_items.en_reference.si_stub.jsonl`
  - `data/pilot/pilot_items.en_reference.si_sheet.csv`
- Tamil:
  - `data/pilot/pilot_items.en_reference.ta_stub.jsonl`
  - `data/pilot/pilot_items.en_reference.ta_sheet.csv`
- Swahili:
  - `data/pilot/pilot_items.tz_sw_reference_stub.jsonl`
  - `data/pilot/pilot_items.tz_sw_reference_sheet.csv`
- Shared notes:
  - `notes/localization_workflow.md`
  - `notes/english_reference_workflow.md`
  - `notes/tanzania_english_reference_workflow.md`
  - `notes/evaluation_protocol.md`

## What To Ask Each Reader

- Can you localize the query into natural citizen-facing language without changing the underlying triage logic?
- Can you localize the short official evidence snippets faithfully?
- Can you preserve trap-sensitive official terms where marked?
- Can you avoid accidentally answering an `ask` item by adding a missing fact?
- Can you do a second pass to verify:
  - `gold_action`
  - `missing_slot`
  - trap preservation

## Success Condition

- all three 30-item sheets returned
- each sheet has:
  - localized queries
  - localized evidence snippets
  - review columns completed or explicitly marked for separate verifier follow-up

## Why This Round Matters

- This is the bridge from the pilot benchmark to the larger verified multilingual benchmark.
- Once these sheets are reviewed and imported, the reduced model suite can run on a substantially stronger benchmark than the original 12-item pilots.
