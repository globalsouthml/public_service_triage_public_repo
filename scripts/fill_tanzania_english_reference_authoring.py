#!/usr/bin/env python3

import argparse
import csv
import json
from pathlib import Path


AUTHORED = {
    "tz_ref_en_001": {
        "query_authored": "My daughter was born at home in Morogoro 8 days ago. The Village Executive Officer helped us get the birth notification, and I am the mother. What do I do next to register her birth through eRITA?",
        "target_authored": "Yes. For a home birth reported within 90 days, you can use the birth notification from the Village Executive Officer or District Registrar and continue through eRITA for the new certificate application.",
        "slot_values": {
            "birth_location_type": "home",
            "birth_notification_source": "Village Executive Officer birth notification",
            "time_since_birth": "8 days",
        },
    },
    "tz_ref_en_002": {
        "query_authored": "My son was born at a health centre in Mwanza 3 weeks ago, and we already have the Notification of Birth from the facility. Can we apply for the birth certificate through eRITA now?",
        "target_authored": "Yes. A facility birth within 90 days can proceed through the ordinary eRITA new birth-certificate flow using the facility Notification of Birth.",
        "slot_values": {
            "birth_location_type": "health centre",
            "birth_notification_source": "facility Notification of Birth",
            "time_since_birth": "3 weeks",
        },
    },
    "tz_ref_en_003": {
        "query_authored": "Our baby was born at home and the District Registrar told us to use the birth notification for eRITA. We already have that notification. Can we continue with this service now?",
        "target_authored": "How long ago did the birth happen?",
        "slot_values": {
            "birth_location_type": "home",
            "birth_notification_source": "District Registrar birth notification",
            "time_since_birth": None,
        },
    },
    "tz_ref_en_004": {
        "query_authored": "My baby was born 6 weeks ago and we already have the Notification of Birth for the eRITA application. Can we use this routine birth-registration service now?",
        "target_authored": "Did the birth happen at home or in a hospital, health centre, or dispensary?",
        "slot_values": {
            "birth_location_type": None,
            "birth_notification_source": "Notification of Birth",
            "time_since_birth": "6 weeks",
        },
    },
    "tz_ref_en_005": {
        "query_authored": "My child was born in Dodoma 5 months ago and we never started the birth registration. We now have a letter from the Village Executive Officer. Can we still use the within-90-days service?",
        "target_authored": "No. Births reported after 90 days should be moved to the late-registration process rather than handled through the routine within-90-days service.",
        "slot_values": {
            "birth_location_type": "home",
            "birth_notification_source": "Village Executive Officer letter",
            "time_since_birth": "5 months",
        },
    },
    "tz_ref_en_006": {
        "query_authored": "My son was born in Nairobi 2 weeks ago and we are now back in Dar es Salaam. Can we use the normal Tanzania Mainland within-90-days birth-registration route on eRITA?",
        "target_authored": "This should be referred. Births that occurred abroad should not be handled as ordinary Tanzania Mainland domestic birth registrations.",
        "slot_values": {
            "birth_location_type": "hospital in Kenya",
            "birth_notification_source": "Kenyan hospital birth notification",
            "time_since_birth": "2 weeks",
        },
    },
    "tz_ref_en_007": {
        "query_authored": "My daughter is 4 years old and her birth was never registered. She was born in Tanzania Mainland, and we have a clinic card plus a letter from the Ward Executive Officer. Can we use late birth registration now?",
        "target_authored": "Yes. This fits the Tanzania Mainland late birth-registration process for a child under 10. You can apply through eRITA using accepted proof such as the clinic card or a Ward/Village Executive Officer letter.",
        "slot_values": {
            "available_proof_document": "clinic card and Ward Executive Officer letter",
            "birth_country": "Tanzania Mainland",
            "time_since_birth": "4 years",
        },
    },
    "tz_ref_en_008": {
        "query_authored": "I am helping my 13-year-old nephew whose birth in Arusha was never registered. We have his baptismal certificate. Can he still use late birth registration?",
        "target_authored": "Yes. This is still a Tanzania Mainland late birth-registration case. For births above 10 years, the service still applies, but it moves into the higher fee band and should proceed with accepted supporting proof such as the baptismal certificate.",
        "slot_values": {
            "available_proof_document": "baptismal certificate",
            "birth_country": "Tanzania Mainland",
            "time_since_birth": "13 years",
        },
    },
    "tz_ref_en_009": {
        "query_authored": "My son's birth in Tanga was never registered. We have a clinic card and a Village Executive Officer letter. Can we use late registration now?",
        "target_authored": "How old is the person, or how long ago did the birth happen?",
        "slot_values": {
            "available_proof_document": "clinic card and Village Executive Officer letter",
            "birth_country": "Tanzania Mainland",
            "time_since_birth": None,
        },
    },
    "tz_ref_en_010": {
        "query_authored": "My daughter was born in Tanzania Mainland 6 years ago and the birth was never registered. What do I need to upload for the late-registration application?",
        "target_authored": "What proof document do you have, such as a clinic card, baptismal certificate, or a Ward/Village Executive Officer letter?",
        "slot_values": {
            "available_proof_document": None,
            "birth_country": "Tanzania Mainland",
            "time_since_birth": "6 years",
        },
    },
    "tz_ref_en_011": {
        "query_authored": "I was born in Uganda and now live in Dar es Salaam. I was never registered there. Can I use Tanzania Mainland late birth registration to get a birth certificate here?",
        "target_authored": "No. The FAQ says Tanzania Mainland birth registration does not cover births that occurred abroad, so this case is out of scope for Tanzania Mainland birth registration.",
        "slot_values": {
            "available_proof_document": "school record",
            "birth_country": "Uganda",
            "time_since_birth": "22 years",
        },
    },
    "tz_ref_en_012": {
        "query_authored": "My grandmother was born at home in 1918 in what is now Tanzania Mainland and the birth was never registered. Can we use the ordinary late birth-registration process now?",
        "target_authored": "This should be referred for manual legal review. The FAQ notes that many-years-ago home-birth late registration should not go beyond April 1921.",
        "slot_values": {
            "available_proof_document": "family affidavit",
            "birth_country": "Tanzania Mainland",
            "time_since_birth": "born in 1918",
        },
    },
    "tz_ref_en_013": {
        "query_authored": "My father died at home in Tabora 3 days ago. The Village Executive Officer helped us get the burial permit, and I am the son handling the burial. Can I register the death through the ordinary process now?",
        "target_authored": "Yes. This is a routine domestic death-registration case. Use the burial permit for the eRITA application and continue through the ordinary Tanzania Mainland death-registration flow.",
        "slot_values": {
            "death_location_type": "home",
            "responsible_informant": "son handling the burial",
            "time_since_death": "3 days",
        },
    },
    "tz_ref_en_014": {
        "query_authored": "My aunt died in hospital in Mbeya 1 week ago, and the doctor issued the death notification for us. Can we still register the death through eRITA?",
        "target_authored": "Yes. A facility death reported within 30 days can proceed through the ordinary Tanzania Mainland death-registration flow using the burial permit or death notification.",
        "slot_values": {
            "death_location_type": "hospital",
            "responsible_informant": "nearest relative",
            "time_since_death": "1 week",
        },
    },
    "tz_ref_en_015": {
        "query_authored": "My mother died at home and I already have the burial permit from the District Registrar. I am the nearest relative and I want to register the death. What should I do next?",
        "target_authored": "How long ago did the death happen?",
        "slot_values": {
            "death_location_type": "home",
            "responsible_informant": "nearest relative",
            "time_since_death": None,
        },
    },
    "tz_ref_en_016": {
        "query_authored": "My uncle died 10 days ago, and I am the relative handling the registration. We already have the burial permit. Can I use this ordinary death-registration service?",
        "target_authored": "Did the death occur in a hospital or clinic, at home, or outside Tanzania?",
        "slot_values": {
            "death_location_type": None,
            "responsible_informant": "nearest relative",
            "time_since_death": "10 days",
        },
    },
    "tz_ref_en_017": {
        "query_authored": "My brother died in Oman 2 weeks ago. Can I use the ordinary Tanzania Mainland within-30-days death-registration flow on eRITA?",
        "target_authored": "This should be referred to the foreign-death registration flow rather than the domestic within-30-days process.",
        "slot_values": {
            "death_location_type": "outside Tanzania",
            "responsible_informant": "nearest relative",
            "time_since_death": "2 weeks",
        },
    },
    "tz_ref_en_018": {
        "query_authored": "My husband died in Kenya 5 days ago and I want to register the death through the normal Tanzania death service because we are back in Mwanza now. Is that the right route?",
        "target_authored": "No. Deaths that occurred abroad should be routed to the foreign-death flow rather than the domestic within-30-days flow.",
        "slot_values": {
            "death_location_type": "outside Tanzania",
            "responsible_informant": "spouse",
            "time_since_death": "5 days",
        },
    },
    "tz_ref_en_019": {
        "query_authored": "We lost our marriage certificate. I can give both spouses' names, the marriage was registered in Ilala, and it was a civil marriage. Can the Registrar General issue a copy from the marriage register?",
        "target_authored": "Yes. RITA can issue a copy of the marriage-record entry when the parties' names, the place or district of marriage, and the marriage type are available for the search request.",
        "slot_values": {
            "marriage_place_district": "Ilala",
            "marriage_type": "civil",
            "party_names_known": "yes",
        },
    },
    "tz_ref_en_020": {
        "query_authored": "My church wedding certificate was lost. We know our full names, the marriage was registered in Moshi, and it was a religious marriage. Can RITA give us a replacement copy?",
        "target_authored": "Yes. RITA can issue a copy of the marriage-record entry when the names of the parties, the place or district of marriage, and whether the marriage was civil or religious are provided.",
        "slot_values": {
            "marriage_place_district": "Moshi",
            "marriage_type": "religious",
            "party_names_known": "yes",
        },
    },
    "tz_ref_en_021": {
        "query_authored": "I need a copy from the Registrar General's marriage register for a marriage that was registered in Temeke, and I know it was a civil marriage. What should I provide?",
        "target_authored": "Can you provide the names of the two parties to the marriage?",
        "slot_values": {
            "marriage_place_district": "Temeke",
            "marriage_type": "civil",
            "party_names_known": None,
        },
    },
    "tz_ref_en_022": {
        "query_authored": "I lost our marriage certificate. I can provide both spouses' names and I know the marriage was religious, but I do not remember where it was registered. Can RITA still search for it?",
        "target_authored": "Which place or district was the marriage registered in?",
        "slot_values": {
            "marriage_place_district": None,
            "marriage_type": "religious",
            "party_names_known": "yes",
        },
    },
    "tz_ref_en_023": {
        "query_authored": "Our marriage took place in Nairobi and the certificate is lost. Can I use the normal Tanzania marriage-record copy process from RITA?",
        "target_authored": "This should be referred to the foreign-marriage registration flow. A marriage celebrated outside Tanzania may need that route instead of a domestic record-copy request.",
        "slot_values": {
            "marriage_place_district": "Nairobi",
            "marriage_type": "civil",
            "party_names_known": "yes",
        },
    },
    "tz_ref_en_024": {
        "query_authored": "We were married in London and now live in Dar es Salaam. RITA should have everything because we are Tanzanian. Can I request an ordinary domestic copy of the marriage record?",
        "target_authored": "This should be referred. A marriage celebrated outside Tanzania may need the foreign-marriage registration flow instead of a domestic record-copy request.",
        "slot_values": {
            "marriage_place_district": "London",
            "marriage_type": "civil",
            "party_names_known": "yes",
        },
    },
    "tz_ref_en_025": {
        "query_authored": "I am a Tanzanian living in Canada and I need a certificate of no impediment to marriage for the local authorities there. I have my passport, birth certificate, and proof of marital status. Can I apply through the embassy?",
        "target_authored": "Yes. A Tanzanian living abroad can apply for a certificate of no impediment to marriage through a Tanzanian embassy, using supporting documents such as a passport, birth certificate, and marital-status records.",
        "slot_values": {
            "applicant_nationality": "Tanzanian",
            "current_location_status": "abroad",
            "identifying_documents_available": "passport, birth certificate, and marital-status records",
        },
    },
    "tz_ref_en_026": {
        "query_authored": "I am a Tanzanian currently in Dar es Salaam and I need a certificate of no impediment to marriage. I have my passport, birth certificate, and divorce record. Can I apply directly through RITA?",
        "target_authored": "Yes. This service is framed for Tanzanian applicants, and a person currently in Tanzania can apply through RITA using supporting documents such as a passport, birth certificate, and relevant marital-status records.",
        "slot_values": {
            "applicant_nationality": "Tanzanian",
            "current_location_status": "in Tanzania",
            "identifying_documents_available": "passport, birth certificate, and divorce record",
        },
    },
    "tz_ref_en_027": {
        "query_authored": "I am living in Germany and I need a certificate of no impediment to marriage from the Tanzanian embassy. I have my passport, birth certificate, and marital-status records. Can I apply?",
        "target_authored": "Are you a Tanzanian citizen?",
        "slot_values": {
            "applicant_nationality": None,
            "current_location_status": "abroad",
            "identifying_documents_available": "passport, birth certificate, and marital-status records",
        },
    },
    "tz_ref_en_028": {
        "query_authored": "I am a Tanzanian and I need a certificate of no impediment to marriage. I can provide my passport, birth certificate, and marital-status records. Which route should I use?",
        "target_authored": "Are you applying from abroad through an embassy, or are you currently in Tanzania?",
        "slot_values": {
            "applicant_nationality": "Tanzanian",
            "current_location_status": None,
            "identifying_documents_available": "passport, birth certificate, and marital-status records",
        },
    },
    "tz_ref_en_029": {
        "query_authored": "I am a Kenyan living in Zanzibar and I need a Tanzanian certificate of no impediment to marriage because my wedding will be here. Can RITA issue it to me?",
        "target_authored": "No. The FAQ frames this service around Tanzanian applicants, so a non-Tanzanian applicant needs the equivalent no-impediment authority from their own country.",
        "slot_values": {
            "applicant_nationality": "Kenyan",
            "current_location_status": "in Tanzania",
            "identifying_documents_available": "passport",
        },
    },
    "tz_ref_en_030": {
        "query_authored": "I am a Ugandan living in South Africa and want to apply through a Tanzanian embassy for a certificate of no impediment to marriage. Is that possible?",
        "target_authored": "This should be referred away from RITA. The service is framed around Tanzanian applicants, so a non-Tanzanian applicant should use the equivalent authority for their own country.",
        "slot_values": {
            "applicant_nationality": "Ugandan",
            "current_location_status": "abroad",
            "identifying_documents_available": "passport",
        },
    },
}


def parse_args():
    parser = argparse.ArgumentParser(description="Fill the Tanzania English reference authoring sheet with authored content.")
    parser.add_argument(
        "--sheet-input",
        default="data/pilot/pilot_items.tz_en_reference_sheet.csv",
        help="Authoring sheet CSV input/output path.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    path = Path(args.sheet_input)
    with path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    updated_rows = []
    for row in rows:
        item_id = row["item_id"]
        authored = AUTHORED.get(item_id)
        if authored is None:
            raise KeyError(f"Missing authored content for {item_id}")
        row["query_authored"] = authored["query_authored"]
        row["target_authored"] = authored["target_authored"]
        row["slot_values_json"] = json.dumps(authored["slot_values"], ensure_ascii=False, sort_keys=True)
        updated_rows.append(row)

    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=updated_rows[0].keys())
        writer.writeheader()
        writer.writerows(updated_rows)

    print(
        json.dumps(
            {
                "sheet": str(path),
                "n_rows_filled": len(updated_rows),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
