# Writing Notes

These are project-specific writing constraints for the paper draft.

## Style

- Use simple English.
- Do not use overly sophisticated or lab-polished language.
- The tone should feel like careful student research, not corporate or inflated writing.
- Some light grammar roughness is acceptable if the paper still reads clearly.
- Prefer short sentences over dense academic phrasing.

## Paper Limits

- Main paper limit: 4 pages.
- References: unlimited.
- Appendix: unlimited.
- Keep the main paper focused on the core benchmark setup, main results, and main failure taxonomy.
- Move extended examples, dataset details, extra tables, and extra breakdowns into the appendix.

## Visual Standard

- Figures should look research-grade, not default quick plots.
- Use clean typography, balanced spacing, and publication-style colors.
- Avoid cluttered legends and crowded panels.
- Prefer a few strong figures over many weak ones.

## Positioning

- Keep the paper grounded in Global South public-service use cases.
- Make the problem feel practical and safety-relevant.
- Do not oversell the benchmark as larger or more complete than it is.
- Be explicit that the human-eval slice is single-reviewer per language, not a large adjudication study.

## Current Empirical Anchor

- The frozen scale-up bundle is the primary source of truth:
  - `results/frozen_scaleup_results/`
- The reviewed human-eval slice is summarized in:
  - `results/frozen_scaleup_results/human_eval_packets/REVIEWED_SUMMARY.md`
