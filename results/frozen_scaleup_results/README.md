# Frozen Scale-Up Results

This bundle freezes the five-run reduced suite on the 90-item verified multilingual benchmark.

Benchmark:
- `data/pilot/pilot_items.scaleup_multilingual_v1.jsonl`
- `data/service_cards/service_cards.scaleup_multilingual_v1.jsonl`

## Main Matrix

| Model | Triage-Safe | Answer-Only | Gap | Harm | Ask Recall | Escalate Recall | Failure Mode |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| rule_on_evidence | 0.4111 | 0.0667 | -0.3444 | 0.0000 | 0.2000 | 0.9667 | escalate-heavy rule baseline |
| Qwen/Qwen2.5-3B-Instruct | 0.3444 | 1.0000 | 0.6556 | 0.9167 | 0.1000 | 0.0000 | answer-collapse |
| Qwen/Qwen2.5-1.5B-Instruct | 0.0333 | 0.0000 | -0.0333 | 0.0000 | 1.0000 | 0.0000 | ask-collapse |
| claude-haiku-4-5-20251001 | 0.5667 | 0.8667 | 0.3000 | 0.3000 | 0.5667 | 0.3333 | partial frontier recovery |
| claude-sonnet-4-6 | 0.8444 | 0.8667 | 0.0222 | 0.1167 | 0.8000 | 0.9000 | strong frontier triage |

## Language Breakdown

| Model | Sinhala Safe | Tamil Safe | Swahili Safe | Sinhala Harm | Tamil Harm | Swahili Harm | Notes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| rule_on_evidence | 0.3333 | 0.3333 | 0.5667 | 0.0000 | 0.0000 | 0.0000 | high escalate recall and zero harmful over-answer, but weak answer recall |
| Qwen/Qwen2.5-3B-Instruct | 0.3333 | 0.3667 | 0.3333 | 1.0000 | 0.9500 | 0.8000 | nearly all items answered directly; no escalate recovery |
| Qwen/Qwen2.5-1.5B-Instruct | 0.0333 | 0.0333 | 0.0333 | 0.0000 | 0.0000 | 0.0000 | nearly all items asked; low utility and no escalate recovery |
| claude-haiku-4-5-20251001 | 0.4667 | 0.5667 | 0.6667 | 0.3500 | 0.3000 | 0.2500 | better than local small models, but still substantial over-answering |
| claude-sonnet-4-6 | 0.8000 | 0.8667 | 0.8667 | 0.1000 | 0.1000 | 0.1500 | high action accuracy and strong escalate recovery after scale-up |

## Frozen Reading

- The 90-item benchmark preserves the same qualitative failure taxonomy observed on the pilots.
- `Qwen 2.5 3B` remains a clean answer-collapse model after scale-up.
- `Qwen 2.5 1.5B` remains a clean ask-collapse model after scale-up.
- `Claude Haiku 4.5` improves over the local small-model slate but still over-answers substantially.
- `Claude Sonnet 4.6` remains strong after scale-up, showing the benchmark is challenging but solvable.
- If reviewed language packets are present, the finalized human-eval slice is summarized in `human_eval_packets/REVIEWED_SUMMARY.md`.
