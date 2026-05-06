# Public Service Triage: Public Release Bundle

This folder is a cleaned public release bundle for the paper:

**Answer, Ask, or Escalate? Evaluating Public-Service Triage in Global South Languages**

It contains the reproducible materials that are intended to go public:

- paper source and compiled PDF
- benchmark construction and evaluation scripts
- prompts and configs
- service cards and benchmark data
- frozen pilot and scale-up result bundles
- reviewed localization and human-evaluation sheets
- the HTML/JS source used to render the main Figure 1 asset

## Key folders

- `paper/`: ICML workshop paper source, appendix, figures, and `main.pdf`
- `scripts/`: benchmark assembly, validation, evaluation, and freezing scripts
- `prompts/`: constrained triage prompts
- `data/service_cards/`: language-specific service-card artifacts
- `data/pilot/`: pilot, scale-up, reviewed localization, and reviewed benchmark items
- `results/frozen_scaleup_results/`: final frozen scale-up tables and human-eval packets
- `results/frozen_pilot_tables/`: frozen pilot comparison tables
- `globalsouthicml/`: HTML/CSS/JS source and assets for the redesigned Figure 1

## Reviewer and interview-style materials

No separate interview transcript files were present in the working project snapshot. The public bundle therefore includes the reviewer-facing materials that exist in the repo:

- reviewed localization sheets in `data/pilot/`
- reviewed human-evaluation packets in `results/frozen_scaleup_results/human_eval_packets/`
- collaborator packet materials in `results/collaborator_packets/`

## Compute note

The local open-model scale-up runs were designed to be reproducible on free Kaggle Tesla T4 GPUs.
