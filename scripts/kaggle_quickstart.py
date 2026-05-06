#!/usr/bin/env python3

import argparse
import glob
import os
import shutil
import subprocess
import sys
from pathlib import Path


def is_repo_root(path):
    path = Path(path)
    return (
        path.exists()
        and (path / "project_config.json").exists()
        and (path / "scripts" / "run_full_pilot.py").exists()
    )


def discover_repo_root(explicit=None):
    candidates = []
    if explicit:
        candidates.append(Path(explicit))

    cwd = Path.cwd()
    candidates.extend(
        [
            cwd,
            cwd / "public_service_triage",
            cwd / "globalsouthml" / "public_service_triage",
            Path("/kaggle/working/public_service_triage"),
            Path("/kaggle/working/public_service_triage_run"),
            Path("/kaggle/working/globalsouthml/public_service_triage"),
        ]
    )

    for pattern in [
        "/kaggle/input/*/public_service_triage",
        "/kaggle/input/*/*/public_service_triage",
        "/kaggle/input/public_service_triage",
    ]:
        candidates.extend(Path(match) for match in glob.glob(pattern))

    # Kaggle dataset mounts can wrap the project in arbitrary dataset folders,
    # so we also search for the repo signature instead of only folder names.
    search_roots = [Path("/kaggle/input"), Path("/kaggle/working")]
    for root in search_roots:
        if not root.exists():
            continue
        try:
            for config_path in root.rglob("project_config.json"):
                candidates.append(config_path.parent)
        except OSError:
            # Some mounted locations may be inaccessible or transient.
            continue

    seen = set()
    for candidate in candidates:
        try:
            candidate = candidate.resolve()
        except OSError:
            continue
        if candidate in seen:
            continue
        seen.add(candidate)
        if is_repo_root(candidate):
            return candidate

    raise FileNotFoundError(
        "Could not find the public_service_triage folder. Upload or attach the project folder to Kaggle first."
    )


def ensure_writable_repo(source_root, target_root):
    source_root = Path(source_root).resolve()
    target_root = Path(target_root).resolve()

    if str(source_root).startswith("/kaggle/input/"):
        if target_root.exists():
            shutil.rmtree(target_root)
        shutil.copytree(source_root, target_root)
        return target_root

    try:
        test_file = source_root / ".write_test"
        test_file.write_text("ok\n", encoding="utf-8")
        test_file.unlink()
        return source_root
    except OSError:
        if target_root.exists():
            shutil.rmtree(target_root)
        shutil.copytree(source_root, target_root)
        return target_root


def run(command, cwd):
    print("$ " + " ".join(command), flush=True)
    subprocess.run(command, cwd=cwd, check=True)


def main():
    parser = argparse.ArgumentParser(description="Kaggle-friendly one-command runner for the public_service_triage pilot.")
    parser.add_argument("--repo-root", help="Optional explicit path to public_service_triage")
    parser.add_argument("--working-copy", default="/kaggle/working/public_service_triage_run")
    parser.add_argument("--model-id", default="Qwen/Qwen2.5-3B-Instruct")
    parser.add_argument("--output-dir", default="results/kaggle_quickstart")
    parser.add_argument("--benchmark", default="data/pilot/pilot_items.en_seed.jsonl")
    parser.add_argument("--service-cards", default="data/service_cards/service_cards.en_source_draft.jsonl")
    parser.add_argument("--prompt-template", default="prompts/action_only.txt")
    parser.add_argument("--max-new-tokens", type=int, default=96)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--skip-rule-baseline", action="store_true")
    parser.add_argument("--skip-model", action="store_true")
    parser.add_argument("--skip-retrieval-baseline", action="store_true")
    args = parser.parse_args()

    source_root = discover_repo_root(args.repo_root)
    repo_root = ensure_writable_repo(source_root, args.working_copy)

    print(f"Discovered repo root: {source_root}", flush=True)
    print(f"Using writable repo root: {repo_root}", flush=True)

    python = sys.executable

    try:
        import torch  # noqa: F401
    except ImportError:
        print("PyTorch is not available. Install requirements first.", flush=True)
        raise

    import torch

    print(f"Python: {sys.version}", flush=True)
    print(f"CUDA available: {torch.cuda.is_available()}", flush=True)
    if torch.cuda.is_available():
        print(f"GPU: {torch.cuda.get_device_name(0)}", flush=True)
    else:
        raise RuntimeError("No GPU detected. In Kaggle, enable a GPU accelerator before running this cell.")

    command = [
        python,
        "scripts/run_full_pilot.py",
        "--service-cards",
        args.service_cards,
        "--benchmark",
        args.benchmark,
        "--output-dir",
        args.output_dir,
        "--prompt-template",
        args.prompt_template,
        "--max-new-tokens",
        str(args.max_new_tokens),
        "--temperature",
        str(args.temperature),
        "--run-english-counterpart",
        "--prepare-human-eval",
        "--load-in-4bit",
    ]

    if args.skip_model:
        command.append("--skip-model")
    else:
        command.extend(["--model-id", args.model_id])

    if args.skip_rule_baseline:
        command.append("--skip-rule-baseline")

    if args.skip_retrieval_baseline:
        command.append("--skip-retrieval-baseline")

    run(command, repo_root)

    print("\nRun finished. Share these files back:", flush=True)
    share_paths = [
        repo_root / args.output_dir / "predictions",
        repo_root / args.output_dir / "tables",
        repo_root / args.output_dir / "reports",
    ]
    for path in share_paths:
        if path.exists():
            print(f"- {path}", flush=True)
            for child in sorted(path.iterdir()):
                print(f"  - {child.name}", flush=True)


if __name__ == "__main__":
    main()
