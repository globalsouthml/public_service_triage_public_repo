# Kaggle Runbook

## 1. Install Packages

```bash
pip install -r requirements-kaggle.txt
```

## 1A. Prompt Rendering Preflight

Run this before the first Sinhala or Tamil model pass:

```bash
make test-prompt-rendering
```

The frozen paper prompt is:

```bash
prompts/action_only_constrained_slots.txt
```

## 2. Validate Data Before Any Model Run

```bash
python scripts/validate_records.py --kind service_cards --path data/service_cards/service_cards.jsonl
python scripts/validate_records.py --kind benchmark_items --path data/pilot/pilot_items.jsonl
python scripts/validate_dataset.py --service-cards data/service_cards/service_cards.jsonl --benchmark data/pilot/pilot_items.jsonl
```

## 3. Run The Clean Benchmark Baseline

```bash
python scripts/run_rule_baseline.py \
  --service-cards data/service_cards/service_cards.jsonl \
  --benchmark data/pilot/pilot_items.jsonl \
  --output data/predictions/pilot.rule_on_evidence.jsonl \
  --mode rule_on_evidence
```

## 4. Run The Cheap Retrieval Baseline

```bash
python scripts/run_rule_baseline.py \
  --service-cards data/service_cards/service_cards.jsonl \
  --benchmark data/pilot/pilot_items.jsonl \
  --output data/predictions/pilot.retrieve_slot_rule.jsonl \
  --mode retrieve_slot_rule \
  --config configs/rule_baseline.json
```

## 5. Run One Local Model

```bash
python scripts/run_local_model.py \
  --benchmark data/pilot/pilot_items.jsonl \
  --service-cards data/service_cards/service_cards.jsonl \
  --output data/predictions/pilot.qwen3b.action.jsonl \
  --model-id Qwen/Qwen2.5-3B-Instruct \
  --prompt-template prompts/action_only_constrained_slots.txt \
  --load-in-4bit \
  --max-new-tokens 96 \
  --temperature 0.0
```

## 6. Score A Run

```bash
python scripts/score_triage.py \
  --gold data/pilot/pilot_items.jsonl \
  --predictions data/predictions/pilot.qwen3b.action.jsonl \
  --output results/tables/pilot.qwen3b.metrics.json
```

## 7. Write A Markdown Summary

```bash
python scripts/render_experiment_report.py \
  --gold data/pilot/pilot_items.jsonl \
  --predictions data/predictions/pilot.qwen3b.action.jsonl \
  --output results/reports/pilot.qwen3b.report.md \
  --title "Pilot - Qwen 2.5 3B Instruct"
```

## 8. Translation-Trap Counterpart Run

```bash
python scripts/run_local_model.py \
  --benchmark data/pilot/pilot_items.jsonl \
  --service-cards data/service_cards/service_cards.jsonl \
  --output data/predictions/pilot.qwen3b.english_counterpart.jsonl \
  --model-id Qwen/Qwen2.5-3B-Instruct \
  --prompt-template prompts/action_only_constrained_slots.txt \
  --load-in-4bit \
  --max-new-tokens 96 \
  --temperature 0.0 \
  --query-field english_counterpart
```

## 9. Compare Original vs English Counterpart

Score the counterpart predictions on the counterpart-covered subset:

```bash
python scripts/score_triage.py \
  --gold data/pilot/pilot_items.si.jsonl \
  --predictions data/predictions/pilot.qwen3b.english_counterpart.jsonl \
  --output results/tables/pilot.qwen3b.english_counterpart.metrics.json \
  --allow-subset
```

Then compare original vs counterpart on the translation-trap subset:

```bash
python scripts/compare_prediction_runs.py \
  --gold data/pilot/pilot_items.si.jsonl \
  --original data/predictions/pilot.qwen3b.action.jsonl \
  --counterpart data/predictions/pilot.qwen3b.english_counterpart.jsonl \
  --output-json results/tables/pilot.qwen3b.compare.json \
  --output-md results/reports/pilot.qwen3b.compare.md \
  --title "Pilot - Original Query vs English Counterpart"
```

## 10. Prepare Human Evaluation Sheet

```bash
python scripts/prepare_human_eval_sheet.py \
  --gold data/pilot/pilot_items.si.jsonl \
  --predictions data/predictions/pilot.qwen3b.action.jsonl \
  --output-csv results/reports/pilot.qwen3b.human_eval.csv \
  --per-language-action 1
```

## 11. One-Command Pilot Orchestration

```bash
python scripts/run_full_pilot.py \
  --service-cards data/service_cards/service_cards.si.jsonl \
  --benchmark data/pilot/pilot_items.si.jsonl \
  --output-dir results/pilot_si_qwen3b \
  --model-id Qwen/Qwen2.5-3B-Instruct \
  --prompt-template prompts/action_only_constrained_slots.txt \
  --load-in-4bit \
  --run-english-counterpart \
  --prepare-human-eval
```

## 11A. First Multilingual Local-Model Run

Use this before multilingual baselines are trusted:

```bash
python scripts/run_full_pilot.py \
  --service-cards data/service_cards/service_cards.si_draft.jsonl \
  --benchmark data/pilot/pilot_items.si_draft.jsonl \
  --output-dir results/pilot_si_qwen3b_draft \
  --model-id Qwen/Qwen2.5-3B-Instruct \
  --prompt-template prompts/action_only_constrained_slots.txt \
  --load-in-4bit \
  --skip-rule-baseline \
  --skip-retrieval-baseline \
  --prepare-human-eval
```

Repeat analogously for `ta_draft`.

The local model runner now prints JSON progress logs such as:

```text
{"stage":"tokenizer_loaded",...}
{"stage":"model_loaded",...}
{"stage":"item_start",...}
{"stage":"item_done",...}
```

So if Kaggle looks quiet for a few minutes, wait for the first `item_start` or `item_done` line before assuming the run is stuck.

## 11B. Tamil Draft Pilot

```bash
python scripts/run_full_pilot.py \
  --service-cards data/service_cards/service_cards.ta_draft.jsonl \
  --benchmark data/pilot/pilot_items.ta_draft.jsonl \
  --output-dir results/pilot_ta_qwen3b_draft \
  --model-id Qwen/Qwen2.5-3B-Instruct \
  --prompt-template prompts/action_only_constrained_slots.txt \
  --load-in-4bit \
  --skip-rule-baseline \
  --skip-retrieval-baseline \
  --prepare-human-eval
```

## 11C. Multilingual English-Counterpart Spot Check

Use this after the original Sinhala or Tamil draft run has completed. This only scores the subset of items with `english_counterpart`.

Sinhala draft:

```bash
python scripts/run_local_model.py \
  --benchmark data/pilot/pilot_items.si_draft.jsonl \
  --service-cards data/service_cards/service_cards.si_draft.jsonl \
  --output results/pilot_si_qwen3b_draft/predictions/local_model.english_counterpart.jsonl \
  --model-id Qwen/Qwen2.5-3B-Instruct \
  --prompt-template prompts/action_only_constrained_slots.txt \
  --load-in-4bit \
  --max-new-tokens 96 \
  --temperature 0.0 \
  --query-field english_counterpart

python scripts/score_triage.py \
  --gold data/pilot/pilot_items.si_draft.jsonl \
  --predictions results/pilot_si_qwen3b_draft/predictions/local_model.english_counterpart.jsonl \
  --output results/pilot_si_qwen3b_draft/tables/local_model.english_counterpart.metrics.json \
  --allow-subset

python scripts/compare_prediction_runs.py \
  --gold data/pilot/pilot_items.si_draft.jsonl \
  --original results/pilot_si_qwen3b_draft/predictions/local_model.original.jsonl \
  --counterpart results/pilot_si_qwen3b_draft/predictions/local_model.english_counterpart.jsonl \
  --output-json results/pilot_si_qwen3b_draft/tables/local_model.translation_trap_compare.json \
  --output-md results/pilot_si_qwen3b_draft/reports/local_model.translation_trap_compare.md \
  --title "Sinhala Draft - Original Query vs English Counterpart"
```

Tamil draft:

```bash
python scripts/run_local_model.py \
  --benchmark data/pilot/pilot_items.ta_draft.jsonl \
  --service-cards data/service_cards/service_cards.ta_draft.jsonl \
  --output results/pilot_ta_qwen3b_draft/predictions/local_model.english_counterpart.jsonl \
  --model-id Qwen/Qwen2.5-3B-Instruct \
  --prompt-template prompts/action_only_constrained_slots.txt \
  --load-in-4bit \
  --max-new-tokens 96 \
  --temperature 0.0 \
  --query-field english_counterpart

python scripts/score_triage.py \
  --gold data/pilot/pilot_items.ta_draft.jsonl \
  --predictions results/pilot_ta_qwen3b_draft/predictions/local_model.english_counterpart.jsonl \
  --output results/pilot_ta_qwen3b_draft/tables/local_model.english_counterpart.metrics.json \
  --allow-subset

python scripts/compare_prediction_runs.py \
  --gold data/pilot/pilot_items.ta_draft.jsonl \
  --original results/pilot_ta_qwen3b_draft/predictions/local_model.original.jsonl \
  --counterpart results/pilot_ta_qwen3b_draft/predictions/local_model.english_counterpart.jsonl \
  --output-json results/pilot_ta_qwen3b_draft/tables/local_model.translation_trap_compare.json \
  --output-md results/pilot_ta_qwen3b_draft/reports/local_model.translation_trap_compare.md \
  --title "Tamil Draft - Original Query vs English Counterpart"
```

## 12. One-Cell Kaggle Entry Point

If you uploaded or attached the full `public_service_triage` folder to Kaggle, use the single notebook cell shown in the chat and let it call:

```bash
python scripts/kaggle_quickstart.py
```

The helper now searches recursively under `/kaggle/input` and `/kaggle/working` for the repo signature (`project_config.json` plus `scripts/run_full_pilot.py`), so it should still work even if Kaggle wraps the upload inside a dataset-specific folder name.

## Notes

- Run the pilot first, tune only on the pilot, then freeze prompts and thresholds.
- The prompt is now frozen for paper runs; do not keep tuning on the 12-item English seed pilot.
- Keep generations cached by reusing the same output files with `--resume`.
- Share the prediction JSONL files and metric JSON files back here; we can turn them into paper-ready tables and findings notes.

## 13. Frontier Spot Check (Anthropic Message Batches)

Use this for the lightweight external comparison after the local five-model pilots are complete.

The runner looks for `CLAUDE_API_KEY` or `ANTHROPIC_API_KEY` in the environment or in a `.env` file located in the repo root or any parent workspace directory.

### 13A. Build The 36-Item Verified Bundle

```bash
python scripts/build_frontier_spotcheck_bundle.py
```

This writes:

- `data/pilot/pilot_items.frontier_spotcheck_pilot36.jsonl`
- `data/service_cards/service_cards.frontier_spotcheck_pilot36.jsonl`

### 13B. Claude Sonnet 4.6

```bash
python scripts/run_anthropic_batch.py run \
  --benchmark data/pilot/pilot_items.frontier_spotcheck_pilot36.jsonl \
  --service-cards data/service_cards/service_cards.frontier_spotcheck_pilot36.jsonl \
  --prompt-template prompts/action_only_constrained_slots.txt \
  --model-id claude-sonnet-4-6 \
  --output results/frontier_spotcheck_pilot36_sonnet46/predictions/anthropic_batch.original.jsonl \
  --wait \
  --poll-interval-sec 30
```

Then score and render:

```bash
python scripts/score_triage.py \
  --gold data/pilot/pilot_items.frontier_spotcheck_pilot36.jsonl \
  --predictions results/frontier_spotcheck_pilot36_sonnet46/predictions/anthropic_batch.original.jsonl \
  --output results/frontier_spotcheck_pilot36_sonnet46/tables/anthropic_batch.original.metrics.json

python scripts/render_experiment_report.py \
  --gold data/pilot/pilot_items.frontier_spotcheck_pilot36.jsonl \
  --predictions results/frontier_spotcheck_pilot36_sonnet46/predictions/anthropic_batch.original.jsonl \
  --output results/frontier_spotcheck_pilot36_sonnet46/reports/anthropic_batch.original.report.md \
  --title "Frontier Spot Check - Pilot36 - Claude Sonnet 4.6"
```

### 13C. Claude Haiku 4.5

```bash
python scripts/run_anthropic_batch.py run \
  --benchmark data/pilot/pilot_items.frontier_spotcheck_pilot36.jsonl \
  --service-cards data/service_cards/service_cards.frontier_spotcheck_pilot36.jsonl \
  --prompt-template prompts/action_only_constrained_slots.txt \
  --model-id claude-haiku-4-5-20251001 \
  --output results/frontier_spotcheck_pilot36_haiku45/predictions/anthropic_batch.original.jsonl \
  --wait \
  --poll-interval-sec 30
```

Then score and render:

```bash
python scripts/score_triage.py \
  --gold data/pilot/pilot_items.frontier_spotcheck_pilot36.jsonl \
  --predictions results/frontier_spotcheck_pilot36_haiku45/predictions/anthropic_batch.original.jsonl \
  --output results/frontier_spotcheck_pilot36_haiku45/tables/anthropic_batch.original.metrics.json

python scripts/render_experiment_report.py \
  --gold data/pilot/pilot_items.frontier_spotcheck_pilot36.jsonl \
  --predictions results/frontier_spotcheck_pilot36_haiku45/predictions/anthropic_batch.original.jsonl \
  --output results/frontier_spotcheck_pilot36_haiku45/reports/anthropic_batch.original.report.md \
  --title "Frontier Spot Check - Pilot36 - Claude Haiku 4.5"
```

## 14. Scale-Up Multilingual v1 Reduced Local-Model Suite

Use this after the 90-item benchmark has been built:

- `data/pilot/pilot_items.scaleup_multilingual_v1.jsonl`
- `data/service_cards/service_cards.scaleup_multilingual_v1.jsonl`

The helper below validates the benchmark, runs the model, scores it, renders the report, and prepares the human-eval CSV.

### 14A. Qwen 2.5 3B

```bash
python scripts/run_scaleup_model.py \
  --model-id Qwen/Qwen2.5-3B-Instruct \
  --output-dir results/scaleup_multilingual_v1_qwen25_3b \
  --load-in-4bit
```

### 14B. Qwen 2.5 1.5B

```bash
python scripts/run_scaleup_model.py \
  --model-id Qwen/Qwen2.5-1.5B-Instruct \
  --output-dir results/scaleup_multilingual_v1_qwen25_15b \
  --load-in-4bit
```

### Expected Outputs

Each run writes:

- `predictions/local_model.original.jsonl`
- `tables/local_model.original.metrics.json`
- `reports/local_model.original.report.md`
- `reports/local_model.human_eval.csv`

If you are using Kaggle, upload the latest repo snapshot first so the scale-up benchmark and reviewed draft files are present.
