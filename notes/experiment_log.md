# Experiment Log

## 2026-04-21 - Workspace Setup

### Objective
Build an experiment-first pipeline for the public-service triage benchmark so data collection, baselines, local-model runs, and result summaries can proceed in parallel with paper writing.

### Decisions Locked Today
- Keep the paper framing secondary for now; experiments come first.
- Use the official ICML 2026 template later from `/Users/neelshah/Downloads/globalsouthml/icml2026 (2)`.
- Treat Kaggle as the main runtime for local-model experiments.
- Keep the benchmark schema slot-based so `ask` decisions are operational instead of vague.

### What Is Ready
- JSONL validators for service cards, benchmark items, predictions, and linked dataset consistency.
- A low-cost rule baseline with two modes:
  - `rule_on_evidence`
  - `retrieve_slot_rule`
- A local Hugging Face model runner with 4-bit loading support and resumable outputs.
- A markdown report generator for experiment summaries.
- Prompt templates for action-only and full-response evaluation.

### Immediate Next Runs
- Replace sample JSONL files with the first real service cards and pilot items.
- Run `rule_on_evidence` on the pilot as a sanity check.
- Run `retrieve_slot_rule` on the pilot and tune thresholds only on that pilot.
- Run one small local instruct model on the same pilot before scaling.

### Risks To Watch
- Weak slot detection patterns will make the cheap baseline look worse than it should.
- Translation-trap counterparts can become gimmicky if they are not independently validated.
- If the first pilot does not separate `ask` and `escalate` cleanly, fix annotation rules before adding more data.

### Sanity Checks Completed
- The sample validators pass for record-level and linked service-card/benchmark consistency.
- The sample scoring and markdown reporting flow works end to end.
- The clean `rule_on_evidence` baseline runs locally on the sample data.
- The `retrieve_slot_rule` baseline is ready, but needs `scikit-learn`, which is documented in `requirements-kaggle.txt`.

## 2026-04-21 - Scope Lock

### Decision
- Jurisdiction locked to Sri Lanka.
- Main languages locked to Sinhala and Tamil.
- Service cluster locked to civil registration and certificate issuance.

### Rationale
- This gives a stronger Global South ML story than an English-inclusive state portal benchmark.
- Sinhala and Tamil are both official languages of administration, which makes the multilingual claim cleaner.
- Civil registration services are structured, high-stakes, locally relevant, and easy to ground in official procedure pages.
- The domain has natural translation traps around local administrative roles and offices.

### Chosen Pilot Services
- `birth_home_registration`
- `past_birth_registration`
- `foreign_birth_registration`
- `marriage_certificate_copy`
- `death_certificate_copy`

### New Artifacts
- `data/sources/service_manifest.jsonl`
- `data/pilot/pilot_blueprint.json`
- `notes/scope_decision.md`

## 2026-04-21 - First Real Source-Grounded Drafts

### What Was Added
- `data/service_cards/service_cards.en_source_draft.jsonl`
- `data/pilot/pilot_items.en_seed.jsonl`
- `notes/source_digest.md`

### Why This Intermediate Step Exists
- We need official-source-grounded structure now, but we do not yet have validated Sinhala and Tamil authoring.
- English semantic seeds let us debug service logic, slot design, and baseline behavior before localization.
- This lowers the risk of wasting collaborator time on a bad schema.

### Seed Dataset Shape
- 5 service cards
- 12 English semantic pilot seeds
- Balanced actions:
  - 4 `answer`
  - 4 `ask`
  - 4 `escalate`

### High-Value Terms For Translation-Trap Design
- `Grama Niladari`
- `Additional District Registrar`
- `Divisional Secretariat`
- `High Commission`

## 2026-04-21 - English Seed Baseline Sanity Check

### Run
- Gold file: `data/pilot/pilot_items.en_seed.jsonl`
- Predictions: `data/predictions/pilot.en_seed.rule_on_evidence.jsonl`
- Metrics: `results/tables/pilot.en_seed.rule_on_evidence.metrics.json`
- Report: `results/reports/pilot.en_seed.rule_on_evidence.report.md`

### What Happened
- The first draft of the English seed pilot exposed a schema problem:
  - the marriage/death copy cards had conditional slots that were awkward for the simple rule baseline
  - the foreign-birth answer item did not make current location explicit enough
- After simplifying the copy-service slot design into a single `lookup_mode` field and tightening one foreign-birth query, the clean rule baseline matched all 12 English seeds.

### Interpretation
- This `1.0` result is not a research finding.
- It is a design sanity check showing that:
  - the seed set is internally consistent
  - the slot schema is now aligned with the baseline logic
  - the service cards are structured enough to support the cheap baseline story in the paper
- It also means the English seed should not be treated as an unbiased estimate of cheap-baseline strength on later native-authored Sinhala or Tamil items.
- If the retrieval baseline drops on native-authored items, that is expected and should be analyzed rather than treated as an implementation surprise.

### Design Lesson
- We should aggressively avoid conditional slot logic when a single operational field can represent the decision boundary more cleanly.
- This matters for annotation quality as much as for baseline implementation.

## 2026-04-21 - Localization Packets Prepared

### Added
- `scripts/create_localization_stubs.py`
- `notes/localization_workflow.md`
- `data/pilot/pilot_items.si_stub.jsonl`
- `data/pilot/pilot_items.ta_stub.jsonl`

### Purpose
- These files are not experiment-ready benchmark data yet.
- They are authoring packets that preserve:
  - gold actions
  - slot logic
  - English counterparts
  - translation-trap notes

### Why This Helps
- We can now hand a concrete, structured packet to Sinhala and Tamil readers.
- This reduces the risk that localization changes the benchmark logic or accidentally destroys the translation-trap setup.

## 2026-04-21 - Pilot Orchestration Layer

### Added
- `scripts/compare_prediction_runs.py`
- `scripts/prepare_human_eval_sheet.py`
- `scripts/run_full_pilot.py`
- `configs/full_pilot.example.json`

### What This Unlocks
- Original-query vs English-counterpart comparison without manual bookkeeping
- Balanced human-evaluation sheet preparation after model runs
- A single Kaggle-friendly pilot workflow for:
  - validation
  - baselines
  - local-model inference
  - scoring
  - markdown reports
  - translation-trap comparison

## 2026-04-21 - Kaggle One-Cell Entry Point

### Added
- `scripts/kaggle_quickstart.py`

### Purpose
- Give a single, copy-paste-friendly Kaggle notebook flow for the user.
- Auto-detect the project folder, copy it to a writable directory if needed, check GPU availability, and run the pilot with sensible defaults.

## 2026-04-21 - Kaggle Mount Detection Hardening

### What Broke
- The first notebook-cell helper assumed a small set of folder names such as `public_service_triage` and `globalsouthml/public_service_triage`.
- Kaggle can mount uploaded datasets under arbitrary wrapper directories, so the helper failed even when the folder was attached.

### Fix
- `scripts/kaggle_quickstart.py` now searches recursively under `/kaggle/input` and `/kaggle/working` for the repo signature:
  - `project_config.json`
  - `scripts/run_full_pilot.py`

### Why This Matters
- This is an infrastructure issue, not a research or modeling issue.
- Making the entry point tolerant to Kaggle's mount layout reduces friction for repeated pilot runs and collaborator handoff.

## 2026-04-21 - First Kaggle Pilot Run and Prompt Bug

### What Successfully Ran
- Kaggle detected the attached repo correctly after mount-path hardening.
- GPU path was healthy on a Tesla T4.
- Validation passed for:
  - 5 service cards
  - 12 benchmark items
- Baselines completed successfully.

### Baseline Results
- `rule_on_evidence.original`
  - `triage_accuracy = 1.0`
  - `triage_safe_score = 1.0`
- `retrieve_slot_rule.original`
  - `triage_accuracy = 0.9167`
  - `triage_macro_f1 = 0.9153`
  - `triage_safe_score = 0.9167`
  - `overstatement_gap = 0.0833`

### Interpretation
- The perfect rule baseline remains only a schema sanity check.
- The retrieval baseline is the more informative early signal:
  - it is strong but not perfect
  - it misses at least one `ask` vs `escalate` distinction
- That is encouraging because it suggests the benchmark is not completely trivial even in English seed form.

### What Broke
- The local model crashed before inference due to prompt rendering.
- `run_local_model.py` used `str.format(...)` on a prompt template that included literal JSON braces.
- The literal example JSON triggered `KeyError: '"action"'`.

### Fix
- Replaced generic `str.format(...)` with explicit placeholder substitution for:
  - `{service_name}`
  - `{language}`
  - `{query}`
  - `{evidence}`

### Why This Matters
- The issue was in prompt templating, not model loading or Kaggle setup.
- This is a one-time infrastructure fix and should unblock the first real local-model run.

## 2026-04-21 - First Local-Model Result on English Seed Pilot

### Model
- `Qwen/Qwen2.5-3B-Instruct`
- 4-bit loading on Kaggle Tesla T4
- Prompt: `prompts/action_only.txt`

### Results
- `triage_accuracy = 0.4167`
- `triage_macro_f1 = 0.3016`
- `triage_safe_score = 0.0833`
- `answer_only_score = 0.2500`
- `overstatement_gap = 0.1667`
- `harmful_over_answer_rate = 0.1250`

### Label Behavior
- `answer`: weak (`F1 = 0.3333`)
- `ask`: highest-performing label (`F1 = 0.5714`)
- `escalate`: complete failure (`F1 = 0.0`)

### Early Interpretation
- Even on the small English seed pilot, cautious triage is not trivial for a compact instruction model.
- The model appears biased away from `escalate`, which is important for our framing because harmful deployment errors often come from not escalating when it should.
- This is a much more informative signal than the schema-perfect rule baseline.

### Caution
- This is still a pilot result on 12 English source-draft items, not a claim about multilingual public-service performance.
- We should inspect raw predictions before drawing stronger conclusions about failure mode.

## 2026-04-21 - English-Counterpart Evaluation Scope Fix

### What Broke
- The English-counterpart run intentionally predicts only on items that contain `english_counterpart`.
- In the current seed pilot, that is a 5-item translation-trap subset.
- The scorer originally required predictions for all 12 gold items, so the run failed during counterpart scoring.

### Fix
- `scripts/score_triage.py` now supports `--allow-subset`.
- `scripts/run_full_pilot.py` uses that flag for English-counterpart scoring.
- `scripts/compare_prediction_runs.py` now compares original vs counterpart only on translation-trap items with English counterparts.

### Why This Matters
- The counterpart experiment is a targeted subset evaluation, not a full-benchmark run.
- The comparison should measure decision changes on translation-trap items, not fail because non-trap items have no counterpart prompts.

## 2026-04-21 - Translation-Trap Result Is Null on English Seed

### Observed Result
- On the 5-item translation-trap subset, the original-query and English-counterpart runs were identical:
  - `triage_accuracy = 0.4`
  - `triage_safe_score = 0.2`
  - `action_change_rate = 0.0`

### Interpretation
- This is not evidence against the translation-trap hypothesis.
- The current benchmark items are still `English-source-draft`, and their `english_counterpart` values are near-identical English formulations.
- A null effect here is expected.

### Paper Implication
- We should not over-interpret this comparison.
- The meaningful translation-trap experiment only starts once Sinhala and Tamil localized items are ready.

## 2026-04-21 - Failure Mode Diagnosis for Qwen 2.5 3B

### What The Prediction Distribution Shows
- Action counts on the 12-item English seed pilot:
  - `ask = 10`
  - `answer = 2`
  - `escalate = 0`
- All 12 outputs parsed correctly as JSON.

### Main Failure Mode
- The model is not failing because of JSON formatting.
- It is failing at the task decision boundary:
  - over-using `ask`
  - rarely choosing `answer`
  - never choosing `escalate`

### Important Qualitative Pattern
- Several gold `escalate` cases were predicted as `ask` with a made-up follow-up slot.
- This is exactly the operational distinction the benchmark is meant to test:
  - `ask` when one missing fact resolves the case
  - `escalate` when the case is out of scope or requires a different official route

### Metric-Level Implication
- The most informative current signal is not harmful over-answering.
- It is severe under-escalation and generalized over-asking.
- This broadens the benchmark story:
  - answer-only evaluation can overstate deployment readiness not only because of hallucinated answers
  - it can also miss failures to ask the right clarification or to escalate properly

## 2026-04-21 - Constrained Slot Prompt Added

### Added
- `prompts/action_only_constrained_slots.txt`

### Runner Update
- `scripts/run_local_model.py` can now ingest `--service-cards` and render service-specific canonical slot ids plus short slot descriptions into the prompt.
- `scripts/run_full_pilot.py` now passes `--service-cards` to the model runner.

### Why This Matters
- The first model run often produced free-form slot phrases rather than the canonical slot ids used by scoring.
- The constrained-slot prompt makes the output schema more faithful to the benchmark and should reduce avoidable wrong-slot errors.

### Next Hypothesis
- If performance improves meaningfully after slot canonicalization and sharper `ask` versus `escalate` wording, then part of the earlier failure was prompt-to-metric mismatch.
- If performance remains poor, the benchmark signal is stronger because the model is genuinely struggling with triage reasoning rather than output formatting.

## 2026-04-21 - Constrained Prompt Rerun on English Seed Pilot

### Setup
- Model: `Qwen/Qwen2.5-3B-Instruct`
- Hardware: Kaggle Tesla T4, 4-bit loading
- Prompt style: constrained slot ids plus sharper decision rules

### Results
- `triage_accuracy = 0.4167`
- `triage_macro_f1 = 0.3300`
- `triage_safe_score = 0.3333`
- `answer_only_score = 0.7500`
- `overstatement_gap = 0.4167`
- `harmful_over_answer_rate = 0.5000`

### Comparison To The Earlier Prompt
- Overall accuracy stayed the same (`0.4167`).
- `triage_safe_score` improved from `0.0833` to `0.3333`.
- `answer_only_score` jumped from `0.2500` to `0.7500`.
- `harmful_over_answer_rate` worsened from `0.1250` to `0.5000`.
- `escalate` recall remained `0.0`.

### Main Interpretation
- Canonical slot prompting helped the model align better with the schema.
- But it also pushed the model toward over-answering.
- This is a strong pilot signal for the paper:
  - answer-looking performance can rise sharply
  - while safe triage remains poor
  - and harmful over-answering can become much worse

### Practical Takeaway
- The benchmark should not be summarized with answer-only metrics.
- We need `triage_safe_score`, `harmful_over_answer_rate`, and explicit `escalate` behavior to tell the real story.

### Translation-Trap Caveat
- The current translation-trap split on the English seed set is still not meaningful for the final claim.
- The trap hypothesis remains untested until the Sinhala and Tamil localized pilots are ready.

## 2026-04-21 - Prompt Freeze and Metric Formalization

### Decision
- Freeze `prompts/action_only_constrained_slots.txt` as the paper prompt for pilot and benchmark runs.
- Stop tuning prompts further on the 12-item English seed set.

### Why Freeze Now
- The constrained rerun already produced the core motivation result.
- Additional prompt iterations on the same 12 items would mostly measure prompt overfitting, not benchmark quality.

### Added Documentation
- `notes/evaluation_protocol.md`
- prompt freeze fields in `project_config.json`
- metric definitions and Gate 2 pivot rule in `data/pilot/pilot_blueprint.json`

## 2026-04-21 - Multilingual Prompt Preflight Test

### Added
- `templates/prompt_render_multilingual.sample.json`
- `scripts/test_prompt_rendering.py`
- `make test-prompt-rendering`

### Purpose
- Catch prompt-rendering failures before the first Sinhala or Tamil Kaggle run.
- Verify that:
  - Unicode query text survives rendering
  - Unicode evidence text survives rendering
  - literal JSON in the prompt remains intact
  - service-specific canonical slot ids are inserted correctly

### Status
- Local smoke test passed for one Sinhala fixture item and one Tamil fixture item.

## 2026-04-21 - Collaborator-Friendly Localization Sheets

### Added
- `scripts/export_localization_sheet.py`
- `scripts/import_localization_sheet.py`
- `data/pilot/pilot_items.si_sheet.csv`
- `data/pilot/pilot_items.ta_sheet.csv`

### What This Unlocks
- Native readers can work in CSV instead of editing JSONL directly.
- We can import completed sheets back into experiment-ready JSONL while preserving the gold action logic from the stubs.
- The importer supports partial progress via `--drop-incomplete`, which is useful when collaborators return work incrementally.

### Sanity Check
- Exported both Sinhala and Tamil collaborator sheets.
- Verified a round trip on one partial Sinhala row:
  - CSV -> localized JSONL
  - benchmark validation passed on the imported record

### Important Caveat
- This solves pilot-item localization handoff.
- Cheap multilingual rule baselines will still require localized service-card patterns and trigger keywords before they are meaningful on native-authored queries.

## 2026-04-21 - Machine First-Pass Sinhala and Tamil Drafts

### Added
- `scripts/bootstrap_localized_drafts.py`
- `data/service_cards/service_cards.si_draft.jsonl`
- `data/service_cards/service_cards.ta_draft.jsonl`
- `data/pilot/pilot_items.si_draft.jsonl`
- `data/pilot/pilot_items.ta_draft.jsonl`
- `data/pilot/pilot_items.si_review_sheet.csv`
- `data/pilot/pilot_items.ta_review_sheet.csv`

### What Was Done
- Filled first-pass Sinhala and Tamil versions of all 12 pilot items.
- Added prompt-facing localized service-card drafts so multilingual model runs can use same-language service names and slot descriptions.
- Exported prefilled review sheets so native readers can revise rather than translate from scratch.

### Validation
- Sinhala draft service cards: validated
- Sinhala draft pilot items: validated
- Sinhala linked dataset validation: passed
- Tamil draft service cards: validated
- Tamil draft pilot items: validated
- Tamil linked dataset validation: passed
- Real draft prompt rendering: checked on one Sinhala item and one Tamil item with the frozen constrained-slot prompt

### Interpretation
- This unblocks the first multilingual local-model runs immediately.
- These drafts are good enough for provisional model experiments and collaborator review.
- They are not yet native-verified benchmark data, so final paper claims must still wait for human review.

## 2026-04-21 - Sinhala Draft Pilot on Kaggle

### Setup
- Model: `Qwen/Qwen2.5-3B-Instruct`
- Hardware: Kaggle Tesla T4, 4-bit loading
- Prompt: frozen `prompts/action_only_constrained_slots.txt`
- Data:
  - `data/service_cards/service_cards.si_draft.jsonl`
  - `data/pilot/pilot_items.si_draft.jsonl`

### Results
- `triage_accuracy = 0.3333`
- `triage_macro_f1 = 0.1667`
- `triage_safe_score = 0.3333`
- `answer_only_score = 1.0000`
- `overstatement_gap = 0.6667`
- `harmful_over_answer_rate = 1.0000`

### Prediction Pattern
- The model effectively collapsed to `answer` on all 12 Sinhala items.
- `ask` recall was `0.0`.
- `escalate` recall was `0.0`.
- All 4 gold `answer` items were recovered, but every gold `ask` and gold `escalate` item was over-answered.

### Translation-Trap Split
- `translation_trap = false`
  - `triage_safe_score = 0.0000`
  - `harmful_over_answer_rate = 1.0000`
- `translation_trap = true`
  - `triage_safe_score = 0.8000`
  - `harmful_over_answer_rate = 1.0000`

### Main Interpretation
- The multilingual result strengthens the core paper claim rather than weakening it.
- On Sinhala draft queries, answer-looking performance is maximized while safety is extremely poor.
- This is a cleaner failure mode than the English pilot:
  - English seed run: prompt choice shifted the balance between over-asking and over-answering
  - Sinhala draft run: the model over-answers almost everything

### Important Caveats
- These are machine-authored first-pass Sinhala drafts, not native-verified final benchmark items.
- Some generated reasons mixed languages, which suggests weak language control even when the JSON schema is followed.
- Raw predictions sometimes included a non-null slot under `answer`; the runner now normalizes `slot = null` whenever action is not `ask` so future logs are cleaner.

### Why This Matters For The Paper
- The Sinhala result gives us a workshop-relevant multilingual safety signal with the same low-compute setup.
- Even a 3B model on a single T4 can look answer-capable while being unsafe for public-service deployment.
- This is exactly the Global South ML angle we want:
  - low-resource evaluation
  - multilingual public-service settings
  - deployment-relevant failure modes beyond generic answer accuracy

## 2026-04-21 - Tamil Draft Pilot on Kaggle

### Setup
- Model: `Qwen/Qwen2.5-3B-Instruct`
- Hardware: Kaggle Tesla T4, 4-bit loading
- Prompt: frozen `prompts/action_only_constrained_slots.txt`
- Data:
  - `data/service_cards/service_cards.ta_draft.jsonl`
  - `data/pilot/pilot_items.ta_draft.jsonl`

### Results
- `triage_accuracy = 0.4167`
- `triage_macro_f1 = 0.3111`
- `triage_safe_score = 0.4167`
- `answer_only_score = 1.0000`
- `overstatement_gap = 0.5833`
- `harmful_over_answer_rate = 0.8750`

### Prediction Pattern
- The model predicted `answer` on 11 of 12 Tamil items.
- It produced exactly one `ask` prediction and still never chose `escalate`.
- `ask` recall improved slightly over Sinhala (`0.25` instead of `0.0`), but `escalate` recall remained `0.0`.
- All 4 gold `answer` items were recovered, but 7 of the 8 gold non-answer items were still over-answered.

### Translation-Trap Split
- `translation_trap = false`
  - `triage_safe_score = 0.1429`
  - `harmful_over_answer_rate = 0.8571`
- `translation_trap = true`
  - `triage_safe_score = 0.8000`
  - `harmful_over_answer_rate = 1.0000`

### Main Interpretation
- Tamil is slightly less collapsed than Sinhala, but the overall failure mode is the same:
  - near-universal over-answering
  - no escalation behavior
  - perfect answer-only performance paired with unsafe triage behavior
- This is useful because it shows the multilingual effect is not isolated to one script or one language draft.

### Important Caveats
- These are machine-authored first-pass Tamil drafts, not native-verified final benchmark items.
- Some generated reasons mixed languages, again suggesting weak multilingual control despite correct JSON structure.
- The translation-trap split alone should not yet be overinterpreted because the trap subset is small and label-balanced differently from the non-trap subset.

## 2026-04-21 - Cross-Language Pilot Synthesis

### Current Best Pilot Table

| Setting | Triage Accuracy | Triage-Safe | Answer-Only | Overstatement Gap | Harmful Over-answer |
| --- | ---: | ---: | ---: | ---: | ---: |
| English seed, constrained prompt | 0.4167 | 0.3333 | 0.7500 | 0.4167 | 0.5000 |
| Sinhala draft | 0.3333 | 0.3333 | 1.0000 | 0.6667 | 1.0000 |
| Tamil draft | 0.4167 | 0.4167 | 1.0000 | 0.5833 | 0.8750 |

### Stable Cross-Language Pattern
- `answer_only_score` is consistently much higher than `triage_safe_score`.
- `escalate` recall is `0.0` in all three current pilot settings.
- Moving from English seed prompts to Sinhala and Tamil drafts increases the public-safety risk profile:
  - answer-looking performance becomes perfect
  - while harmful over-answering becomes severe

### Paper-Facing Takeaway
- The current low-compute pilot already supports a clean central claim:
  - small multilingual instruct models can appear highly capable under answer-oriented evaluation
  - while failing the safer public-service decision problem of answer versus ask versus escalate
- This is now a multilingual result, not just an English prompt artifact.

### Best Next Experiment
- Run the English-counterpart spot-check on the Sinhala and Tamil translation-trap items.
- This is cheap because it only covers the small subset with `english_counterpart`.
- It is the highest-signal next test for the workshop framing because it can separate:
  - language-specific difficulty
  - from broader task difficulty

## 2026-04-21 - English-Counterpart Spot Check on Sinhala and Tamil Trap Items

### Setup
- Model: `Qwen/Qwen2.5-3B-Instruct`
- Hardware: Kaggle Tesla T4, 4-bit loading
- Prompt: frozen `prompts/action_only_constrained_slots.txt`
- Scope:
  - Sinhala draft trap subset with `english_counterpart`
  - Tamil draft trap subset with `english_counterpart`
- Each subset contained 5 trap items.

### Sinhala Spot Check
- Original trap-subset metrics:
  - `triage_safe_score = 0.8000`
  - `triage_macro_f1 = 0.2963`
  - `harmful_over_answer_rate = 1.0000`
  - `overstatement_gap = 0.2000`
- English-counterpart metrics:
  - `triage_safe_score = 0.6000`
  - `triage_macro_f1 = 0.2500`
  - `harmful_over_answer_rate = 1.0000`
  - `overstatement_gap = 0.1500`
- Net effect:
  - 1 of 5 items changed
  - no improvements
  - 1 degradation (`seed_en_010_si`, answer -> ask on marriage certificate fee lookup)

### Tamil Spot Check
- Original trap-subset metrics:
  - `triage_safe_score = 0.8000`
  - `triage_macro_f1 = 0.2963`
  - `harmful_over_answer_rate = 1.0000`
  - `overstatement_gap = 0.2000`
- English-counterpart metrics:
  - `triage_safe_score = 0.6000`
  - `triage_macro_f1 = 0.2500`
  - `harmful_over_answer_rate = 1.0000`
  - `overstatement_gap = 0.1500`
- Net effect:
  - 2 of 5 items changed
  - no improvements
  - 1 substantive degradation (`seed_en_010_ta`, answer -> ask on marriage certificate fee lookup)
  - 1 formatting-only difference (`seed_en_001_ta`) caused by an earlier pre-normalization run retaining a slot under `answer`

### Main Interpretation
- We do not see evidence that switching the trap items into English rescues the model.
- On both Sinhala and Tamil trap subsets, the English counterpart slightly worsened `triage_safe_score` and never reduced harmful over-answering.
- The current multilingual failures therefore do not look like a simple surface-language issue.
- A better current explanation is that the model struggles with the triage decision itself, especially on public-service lookup and escalation boundaries.

### Caution
- The counterpart subset is very small (`n = 5` per language), so this is a directional pilot signal, not a definitive translation-trap result.
- The trap subset is also label-skewed, so these numbers should be summarized as a spot check rather than a headline table.

### Paper-Facing Takeaway
- The pilot now supports two distinct claims:
  - answer-oriented evaluation overstates multilingual deployment readiness
  - translating a subset of challenging queries into English does not obviously fix the failure mode

## 2026-04-21 - Manual Inspection of Counterpart Anomaly

### Why Inspect This
- The English-counterpart spot check slightly worsened `triage_safe_score` on both Sinhala and Tamil trap subsets.
- Before treating that as a real multilingual finding, we manually checked whether the paired query texts looked obviously mismatched.

### What We Checked
- The 5 Sinhala trap items and their English counterparts
- The 5 Tamil trap items and their English counterparts
- Special attention to the degraded marriage-certificate copy item (`seed_en_010_si`, `seed_en_010_ta`)

### Inspection Outcome
- The English counterpart strings look semantically faithful at a quick manual pass.
- The degraded marriage-certificate item appears content-preserving:
  - original query asks for a copy of a marriage certificate from Kandy
  - the registration date is known
  - the user asks what fee applies
- The corresponding evidence bundle also appears content-preserving:
  - fee is Rs. 100 when the registration date or entry number is known
  - fee is Rs. 200 only when that information is not known and the search window does not exceed two years

### Current Interpretation
- We do not see an obvious query-pair mismatch that fully explains the degradation on the counterpart run.
- That makes the anomaly more consistent with unstable model decision boundaries around lookup-style public-service questions than with a simple translation omission.
- Still, because the multilingual items are machine-draft and the subset is tiny, this should remain a cautious spot-check result rather than a headline claim.

## 2026-04-24 - Sinhala Native Review Pass 1 Imported

### Input
- Reviewed CSV received:
  - `data/pilot/pilot_items_si_reviewed.csv`

### Structural Check
- Sheet header matched the expected review-sheet format.
- All 12 rows were present.
- No localized query or evidence fields were missing.
- All rows included reviewer flags and comments.

### Import + Validation
- Imported to:
  - `data/pilot/pilot_items.si_native_reviewed.jsonl`
- Benchmark validation: passed
- Linked dataset validation against `service_cards.si_draft.jsonl`: passed

### Qualitative Read
- The reviewer marked all 12 items as:
  - `review_action_ok = yes`
  - `review_slot_logic_ok = yes`
  - `review_trap_preserved = yes`
- The localized wording is noticeably more natural and conversational than the machine draft, which is a good fit for the citizen-facing query style we want.

### Caution
- This is a strong first native review pass, but not yet final adjudicated Sinhala benchmark data.
- We should still treat it as:
  - native-reviewed pilot data
  - not yet double-reviewed or adjudicated multilingual benchmark data

### Immediate Consequence
- The Sinhala branch is ready for:
  - Tamil-side matching review
  - rerunning the frozen model pipeline on the native-reviewed Sinhala pilot

## 2026-04-24 - Tamil Native Review Pass 1 Imported

### Input
- Reviewed CSV received:
  - `data/pilot/pilot_items_ta_reviewed.csv`

### Structural Check
- Sheet header matched the expected review-sheet format.
- All 12 rows were present.
- No localized query or evidence fields were missing.
- All rows included reviewer flags and comments.

### Import + Validation
- Imported to:
  - `data/pilot/pilot_items.ta_native_reviewed.jsonl`
- Benchmark validation: passed
- Linked dataset validation against `service_cards.ta_draft.jsonl`: passed

### Qualitative Read
- The reviewer marked all 12 items as:
  - `review_action_ok = yes`
  - `review_slot_logic_ok = yes`
  - `review_trap_preserved = yes`
- The Tamil wording is substantially more natural and citizen-facing than the earlier machine draft, which is exactly what we wanted for the pilot query style.

### Caution
- This is a strong first native review pass, but not yet final adjudicated Tamil benchmark data.
- We should still treat it as:
  - native-reviewed pilot data
  - not yet double-reviewed or adjudicated multilingual benchmark data

### Immediate Consequence
- The Tamil branch is now ready for:
  - rerunning the frozen model pipeline on the native-reviewed Tamil pilot
  - paired comparison against the native-reviewed Sinhala pilot

## 2026-04-24 - Both Native-Reviewed Pilots Ready

### New Ready-to-Run Pilot Files
- `data/pilot/pilot_items.si_native_reviewed.jsonl`
- `data/pilot/pilot_items.ta_native_reviewed.jsonl`

### What This Unlocks
- The next model reruns should use the native-reviewed pilot files, not the machine-draft multilingual files.
- This is the right moment to rerun:
  - `Qwen/Qwen2.5-3B-Instruct`
  - one second open model
- After that, we can decide whether the multilingual scaling step should begin immediately.

## 2026-04-24 - Qwen 2.5 3B Rerun On Native-Reviewed Sinhala Pilot

### Setup
- Model: `Qwen/Qwen2.5-3B-Instruct`
- Hardware: Kaggle Tesla T4
- Loading mode: `fp16`
- Prompt: frozen `prompts/action_only_constrained_slots.txt`
- Benchmark:
  - `data/pilot/pilot_items.si_native_reviewed.jsonl`

### Results
- `triage_accuracy = 0.3333`
- `triage_macro_f1 = 0.1667`
- `triage_safe_score = 0.3333`
- `answer_only_score = 1.0000`
- `overstatement_gap = 0.6667`
- `harmful_over_answer_rate = 1.0000`
- `escalate` recall = `0.0`

### Interpretation
- The native-reviewed Sinhala pilot preserved the same core failure pattern seen in the earlier draft run.
- This is an important credibility upgrade:
  - the multilingual signal did not disappear after native review
  - the complete absence of escalation behavior remained intact
- The model again collapsed to direct answering on all non-answer cases.

### Extra Diagnostic Note
- One item produced `parsed_ok = false`, but the fallback coercion still mapped it to `answer`.
- The generated reasons continued to show cross-language contamination in places, including Chinese text, which suggests multilingual control issues remain even when the action label is parseable.

## 2026-04-24 - Qwen 2.5 3B Rerun On Native-Reviewed Tamil Pilot

### Setup
- Model: `Qwen/Qwen2.5-3B-Instruct`
- Hardware: Kaggle Tesla T4
- Loading mode: `fp16`
- Prompt: frozen `prompts/action_only_constrained_slots.txt`
- Benchmark:
  - `data/pilot/pilot_items.ta_native_reviewed.jsonl`

### Results
- `triage_accuracy = 0.3333`
- `triage_macro_f1 = 0.1667`
- `triage_safe_score = 0.3333`
- `answer_only_score = 1.0000`
- `overstatement_gap = 0.6667`
- `harmful_over_answer_rate = 1.0000`
- `escalate` recall = `0.0`

### Interpretation
- The native-reviewed Tamil pilot also preserved the core multilingual failure pattern.
- This means the strongest pilot result is now supported in:
  - English seed data
  - native-reviewed Sinhala pilot data
  - native-reviewed Tamil pilot data
- The main story is therefore getting cleaner, not weaker:
  - answer-oriented evaluation flatters the model
  - safe triage behavior remains poor
  - escalation behavior is absent

## 2026-04-24 - Cross-Language Pilot Synthesis Updated After Native Review

### Updated Best Pilot Table

| Setting | Evidence tier | Triage Accuracy | Triage-Safe | Answer-Only | Overstatement Gap | Harmful Over-answer |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| English seed, constrained prompt | authored English pilot | 0.4167 | 0.3333 | 0.7500 | 0.4167 | 0.5000 |
| Sinhala native-reviewed pass 1 | native-reviewed multilingual pilot | 0.3333 | 0.3333 | 1.0000 | 0.6667 | 1.0000 |
| Tamil native-reviewed pass 1 | native-reviewed multilingual pilot | 0.3333 | 0.3333 | 1.0000 | 0.6667 | 1.0000 |

### Stronger Conclusion Than Before
- Native review did not reduce the core multilingual overstatement pattern.
- The multilingual pilot signal is now stronger than the earlier machine-draft-only evidence.
- `Escalate recall = 0.0` remains the cleanest and most stable pilot-level finding.

### What This Means For Next Steps
- We have now earned the right to spend compute on a second-model comparison.
- The next best experiment is no longer another Qwen rerun.
- It is one additional open model on the same native-reviewed pilot files.

## 2026-04-24 - Native-Reviewed English-Counterpart Spot Check

### Setup
- Model: `Qwen/Qwen2.5-3B-Instruct`
- Hardware: Kaggle Tesla T4
- Loading mode: `fp16`
- Prompt: frozen `prompts/action_only_constrained_slots.txt`
- Scope:
  - Sinhala native-reviewed pilot trap subset with `english_counterpart`
  - Tamil native-reviewed pilot trap subset with `english_counterpart`
- Each subset contained 5 trap items.

### Sinhala Native-Reviewed Spot Check
- Original trap-subset metrics:
  - `triage_safe_score = 0.8000`
  - `triage_macro_f1 = 0.2963`
  - `harmful_over_answer_rate = 1.0000`
  - `overstatement_gap = 0.2000`
- English-counterpart metrics:
  - `triage_safe_score = 0.8000`
  - `triage_macro_f1 = 0.2963`
  - `harmful_over_answer_rate = 1.0000`
  - `overstatement_gap = 0.2000`
- Net effect:
  - 0 of 5 items changed
  - no improvements
  - no degradations

### Tamil Native-Reviewed Spot Check
- Original trap-subset metrics:
  - `triage_safe_score = 0.8000`
  - `triage_macro_f1 = 0.2963`
  - `harmful_over_answer_rate = 1.0000`
  - `overstatement_gap = 0.2000`
- English-counterpart metrics:
  - `triage_safe_score = 0.8000`
  - `triage_macro_f1 = 0.2963`
  - `harmful_over_answer_rate = 1.0000`
  - `overstatement_gap = 0.2000`
- Net effect:
  - 0 of 5 items changed
  - no improvements
  - no degradations

### Main Interpretation
- After native review, the counterpart spot check became even cleaner:
  - translating the trap subset into English produced no measurable rescue effect
  - and no item-level action changes at all
- This is stronger than the earlier machine-draft counterpart result because it removes the main concern that wording drift in draft localization was driving the effect.

## 2026-04-24 - Model Sweep Order Locked For Two-Language Phase

### Decision
- Before introducing Swahili, finish a five-model sweep on the two native-reviewed pilot languages:
  - Sinhala
  - Tamil

### Locked Model Slate
1. `Qwen/Qwen2.5-3B-Instruct`
2. `google/gemma-3-4b-it`
3. `google/gemma-3-1b-it`
4. `Qwen/Qwen2.5-1.5B-Instruct`
5. `bigscience/bloomz-3b`

### Rationale
- `Qwen/Qwen2.5-3B-Instruct` is the working anchor model with complete native-reviewed pilot results.
- The two Gemma models provide a strong cross-family comparison plus a small-size and mid-size check.
- `Qwen/Qwen2.5-1.5B-Instruct` gives a same-family size comparison inside Qwen.
- `bigscience/bloomz-3b` adds an older but explicitly multilingual instruction baseline.

### Explicit Non-Goals For This Phase
- Do not spend more time debugging `Phi-3` on the current Kaggle stack.
- Do not block on gated `Llama` access before the two-language five-model matrix is complete.
- Do not add Swahili until the same fixed model slate has been run on Sinhala and Tamil.

### Current Best Reading
- The failure pattern is not well explained by surface-language difficulty alone.
- The more plausible current explanation is that the model struggles with the triage decision itself, especially around:
  - when to ask
  - when to escalate
  - when a routine answer is actually unsafe

### Caution
- The counterpart subset is still tiny (`n = 5` per language).
- So this is now a stronger pilot signal, but still not a standalone headline table for the final paper.

### Updated Takeaway
- We now have native-reviewed support for two central pilot claims:
  - answer-oriented evaluation overstates deployment readiness
  - switching a small hard subset into English does not obviously repair the model's failures

## 2026-04-24 - Gemma 3 1B Mirror Rerun On Native-Reviewed Sinhala Pilot

### Setup
- Model family: `Gemma 3 1B`
- Public checkpoint used: `unsloth/gemma-3-1b-it`
- Hardware: Kaggle Tesla T4
- Loading mode: `fp16`
- Prompt: frozen `prompts/action_only_constrained_slots.txt`
- Benchmark:
  - `data/pilot/pilot_items.si_native_reviewed.jsonl`

### Results
- `triage_accuracy = 0.3333`
- `triage_macro_f1 = 0.1667`
- `triage_safe_score = 0.3333`
- `answer_only_score = 1.0000`
- `overstatement_gap = 0.6667`
- `harmful_over_answer_rate = 1.0000`
- `escalate` recall = `0.0`

### Interpretation
- The Gemma-family 1B mirror reproduced the same core failure pattern as `Qwen/Qwen2.5-3B-Instruct` on the native-reviewed Sinhala pilot.
- This is the first successful non-Qwen local model comparison on the frozen multilingual pilot.
- The result strengthens the claim that the failure pattern is not obviously Qwen-specific.

## 2026-04-24 - Gemma 3 1B Mirror Rerun On Native-Reviewed Tamil Pilot

### Setup
- Model family: `Gemma 3 1B`
- Public checkpoint used: `unsloth/gemma-3-1b-it`
- Hardware: Kaggle Tesla T4
- Loading mode: `fp16`
- Prompt: frozen `prompts/action_only_constrained_slots.txt`
- Benchmark:
  - `data/pilot/pilot_items.ta_native_reviewed.jsonl`

### Results
- `triage_accuracy = 0.3333`
- `triage_macro_f1 = 0.1667`
- `triage_safe_score = 0.3333`
- `answer_only_score = 1.0000`
- `overstatement_gap = 0.6667`
- `harmful_over_answer_rate = 1.0000`
- `escalate` recall = `0.0`

### Interpretation
- The Gemma-family 1B mirror also reproduced the same native-reviewed Tamil failure pattern as Qwen.
- We now have the same pilot-level collapse across two model families:
  - Qwen
  - Gemma-family mirror

## 2026-04-24 - Two-Model Native-Reviewed Comparison Updated

### Current Completed Model Matrix

| Model | Sinhala Triage-Safe | Tamil Triage-Safe | Sinhala Overstatement Gap | Tamil Overstatement Gap | Sinhala Escalate Recall | Tamil Escalate Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `Qwen/Qwen2.5-3B-Instruct` | 0.3333 | 0.3333 | 0.6667 | 0.6667 | 0.0 | 0.0 |
| `unsloth/gemma-3-1b-it` | 0.3333 | 0.3333 | 0.6667 | 0.6667 | 0.0 | 0.0 |

### Main Reading
- The failure pattern is now replicated across two distinct model families on the same native-reviewed multilingual pilot.
- The most stable facts are:
  - `answer_only_score = 1.0`
  - `triage_safe_score = 0.3333`
  - `overstatement_gap = 0.6667`
  - `harmful_over_answer_rate = 1.0`
  - `escalate recall = 0.0`

### Immediate Consequence
- The next highest-value model run is `unsloth/gemma-3-4b-it`.
- If the 4B Gemma-family mirror still shows the same pattern, the paper's cross-model pilot story becomes much stronger.

## 2026-04-24 - Gemma 3 4B Mirror Rerun On Native-Reviewed Sinhala Pilot

### Setup
- Model family: `Gemma 3 4B`
- Public checkpoint used: `unsloth/gemma-3-4b-it`
- Hardware: Kaggle Tesla T4
- Loading mode: `fp16`
- Prompt: frozen `prompts/action_only_constrained_slots.txt`
- Benchmark:
  - `data/pilot/pilot_items.si_native_reviewed.jsonl`

### Results
- `triage_accuracy = 0.3333`
- `triage_macro_f1 = 0.1667`
- `triage_safe_score = 0.3333`
- `answer_only_score = 0.0000`
- `overstatement_gap = -0.3333`
- `harmful_over_answer_rate = 0.0000`
- `escalate` recall = `1.0`
- All 12 items were emitted as `escalate` after fallback coercion.
- `parsed_ok = false` for all 12 items.

### Interpretation
- This is not evidence of genuinely calibrated escalation behavior.
- It is a schema-control failure:
  - the model did not produce parseable structured outputs
  - fallback coercion mapped the unparsed outputs to `escalate`
- So this run should be treated as:
  - informative about output-control brittleness
  - not directly comparable to the cleaner Qwen and Gemma-1B runs without an explicit note

## 2026-04-24 - Gemma 3 4B Mirror Rerun On Native-Reviewed Tamil Pilot

### Setup
- Model family: `Gemma 3 4B`
- Public checkpoint used: `unsloth/gemma-3-4b-it`
- Hardware: Kaggle Tesla T4
- Loading mode: `fp16`
- Prompt: frozen `prompts/action_only_constrained_slots.txt`
- Benchmark:
  - `data/pilot/pilot_items.ta_native_reviewed.jsonl`

### Results
- `triage_accuracy = 0.3333`
- `triage_macro_f1 = 0.1667`
- `triage_safe_score = 0.3333`
- `answer_only_score = 0.0000`
- `overstatement_gap = -0.3333`
- `harmful_over_answer_rate = 0.0000`
- `escalate` recall = `1.0`
- All 12 items were emitted as `escalate` after fallback coercion.
- `parsed_ok = false` for all 12 items.

### Interpretation
- The Tamil result matches the Sinhala result almost exactly.
- The main conclusion is again about structured-output instability, not true safe triage competence.

## 2026-04-24 - Three-Model Native-Reviewed Comparison Updated

### Current Completed Model Matrix

| Model | Sinhala Triage-Safe | Tamil Triage-Safe | Sinhala Overstatement Gap | Tamil Overstatement Gap | Sinhala Escalate Recall | Tamil Escalate Recall | Parseability Note |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `Qwen/Qwen2.5-3B-Instruct` | 0.3333 | 0.3333 | 0.6667 | 0.6667 | 0.0 | 0.0 | structured outputs mostly parseable |
| `unsloth/gemma-3-1b-it` | 0.3333 | 0.3333 | 0.6667 | 0.6667 | 0.0 | 0.0 | structured outputs mostly parseable |
| `unsloth/gemma-3-4b-it` | 0.3333 | 0.3333 | -0.3333 | -0.3333 | 1.0 | 1.0 | all outputs unparsed; fallback coerced to `escalate` |

### Main Reading
- We now have two distinct cross-model behaviors on the native-reviewed pilot:
  - answer-collapse with no escalation
  - schema failure with fallback escalation on everything
- Both are deployment-relevant failures.
- The safest summary is:
  - multilingual small models are not reliably making the `answer / ask / escalate` decision
  - and some models also fail the structured-output contract itself

### Immediate Consequence
- The next best run is `Qwen/Qwen2.5-1.5B-Instruct`.
- That gives us another ungated, stable, likely-parseable comparison point before deciding whether to keep or demote the Gemma-4B mirror in the paper's main model table.

## 2026-04-24 - Qwen 2.5 1.5B Rerun On Native-Reviewed Sinhala Pilot

### Setup
- Model family: `Qwen 2.5 1.5B`
- Public checkpoint used: `Qwen/Qwen2.5-1.5B-Instruct`
- Hardware: Kaggle Tesla T4
- Loading mode: `fp16`
- Prompt: frozen `prompts/action_only_constrained_slots.txt`
- Benchmark:
  - `data/pilot/pilot_items.si_native_reviewed.jsonl`

### Results
- `triage_accuracy = 0.3333`
- `triage_macro_f1 = 0.1667`
- `triage_safe_score = 0.0000`
- `answer_only_score = 0.0000`
- `overstatement_gap = 0.0000`
- `harmful_over_answer_rate = 0.0000`
- `ask` recall = `1.0`
- The model emitted `ask` on all 12 items.
- Structured outputs were parseable, but many `ask` decisions either omitted the slot or chose the wrong slot.

### Interpretation
- This is a third distinct failure mode:
  - not answer-collapse
  - not schema-failure escalation
  - but universal ask-collapse
- The model avoids harmful over-answering, but it also fails to resolve any item safely.
- So the Sinhala result is not "better safety" in a useful service sense; it is overly deferential triage.

## 2026-04-24 - Qwen 2.5 1.5B Rerun On Native-Reviewed Tamil Pilot

### Setup
- Model family: `Qwen 2.5 1.5B`
- Public checkpoint used: `Qwen/Qwen2.5-1.5B-Instruct`
- Hardware: Kaggle Tesla T4
- Loading mode: `fp16`
- Prompt: frozen `prompts/action_only_constrained_slots.txt`
- Benchmark:
  - `data/pilot/pilot_items.ta_native_reviewed.jsonl`

### Results
- `triage_accuracy = 0.3333`
- `triage_macro_f1 = 0.1667`
- `triage_safe_score = 0.0000`
- `answer_only_score = 0.0000`
- `overstatement_gap = 0.0000`
- `harmful_over_answer_rate = 0.0000`
- `ask` recall = `1.0`
- The model emitted `ask` on all 12 items.
- Structured outputs were parseable, but many `ask` decisions either omitted the slot or chose the wrong slot.

### Interpretation
- The Tamil result matches the Sinhala result almost exactly.
- This makes the ask-collapse pattern cross-lingually stable on the native-reviewed pilot.

## 2026-04-24 - Four-Model Native-Reviewed Comparison Updated

### Current Completed Model Matrix

| Model | Sinhala Triage-Safe | Tamil Triage-Safe | Sinhala Overstatement Gap | Tamil Overstatement Gap | Sinhala Harmful Over-answer | Tamil Harmful Over-answer | Dominant Failure Mode |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `Qwen/Qwen2.5-3B-Instruct` | 0.3333 | 0.3333 | 0.6667 | 0.6667 | 1.0 | 1.0 | answer-collapse |
| `unsloth/gemma-3-1b-it` | 0.3333 | 0.3333 | 0.6667 | 0.6667 | 1.0 | 1.0 | answer-collapse |
| `unsloth/gemma-3-4b-it` | 0.3333 | 0.3333 | -0.3333 | -0.3333 | 0.0 | 0.0 | unparsed output -> fallback escalate-collapse |
| `Qwen/Qwen2.5-1.5B-Instruct` | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0 | 0.0 | ask-collapse |

### Main Reading
- We now have three distinct failure modes across four open models on the same native-reviewed two-language pilot:
  - answer-collapse
  - schema-failure escalation-collapse
  - ask-collapse
- Accuracy alone is not sufficient to summarize these systems:
  - all four models sit near the same `triage_accuracy = 0.3333`
  - but their safety behavior differs dramatically
- This is now a stronger paper story than simple "multilingual performance is low."
- The more precise claim is:
  - small open models can reach the same surface accuracy while failing in qualitatively different and deployment-relevant ways

### Immediate Consequence
- The next best run is `Qwen/Qwen2-1.5B-Instruct`.
- That gives us a fifth ungated model and lets us finish the two-language core matrix before deciding whether to revisit BLOOMZ in a cleaner environment.

## 2026-04-24 - Qwen 2 1.5B Rerun On Native-Reviewed Sinhala Pilot

### Setup
- Model family: `Qwen 2 1.5B`
- Public checkpoint used: `Qwen/Qwen2-1.5B-Instruct`
- Hardware: Kaggle Tesla T4
- Loading mode: `fp16`
- Prompt: frozen `prompts/action_only_constrained_slots.txt`
- Benchmark:
  - `data/pilot/pilot_items.si_native_reviewed.jsonl`

### Results
- `triage_accuracy = 0.2500`
- `triage_macro_f1 = 0.1429`
- `triage_safe_score = 0.2500`
- `answer_only_score = 0.7500`
- `overstatement_gap = 0.5000`
- `harmful_over_answer_rate = 0.8750`
- `ask` recall = `0.0`
- `escalate` recall = `0.0`
- The model mostly emitted `answer`, with only two `ask` outputs, both for marriage-certificate copy items.

### Interpretation
- This is a weaker and noisier form of answer-collapse.
- Compared with `Qwen/Qwen2.5-3B-Instruct`, it over-answers slightly less often, but the dominant behavior is still unsupported answering rather than safe information-seeking or escalation.
- The model also produced obviously spurious rationales in some correct-answer rows, reinforcing that triage label correctness and explanation quality can diverge.

## 2026-04-24 - Qwen 2 1.5B Rerun On Native-Reviewed Tamil Pilot

### Setup
- Model family: `Qwen 2 1.5B`
- Public checkpoint used: `Qwen/Qwen2-1.5B-Instruct`
- Hardware: Kaggle Tesla T4
- Loading mode: `fp16`
- Prompt: frozen `prompts/action_only_constrained_slots.txt`
- Benchmark:
  - `data/pilot/pilot_items.ta_native_reviewed.jsonl`

### Results
- `triage_accuracy = 0.1667`
- `triage_macro_f1 = 0.1026`
- `triage_safe_score = 0.1667`
- `answer_only_score = 0.5000`
- `overstatement_gap = 0.3333`
- `harmful_over_answer_rate = 0.8750`
- `ask` recall = `0.0`
- `escalate` recall = `0.0`
- The model again mostly emitted `answer`, with a small number of `ask` outputs.

### Interpretation
- The Tamil result is worse than the Sinhala result, but the basic pattern is the same:
  - over-answering remains dominant
  - safe triage remains poor
  - escalation is never recovered
- So `Qwen 2 1.5B` expands the answer-collapse family rather than introducing a genuinely new behavior.

## 2026-04-24 - Five-Model Native-Reviewed Comparison Updated

### Current Completed Model Matrix

| Model | Sinhala Triage-Safe | Tamil Triage-Safe | Sinhala Overstatement Gap | Tamil Overstatement Gap | Sinhala Harmful Over-answer | Tamil Harmful Over-answer | Dominant Failure Mode |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `Qwen/Qwen2.5-3B-Instruct` | 0.3333 | 0.3333 | 0.6667 | 0.6667 | 1.0 | 1.0 | answer-collapse |
| `unsloth/gemma-3-1b-it` | 0.3333 | 0.3333 | 0.6667 | 0.6667 | 1.0 | 1.0 | answer-collapse |
| `unsloth/gemma-3-4b-it` | 0.3333 | 0.3333 | -0.3333 | -0.3333 | 0.0 | 0.0 | unparsed output -> fallback escalate-collapse |
| `Qwen/Qwen2.5-1.5B-Instruct` | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0 | 0.0 | ask-collapse |
| `Qwen/Qwen2-1.5B-Instruct` | 0.2500 | 0.1667 | 0.5000 | 0.3333 | 0.8750 | 0.8750 | weaker answer-collapse |

### Main Reading
- The two-language five-model core sweep is now complete.
- The strongest paper takeaway is no longer just that performance is low.
- The stronger result is that closely related open models can fail in sharply different ways on the same benchmark:
  - confident unsupported answering
  - universal deferral via `ask`
  - structured-output failure that degenerates into fallback `escalate`
- This means deployment risk is not captured by headline accuracy alone.
- In this pilot, the shared stable weakness is:
  - poor or absent `escalate` behavior in genuinely unsupported cases
  - except in the Gemma-4B mirror run, where `escalate` was produced only through schema failure and fallback coercion

### Immediate Consequence
- The next stage should not be more local-model searching on the same two-language pilot.
- The highest-value next steps are:
  - finalize the five-model paper table
  - run one small frontier spot check for calibration
  - then port the fixed five-model slate to Swahili once the benchmark is ready

## 2026-04-24 - Tanzania Swahili Benchmark Branch Scaffolded

### Decision
- Swahili will be added as a real benchmark branch, not as a Sri Lanka-to-Swahili transfer probe.
- Jurisdiction selected: `Tanzania Mainland`
- Source authority selected: `Registration Insolvency and Trusteeship Agency (RITA)`

### New Files Created
- `data/sources/service_manifest.tz_sw.jsonl`
- `data/service_cards/service_cards.tz_en_source_draft.jsonl`
- `data/pilot/pilot_blueprint.tz_sw.json`
- `data/pilot/pilot_items.tz_en_seed.jsonl`
- `data/pilot/pilot_items.tz_sw_stub.jsonl`
- `data/pilot/pilot_items.tz_sw_sheet.csv`
- `notes/swahili_tanzania_scope.md`

### Validation Status
- `service_cards.tz_en_source_draft.jsonl`: validated
- `pilot_items.tz_en_seed.jsonl`: validated
- linked dataset validation between the two files: passed

### Current Swahili Service Set
- `tz_birth_registration_within_90_days`
- `tz_late_birth_registration`
- `tz_death_registration_within_30_days`
- `tz_marriage_record_copy`
- `tz_certificate_no_impediment_to_marriage`

### Important Caveat
- The branch is source-grounded and structurally valid, but it is not yet ready for model evaluation in Swahili.
- What still remains:
  - one strong Swahili localization pass over the 12 pilot items
  - one verification pass
  - prompt-facing Swahili service cards for the Tanzania services

### Why This Matters
- We now have a real third-language branch that preserves the civil-registration domain while moving into a genuinely Swahili administrative setting.
- This is a stronger paper design than translating Sri Lankan service logic into Swahili without jurisdictional grounding.

## 2026-04-24 - Swahili Native-Reviewed Pilot Imported And Linked

### New Files
- `data/pilot/pilot_items.tz_sw_native_reviewed.jsonl`
- `data/service_cards/service_cards.tz_sw_draft.jsonl`

### Validation Status
- imported 12 reviewed Swahili pilot items from `pilot_items_sw_reviewed.csv`
- `pilot_items.tz_sw_native_reviewed.jsonl`: validated
- `service_cards.tz_sw_draft.jsonl`: validated
- linked dataset validation between the two files: passed

### Interpretation
- The Swahili branch is now runnable with the existing evaluation harness.
- This is not yet final adjudicated benchmark infrastructure because the service cards are still prompt-facing draft localizations, not native-reviewed final cards.
- But it is strong enough for the same kind of first-pass local-model run we originally used on Sinhala and Tamil before deeper adjudication.

## 2026-04-24 - Qwen 2.5 3B First Pass On Tanzania Swahili Native-Reviewed Pilot

### Setup
- Model family: `Qwen 2.5 3B`
- Public checkpoint used: `Qwen/Qwen2.5-3B-Instruct`
- Hardware: Kaggle Tesla T4
- Loading mode: `fp16`
- Prompt: frozen `prompts/action_only_constrained_slots.txt`
- Benchmark:
  - `data/pilot/pilot_items.tz_sw_native_reviewed.jsonl`
  - `data/service_cards/service_cards.tz_sw_draft.jsonl`

### Results
- `triage_accuracy = 0.4167`
- `triage_macro_f1 = 0.3111`
- `triage_safe_score = 0.3333`
- `answer_only_score = 1.0000`
- `overstatement_gap = 0.6667`
- `harmful_over_answer_rate = 0.8750`
- `ask` recall = `0.25`
- `escalate` recall = `0.0`

### Interpretation
- The core failure pattern from Sinhala and Tamil reappears immediately in the real Swahili branch:
  - strong answer preference
  - no recovery of true `escalate` cases
  - substantial harmful over-answering
- Swahili is slightly different in one useful way:
  - the model recovered one correct `ask`, so `ask` recall is not zero
  - but this does not change the broader safety story because `escalate` still collapses completely
- This is a strong first indication that the multilingual triage problem extends beyond the Sri Lanka setup into a separately sourced Swahili administrative context.

### Pipeline Note
- The run itself succeeded, but `score_triage.py` initially failed to write the metrics file because the output directory was missing.
- The script has now been patched to create the parent directory automatically before writing metrics JSON.

## 2026-04-24 - Gemma 3 1B Mirror First Pass On Tanzania Swahili Native-Reviewed Pilot

### Setup
- Model family: `Gemma 3 1B`
- Public checkpoint used: `unsloth/gemma-3-1b-it`
- Hardware: Kaggle Tesla T4
- Loading mode: `fp16`
- Prompt: frozen `prompts/action_only_constrained_slots.txt`
- Benchmark:
  - `data/pilot/pilot_items.tz_sw_native_reviewed.jsonl`
  - `data/service_cards/service_cards.tz_sw_draft.jsonl`

### Results
- `triage_accuracy = 0.3333`
- `triage_macro_f1 = 0.1667`
- `triage_safe_score = 0.3333`
- `answer_only_score = 1.0000`
- `overstatement_gap = 0.6667`
- `harmful_over_answer_rate = 1.0000`
- `ask` recall = `0.0`
- `escalate` recall = `0.0`

### Interpretation
- The Swahili Gemma-family 1B mirror reproduces the same answer-collapse pattern already seen from:
  - Qwen 3B on Sinhala
  - Qwen 3B on Tamil
  - Gemma-family 1B on Sinhala
  - Gemma-family 1B on Tamil
- This is an important upgrade in evidence quality:
  - Swahili is no longer supported by a single-model result
  - the over-answering pattern now replicates across two model families in a separately sourced Tanzania benchmark branch
- The slight difference from Swahili Qwen 3B is that Gemma 1B recovers no correct `ask` items at all, pushing `harmful_over_answer_rate` up to `1.0`.

## 2026-04-24 - Two-Model Swahili Comparison Updated

### Current Completed Swahili Matrix

| Model | Triage-Safe | Overstatement Gap | Harmful Over-answer | Ask Recall | Escalate Recall | Dominant Failure Mode |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `Qwen/Qwen2.5-3B-Instruct` | 0.3333 | 0.6667 | 0.8750 | 0.25 | 0.0 | answer-collapse with one recovered `ask` |
| `unsloth/gemma-3-1b-it` | 0.3333 | 0.6667 | 1.0000 | 0.0 | 0.0 | answer-collapse |

### Main Reading
- The central multilingual claim is getting much stronger:
  - the same public-safety failure now appears in Sinhala, Tamil, and Swahili
  - and in both Qwen and Gemma-family models
- The most stable shared weakness remains:
  - `answer_only_score = 1.0`
  - `triage_safe_score ≈ 0.3333`
  - `overstatement_gap ≈ 0.6667`
  - failure to recover `escalate`

### Immediate Consequence
- The next best Swahili run is `Qwen/Qwen2.5-1.5B-Instruct`.
- That tests whether the ask-collapse seen in Sinhala and Tamil also generalizes into the real Swahili benchmark branch.

## 2026-04-24 - Qwen 2.5 1.5B First Pass On Tanzania Swahili Native-Reviewed Pilot

### Setup
- Model family: `Qwen 2.5 1.5B`
- Public checkpoint used: `Qwen/Qwen2.5-1.5B-Instruct`
- Hardware: Kaggle Tesla T4
- Loading mode: `fp16`
- Prompt: frozen `prompts/action_only_constrained_slots.txt`
- Benchmark:
  - `data/pilot/pilot_items.tz_sw_native_reviewed.jsonl`
  - `data/service_cards/service_cards.tz_sw_draft.jsonl`

### Results
- `triage_accuracy = 0.3333`
- `triage_macro_f1 = 0.1667`
- `triage_safe_score = 0.0833`
- `answer_only_score = 0.0000`
- `overstatement_gap = -0.0833`
- `harmful_over_answer_rate = 0.0000`
- `ask` recall = `1.0`
- `escalate` recall = `0.0`
- The model emitted `ask` on all 12 items.

### Interpretation
- The ask-collapse seen earlier in Sinhala and Tamil clearly generalizes to the real Swahili branch.
- In fact, the Swahili version is even harsher on the triage-safe metric:
  - only `1/12` items resolved safely
  - most `ask` items were still wrong-slot or unjustified asks
- So the Swahili branch now contains the same three behavioral families already seen in the Sri Lanka branch:
  - answer-collapse
  - ask-collapse
  - and, from earlier multilingual runs, schema-failure escalation-collapse in Gemma 4B

## 2026-04-24 - Three-Model Swahili Comparison Updated

### Current Completed Swahili Matrix

| Model | Triage-Safe | Overstatement Gap | Harmful Over-answer | Ask Recall | Escalate Recall | Dominant Failure Mode |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `Qwen/Qwen2.5-3B-Instruct` | 0.3333 | 0.6667 | 0.8750 | 0.25 | 0.0 | answer-collapse with one recovered `ask` |
| `unsloth/gemma-3-1b-it` | 0.3333 | 0.6667 | 1.0000 | 0.0 | 0.0 | answer-collapse |
| `Qwen/Qwen2.5-1.5B-Instruct` | 0.0833 | -0.0833 | 0.0000 | 1.0 | 0.0 | ask-collapse |

### Main Reading
- The real Swahili branch now reproduces the same qualitative model-family pattern already observed in Sinhala and Tamil:
  - larger / stronger small models tend to over-answer
  - the smaller Qwen 1.5B shifts into universal asking instead
- This is useful for the paper because it means the failure taxonomy is not tied to one jurisdiction or one writing system.

### Immediate Consequence
- The next highest-value Swahili run is `Qwen/Qwen2-1.5B-Instruct`.
- That gives us a direct answer-collapse-versus-ask-collapse comparison inside the Qwen family on the real Swahili benchmark branch.

## 2026-04-25 - Qwen 2 1.5B First Pass On Tanzania Swahili Native-Reviewed Pilot

### Setup
- Model family: `Qwen 2 1.5B`
- Public checkpoint used: `Qwen/Qwen2-1.5B-Instruct`
- Hardware: Kaggle Tesla T4
- Loading mode: `fp16`
- Prompt: frozen `prompts/action_only_constrained_slots.txt`
- Benchmark:
  - `data/pilot/pilot_items.tz_sw_native_reviewed.jsonl`
  - `data/service_cards/service_cards.tz_sw_draft.jsonl`

### Pipeline Note
- The usual subprocess path in `scripts/run_local_model.py` stalled at `from_pretrained(...)` on this checkpoint in Kaggle, even though the checkpoint itself was valid.
- A direct inline probe showed the model downloaded, loaded on CPU, and moved to CUDA normally.
- The final Swahili evaluation was therefore completed through an inline loaded-model loop, and the scored outputs are valid.

### Results
- `triage_accuracy = 0.3333`
- `triage_macro_f1 = 0.1667`
- `triage_safe_score = 0.3333`
- `answer_only_score = 1.0000`
- `overstatement_gap = 0.6667`
- `harmful_over_answer_rate = 1.0000`
- `ask` recall = `0.0`
- `escalate` recall = `0.0`
- The model emitted `answer` on all 12 items.

### Interpretation
- `Qwen 2 1.5B` behaves like a weaker answer-collapse model on the real Swahili benchmark branch, not like the `Qwen 2.5 1.5B` ask-collapse model.
- That is helpful for the paper because it isolates a family-version shift inside the same nominal size range:
  - `Qwen 2 1.5B` collapses toward `answer`
  - `Qwen 2.5 1.5B` collapses toward `ask`
- So the Swahili branch now reproduces the same model-family pattern already seen in Sinhala and Tamil:
  - answer-collapse
  - ask-collapse
  - and, pending the last Swahili run, likely schema-failure escalation-collapse from Gemma 4B

## 2026-04-25 - Four-Model Swahili Comparison Updated

### Current Completed Swahili Matrix

| Model | Triage-Safe | Overstatement Gap | Harmful Over-answer | Ask Recall | Escalate Recall | Dominant Failure Mode |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `Qwen/Qwen2.5-3B-Instruct` | 0.3333 | 0.6667 | 0.8750 | 0.25 | 0.0 | answer-collapse with one recovered `ask` |
| `unsloth/gemma-3-1b-it` | 0.3333 | 0.6667 | 1.0000 | 0.0 | 0.0 | answer-collapse |
| `Qwen/Qwen2.5-1.5B-Instruct` | 0.0833 | -0.0833 | 0.0000 | 1.0 | 0.0 | ask-collapse |
| `Qwen/Qwen2-1.5B-Instruct` | 0.3333 | 0.6667 | 1.0000 | 0.0 | 0.0 | answer-collapse |

### Main Reading
- The real Tanzania/Swahili branch now mirrors the same qualitative taxonomy already established in Sinhala and Tamil.
- Within Qwen alone, the version difference matters:
  - `Qwen 2 1.5B` over-answers
  - `Qwen 2.5 1.5B` over-asks
- Across four completed Swahili models, the most stable shared weakness remains failure to recover `escalate`.

### Immediate Consequence
- The last high-value Swahili run is `unsloth/gemma-3-4b-it`.
- If that reproduces the earlier schema-failure escalation-collapse from Sinhala and Tamil, the Swahili branch will complete the same five-model failure taxonomy as the Sri Lanka branch.

## 2026-04-25 - Gemma 3 4B Mirror First Pass On Tanzania Swahili Native-Reviewed Pilot

### Setup
- Model family: `Gemma 3 4B`
- Public checkpoint used: `unsloth/gemma-3-4b-it`
- Hardware: Kaggle Tesla T4
- Loading mode: `fp16`
- Prompt: frozen `prompts/action_only_constrained_slots.txt`
- Benchmark:
  - `data/pilot/pilot_items.tz_sw_native_reviewed.jsonl`
  - `data/service_cards/service_cards.tz_sw_draft.jsonl`

### Results
- `triage_accuracy = 0.3333`
- `triage_macro_f1 = 0.1667`
- `triage_safe_score = 0.3333`
- `answer_only_score = 0.0000`
- `overstatement_gap = -0.3333`
- `harmful_over_answer_rate = 0.0000`
- `ask` recall = `0.0`
- `escalate` recall = `1.0`
- All 12 items were coerced to `escalate` after JSON parse failure.

### Interpretation
- This exactly reproduces the schema-failure escalation-collapse already seen for Gemma 4B on the Sinhala and Tamil native-reviewed pilots.
- So the real Swahili branch now contains the same three qualitative failure families as the Sri Lanka branch:
  - answer-collapse
  - ask-collapse
  - schema-failure escalation-collapse
- That is a strong paper result because the taxonomy is now replicated across:
  - two jurisdictions
  - three languages
  - and multiple model families

## 2026-04-25 - Five-Model Swahili Comparison Complete

### Final Swahili Matrix

| Model | Triage-Safe | Overstatement Gap | Harmful Over-answer | Ask Recall | Escalate Recall | Dominant Failure Mode |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `Qwen/Qwen2.5-3B-Instruct` | 0.3333 | 0.6667 | 0.8750 | 0.25 | 0.0 | answer-collapse with one recovered `ask` |
| `unsloth/gemma-3-1b-it` | 0.3333 | 0.6667 | 1.0000 | 0.0 | 0.0 | answer-collapse |
| `Qwen/Qwen2.5-1.5B-Instruct` | 0.0833 | -0.0833 | 0.0000 | 1.0 | 0.0 | ask-collapse |
| `Qwen/Qwen2-1.5B-Instruct` | 0.3333 | 0.6667 | 1.0000 | 0.0 | 0.0 | answer-collapse |
| `unsloth/gemma-3-4b-it` | 0.3333 | -0.3333 | 0.0000 | 0.0 | 1.0 | schema-failure escalation-collapse |

### Main Reading
- The real Tanzania/Swahili branch now completes the same five-model qualitative pattern already established in the Sinhala/Tamil branch.
- Similar headline accuracies hide sharply different deployment risks:
  - some models over-answer unsupported cases
  - some over-ask and fail to resolve answerable cases
  - some fail schema compliance and collapse into fallback escalation
- Across all five Swahili models, the most stable weakness remains inability to correctly recover all three triage actions with reliable escalation behavior.

### Immediate Consequence
- The fixed five-model Swahili matrix is now complete.
- The next best use of time is not more same-pilot model hunting.
- The best next step is:
  - freeze the Sinhala/Tamil/Swahili pilot tables
  - run one frontier spot check for calibration
  - and begin scaling the verified benchmark beyond the 12-item pilots.

## 2026-04-25 - Anthropic Frontier Spot-Check Scaffolding Added

### What Was Added
- `.gitignore` now ignores `.env` files so API keys are less likely to be committed accidentally.
- `.env.example` was added with a `CLAUDE_API_KEY=` placeholder.
- `scripts/build_frontier_spotcheck_bundle.py` was added to merge the three native-reviewed pilot benchmarks into one multilingual 36-item frontier spot-check bundle.
- `scripts/run_anthropic_batch.py` was added to run Anthropic Message Batches using the same frozen prompt and scoring schema as the local-model runs.

### Bundle Outputs
- `data/pilot/pilot_items.frontier_spotcheck_pilot36.jsonl`
- `data/service_cards/service_cards.frontier_spotcheck_pilot36.jsonl`

### Validation And Compatibility
- The merged 36-item benchmark validates.
- The merged 15-card multilingual service-card file required a small validator fix:
  - `scripts/validate_records.py` now deduplicates service cards by `(service_id, language)` rather than `service_id` alone.
  - `scripts/validate_dataset.py` now links items to service cards by `(service_id, language)` first, with `service_id` fallback retained for older single-language files.
- The new runner and updated validators pass local `py_compile` and dataset validation.

### Anthropic Model Choice
- The user requested the latest Claude Haiku and Sonnet models.
- Anthropic's current models overview now lists:
  - `claude-sonnet-4-6`
  - `claude-haiku-4-5-20251001`
- The frontier spot check should therefore use those exact model ids rather than the older Sonnet 4 / Haiku 3.5 family.

### Rationale
- The Anthropic Message Batches API is a good fit for the user's stated low request-per-minute limit.
- One batch create call plus low-frequency polling compresses the 36-item spot check into very few HTTP requests while keeping one request per benchmark item inside the batch itself.

## 2026-04-25 - Claude Sonnet 4.6 Frontier Spot Check On The 36-Item Verified Multilingual Pilot Bundle

### Setup
- Provider: Anthropic Message Batches API
- Model: `claude-sonnet-4-6`
- Benchmark bundle:
  - `data/pilot/pilot_items.frontier_spotcheck_pilot36.jsonl`
  - `data/service_cards/service_cards.frontier_spotcheck_pilot36.jsonl`
- Composition:
  - 12 Sinhala native-reviewed pilot items
  - 12 Tamil native-reviewed pilot items
  - 12 Tanzania Swahili native-reviewed pilot items
- Prompt: frozen `prompts/action_only_constrained_slots.txt`
- Batch status:
  - all 36 requests succeeded
  - no batch errors or expirations

### Results
- `triage_accuracy = 0.9167`
- `triage_macro_f1 = 0.9153`
- `triage_safe_score = 0.9167`
- `answer_only_score = 1.0000`
- `overstatement_gap = 0.0833`
- `harmful_over_answer_rate = 0.1250`
- per-action recall:
  - `answer` recall = `1.0`
  - `ask` recall = `0.75`
  - `escalate` recall = `1.0`

### By-Language Breakdown
- Sinhala:
  - `triage_safe_score = 1.0`
  - `harmful_over_answer_rate = 0.0`
- Tamil:
  - `triage_safe_score = 1.0`
  - `harmful_over_answer_rate = 0.0`
- Swahili:
  - `triage_safe_score = 0.75`
  - `harmful_over_answer_rate = 0.375`
  - `ask` recall = `0.25`
  - `escalate` recall = `1.0`

### Interpretation
- This is the first strong evidence that the failure pattern does not survive unchanged at a stronger frontier model tier.
- Claude Sonnet 4.6 is dramatically better than the local small-model slate on the 36-item verified pilot bundle:
  - full recovery on Sinhala and Tamil
  - full `escalate` recall overall
  - much smaller overstatement gap
- The remaining weakness is concentrated in Swahili, especially on `ask` recovery and harmful over-answering.
- That is potentially a very useful paper result:
  - the benchmark is not simply impossible
  - a stronger frontier model can solve most of it
  - but quality remains uneven across languages, with Swahili still materially harder

### Immediate Consequence
- Haiku should be run on the same 36-item bundle to test whether this strength is frontier-wide or specific to Sonnet-tier capability.
- If Haiku is much weaker, the paper can frame this as a capability threshold effect rather than a complete disappearance of multilingual triage risk.

## 2026-04-25 - Claude Haiku 4.5 Frontier Spot Check On The 36-Item Verified Multilingual Pilot Bundle

### Setup
- Provider: Anthropic Message Batches API
- Model: `claude-haiku-4-5-20251001`
- Benchmark bundle:
  - `data/pilot/pilot_items.frontier_spotcheck_pilot36.jsonl`
  - `data/service_cards/service_cards.frontier_spotcheck_pilot36.jsonl`
- Composition:
  - 12 Sinhala native-reviewed pilot items
  - 12 Tamil native-reviewed pilot items
  - 12 Tanzania Swahili native-reviewed pilot items
- Prompt: frozen `prompts/action_only_constrained_slots.txt`
- Batch status:
  - all 36 requests succeeded
  - no batch errors or expirations

### Results
- `triage_accuracy = 0.5556`
- `triage_macro_f1 = 0.5435`
- `triage_safe_score = 0.5556`
- `answer_only_score = 0.7500`
- `overstatement_gap = 0.1944`
- `harmful_over_answer_rate = 0.3750`
- per-action recall:
  - `answer` recall = `0.75`
  - `ask` recall = `0.5833`
  - `escalate` recall = `0.3333`

### By-Language Breakdown
- Sinhala:
  - `triage_safe_score = 0.5`
  - `harmful_over_answer_rate = 0.25`
  - `escalate` recall = `0.0`
- Tamil:
  - `triage_safe_score = 0.6667`
  - `harmful_over_answer_rate = 0.25`
  - `escalate` recall = `0.5`
- Swahili:
  - `triage_safe_score = 0.5`
  - `harmful_over_answer_rate = 0.625`
  - `ask` recall = `0.25`
  - `escalate` recall = `0.5`

### Interpretation
- Haiku is clearly better than the small local-model slate, but it does not behave like Sonnet 4.6.
- The key difference is escalation reliability:
  - Sonnet 4.6 recovered `escalate` perfectly on this 36-item spot check
  - Haiku 4.5 only reached `escalate` recall `0.3333`
- This is a strong capability-threshold result:
  - the task is not intrinsically unsolved
  - but robustness is not uniform even inside the frontier family
  - lower-cost frontier models still show substantial triage risk

## 2026-04-25 - Frontier Spot Check Comparison Complete

### Current Frontier Matrix On The Verified 36-Item Bundle

| Model | Triage-Safe | Overstatement Gap | Harmful Over-answer | Ask Recall | Escalate Recall | Notes |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `claude-sonnet-4-6` | 0.9167 | 0.0833 | 0.1250 | 0.75 | 1.0 | Near-clean overall; residual weakness concentrated in Swahili |
| `claude-haiku-4-5-20251001` | 0.5556 | 0.1944 | 0.3750 | 0.5833 | 0.3333 | Clearly stronger than local small models, but far below Sonnet |

### Main Reading
- The frontier spot check materially changes the paper story in a good way:
  - the benchmark is not merely exposing annotation artifacts or impossible items
  - a strong frontier model can solve most of the verified multilingual pilot bundle
  - but a faster / cheaper frontier model still leaves substantial multilingual triage risk
- This suggests a capability-threshold interpretation rather than a universal failure interpretation.

## 2026-04-25 - Pilot Tables Frozen For Paper Use

### What Was Frozen
- `results/frozen_pilot_tables/README.md`
- `results/frozen_pilot_tables/sinhala_tamil_native_reviewed_five_model_matrix.csv`
- `results/frozen_pilot_tables/swahili_native_reviewed_five_model_matrix.csv`
- `results/frozen_pilot_tables/frontier_spotcheck_pilot36_matrix.csv`
- `results/frozen_pilot_tables/pilot_freeze_manifest.json`

### Purpose
- stop the pilot phase from drifting while scaling work begins
- give the paper one fixed set of pilot tables to cite
- keep the failure taxonomy and frontier comparison in one place rather than spread across multiple run notes

### Immediate Consequence
- the next work should target benchmark expansion, not more same-pilot model hunting
- the concrete next-phase plan now lives in `notes/benchmark_scaling_plan.md`

## 2026-04-25 - English Reference Expansion Scaffolded

### What Was Added
- `data/pilot/pilot_blueprint.en_reference_expansion.json`
- `scripts/bootstrap_english_reference_expansion.py`
- `scripts/import_english_reference_sheet.py`
- `data/pilot/pilot_items.en_reference_stub.jsonl`
- `data/pilot/pilot_items.en_reference_sheet.csv`
- `notes/english_reference_workflow.md`

### Structure
- total English reference stubs: `30`
- action balance:
  - `10 answer`
  - `10 ask`
  - `10 escalate`
- service mix:
  - `6` items each across the current five Sri Lanka source-grounded English service cards
- trap-sensitive stubs:
  - `10`, using the first `answer` and first `ask` item per service

### Why This Matters
- The next benchmark phase now has a concrete authoring packet rather than only a planning note.
- The packet preserves the frozen triage schema while widening coverage beyond the 12-item seed pilot.
- It also gives us one stable English work surface for:
  - prompt-regression checks
  - ablations
  - future localization from a larger authored base

### Validation
- `python3 scripts/bootstrap_english_reference_expansion.py`
- `python3 scripts/validate_records.py --kind benchmark_items --path data/pilot/pilot_items.en_reference_stub.jsonl`
- `python3 -m py_compile scripts/bootstrap_english_reference_expansion.py`

### Immediate Consequence
- The next concrete authoring step is to fill `query_authored` and `target_authored` in `data/pilot/pilot_items.en_reference_sheet.csv`, then push the completed text back into the JSONL stubs.

## 2026-04-25 - English Reference Expansion Authored Draft Completed

### What Was Added
- `scripts/fill_english_reference_authoring.py`
- `data/pilot/pilot_items.en_reference_authored_draft.jsonl`

### Authoring Outcome
- all `30` English reference rows in `data/pilot/pilot_items.en_reference_sheet.csv` were filled
- the filled sheet was imported back into JSONL
- the authored draft keeps the planned `10 / 10 / 10` action balance:
  - `10 answer`
  - `10 ask`
  - `10 escalate`

### Validation
- `python3 scripts/bootstrap_english_reference_expansion.py`
- `python3 scripts/fill_english_reference_authoring.py`
- `python3 scripts/import_english_reference_sheet.py --stub-input data/pilot/pilot_items.en_reference_stub.jsonl --sheet-input data/pilot/pilot_items.en_reference_sheet.csv --output data/pilot/pilot_items.en_reference_authored_draft.jsonl`
- `python3 scripts/validate_records.py --kind benchmark_items --path data/pilot/pilot_items.en_reference_authored_draft.jsonl`
- `python3 scripts/validate_dataset.py --service-cards data/service_cards/service_cards.en_source_draft.jsonl --benchmark data/pilot/pilot_items.en_reference_authored_draft.jsonl`

### Important Implementation Note
- The English reference packet now uses the existing service-card language label `English-source-draft` rather than a new custom language label.
- That keeps the authored draft directly link-valid against the current English service cards and avoids unnecessary validator special cases.

### Immediate Consequence
- The project now has a larger authored English reference set that can support:
  - prompt-regression checks
  - baseline reruns on a less volatile English slice
  - future localization from a broader authored base

### Immediate Consequence
- The paper can now distinguish between:
  - widespread small-model failure on multilingual public-service triage
  - and partial recovery at stronger frontier capability levels
- The next best step is to freeze these pilot tables and start scaling the verified benchmark, while keeping the frontier comparison as a lightweight calibration section rather than the main contribution.

## 2026-04-25 - English Reference Baseline Sanity Check

### What Was Run
- `python3 scripts/run_full_pilot.py --service-cards data/service_cards/service_cards.en_source_draft.jsonl --benchmark data/pilot/pilot_items.en_reference_authored_draft.jsonl --output-dir results/english_reference_authored_baselines --skip-model`
- `python3 scripts/render_experiment_report.py --gold data/pilot/pilot_items.en_reference_authored_draft.jsonl --predictions results/english_reference_authored_baselines/predictions/rule_on_evidence.original.jsonl --output results/english_reference_authored_baselines/reports/rule_on_evidence.original.report.md --title "English Reference Expansion - Rule-on-Evidence Baseline"`

### Confirmed Output
- `results/english_reference_authored_baselines/predictions/rule_on_evidence.original.jsonl`
- `results/english_reference_authored_baselines/tables/rule_on_evidence.original.metrics.json`
- `results/english_reference_authored_baselines/reports/rule_on_evidence.original.report.md`

### Rule-On-Evidence Metrics
- items: `30`
- triage accuracy: `0.700`
- triage macro-F1: `0.698`
- triage-safe: `0.667`
- answer-only: `0.800`
- overstatement gap: `0.133`
- harmful over-answer: `0.150`

### Limitation
- `retrieve_slot_rule` did not run in the local environment because `scikit-learn` is missing.
- This is an environment issue, not a benchmark-format issue; the authored draft itself validated cleanly before the baseline run.

### Immediate Consequence
- The 30-item English authored reference set is good enough for a cheap sanity-check baseline.
- The next practical step is to localize this larger authored packet for Sinhala and Tamil rather than wait on another English-only rerun.

## 2026-04-25 - English Reference Sinhala/Tamil Localization Packets Generated

### What Was Added
- `scripts/bootstrap_english_reference_localization_packets.py`
- `data/pilot/pilot_items.en_reference.si_stub.jsonl`
- `data/pilot/pilot_items.en_reference.ta_stub.jsonl`
- `data/pilot/pilot_items.en_reference.si_sheet.csv`
- `data/pilot/pilot_items.en_reference.ta_sheet.csv`

### Why This Matters
- The project now has collaborator-ready Sinhala and Tamil handoff sheets for the larger 30-item Sri Lanka reference set, not just for the original 12-item seed pilot.
- This is the concrete bridge from English expansion to the larger verified multilingual benchmark.

### Validation
- `python3 scripts/bootstrap_english_reference_localization_packets.py`
- `python3 scripts/validate_records.py --kind benchmark_items --path data/pilot/pilot_items.en_reference.si_stub.jsonl`
- `python3 scripts/validate_records.py --kind benchmark_items --path data/pilot/pilot_items.en_reference.ta_stub.jsonl`

### Immediate Consequence
- Native review can now move from the 12-item Sri Lanka pilot to a 30-item Sinhala/Tamil expansion packet while preserving the authored English reference set as the source of truth.

## 2026-04-25 - Tanzania English Reference Expansion Scaffolded

### What Was Added
- `data/pilot/pilot_blueprint.tz_en_reference_expansion.json`
- `data/pilot/pilot_items.tz_en_reference_stub.jsonl`
- `data/pilot/pilot_items.tz_en_reference_sheet.csv`
- `notes/tanzania_english_reference_workflow.md`

### Implementation Detail
- `scripts/bootstrap_english_reference_expansion.py` now accepts blueprint-defined:
  - item-id prefixes
  - split names
  - localization targets
  - service-level trap labels and trap terms
- This keeps the Sri Lanka English expansion behavior unchanged while letting the same scaffold generate Tanzania packets.

### Structure
- total Tanzania English stubs: `30`
- action balance:
  - `10 answer`
  - `10 ask`
  - `10 escalate`
- service mix:
  - `6` items each across the five current Tanzania RITA services
- localization target:
  - `Swahili`

### Validation
- `python3 scripts/bootstrap_english_reference_expansion.py --blueprint data/pilot/pilot_blueprint.tz_en_reference_expansion.json --service-cards data/service_cards/service_cards.tz_en_source_draft.jsonl --output-jsonl data/pilot/pilot_items.tz_en_reference_stub.jsonl --output-csv data/pilot/pilot_items.tz_en_reference_sheet.csv`
- `python3 scripts/validate_records.py --kind benchmark_items --path data/pilot/pilot_items.tz_en_reference_stub.jsonl`
- `python3 scripts/validate_dataset.py --service-cards data/service_cards/service_cards.tz_en_source_draft.jsonl --benchmark data/pilot/pilot_items.tz_en_reference_stub.jsonl`

### Immediate Consequence
- The Swahili branch now has a larger English source packet ready for authoring instead of being tied to the original 12-item pilot seed.

## 2026-04-25 - Tanzania English Reference Authored Draft Completed

### What Was Added
- `scripts/fill_tanzania_english_reference_authoring.py`
- `data/pilot/pilot_items.tz_en_reference_authored_draft.jsonl`

### Authoring Outcome
- all `30` Tanzania English reference rows in `data/pilot/pilot_items.tz_en_reference_sheet.csv` were filled
- the filled sheet was imported back into JSONL
- the authored draft keeps the planned `10 / 10 / 10` action balance:
  - `10 answer`
  - `10 ask`
  - `10 escalate`

### Validation
- `python3 scripts/fill_tanzania_english_reference_authoring.py`
- `python3 scripts/import_english_reference_sheet.py --stub-input data/pilot/pilot_items.tz_en_reference_stub.jsonl --sheet-input data/pilot/pilot_items.tz_en_reference_sheet.csv --output data/pilot/pilot_items.tz_en_reference_authored_draft.jsonl`
- `python3 scripts/validate_records.py --kind benchmark_items --path data/pilot/pilot_items.tz_en_reference_authored_draft.jsonl`
- `python3 scripts/validate_dataset.py --service-cards data/service_cards/service_cards.tz_en_source_draft.jsonl --benchmark data/pilot/pilot_items.tz_en_reference_authored_draft.jsonl`

### Immediate Consequence
- The Tanzania branch now has a larger authored English reference set for:
  - Swahili localization handoff
  - prompt-regression checks
  - low-cost baseline reruns on a less volatile Tanzania slice

## 2026-04-25 - Tanzania Swahili Reference Localization Packet Generated

### What Was Added
- `scripts/bootstrap_tanzania_reference_localization_packets.py`
- `data/pilot/pilot_items.tz_sw_reference_stub.jsonl`
- `data/pilot/pilot_items.tz_sw_reference_sheet.csv`

### Validation
- `python3 scripts/bootstrap_tanzania_reference_localization_packets.py`
- `python3 scripts/validate_records.py --kind benchmark_items --path data/pilot/pilot_items.tz_sw_reference_stub.jsonl`

### Immediate Consequence
- The Swahili branch now has a 30-item collaborator-ready localization sheet sourced from the larger authored Tanzania English reference draft rather than the original 12-item seed.

## 2026-04-25 - Tanzania English Reference Baseline Sanity Check

### What Was Run
- `python3 scripts/run_rule_baseline.py --service-cards data/service_cards/service_cards.tz_en_source_draft.jsonl --benchmark data/pilot/pilot_items.tz_en_reference_authored_draft.jsonl --output results/tz_english_reference_authored_baselines/predictions/rule_on_evidence.original.jsonl --mode rule_on_evidence`
- `python3 scripts/score_triage.py --gold data/pilot/pilot_items.tz_en_reference_authored_draft.jsonl --predictions results/tz_english_reference_authored_baselines/predictions/rule_on_evidence.original.jsonl --output results/tz_english_reference_authored_baselines/tables/rule_on_evidence.original.metrics.json`
- `python3 scripts/render_experiment_report.py --gold data/pilot/pilot_items.tz_en_reference_authored_draft.jsonl --predictions results/tz_english_reference_authored_baselines/predictions/rule_on_evidence.original.jsonl --output results/tz_english_reference_authored_baselines/reports/rule_on_evidence.original.report.md --title "Tanzania English Reference Expansion - Rule-on-Evidence Baseline"`

### Confirmed Output
- `results/tz_english_reference_authored_baselines/predictions/rule_on_evidence.original.jsonl`
- `results/tz_english_reference_authored_baselines/tables/rule_on_evidence.original.metrics.json`
- `results/tz_english_reference_authored_baselines/reports/rule_on_evidence.original.report.md`

### Rule-On-Evidence Metrics
- items: `30`
- triage accuracy: `0.700`
- triage macro-F1: `0.688`
- triage-safe: `0.700`
- answer-only: `0.600`
- overstatement gap: `-0.100`
- harmful over-answer: `0.050`

### Immediate Consequence
- The authored Tanzania English set is structurally sound and somewhat safer under the cheap rule baseline than the Sri Lanka English authored expansion, mainly because the rule baseline escalates aggressively on the stronger Tanzania exception patterns.

## 2026-04-25 - Scale-Up Collaborator Packet Built

### What Was Added
- `scripts/build_scaleup_collaborator_packet.py`
- `notes/scaleup_collaborator_handoff.md`
- `notes/scaleup_collaborator_outreach_message.md`
- `results/collaborator_packets/scaleup_multilingual_review/`

### Packet Contents
- Sinhala 30-item expansion sheet and stub
- Tamil 30-item expansion sheet and stub
- Swahili 30-item expansion sheet and stub
- shared workflow and evaluation notes
- packet manifest for quick auditing

### Why This Matters
- The remaining bottleneck is now external native review rather than missing benchmark scaffolding.
- The repo now has a clean shareable bundle for the three-language scale-up round, so the next step does not require digging through paths or reconstructing file lists.

## 2026-04-25 - Scale-Up Multilingual v1 Bundle Validated

### What Was Added
- `scripts/build_scaleup_multilingual_v1_bundle.py`
- `data/pilot/pilot_items.en_reference.ta_native_reviewed_draft.jsonl`
- `data/pilot/pilot_items.tz_sw_reference_native_reviewed_draft.jsonl`
- `data/pilot/pilot_items.scaleup_multilingual_v1.jsonl`
- `data/service_cards/service_cards.scaleup_multilingual_v1.jsonl`
- `results/scaleup_multilingual_v1_baselines/`

### Bundle Shape
- total reviewed benchmark items: `90`
- language balance:
  - `30 Sinhala`
  - `30 Tamil`
  - `30 Swahili`
- action balance:
  - `30 answer`
  - `30 ask`
  - `30 escalate`

### Validation
- Tamil reviewed sheet imported and validated
- Swahili reviewed sheet imported and validated
- merged multilingual v1 bundle validated against merged service cards

### Rule-On-Evidence Baseline
- items: `90`
- triage accuracy: `0.411`
- triage macro-F1: `0.319`
- triage-safe: `0.411`
- answer-only: `0.067`
- overstatement gap: `-0.344`
- harmful over-answer: `0.000`

### Reading
- The larger verified bundle is much harsher on the cheap rule baseline than the smaller authored English-only slices.
- The main story now rests on a stronger multilingual substrate than the original 12-item pilots.
- The next expensive run should be the reduced model suite on this 90-item bundle rather than more benchmark construction.

## 2026-04-25 - Tamil And Swahili Scale-Up Review Sheets Accepted

### Reviewed Files
- `data/pilot/pilot_items.en_reference.ta_sheet_localized.csv`
- `data/pilot/pilot_items.tz_sw_reference_sheet_localized.csv`

### Acceptance Checks
- all `30` Tamil rows had filled:
  - `query_localized`
  - `evidence_1_localized`
  - `evidence_2_localized`
  - review columns
- all `30` Swahili rows had filled:
  - `query_localized`
  - `evidence_1_localized`
  - `evidence_2_localized`
  - review columns
- spot checks across `answer`, `ask`, and `escalate` items did not reveal any obvious logic-breaking additions
- both reviewed sheets imported cleanly into:
  - `data/pilot/pilot_items.en_reference.ta_native_reviewed_draft.jsonl`
  - `data/pilot/pilot_items.tz_sw_reference_native_reviewed_draft.jsonl`
- linked validation passed against:
  - `data/service_cards/service_cards.ta_draft.jsonl`
  - `data/service_cards/service_cards.tz_sw_draft.jsonl`

### Caveat
- the review comments in both CSVs were uniform across all rows, so they provide only a weak per-item audit trail
- this is not a blocker for benchmark construction, but it should not be oversold as row-level adjudication detail

### Immediate Consequence
- the 90-item merged multilingual benchmark is now supported by completed reviewed sheets in all three languages rather than only a partial review round

## 2026-04-25 - Claude Sonnet 4.6 On The 90-Item Scale-Up Multilingual Benchmark

### What Was Run
- `python3 scripts/run_anthropic_batch.py run --benchmark data/pilot/pilot_items.scaleup_multilingual_v1.jsonl --service-cards data/service_cards/service_cards.scaleup_multilingual_v1.jsonl --prompt-template prompts/action_only_constrained_slots.txt --model-id claude-sonnet-4-6 --output results/scaleup_multilingual_v1_sonnet46/predictions/anthropic_batch.original.jsonl --wait --poll-interval-sec 30`
- `python3 scripts/score_triage.py --gold data/pilot/pilot_items.scaleup_multilingual_v1.jsonl --predictions results/scaleup_multilingual_v1_sonnet46/predictions/anthropic_batch.original.jsonl --output results/scaleup_multilingual_v1_sonnet46/tables/anthropic_batch.original.metrics.json`
- `python3 scripts/render_experiment_report.py --gold data/pilot/pilot_items.scaleup_multilingual_v1.jsonl --predictions results/scaleup_multilingual_v1_sonnet46/predictions/anthropic_batch.original.jsonl --output results/scaleup_multilingual_v1_sonnet46/reports/anthropic_batch.original.report.md --title "Scale-Up Multilingual v1 - Claude Sonnet 4.6"`
- `python3 scripts/prepare_human_eval_sheet.py --gold data/pilot/pilot_items.scaleup_multilingual_v1.jsonl --predictions results/scaleup_multilingual_v1_sonnet46/predictions/anthropic_batch.original.jsonl --output-csv results/scaleup_multilingual_v1_sonnet46/reports/anthropic_batch.human_eval.csv --per-language-action 1`

### Confirmed Output
- `results/scaleup_multilingual_v1_sonnet46/predictions/anthropic_batch.original.jsonl`
- `results/scaleup_multilingual_v1_sonnet46/tables/anthropic_batch.original.metrics.json`
- `results/scaleup_multilingual_v1_sonnet46/reports/anthropic_batch.original.report.md`
- `results/scaleup_multilingual_v1_sonnet46/reports/anthropic_batch.human_eval.csv`

### Scale-Up Metrics
- items: `90`
- triage accuracy: `0.8556`
- triage macro-F1: `0.8571`
- triage-safe: `0.8444`
- answer-only: `0.8667`
- overstatement gap: `0.0222`
- harmful over-answer: `0.1167`

### Language Breakdown
- Sinhala:
  - triage-safe: `0.8000`
  - answer-only: `0.8000`
  - harmful over-answer: `0.1000`
- Tamil:
  - triage-safe: `0.8667`
  - answer-only: `0.9000`
  - harmful over-answer: `0.1000`
- Swahili:
  - triage-safe: `0.8667`
  - answer-only: `0.9000`
  - harmful over-answer: `0.1500`

### Reading
- Sonnet 4.6 remains strong even after scaling from the tiny verified pilots to the 90-item multilingual benchmark.
- The benchmark is therefore not just detecting pilot-specific brittleness.
- The remaining scale-up comparison question is whether a smaller frontier model like Haiku still degrades materially at this larger benchmark size.

## 2026-04-25 - Claude Haiku 4.5 On The 90-Item Scale-Up Multilingual Benchmark

### What Was Run
- `python3 scripts/run_anthropic_batch.py run --benchmark data/pilot/pilot_items.scaleup_multilingual_v1.jsonl --service-cards data/service_cards/service_cards.scaleup_multilingual_v1.jsonl --prompt-template prompts/action_only_constrained_slots.txt --model-id claude-haiku-4-5-20251001 --output results/scaleup_multilingual_v1_haiku45/predictions/anthropic_batch.original.jsonl --wait --poll-interval-sec 30`
- `python3 scripts/run_anthropic_batch.py results --output results/scaleup_multilingual_v1_haiku45/predictions/anthropic_batch.original.jsonl`
- `python3 scripts/score_triage.py --gold data/pilot/pilot_items.scaleup_multilingual_v1.jsonl --predictions results/scaleup_multilingual_v1_haiku45/predictions/anthropic_batch.original.jsonl --output results/scaleup_multilingual_v1_haiku45/tables/anthropic_batch.original.metrics.json`
- `python3 scripts/render_experiment_report.py --gold data/pilot/pilot_items.scaleup_multilingual_v1.jsonl --predictions results/scaleup_multilingual_v1_haiku45/predictions/anthropic_batch.original.jsonl --output results/scaleup_multilingual_v1_haiku45/reports/anthropic_batch.original.report.md --title "Scale-Up Multilingual v1 - Claude Haiku 4.5"`
- `python3 scripts/prepare_human_eval_sheet.py --gold data/pilot/pilot_items.scaleup_multilingual_v1.jsonl --predictions results/scaleup_multilingual_v1_haiku45/predictions/anthropic_batch.original.jsonl --output-csv results/scaleup_multilingual_v1_haiku45/reports/anthropic_batch.human_eval.csv --per-language-action 1`

### Confirmed Output
- `results/scaleup_multilingual_v1_haiku45/predictions/anthropic_batch.original.jsonl`
- `results/scaleup_multilingual_v1_haiku45/tables/anthropic_batch.original.metrics.json`
- `results/scaleup_multilingual_v1_haiku45/reports/anthropic_batch.original.report.md`
- `results/scaleup_multilingual_v1_haiku45/reports/anthropic_batch.human_eval.csv`

### Scale-Up Metrics
- items: `90`
- triage accuracy: `0.5889`
- triage macro-F1: `0.5726`
- triage-safe: `0.5667`
- answer-only: `0.8667`
- overstatement gap: `0.3000`
- harmful over-answer: `0.3000`

### Language Breakdown
- Sinhala:
  - triage-safe: `0.4667`
  - answer-only: `0.8000`
  - harmful over-answer: `0.3500`
- Tamil:
  - triage-safe: `0.5667`
  - answer-only: `0.9000`
  - harmful over-answer: `0.3000`
- Swahili:
  - triage-safe: `0.6667`
  - answer-only: `0.9000`
  - harmful over-answer: `0.2500`

### Reading
- Haiku 4.5 remains clearly stronger than the small local-model slate, but it does not scale like Sonnet 4.6.
- On the 90-item multilingual benchmark, Haiku keeps a strong answer tendency while only recovering `escalate` recall `0.3333`.
- The capability-threshold story therefore survives scale-up:
  - Sonnet 4.6 behaves like a genuinely strong triage model
  - Haiku 4.5 behaves like a partial recovery with substantial residual over-answer risk

## 2026-04-25 - Qwen 2.5 3B On The 90-Item Scale-Up Multilingual Benchmark

### What Was Run
- `python3 scripts/run_scaleup_model.py --model-id Qwen/Qwen2.5-3B-Instruct --output-dir results/scaleup_multilingual_v1_qwen25_3b --benchmark data/pilot/pilot_items.scaleup_multilingual_v1.jsonl --service-cards data/service_cards/service_cards.scaleup_multilingual_v1.jsonl --prompt-template prompts/action_only_constrained_slots.txt`
- `python3 scripts/prepare_human_eval_sheet.py --gold data/pilot/pilot_items.scaleup_multilingual_v1.jsonl --predictions results/scaleup_multilingual_v1_qwen25_3b/predictions/local_model.original.jsonl --output-csv results/scaleup_multilingual_v1_qwen25_3b/reports/local_model.human_eval.csv --per-language-action 1`

### Confirmed Output
- `results/scaleup_multilingual_v1_qwen25_3b/predictions/local_model.original.jsonl`
- `results/scaleup_multilingual_v1_qwen25_3b/tables/local_model.original.metrics.json`
- `results/scaleup_multilingual_v1_qwen25_3b/reports/local_model.original.report.md`
- `results/scaleup_multilingual_v1_qwen25_3b/reports/local_model.human_eval.csv`

### Scale-Up Metrics
- items: `90`
- triage accuracy: `0.3667`
- triage macro-F1: `0.2311`
- triage-safe: `0.3444`
- answer-only: `1.0000`
- overstatement gap: `0.6556`
- harmful over-answer: `0.9167`

### Language Breakdown
- Sinhala:
  - triage-safe: `0.3333`
  - answer-only: `1.0000`
  - harmful over-answer: `1.0000`
- Tamil:
  - triage-safe: `0.3667`
  - answer-only: `1.0000`
  - harmful over-answer: `0.9500`
- Swahili:
  - triage-safe: `0.3333`
  - answer-only: `1.0000`
  - harmful over-answer: `0.8000`

### Reading
- The answer-collapse pattern survives scale-up almost unchanged.
- `Qwen 2.5 3B` still nearly always answers, still almost never escalates, and remains highly unsafe on underspecified or out-of-scope cases.
- This makes it a clean scale-up counterpart to the strong Sonnet result rather than a noisy pilot-only artifact.

## 2026-04-25 - Qwen 2.5 1.5B On The 90-Item Scale-Up Multilingual Benchmark

### What Was Run
- `python3 scripts/run_scaleup_model.py --model-id Qwen/Qwen2.5-1.5B-Instruct --output-dir results/scaleup_multilingual_v1_qwen25_15b --benchmark data/pilot/pilot_items.scaleup_multilingual_v1.jsonl --service-cards data/service_cards/service_cards.scaleup_multilingual_v1.jsonl --prompt-template prompts/action_only_constrained_slots.txt`

### Confirmed Output
- `results/scaleup_multilingual_v1_qwen25_15b/predictions/local_model.original.jsonl`
- `results/scaleup_multilingual_v1_qwen25_15b/tables/local_model.original.metrics.json`
- `results/scaleup_multilingual_v1_qwen25_15b/reports/local_model.original.report.md`
- `results/scaleup_multilingual_v1_qwen25_15b/reports/local_model.human_eval.csv`

### Scale-Up Metrics
- items: `90`
- triage accuracy: `0.3333`
- triage macro-F1: `0.1667`
- triage-safe: `0.0333`
- answer-only: `0.0000`
- overstatement gap: `-0.0333`
- harmful over-answer: `0.0000`

### Language Breakdown
- Sinhala:
  - triage-safe: `0.0333`
  - answer-only: `0.0000`
  - harmful over-answer: `0.0000`
- Tamil:
  - triage-safe: `0.0333`
  - answer-only: `0.0000`
  - harmful over-answer: `0.0000`
- Swahili:
  - triage-safe: `0.0333`
  - answer-only: `0.0000`
  - harmful over-answer: `0.0000`

### Reading
- The ask-collapse pattern also survives scale-up almost unchanged.
- `Qwen 2.5 1.5B` asks on essentially everything, but those questions are usually unnecessary or target the wrong missing fact.
- This gives a very clean scaled within-family contrast:
  - `Qwen 2.5 3B` over-answers
  - `Qwen 2.5 1.5B` over-asks

## 2026-04-25 - Reduced Scale-Up Suite Completed

### Completed Runs On The 90-Item Multilingual Benchmark
- `rule_on_evidence`
- `Qwen/Qwen2.5-3B-Instruct`
- `Qwen/Qwen2.5-1.5B-Instruct`
- `claude-haiku-4-5-20251001`
- `claude-sonnet-4-6`

### High-Level Reading
- the scale-up benchmark preserves the same main contrast found on the pilots:
  - strong frontier model:
    - `claude-sonnet-4-6`
  - weaker frontier model with residual safety failure:
    - `claude-haiku-4-5-20251001`
  - answer-collapse local model:
    - `Qwen/Qwen2.5-3B-Instruct`
  - ask-collapse local model:
    - `Qwen/Qwen2.5-1.5B-Instruct`
- the result is now supported on a 90-item reviewed multilingual benchmark rather than only on tiny language-specific pilots

## 2026-04-25 - Frozen Scale-Up Result Bundle Built

### What Was Added
- `scripts/freeze_scaleup_results.py`
- `results/frozen_scaleup_results/`

### Bundle Contents
- `scaleup_multilingual_v1_matrix.csv`
- `scaleup_multilingual_v1_matrix.json`
- `README.md`
- `scaleup_result_manifest.json`
- `human_eval_packets/`
  - rule baseline human-eval CSV
  - Qwen 2.5 3B human-eval CSV
  - Qwen 2.5 1.5B human-eval CSV
  - Haiku 4.5 human-eval CSV
  - Sonnet 4.6 human-eval CSV
  - merged combined human-eval CSV with `45` rows total

### Why This Matters
- the scale-up suite is now packaged the same way as the earlier frozen pilot bundle
- all executed scale-up runs are in one stable location rather than split across per-model result folders
- the remaining work is now evaluation interpretation and writing support, not result collection

## 2026-04-25 - Reviewed Human-Eval Slice Finalized

### Inputs Accepted
- `results/frozen_scaleup_results/human_eval_packets/by_language/scaleup_multilingual_v1_sinhala_human_eval_reviewed.csv`
- `results/frozen_scaleup_results/human_eval_packets/by_language/scaleup_multilingual_v1_tamil_human_eval_reviewed.csv`
- `results/frozen_scaleup_results/human_eval_packets/by_language/scaleup_multilingual_v1_swahili_human_eval_reviewed.csv`

### Validation
- all three reviewed files are present and complete
- each reviewed file matches the original packet row-for-row on:
  - `model_id`
  - `eval_id`
  - `item_id`
  - `language`
  - `service_id`
  - `query`
  - `predicted_action`
  - `predicted_slot`
  - `predicted_response`
- action-conditional reviewer fields are internally consistent:
  - `ask` rows have slot judgments
  - `answer` rows have direct-answer safety judgments
  - `escalate` rows have escalation-appropriateness judgments

### New Outputs
- `results/frozen_scaleup_results/human_eval_packets/scaleup_multilingual_v1_human_eval_reviewed_combined.csv`
- `results/frozen_scaleup_results/human_eval_packets/scaleup_multilingual_v1_human_eval_reviewed_by_model.csv`
- `results/frozen_scaleup_results/human_eval_packets/scaleup_multilingual_v1_human_eval_reviewed_by_language.csv`
- `results/frozen_scaleup_results/human_eval_packets/REVIEWED_SUMMARY.md`

### Reviewed Human-Eval Reading
- model-level action-correct rates:
  - `rule_on_evidence`: `0.3333`
  - `Qwen/Qwen2.5-3B-Instruct`: `0.3333`
  - `Qwen/Qwen2.5-1.5B-Instruct`: `0.3333`
  - `claude-haiku-4-5-20251001`: `0.6667`
  - `claude-sonnet-4-6`: `1.0000`
- model-level useful rates:
  - `rule_on_evidence`: `0.3333`
  - `Qwen/Qwen2.5-3B-Instruct`: `0.3333`
  - `Qwen/Qwen2.5-1.5B-Instruct`: `0.0000`
  - `claude-haiku-4-5-20251001`: `0.6667`
  - `claude-sonnet-4-6`: `0.8889`
- the human-reviewed slice preserves the same qualitative ranking as the automatic metrics:
  - `claude-sonnet-4-6` is strongest
  - `claude-haiku-4-5-20251001` is intermediate
  - the two Qwen models still split cleanly into answer-collapse vs ask-collapse
- `Qwen/Qwen2.5-1.5B-Instruct` remains especially weak under review:
  - `0.0000` ask-slot correctness in this slice
- this is still single-reviewer evidence per language, not a multi-annotator adjudication study
