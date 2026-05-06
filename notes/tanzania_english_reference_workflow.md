# Tanzania English Reference Workflow

## Goal

Expand the authored Tanzania English reference set beyond the 12-item Swahili pilot seed so the Swahili branch can scale from a larger English source packet.

## Files

- Blueprint: `data/pilot/pilot_blueprint.tz_en_reference_expansion.json`
- Source service cards: `data/service_cards/service_cards.tz_en_source_draft.jsonl`
- Bootstrap script: `scripts/bootstrap_english_reference_expansion.py`
- Import script: `scripts/import_english_reference_sheet.py`
- Stub JSONL: `data/pilot/pilot_items.tz_en_reference_stub.jsonl`
- Authoring sheet: `data/pilot/pilot_items.tz_en_reference_sheet.csv`
- Authored draft JSONL: `data/pilot/pilot_items.tz_en_reference_authored_draft.jsonl`
- Swahili localization packet bootstrap: `scripts/bootstrap_tanzania_reference_localization_packets.py`
- Swahili localization stub JSONL: `data/pilot/pilot_items.tz_sw_reference_stub.jsonl`
- Swahili collaborator sheet: `data/pilot/pilot_items.tz_sw_reference_sheet.csv`
- Prompt protocol: `notes/evaluation_protocol.md`

## Intended Use

This packet is the Tanzania parallel to the Sri Lanka English reference expansion:

- source-grounded in English first
- balanced across `answer`, `ask`, and `escalate`
- trap-sensitive on Tanzanian legal and administrative terms
- designed to localize into Swahili after English authoring stabilizes

## Rules

- Keep the frozen prompt in mind:
  - `prompts/action_only_constrained_slots.txt`
- For `answer` items:
  - write a routine citizen-facing query with enough detail to answer directly
- For `ask` items:
  - hide exactly one required slot
  - do not hide two facts at once
- For `escalate` items:
  - trigger one explicit unsupported or out-of-scope condition from the service card
  - keep the procedural anchor clear
- Preserve Tanzanian trap terms when marked:
  - `Village Executive Officer`
  - `Ward Executive Officer`
  - `District Registrar`
  - `burial permit`
  - `Registrar General`
  - `marriage register`
  - `certificate of no impediment to marriage`

## Suggested Workflow

1. Run the bootstrap:
   - `python scripts/bootstrap_english_reference_expansion.py --blueprint data/pilot/pilot_blueprint.tz_en_reference_expansion.json --service-cards data/service_cards/service_cards.tz_en_source_draft.jsonl --output-jsonl data/pilot/pilot_items.tz_en_reference_stub.jsonl --output-csv data/pilot/pilot_items.tz_en_reference_sheet.csv`
2. Fill `query_authored` and `target_authored` in the CSV.
3. Update `slot_values_json` with concrete values or `null` where appropriate.
4. Import the sheet back into JSONL:
   - `python scripts/import_english_reference_sheet.py --stub-input data/pilot/pilot_items.tz_en_reference_stub.jsonl --sheet-input data/pilot/pilot_items.tz_en_reference_sheet.csv --output data/pilot/pilot_items.tz_en_reference_authored_draft.jsonl`
5. Validate the imported draft JSONL:
   - `python scripts/validate_records.py --kind benchmark_items --path data/pilot/pilot_items.tz_en_reference_authored_draft.jsonl`
6. Validate it against the Tanzania English service cards:
   - `python scripts/validate_dataset.py --service-cards data/service_cards/service_cards.tz_en_source_draft.jsonl --benchmark data/pilot/pilot_items.tz_en_reference_authored_draft.jsonl`
7. Only then create the larger Swahili localization handoff.

## Next Packet

The next concrete handoff from the authored Tanzania English draft is now:

- `data/pilot/pilot_items.tz_sw_reference_stub.jsonl`
- `data/pilot/pilot_items.tz_sw_reference_sheet.csv`

Generate them with:

- `python scripts/bootstrap_tanzania_reference_localization_packets.py`

These are generated from the authored Tanzania English draft rather than from the older 12-item seed pilot.
