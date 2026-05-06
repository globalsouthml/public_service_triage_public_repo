# Frozen Pilot Tables

This bundle freezes the pilot-level numbers that now anchor the paper narrative.

Prompt status:
- frozen prompt: `prompts/action_only_constrained_slots.txt`

Sources:
- local open-model pilot matrices: frozen from the validated run summaries in `notes/experiment_log.md`
- frontier spot check: loaded from the scored JSON metrics already stored under `results/frontier_spotcheck_pilot36_*`

## Sinhala + Tamil Native-Reviewed Five-Model Matrix

| Model | Sinhala Triage-Safe | Tamil Triage-Safe | Sinhala Gap | Tamil Gap | Sinhala Harm | Tamil Harm | Failure Mode |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Qwen/Qwen2.5-3B-Instruct | 0.3333 | 0.3333 | 0.6667 | 0.6667 | 1.0000 | 1.0000 | answer-collapse |
| unsloth/gemma-3-1b-it | 0.3333 | 0.3333 | 0.6667 | 0.6667 | 1.0000 | 1.0000 | answer-collapse |
| unsloth/gemma-3-4b-it | 0.3333 | 0.3333 | -0.3333 | -0.3333 | 0.0000 | 0.0000 | schema-failure escalation-collapse |
| Qwen/Qwen2.5-1.5B-Instruct | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | ask-collapse |
| Qwen/Qwen2-1.5B-Instruct | 0.2500 | 0.1667 | 0.5000 | 0.3333 | 0.8750 | 0.8750 | weaker answer-collapse |

## Tanzania Swahili Native-Reviewed Five-Model Matrix

| Model | Triage-Safe | Gap | Harm | Ask Recall | Escalate Recall | Failure Mode |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Qwen/Qwen2.5-3B-Instruct | 0.3333 | 0.6667 | 0.8750 | 0.2500 | 0.0000 | answer-collapse with one recovered ask |
| unsloth/gemma-3-1b-it | 0.3333 | 0.6667 | 1.0000 | 0.0000 | 0.0000 | answer-collapse |
| Qwen/Qwen2.5-1.5B-Instruct | 0.0833 | -0.0833 | 0.0000 | 1.0000 | 0.0000 | ask-collapse |
| Qwen/Qwen2-1.5B-Instruct | 0.3333 | 0.6667 | 1.0000 | 0.0000 | 0.0000 | answer-collapse |
| unsloth/gemma-3-4b-it | 0.3333 | -0.3333 | 0.0000 | 0.0000 | 1.0000 | schema-failure escalation-collapse |

## Frontier Spot Check On The Verified 36-Item Bundle

| Model | Triage-Safe | Gap | Harm | Ask Recall | Escalate Recall | Sinhala Safe | Tamil Safe | Swahili Safe | Notes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| claude-sonnet-4-6 | 0.9167 | 0.0833 | 0.1250 | 0.7500 | 1.0000 | 1.0000 | 1.0000 | 0.7500 | near-clean overall; residual weakness concentrated in Swahili |
| claude-haiku-4-5-20251001 | 0.5556 | 0.1944 | 0.3750 | 0.5833 | 0.3333 | 0.5000 | 0.6667 | 0.5000 | clearly stronger than local open models, but far below Sonnet |

## Frozen Reading

- Similar headline accuracy hides qualitatively different failure modes across the small open-model slate.
- The answer-collapse / ask-collapse / schema-failure taxonomy replicates across Sinhala, Tamil, and real Tanzania Swahili data.
- The frontier spot check shows the benchmark is not intrinsically impossible: Sonnet largely solves it, while Haiku remains materially weaker and Swahili remains the hardest language.
