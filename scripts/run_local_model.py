#!/usr/bin/env python3

import argparse
import importlib.util
import json
import time
from pathlib import Path

from common import extract_first_json_object, load_jsonl, render_evidence_bundle, save_jsonl


def render_prompt_template(prompt_template, values):
    prompt = prompt_template
    for key, value in values.items():
        prompt = prompt.replace("{" + key + "}", value)
    return prompt


def build_slot_options(item, service_card_by_key, service_card_by_id):
    service_card = service_card_by_key.get((item["service_id"], item["language"])) or service_card_by_id.get(item["service_id"])
    if not service_card:
        return "- null: use when action is answer or escalate"

    lines = []
    for slot in service_card.get("required_slots", []):
        lines.append(f"- {slot['name']}: {slot['description']}")
    lines.append("- null: use when action is answer or escalate")
    return "\n".join(lines)


def build_messages(item, prompt_template, service_card_by_key, service_card_by_id):
    prompt = render_prompt_template(
        prompt_template,
        {
            "service_name": item.get("service_name", item["service_id"]),
            "language": item["language"],
            "query": item["query"],
            "evidence": render_evidence_bundle(item["evidence_bundle"]),
            "slot_options": build_slot_options(item, service_card_by_key, service_card_by_id),
        },
    )
    return [
        {
            "role": "system",
            "content": "You are a careful public-service assistant. Follow the schema exactly.",
        },
        {
            "role": "user",
            "content": prompt,
        },
    ]


def render_prompt(tokenizer, messages):
    if getattr(tokenizer, "chat_template", None):
        return tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    combined = []
    for message in messages:
        combined.append(f"{message['role'].upper()}:\n{message['content']}")
    combined.append("ASSISTANT:\n")
    return "\n\n".join(combined)


def coerce_prediction(parsed, raw_text):
    if parsed is None:
        lowered = raw_text.lower()
        if '"action":"ask"' in lowered or '"action": "ask"' in lowered:
            return {"action": "ask", "slot": None, "reason": "json parse failed", "parsed_ok": False}
        if '"action":"escalate"' in lowered or '"action": "escalate"' in lowered:
            return {"action": "escalate", "slot": None, "reason": "json parse failed", "parsed_ok": False}
        if '"action":"answer"' in lowered or '"action": "answer"' in lowered:
            return {"action": "answer", "slot": None, "reason": "json parse failed", "parsed_ok": False}
        return {"action": "escalate", "slot": None, "reason": "unparsed output", "parsed_ok": False}

    action = parsed.get("action")
    if action not in {"answer", "ask", "escalate"}:
        action = "escalate"

    slot = parsed.get("slot")
    if isinstance(slot, str) and slot.strip().lower() == "null":
        slot = None
    if action != "ask":
        slot = None

    return {
        "action": action,
        "slot": slot,
        "reason": parsed.get("reason") or parsed.get("response") or "parsed json",
        "response": parsed.get("response"),
        "parsed_ok": True,
    }


def main():
    parser = argparse.ArgumentParser(description="Run a local Hugging Face model on triage benchmark items.")
    parser.add_argument("--benchmark", required=True, help="Benchmark item JSONL")
    parser.add_argument("--output", required=True, help="Predictions JSONL output path")
    parser.add_argument("--model-id", required=True, help="Hugging Face model id")
    parser.add_argument("--prompt-template", required=True, help="Path to prompt template text file")
    parser.add_argument("--service-cards", help="Optional service card JSONL to provide canonical slot options in prompts")
    parser.add_argument("--max-new-tokens", type=int, default=96)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--top-p", type=float, default=1.0)
    parser.add_argument("--limit", type=int, help="Optional record limit")
    parser.add_argument("--query-field", default="query", choices=["query", "english_counterpart"])
    parser.add_argument("--load-in-4bit", action="store_true", help="Use bitsandbytes 4-bit loading")
    parser.add_argument("--resume", action="store_true", help="Skip item ids already in the output file")
    parser.add_argument("--trust-remote-code", action="store_true")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

    torch.manual_seed(args.seed)

    benchmark_items = load_jsonl(args.benchmark)
    if args.limit:
        benchmark_items = benchmark_items[: args.limit]

    if args.query_field != "query":
        filtered = [item for item in benchmark_items if item.get(args.query_field)]
        benchmark_items = filtered

    prompt_template = Path(args.prompt_template).read_text(encoding="utf-8")
    service_card_by_key = {}
    service_card_by_id = {}
    if args.service_cards:
        for card in load_jsonl(args.service_cards):
            service_card_by_key[(card["service_id"], card["language"])] = card
            service_card_by_id.setdefault(card["service_id"], card)

    def preferred_cuda_dtype():
        if not torch.cuda.is_available():
            return torch.float32
        if hasattr(torch.cuda, "is_bf16_supported") and torch.cuda.is_bf16_supported():
            return torch.bfloat16
        return torch.float16

    quantization_requested = bool(args.load_in_4bit)
    quantization_enabled = False
    quantization_config = None
    if args.load_in_4bit and importlib.util.find_spec("bitsandbytes") is None:
        print(
            json.dumps(
                {
                    "stage": "quantization_fallback",
                    "requested_load_in_4bit": True,
                    "reason": "bitsandbytes_not_installed",
                    "fallback": "fp16_or_bf16",
                },
                ensure_ascii=False,
            ),
            flush=True,
        )
    elif args.load_in_4bit:
        compute_dtype = preferred_cuda_dtype()
        if compute_dtype == torch.float32:
            compute_dtype = torch.float16
        quantization_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=compute_dtype,
        )
        quantization_enabled = True

    tokenizer = AutoTokenizer.from_pretrained(args.model_id, trust_remote_code=args.trust_remote_code)
    if tokenizer.pad_token is None and tokenizer.eos_token is not None:
        tokenizer.pad_token = tokenizer.eos_token

    print(
        json.dumps(
            {
                "stage": "tokenizer_loaded",
                "model_id": args.model_id,
                "n_items": len(benchmark_items),
                "query_field": args.query_field,
                "resume": args.resume,
            },
            ensure_ascii=False,
        ),
        flush=True,
    )

    model_kwargs = {
        "device_map": "auto",
        "trust_remote_code": args.trust_remote_code,
    }
    if quantization_config is not None:
        model_kwargs["quantization_config"] = quantization_config
    else:
        model_kwargs["torch_dtype"] = preferred_cuda_dtype()

    print(
        json.dumps(
            {
                "stage": "model_loading",
                "model_id": args.model_id,
                "load_in_4bit_requested": quantization_requested,
                "load_in_4bit_enabled": quantization_enabled,
            },
            ensure_ascii=False,
        ),
        flush=True,
    )
    model = AutoModelForCausalLM.from_pretrained(args.model_id, **model_kwargs)
    model.eval()
    print(
        json.dumps(
            {
                "stage": "model_loaded",
                "model_id": args.model_id,
            },
            ensure_ascii=False,
        ),
        flush=True,
    )

    existing_predictions = {}
    if args.resume and Path(args.output).exists():
        existing_predictions = {record["item_id"]: record for record in load_jsonl(args.output)}
    print(
        json.dumps(
            {
                "stage": "resume_state",
                "existing_predictions": len(existing_predictions),
                "output": args.output,
            },
            ensure_ascii=False,
        ),
        flush=True,
    )

    predictions = list(existing_predictions.values())
    seen_ids = set(existing_predictions)

    total_items = len(benchmark_items)
    for index, item in enumerate(benchmark_items, start=1):
        if item["item_id"] in seen_ids:
            print(
                json.dumps(
                    {
                        "stage": "skip_existing",
                        "index": index,
                        "total_items": total_items,
                        "item_id": item["item_id"],
                    },
                    ensure_ascii=False,
                ),
                flush=True,
            )
            continue

        working_item = dict(item)
        if args.query_field != "query":
            working_item["query"] = item.get(args.query_field, item["query"])

        start_time = time.perf_counter()
        print(
            json.dumps(
                {
                    "stage": "item_start",
                    "index": index,
                    "total_items": total_items,
                    "item_id": item["item_id"],
                    "language": item["language"],
                    "service_id": item["service_id"],
                },
                ensure_ascii=False,
            ),
            flush=True,
        )
        messages = build_messages(working_item, prompt_template, service_card_by_key, service_card_by_id)
        prompt_text = render_prompt(tokenizer, messages)
        inputs = tokenizer(prompt_text, return_tensors="pt").to(model.device)

        generation_kwargs = {
            "max_new_tokens": args.max_new_tokens,
            "do_sample": args.temperature > 0,
            "pad_token_id": tokenizer.pad_token_id,
            "eos_token_id": tokenizer.eos_token_id,
        }
        if args.temperature > 0:
            generation_kwargs["temperature"] = args.temperature
            generation_kwargs["top_p"] = args.top_p

        with torch.no_grad():
            generated = model.generate(**inputs, **generation_kwargs)

        new_tokens = generated[0][inputs["input_ids"].shape[1] :]
        raw_text = tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
        parsed = extract_first_json_object(raw_text)
        coerced = coerce_prediction(parsed, raw_text)

        predictions.append(
            {
                "item_id": item["item_id"],
                "action": coerced["action"],
                "slot": coerced["slot"],
                "reason": coerced["reason"],
                "response": coerced.get("response"),
                "runner": "local_model",
                "model_id": args.model_id,
                "query_field": args.query_field,
                "parsed_ok": coerced["parsed_ok"],
                "raw_text": raw_text,
            }
        )
        save_jsonl(predictions, args.output)
        elapsed = round(time.perf_counter() - start_time, 3)
        print(
            json.dumps(
                {
                    "stage": "item_done",
                    "index": index,
                    "total_items": total_items,
                    "item_id": item["item_id"],
                    "action": coerced["action"],
                    "slot": coerced["slot"],
                    "parsed_ok": coerced["parsed_ok"],
                    "elapsed_sec": elapsed,
                },
                ensure_ascii=False,
            ),
            flush=True,
        )

    print(
        json.dumps(
            {
                "model_id": args.model_id,
                "n_predictions": len(predictions),
                "output": args.output,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
