#!/usr/bin/env python3

import json
import re
from pathlib import Path


def load_jsonl(path):
    path = Path(path)
    records = []
    with path.open("r", encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                records.append(json.loads(stripped))
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_no}: invalid JSON ({exc})") from exc
    return records


def save_jsonl(records, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def normalize_text(text):
    return re.sub(r"\s+", " ", str(text).lower()).strip()


def text_matches_any(text, patterns):
    if not text:
        return False
    return any(re.search(pattern, text, flags=re.IGNORECASE) for pattern in patterns or [])


def get_snippet_text(snippet):
    if isinstance(snippet, str):
        return snippet
    return snippet.get("text", "")


def render_evidence_bundle(snippets):
    lines = []
    for snippet in snippets:
        if isinstance(snippet, str):
            lines.append(f"- {snippet}")
            continue
        citation = snippet.get("citation")
        text = snippet.get("text", "")
        if citation:
            lines.append(f"- {text} [Citation: {citation}]")
        else:
            lines.append(f"- {text}")
    return "\n".join(lines)


def extract_first_json_object(text):
    if not text:
        return None

    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL)
    if fence_match:
        candidate = fence_match.group(1)
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            pass

    start = text.find("{")
    while start != -1:
        depth = 0
        for index in range(start, len(text)):
            char = text[index]
            if char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    candidate = text[start : index + 1]
                    try:
                        return json.loads(candidate)
                    except json.JSONDecodeError:
                        break
        start = text.find("{", start + 1)
    return None

