# Scale-Up Multilingual Review Packet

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
