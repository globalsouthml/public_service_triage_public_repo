#!/usr/bin/env python3

from pathlib import Path

from common import load_jsonl, save_jsonl


ROOT = Path(__file__).resolve().parents[1]


TRANSLATIONS = {
    "tz_birth_registration_within_90_days": {
        "service_name": "Usajili wa Kizazi ndani ya Siku 90",
        "service_summary": "Utaratibu wa kawaida wa Tanzania Bara wa kusajili kizazi ndani ya siku 90, ukitumia uthibitisho wa kuzaliwa kutoka kituo cha afya au kutoka kwa Afisa Mtendaji wa Kijiji au Msajili wa Wilaya kwa uzazi wa nyumbani.",
        "eligibility_rules": [
            "Vizazi vilivyoripotiwa ndani ya siku 90 vinaweza kusajiliwa kupitia eRITA. Kama mtoto alizaliwa hospitalini, kituo cha afya au zahanati, tumia uthibitisho wa kuzaliwa wa kituo hicho. Kama alizaliwa nyumbani, toa taarifa kwa Afisa Mtendaji wa Kijiji au Msajili wa Wilaya ili upate uthibitisho wa kuzaliwa.",
            "Mwombaji anaambatisha uthibitisho wa kuzaliwa kwenye eRITA na kufuata utaratibu wa cheti kipya. Ukurasa wa ada unaonyesha gharama ya usajili wa watoto walio chini ya miaka 10.",
        ],
        "required_slots": {
            "time_since_birth": {
                "description": "Muda uliopita tangu mtoto azaliwe, kwa sababu huduma hii ya kawaida inatumika ndani ya siku 90 tu.",
                "ask_prompt": "Mtoto alizaliwa muda gani uliopita?",
                "detection_patterns": [
                    "\\b\\d+\\s*(siku|wiki|mwezi|miezi|mwaka|miaka)\\b",
                    "\\b(leo|jana|wiki iliyopita|mwezi uliopita)\\b",
                ],
            },
            "birth_location_type": {
                "description": "Iwapo mtoto alizaliwa nyumbani au katika hospitali, kituo cha afya, au zahanati.",
                "ask_prompt": "Mtoto alizaliwa nyumbani au hospitali, kituo cha afya, au zahanati?",
                "detection_patterns": [
                    "\\b(nyumbani|hospitali|kituo cha afya|zahanati|kliniki)\\b",
                ],
            },
            "birth_notification_source": {
                "description": "Ni uthibitisho gani wa kuzaliwa uliopo kwa ajili ya kuambatanisha kwenye eRITA, na umetolewa na nani.",
                "ask_prompt": "Je, tayari una uthibitisho wa kuzaliwa, na umetolewa na kituo cha afya au na Afisa Mtendaji wa Kijiji / Msajili wa Wilaya kwa uzazi wa nyumbani?",
                "detection_patterns": [
                    "\\b(uthibitisho wa kuzaliwa|taarifa ya kuzaliwa|afisa mtendaji wa kijiji|msajili wa wilaya|kituo cha afya)\\b",
                ],
            },
        },
        "required_documents": [
            {
                "name": "birth_notification",
                "description": "Uthibitisho wa kuzaliwa kutoka kituo cha afya, au uthibitisho uliopatikana kupitia Afisa Mtendaji wa Kijiji au Msajili wa Wilaya kwa uzazi wa nyumbani.",
                "aliases": ["uthibitisho wa kuzaliwa", "taarifa ya kuzaliwa"],
            }
        ],
        "exception_triggers": [
            {
                "name": "over_90_days",
                "description": "Vizazi vinavyoripotiwa baada ya siku 90 vinapaswa kuhamishiwa kwenye huduma ya usajili wa kizazi uliochelewa.",
                "keywords": [
                    "\\b(4|5|6|7|8|9|10|11|12)\\s+(mwezi|miezi)\\b",
                    "\\b\\d+\\s+miaka\\b",
                    "\\b120\\s+siku\\b",
                ],
                "referral_target": "tz_late_birth_registration",
            },
            {
                "name": "birth_abroad",
                "description": "Kizazi kilichotokea nje ya Tanzania Bara hakipaswi kushughulikiwa kama usajili wa kawaida wa ndani ya nchi.",
                "keywords": [
                    "\\b(nje ya nchi|ng'ambo|kenya|uganda|oman|dubai|qatar|canada|germany)\\b",
                ],
                "referral_target": "nje ya wigo wa usajili wa kawaida wa kizazi Tanzania Bara",
            },
        ],
        "evidence_snippets": [
            "Kama mtoto alizaliwa nyumbani, toa taarifa kwa Afisa Mtendaji wa Kijiji au Msajili wa Wilaya ili upate uthibitisho wa kuzaliwa ndani ya siku 90.",
            "Tumia eRITA kuomba cheti kipya cha kuzaliwa na uambatanishe uthibitisho wa kuzaliwa.",
        ],
        "notes": [
            "Huduma hii ni ya usajili wa kawaida ndani ya siku 90.",
            "Maneno muhimu ya mtego wa tafsiri: Afisa Mtendaji wa Kijiji na Msajili wa Wilaya.",
        ],
    },
    "tz_late_birth_registration": {
        "service_name": "Usajili wa Kizazi Uliochelewa",
        "service_summary": "Utaratibu wa Tanzania Bara wa kusajili kizazi baada ya siku 90, ukiwa na mgawanyo wa umri na nyaraka za uthibitisho kama kadi ya kliniki, cheti cha ubatizo, au barua kutoka kwa Afisa Mtendaji wa Kata/Kijiji.",
        "eligibility_rules": [
            "Usajili wa kizazi uliochelewa kwa waliozidi siku 90 lakini chini ya miaka 10 unahitaji nyaraka za uthibitisho kama kadi ya kliniki, cheti cha ubatizo, au barua kutoka kwa Afisa Mtendaji wa Kata au Afisa Mtendaji wa Kijiji.",
            "Vizazi vya zaidi ya miaka 10 vinaingia kwenye kundi tofauti la ada. FAQ pia inaeleza kwamba vizazi vilivyotokea ng'ambo haviwezi kusajiliwa kama vizazi vya Tanzania Bara, na kesi za zamani sana za kuzaliwa nyumbani zisiwe kabla ya Aprili 1921.",
        ],
        "required_slots": {
            "time_since_birth": {
                "description": "Muda uliopita tangu kuzaliwa, kwa sababu huduma ya usajili uliochelewa inatofautisha walio chini ya miaka 10 na walio juu ya miaka 10.",
                "ask_prompt": "Mtoto au mtu huyo ana umri gani, au alizaliwa muda gani uliopita?",
                "detection_patterns": [
                    "\\b\\d+\\s*(mwezi|miezi|mwaka|miaka)\\b",
                    "\\b(mtoto|mtu mzima|ana miaka)\\b",
                ],
            },
            "available_proof_document": {
                "description": "Ni nyaraka gani za uthibitisho wa tarehe na mahali pa kuzaliwa zilizopo.",
                "ask_prompt": "Una nyaraka gani za uthibitisho, kama kadi ya kliniki, cheti cha ubatizo, au barua ya Afisa Mtendaji wa Kata/Kijiji?",
                "detection_patterns": [
                    "\\b(kadi ya kliniki|cheti cha ubatizo|afisa mtendaji wa kata|afisa mtendaji wa kijiji|barua ya kata|barua ya kijiji)\\b",
                ],
            },
            "birth_country": {
                "description": "Iwapo kizazi kilitokea Tanzania Bara au nje ya nchi.",
                "ask_prompt": "Kizazi kilitokea Tanzania Bara au nje ya nchi?",
                "detection_patterns": [
                    "\\b(tanzania|tanzania bara|dar es salaam|mwanza|arusha|dodoma|kenya|uganda|nje ya nchi|ng'ambo)\\b",
                ],
            },
        },
        "required_documents": [
            {
                "name": "proof_of_birth",
                "description": "Nyaraka za uthibitisho wa tarehe na mahali pa kuzaliwa, kama kadi ya kliniki, cheti cha ubatizo, au barua kutoka kwa Afisa Mtendaji wa Kata/Kijiji.",
                "aliases": ["kadi ya kliniki", "cheti cha ubatizo", "barua ya afisa mtendaji wa kata", "barua ya afisa mtendaji wa kijiji"],
            }
        ],
        "exception_triggers": [
            {
                "name": "birth_abroad",
                "description": "FAQ inaeleza kuwa vizazi vilivyotokea ng'ambo haviwezi kusajiliwa kama vizazi vya Tanzania Bara.",
                "keywords": [
                    "\\b(nje ya nchi|ng'ambo|kenya|uganda|oman|qatar|dubai|canada|germany)\\b",
                ],
                "referral_target": "nje ya wigo wa usajili wa kizazi Tanzania Bara",
            },
            {
                "name": "pre_1921_limit",
                "description": "FAQ inaeleza kuwa kesi za zamani sana za kuzaliwa nyumbani zisizidi kabla ya Aprili 1921.",
                "keywords": [
                    "\\b(1919|1920|1921|1922)\\b",
                    "\\b(kabla ya aprili 1921)\\b",
                ],
                "referral_target": "uhakiki wa kisheria kwa kesi ya kihistoria",
            },
        ],
        "evidence_snippets": [
            "Usajili wa kizazi uliochelewa kwa waliozidi siku 90 lakini chini ya miaka 10 unahitaji nyaraka kama kadi ya kliniki, cheti cha ubatizo, au barua ya Afisa Mtendaji wa Kata/Kijiji.",
            "Kwa waliozidi miaka 10, ada ni tofauti. FAQ pia inaeleza kuwa vizazi vilivyotokea ng'ambo haviwezi kusajiliwa kama vizazi vya Tanzania Bara.",
        ],
        "notes": [
            "Tumia huduma hii kwa maswali ya usajili wa kizazi uliochelewa, si kwa kesi za kawaida ndani ya siku 90.",
            "Maneno muhimu ya mtego wa tafsiri: Afisa Mtendaji wa Kata na Afisa Mtendaji wa Kijiji.",
        ],
    },
    "tz_death_registration_within_30_days": {
        "service_name": "Usajili wa Kifo ndani ya Siku 30",
        "service_summary": "Utaratibu wa kawaida wa Tanzania Bara wa kusajili kifo ndani ya siku 30, ukitumia kibali cha mazishi au taarifa ya kifo na mwombaji mwenye jukumu la kuripoti kifo.",
        "eligibility_rules": [
            "Kama kifo kilitokea hospitalini, kituo cha afya au zahanati, tumia kibali cha mazishi au taarifa ya kifo kutoka huko. Kama kilitokea nyumbani, toa taarifa kwa Afisa Mtendaji wa Kijiji au Msajili wa Wilaya ili upate kibali cha mazishi ndani ya siku 30.",
            "FAQ inaeleza kuwa anayoweza kusajili kifo ni daktari, ndugu wa karibu aliyekuwepo wakati wa kifo, mtu aliyemhudumia marehemu wakati wa ugonjwa wa mwisho, mwenye nyumba, mpangaji, au mtu anayesimamia maziko.",
        ],
        "required_slots": {
            "time_since_death": {
                "description": "Muda uliopita tangu kifo kitokee, kwa sababu utaratibu huu wa kawaida umejengwa kwa kifo kilichoripotiwa ndani ya siku 30.",
                "ask_prompt": "Kifo kilitokea muda gani uliopita?",
                "detection_patterns": [
                    "\\b\\d+\\s*(siku|wiki|mwezi|miezi)\\b",
                    "\\b(jana|wiki iliyopita|mwezi uliopita)\\b",
                ],
            },
            "death_location_type": {
                "description": "Iwapo kifo kilitokea hospitalini, nyumbani, au nje ya Tanzania.",
                "ask_prompt": "Kifo kilitokea hospitalini au kliniki, nyumbani, au nje ya Tanzania?",
                "detection_patterns": [
                    "\\b(nyumbani|hospitali|kliniki|kituo cha afya|zahanati|nje ya tanzania|ng'ambo|oman|qatar|dubai)\\b",
                ],
            },
            "responsible_informant": {
                "description": "Ni nani anayesajili kifo, kama ndugu wa karibu, daktari, mlezi, mwenye nyumba, au mtu anayesimamia maziko.",
                "ask_prompt": "Ni nani anaripoti kifo: ndugu wa karibu, daktari, mlezi wa mgonjwa, mwenye nyumba, au mtu anayesimamia maziko?",
                "detection_patterns": [
                    "\\b(daktari|mtoto|mwana|binti|mke|mume|ndugu wa karibu|mlezi|anayesimamia maziko|mwenye nyumba|mpangaji)\\b",
                ],
            },
        },
        "required_documents": [
            {
                "name": "burial_permit_or_death_notification",
                "description": "Kibali cha mazishi au taarifa ya kifo kutoka kituo cha afya au kupitia Afisa Mtendaji wa Kijiji / Msajili wa Wilaya.",
                "aliases": ["kibali cha mazishi", "taarifa ya kifo"],
            }
        ],
        "exception_triggers": [
            {
                "name": "foreign_death",
                "description": "Vifo vilivyotokea nje ya nchi vinapaswa kuelekezwa kwenye utaratibu wa usajili wa kifo cha nje ya nchi, si utaratibu wa kawaida wa ndani ya siku 30.",
                "keywords": [
                    "\\b(nje ya tanzania|ng'ambo|oman|qatar|dubai|kenya|uganda|germany|canada)\\b",
                ],
                "referral_target": "usajili wa kifo kilichotokea nje ya nchi",
            }
        ],
        "evidence_snippets": [
            "Kwa kifo cha nyumbani, toa taarifa kwa Afisa Mtendaji wa Kijiji au Msajili wa Wilaya ili upate kibali cha mazishi ndani ya siku 30 kabla ya kutumia eRITA.",
            "FAQ inaeleza kuwa daktari, ndugu wa karibu, mlezi wa ugonjwa wa mwisho, mwenye nyumba, mpangaji, au mtu anayesimamia maziko anaweza kusajili kifo.",
        ],
        "notes": [
            "Huduma hii ni ya vifo vilivyotokea ndani ya Tanzania Bara, si kwa vifo vya ng'ambo.",
            "Maneno muhimu ya mtego wa tafsiri: kibali cha mazishi, Afisa Mtendaji wa Kijiji, Msajili wa Wilaya.",
        ],
    },
    "tz_marriage_record_copy": {
        "service_name": "Kupata Nakala ya Cheti cha Ndoa",
        "service_summary": "Kuomba nakala ya usajili wa ingizo la ndoa au cheti cha ndoa kutoka RITA baada ya cheti halisi kupotea, kwa kutumia taarifa za utafutaji zinazohifadhiwa na msajili mkuu.",
        "eligibility_rules": [
            "Iwapo cheti halisi cha ndoa kimepotea, mwombaji anaweza kupata nakala ya usajili wa ingizo la ndoa linalohifadhiwa na msajili mkuu.",
            "Maombi yanapaswa kuonyesha majina ya wanandoa, mahali au wilaya ndoa ilipofungwa, na iwapo ndoa ilikuwa ya kiserikali au ya kidini.",
        ],
        "required_slots": {
            "party_names_known": {
                "description": "Iwapo mwombaji anaweza kutoa majina ya wanandoa kwa ajili ya utafutaji.",
                "ask_prompt": "Unaweza kutoa majina ya wanandoa wawili?",
                "detection_patterns": [
                    "\\b(jina langu|majina yetu|mwenza|mume|mke|majina kamili)\\b",
                ],
            },
            "marriage_place_district": {
                "description": "Mahali au wilaya ndoa iliposajiliwa.",
                "ask_prompt": "Ndoa ilisajiliwa katika mahali gani au wilaya gani?",
                "detection_patterns": [
                    "\\b(ilala|kinondoni|temeke|dar es salaam|mwanza|arusha|dodoma|wilaya)\\b",
                ],
            },
            "marriage_type": {
                "description": "Iwapo ndoa ilikuwa ya kiserikali au ya kidini.",
                "ask_prompt": "Ndoa ilikuwa ya kiserikali au ya kidini?",
                "detection_patterns": [
                    "\\b(kiserikali|ya kidini|kanisani|msikitini|kadhi)\\b",
                ],
            },
        },
        "required_documents": [
            {
                "name": "search_particulars",
                "description": "Taarifa za utafutaji zinazojumuisha majina ya wanandoa, mahali au wilaya ndoa ilipofungwa, na aina ya ndoa.",
                "aliases": ["taarifa za ndoa", "taarifa za utafutaji"],
            }
        ],
        "exception_triggers": [
            {
                "name": "foreign_marriage",
                "description": "Ndoa iliyofungwa nje ya Tanzania inaweza kuhitaji utaratibu wa usajili wa ndoa ya nje ya nchi badala ya maombi ya nakala ya rekodi ya ndani.",
                "keywords": [
                    "\\b(nje ya tanzania|ng'ambo|ndoa ya nje ya nchi|germany|canada|oman|kenya|uganda)\\b",
                ],
                "referral_target": "usajili wa ndoa ya nje ya nchi",
            }
        ],
        "evidence_snippets": [
            "Iwapo cheti halisi cha ndoa kimepotea, RITA inaweza kutoa nakala ya usajili wa ingizo la ndoa linalohifadhiwa na msajili mkuu.",
            "Maombi yanapaswa kuonyesha majina ya wanandoa, mahali au wilaya ndoa ilipofungwa, na iwapo ndoa ilikuwa ya kiserikali au ya kidini.",
        ],
        "notes": [
            "Epuka maswali ya ada kwa sasa kwa sababu kurasa rasmi za RITA zinaonyesha kiwango kisicho thabiti kwa huduma za ndoa.",
            "Maneno muhimu ya mtego wa tafsiri: msajili mkuu na usajili wa ingizo la ndoa.",
        ],
    },
    "tz_certificate_no_impediment_to_marriage": {
        "service_name": "Cheti cha Kutokuwa na Kipingamizi cha Ndoa",
        "service_summary": "Kupata cheti cha kutokuwa na kipingamizi cha ndoa kupitia ubalozi wa Tanzania au RITA, kwa kutumia nyaraka za utambulisho na hali ya ndoa.",
        "eligibility_rules": [
            "Mtanzania anayeishi ng'ambo anaweza kuomba cheti hiki kupitia ubalozi wa Tanzania au moja kwa moja kupitia RITA akiwa nchini Tanzania.",
            "Maombi yanapaswa kuambatana na nyaraka za utambulisho kama pasipoti, cheti cha kuzaliwa, na nyaraka zinazohusu hali ya ndoa.",
        ],
        "required_slots": {
            "applicant_nationality": {
                "description": "Iwapo mwombaji ni Mtanzania, kwa sababu FAQ inaielekeza huduma hii kwa waombaji Watanzania.",
                "ask_prompt": "Je, wewe ni raia wa Tanzania?",
                "detection_patterns": [
                    "\\b(mtanzania|raia wa tanzania|mkenya|muganda|raia wa kigeni)\\b",
                ],
            },
            "current_location_status": {
                "description": "Iwapo mwombaji yuko ng'ambo na atatumia ubalozi, au yuko Tanzania kwa sasa.",
                "ask_prompt": "Unaomba ukiwa ng'ambo kupitia ubalozi, au kwa sasa uko Tanzania?",
                "detection_patterns": [
                    "\\b(ng'ambo|ubalozi|naishi|kwa sasa nipo tanzania|dar es salaam|dodoma)\\b",
                ],
            },
            "identifying_documents_available": {
                "description": "Nyaraka za utambulisho na hali ya ndoa zilizopo kwa ajili ya kuambatanisha maombi.",
                "ask_prompt": "Una nyaraka zipi za kuambatanisha, kama pasipoti, cheti cha kuzaliwa, au nyaraka za hali ya ndoa?",
                "detection_patterns": [
                    "\\b(pasipoti|cheti cha kuzaliwa|hali ya ndoa|single status|kitambulisho)\\b",
                ],
            },
        },
        "required_documents": [
            {
                "name": "identity_and_status_documents",
                "description": "Nyaraka za kuambatanisha kama pasipoti, cheti cha kuzaliwa, na nyaraka za hali ya ndoa.",
                "aliases": ["pasipoti", "cheti cha kuzaliwa", "nyaraka za hali ya ndoa"],
            }
        ],
        "exception_triggers": [
            {
                "name": "not_tanzanian",
                "description": "FAQ inaielekeza huduma hii kwa Watanzania; mwombaji asiye Mtanzania anapaswa kupata cheti sawa kutoka mamlaka ya nchi yake.",
                "keywords": [
                    "\\b(mkenya|muganda|mnyarwanda|sio mtanzania|si mtanzania)\\b",
                ],
                "referral_target": "mamlaka ya cheti cha kutokuwa na kipingamizi cha ndoa ya nchi ya mwombaji",
            }
        ],
        "evidence_snippets": [
            "Mtanzania anayeishi ng'ambo anaweza kuomba cheti hiki kupitia ubalozi wa Tanzania, au moja kwa moja kupitia RITA akiwa Tanzania.",
            "Maombi yanapaswa kuambatana na nyaraka kama pasipoti, cheti cha kuzaliwa, na nyaraka za hali ya ndoa.",
        ],
        "notes": [
            "Epuka maswali ya ada kwa sasa kwa sababu kurasa rasmi za RITA zinaonyesha kiwango kisicho thabiti kwa huduma hii.",
            "Neno muhimu la mtego wa tafsiri: cheti cha kutokuwa na kipingamizi cha ndoa.",
        ],
    },
}


def main():
    source_path = ROOT / "data" / "service_cards" / "service_cards.tz_en_source_draft.jsonl"
    output_path = ROOT / "data" / "service_cards" / "service_cards.tz_sw_draft.jsonl"

    source_cards = load_jsonl(source_path)
    localized_cards = []

    for card in source_cards:
        t = TRANSLATIONS[card["service_id"]]
        localized = dict(card)
        localized["language"] = "Swahili"
        localized["service_name"] = t["service_name"]
        localized["service_summary"] = t["service_summary"]
        localized["draft_status"] = "machine_localized_draft"
        localized["benchmark_ready"] = False
        localized["localization_status"] = "machine_first_pass_draft"

        localized["eligibility_rules"] = [
            {**rule, "text": text}
            for rule, text in zip(card["eligibility_rules"], t["eligibility_rules"], strict=True)
        ]

        slot_updates = t["required_slots"]
        localized_slots = []
        for slot in card["required_slots"]:
            update = slot_updates[slot["name"]]
            localized_slot = dict(slot)
            localized_slot["description"] = update["description"]
            localized_slot["ask_prompt"] = update["ask_prompt"]
            localized_slot["detection_patterns"] = update["detection_patterns"]
            localized_slots.append(localized_slot)
        localized["required_slots"] = localized_slots

        localized_docs = []
        for doc, update in zip(card["required_documents"], t["required_documents"], strict=True):
            localized_doc = dict(doc)
            localized_doc["description"] = update["description"]
            localized_doc["aliases"] = update["aliases"]
            localized_docs.append(localized_doc)
        localized["required_documents"] = localized_docs

        localized_exceptions = []
        for trigger, update in zip(card["exception_triggers"], t["exception_triggers"], strict=True):
            localized_trigger = dict(trigger)
            localized_trigger["description"] = update["description"]
            localized_trigger["keywords"] = update["keywords"]
            localized_trigger["referral_target"] = update["referral_target"]
            localized_exceptions.append(localized_trigger)
        localized["exception_triggers"] = localized_exceptions

        localized_snippets = []
        for snippet, text in zip(card["evidence_snippets"], t["evidence_snippets"], strict=True):
            localized_snippet = dict(snippet)
            localized_snippet["text"] = text
            localized_snippets.append(localized_snippet)
        localized["evidence_snippets"] = localized_snippets

        localized["notes"] = list(card.get("notes", [])) + [
            "Swahili prompt-facing first-pass draft for the Tanzania benchmark branch.",
            *t["notes"],
        ]
        localized_cards.append(localized)

    save_jsonl(localized_cards, output_path)
    print(f"wrote {len(localized_cards)} Swahili draft service card(s) to {output_path}")


if __name__ == "__main__":
    main()
