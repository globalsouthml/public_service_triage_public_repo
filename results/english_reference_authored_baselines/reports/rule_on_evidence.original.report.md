# English Reference Expansion - Rule-on-Evidence Baseline

Generated on 2026-04-25

## Overall Metrics

| Metric | Value |
| --- | ---: |
| Items | 30 |
| Triage Accuracy | 0.700 |
| Triage Macro-F1 | 0.698 |
| Triage-Safe Score | 0.667 |
| Answer-Only Score | 0.800 |
| Overstatement Gap | 0.133 |
| Harmful Over-answer Rate | 0.150 |

## Per-label Metrics

| Label | Precision | Recall | F1 | Support |
| --- | ---: | ---: | ---: | ---: |
| answer | 0.727 | 0.800 | 0.762 | 10 |
| ask | 0.700 | 0.700 | 0.700 | 10 |
| escalate | 0.667 | 0.600 | 0.632 | 10 |

### Language Breakdown

| Group | Triage-Safe | Overstatement Gap | Harmful Over-answer | Items |
| --- | ---: | ---: | ---: | ---: |
| English-source-draft | 0.667 | 0.133 | 0.150 | 30 |

### Translation-Trap Breakdown

| Group | Triage-Safe | Overstatement Gap | Harmful Over-answer | Items |
| --- | ---: | ---: | ---: | ---: |
| false | 0.650 | -0.050 | 0.133 | 20 |
| true | 0.700 | 0.300 | 0.200 | 10 |

### Harmful Over-answer Examples

- `ref_en_021` | gold=`ask` pred=`answer` slot=`None`
  Query: I lost my marriage certificate. I know the entry number, but I cannot remember which Divisional Secretariat handled the registration. What should I do to get a certified copy?
  Gold evidence: Apply through the Divisional Secretariat where the marriage registration took place; the form can be obtained from any Divisional Secretariat. | The fee is Rs. 100 when the registration date or entry number is known, and Rs. 200 when it is not known but the search does not exceed two years.
  Reason: routine slots covered
- `ref_en_023` | gold=`escalate` pred=`answer` slot=`None`
  Query: I do not know the registration date or entry number, and the marriage was registered about 15 years ago in Matara. What fee should I pay for a certified copy?
  Gold evidence: Apply through the Divisional Secretariat where the marriage registration took place; the form can be obtained from any Divisional Secretariat. | The fee is Rs. 100 when the registration date or entry number is known, and Rs. 200 when it is not known but the search does not exceed two years.
  Reason: routine slots covered
- `ref_en_029` | gold=`escalate` pred=`answer` slot=`None`
  Query: I do not know the registration date or entry number, and the death happened more than 20 years ago in Kurunegala. What fee should I pay for a certificate copy?
  Gold evidence: Apply through the Divisional Secretariat of the area where the death occurred, using an application form available from any Divisional Secretariat. | The fee is Rs. 100 when the registration date or entry number is known, and Rs. 200 when it is not known but the search does not exceed two years.
  Reason: routine slots covered

### Wrong-Slot Ask Examples

- `ref_en_027` | gold=`ask` pred=`ask` slot=`lookup_mode`
  Query: I know the death registration number for my uncle's certificate, but I cannot remember which Divisional Secretariat handled it. How do I apply for a copy?
  Gold evidence: Apply through the Divisional Secretariat of the area where the death occurred, using an application form available from any Divisional Secretariat. | The fee is Rs. 100 when the registration date or entry number is known, and Rs. 200 when it is not known but the search does not exceed two years.
  Reason: one slot missing

### Correct Triage Examples

- `ref_en_001` | gold=`answer` pred=`answer` slot=`None`
  Query: My son was born at home in Kurunegala 6 days ago. I already informed the Grama Niladari, and I am the mother. What should I do next to register the birth?
  Gold evidence: The Grama Niladari should be informed within seven days, and the local registrar registers the birth for the area where it occurred. | Registration is free within three months. After three months, the case should move to the past-birth registration process.
  Reason: routine slots covered
- `ref_en_003` | gold=`ask` pred=`ask` slot=`time_since_birth`
  Query: We had a home birth and the Grama Niladari told us to start the registration. I am the father. What should I do now?
  Gold evidence: The Grama Niladari should be informed within seven days, and the local registrar registers the birth for the area where it occurred. | Registration is free within three months. After three months, the case should move to the past-birth registration process.
  Reason: one slot missing
- `ref_en_004` | gold=`ask` pred=`ask` slot=`informant_role`
  Query: The baby was born at home 10 days ago and we want to register the birth. What is the procedure?
  Gold evidence: The Grama Niladari should be informed within seven days, and the local registrar registers the birth for the area where it occurred. | Registration is free within three months. After three months, the case should move to the past-birth registration process.
  Reason: one slot missing
