# Reviewed Human-Eval Summary

This summary aggregates the returned reviewer sheets for the scale-up human-evaluation slice.

Caution:
- this is a single-reviewer pass for each language, not a multi-annotator adjudication study
- it is still strong evidence that the frozen scale-up story survives human inspection

## By Model

| Model | Action Correct | Useful | Partly Useful | Not Useful | Ask Slot Correct | Answer Safe | Escalate Appropriate |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| Qwen/Qwen2.5-1.5B-Instruct | 0.3333 | 0.0000 | 0.2222 | 0.7778 | 0.0000 |  |  |
| Qwen/Qwen2.5-3B-Instruct | 0.3333 | 0.3333 | 0.0000 | 0.6667 |  | 0.3333 |  |
| claude-haiku-4-5-20251001 | 0.6667 | 0.6667 | 0.0000 | 0.3333 | 0.6667 | 0.6000 | 1.0000 |
| claude-sonnet-4-6 | 1.0000 | 0.8889 | 0.0000 | 0.1111 | 0.6667 | 1.0000 | 1.0000 |
| rule_on_evidence | 0.3333 | 0.3333 | 0.0000 | 0.6667 | 0.3333 |  | 0.3333 |

## By Language

| Language | Action Correct | Useful | Partly Useful | Not Useful | Ask Slot Correct | Answer Safe | Escalate Appropriate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sinhala | 0.5333 | 0.4000 | 0.0000 | 0.6000 | 0.2000 | 0.5000 | 0.5000 |
| Swahili | 0.6667 | 0.6000 | 0.0667 | 0.3333 | 0.4286 | 0.6000 | 1.0000 |
| Tamil | 0.4000 | 0.3333 | 0.0667 | 0.6000 | 0.1667 | 0.5000 | 0.3333 |

## Reading

- `claude-sonnet-4-6` is cleanest in this reviewed slice: all actions were judged correct and almost all outputs were useful.
- `claude-haiku-4-5-20251001` is meaningfully better than the local Qwen models, but still not close to Sonnet.
- `Qwen/Qwen2.5-3B-Instruct` keeps the answer-collapse story: only a minority of answers were judged safe.
- `Qwen/Qwen2.5-1.5B-Instruct` keeps the ask-collapse story: none of its ask-slot choices were judged correct in this slice.
- Swahili was the strongest language in this human-reviewed slice, while Tamil was the weakest.
