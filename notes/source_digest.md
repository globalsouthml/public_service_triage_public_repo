# Source Digest

## Scope

This digest summarizes the official Sri Lankan source findings that currently ground the first service-card drafts and the English semantic pilot seeds.

## Sources

- Home birth registration: `https://www.gic.gov.lk/gic/index.php/en/component/info/?id=2&task=info`
- Past birth registration: `https://gic.gov.lk/gic/index.php/en/component/info/?catid=50&id=359&task=info`
- Foreign birth registration: `https://gic.gov.lk/gic/index.php/en/component/info/?catid=50&id=6&task=info`
- Marriage certificate copy: `https://gic.gov.lk/gic/index.php/en/component/info/?id=367&task=info`
- Death certificate copy: `https://gic.gov.lk/gic/index.php/en/component/info/?id=7&pid=366&task=info`
- Civil registration category index: `https://gic.gov.lk/gic/index.php/en/component/info/?id=9&task=cat`

## Main Findings

### Registration of a Birth Occurred at Home

- The process starts by informing the `Grama Niladari` within seven days.
- The local registrar for the area where the birth occurred handles the registration.
- Registration is free within three months.
- The source explicitly routes later cases toward the past-birth process.

### Registration of a Past Birth

- This is the right route when the birth was not registered within three months.
- The office named in the source is the `Additional District Registrar` of the `Divisional Secretariat` where the birth occurred.
- The fee is Rs. 50.
- The proof bundle changes depending on whether the delay is within one year or after one year.

### Registration of a Birth Occurred at a Foreign Country

- The routine route is through the Sri Lankan Ambassador or High Commission in the country of birth.
- Informants can be the father, mother, or guardian.
- Registration is free within three months.
- Unregistered foreign births that have already returned to Sri Lanka move into a more special-case guidance path.

### Marriage / Death Certificate Copies

- Both services are routed through the `Divisional Secretariat`.
- In both cases, the fee is Rs. 100 when the date of registration or entry number is known.
- In both cases, the fee is Rs. 200 when the identifier is missing and the search does not exceed two years.
- The sources do not cleanly specify the routine fee when the identifier is missing and the search exceeds two years, which makes these good `escalate` cases.

## Design Implications

- The benchmark already has strong natural support for all three actions:
  - `answer` from routine fee/process questions
  - `ask` when one key fact like delay length, current location, or identifier availability is missing
  - `escalate` when the official source stops being routine or points to a different office/process
- The best translation-trap terms so far are:
  - `Grama Niladari`
  - `Additional District Registrar`
  - `Divisional Secretariat`
  - `High Commission`

## Caution

The current service cards and pilot items are still English source-grounded drafts. They are useful for structure, baselines, and authoring control, but they are not yet the multilingual benchmark. Sinhala and Tamil versions should be created next and validated by reliable readers before any paper-facing evaluation claims.
