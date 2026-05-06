#!/usr/bin/env python3

import argparse
import subprocess
import sys
from pathlib import Path


def run(command, cwd):
    print("$ " + " ".join(command), flush=True)
    subprocess.run(command, cwd=cwd, check=True)


def default_title(model_id):
    short = model_id.split("/")[-1]
    return f"Scale-Up Multilingual v1 - {short}"


def main():
    parser = argparse.ArgumentParser(
        description="Run one local-model evaluation on the 90-item scale-up multilingual benchmark."
    )
    parser.add_argument("--model-id", required=True, help="Hugging Face model id")
    parser.add_argument("--output-dir", required=True, help="Results directory for predictions, tables, and reports")
    parser.add_argument(
        "--benchmark",
        default="data/pilot/pilot_items.scaleup_multilingual_v1.jsonl",
        help="Benchmark JSONL path",
    )
    parser.add_argument(
        "--service-cards",
        default="data/service_cards/service_cards.scaleup_multilingual_v1.jsonl",
        help="Service cards JSONL path",
    )
    parser.add_argument(
        "--prompt-template",
        default="prompts/action_only_constrained_slots.txt",
        help="Prompt template path",
    )
    parser.add_argument("--title", help="Optional report title override")
    parser.add_argument("--max-new-tokens", type=int, default=96)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--top-p", type=float, default=1.0)
    parser.add_argument("--limit", type=int, help="Optional item limit")
    parser.add_argument("--load-in-4bit", action="store_true")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--trust-remote-code", action="store_true")
    parser.add_argument("--skip-human-eval", action="store_true")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parents[1]
    python = sys.executable

    pred_dir = Path(args.output_dir) / "predictions"
    table_dir = Path(args.output_dir) / "tables"
    report_dir = Path(args.output_dir) / "reports"
    pred_dir.mkdir(parents=True, exist_ok=True)
    table_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)

    pred_path = pred_dir / "local_model.original.jsonl"
    metrics_path = table_dir / "local_model.original.metrics.json"
    report_path = report_dir / "local_model.original.report.md"
    human_eval_path = report_dir / "local_model.human_eval.csv"

    run(
        [python, "scripts/validate_records.py", "--kind", "benchmark_items", "--path", args.benchmark],
        repo_root,
    )
    run(
        [python, "scripts/validate_records.py", "--kind", "service_cards", "--path", args.service_cards],
        repo_root,
    )
    run(
        [
            python,
            "scripts/validate_dataset.py",
            "--service-cards",
            args.service_cards,
            "--benchmark",
            args.benchmark,
        ],
        repo_root,
    )

    local_model_cmd = [
        python,
        "scripts/run_local_model.py",
        "--benchmark",
        args.benchmark,
        "--service-cards",
        args.service_cards,
        "--prompt-template",
        args.prompt_template,
        "--model-id",
        args.model_id,
        "--output",
        str(pred_path),
        "--max-new-tokens",
        str(args.max_new_tokens),
        "--temperature",
        str(args.temperature),
        "--top-p",
        str(args.top_p),
    ]
    if args.limit:
        local_model_cmd.extend(["--limit", str(args.limit)])
    if args.load_in_4bit:
        local_model_cmd.append("--load-in-4bit")
    if args.resume:
        local_model_cmd.append("--resume")
    if args.trust_remote_code:
        local_model_cmd.append("--trust-remote-code")

    run(local_model_cmd, repo_root)

    run(
        [
            python,
            "scripts/score_triage.py",
            "--gold",
            args.benchmark,
            "--predictions",
            str(pred_path),
            "--output",
            str(metrics_path),
        ],
        repo_root,
    )
    run(
        [
            python,
            "scripts/render_experiment_report.py",
            "--gold",
            args.benchmark,
            "--predictions",
            str(pred_path),
            "--output",
            str(report_path),
            "--title",
            args.title or default_title(args.model_id),
        ],
        repo_root,
    )
    if not args.skip_human_eval:
        run(
            [
                python,
                "scripts/prepare_human_eval_sheet.py",
                "--gold",
                args.benchmark,
                "--predictions",
                str(pred_path),
                "--output-csv",
                str(human_eval_path),
                "--per-language-action",
                "1",
            ],
            repo_root,
        )

    print("\nFinished scale-up run.", flush=True)
    print(f"- predictions: {pred_path}", flush=True)
    print(f"- metrics: {metrics_path}", flush=True)
    print(f"- report: {report_path}", flush=True)
    if not args.skip_human_eval:
        print(f"- human eval: {human_eval_path}", flush=True)


if __name__ == "__main__":
    main()
