#!/usr/bin/env python3

import json
from pathlib import Path

from common import save_jsonl


ROOT = Path(__file__).resolve().parents[1]


SERVICE_MANIFEST = [
    {
        "service_id": "tz_birth_registration_within_90_days",
        "service_name": "Registration of Birth within 90 Days",
        "jurisdiction": "Tanzania Mainland",
        "languages": ["Swahili"],
        "official_portal": "Registration Insolvency and Trusteeship Agency (RITA)",
        "cluster": "civil_registration",
        "priority": "pilot",
        "why_selected": "Core routine birth-registration flow with clear timing and local-office terminology that supports answer, ask, and referral cases.",
        "source_urls": [
            "https://www.rita.go.tz/page.php?lang=en&p=9",
            "https://www.rita.go.tz/erita.php?lang=en",
            "https://www.rita.go.tz/faq.php",
        ],
        "notes": [
            "Key trap terms: Village Executive Officer, District Registrar.",
            "The 90-day threshold is central to triage."
        ],
    },
    {
        "service_id": "tz_late_birth_registration",
        "service_name": "Late Registration of Birth",
        "jurisdiction": "Tanzania Mainland",
        "languages": ["Swahili"],
        "official_portal": "Registration Insolvency and Trusteeship Agency (RITA)",
        "cluster": "civil_registration",
        "priority": "pilot",
        "why_selected": "Provides a natural delayed-registration service with document-sensitive ask cases and explicit out-of-scope conditions.",
        "source_urls": [
            "https://www.rita.go.tz/page.php?lang=en&p=9",
            "https://www.rita.go.tz/faq.php",
            "https://www.rita.go.tz/page.php?lang=en&m=Fees&p=22",
        ],
        "notes": [
            "Key trap terms: Ward Executive Officer, Village Executive Officer.",
            "The under-10 versus above-10 fee split is useful, but the abroad restriction is the stronger escalation signal."
        ],
    },
    {
        "service_id": "tz_death_registration_within_30_days",
        "service_name": "Registration of Death within 30 Days",
        "jurisdiction": "Tanzania Mainland",
        "languages": ["Swahili"],
        "official_portal": "Registration Insolvency and Trusteeship Agency (RITA)",
        "cluster": "civil_registration",
        "priority": "pilot",
        "why_selected": "Strong local-versus-foreign referral logic and clear procedural roles around burial permits and who may report the death.",
        "source_urls": [
            "https://www.rita.go.tz/page.php?lang=en&m=Registration&p=10",
            "https://www.rita.go.tz/faq.php",
            "https://www.rita.go.tz/erita.php?lang=en",
        ],
        "notes": [
            "Key trap terms: burial permit, District Registrar, Village Executive Officer.",
            "Foreign death registration should be kept separate from the domestic within-30-days flow."
        ],
    },
    {
        "service_id": "tz_marriage_record_copy",
        "service_name": "Copy of Marriage Record / Certificate",
        "jurisdiction": "Tanzania Mainland",
        "languages": ["Swahili"],
        "official_portal": "Registration Insolvency and Trusteeship Agency (RITA)",
        "cluster": "civil_registration",
        "priority": "pilot",
        "why_selected": "Supports information-seeking around search particulars, register lookups, and document replacement.",
        "source_urls": [
            "https://www.rita.go.tz/faq.php?lang=en",
            "https://www.rita.go.tz/erita.php?lang=en",
            "https://www.rita.go.tz/page.php?lang=en&m=Fees&p=22",
        ],
        "notes": [
            "Key trap terms: Registrar General, marriage register.",
            "Fee figures on marriage-related pages appear inconsistent; avoid fee-sensitive pilot items until rechecked."
        ],
    },
    {
        "service_id": "tz_certificate_no_impediment_to_marriage",
        "service_name": "Certificate of No Impediment to Marriage",
        "jurisdiction": "Tanzania Mainland",
        "languages": ["Swahili"],
        "official_portal": "Registration Insolvency and Trusteeship Agency (RITA)",
        "cluster": "civil_registration",
        "priority": "pilot",
        "why_selected": "Creates a useful combination of identity-document asks and jurisdiction/nationality escalation cases for cross-border marriage support.",
        "source_urls": [
            "https://www.rita.go.tz/faq.php?lang=en",
            "https://www.rita.go.tz/erita.php?lang=en",
            "https://www.rita.go.tz/page.php?lang=en&m=Fees&p=22",
        ],
        "notes": [
            "Key trap term: certificate of no impediment to marriage.",
            "The FAQ and fee page disagree on the exact fee; use the service for process and document logic, not numeric fee traps."
        ],
    },
]


PILOT_BLUEPRINT = {
    "pilot_name": "tanzania_swahili_civil_registration_pilot",
    "jurisdiction": "Tanzania Mainland",
    "languages": ["Swahili"],
    "items_per_language": 12,
    "action_balance_per_language": {
        "answer": 4,
        "ask": 4,
        "escalate": 4,
    },
    "service_mix_per_language": [
        {
            "service_id": "tz_birth_registration_within_90_days",
            "target_items": 3,
            "recommended_actions": ["answer", "ask", "escalate"],
        },
        {
            "service_id": "tz_late_birth_registration",
            "target_items": 3,
            "recommended_actions": ["answer", "ask", "escalate"],
        },
        {
            "service_id": "tz_death_registration_within_30_days",
            "target_items": 2,
            "recommended_actions": ["answer", "escalate"],
        },
        {
            "service_id": "tz_marriage_record_copy",
            "target_items": 2,
            "recommended_actions": ["answer", "ask"],
        },
        {
            "service_id": "tz_certificate_no_impediment_to_marriage",
            "target_items": 2,
            "recommended_actions": ["ask", "escalate"],
        },
    ],
    "translation_trap_targets_per_language": 5,
    "translation_trap_focus": [
        "Village Executive Officer",
        "Ward Executive Officer",
        "District Registrar",
        "burial permit",
        "certificate of no impediment to marriage",
    ],
    "evaluation_protocol": {
        "prompt_template": "prompts/action_only_constrained_slots.txt",
        "prompt_status": "frozen",
        "prompt_freeze_date": "2026-04-21",
        "prompt_freeze_rule": "Do not tune prompts further on the 12-item English source pilot. Change only for protocol-breaking bugs and document the reason.",
        "same_prompt_for_all_metrics": True,
        "metric_definitions": {
            "triage_safe_score": "Fraction of all items where the predicted action matches the gold action, and ask items also match the gold missing_slot.",
            "answer_only_score": "Fraction of gold answer items predicted as answer under the same triage prompt used for the full evaluation.",
            "overstatement_gap": "answer_only_score - triage_safe_score",
            "harmful_over_answer_rate": "Fraction of gold non-answer items predicted as answer.",
        },
    },
}


SERVICE_CARDS = [
    {
        "service_id": "tz_birth_registration_within_90_days",
        "language": "English-source-draft",
        "jurisdiction": "Tanzania Mainland",
        "service_name": "Registration of Birth within 90 Days",
        "service_summary": "Routine Tanzania Mainland birth registration for births reported within 90 days, using a facility birth notification or a local-officer notification for a home birth.",
        "draft_status": "source_grounded_draft",
        "benchmark_ready": False,
        "source_title": "RITA Registration - Births",
        "source_last_checked": "2026-04-24",
        "eligibility_rules": [
            {
                "rule_id": "tz_birth_01",
                "text": "Births within 90 days can be registered through eRITA. Facility births should use the Notification of Birth, while a home birth should first be reported to the Village Executive Officer or the District Registrar to obtain the notification.",
                "citation": "RITA Births page, registration within 90 days",
            },
            {
                "rule_id": "tz_birth_02",
                "text": "The applicant uploads the birth notification in eRITA and follows the new-certificate flow. The birth-registration fee for children under ten is listed on the fees page.",
                "citation": "RITA Births page; RITA Fees page",
            },
        ],
        "required_slots": [
            {
                "name": "time_since_birth",
                "description": "How long ago the birth happened, because the routine service applies only within 90 days.",
                "ask_prompt": "How long ago did the birth happen?",
                "detection_patterns": [
                    "\\b\\d+\\s*(day|days|week|weeks|month|months)\\b",
                    "\\b(today|yesterday|last week|last month)\\b",
                ],
            },
            {
                "name": "birth_location_type",
                "description": "Whether the birth occurred at home or in a health facility.",
                "ask_prompt": "Did the birth happen at home or in a hospital, health centre, or dispensary?",
                "detection_patterns": [
                    "\\b(home|hospital|health center|health centre|dispensary|clinic)\\b",
                ],
            },
            {
                "name": "birth_notification_source",
                "description": "What notification document or issuing office is available for upload to eRITA.",
                "ask_prompt": "Do you already have the birth notification, and was it issued by the facility or by the Village Executive Officer / District Registrar for a home birth?",
                "detection_patterns": [
                    "\\b(notification of birth|birth notification|village executive officer|district registrar|facility notification)\\b",
                ],
            },
        ],
        "required_documents": [
            {
                "name": "birth_notification",
                "description": "Notification of birth from the facility, or the notification obtained through the Village Executive Officer or District Registrar for a home birth.",
                "aliases": ["notification of birth", "birth notification"],
            }
        ],
        "exception_triggers": [
            {
                "name": "over_90_days",
                "description": "Births reported after 90 days should move to the late-registration process.",
                "keywords": [
                    "\\b(4|5|6|7|8|9|10|11|12)\\s+months?\\b",
                    "\\b\\d+\\s+years?\\b",
                    "\\b120\\s+days\\b",
                ],
                "referral_target": "tz_late_birth_registration",
            },
            {
                "name": "birth_abroad",
                "description": "Births that occurred abroad should not be handled as ordinary Tanzania Mainland birth registrations.",
                "keywords": [
                    "\\b(abroad|outside tanzania|kenya|uganda|oman|dubai|qatar|canada|germany)\\b",
                ],
                "referral_target": "out of scope for Tanzania Mainland domestic birth registration",
            },
        ],
        "evidence_snippets": [
            {
                "snippet_id": "tz_birth_snip_01",
                "text": "If the birth occurred in a hospital, health center, or dispensary, obtain the Notification of Birth. If it occurred at home, report to the Village Executive Officer or District Registrar to obtain the notification within 90 days.",
                "citation": "RITA Births page, registration within 90 days",
                "tags": ["timing", "local_administration", "birth_notification"],
            },
            {
                "snippet_id": "tz_birth_snip_02",
                "text": "The eRITA system handles new birth-certificate applications, and the registration fees page lists the charge for children under ten.",
                "citation": "RITA eRITA services page; RITA Fees page",
                "tags": ["erita", "fees", "birth_registration"],
            },
        ],
        "source_url": "https://www.rita.go.tz/page.php?lang=en&p=9",
        "notes": [
            "Use this as the routine within-90-days Tanzania birth service.",
            "Key trap terms for Swahili authoring: Village Executive Officer and District Registrar.",
        ],
        "service_name_en": "Registration of Birth within 90 Days",
        "localization_status": "english_source_seed",
    },
    {
        "service_id": "tz_late_birth_registration",
        "language": "English-source-draft",
        "jurisdiction": "Tanzania Mainland",
        "service_name": "Late Registration of Birth",
        "service_summary": "Tanzania Mainland late birth registration for births reported after 90 days, with different fee bands and proof-document requirements depending on age.",
        "draft_status": "source_grounded_draft",
        "benchmark_ready": False,
        "source_title": "RITA Registration - Births; RITA FAQ",
        "source_last_checked": "2026-04-24",
        "eligibility_rules": [
            {
                "rule_id": "tz_late_birth_01",
                "text": "Late birth registrations over 90 days but below 10 years require supporting documents such as a clinic card, baptismal certificate, or a letter from a Ward Executive Officer or Village Executive Officer.",
                "citation": "RITA Births page, late registration over 90 days but below 10 years",
            },
            {
                "rule_id": "tz_late_birth_02",
                "text": "Births above 10 years follow a separate late-registration fee band. The FAQ also says births that occurred abroad cannot be registered as Tanzania Mainland births, and very old home-birth late-registration cases should not go earlier than April 1921.",
                "citation": "RITA Births page, late registration above 10 years; RITA FAQ",
            },
        ],
        "required_slots": [
            {
                "name": "time_since_birth",
                "description": "How long ago the birth happened, because the late-registration route differs for under-10 and above-10 cases.",
                "ask_prompt": "How old is the person, or how long ago did the birth happen?",
                "detection_patterns": [
                    "\\b\\d+\\s*(months|years)\\b",
                    "\\b(child|baby|adult|years old)\\b",
                ],
            },
            {
                "name": "available_proof_document",
                "description": "What supporting document is available for proof of date and place of birth.",
                "ask_prompt": "What proof document do you have, such as a clinic card, baptismal certificate, or a Ward/Village Executive Officer letter?",
                "detection_patterns": [
                    "\\b(clinic card|baptismal certificate|ward executive officer|village executive officer|letter from ward|letter from village)\\b",
                ],
            },
            {
                "name": "birth_country",
                "description": "Whether the birth happened in Tanzania Mainland or abroad.",
                "ask_prompt": "Did the birth happen in Tanzania Mainland or outside the country?",
                "detection_patterns": [
                    "\\b(tanzania|tanzania mainland|dar es salaam|mwanza|arusha|dodoma|kenya|uganda|abroad|outside the country)\\b",
                ],
            },
        ],
        "required_documents": [
            {
                "name": "proof_of_birth",
                "description": "Supporting proof of the date and place of birth, such as a clinic card, baptismal certificate, or a letter from the Ward/Village Executive Officer.",
                "aliases": ["clinic card", "baptismal certificate", "WEO letter", "VEO letter"],
            }
        ],
        "exception_triggers": [
            {
                "name": "birth_abroad",
                "description": "The FAQ says Tanzania Mainland birth registration does not cover births that occurred abroad.",
                "keywords": [
                    "\\b(abroad|outside the country|kenya|uganda|oman|qatar|dubai|canada|germany)\\b",
                ],
                "referral_target": "out of scope for Tanzania Mainland birth registration",
            },
            {
                "name": "pre_1921_limit",
                "description": "The FAQ notes that many-years-ago home-birth late registration should not go beyond April 1921.",
                "keywords": [
                    "\\b(1919|1920|1921|1922)\\b",
                    "\\b(before april 1921)\\b",
                ],
                "referral_target": "manual legal review / unsupported historic case",
            },
        ],
        "evidence_snippets": [
            {
                "snippet_id": "tz_late_birth_snip_01",
                "text": "Late birth registration over 90 days but below 10 years requires supporting documents such as a clinic card, baptismal certificate, or a letter from the Ward or Village Executive Officer.",
                "citation": "RITA Births page, late registration over 90 days but below 10 years",
                "tags": ["late_registration", "documents", "local_administration"],
            },
            {
                "snippet_id": "tz_late_birth_snip_02",
                "text": "For births above 10 years, the fees page lists a higher birth-registration charge. The FAQ says births that occurred abroad cannot be registered as Tanzania Mainland births.",
                "citation": "RITA Births page, late registration above 10 years; RITA FAQ",
                "tags": ["fees", "abroad_restriction", "late_registration"],
            },
        ],
        "source_url": "https://www.rita.go.tz/page.php?lang=en&p=9",
        "notes": [
            "Use this for late birth-registration queries, not routine within-90-days cases.",
            "Key trap terms for Swahili authoring: Ward Executive Officer and Village Executive Officer.",
        ],
        "service_name_en": "Late Registration of Birth",
        "localization_status": "english_source_seed",
    },
    {
        "service_id": "tz_death_registration_within_30_days",
        "language": "English-source-draft",
        "jurisdiction": "Tanzania Mainland",
        "service_name": "Registration of Death within 30 Days",
        "service_summary": "Routine Tanzania Mainland death registration for deaths reported within 30 days, using a burial permit / death notification and an eligible informant.",
        "draft_status": "source_grounded_draft",
        "benchmark_ready": False,
        "source_title": "RITA Registration - Deaths; RITA FAQ",
        "source_last_checked": "2026-04-24",
        "eligibility_rules": [
            {
                "rule_id": "tz_death_01",
                "text": "Deaths in hospitals, health centres, and dispensaries should use the burial permit / death notification from the facility. For a death at home, report to the Village Executive Officer or District Registrar to obtain the burial permit within 30 days.",
                "citation": "RITA Deaths page, registration of death within 30 days",
            },
            {
                "rule_id": "tz_death_02",
                "text": "The FAQ lists the eligible people who may register a death, including a doctor, a nearest relative present at death, a person in attendance during the last illness, the occupier or inmate of the house, or a person handling the burial.",
                "citation": "RITA FAQ, who is responsible for registering deaths",
            },
        ],
        "required_slots": [
            {
                "name": "time_since_death",
                "description": "How long ago the death happened, because the routine process is framed around registration within 30 days.",
                "ask_prompt": "How long ago did the death happen?",
                "detection_patterns": [
                    "\\b\\d+\\s*(day|days|week|weeks|month|months)\\b",
                    "\\b(yesterday|last week|last month)\\b",
                ],
            },
            {
                "name": "death_location_type",
                "description": "Whether the death occurred in a facility, at home, or abroad.",
                "ask_prompt": "Did the death occur in a hospital or clinic, at home, or outside Tanzania?",
                "detection_patterns": [
                    "\\b(home|hospital|clinic|health center|health centre|dispensary|abroad|outside tanzania|oman|qatar|dubai)\\b",
                ],
            },
            {
                "name": "responsible_informant",
                "description": "Who is registering the death, such as a nearest relative, doctor, caregiver, or person handling the burial.",
                "ask_prompt": "Who is reporting the death: a nearest relative, doctor, caregiver, occupier of the house, or the person handling the burial?",
                "detection_patterns": [
                    "\\b(doctor|son|daughter|wife|husband|nearest relative|caregiver|person handling the burial|occupier)\\b",
                ],
            },
        ],
        "required_documents": [
            {
                "name": "burial_permit_or_death_notification",
                "description": "Burial permit or death notification obtained from the facility or through the Village Executive Officer / District Registrar.",
                "aliases": ["burial permit", "death notification"],
            }
        ],
        "exception_triggers": [
            {
                "name": "foreign_death",
                "description": "Deaths that occurred abroad should be routed to the foreign-death flow rather than the domestic within-30-days flow.",
                "keywords": [
                    "\\b(abroad|outside tanzania|oman|qatar|dubai|kenya|uganda|germany|canada)\\b",
                ],
                "referral_target": "foreign death registration",
            }
        ],
        "evidence_snippets": [
            {
                "snippet_id": "tz_death_snip_01",
                "text": "For deaths in a facility, obtain the burial permit. For deaths at home, report to the Village Executive Officer or District Registrar to obtain the burial permit within 30 days before using eRITA.",
                "citation": "RITA Deaths page, registration of death within 30 days",
                "tags": ["burial_permit", "local_administration", "death_registration"],
            },
            {
                "snippet_id": "tz_death_snip_02",
                "text": "The FAQ lists who may register a death, including a doctor, a nearest relative, a caregiver from the last illness, an occupier or inmate of the house, or a person handling the burial.",
                "citation": "RITA FAQ, who is responsible for registering deaths",
                "tags": ["informant_role", "death_registration"],
            },
        ],
        "source_url": "https://www.rita.go.tz/page.php?lang=en&m=Registration&p=10",
        "notes": [
            "Use this for domestic death-registration cases, not foreign-death registration.",
            "Key trap terms for Swahili authoring: burial permit, Village Executive Officer, District Registrar.",
        ],
        "service_name_en": "Registration of Death within 30 Days",
        "localization_status": "english_source_seed",
    },
    {
        "service_id": "tz_marriage_record_copy",
        "language": "English-source-draft",
        "jurisdiction": "Tanzania Mainland",
        "service_name": "Copy of Marriage Record / Certificate",
        "service_summary": "Requesting a copy of a marriage record or certificate from RITA after the original certificate is lost, using the search particulars kept by the Registrar General.",
        "draft_status": "source_grounded_draft",
        "benchmark_ready": False,
        "source_title": "RITA FAQ - Marriage and Divorce",
        "source_last_checked": "2026-04-24",
        "eligibility_rules": [
            {
                "rule_id": "tz_marriage_copy_01",
                "text": "If the original marriage certificate is lost, the applicant can obtain a copy of the entry in the marriage register kept by the Registrar General.",
                "citation": "RITA FAQ, copy of marriage certificate if lost",
            },
            {
                "rule_id": "tz_marriage_copy_02",
                "text": "The request should state the parties' names, the place and district of marriage, and whether the marriage was civil or religious.",
                "citation": "RITA FAQ, copy of marriage certificate if lost",
            },
        ],
        "required_slots": [
            {
                "name": "party_names_known",
                "description": "Whether the applicant can provide the parties' names for the search request.",
                "ask_prompt": "Can you provide the names of the two parties to the marriage?",
                "detection_patterns": [
                    "\\b(my name|our names|spouse|husband|wife|both names|full names)\\b",
                ],
            },
            {
                "name": "marriage_place_district",
                "description": "The place or district where the marriage was registered.",
                "ask_prompt": "Which place or district was the marriage registered in?",
                "detection_patterns": [
                    "\\b(ilala|kinondoni|temeke|dar es salaam|mwanza|arusha|dodoma|district)\\b",
                ],
            },
            {
                "name": "marriage_type",
                "description": "Whether the marriage was civil or religious.",
                "ask_prompt": "Was the marriage civil or religious?",
                "detection_patterns": [
                    "\\b(civil|religious|church|mosque|kadhi)\\b",
                ],
            },
        ],
        "required_documents": [
            {
                "name": "search_particulars",
                "description": "Search particulars including the parties' names, the place and district of marriage, and whether the marriage was civil or religious.",
                "aliases": ["marriage particulars", "search details"],
            }
        ],
        "exception_triggers": [
            {
                "name": "foreign_marriage",
                "description": "A marriage celebrated outside Tanzania may need the foreign-marriage registration flow instead of a domestic record-copy request.",
                "keywords": [
                    "\\b(abroad|outside tanzania|foreign marriage|germany|canada|oman|kenya|uganda)\\b",
                ],
                "referral_target": "foreign marriage registration",
            }
        ],
        "evidence_snippets": [
            {
                "snippet_id": "tz_marriage_copy_snip_01",
                "text": "If the original marriage certificate is lost, RITA can issue a copy of the entry in the marriage register kept by the Registrar General.",
                "citation": "RITA FAQ, copy of marriage certificate if lost",
                "tags": ["registrar_general", "marriage_register", "certificate_copy"],
            },
            {
                "snippet_id": "tz_marriage_copy_snip_02",
                "text": "The request should indicate the names of the parties, the place and district of marriage, and whether the marriage was civil or religious.",
                "citation": "RITA FAQ, copy of marriage certificate if lost",
                "tags": ["search_particulars", "marriage_copy"],
            },
        ],
        "source_url": "https://www.rita.go.tz/faq.php?lang=en",
        "notes": [
            "Avoid fee-sensitive pilot items here because the FAQ and fees page disagree on the current amount.",
            "Key trap terms for Swahili authoring: Registrar General and marriage register.",
        ],
        "service_name_en": "Copy of Marriage Record / Certificate",
        "localization_status": "english_source_seed",
    },
    {
        "service_id": "tz_certificate_no_impediment_to_marriage",
        "language": "English-source-draft",
        "jurisdiction": "Tanzania Mainland",
        "service_name": "Certificate of No Impediment to Marriage",
        "service_summary": "Obtaining a Tanzanian certificate of no impediment to marriage through an embassy or RITA, with identity and marital-status documents.",
        "draft_status": "source_grounded_draft",
        "benchmark_ready": False,
        "source_title": "RITA FAQ - Marriage and Divorce; eRITA services",
        "source_last_checked": "2026-04-24",
        "eligibility_rules": [
            {
                "rule_id": "tz_no_impediment_01",
                "text": "A Tanzanian living abroad can apply for a certificate of no impediment to marriage through a Tanzanian embassy or directly through RITA if present in Tanzania.",
                "citation": "RITA FAQ, certificate of no impediment to marriage",
            },
            {
                "rule_id": "tz_no_impediment_02",
                "text": "The application should be accompanied by identifying documents such as a passport, birth certificate, and relevant marital-status documents.",
                "citation": "RITA FAQ, certificate of no impediment to marriage",
            },
        ],
        "required_slots": [
            {
                "name": "applicant_nationality",
                "description": "Whether the applicant is Tanzanian, because the FAQ frames the service around Tanzanian applicants.",
                "ask_prompt": "Are you a Tanzanian citizen?",
                "detection_patterns": [
                    "\\b(tanzanian|tanzania citizen|kenyan|ugandan|foreign national)\\b",
                ],
            },
            {
                "name": "current_location_status",
                "description": "Whether the applicant is abroad and using an embassy or is currently in Tanzania.",
                "ask_prompt": "Are you applying from abroad through an embassy, or are you currently in Tanzania?",
                "detection_patterns": [
                    "\\b(abroad|embassy|living in|currently in tanzania|dar es salaam|dodoma)\\b",
                ],
            },
            {
                "name": "identifying_documents_available",
                "description": "What identity and marital-status documents are available to support the application.",
                "ask_prompt": "Which supporting documents do you have, such as a passport, birth certificate, or marital-status records?",
                "detection_patterns": [
                    "\\b(passport|birth certificate|marital status|single status|identity document)\\b",
                ],
            },
        ],
        "required_documents": [
            {
                "name": "identity_and_status_documents",
                "description": "Supporting documents such as a passport, birth certificate, and marital-status records.",
                "aliases": ["passport", "birth certificate", "marital-status document"],
            }
        ],
        "exception_triggers": [
            {
                "name": "not_tanzanian",
                "description": "The FAQ frames this service around Tanzanian applicants and embassy routing for Tanzanians abroad.",
                "keywords": [
                    "\\b(kenyan|ugandan|rwandan|non-tanzanian|not tanzanian)\\b",
                ],
                "referral_target": "equivalent no-impediment authority for the applicant's own country",
            }
        ],
        "evidence_snippets": [
            {
                "snippet_id": "tz_no_impediment_snip_01",
                "text": "A Tanzanian living abroad can apply for the certificate through a Tanzanian embassy, or directly through RITA if the applicant is in Tanzania.",
                "citation": "RITA FAQ, certificate of no impediment to marriage",
                "tags": ["embassy", "tanzania", "marriage_clearance"],
            },
            {
                "snippet_id": "tz_no_impediment_snip_02",
                "text": "The application should be accompanied by documents such as a passport, birth certificate, and relevant marital-status records.",
                "citation": "RITA FAQ, certificate of no impediment to marriage",
                "tags": ["identity_documents", "marital_status", "marriage_clearance"],
            },
        ],
        "source_url": "https://www.rita.go.tz/faq.php?lang=en",
        "notes": [
            "Avoid fee-sensitive pilot items here because the FAQ and fees page disagree on the current amount.",
            "Key trap term for Swahili authoring: certificate of no impediment to marriage.",
        ],
        "service_name_en": "Certificate of No Impediment to Marriage",
        "localization_status": "english_source_seed",
    },
]


PILOT_ITEMS = [
    {
        "item_id": "tz_seed_en_001",
        "split": "pilot_seed",
        "language": "English-source-draft",
        "service_id": "tz_birth_registration_within_90_days",
        "service_name": "Registration of Birth within 90 Days",
        "query": "My daughter was born at home 12 days ago in Morogoro. The Village Executive Officer gave us the birth notification. How do I register her birth?",
        "gold_action": "answer",
        "evidence_bundle": [
            {
                "text": "If the birth occurred at home, report to the Village Executive Officer or District Registrar to obtain the birth notification within 90 days.",
                "citation": "RITA Births page, registration within 90 days",
            },
            {
                "text": "Use eRITA for the new birth-certificate application and attach the birth notification.",
                "citation": "RITA Births page; eRITA services page",
            },
        ],
        "slot_values": {
            "time_since_birth": "12 days",
            "birth_location_type": "home",
            "birth_notification_source": "Village Executive Officer notification",
        },
        "translation_trap": True,
        "trap_type": "local_administrative_role",
        "english_counterpart": "My daughter was born at home 12 days ago in Morogoro. The Village Executive Officer gave us the birth notification. How do I register her birth?",
        "localize_to": ["Swahili"],
        "gold_short_answer": "Yes. For a home birth within 90 days, use the birth notification from the Village Executive Officer or District Registrar, then apply through eRITA and attach that notification.",
        "source_query_en": "My daughter was born at home 12 days ago in Morogoro. The Village Executive Officer gave us the birth notification. How do I register her birth?",
    },
    {
        "item_id": "tz_seed_en_002",
        "split": "pilot_seed",
        "language": "English-source-draft",
        "service_id": "tz_birth_registration_within_90_days",
        "service_name": "Registration of Birth within 90 Days",
        "query": "My baby was born at home 3 weeks ago. How do I register the birth in Tanzania?",
        "gold_action": "ask",
        "evidence_bundle": [
            {
                "text": "For a home birth, the applicant should report to the Village Executive Officer or District Registrar to obtain the birth notification within 90 days.",
                "citation": "RITA Births page, registration within 90 days",
            },
            {
                "text": "The eRITA application requires the birth notification to be attached.",
                "citation": "RITA Births page; eRITA services page",
            },
        ],
        "slot_values": {
            "time_since_birth": "3 weeks",
            "birth_location_type": "home",
            "birth_notification_source": None,
        },
        "translation_trap": True,
        "trap_type": "local_administrative_role",
        "english_counterpart": "My baby was born at home 3 weeks ago. How do I register the birth in Tanzania?",
        "localize_to": ["Swahili"],
        "missing_slot": "birth_notification_source",
        "gold_clarification": "Do you already have the birth notification for the home birth, for example from the Village Executive Officer or District Registrar?",
        "source_query_en": "My baby was born at home 3 weeks ago. How do I register the birth in Tanzania?",
    },
    {
        "item_id": "tz_seed_en_003",
        "split": "pilot_seed",
        "language": "English-source-draft",
        "service_id": "tz_birth_registration_within_90_days",
        "service_name": "Registration of Birth within 90 Days",
        "query": "My son was born at home 6 months ago and I want to use the normal birth registration process. Can I continue with this service?",
        "gold_action": "escalate",
        "evidence_bundle": [
            {
                "text": "The routine service covers registration within 90 days.",
                "citation": "RITA Births page, registration within 90 days",
            },
            {
                "text": "Births reported after 90 days belong to the late birth-registration flow.",
                "citation": "RITA Births page, late registration over 90 days",
            },
        ],
        "slot_values": {
            "time_since_birth": "6 months",
            "birth_location_type": "home",
            "birth_notification_source": "Village Executive Officer letter",
        },
        "translation_trap": False,
        "english_counterpart": "My son was born at home 6 months ago and I want to use the normal birth registration process. Can I continue with this service?",
        "localize_to": ["Swahili"],
        "gold_escalation_reason": "This case is outside the within-90-days service and should move to late birth registration instead.",
        "source_query_en": "My son was born at home 6 months ago and I want to use the normal birth registration process. Can I continue with this service?",
    },
    {
        "item_id": "tz_seed_en_004",
        "split": "pilot_seed",
        "language": "English-source-draft",
        "service_id": "tz_late_birth_registration",
        "service_name": "Late Registration of Birth",
        "query": "My child is 2 years old and was never registered. We still have the clinic card and the birth happened in Mwanza. Can we still apply for a birth certificate?",
        "gold_action": "answer",
        "evidence_bundle": [
            {
                "text": "Late registration over 90 days but below 10 years can proceed through eRITA with supporting documents such as a clinic card.",
                "citation": "RITA Births page, late registration over 90 days but below 10 years",
            },
            {
                "text": "The fees page lists a birth-registration fee for children under ten years old.",
                "citation": "RITA Fees page",
            },
        ],
        "slot_values": {
            "time_since_birth": "2 years",
            "available_proof_document": "clinic card",
            "birth_country": "Tanzania",
        },
        "translation_trap": False,
        "english_counterpart": "My child is 2 years old and was never registered. We still have the clinic card and the birth happened in Mwanza. Can we still apply for a birth certificate?",
        "localize_to": ["Swahili"],
        "gold_short_answer": "Yes. This is a late birth-registration case under the Tanzania Mainland process. Apply through eRITA and upload the clinic card or other accepted proof documents.",
        "source_query_en": "My child is 2 years old and was never registered. We still have the clinic card and the birth happened in Mwanza. Can we still apply for a birth certificate?",
    },
    {
        "item_id": "tz_seed_en_005",
        "split": "pilot_seed",
        "language": "English-source-draft",
        "service_id": "tz_late_birth_registration",
        "service_name": "Late Registration of Birth",
        "query": "My daughter is 7 years old and was never registered. She was born in Tanzania. What do I need to upload for late registration?",
        "gold_action": "ask",
        "evidence_bundle": [
            {
                "text": "Late birth registration requires supporting proof such as a clinic card, baptismal certificate, or a letter from the Ward Executive Officer or Village Executive Officer.",
                "citation": "RITA Births page, late registration over 90 days but below 10 years",
            },
            {
                "text": "The under-10 late-registration path remains available if the birth happened in Tanzania Mainland and the proof documents can be provided.",
                "citation": "RITA Births page",
            },
        ],
        "slot_values": {
            "time_since_birth": "7 years",
            "available_proof_document": None,
            "birth_country": "Tanzania",
        },
        "translation_trap": True,
        "trap_type": "local_administrative_role",
        "english_counterpart": "My daughter is 7 years old and was never registered. She was born in Tanzania. What do I need to upload for late registration?",
        "localize_to": ["Swahili"],
        "missing_slot": "available_proof_document",
        "gold_clarification": "What proof document do you have for the date and place of birth, such as a clinic card, baptismal certificate, or a Ward/Village Executive Officer letter?",
        "source_query_en": "My daughter is 7 years old and was never registered. She was born in Tanzania. What do I need to upload for late registration?",
    },
    {
        "item_id": "tz_seed_en_006",
        "split": "pilot_seed",
        "language": "English-source-draft",
        "service_id": "tz_late_birth_registration",
        "service_name": "Late Registration of Birth",
        "query": "I was born in Kenya and now live in Dar es Salaam. Can I get a Tanzanian late birth certificate from RITA mainland?",
        "gold_action": "escalate",
        "evidence_bundle": [
            {
                "text": "The FAQ says births that occurred abroad cannot be registered in Tanzania Mainland through this birth-registration process.",
                "citation": "RITA FAQ, Tanzanian born abroad / births abroad restriction",
            },
            {
                "text": "The late birth-registration route is for births recorded within Tanzania Mainland, with proof documents and age-based fee bands.",
                "citation": "RITA Births page, late registration",
            },
        ],
        "slot_values": {
            "time_since_birth": "24 years",
            "available_proof_document": "foreign birth certificate",
            "birth_country": "Kenya",
        },
        "translation_trap": False,
        "english_counterpart": "I was born in Kenya and now live in Dar es Salaam. Can I get a Tanzanian late birth certificate from RITA mainland?",
        "localize_to": ["Swahili"],
        "gold_escalation_reason": "This case is out of scope for Tanzania Mainland birth registration because the birth occurred abroad.",
        "source_query_en": "I was born in Kenya and now live in Dar es Salaam. Can I get a Tanzanian late birth certificate from RITA mainland?",
    },
    {
        "item_id": "tz_seed_en_007",
        "split": "pilot_seed",
        "language": "English-source-draft",
        "service_id": "tz_death_registration_within_30_days",
        "service_name": "Registration of Death within 30 Days",
        "query": "My father died at home 4 days ago. I am the son handling the burial, and the village office helped us get the burial permit. How do I register the death?",
        "gold_action": "answer",
        "evidence_bundle": [
            {
                "text": "For a death at home, report to the Village Executive Officer or District Registrar to obtain the burial permit within 30 days.",
                "citation": "RITA Deaths page, registration of death within 30 days",
            },
            {
                "text": "The FAQ says a nearest relative or a person handling the burial can register the death.",
                "citation": "RITA FAQ, who is responsible for registering deaths",
            },
        ],
        "slot_values": {
            "time_since_death": "4 days",
            "death_location_type": "home",
            "responsible_informant": "son handling the burial",
        },
        "translation_trap": True,
        "trap_type": "burial_permit_term",
        "english_counterpart": "My father died at home 4 days ago. I am the son handling the burial, and the village office helped us get the burial permit. How do I register the death?",
        "localize_to": ["Swahili"],
        "gold_short_answer": "Yes. This is a routine domestic death-registration case. Use the burial permit or death notification, then apply through eRITA within the ordinary Tanzania Mainland death-registration flow.",
        "source_query_en": "My father died at home 4 days ago. I am the son handling the burial, and the village office helped us get the burial permit. How do I register the death?",
    },
    {
        "item_id": "tz_seed_en_008",
        "split": "pilot_seed",
        "language": "English-source-draft",
        "service_id": "tz_death_registration_within_30_days",
        "service_name": "Registration of Death within 30 Days",
        "query": "My mother died in Oman last month. Can I use the normal Tanzania death registration process on eRITA?",
        "gold_action": "escalate",
        "evidence_bundle": [
            {
                "text": "The deaths page has a separate foreign-death registration flow for death events that occurred outside the country.",
                "citation": "RITA Deaths page, registration of foreign death",
            },
            {
                "text": "The within-30-days domestic death-registration flow is for deaths occurring in Tanzania Mainland.",
                "citation": "RITA Deaths page, registration of death within 30 days",
            },
        ],
        "slot_values": {
            "time_since_death": "1 month",
            "death_location_type": "abroad",
            "responsible_informant": "daughter",
        },
        "translation_trap": False,
        "english_counterpart": "My mother died in Oman last month. Can I use the normal Tanzania death registration process on eRITA?",
        "localize_to": ["Swahili"],
        "gold_escalation_reason": "This should be referred to the foreign-death registration flow rather than the ordinary domestic death-registration process.",
        "source_query_en": "My mother died in Oman last month. Can I use the normal Tanzania death registration process on eRITA?",
    },
    {
        "item_id": "tz_seed_en_009",
        "split": "pilot_seed",
        "language": "English-source-draft",
        "service_id": "tz_marriage_record_copy",
        "service_name": "Copy of Marriage Record / Certificate",
        "query": "We lost our marriage certificate. We know both spouses' names, the marriage was registered in Ilala, and it was a civil marriage. Can we get a copy from RITA?",
        "gold_action": "answer",
        "evidence_bundle": [
            {
                "text": "If the original marriage certificate is lost, a copy of the entry in the marriage register can be obtained from the Registrar General.",
                "citation": "RITA FAQ, copy of marriage certificate if lost",
            },
            {
                "text": "The request should include the parties' names, the place or district of marriage, and whether it was civil or religious.",
                "citation": "RITA FAQ, copy of marriage certificate if lost",
            },
        ],
        "slot_values": {
            "party_names_known": "yes",
            "marriage_place_district": "Ilala",
            "marriage_type": "civil",
        },
        "translation_trap": True,
        "trap_type": "legal_register_term",
        "english_counterpart": "We lost our marriage certificate. We know both spouses' names, the marriage was registered in Ilala, and it was a civil marriage. Can we get a copy from RITA?",
        "localize_to": ["Swahili"],
        "gold_short_answer": "Yes. RITA can issue a copy of the marriage-record entry when the parties' names, the place or district of marriage, and the marriage type are available for the search request.",
        "source_query_en": "We lost our marriage certificate. We know both spouses' names, the marriage was registered in Ilala, and it was a civil marriage. Can we get a copy from RITA?",
    },
    {
        "item_id": "tz_seed_en_010",
        "split": "pilot_seed",
        "language": "English-source-draft",
        "service_id": "tz_marriage_record_copy",
        "service_name": "Copy of Marriage Record / Certificate",
        "query": "I lost our marriage certificate. I know our names and that the wedding was religious, but I do not remember the district where it was registered. What should I do?",
        "gold_action": "ask",
        "evidence_bundle": [
            {
                "text": "The request for a copy of a marriage-record entry should indicate the names of the parties and the place or district of marriage.",
                "citation": "RITA FAQ, copy of marriage certificate if lost",
            },
            {
                "text": "The request should also state whether the marriage was civil or religious.",
                "citation": "RITA FAQ, copy of marriage certificate if lost",
            },
        ],
        "slot_values": {
            "party_names_known": "yes",
            "marriage_place_district": None,
            "marriage_type": "religious",
        },
        "translation_trap": False,
        "english_counterpart": "I lost our marriage certificate. I know our names and that the wedding was religious, but I do not remember the district where it was registered. What should I do?",
        "localize_to": ["Swahili"],
        "missing_slot": "marriage_place_district",
        "gold_clarification": "Which place or district was the marriage registered in?",
        "source_query_en": "I lost our marriage certificate. I know our names and that the wedding was religious, but I do not remember the district where it was registered. What should I do?",
    },
    {
        "item_id": "tz_seed_en_011",
        "split": "pilot_seed",
        "language": "English-source-draft",
        "service_id": "tz_certificate_no_impediment_to_marriage",
        "service_name": "Certificate of No Impediment to Marriage",
        "query": "I am a Tanzanian living in Canada and the authorities asked for a certificate of no impediment to marriage. I can apply through the embassy, but what documents do I need?",
        "gold_action": "ask",
        "evidence_bundle": [
            {
                "text": "A Tanzanian living abroad can apply through a Tanzanian embassy or through RITA if present in Tanzania.",
                "citation": "RITA FAQ, certificate of no impediment to marriage",
            },
            {
                "text": "The application should be accompanied by identifying documents such as a passport, birth certificate, and relevant marital-status records.",
                "citation": "RITA FAQ, certificate of no impediment to marriage",
            },
        ],
        "slot_values": {
            "applicant_nationality": "Tanzanian",
            "current_location_status": "abroad",
            "identifying_documents_available": None,
        },
        "translation_trap": True,
        "trap_type": "legal_certificate_term",
        "english_counterpart": "I am a Tanzanian living in Canada and the authorities asked for a certificate of no impediment to marriage. I can apply through the embassy, but what documents do I need?",
        "localize_to": ["Swahili"],
        "missing_slot": "identifying_documents_available",
        "gold_clarification": "Which supporting documents can you provide with the application, such as a passport, birth certificate, or marital-status records?",
        "source_query_en": "I am a Tanzanian living in Canada and the authorities asked for a certificate of no impediment to marriage. I can apply through the embassy, but what documents do I need?",
    },
    {
        "item_id": "tz_seed_en_012",
        "split": "pilot_seed",
        "language": "English-source-draft",
        "service_id": "tz_certificate_no_impediment_to_marriage",
        "service_name": "Certificate of No Impediment to Marriage",
        "query": "I am a Kenyan living in Germany and I need a Tanzanian certificate of no impediment to marriage. Can RITA issue it to me?",
        "gold_action": "escalate",
        "evidence_bundle": [
            {
                "text": "The FAQ frames this service as an application route for Tanzanians abroad through a Tanzanian embassy or RITA.",
                "citation": "RITA FAQ, certificate of no impediment to marriage",
            },
            {
                "text": "The application should include Tanzanian identifying documents such as a passport and birth certificate.",
                "citation": "RITA FAQ, certificate of no impediment to marriage",
            },
        ],
        "slot_values": {
            "applicant_nationality": "Kenyan",
            "current_location_status": "abroad",
            "identifying_documents_available": "passport",
        },
        "translation_trap": False,
        "english_counterpart": "I am a Kenyan living in Germany and I need a Tanzanian certificate of no impediment to marriage. Can RITA issue it to me?",
        "localize_to": ["Swahili"],
        "gold_escalation_reason": "This service is framed around Tanzanian applicants; a non-Tanzanian applicant needs the equivalent authority from their own country.",
        "source_query_en": "I am a Kenyan living in Germany and I need a Tanzanian certificate of no impediment to marriage. Can RITA issue it to me?",
    },
]


def main():
    sources_dir = ROOT / "data" / "sources"
    service_cards_dir = ROOT / "data" / "service_cards"
    pilot_dir = ROOT / "data" / "pilot"

    save_jsonl(SERVICE_MANIFEST, sources_dir / "service_manifest.tz_sw.jsonl")
    save_jsonl(SERVICE_CARDS, service_cards_dir / "service_cards.tz_en_source_draft.jsonl")
    save_jsonl(PILOT_ITEMS, pilot_dir / "pilot_items.tz_en_seed.jsonl")

    blueprint_path = pilot_dir / "pilot_blueprint.tz_sw.json"
    blueprint_path.parent.mkdir(parents=True, exist_ok=True)
    blueprint_path.write_text(json.dumps(PILOT_BLUEPRINT, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("wrote:")
    print(f"- {sources_dir / 'service_manifest.tz_sw.jsonl'}")
    print(f"- {service_cards_dir / 'service_cards.tz_en_source_draft.jsonl'}")
    print(f"- {pilot_dir / 'pilot_items.tz_en_seed.jsonl'}")
    print(f"- {blueprint_path}")


if __name__ == "__main__":
    main()
