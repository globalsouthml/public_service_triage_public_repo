# English Reference Workflow

## Goal

Expand the authored English reference set from the original 12-item seed to a 30-item authoring packet before scaling multilingual review.

## Files

- Blueprint: `data/pilot/pilot_blueprint.en_reference_expansion.json`
- Source service cards: `data/service_cards/service_cards.en_source_draft.jsonl`
- Bootstrap script: `scripts/bootstrap_english_reference_expansion.py`
- Import script: `scripts/import_english_reference_sheet.py`
- Localization packet bootstrap: `scripts/bootstrap_english_reference_localization_packets.py`
- Stub JSONL: `data/pilot/pilot_items.en_reference_stub.jsonl`
- Authoring sheet: `data/pilot/pilot_items.en_reference_sheet.csv`
- Authored draft JSONL: `data/pilot/pilot_items.en_reference_authored_draft.jsonl`
- Sinhala localization stub JSONL: `data/pilot/pilot_items.en_reference.si_stub.jsonl`
- Tamil localization stub JSONL: `data/pilot/pilot_items.en_reference.ta_stub.jsonl`
- Sinhala collaborator sheet: `data/pilot/pilot_items.en_reference.si_sheet.csv`
- Tamil collaborator sheet: `data/pilot/pilot_items.en_reference.ta_sheet.csv`
- Prompt protocol: `notes/evaluation_protocol.md`

## Intended Use

This packet is not yet a runnable benchmark.

It is an authoring scaffold that preserves:

- target action balance
- one-missing-slot logic for `ask`
- explicit out-of-scope or unsupported triggers for `escalate`
- evidence snippets copied from the current English source-grounded service cards

## Rules

- Keep the frozen prompt in mind:
  - `prompts/action_only_constrained_slots.txt`
- For `answer` items:
  - write a routine citizen-facing query with enough information to answer directly
- For `ask` items:
  - hide exactly one required slot
  - do not accidentally hide two facts
- For `escalate` items:
  - trigger one explicit exception or unsupported condition from the service card
  - do not turn the query into a vague complaint with no procedural anchor
- Preserve local administrative terms when the stub marks the item as trap-sensitive

## Suggested Workflow

1. Run the bootstrap script.
2. Fill `query_authored` and `target_authored` in the CSV.
3. Update `slot_values_json` with concrete values or `null` where appropriate.
4. Import the sheet back into JSONL:
   - `python scripts/import_english_reference_sheet.py --stub-input data/pilot/pilot_items.en_reference_stub.jsonl --sheet-input data/pilot/pilot_items.en_reference_sheet.csv --output data/pilot/pilot_items.en_reference_authored_draft.jsonl`
5. Validate the imported draft JSONL:
   - `python scripts/validate_records.py --kind benchmark_items --path data/pilot/pilot_items.en_reference_authored_draft.jsonl`
6. Have a second reader check:
   - action logic
   - missing-slot logic
   - trap preservation
7. Only then promote items from `authoring_stub` to a runnable benchmark split.

## Next Packet

The first multilingual handoff from this authored English set is now the Sri Lanka pair:

- `data/pilot/pilot_items.en_reference.si_stub.jsonl`
- `data/pilot/pilot_items.en_reference.ta_stub.jsonl`
- `data/pilot/pilot_items.en_reference.si_sheet.csv`
- `data/pilot/pilot_items.en_reference.ta_sheet.csv`

Generate them with:

- `python scripts/bootstrap_english_reference_localization_packets.py`

This expands the larger English reference set into collaborator-ready Sinhala and Tamil sheets without changing the frozen action labels or slot logic.

## Recommended First Pass

Start with one service at a time:

- birth home registration
- past birth registration
- foreign birth registration

Those three services already support all three triage actions cleanly and are the least ambiguous place to expand first.
