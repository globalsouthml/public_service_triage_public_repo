#!/usr/bin/env python3
"""Build a clean public release folder for the project."""

from __future__ import annotations

import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT.parent / "public_service_triage_public_repo"


TOP_LEVEL_FILES = [
    "Makefile",
    "project_config.json",
    ".env.example",
    ".gitignore",
    "requirements-kaggle.txt",
]


TOP_LEVEL_DIRS = [
    "configs",
    "prompts",
    "templates",
    "scripts",
    "notes",
]


DATA_SUBDIRS = [
    "service_cards",
    "sources",
    "pilot",
    "predictions",
]


RESULTS_SUBDIRS = [
    "frozen_scaleup_results",
    "frozen_pilot_tables",
    "scaleup_multilingual_v1_baselines",
    "scaleup_multilingual_v1_qwen25_3b",
    "scaleup_multilingual_v1_qwen25_15b",
    "scaleup_multilingual_v1_haiku45",
    "scaleup_multilingual_v1_sonnet46",
    "frontier_spotcheck_pilot36_sonnet46",
    "frontier_spotcheck_pilot36_haiku45",
    "english_reference_authored_baselines",
    "tz_english_reference_authored_baselines",
    "collaborator_packets",
]


PAPER_KEEP = [
    "main.tex",
    "main.pdf",
    "references.bib",
    "WRITING_NOTES.md",
    "icml2026.sty",
    "algorithmic.sty",
    "algorithm.sty",
    "natbib.sty",
    "Makefile",
]


PAPER_DIRS = [
    "sections",
    "figures",
    "figure_html",
]


EXCLUDE_NAMES = {
    ".DS_Store",
    "__pycache__",
    ".tectonic-cache",
    ".fontconfig",
    ".mplconfig",
    "tmp",
    "page_previews",
    "page_previews_current",
    "page_previews_fresh",
    "page_previews_latest",
    "page_previews_postpass",
    "page_checks",
}


EXCLUDE_SUFFIXES = {
    ".pyc",
    ".pyo",
    ".log",
    ".aux",
    ".blg",
    ".out",
}


README_TEXT = """# Public Service Triage: Public Release Bundle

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
"""


def should_skip(path: Path) -> bool:
    if path.name in EXCLUDE_NAMES:
        return True
    if path.suffix in EXCLUDE_SUFFIXES:
        return True
    return False


def copy_file(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def copy_tree(src: Path, dst: Path) -> None:
    for item in src.rglob("*"):
        if should_skip(item):
            continue
        rel = item.relative_to(src)
        out = dst / rel
        if item.is_dir():
            out.mkdir(parents=True, exist_ok=True)
        else:
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, out)


def build_release(output_dir: Path) -> None:
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True)

    for rel in TOP_LEVEL_FILES:
        src = ROOT / rel
        if src.exists():
            copy_file(src, output_dir / rel)

    for rel in TOP_LEVEL_DIRS:
        src = ROOT / rel
        if src.exists():
            copy_tree(src, output_dir / rel)

    figure_src = ROOT.parent / "globalsouthicml"
    if figure_src.exists():
        copy_tree(figure_src, output_dir / "globalsouthicml")

    data_root = ROOT / "data"
    for rel in DATA_SUBDIRS:
        src = data_root / rel
        if src.exists():
            copy_tree(src, output_dir / "data" / rel)

    results_root = ROOT / "results"
    for rel in RESULTS_SUBDIRS:
        src = results_root / rel
        if src.exists():
            copy_tree(src, output_dir / "results" / rel)

    paper_src = ROOT / "paper"
    paper_dst = output_dir / "paper"
    paper_dst.mkdir(parents=True, exist_ok=True)
    for rel in PAPER_KEEP:
        src = paper_src / rel
        if src.exists():
            copy_file(src, paper_dst / rel)
    for rel in PAPER_DIRS:
        src = paper_src / rel
        if src.exists():
            copy_tree(src, paper_dst / rel)

    (output_dir / "README.md").write_text(README_TEXT, encoding="utf-8")


def main() -> None:
    build_release(DEFAULT_OUTPUT)
    print(f"Built public release repo at: {DEFAULT_OUTPUT}")


if __name__ == "__main__":
    main()
