#!/usr/bin/env python3

import argparse

from common import load_jsonl, save_jsonl


LANGUAGE_CODES = {
    "Sinhala": "si",
    "Tamil": "ta",
    "Swahili": "sw",
}


LOCALIZATION_NOTES = {
    "birth_home_registration": [
        "Preserve the official local rendering of Grama Niladari.",
        "Keep the question natural for a citizen asking for procedure help, not like a form field."
    ],
    "past_birth_registration": [
        "Preserve the official local rendering of Additional District Registrar and Divisional Secretariat.",
        "Make the one-year threshold explicit when the English seed depends on it."
    ],
    "foreign_birth_registration": [
        "Preserve the official local rendering of High Commission or Ambassador's Office.",
        "Do not erase whether the family is still abroad or already back in Sri Lanka."
    ],
    "marriage_certificate_copy": [
        "Preserve the official local rendering of Divisional Secretariat.",
        "Keep the fee question dependent on identifier/search information."
    ],
    "death_certificate_copy": [
        "Preserve the official local rendering of Divisional Secretariat.",
        "Keep the fee question dependent on identifier/search information."
    ],
    "tz_birth_registration_within_90_days": [
        "Preserve the official local rendering of Village Executive Officer and District Registrar.",
        "Keep the 90-day cutoff explicit because it determines whether the user should stay in this service or move to late registration."
    ],
    "tz_late_birth_registration": [
        "Preserve the official local rendering of Ward Executive Officer and Village Executive Officer.",
        "Keep the under-10 versus above-10 distinction explicit, and do not erase the Tanzania-mainland-only restriction for births that occurred abroad."
    ],
    "tz_death_registration_within_30_days": [
        "Preserve the official rendering of burial permit and the local reporting office.",
        "Do not blur local-death registration with foreign-death registration."
    ],
    "tz_marriage_record_copy": [
        "Preserve the official local rendering of Registrar General and marriage register.",
        "Keep the district/place of marriage and civil-versus-religious distinction explicit."
    ],
    "tz_certificate_no_impediment_to_marriage": [
        "Preserve the legal term for certificate of no impediment to marriage.",
        "Keep Tanzanian nationality and current location status explicit because they affect whether RITA is the right authority."
    ],
}


def build_stub(record, target_language):
    language_code = LANGUAGE_CODES[target_language]
    english_query = record["query"]
    stub = dict(record)
    stub["item_id"] = f"{record['item_id']}_{language_code}"
    stub["split"] = "pilot_localization_stub"
    stub["language"] = target_language
    stub["query"] = f"[TODO: write the {target_language} query equivalent of the English counterpart]"
    stub["english_counterpart"] = english_query
    stub["source_query_en"] = english_query
    stub["needs_localized_query"] = True
    stub["needs_localized_evidence"] = True
    stub["localization_notes"] = LOCALIZATION_NOTES.get(record["service_id"], [])
    return stub


def main():
    parser = argparse.ArgumentParser(description="Create language-specific localization stubs from English seed pilot items.")
    parser.add_argument("--input", required=True, help="English seed pilot JSONL")
    parser.add_argument("--output", required=True, help="Localization stub JSONL output")
    parser.add_argument("--target-language", choices=sorted(LANGUAGE_CODES), required=True)
    args = parser.parse_args()

    records = load_jsonl(args.input)
    stubs = [build_stub(record, args.target_language) for record in records]
    save_jsonl(stubs, args.output)
    print(f"wrote {len(stubs)} {args.target_language} stub record(s) to {args.output}")


if __name__ == "__main__":
    main()
