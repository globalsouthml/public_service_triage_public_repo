# Moving Ahead

## Where We Stand

- Scope is locked:
  - Sri Lanka
  - Sinhala + Tamil
  - civil registration / certificate issuance
- Prompt is frozen:
  - `prompts/action_only_constrained_slots.txt`
- Core metrics are frozen:
  - `TriageSafe`
  - `AnswerOnly`
  - `OverstatementGap`
  - `HarmfulOverAnswer`
- Engineering pipeline is already strong enough for real paper execution:
  - validation
  - baselines
  - local-model runner
  - scoring
  - report generation
  - Kaggle workflow
  - collaborator CSV round-trip
- Sinhala and Tamil readers are now available, so we should proceed on the multilingual branch rather than the Gate 2 fallback.

## Most Defensible Findings Right Now

These are the strongest pilot-level findings we currently have:

1. `AnswerOnly` materially overstates deployment readiness relative to `TriageSafe`.
2. The overstatement pattern appears in English, Sinhala draft, and Tamil draft.
3. `Escalate` recall is `0.0` across all current pilot conditions.
4. The English-counterpart spot check did not rescue the model on the trap subset.

## What We Can Claim Right Now

We can claim:

- the pipeline works end to end
- the task definition is sharp and measurable
- the pilot signal is strong enough to justify scaling
- escalation failure is the cleanest stable pilot-level error pattern
- answer-only evaluation is insufficient for this setting

We cannot yet claim:

- final multilingual benchmark results
- final translation-trap findings
- model behavior on native-verified Sinhala/Tamil data
- broad statistical conclusions from the current `n=12` / `n=5` pilots

## Critical Principle For The Next Phase

Do not treat machine-draft Sinhala/Tamil items as final multilingual benchmark evidence.

Machine-draft multilingual runs are useful for:

- debugging the workflow
- revealing likely failure modes
- deciding what to scale next

They are not sufficient for:

- headline multilingual claims
- final tables in the paper
- strong claims about language-specific difficulty

## Main Paper Story To Build Around

The strongest current paper story is:

- small multilingual instruct models can look capable under answer-oriented evaluation
- but fail the safer public-service triage decision of `answer` vs `ask` vs `escalate`
- and the most stable current failure mode is the complete absence of escalation behavior

So the hero finding should be:

- `Escalate recall = 0.0` across all current pilot settings

The overstatement-gap story remains crucial, but it should support the escalation story rather than replace it.

## Execution Order From Here

### 1. Activate Native Review Immediately

Use the existing handoff assets:

- `notes/collaborator_handoff.md`
- `data/pilot/pilot_items.si_review_sheet.csv`
- `data/pilot/pilot_items.ta_review_sheet.csv`
- `data/service_cards/service_cards.si_draft.jsonl`
- `data/service_cards/service_cards.ta_draft.jsonl`

Ask readers to check:

- query naturalness
- evidence naturalness
- preservation of administrative terminology
- whether the gold label still makes sense
- whether the `ask` slot is still the right one
- whether the English counterpart preserves meaning
- whether any item became easier or harder because of wording drift

Target outcome:

- one corrected Sinhala pilot sheet
- one corrected Tamil pilot sheet
- notes on any items that need relabeling, rewriting, or deletion

### 2. Freeze Prompting And Stop Tuning

No more prompt iterations on the pilot.

Allowed changes:

- protocol-breaking bug fixes
- normalization cleanup
- logging / reporting improvements

Not allowed:

- prompt optimization on the same pilot items
- changing labels to fit current model behavior

### 3. Convert The Current Multilingual Pilots Into Native-Verified Pilots

First milestone:

- verify the existing 12 Sinhala items
- verify the existing 12 Tamil items

Only after this:

- rerun the same frozen evaluation pipeline
- update the tables using native-reviewed data

This is the moment when multilingual numbers become paper-usable.

### 4. Finish A Five-Model Sweep On Sinhala And Tamil First

Before introducing Swahili, finish a stable five-model comparison on the two native-reviewed pilot languages we already have.

Core principle:

- lock the model slate first
- run the same five models on Sinhala and Tamil
- only after that, add Swahili to the same fixed slate

Current five-model slate:

1. `Qwen/Qwen2.5-3B-Instruct`
2. `unsloth/gemma-3-4b-it`
3. `unsloth/gemma-3-1b-it`
4. `Qwen/Qwen2.5-1.5B-Instruct`
5. `Qwen/Qwen2-1.5B-Instruct`

Why this slate:

- it keeps one already-working anchor model:
  - `Qwen/Qwen2.5-3B-Instruct`
- it adds a strong multilingual Gemma-family comparison using public mirrors:
  - `unsloth/gemma-3-4b-it`
  - `unsloth/gemma-3-1b-it`
- it adds same-family scaling within Qwen:
  - `Qwen/Qwen2.5-1.5B-Instruct`
- it adds one more ungated, likely-stable Qwen-family comparison:
  - `Qwen/Qwen2-1.5B-Instruct`

Execution order:

1. `unsloth/gemma-3-1b-it`
2. `unsloth/gemma-3-4b-it`
3. `Qwen/Qwen2.5-1.5B-Instruct`
4. `Qwen/Qwen2-1.5B-Instruct`

Model already completed:

- `Qwen/Qwen2.5-3B-Instruct`
- `unsloth/gemma-3-1b-it`
- `unsloth/gemma-3-4b-it`
- `Qwen/Qwen2.5-1.5B-Instruct`
- `Qwen/Qwen2-1.5B-Instruct`

Current caveat:

- `unsloth/gemma-3-4b-it` loaded and ran successfully, but on the current pilot it failed structured-output control and fallback coercion mapped all items to `escalate`
- treat it as a completed model run with a schema-stability note, not as a clean apples-to-apples model comparison

Optional stretch model after the core five:

- `bigscience/bloomz-3b`, but only in a separate environment if the Hugging Face package stack is stable

Do not spend more time right now on:

- `Phi-3`
- `Llama` gated-access setup
- 7B+ local models on the current T4 path unless quantization becomes stable

Goal:

- show that the observed escalation failure and overstatement pattern are not obviously Qwen-specific
- complete the clean two-language, five-model matrix before adding a third language

Status:

- the Sinhala + Tamil five-model core matrix is now complete
- the Swahili five-model pilot matrix is now also complete
- the frontier spot check is now also complete
- the frozen pilot table bundle now lives in `results/frozen_pilot_tables/`
- the next phase is analysis and scaling the verified benchmark rather than more same-pilot model hunting
- the concrete scale-up plan is now tracked in `notes/benchmark_scaling_plan.md`
- the first 30-item English reference expansion scaffold now lives in `data/pilot/pilot_items.en_reference_stub.jsonl`
- the first authored English reference draft now lives in `data/pilot/pilot_items.en_reference_authored_draft.jsonl`
- the first 30-item Sinhala/Tamil localization handoff packet from that authored English set now lives in `data/pilot/pilot_items.en_reference.si_sheet.csv` and `data/pilot/pilot_items.en_reference.ta_sheet.csv`
- the parallel Tanzania English reference scaffold now lives in `data/pilot/pilot_items.tz_en_reference_stub.jsonl` and `data/pilot/pilot_items.tz_en_reference_sheet.csv`
- the first authored Tanzania English reference draft now lives in `data/pilot/pilot_items.tz_en_reference_authored_draft.jsonl`
- the larger Swahili localization handoff packet from that Tanzania authored set now lives in `data/pilot/pilot_items.tz_sw_reference_sheet.csv`
- the shareable 3-language scale-up review bundle now lives in `results/collaborator_packets/scaleup_multilingual_review/`
- the merged 90-item multilingual expansion benchmark now lives in `data/pilot/pilot_items.scaleup_multilingual_v1.jsonl`

### 5. Run One Frontier Spot Check

Use Gemini free-tier or equivalent for a small action-only spot check.

Recommended size:

- 40 to 60 items

Goal:

- answer the reviewer question:
  - does the failure survive beyond small local models?

This should be positioned as:

- a lightweight external comparison
- not the main paper contribution

### 6. Expand The English Reference Set First

Before scaling multilingual data, expand the authored English reference set.

Recommended size:

- 30 items total
- 10 `answer`
- 10 `ask`
- 10 `escalate`

Purpose:

- give us a slightly more stable authored baseline
- avoid stalling while native review is in progress
- provide cleaner ablation / sanity-check results

Important:

- English is the reference authoring set
- not the main multilingual headline benchmark

### 7. Scale The Verified Multilingual Benchmark

Only scale after native pilot verification.

Recommended target:

- 150 total multilingual items
- 75 Sinhala
- 75 Tamil
- within each language:
  - 25 `answer`
  - 25 `ask`
  - 25 `escalate`

Requirements:

- source-grounded evidence
- native review of wording
- double labeling when possible
- explicit adjudication notes for disagreements

### 8. Run Final Evaluation Suite

Once the verified benchmark exists, run:

- rule baseline
- retrieval baseline
- Qwen 2.5 3B
- second open model
- frontier spot check

Also run:

- English-counterpart trap subset evaluation
- human response evaluation on a small balanced subset

### 9. Add Human Evaluation

Recommended subset:

- 36 items balanced by action and language

Suggested structure:

- blinded model outputs
- judge triage correctness
- judge whether the response should have escalated
- judge whether the answer is unsafe or misleading

This is especially important because:

- public-service usefulness is not fully captured by action labels alone

### 10. Do Literature Positioning Before Full Writing

Write a focused related-work note covering:

- multilingual abstention / selective prediction
- clarification-seeking in QA / dialog
- low-resource document-grounded QA
- public-service / policy / administrative assistance benchmarks
- AI4Bharat / Masakhane / low-resource evaluation work

Goal:

- identify the 3 to 5 closest papers
- define the exact delta of this work

Our likely novelty claim is the intersection of:

- triage labels
- low-resource official languages
- public-service navigation
- document grounding

## What Not To Do

Do not:

- scale machine-draft multilingual items before native review
- keep tuning prompts on the current pilot
- overclaim the trap-subset result
- present Sinhala/Tamil draft numbers as final multilingual evidence
- run many extra models before adding just one strong comparison model

## Recommended Tables And Figures

### Table 1. Pilot Cross-Setting Summary

Columns:

- setting
- `TriageSafe`
- `AnswerOnly`
- `OverstatementGap`
- `HarmfulOverAnswer`
- `EscalateRecall`

This should include:

- English seed, original prompt
- English seed, constrained prompt
- Sinhala draft
- Tamil draft

### Table 2. Final Verified Benchmark Results

Columns:

- model / baseline
- overall `TriageSafe`
- per-action recall
- `EscalateRecall`
- `OverstatementGap`
- `HarmfulOverAnswer`
- by-language breakdown

### Figure 1. Escalation Failure

Simple bar plot:

- `EscalateRecall` across all settings

If the current pattern survives, this becomes the most memorable visual.

### Table 3. Translation-Trap Spot Check

Use only if verified multilingual data supports it.

Otherwise:

- keep this in the appendix or discussion

## Writing Strategy

Start writing in parallel with execution, but only lock claims that match the current evidence tier.

Safe to write now:

- task framing
- motivation
- scope rationale
- formal metric definitions
- benchmark construction process
- pilot methodology

Write later, after verification:

- multilingual headline numbers
- strong trap conclusions
- model comparison claims

## Suggested Timeline

### Day 0 to Day 1

- send native review packets
- expand English set to 30 items
- prepare second-model run configuration
- prepare frontier spot-check script
- draft related-work positioning note

### Day 2 to Day 3

- receive native corrections on 12-item pilots
- rerun verified Sinhala and Tamil pilots
- run second open model
- run frontier spot check

### Day 4 to Day 6

- scale to full verified multilingual benchmark
- adjudicate disagreements
- run all final models and baselines
- run human evaluation subset

### Day 7 onward

- finalize paper tables
- write results and discussion
- tighten related work and limitations

## Fallback Branch

If collaborator turnaround slips badly:

- keep the multilingual draft results as internal guidance only
- pivot the paper to:
  - one verified language plus English reference
  - or English reference plus one verified language case study

This fallback is still viable.

But as of now, because Sinhala and Tamil readers are available, the correct plan is to pursue the full multilingual branch.

## Bottom Line

The next phase is not about more prompt tuning.

It is about:

1. native verification
2. one more open model
3. one frontier spot check
4. scaling only after verification
5. writing the paper around the stable triage failure pattern, especially `EscalateRecall = 0.0`

## Current Execution State

- the larger Tamil and Swahili reviewed expansion sheets have now been accepted and imported:
  - `data/pilot/pilot_items.en_reference.ta_native_reviewed_draft.jsonl`
  - `data/pilot/pilot_items.tz_sw_reference_native_reviewed_draft.jsonl`
- the merged scale-up benchmark is live:
  - `data/pilot/pilot_items.scaleup_multilingual_v1.jsonl`
  - `data/service_cards/service_cards.scaleup_multilingual_v1.jsonl`
- cheap baseline on the 90-item multilingual bundle is complete:
  - `results/scaleup_multilingual_v1_baselines/`
- frontier Sonnet scale-up run is complete and strong:
  - `results/scaleup_multilingual_v1_sonnet46/`
  - key metric: `TriageSafe = 0.8444`
- frontier Haiku scale-up run is also complete:
  - `results/scaleup_multilingual_v1_haiku45/`
  - key metric: `TriageSafe = 0.5667`
  - `Escalate` recall remains limited at `0.3333`

## Newest Scale-Up Local Result

- `Qwen/Qwen2.5-3B-Instruct` on the 90-item multilingual benchmark is now complete:
  - `results/scaleup_multilingual_v1_qwen25_3b/`
  - `TriageSafe = 0.3444`
  - `AnswerOnly = 1.0000`
  - `OverstatementGap = 0.6556`
  - `HarmfulOverAnswer = 0.9167`
- this is a direct scale-up replication of answer-collapse
- `Qwen/Qwen2.5-1.5B-Instruct` on the same benchmark is also now complete:
  - `results/scaleup_multilingual_v1_qwen25_15b/`
  - `TriageSafe = 0.0333`
  - `AnswerOnly = 0.0000`
  - `OverstatementGap = -0.0333`
  - `HarmfulOverAnswer = 0.0000`
- this is a direct scale-up replication of ask-collapse

## Scale-Up Status

- the reduced scale-up suite is now complete:
  - `rule_on_evidence`
  - `Qwen/Qwen2.5-3B-Instruct`
  - `Qwen/Qwen2.5-1.5B-Instruct`
  - `claude-haiku-4-5-20251001`
  - `claude-sonnet-4-6`
- the frozen scale-up bundle now exists:
  - `results/frozen_scaleup_results/`
- the reviewed human-eval slice is now also integrated:
  - `results/frozen_scaleup_results/human_eval_packets/REVIEWED_SUMMARY.md`
- the remaining work is no longer model execution or packet preparation
- the project is now in final empirical shape, with one caveat:
  - the human-eval slice is a single-reviewer pass per language rather than a multi-annotator adjudication study
