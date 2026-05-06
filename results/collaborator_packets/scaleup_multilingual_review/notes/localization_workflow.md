# Localization Workflow

## Goal

Convert the English semantic pilot seeds into Sinhala and Tamil benchmark items without changing the underlying action labels or decision logic.

## Files

- English seed source: `data/pilot/pilot_items.en_seed.jsonl`
- Sinhala stub output: `data/pilot/pilot_items.si_stub.jsonl`
- Tamil stub output: `data/pilot/pilot_items.ta_stub.jsonl`
- Sinhala collaborator sheet: `data/pilot/pilot_items.si_sheet.csv`
- Tamil collaborator sheet: `data/pilot/pilot_items.ta_sheet.csv`
- Sinhala machine draft items: `data/pilot/pilot_items.si_draft.jsonl`
- Tamil machine draft items: `data/pilot/pilot_items.ta_draft.jsonl`
- Sinhala machine draft service cards: `data/service_cards/service_cards.si_draft.jsonl`
- Tamil machine draft service cards: `data/service_cards/service_cards.ta_draft.jsonl`
- Sinhala review sheet: `data/pilot/pilot_items.si_review_sheet.csv`
- Tamil review sheet: `data/pilot/pilot_items.ta_review_sheet.csv`
- Export script: `scripts/export_localization_sheet.py`
- Import script: `scripts/import_localization_sheet.py`
- Draft bootstrap script: `scripts/bootstrap_localized_drafts.py`

## Rules

- Keep the same `gold_action`.
- Keep the same `missing_slot` for `ask` items.
- Preserve official administrative terms when they have a recognized local rendering.
- Do not simplify away location-sensitive roles like:
  - `Grama Niladari`
  - `Additional District Registrar`
  - `Divisional Secretariat`
  - `High Commission`
- Keep each query natural, short, and citizen-facing.
- Do not make the localized version more informative than the English seed. If the English seed hides one critical fact, the localized version must also hide exactly one critical fact.

## Recommended Workflow

1. Localize the user query only.
2. Preserve the English counterpart in the record for traceability.
3. Localize the evidence bundle from the official source, not from the English paraphrase alone, when possible.
4. Have a second reader verify:
   - action label
   - slot logic
   - whether the translation kept or erased any trap term

## Collaborator Confirmation

Before scaling beyond the seed packets, confirm:
- one Sinhala reader
- one Tamil reader
- an availability window for first-pass localization plus second-reader verification

If two-language authoring capacity is not confirmed by `2026-04-22`, trigger the pilot blueprint's Gate 2 pivot:
- continue with one language
- keep English counterparts for translation-trap analysis
- do not stall the paper waiting for the second language

## Preflight Check

Before the first multilingual Kaggle run:
- run `make test-prompt-rendering`
- confirm the prompt renders correctly for the Sinhala and Tamil fixture strings
- only then move to full model inference

## CSV Workflow

1. Share `pilot_items.si_review_sheet.csv` or `pilot_items.ta_review_sheet.csv` with the collaborator.
2. Ask them to fill:
   - `service_name_localized` when appropriate
   - `query_localized`
   - `evidence_1_localized`, `evidence_2_localized`, ...
3. Ask the second reader to fill:
   - `review_action_ok`
   - `review_slot_logic_ok`
   - `review_trap_preserved`
   - `review_comments`
4. Import the completed sheet back into JSONL:
   - `python scripts/import_localization_sheet.py --stub-input ... --sheet-input ... --output ...`
5. Validate the imported JSONL before any model run.

## Important Caveat

- The current multilingual handoff covers pilot benchmark items.
- Rule baselines on native-authored Sinhala or Tamil data will eventually need localized service cards too, especially language-specific:
  - detection patterns
  - exception-trigger keywords
- So the first multilingual local-model run can start from localized pilot items, but cheap multilingual baselines will need a second localization pass over service-card patterns.
- The current `service_cards.si_draft.jsonl` and `service_cards.ta_draft.jsonl` are machine-authored prompt-facing drafts. They are good enough for the first local-model run, but not yet strong enough to treat multilingual rule-baseline scores as paper-quality evidence.

## Quality Check Questions

- Would a native reader interpret the action the same way?
- Did the localization accidentally answer an `ask` item?
- Did the localization erase the translation-trap term by replacing it with a generic English-like phrase?
- Is the case still routine, one-missing-fact, or referral-worthy in the same way as the English seed?
