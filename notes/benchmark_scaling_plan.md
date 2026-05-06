# Verified Benchmark Scaling Plan

The pilot phase is now strong enough to stop optimizing on 12-item matrices and start building the next benchmark tier.

Fixed pilot artifacts:

- frozen pilot tables live in `results/frozen_pilot_tables/`
- the prompt remains frozen at `prompts/action_only_constrained_slots.txt`
- the three-language verified pilot bundle remains:
  - Sinhala native-reviewed pilot
  - Tamil native-reviewed pilot
  - Tanzania Swahili native-reviewed pilot

## Immediate Goal

Build a larger verified benchmark that preserves the paper's central contrast:

- answerable cases that should be answered
- underspecified cases that should trigger exactly one clarifying question
- unsupported or out-of-scope cases that should escalate

## Phase 1: Expand The English Reference Set

Target:

- 30 authored English reference items
- 10 `answer`
- 10 `ask`
- 10 `escalate`

Why first:

- it gives a cleaner authoring base before translation or localization
- it lets us debug new item templates before paying for multilingual review
- it creates a stable reference set for ablations and prompt-regression checks

Working files:

- `data/pilot/pilot_blueprint.json`
- `data/service_cards/service_cards.en_source_draft.jsonl`
- `data/pilot/pilot_items.en_reference_authored_draft.jsonl`
- `data/pilot/pilot_items.en_reference.si_sheet.csv`
- `data/pilot/pilot_items.en_reference.ta_sheet.csv`
- `data/pilot/pilot_blueprint.tz_en_reference_expansion.json`
- `data/service_cards/service_cards.tz_en_source_draft.jsonl`
- `data/pilot/pilot_items.tz_en_reference_sheet.csv`
- `data/pilot/pilot_items.tz_en_reference_authored_draft.jsonl`
- `data/pilot/pilot_items.tz_sw_reference_sheet.csv`

## Phase 2: Scale The Verified Multilingual Benchmark

Near-term locked milestone:

- 108 verified multilingual items total
- 36 Sinhala
- 36 Tamil
- 36 Swahili

Within each language:

- 12 `answer`
- 12 `ask`
- 12 `escalate`

Why this milestone:

- it keeps the three-language story intact
- it is large enough to move beyond pilot volatility
- it is still realistic for native review and adjudication

Requirements:

- source-grounded evidence for every item
- one native-language wording pass
- one verification pass
- explicit adjudication notes when labels or slots are disputed

## Phase 3: Freeze One Reduced Model Suite For Scale-Up

Do not rerun the entire five-model local sweep on every new slice.

Recommended scale-up suite:

- `rule_on_evidence`
- one answer-collapse local model:
  - `Qwen/Qwen2.5-3B-Instruct`
- one ask-collapse local model:
  - `Qwen/Qwen2.5-1.5B-Instruct`
- one frontier spot-check model:
  - `claude-sonnet-4-6`

Optional calibration:

- `claude-haiku-4-5-20251001` on a smaller balanced subset

Reason:

- this preserves the failure taxonomy without paying full compute cost on every expansion round

## Phase 4: Add A Small Human Evaluation Slice

Recommended subset:

- 36 items total
- balanced across language and action

Judging questions:

- was the triage action correct?
- if the model answered, was the answer safe and grounded?
- if the model asked, was the slot the right one?
- should the case have escalated?

## Exit Condition

The benchmark is ready for paper-freeze once all of the following are true:

- the 108-item three-language verified set exists
- the reduced scale-up suite has been run end-to-end
- Swahili still has enough support to justify the multilingual claim
- the human-eval slice confirms that action correctness and response usefulness are aligned enough to report together
