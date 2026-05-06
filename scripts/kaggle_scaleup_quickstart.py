#!/usr/bin/env python3

import argparse
import glob
import shutil
import subprocess
import sys
from pathlib import Path


def is_repo_root(path):
    path = Path(path)
    return (
        path.exists()
        and (path / "project_config.json").exists()
        and (path / "scripts" / "run_scaleup_model.py").exists()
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

    for root in [Path("/kaggle/input"), Path("/kaggle/working")]:
        if not root.exists():
            continue
        try:
            for config_path in root.rglob("project_config.json"):
                candidates.append(config_path.parent)
        except OSError:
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
        "Could not find the public_service_triage folder with scripts/run_scaleup_model.py. Upload or attach the latest repo first."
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
    parser = argparse.ArgumentParser(
        description="Kaggle-friendly one-command runner for the 90-item scale-up multilingual benchmark."
    )
    parser.add_argument("--repo-root", help="Optional explicit path to public_service_triage")
    parser.add_argument("--working-copy", default="/kaggle/working/public_service_triage_scaleup_run")
    parser.add_argument("--model-id", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--benchmark", default="data/pilot/pilot_items.scaleup_multilingual_v1.jsonl")
    parser.add_argument(
        "--service-cards",
        default="data/service_cards/service_cards.scaleup_multilingual_v1.jsonl",
    )
    parser.add_argument("--prompt-template", default="prompts/action_only_constrained_slots.txt")
    parser.add_argument("--max-new-tokens", type=int, default=96)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--top-p", type=float, default=1.0)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--load-in-4bit", action="store_true")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--trust-remote-code", action="store_true")
    parser.add_argument("--skip-human-eval", action="store_true")
    parser.add_argument("--title")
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
        "scripts/run_scaleup_model.py",
        "--model-id",
        args.model_id,
        "--output-dir",
        args.output_dir,
        "--benchmark",
        args.benchmark,
        "--service-cards",
        args.service_cards,
        "--prompt-template",
        args.prompt_template,
        "--max-new-tokens",
        str(args.max_new_tokens),
        "--temperature",
        str(args.temperature),
        "--top-p",
        str(args.top_p),
    ]
    if args.limit:
        command.extend(["--limit", str(args.limit)])
    if args.load_in_4bit:
        command.append("--load-in-4bit")
    if args.resume:
        command.append("--resume")
    if args.trust_remote_code:
        command.append("--trust-remote-code")
    if args.skip_human_eval:
        command.append("--skip-human-eval")
    if args.title:
        command.extend(["--title", args.title])

    run(command, repo_root)


if __name__ == "__main__":
    main()
