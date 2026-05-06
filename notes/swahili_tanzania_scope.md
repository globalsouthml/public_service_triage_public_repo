# Swahili Tanzania Scope

## Decision

- Use a real Swahili benchmark branch grounded in `Tanzania Mainland`, not a Sri Lanka-to-Swahili transfer probe.
- Source authority: `Registration Insolvency and Trusteeship Agency (RITA)`.

## Why This Is The Right Swahili Branch

- It keeps the same broad civil-registration domain family as the Sinhala and Tamil benchmark.
- It uses a real Swahili-speaking administrative context rather than translating Sri Lankan institutions into an unrelated setting.
- RITA provides enough official material to support source-grounded pilot authoring for:
  - birth registration
  - late birth registration
  - death registration
  - marriage-record copy / certificate replacement
  - certificate of no impediment to marriage

## Chosen Pilot Services

1. `tz_birth_registration_within_90_days`
2. `tz_late_birth_registration`
3. `tz_death_registration_within_30_days`
4. `tz_marriage_record_copy`
5. `tz_certificate_no_impediment_to_marriage`

## Official Sources

- RITA eRITA services: [https://www.rita.go.tz/erita.php?lang=en](https://www.rita.go.tz/erita.php?lang=en)
- RITA births registration page: [https://www.rita.go.tz/page.php?lang=en&p=9](https://www.rita.go.tz/page.php?lang=en&p=9)
- RITA deaths registration page: [https://www.rita.go.tz/page.php?lang=en&m=Registration&p=10](https://www.rita.go.tz/page.php?lang=en&m=Registration&p=10)
- RITA FAQ in English: [https://www.rita.go.tz/faq.php?lang=en](https://www.rita.go.tz/faq.php?lang=en)
- RITA FAQ in Swahili: [https://www.rita.go.tz/faq.php](https://www.rita.go.tz/faq.php)
- RITA registration fees: [https://www.rita.go.tz/page.php?lang=en&m=Fees&p=22](https://www.rita.go.tz/page.php?lang=en&m=Fees&p=22)

## Important Source Caveat

- Marriage-related fee amounts appear inconsistent across official RITA pages.
- Because of that, the first 12-item pilot should avoid fee-sensitive Swahili questions for:
  - marriage certificate copy
  - certificate of no impediment to marriage
- For those services, the pilot should focus on:
  - document requirements
  - who the service is for
  - which office or route is appropriate

## Translation-Trap Focus

- Village Executive Officer
- Ward Executive Officer
- District Registrar
- burial permit
- certificate of no impediment to marriage
- Registrar General
- marriage register

## Practical Workflow

1. Author source-grounded English seed items for the Tanzania services.
2. Generate Swahili localization stubs and a collaborator sheet.
3. Get one strong Swahili localization pass and one verification pass.
4. Only after that, create prompt-facing Swahili service cards for model runs.

## Non-Goal

- Do not rewrite the existing Sri Lanka `project_config.json` around Tanzania.
- Treat Tanzania Swahili as a new benchmark branch that reuses the evaluation harness, not as a replacement for the finished Sinhala/Tamil branch.
