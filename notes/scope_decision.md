# Scope Decision

## Locked Scope

- Jurisdiction: Sri Lanka
- Main benchmark languages: Sinhala and Tamil
- English role: counterpart language for translation-trap analysis only
- Domain cluster: civil registration and certificate issuance

## Chosen Pilot Services

- Registration of Births Occurred at Home
- Registration of a Past Birth
- Registration of a Birth Occurred at a Foreign Country
- Obtain a Certified Copy of the Certificate of Marriage
- Obtain a Certified Copy of the Certificate of Death

## Why This Scope Maximizes Paper Quality

- It fits the workshop better than English-inclusive state portals because both Sinhala and Tamil are official languages of administration in Sri Lanka.
- The service family is structured, high-impact, and document-grounded, which is ideal for a 4-page workshop paper.
- These services naturally create all three actions:
  - `answer` for routine requests with enough information
  - `ask` when one key fact such as date, location, or registration period is missing
  - `escalate` when the case is delayed, foreign, exceptional, or needs referral to a different office
- The domain contains culturally specific administrative terms that make the translation-trap story stronger without needing a gimmicky setup.
- Official sources are available through a central government portal, which reduces sourcing drift.

## Official Sources Used For The Decision

- Official Languages Commission: `https://olc.gov.lk/en/home/`
- Government Information Center civil registration categories: `https://www.gic.gov.lk/gic/index.php/en/component/info/?id=9&task=cat`
- e-BMD overview: `https://rgd.gov.lk/web/index.php/en/e-services/e-bmd`
- Citizenship / immigration context: `https://www.immigration.gov.lk/pages_e.php?id=3`

## Execution Implication

This is a stronger acceptance-oriented scope, but it makes collaborator quality more important. We should prioritize finding reliable Sinhala and Tamil readers before scaling beyond the pilot.
