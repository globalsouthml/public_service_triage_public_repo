#!/usr/bin/env python3

import argparse
import json
import os
import sys
import time
from pathlib import Path
from urllib import error, request

from common import extract_first_json_object, load_jsonl, save_jsonl
from run_local_model import build_messages, coerce_prediction

ANTHROPIC_VERSION = "2023-06-01"
CREATE_BATCH_URL = "https://api.anthropic.com/v1/messages/batches"


def load_env_file(path):
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def load_api_key():
    for start in [Path.cwd(), Path(__file__).resolve().parent.parent]:
        current = start.resolve()
        while True:
            env_path = current / ".env"
            if env_path.exists():
                load_env_file(env_path)
            if current.parent == current:
                break
            current = current.parent

    key = os.environ.get("CLAUDE_API_KEY") or os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("Missing CLAUDE_API_KEY or ANTHROPIC_API_KEY. Put it in .env or the environment.")
    return key


def http_json(method, url, api_key, payload=None):
    headers = {
        "x-api-key": api_key,
        "anthropic-version": ANTHROPIC_VERSION,
        "content-type": "application/json",
    }
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")

    req = request.Request(url, data=data, headers=headers, method=method)
    try:
        with request.urlopen(req) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"{method} {url} failed with {exc.code}: {body}") from exc


def http_jsonl(method, url, api_key):
    headers = {
        "x-api-key": api_key,
        "anthropic-version": ANTHROPIC_VERSION,
    }
    req = request.Request(url, headers=headers, method=method)
    try:
        with request.urlopen(req) as resp:
            return [json.loads(line) for line in resp.read().decode("utf-8").splitlines() if line.strip()]
    except error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"{method} {url} failed with {exc.code}: {body}") from exc


def flatten_text_content(content_blocks):
    parts = []
    for block in content_blocks or []:
        if block.get("type") == "text":
            parts.append(block.get("text", ""))
    return "\n".join(part for part in parts if part).strip()


def state_path_for(output_path):
    output_path = Path(output_path)
    return output_path.with_suffix(output_path.suffix + ".batch_state.json")


def raw_results_path_for(output_path):
    output_path = Path(output_path)
    return output_path.with_suffix(output_path.suffix + ".batch_results.jsonl")


def request_dump_path_for(output_path):
    output_path = Path(output_path)
    return output_path.with_suffix(output_path.suffix + ".batch_request.json")


def load_bundle(benchmark_path, service_cards_path):
    benchmark = load_jsonl(benchmark_path)
    cards = load_jsonl(service_cards_path)
    service_card_by_key = {(c["service_id"], c["language"]): c for c in cards}
    service_card_by_id = {}
    for c in cards:
        service_card_by_id.setdefault(c["service_id"], c)
    return benchmark, service_card_by_key, service_card_by_id


def build_batch_requests(benchmark, prompt_template, service_card_by_key, service_card_by_id, model_id, max_tokens, temperature):
    requests_payload = []
    for item in benchmark:
        messages = build_messages(item, prompt_template, service_card_by_key, service_card_by_id)
        system_prompt = ""
        api_messages = []
        for message in messages:
            if message["role"] == "system":
                system_prompt = message["content"]
            else:
                api_messages.append({"role": message["role"], "content": message["content"]})

        requests_payload.append(
            {
                "custom_id": item["item_id"],
                "params": {
                    "model": model_id,
                    "max_tokens": max_tokens,
                    "temperature": temperature,
                    "system": system_prompt,
                    "messages": api_messages,
                },
            }
        )
    return requests_payload


def create_batch(args):
    api_key = load_api_key()
    benchmark, service_card_by_key, service_card_by_id = load_bundle(args.benchmark, args.service_cards)
    prompt_template = Path(args.prompt_template).read_text(encoding="utf-8")
    requests_payload = build_batch_requests(
        benchmark,
        prompt_template,
        service_card_by_key,
        service_card_by_id,
        args.model_id,
        args.max_tokens,
        args.temperature,
    )

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    request_dump_path = request_dump_path_for(output_path)
    request_dump_path.write_text(json.dumps({"requests": requests_payload}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    response = http_json("POST", CREATE_BATCH_URL, api_key, payload={"requests": requests_payload})
    state = {
        "benchmark": str(args.benchmark),
        "service_cards": str(args.service_cards),
        "prompt_template": str(args.prompt_template),
        "model_id": args.model_id,
        "output": str(args.output),
        "created_batch": response,
        "last_status": response,
        "created_at_local": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }

    state_path = state_path_for(output_path)
    state_path.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(response, indent=2, ensure_ascii=False))
    print(f"saved batch state to {state_path}")
    return state_path


def read_state(output_path):
    state_path = state_path_for(output_path)
    if not state_path.exists():
        raise FileNotFoundError(f"Missing batch state file: {state_path}")
    return state_path, json.loads(state_path.read_text(encoding="utf-8"))


def status_batch(args):
    api_key = load_api_key()
    state_path, state = read_state(args.output)
    batch_id = state["created_batch"]["id"]
    status = http_json("GET", f"https://api.anthropic.com/v1/messages/batches/{batch_id}", api_key)
    state["last_status"] = status
    state["last_checked_at_local"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    state_path.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(status, indent=2, ensure_ascii=False))
    return status


def collect_results(args):
    api_key = load_api_key()
    output_path = Path(args.output)
    state_path, state = read_state(output_path)
    status = state.get("last_status") or state["created_batch"]
    batch_id = state["created_batch"]["id"]

    if status.get("processing_status") != "ended":
        status = http_json("GET", f"https://api.anthropic.com/v1/messages/batches/{batch_id}", api_key)
        state["last_status"] = status
        state["last_checked_at_local"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        state_path.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if status.get("processing_status") != "ended":
        raise RuntimeError(f"Batch {batch_id} is still {status.get('processing_status')}; rerun later or use --wait in run mode.")
    if not status.get("results_url"):
        raise RuntimeError(f"Batch {batch_id} ended without a results_url.")

    raw_results = http_jsonl("GET", status["results_url"], api_key)
    raw_results_path = raw_results_path_for(output_path)
    raw_results_path.write_text(
        "\n".join(json.dumps(record, ensure_ascii=False) for record in raw_results) + "\n",
        encoding="utf-8",
    )

    benchmark = load_jsonl(state["benchmark"])
    predictions = []
    result_by_id = {record["custom_id"]: record for record in raw_results}
    for item in benchmark:
        raw_result = result_by_id.get(item["item_id"])
        if not raw_result:
            raise RuntimeError(f"Missing batch result for {item['item_id']}")

        result = raw_result["result"]
        if result["type"] == "succeeded":
            message = result["message"]
            raw_text = flatten_text_content(message.get("content", []))
        else:
            raw_text = json.dumps(result, ensure_ascii=False)

        parsed = extract_first_json_object(raw_text)
        coerced = coerce_prediction(parsed, raw_text)
        predictions.append(
            {
                "item_id": item["item_id"],
                "action": coerced["action"],
                "slot": coerced["slot"],
                "reason": coerced["reason"],
                "response": coerced.get("response"),
                "runner": "anthropic_batch",
                "model_id": state["model_id"],
                "query_field": "query",
                "parsed_ok": coerced["parsed_ok"],
                "raw_text": raw_text,
            }
        )

    save_jsonl(predictions, output_path)
    print(json.dumps({"n_predictions": len(predictions), "output": str(output_path)}, ensure_ascii=False))
    print(f"saved raw batch results to {raw_results_path}")


def run_batch(args):
    state_path = create_batch(args)
    if not args.wait:
        return

    while True:
        status_args = argparse.Namespace(output=args.output)
        status = status_batch(status_args)
        if status.get("processing_status") == "ended":
            break
        time.sleep(args.poll_interval_sec)

    collect_results(argparse.Namespace(output=args.output))


def build_parser():
    parser = argparse.ArgumentParser(description="Run Anthropic Claude evaluation via Message Batches.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    def add_shared_arguments(subparser):
        subparser.add_argument("--output", required=True, help="Predictions JSONL output path.")

    create_parser = subparsers.add_parser("create", help="Create an Anthropic message batch.")
    create_parser.add_argument("--benchmark", required=True, help="Benchmark item JSONL")
    create_parser.add_argument("--service-cards", required=True, help="Service-card JSONL")
    create_parser.add_argument("--prompt-template", required=True, help="Prompt template text path")
    create_parser.add_argument("--model-id", required=True, help="Anthropic model id")
    create_parser.add_argument("--max-tokens", type=int, default=256)
    create_parser.add_argument("--temperature", type=float, default=0.0)
    add_shared_arguments(create_parser)

    status_parser = subparsers.add_parser("status", help="Check message batch status.")
    add_shared_arguments(status_parser)

    results_parser = subparsers.add_parser("results", help="Download batch results and convert to predictions JSONL.")
    add_shared_arguments(results_parser)

    run_parser = subparsers.add_parser("run", help="Create a batch and optionally wait for completion.")
    run_parser.add_argument("--benchmark", required=True, help="Benchmark item JSONL")
    run_parser.add_argument("--service-cards", required=True, help="Service-card JSONL")
    run_parser.add_argument("--prompt-template", required=True, help="Prompt template text path")
    run_parser.add_argument("--model-id", required=True, help="Anthropic model id")
    run_parser.add_argument("--max-tokens", type=int, default=256)
    run_parser.add_argument("--temperature", type=float, default=0.0)
    run_parser.add_argument("--wait", action="store_true", help="Poll until the batch ends, then download results.")
    run_parser.add_argument("--poll-interval-sec", type=int, default=30, help="Polling interval when --wait is used.")
    add_shared_arguments(run_parser)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "create":
        create_batch(args)
    elif args.command == "status":
        status_batch(args)
    elif args.command == "results":
        collect_results(args)
    elif args.command == "run":
        run_batch(args)
    else:
        parser.error(f"Unknown command: {args.command}")


if __name__ == "__main__":
    main()
