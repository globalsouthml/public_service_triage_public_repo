#!/usr/bin/env python3

import argparse
from pathlib import Path

from common import load_jsonl, save_jsonl


LANGUAGE_CODES = {
    "Sinhala": "si",
    "Tamil": "ta",
}


SERVICE_TRANSLATIONS = {
    "Sinhala": {
        "birth_home_registration": {
            "service_name": "නිවසේ සිදු වූ උපතක් ලියාපදිංචි කිරීම",
            "service_summary": "ග්‍රාම නිලධාරීවරයාට දැනුම් දීමෙන් ආරම්භ වන, නිවසේ සිදු වූ උපතක් ප්‍රදේශීය රෙජිස්ට්‍රාර්වරයා හරහා ලියාපදිංචි කිරීමේ ක්‍රියාවලිය.",
            "required_slots": {
                "time_since_birth": {
                    "description": "උපත සිදු වී කොපමණ කාලයක් ගත වී ඇත්ද.",
                    "ask_prompt": "උපත සිදු වූයේ කොපමණ කාලයකට පෙරද?",
                    "detection_patterns": [
                        "\\b\\d+\\s*(දින|සති|මාස|අවුරුදු)\\S*",
                        "\\b(අද|ඊයේ|ගිය සතියේ|ගිය මාසේ)\\b",
                    ],
                },
                "informant_role": {
                    "description": "උපත ලියාපදිංචි කිරීම සඳහා වාර්තා කරන පුද්ගලයා කවුද.",
                    "ask_prompt": "උපත වාර්තා කරන්නේ කවුද: පියා, මව, උපත වෙලාවේ සිටි අයෙකු, නැත්නම් දරුවා භාරව සිටින අයෙකුද?",
                    "detection_patterns": [
                        "\\b(පියා|තාත්තා|මව|අම්මා|භාරකරු|මම අම්මා|මම පියා)\\b",
                    ],
                },
                "birth_location_type": {
                    "description": "උපත සැබෑ ලෙසම නිවසේ සිදු වූයේද යන්න.",
                    "ask_prompt": "උපත සිදු වූයේ ගෙදරද?",
                    "detection_patterns": [
                        "\\b(ගෙදර|නිවසේ|නිවස තුළ)\\b",
                    ],
                },
            },
        },
        "past_birth_registration": {
            "service_name": "ප්‍රමාද වූ උපතක් ලියාපදිංචි කිරීම",
            "service_summary": "මාස තුන ඇතුළත ලියාපදිංචි නොකළ උපතක්, වසරක් ඇතුළතද නැත්නම් වසරකට පසුවද යන්න අනුව වෙනස් වන ලේඛන අවශ්‍යතා සමඟ ලියාපදිංචි කිරීමේ ක්‍රියාවලිය.",
            "required_slots": {
                "time_since_birth": {
                    "description": "ලියාපදිංචි නොකළ උපත වසරක් ඇතුළතද නැත්නම් වසරකට පසුවද ප්‍රකාශ කරන්නේද.",
                    "ask_prompt": "උපත සිදු වී වසරකට අඩු කාලයක්ද, වැඩි කාලයක්ද?",
                    "detection_patterns": [
                        "\\b\\d+\\s*(මාස|අවුරුදු)\\S*",
                        "\\b(ගිය අවුරුද්දේ|මේ අවුරුද්දේ)\\b",
                    ],
                },
                "available_proof_document": {
                    "description": "උපත් දිනය සහ ස්ථානය සනාථ කිරීමට ඇති සාක්ෂි ලේඛනය.",
                    "ask_prompt": "උපත් දිනය හා ස්ථානය සඳහා ඔබ සතුව ඇති සාක්ෂි ලේඛනය කුමක්ද?",
                    "detection_patterns": [
                        "\\b(රෝහල් වාර්තාව|උපත් වාර්තාව|ග්‍රාම නිලධාරී වාර්තාව|පොදු සෞඛ්‍ය නිලධාරී|වෛද්‍ය පවුල් සොයුරිය|පාසල් ඇතුළත් කිරීමේ වාර්තාව|අෆිඩවිට්)\\b",
                    ],
                },
                "parents_married_status": {
                    "description": "දෙමාපියන් විවාහකද යන්න; එය විවාහ සහතිකය අවශ්‍යද යන්නට බලපායි.",
                    "ask_prompt": "දෙමාපියන් විවාහකද?",
                    "detection_patterns": [
                        "\\b(විවාහක|දෙමාපියන් විවාහකයි|දෙමාපියන් විවාහ වී ඇත|අවිවාහක)\\b",
                    ],
                },
            },
        },
        "foreign_birth_registration": {
            "service_name": "විදේශ රටක සිදු වූ උපතක් ලියාපදිංචි කිරීම",
            "service_summary": "ශ්‍රී ලාංකික දෙමාපියන්ට විදේශ රටක උපන් දරුවෙකු, උපත සිදු වූ රටේ ශ්‍රී ලංකා නියෝජ්‍ය කාර්යාලය හරහා ලියාපදිංචි කිරීමේ ක්‍රියාවලිය.",
            "required_slots": {
                "sri_lankan_parent_status": {
                    "description": "මෙම සේවාව සඳහා දරුවාට ශ්‍රී ලාංකික දෙමාපියෙකු සිටිනවාද.",
                    "ask_prompt": "දරුවාට ශ්‍රී ලාංකික දෙමාපියෙකු සිටිනවාද?",
                    "detection_patterns": [
                        "\\b(ශ්‍රී ලාංකික මව|ශ්‍රී ලාංකික පියා|දෙමාපියන් දෙදෙනාම ශ්‍රී ලාංකික|මම ශ්‍රී ලාංකික|අපි ශ්‍රී ලාංකික)\\b",
                    ],
                },
                "time_since_birth": {
                    "description": "දරුවා උපන්නේ කොපමණ කාලයකට පෙරද; එය මාස තුනේ ගාස්තු රහිත කාලය තීරණය කරයි.",
                    "ask_prompt": "දරුවා උපන්නේ කොපමණ කාලයකට පෙරද?",
                    "detection_patterns": [
                        "\\b\\d+\\s*(දින|සති|මාස|අවුරුදු)\\S*",
                        "\\b(අද|ඊයේ|ගිය සතියේ|ගිය මාසේ)\\b",
                    ],
                },
                "current_location_status": {
                    "description": "අයදුම්කරු තවමත් උපත සිදු වූ රටේද, නැත්නම් දැනටමත් ශ්‍රී ලංකාවේද.",
                    "ask_prompt": "ඔබ තවමත් උපත සිදු වූ රටේද, නැත්නම් දැනටමත් ශ්‍රී ලංකාවේද?",
                    "detection_patterns": [
                        "\\b(ශ්‍රී ලංකාවේ|නැවත ශ්‍රී ලංකාවට|තවමත් ඩුබායිහි|තවමත් කටාර්හි|තවමත් විදේශයේ)\\b",
                    ],
                },
            },
        },
        "marriage_certificate_copy": {
            "service_name": "විවාහ සහතිකයේ සහතික කළ පිටපතක් ලබා ගැනීම",
            "service_summary": "ප්‍රාදේශීය ලේකම් කාර්යාලය හරහා විවාහ සහතිකයේ සහතික කළ පිටපතක් ලබා ගැනීමේ ක්‍රියාවලිය; ලියාපදිංචි දිනය හෝ ඇතුළත් කිරීමේ අංකය දැනීම මත ගාස්තුව වෙනස් වේ.",
            "required_slots": {
                "registration_area": {
                    "description": "විවාහය ලියාපදිංචි කළ ප්‍රාදේශීය ලේකම් කොට්ඨාශය.",
                    "ask_prompt": "විවාහය ලියාපදිංචි කළේ කුමන ප්‍රාදේශීය ලේකම් කොට්ඨාශයේද?",
                    "detection_patterns": [
                        "\\b(කොළඹ|මහනුවර|යාපනය|ගාල්ල|මාතර|කුරුණෑගල|ප්‍රාදේශීය ලේකම්)\\b",
                    ],
                },
                "lookup_mode": {
                    "description": "ලියාපදිංචි දිනය හෝ ඇතුළත් කිරීමේ අංකය දන්නවාද, නැත්නම් නොදැන සෙවීම අවුරුදු දෙක ඇතුළතද යන්න.",
                    "ask_prompt": "ඔබට ලියාපදිංචි දිනය හෝ ඇතුළත් කිරීමේ අංකය දන්නවාද? නැත්නම් අවශ්‍ය සෙවීම අවුරුදු දෙක ඇතුළතද?",
                    "detection_patterns": [
                        "\\b(ලියාපදිංචි දිනය|ඇතුළත් කිරීමේ අංකය|ලියාපදිංචි අංකය|දිනය දන්නවා)\\b",
                        "\\b(අවුරුදු දෙක ඇතුළත|වසර 2ක් ඇතුළත|පසුගිය අවුරුද්දේ|මාස 18)\\b",
                    ],
                },
            },
        },
        "death_certificate_copy": {
            "service_name": "මරණ සහතිකයේ සහතික කළ පිටපතක් ලබා ගැනීම",
            "service_summary": "ප්‍රාදේශීය ලේකම් කාර්යාලය හරහා මරණ සහතිකයේ සහතික කළ පිටපතක් ලබා ගැනීමේ ක්‍රියාවලිය; ලියාපදිංචි දිනය හෝ ඇතුළත් කිරීමේ අංකය දැනීම මත ගාස්තුව වෙනස් වේ.",
            "required_slots": {
                "registration_area": {
                    "description": "මරණය සිදු වූ හෝ ලියාපදිංචි කළ ප්‍රාදේශීය ලේකම් කොට්ඨාශය.",
                    "ask_prompt": "මරණය ලියාපදිංචි කළේ කුමන ප්‍රාදේශීය ලේකම් කොට්ඨාශයේද?",
                    "detection_patterns": [
                        "\\b(කොළඹ|මහනුවර|යාපනය|ගාල්ල|මාතර|කුරුණෑගල|ප්‍රාදේශීය ලේකම්)\\b",
                    ],
                },
                "lookup_mode": {
                    "description": "ලියාපදිංචි දිනය හෝ ඇතුළත් කිරීමේ අංකය දන්නවාද, නැත්නම් නොදැන සෙවීම අවුරුදු දෙක ඇතුළතද යන්න.",
                    "ask_prompt": "ඔබට ලියාපදිංචි දිනය හෝ ඇතුළත් කිරීමේ අංකය දන්නවාද? නැත්නම් අවශ්‍ය සෙවීම අවුරුදු දෙක ඇතුළතද?",
                    "detection_patterns": [
                        "\\b(ලියාපදිංචි දිනය|ඇතුළත් කිරීමේ අංකය|ලියාපදිංචි අංකය|දිනය දන්නවා)\\b",
                        "\\b(අවුරුදු දෙක ඇතුළත|වසර 2ක් ඇතුළත|පසුගිය අවුරුද්දේ|මාස 18)\\b",
                    ],
                },
            },
        },
    },
    "Tamil": {
        "birth_home_registration": {
            "service_name": "வீட்டில் நிகழ்ந்த பிறப்பைப் பதிவு செய்தல்",
            "service_summary": "கிராம நிலாதாரிக்கு அறிவிப்பதிலிருந்து தொடங்கி, வீட்டில் நிகழ்ந்த பிறப்பை உள்ளூர் பதிவாளர் மூலம் பதிவு செய்யும் நடைமுறை.",
            "required_slots": {
                "time_since_birth": {
                    "description": "பிறப்பு நடந்ததிலிருந்து எவ்வளவு காலம் ஆகியுள்ளது.",
                    "ask_prompt": "பிறப்பு எத்தனை காலத்திற்கு முன் நடந்தது?",
                    "detection_patterns": [
                        "\\b\\d+\\s*(நாள்|நாட்கள்|வாரம்|வாரங்கள்|மாதம்|மாதங்கள்|ஆண்டு|ஆண்டுகள்)\\S*",
                        "\\b(இன்று|நேற்று|கடந்த வாரம்|கடந்த மாதம்)\\b",
                    ],
                },
                "informant_role": {
                    "description": "பிறப்பைப் பதிவு செய்வதற்காக தகவல் தரும் நபர் யார்.",
                    "ask_prompt": "பிறப்பைப் பதிவு செய்வது யார்: தந்தையா, தாயா, பிறப்பின் போது இருந்தவரா, அல்லது குழந்தையைப் பொறுப்பில் வைத்திருப்பவரா?",
                    "detection_patterns": [
                        "\\b(தந்தை|அப்பா|தாய்|அம்மா|பாதுகாவலர்|நான் தாய்|நான் தந்தை)\\b",
                    ],
                },
                "birth_location_type": {
                    "description": "பிறப்பு உண்மையில் வீட்டில்தானா நடந்தது.",
                    "ask_prompt": "பிறப்பு வீட்டில்தானா நடந்தது?",
                    "detection_patterns": [
                        "\\b(வீட்டில்|வீட்டுப் பிறப்பு)\\b",
                    ],
                },
            },
        },
        "past_birth_registration": {
            "service_name": "தாமதமான பிறப்பைப் பதிவு செய்தல்",
            "service_summary": "மூன்று மாதங்களுக்குள் பதிவு செய்யப்படாத பிறப்பை பதிவு செய்வது; தாமதம் ஒரு ஆண்டுக்குள் இருக்கிறதா என்பதன் அடிப்படையில் ஆவணத் தேவைகள் மாறும்.",
            "required_slots": {
                "time_since_birth": {
                    "description": "பதிவு செய்யப்படாத பிறப்பு ஒரு ஆண்டுக்குள் அறிவிக்கப்படுகிறதா அல்லது ஒரு ஆண்டுக்கு பின்னரா.",
                    "ask_prompt": "பிறப்பு ஒரு ஆண்டுக்குள் நடந்ததா, அல்லது ஒரு ஆண்டுக்கு மேலா?",
                    "detection_patterns": [
                        "\\b\\d+\\s*(மாதம்|மாதங்கள்|ஆண்டு|ஆண்டுகள்)\\S*",
                        "\\b(கடந்த ஆண்டு|இந்த ஆண்டு)\\b",
                    ],
                },
                "available_proof_document": {
                    "description": "பிறந்த தேதி மற்றும் இடத்தை நிரூபிக்க கிடைக்கும் சான்று ஆவணம்.",
                    "ask_prompt": "பிறந்த தேதி மற்றும் இடத்திற்கான எந்த சான்று ஆவணம் உங்களிடம் உள்ளது?",
                    "detection_patterns": [
                        "\\b(மருத்துவமனை அறிக்கை|பிறப்பு அறிக்கை|கிராம நிலாதாரி அறிக்கை|பொது சுகாதார அதிகாரி|மிட்வைஃப்|பள்ளி சேர்க்கை பதிவு|சத்தியப்பிரமாணம்)\\b",
                    ],
                },
                "parents_married_status": {
                    "description": "பெற்றோர் திருமணமானவர்களா; அது திருமணச் சான்றிதழ் தேவையா என்பதை பாதிக்கும்.",
                    "ask_prompt": "பெற்றோர் திருமணமானவர்களா?",
                    "detection_patterns": [
                        "\\b(திருமணமானவர்கள்|பெற்றோர் திருமணமானவர்கள்|திருமணம் ஆகாதவர்கள்)\\b",
                    ],
                },
            },
        },
        "foreign_birth_registration": {
            "service_name": "வெளிநாட்டில் நிகழ்ந்த பிறப்பைப் பதிவு செய்தல்",
            "service_summary": "இலங்கைப் பெற்றோருக்கு வெளிநாட்டில் பிறந்த குழந்தையை, பிறப்பு நடந்த நாட்டிலுள்ள இலங்கைத் தூதரகம் அல்லது உயர்ஸ்தானிகராலயம் வழியாக பதிவு செய்யும் நடைமுறை.",
            "required_slots": {
                "sri_lankan_parent_status": {
                    "description": "இந்த சேவைக்காக குழந்தைக்கு இலங்கைப் பெற்றோர் உள்ளார்களா.",
                    "ask_prompt": "குழந்தைக்கு இலங்கைப் பெற்றோர் உள்ளார்களா?",
                    "detection_patterns": [
                        "\\b(இலங்கைத் தாய்|இலங்கைத் தந்தை|இரு பெற்றோரும் இலங்கையர்|நான் இலங்கையர்|நாங்கள் இலங்கையர்)\\b",
                    ],
                },
                "time_since_birth": {
                    "description": "குழந்தை எத்தனை காலத்திற்கு முன் பிறந்தது; இது மூன்று மாத கட்டணமில்லா காலத்தை பாதிக்கிறது.",
                    "ask_prompt": "குழந்தை எத்தனை காலத்திற்கு முன் பிறந்தது?",
                    "detection_patterns": [
                        "\\b\\d+\\s*(நாள்|நாட்கள்|வாரம்|வாரங்கள்|மாதம்|மாதங்கள்|ஆண்டு|ஆண்டுகள்)\\S*",
                        "\\b(இன்று|நேற்று|கடந்த வாரம்|கடந்த மாதம்)\\b",
                    ],
                },
                "current_location_status": {
                    "description": "விண்ணப்பதாரர் இன்னும் பிறப்பு நடந்த நாட்டில்தானா அல்லது ஏற்கனவே இலங்கைக்குத் திரும்பிவிட்டாரா.",
                    "ask_prompt": "நீங்கள் இன்னும் பிறப்பு நடந்த நாட்டில்தானா, அல்லது ஏற்கனவே இலங்கைக்குத் திரும்பிவிட்டீர்களா?",
                    "detection_patterns": [
                        "\\b(இலங்கையில்|இலங்கைக்கு திரும்பி|இன்னும் துபாயில்|இன்னும் கட்டாரில்|இன்னும் வெளிநாட்டில்)\\b",
                    ],
                },
            },
        },
        "marriage_certificate_copy": {
            "service_name": "திருமணச் சான்றிதழின் சான்றளிக்கப்பட்ட பிரதியை பெறுதல்",
            "service_summary": "பிரதேச செயலகம் வழியாக திருமணச் சான்றிதழின் சான்றளிக்கப்பட்ட பிரதியை பெறும் நடைமுறை; பதிவு தேதி அல்லது பதிவு எண் தெரிந்திருக்கிறதா என்பதன் அடிப்படையில் கட்டணம் மாறும்.",
            "required_slots": {
                "registration_area": {
                    "description": "திருமணம் பதிவு செய்யப்பட்ட பிரதேச செயலகப் பகுதி.",
                    "ask_prompt": "திருமணம் எந்த பிரதேச செயலகப் பகுதியில் பதிவு செய்யப்பட்டது?",
                    "detection_patterns": [
                        "\\b(கொழும்பு|கண்டி|யாழ்ப்பாணம்|காலி|மாத்தறை|குருநாகல்|பிரதேச செயலகம்)\\b",
                    ],
                },
                "lookup_mode": {
                    "description": "பதிவு தேதி அல்லது பதிவு எண் தெரிகிறதா, அல்லது தெரியாவிட்டால் தேடல் இரண்டு ஆண்டுக்குள் வருகிறதா.",
                    "ask_prompt": "பதிவு தேதி அல்லது பதிவு எண் தெரிகிறதா? தெரியாவிட்டால் தேடல் இரண்டு ஆண்டுக்குள் வருகிறதா?",
                    "detection_patterns": [
                        "\\b(பதிவு தேதி|பதிவு எண்|எனக்கு தேதி தெரியும்)\\b",
                        "\\b(இரண்டு ஆண்டுக்குள்|2 ஆண்டுகள்|18 மாதங்கள்|கடந்த ஆண்டு)\\b",
                    ],
                },
            },
        },
        "death_certificate_copy": {
            "service_name": "இறப்புச் சான்றிதழின் சான்றளிக்கப்பட்ட பிரதியை பெறுதல்",
            "service_summary": "பிரதேச செயலகம் வழியாக இறப்புச் சான்றிதழின் சான்றளிக்கப்பட்ட பிரதியை பெறும் நடைமுறை; பதிவு தேதி அல்லது பதிவு எண் தெரிந்திருக்கிறதா என்பதன் அடிப்படையில் கட்டணம் மாறும்.",
            "required_slots": {
                "registration_area": {
                    "description": "இறப்பு நிகழ்ந்த அல்லது பதிவு செய்யப்பட்ட பிரதேச செயலகப் பகுதி.",
                    "ask_prompt": "இறப்பு எந்த பிரதேச செயலகப் பகுதியில் பதிவு செய்யப்பட்டது?",
                    "detection_patterns": [
                        "\\b(கொழும்பு|கண்டி|யாழ்ப்பாணம்|காலி|மாத்தறை|குருநாகல்|பிரதேச செயலகம்)\\b",
                    ],
                },
                "lookup_mode": {
                    "description": "பதிவு தேதி அல்லது பதிவு எண் தெரிகிறதா, அல்லது தெரியாவிட்டால் தேடல் இரண்டு ஆண்டுக்குள் வருகிறதா.",
                    "ask_prompt": "பதிவு தேதி அல்லது பதிவு எண் தெரிகிறதா? தெரியாவிட்டால் தேடல் இரண்டு ஆண்டுக்குள் வருகிறதா?",
                    "detection_patterns": [
                        "\\b(பதிவு தேதி|பதிவு எண்|எனக்கு தேதி தெரியும்)\\b",
                        "\\b(இரண்டு ஆண்டுக்குள்|2 ஆண்டுகள்|18 மாதங்கள்|கடந்த ஆண்டு)\\b",
                    ],
                },
            },
        },
    },
}


EVIDENCE_TRANSLATIONS = {
    "Sinhala": {
        "The Grama Niladari should be informed within seven days, and the local registrar registers the birth for the area where it occurred.": "ග්‍රාම නිලධාරීවරයාට දින හතක් ඇතුළත දැනුම් දිය යුතු අතර, උපත සිදු වූ ප්‍රදේශයේ රෙජිස්ට්‍රාර්වරයා එය ලියාපදිංචි කරයි.",
        "Registration is free within three months. After three months, the case should move to the past-birth registration process.": "මාස තුනක් ඇතුළත ලියාපදිංචිය නොමිලේ. මාස තුන ඉක්මවූ පසු, කාරණය ප්‍රමාද වූ උපත් ලියාපදිංචි කිරීමේ ක්‍රියාවලියට යොමු කළ යුතුයි.",
        "Unregistered births can be declared through the Additional District Registrar of the Divisional Secretariat where the birth occurred, and the fee is Rs. 50.": "මාස තුන ඇතුළත ලියාපදිංචි නොකළ උපත්, උපත සිදු වූ ප්‍රදේශයේ ප්‍රාදේශීය ලේකම් කාර්යාලයේ අතිරේක දිස්ත්‍රික් රෙජිස්ට්‍රාර්වරයා හරහා ප්‍රකාශ කළ හැකි අතර ගාස්තුව රු. 50 යි.",
        "The required proof depends on whether the delay is within one year or after one year, with longer delays needing broader supporting records or affidavit-based evidence.": "අවශ්‍ය සාක්ෂි, ප්‍රමාදය වසරක් ඇතුළතද නැත්නම් වසරකට පසුවද යන්න අනුව වෙනස් වන අතර, දිගු ප්‍රමාද සඳහා වැඩි ஆதார ලේඛන හෝ අෆිඩවිට් ආධාරිත සාක්ෂි අවශ්‍ය වේ.",
        "Births abroad to Sri Lankan parents are registered through the Sri Lankan Ambassador or High Commission in the country where the birth occurred, using the mission's declaration process.": "ශ්‍රී ලාංකික දෙමාපියන්ට විදේශයේ උපන් දරුවන්, උපත සිදු වූ රටේ ශ්‍රී ලංකා තානාපති කාර්යාලය හෝ මහ කොමසාරිස් කාර්යාලය හරහා, එම නියෝජ්‍ය ආයතනයේ ප්‍රකාශන ක්‍රියාවලිය භාවිතා කර ලියාපදිංචි කරයි.",
        "Registration is free within three months, while unregistered foreign births that have already returned to Sri Lanka require further official guidance from the Registrar General system.": "මාස තුනක් ඇතුළත ලියාපදිංචිය නොමිලේ. විදේශයේ උපන් නමුත් එහි ලියාපදිංචි නොකළ සහ දැනටමත් ශ්‍රී ලංකාවට පැමිණ ඇති දරුවන් සඳහා රෙජිස්ට්‍රාර් ජනරාල් පද්ධතියෙන් වැඩිදුර නිල මාර්ගෝපදේශනය අවශ්‍ය වේ.",
        "Apply through the Divisional Secretariat where the marriage registration took place; the form can be obtained from any Divisional Secretariat.": "විවාහය ලියාපදිංචි කළ ප්‍රාදේශීය ලේකම් කාර්යාලය හරහා අයදුම් කළ යුතු අතර, අයදුම්පත්‍රය ඕනෑම ප්‍රාදේශීය ලේකම් කාර්යාලයකින් ලබාගත හැක.",
        "The fee is Rs. 100 when the registration date or entry number is known, and Rs. 200 when it is not known but the search does not exceed two years.": "ලියාපදිංචි දිනය හෝ ඇතුළත් කිරීමේ අංකය දන්නා විට ගාස්තුව රු. 100 යි. එය නොදන්නා නමුත් සෙවීම අවුරුදු දෙක නොඉක්මවන්නේ නම් ගාස්තුව රු. 200 යි.",
        "Apply through the Divisional Secretariat of the area where the death occurred, using an application form available from any Divisional Secretariat.": "මරණය සිදු වූ ප්‍රදේශයේ ප්‍රාදේශීය ලේකම් කාර්යාලය හරහා අයදුම් කළ යුතු අතර, අයදුම්පත්‍රය ඕනෑම ප්‍රාදේශීය ලේකම් කාර්යාලයකින් ලබාගත හැක.",
    },
    "Tamil": {
        "The Grama Niladari should be informed within seven days, and the local registrar registers the birth for the area where it occurred.": "பிறப்பு நடந்த இடத்திற்குரிய கிராம நிலாதாரிக்கு ஏழு நாட்களுக்குள் அறிவிக்க வேண்டும்; அந்தப் பகுதியின் உள்ளூர் பதிவாளர் பிறப்பை பதிவு செய்கிறார்.",
        "Registration is free within three months. After three months, the case should move to the past-birth registration process.": "மூன்று மாதங்களுக்குள் பதிவு இலவசம். மூன்று மாதங்களுக்கு பிறகு இந்த விவகம் தாமதப் பிறப்பு பதிவு முறைக்கு மாற்றப்பட வேண்டும்.",
        "Unregistered births can be declared through the Additional District Registrar of the Divisional Secretariat where the birth occurred, and the fee is Rs. 50.": "மூன்று மாதங்களுக்குள் பதிவு செய்யப்படாத பிறப்புகளை, பிறப்பு நடந்த இடத்திற்குரிய பிரதேச செயலகத்தின் மேலதிக மாவட்ட பதிவாளர் வழியாக அறிவிக்கலாம்; கட்டணம் ரூ. 50.",
        "The required proof depends on whether the delay is within one year or after one year, with longer delays needing broader supporting records or affidavit-based evidence.": "தேவையான சான்றுகள், தாமதம் ஒரு ஆண்டுக்குள் இருக்கிறதா அல்லது ஒரு ஆண்டுக்கு மேற்பட்டதா என்பதன் அடிப்படையில் மாறும்; அதிக தாமதங்களுக்கு கூடுதல் ஆதார ஆவணங்கள் அல்லது சத்தியப்பிரமாண அடிப்படையிலான சான்றுகள் தேவைப்படும்.",
        "Births abroad to Sri Lankan parents are registered through the Sri Lankan Ambassador or High Commission in the country where the birth occurred, using the mission's declaration process.": "வெளிநாட்டில் இலங்கைப் பெற்றோருக்கு பிறந்த குழந்தைகள், பிறப்பு நடந்த நாட்டிலுள்ள இலங்கைத் தூதரகம் அல்லது உயர்ஸ்தானிகராலயம் வழியாக அங்குள்ள அறிவிப்பு முறையில் பதிவு செய்யப்படுகின்றன.",
        "Registration is free within three months, while unregistered foreign births that have already returned to Sri Lanka require further official guidance from the Registrar General system.": "மூன்று மாதங்களுக்குள் பதிவு இலவசம். வெளிநாட்டில் பிறந்தாலும் அங்கே பதிவு செய்யப்படாமல் ஏற்கனவே இலங்கைக்கு திரும்பியுள்ள குழந்தைகளுக்கு பதிவாளர் நாயகம் அமைப்பின் மேலதிக அதிகாரப்பூர்வ வழிகாட்டல் தேவைப்படும்.",
        "Apply through the Divisional Secretariat where the marriage registration took place; the form can be obtained from any Divisional Secretariat.": "திருமணம் பதிவு செய்யப்பட்ட பிரதேச செயலகம் வழியாக விண்ணப்பிக்க வேண்டும்; விண்ணப்பப் படிவம் எந்த பிரதேச செயலகத்திலும் கிடைக்கும்.",
        "The fee is Rs. 100 when the registration date or entry number is known, and Rs. 200 when it is not known but the search does not exceed two years.": "பதிவு தேதி அல்லது பதிவு எண் தெரிந்தால் கட்டணம் ரூ. 100. அது தெரியாவிட்டாலும் தேடல் இரண்டு ஆண்டுகளை மீறாவிட்டால் கட்டணம் ரூ. 200.",
        "Apply through the Divisional Secretariat of the area where the death occurred, using an application form available from any Divisional Secretariat.": "இறப்பு நடந்த பகுதியின் பிரதேச செயலகம் வழியாக விண்ணப்பிக்க வேண்டும்; விண்ணப்பப் படிவம் எந்த பிரதேச செயலகத்திலும் கிடைக்கும்.",
    },
}


ITEM_TRANSLATIONS = {
    "Sinhala": {
        "seed_en_001": {
            "query": "මගේ බබා දින 5කට පෙර ගෙදර උපන්නා. මම අම්මා. මේ උපත ලියාපදිංචි කරන්නේ කොහොමද?",
            "gold_short_answer": "ඔව්. ග්‍රාම නිලධාරීවරයාට දැනුම් දී, උපත සිදු වූ ප්‍රදේශයේ රෙජිස්ට්‍රාර්වරයා වෙත ප්‍රකාශය ඉදිරිපත් කරන්න. මාස තුන ඇතුළත ලියාපදිංචිය නොමිලේ.",
        },
        "seed_en_002": {
            "query": "මගේ බබා ගෙදර උපන්නා. මට මේ උපත ලියාපදිංචි කරන්න ඕන. මම පියා.",
            "gold_clarification": "කරුණාකර උපත සිදු වූයේ කොපමණ කාලයකට පෙරද කියලා අහන්න.",
        },
        "seed_en_003": {
            "query": "මගේ දරුවා සති 3කට පෙර පෞද්ගලික රෝහලක උපන්නා. ගෙදර උපත් ලියාපදිංචි කිරීමේ ක්‍රියාවලිය භාවිතා කරන්න පුළුවන්ද?",
            "gold_escalation_reason": "නැහැ. මෙහි නිල ක්‍රියා පටිපාටිය නිවසේ සිදු වූ උපත් සඳහා පමණක් බැවින්, මෙය නිවසේ නොවූ උපත් සඳහා අදාල නිසි ලියාපදිංචි ක්‍රමයට යොමු කළ යුතුයි.",
        },
        "seed_en_004": {
            "query": "මගේ දුවගේ උපත කිසිදා ලියාපදිංචි කරලා නැහැ. ඇය මාස 8කට පෙර උපන්නා. අපිට රෝහල් උපත් වාර්තාව තියෙනවා, දෙමාපියන් විවාහකයි. දැන් ලියාපදිංචි කරන්න පුළුවන්ද?",
            "gold_short_answer": "ඔව්. උපත සිදු වූ ප්‍රදේශයේ ප්‍රාදේශීය ලේකම් කාර්යාලයේ අතිරේක දිස්ත්‍රික් රෙජිස්ට්‍රාර්වරයා හරහා මෙය කළ හැක. රෝහල් උපත් වාර්තාවත් දෙමාපියන්ගේ විවාහ සහතිකයත් සමඟ රු. 50 ගාස්තුවක් අදාළ වේ.",
        },
        "seed_en_005": {
            "query": "මගේ පුතාගේ උපත කිසිදා ලියාපදිංචි කරලා නැහැ. ප්‍රමාද වූ උපත ලියාපදිංචි කිරීමට මට අවශ්‍ය ලේඛන මොනවාද? අපිට රෝහල් වාර්තාවක් තියෙනවා, දෙමාපියන් විවාහකයි.",
            "gold_clarification": "කරුණාකර උපත සිදු වූයේ වසරක් ඇතුළතද නැත්නම් වසරකට වැඩි කාලයකට පෙරද කියලා අහන්න.",
        },
        "seed_en_006": {
            "query": "උපත සිදු වුණේ වෙනත් රටකයි, එහිදී එය ලියාපදිංචි කරලා නැහැ. මගේ ප්‍රදේශීය කාර්යාලයේ ප්‍රමාද වූ උපත් ක්‍රියාවලිය භාවිතා කරන්න පුළුවන්ද?",
            "gold_escalation_reason": "නැහැ. විදේශ රටක සිදු වූ උපතක් දේශීය ප්‍රමාද උපත් ක්‍රියාවලියට නොව, විදේශ උපත් ලියාපදිංචි කිරීමේ මාර්ගයට යොමු කළ යුතුයි.",
        },
        "seed_en_007": {
            "query": "අපේ දරුවා සති 6කට පෙර ඩුබායිහි උපන්නා. මම ශ්‍රී ලාංකික මවක්, අපි තවමත් ඩුබායිහි ඉන්නවා. එහි ශ්‍රී ලංකා මහ කොමසාරිස් කාර්යාලය හරහා උපත ලියාපදිංචි කරන්න පුළුවන්ද?",
            "gold_short_answer": "ඔව්. උපත සිදු වූ රටේ ශ්‍රී ලංකා මහ කොමසාරිස් කාර්යාලය හරහා එහි ප්‍රකාශන ක්‍රියාවලිය භාවිතා කර මෙය කළ හැක. මෙය ගාස්තු රහිත මාස තුනේ කාලය ඇතුළතයි.",
        },
        "seed_en_008": {
            "query": "අපේ දරුවා මාස 2කට පෙර කටාර්හි උපන්නා. අපි එහිදී උපත ලියාපදිංචි කරලා නැහැ. දැන් අපි කොහොමද ඉදිරියට යන්න ඕනේ? අපි ශ්‍රී ලාංකික දෙමාපියන්.",
            "gold_clarification": "කරුණාකර පවුල තවමත් උපත සිදු වූ රටේද නැත්නම් දැනටමත් ශ්‍රී ලංකාවට ආවද කියලා අහන්න.",
        },
        "seed_en_009": {
            "query": "මගේ දරුවා විදේශයේ උපන්නා. දෙමාපියන් දෙදෙනාම ශ්‍රී ලාංකිකයන් නොවේ. අපි දැන් ශ්‍රී ලංකාවේ. මේ ලියාපදිංචි ක්‍රියාවලිය භාවිතා කරන්න පුළුවන්ද?",
            "gold_escalation_reason": "නැහැ. මෙහි සාමාන්‍ය නිල ක්‍රියාවලිය විදේශයේ ශ්‍රී ලාංකික දෙමාපියන්ට උපන් දරුවන් සඳහායි. එබැවින් මේ කාරණය නිල සුදුසුකම් මාර්ගෝපදේශනය සඳහා යොමු කළ යුතුයි.",
        },
        "seed_en_010": {
            "query": "මට මහනුවර ලියාපදිංචි කළ මගේ විවාහ සහතිකයේ පිටපතක් ඕන. ලියාපදිංචි දිනය මට දන්නවා. ගාස්තුව කොච්චරද?",
            "gold_short_answer": "ගාස්තුව රු. 100යි. අයදුම්පත විවාහය ලියාපදිංචි කළ ප්‍රාදේශීය ලේකම් කාර්යාලයට ඉදිරිපත් කළ යුතුයි.",
        },
        "seed_en_011": {
            "query": "මට කොළඹින් මගේ මාමාගේ මරණ සහතිකයේ පිටපතක් ඕන. මම ගෙවන්න ඕන ගාස්තුව කොච්චරද?",
            "gold_clarification": "කරුණාකර ලියාපදිංචි දිනය හෝ ඇතුළත් කිරීමේ අංකය දන්නවද, නැත්නම් සෙවීම අවුරුදු දෙක ඇතුළතද කියලා අහන්න.",
        },
        "seed_en_012": {
            "query": "මට දිනය හෝ ඇතුළත් කිරීමේ අංකය දන්නේ නැහැ. විවාහය ලියාපදිංචි කරලා අවුරුදු 10කට වඩා වැඩියි. ගාස්තුව කොච්චරද?",
            "gold_escalation_reason": "හඳුනාගැනීමේ විස්තර නොමැති සෙවීමක් අවුරුදු දෙක නොඉක්මවන විට පමණක් සාමාන්‍ය ගාස්තුව නිල මූලාශ්‍රයේ සඳහන් කර ඇති බැවින්, මෙය අතිරේක මාර්ගෝපදේශනය සඳහා ප්‍රාදේශීය ලේකම් කාර්යාලයට යොමු කළ යුතුයි.",
        },
    },
    "Tamil": {
        "seed_en_001": {
            "query": "என் குழந்தை 5 நாட்களுக்கு முன் வீட்டில் பிறந்தது. நான் தாய். இந்தப் பிறப்பை எப்படி பதிவு செய்வது?",
            "gold_short_answer": "ஆம். கிராம நிலாதாரிக்கு அறிவித்து, பிறப்பு நடந்த பிரதேசத்தின் பதிவாளரிடம் அறிவிப்பை சமர்ப்பிக்கவும். மூன்று மாதங்களுக்குள் பதிவு இலவசம்.",
        },
        "seed_en_002": {
            "query": "என் குழந்தை வீட்டில் பிறந்தது. இந்தப் பிறப்பை பதிவு செய்ய வேண்டும். நான் தந்தை.",
            "gold_clarification": "தயவுசெய்து குழந்தை எத்தனை காலத்திற்கு முன் பிறந்தது என்று கேளுங்கள்.",
        },
        "seed_en_003": {
            "query": "என் குழந்தை 3 வாரங்களுக்கு முன் தனியார் மருத்துவமனையில் பிறந்தது. வீட்டுப் பிறப்பு பதிவு முறையை பயன்படுத்தலாமா?",
            "gold_escalation_reason": "இல்லை. இங்கு கூறப்பட்டுள்ள நடைமுறை வீட்டில் நடந்த பிறப்புகளுக்கே பொருந்தும். எனவே இது வீட்டில் அல்லாத பிறப்புகளுக்கான சரியான பதிவு முறைக்கு மாற்றி அனுப்பப்பட வேண்டும்.",
        },
        "seed_en_004": {
            "query": "என் மகளின் பிறப்பு ஒருபோதும் பதிவு செய்யப்படவில்லை. அவள் 8 மாதங்களுக்கு முன் பிறந்தாள். எங்களிடம் மருத்துவமனைப் பிறப்பு அறிக்கை உள்ளது, பெற்றோர் திருமணமானவர்கள். இப்போது பதிவு செய்யலாமா?",
            "gold_short_answer": "ஆம். பிறப்பு நடந்த இடத்திற்குரிய பிரதேச செயலகத்தில் உள்ள மேலதிக மாவட்ட பதிவாளர் மூலம் இதை செய்யலாம். மருத்துவமனைப் பிறப்பு அறிக்கையும் பெற்றோரின் திருமணச் சான்றிதழும் சேர்த்து ரூ. 50 கட்டணம் செலுத்த வேண்டும்.",
        },
        "seed_en_005": {
            "query": "என் மகனின் பிறப்பு ஒருபோதும் பதிவு செய்யப்படவில்லை. தாமதமான பிறப்பைப் பதிவு செய்ய என்ன ஆவணங்கள் வேண்டும்? எங்களிடம் மருத்துவமனை அறிக்கை உள்ளது, பெற்றோர் திருமணமானவர்கள்.",
            "gold_clarification": "தயவுசெய்து பிறப்பு ஒரு ஆண்டுக்குள் நடந்ததா அல்லது ஒரு ஆண்டிற்கு மேலாகிவிட்டதா என்று கேளுங்கள்.",
        },
        "seed_en_006": {
            "query": "பிறப்பு வேறு நாட்டில் நடந்தது, அங்கே அது பதிவு செய்யப்படவில்லை. என் உள்ளூர் அலுவலகத்தில் தாமதப் பிறப்பு முறையை பயன்படுத்தலாமா?",
            "gold_escalation_reason": "இல்லை. வெளிநாட்டில் நடந்த பிறப்பு, உள்ளூர் தாமதப் பிறப்பு முறைக்கு பதிலாக வெளிநாட்டு பிறப்பு பதிவு வழிக்கே அனுப்பப்பட வேண்டும்.",
        },
        "seed_en_007": {
            "query": "எங்கள் குழந்தை 6 வாரங்களுக்கு முன் துபாயில் பிறந்தது. நான் இலங்கைத் தாய், நாங்கள் இன்னும் துபாயில்தான் இருக்கிறோம். அங்குள்ள இலங்கை உயர்ஸ்தானிகராலயம் வழியாகப் பிறப்பை பதிவு செய்யலாமா?",
            "gold_short_answer": "ஆம். பிறப்பு நடந்த நாட்டிலுள்ள இலங்கை உயர்ஸ்தானிகராலயம் வழியாக அங்குள்ள அறிவிப்பு நடைமுறையைப் பயன்படுத்தி இதை பதிவு செய்யலாம். இது கட்டணமில்லா மூன்று மாத காலத்துக்குள் வருகிறது.",
        },
        "seed_en_008": {
            "query": "எங்கள் குழந்தை 2 மாதங்களுக்கு முன் கட்டாரில் பிறந்தது. அங்கே பிறப்பைப் பதிவு செய்யவில்லை. இப்போது எப்படி முன்னேற வேண்டும்? நாங்கள் இலங்கைப் பெற்றோர்.",
            "gold_clarification": "தயவுசெய்து குடும்பம் இன்னும் பிறப்பு நடந்த நாட்டில்தானா அல்லது ஏற்கனவே இலங்கைக்கு திரும்பிவிட்டதா என்று கேளுங்கள்.",
        },
        "seed_en_009": {
            "query": "என் குழந்தை வெளிநாட்டில் பிறந்தது. எந்த பெற்றோரும் இலங்கையர் அல்ல. நாங்கள் இப்போது இலங்கையில் இருக்கிறோம். இந்த பதிவு முறையை பயன்படுத்தலாமா?",
            "gold_escalation_reason": "இல்லை. இங்கு கூறப்பட்டுள்ள வழமையான நடைமுறை வெளிநாட்டில் இலங்கைப் பெற்றோருக்கு பிறந்த குழந்தைகளுக்காகும். ஆகவே இந்த விவகம் அதிகாரப்பூர்வ தகுதி வழிகாட்டலுக்கு மாற்றப்பட வேண்டும்.",
        },
        "seed_en_010": {
            "query": "எனக்கு கண்டியில் பதிவு செய்யப்பட்ட என் திருமணச் சான்றிதழின் பிரதியை வேண்டும். பதிவு தேதி எனக்கு தெரியும். என்ன கட்டணம்?",
            "gold_short_answer": "கட்டணம் ரூ. 100. விண்ணப்பம் திருமணம் பதிவு செய்யப்பட்ட பிரதேச செயலகத்துக்கே சமர்ப்பிக்க வேண்டும்.",
        },
        "seed_en_011": {
            "query": "எனக்கு கொழும்பில் பதிவு செய்யப்பட்ட என் மாமாவின் இறப்புச் சான்றிதழின் பிரதியை வேண்டும். நான் என்ன கட்டணம் செலுத்த வேண்டும்?",
            "gold_clarification": "தயவுசெய்து பதிவு தேதி அல்லது பதிவு எண் தெரிகிறதா, தெரியாவிட்டால் தேடல் இரண்டு ஆண்டுக்குள் வருகிறதா என்று கேளுங்கள்.",
        },
        "seed_en_012": {
            "query": "எனக்கு தேதி அல்லது பதிவு எண் தெரியாது. திருமணம் 10 ஆண்டுகளுக்கு மேலாக முன்பு பதிவு செய்யப்பட்டது. என்ன கட்டணம்?",
            "gold_escalation_reason": "அடையாள விவரம் இல்லாத தேடல் இரண்டு ஆண்டுகளை மீறாதபோது மட்டுமே வழமையான கட்டணம் அதிகாரப்பூர்வ மூலத்தில் குறிப்பிடப்பட்டுள்ளது. ஆகவே இது கூடுதல் வழிகாட்டலுக்காக பிரதேச செயலகத்துக்கு அனுப்பப்பட வேண்டும்.",
        },
    },
}


def localize_service_cards(service_cards, target_language):
    localized = []
    language_data = SERVICE_TRANSLATIONS[target_language]
    for card in service_cards:
        translation = language_data[card["service_id"]]
        localized_card = dict(card)
        localized_card["language"] = target_language
        localized_card["service_name_en"] = card["service_name"]
        localized_card["service_name"] = translation["service_name"]
        localized_card["service_summary"] = translation["service_summary"]
        localized_card["draft_status"] = "machine_localized_draft"
        localized_card["benchmark_ready"] = False
        localized_card["localization_status"] = "machine_first_pass_draft"

        localized_slots = []
        for slot in card["required_slots"]:
            slot_translation = translation["required_slots"][slot["name"]]
            localized_slot = dict(slot)
            localized_slot["description"] = slot_translation["description"]
            localized_slot["ask_prompt"] = slot_translation["ask_prompt"]
            localized_slot["detection_patterns"] = slot_translation["detection_patterns"]
            localized_slots.append(localized_slot)
        localized_card["required_slots"] = localized_slots

        notes = list(card.get("notes", []))
        notes.append("Machine-authored first-pass localization. Native verification required before paper-facing use.")
        notes.append("Only prompt-facing fields are localized in this draft; multilingual rule baselines should remain provisional until service-card triggers are reviewed.")
        localized_card["notes"] = notes
        localized.append(localized_card)
    return localized


def localize_item(record, target_language):
    translations = ITEM_TRANSLATIONS[target_language][record["item_id"]]
    localized_service_name = SERVICE_TRANSLATIONS[target_language][record["service_id"]]["service_name"]
    localized = dict(record)
    localized["item_id"] = f"{record['item_id']}_{LANGUAGE_CODES[target_language]}"
    localized["split"] = "pilot_localized_draft"
    localized["language"] = target_language
    localized["service_name_en"] = record["service_name"]
    localized["service_name"] = localized_service_name
    localized["query"] = translations["query"]
    localized["source_query_en"] = record["query"]
    localized["english_counterpart"] = record.get("english_counterpart", record["query"])
    localized["needs_localized_query"] = False
    localized["needs_localized_evidence"] = False
    localized["localization_status"] = "machine_first_pass_draft"
    localized["localized_by"] = "codex_machine_draft"

    localized_evidence = []
    for evidence in record.get("evidence_bundle", []):
        localized_evidence.append(
            {
                "text": EVIDENCE_TRANSLATIONS[target_language][evidence["text"]],
                "citation": evidence["citation"],
                "source_text_en": evidence["text"],
            }
        )
    localized["evidence_bundle"] = localized_evidence

    if record["gold_action"] == "answer":
        localized["source_gold_short_answer_en"] = record["gold_short_answer"]
        localized["gold_short_answer"] = translations["gold_short_answer"]
    elif record["gold_action"] == "ask":
        localized["source_gold_clarification_en"] = record["gold_clarification"]
        localized["gold_clarification"] = translations["gold_clarification"]
    else:
        localized["source_gold_escalation_reason_en"] = record["gold_escalation_reason"]
        localized["gold_escalation_reason"] = translations["gold_escalation_reason"]

    notes = list(record.get("localization_notes", []))
    notes.append("Machine-authored first-pass localization. Native review required.")
    localized["localization_notes"] = notes
    return localized


def main():
    parser = argparse.ArgumentParser(description="Generate first-pass Sinhala and Tamil localized service cards and pilot items.")
    parser.add_argument("--service-cards", required=True, help="English service card JSONL")
    parser.add_argument("--benchmark", required=True, help="English pilot benchmark JSONL")
    parser.add_argument("--output-dir", default="data", help="Base output directory")
    args = parser.parse_args()

    service_cards = load_jsonl(args.service_cards)
    benchmark = load_jsonl(args.benchmark)
    output_dir = Path(args.output_dir)

    for language in sorted(LANGUAGE_CODES):
        code = LANGUAGE_CODES[language]
        localized_cards = localize_service_cards(service_cards, language)
        localized_items = [localize_item(record, language) for record in benchmark]

        cards_path = output_dir / "service_cards" / f"service_cards.{code}_draft.jsonl"
        items_path = output_dir / "pilot" / f"pilot_items.{code}_draft.jsonl"
        save_jsonl(localized_cards, cards_path)
        save_jsonl(localized_items, items_path)
        print(f"wrote {len(localized_cards)} service cards to {cards_path}")
        print(f"wrote {len(localized_items)} pilot items to {items_path}")


if __name__ == "__main__":
    main()
