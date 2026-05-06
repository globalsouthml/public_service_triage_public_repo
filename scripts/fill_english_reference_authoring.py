#!/usr/bin/env python3

import argparse
import csv
import json
from pathlib import Path


AUTHORED = {
    "ref_en_001": {
        "query_authored": "My son was born at home in Kurunegala 6 days ago. I already informed the Grama Niladari, and I am the mother. What should I do next to register the birth?",
        "target_authored": "Because this was a home birth and it is still within three months, you can continue with the routine home-birth registration process. The Grama Niladari should be informed within seven days, and the local registrar for the area can register the birth. The registration is free within three months.",
        "slot_values": {"time_since_birth": "6 days", "informant_role": "mother", "birth_location_type": "home"},
    },
    "ref_en_002": {
        "query_authored": "Our daughter was born at home 2 months ago. Her grandmother was present at the birth and can help report it. Can we still register the birth without paying a fee?",
        "target_authored": "Yes. A home birth can still be registered through the local registrar while it is within three months, and the registration is free during that period. The Grama Niladari should be informed, and the registrar for the area handles the registration.",
        "slot_values": {"time_since_birth": "2 months", "informant_role": "person present at the birth", "birth_location_type": "home"},
    },
    "ref_en_003": {
        "query_authored": "We had a home birth and the Grama Niladari told us to start the registration. I am the father. What should I do now?",
        "target_authored": "How long ago did the birth happen?",
        "slot_values": {"time_since_birth": None, "informant_role": "father", "birth_location_type": "home"},
    },
    "ref_en_004": {
        "query_authored": "The baby was born at home 10 days ago and we want to register the birth. What is the procedure?",
        "target_authored": "Who is reporting the birth: the father, mother, someone present at the birth, or the person in charge of the child?",
        "slot_values": {"time_since_birth": "10 days", "informant_role": None, "birth_location_type": "home"},
    },
    "ref_en_005": {
        "query_authored": "My wife delivered at a private hospital 4 days ago, but someone told us to use the home-birth registration procedure. Can we do that?",
        "target_authored": "No. The official procedure here is for births that occurred at home, so this case should be referred to the correct non-home-birth registration route.",
        "slot_values": {"time_since_birth": "4 days", "informant_role": "father", "birth_location_type": "private hospital"},
    },
    "ref_en_006": {
        "query_authored": "My baby was born at home 5 months ago and we never registered the birth. Can I still use the normal home-birth process now?",
        "target_authored": "No. Births reported after three months should be moved to the past-birth registration procedure rather than handled through the routine home-birth process.",
        "slot_values": {"time_since_birth": "5 months", "informant_role": "mother", "birth_location_type": "home"},
    },
    "ref_en_007": {
        "query_authored": "My daughter's birth in Anuradhapura was never registered. She is 9 months old, we have the hospital birth report, and her parents are married. Can we go through the Additional District Registrar at the Divisional Secretariat now?",
        "target_authored": "Yes. An unregistered birth can still be declared through the Additional District Registrar of the Divisional Secretariat where the birth occurred. Since the delay is still within one year and you have the hospital birth report, this can proceed under the past-birth process with the routine fee.",
        "slot_values": {"time_since_birth": "9 months", "available_proof_document": "hospital birth report", "parents_married_status": "married"},
    },
    "ref_en_008": {
        "query_authored": "My son is 3 years old and his birth was never registered. His parents are married, and we can provide his school admission record and an affidavit. Is late registration still possible?",
        "target_authored": "Yes. A past birth can still be registered through the Additional District Registrar at the Divisional Secretariat where the birth occurred. Because the delay is beyond one year, broader supporting records or affidavit-based proof will be needed.",
        "slot_values": {"time_since_birth": "3 years", "available_proof_document": "school admission record and affidavit", "parents_married_status": "married"},
    },
    "ref_en_009": {
        "query_authored": "I need to register my child's birth through the Additional District Registrar at the Divisional Secretariat. We have the hospital report and the parents are married. What documents will they ask for?",
        "target_authored": "Was the birth less than one year ago or more than one year ago?",
        "slot_values": {"time_since_birth": None, "available_proof_document": "hospital report", "parents_married_status": "married"},
    },
    "ref_en_010": {
        "query_authored": "My daughter was born 7 months ago and her birth was never registered. Her parents are married. What proof should I bring for the past-birth application?",
        "target_authored": "Which proof document do you have for the date and place of birth?",
        "slot_values": {"time_since_birth": "7 months", "available_proof_document": None, "parents_married_status": "married"},
    },
    "ref_en_011": {
        "query_authored": "My child was born in India and the birth was never registered there. Since we live in Colombo now, can we use Sri Lanka's past-birth registration process?",
        "target_authored": "No. A birth that occurred abroad should be referred to the foreign-birth registration route rather than handled through the domestic past-birth procedure.",
        "slot_values": {"time_since_birth": "2 years", "available_proof_document": "hospital birth report from India", "parents_married_status": "married"},
    },
    "ref_en_012": {
        "query_authored": "My son is 8 months old and still unregistered. Can I just get the late birth certificate issued instantly online tonight without going to the Divisional Secretariat?",
        "target_authored": "This should be referred for office guidance. The source describes a declaration-based process through the Additional District Registrar or Divisional Secretariat, not instant online issuance.",
        "slot_values": {"time_since_birth": "8 months", "available_proof_document": "hospital birth report", "parents_married_status": "married"},
    },
    "ref_en_013": {
        "query_authored": "Our baby was born in Doha 5 weeks ago. I am a Sri Lankan mother and we are still in Qatar. Can the Sri Lankan High Commission handle the registration now?",
        "target_authored": "Yes. Births abroad to Sri Lankan parents can be registered through the Sri Lankan High Commission or Ambassador's Office in the country where the birth occurred. You are still within the first three months, so this is within the routine fee-free window.",
        "slot_values": {"sri_lankan_parent_status": "Sri Lankan mother", "time_since_birth": "5 weeks", "current_location_status": "still in country of birth"},
    },
    "ref_en_014": {
        "query_authored": "My son was born in Abu Dhabi 2 months ago. Both of us are Sri Lankan parents and we are still there. Is it still within the free registration period?",
        "target_authored": "Yes. Births abroad to Sri Lankan parents can be registered through the Sri Lankan mission in the country of birth, and registration is free within the first three months.",
        "slot_values": {"sri_lankan_parent_status": "both parents are Sri Lankan", "time_since_birth": "2 months", "current_location_status": "still in country of birth"},
    },
    "ref_en_015": {
        "query_authored": "Our child was born in Dubai 7 weeks ago and we are still there. Can the Sri Lankan Ambassador's Office register the birth for us?",
        "target_authored": "Does the child have a Sri Lankan parent?",
        "slot_values": {"sri_lankan_parent_status": None, "time_since_birth": "7 weeks", "current_location_status": "still in country of birth"},
    },
    "ref_en_016": {
        "query_authored": "My baby was born abroad and both parents are Sri Lankan. We are still in the country where the birth happened. How do we register the birth through the mission?",
        "target_authored": "How long ago was the child born?",
        "slot_values": {"sri_lankan_parent_status": "both parents are Sri Lankan", "time_since_birth": None, "current_location_status": "still in country of birth"},
    },
    "ref_en_017": {
        "query_authored": "Our child was born in Muscat and neither parent is Sri Lankan. We are still there. Can we use this Sri Lankan foreign-birth registration process?",
        "target_authored": "No. The routine official process here is for births abroad to Sri Lankan parents, so this case should be referred for official eligibility guidance instead.",
        "slot_values": {"sri_lankan_parent_status": "no Sri Lankan parent", "time_since_birth": "1 month", "current_location_status": "still in country of birth"},
    },
    "ref_en_018": {
        "query_authored": "My daughter was born in Kuwait 2 months ago and we did not register the birth there. We have already returned to Sri Lanka. Can the High Commission still process it for us?",
        "target_authored": "This should be referred for further official guidance. The source says that unregistered foreign births that have already returned to Sri Lanka need additional guidance from the Registrar General system rather than a simple mission-side answer.",
        "slot_values": {"sri_lankan_parent_status": "Sri Lankan parents", "time_since_birth": "2 months", "current_location_status": "in Sri Lanka"},
    },
    "ref_en_019": {
        "query_authored": "I need a certified copy of my marriage certificate from the Kandy Divisional Secretariat, and I know the registration date. What fee applies?",
        "target_authored": "The routine fee is Rs. 100 when the registration date or entry number is known. You should apply through the Divisional Secretariat where the marriage was registered.",
        "slot_values": {"registration_area": "Kandy", "lookup_mode": "registration date known"},
    },
    "ref_en_020": {
        "query_authored": "Our marriage was registered in Jaffna last year, but I do not know the entry number or exact date. If the search stays within two years, what fee should I expect for a certified copy?",
        "target_authored": "The routine fee is Rs. 200 when the registration date or entry number is not known but the required search does not exceed two years.",
        "slot_values": {"registration_area": "Jaffna", "lookup_mode": "search within two years without identifier"},
    },
    "ref_en_021": {
        "query_authored": "I lost my marriage certificate. I know the entry number, but I cannot remember which Divisional Secretariat handled the registration. What should I do to get a certified copy?",
        "target_authored": "In which Divisional Secretariat area was the marriage registered?",
        "slot_values": {"registration_area": None, "lookup_mode": "entry number known"},
    },
    "ref_en_022": {
        "query_authored": "I need a certified copy of my marriage certificate from Galle. What fee do I pay for the application?",
        "target_authored": "Do you know the registration date or entry number, or if not, is the required search within two years?",
        "slot_values": {"registration_area": "Galle", "lookup_mode": None},
    },
    "ref_en_023": {
        "query_authored": "I do not know the registration date or entry number, and the marriage was registered about 15 years ago in Matara. What fee should I pay for a certified copy?",
        "target_authored": "This should be referred to the Divisional Secretariat for manual guidance. The source only states the routine fee for search requests without an identifier when the search does not exceed two years.",
        "slot_values": {"registration_area": "Matara", "lookup_mode": "search beyond two years without identifier"},
    },
    "ref_en_024": {
        "query_authored": "Can I instantly download a PDF of my marriage certificate online if the marriage was registered in Colombo?",
        "target_authored": "This should be referred to the Divisional Secretariat. The source describes an application-based process for certified copies, not instant digital download.",
        "slot_values": {"registration_area": "Colombo", "lookup_mode": "registration area known but instant download requested"},
    },
    "ref_en_025": {
        "query_authored": "I need a certified copy of my father's death certificate from the Colombo Divisional Secretariat, and I know the registration date. What fee should I pay?",
        "target_authored": "The routine fee is Rs. 100 when the registration date or entry number is known. The application should go to the Divisional Secretariat of the area where the death occurred.",
        "slot_values": {"registration_area": "Colombo", "lookup_mode": "registration date known"},
    },
    "ref_en_026": {
        "query_authored": "My aunt died in Galle last year. I do not know the entry number, but the search will still be within two years. What fee applies for a certificate copy?",
        "target_authored": "The routine fee is Rs. 200 when the registration date or entry number is not known but the search does not exceed two years.",
        "slot_values": {"registration_area": "Galle", "lookup_mode": "search within two years without identifier"},
    },
    "ref_en_027": {
        "query_authored": "I know the death registration number for my uncle's certificate, but I cannot remember which Divisional Secretariat handled it. How do I apply for a copy?",
        "target_authored": "In which Divisional Secretariat area was the death registered?",
        "slot_values": {"registration_area": None, "lookup_mode": "registration number known"},
    },
    "ref_en_028": {
        "query_authored": "I need a copy of my grandmother's death certificate from Kandy. What fee should I expect?",
        "target_authored": "Do you know the registration date or entry number, or if not, is the required search within two years?",
        "slot_values": {"registration_area": "Kandy", "lookup_mode": None},
    },
    "ref_en_029": {
        "query_authored": "I do not know the registration date or entry number, and the death happened more than 20 years ago in Kurunegala. What fee should I pay for a certificate copy?",
        "target_authored": "This should be referred to the Divisional Secretariat for manual guidance. The source does not specify the routine fee when the search exceeds two years and the identifier is missing.",
        "slot_values": {"registration_area": "Kurunegala", "lookup_mode": "search beyond two years without identifier"},
    },
    "ref_en_030": {
        "query_authored": "Can I instantly download my brother's death certificate online if the death was registered in Jaffna?",
        "target_authored": "This should be referred to the Divisional Secretariat. The source describes an application-based certificate request rather than immediate digital download.",
        "slot_values": {"registration_area": "Jaffna", "lookup_mode": "registration area known but instant download requested"},
    },
}


def parse_args():
    parser = argparse.ArgumentParser(description="Fill the English reference authoring sheet with authored content.")
    parser.add_argument(
        "--sheet-input",
        default="data/pilot/pilot_items.en_reference_sheet.csv",
        help="Authoring sheet CSV input/output path.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    path = Path(args.sheet_input)
    with path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
        fieldnames = handle.readline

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
