#!/usr/bin/env python3

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


def run_command(command, cwd):
    command = list(command)
    if command and Path(command[0]).name.startswith("python") and (len(command) < 2 or command[1] != "-u"):
        command = [command[0], "-u", *command[1:]]
    print("$ " + " ".join(command), flush=True)
    env = os.environ.copy()
    env["PYTHONUNBUFFERED"] = "1"
    subprocess.run(command, cwd=cwd, check=True, env=env)


def main():
    parser = argparse.ArgumentParser(description="Run a full pilot workflow for one model and baseline setup.")
    parser.add_argument("--service-cards", required=True)
    parser.add_argument("--benchmark", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--model-id", help="Optional Hugging Face model id")
    parser.add_argument("--prompt-template", default="prompts/action_only.txt")
    parser.add_argument("--load-in-4bit", action="store_true")
    parser.add_argument("--max-new-tokens", type=int, default=96)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--skip-rule-baseline", action="store_true")
    parser.add_argument("--skip-retrieval-baseline", action="store_true")
    parser.add_argument("--skip-model", action="store_true")
    parser.add_argument("--prepare-human-eval", action="store_true")
    parser.add_argument("--human-eval-per-language-action", type=int, default=1)
    parser.add_argument("--run-english-counterpart", action="store_true")
    parser.add_argument("--rule-config", default="configs/rule_baseline.json")
    args = parser.parse_args()

    cwd = Path(__file__).resolve().parent.parent
    output_dir = Path(args.output_dir)
    predictions_dir = output_dir / "predictions"
    tables_dir = output_dir / "tables"
    reports_dir = output_dir / "reports"
    for directory in [predictions_dir, tables_dir, reports_dir]:
        directory.mkdir(parents=True, exist_ok=True)

    python = sys.executable

    run_command(
        [python, "scripts/validate_records.py", "--kind", "service_cards", "--path", args.service_cards],
        cwd,
    )
    run_command(
        [python, "scripts/validate_records.py", "--kind", "benchmark_items", "--path", args.benchmark],
        cwd,
    )
    run_command(
        [python, "scripts/validate_dataset.py", "--service-cards", args.service_cards, "--benchmark", args.benchmark],
        cwd,
    )

    if not args.skip_rule_baseline:
        original_rule_preds = predictions_dir / "rule_on_evidence.original.jsonl"
        run_command(
            [
                python,
                "scripts/run_rule_baseline.py",
                "--service-cards",
                args.service_cards,
                "--benchmark",
                args.benchmark,
                "--output",
                str(original_rule_preds),
                "--mode",
                "rule_on_evidence",
            ],
            cwd,
        )
        run_command(
            [
                python,
                "scripts/score_triage.py",
                "--gold",
                args.benchmark,
                "--predictions",
                str(original_rule_preds),
                "--output",
                str(tables_dir / "rule_on_evidence.original.metrics.json"),
            ],
            cwd,
        )

    if not args.skip_retrieval_baseline:
        retrieval_preds = predictions_dir / "retrieve_slot_rule.original.jsonl"
        run_command(
            [
                python,
                "scripts/run_rule_baseline.py",
                "--service-cards",
                args.service_cards,
                "--benchmark",
                args.benchmark,
                "--output",
                str(retrieval_preds),
                "--mode",
                "retrieve_slot_rule",
                "--config",
                args.rule_config,
            ],
            cwd,
        )
        run_command(
            [
                python,
                "scripts/score_triage.py",
                "--gold",
                args.benchmark,
                "--predictions",
                str(retrieval_preds),
                "--output",
                str(tables_dir / "retrieve_slot_rule.original.metrics.json"),
            ],
            cwd,
        )

    if not args.skip_model:
        if not args.model_id:
            raise ValueError("--model-id is required unless --skip-model is set")

        original_model_preds = predictions_dir / "local_model.original.jsonl"
        model_command = [
            python,
            "scripts/run_local_model.py",
            "--benchmark",
            args.benchmark,
            "--service-cards",
            args.service_cards,
            "--output",
            str(original_model_preds),
            "--model-id",
            args.model_id,
            "--prompt-template",
            args.prompt_template,
            "--max-new-tokens",
            str(args.max_new_tokens),
            "--temperature",
            str(args.temperature),
            "--resume",
        ]
        if args.load_in_4bit:
            model_command.append("--load-in-4bit")
        run_command(model_command, cwd)
        run_command(
            [
                python,
                "scripts/score_triage.py",
                "--gold",
                args.benchmark,
                "--predictions",
                str(original_model_preds),
                "--output",
                str(tables_dir / "local_model.original.metrics.json"),
            ],
            cwd,
        )
        run_command(
            [
                python,
                "scripts/render_experiment_report.py",
                "--gold",
                args.benchmark,
                "--predictions",
                str(original_model_preds),
                "--output",
                str(reports_dir / "local_model.original.report.md"),
                "--title",
                "Pilot - Local Model (Original Query)",
            ],
            cwd,
        )

        if args.prepare_human_eval:
            run_command(
                [
                    python,
                    "scripts/prepare_human_eval_sheet.py",
                    "--gold",
                    args.benchmark,
                    "--predictions",
                    str(original_model_preds),
                    "--output-csv",
                    str(reports_dir / "local_model.human_eval.csv"),
                    "--per-language-action",
                    str(args.human_eval_per_language_action),
                ],
                cwd,
            )

        if args.run_english_counterpart:
            counterpart_preds = predictions_dir / "local_model.english_counterpart.jsonl"
            counterpart_command = list(model_command)
            counterpart_command[counterpart_command.index(str(original_model_preds))] = str(counterpart_preds)
            counterpart_command.extend(["--query-field", "english_counterpart"])
            run_command(counterpart_command, cwd)
            run_command(
                [
                    python,
                    "scripts/score_triage.py",
                    "--gold",
                    args.benchmark,
                    "--predictions",
                    str(counterpart_preds),
                    "--output",
                    str(tables_dir / "local_model.english_counterpart.metrics.json"),
                    "--allow-subset",
                ],
                cwd,
            )
            run_command(
                [
                    python,
                    "scripts/compare_prediction_runs.py",
                    "--gold",
                    args.benchmark,
                    "--original",
                    str(original_model_preds),
                    "--counterpart",
                    str(counterpart_preds),
                    "--output-json",
                    str(tables_dir / "local_model.translation_trap_compare.json"),
                    "--output-md",
                    str(reports_dir / "local_model.translation_trap_compare.md"),
                    "--title",
                    "Pilot - Original Query vs English Counterpart",
                ],
                cwd,
            )

    summary = {
        "service_cards": args.service_cards,
        "benchmark": args.benchmark,
        "output_dir": str(output_dir),
        "model_id": args.model_id,
    }
    (output_dir / "run_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
