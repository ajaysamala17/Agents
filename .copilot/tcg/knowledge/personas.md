# BCBSM / BCN Personas and Roles

## Purpose

These personas help the test-case generator derive realistic preconditions, authorization tests, negative scenarios, and operational tests.

> **Authorization rule:** The permissions below are domain-level guidance, not an access-control specification. Generate an expected permission only when the story, system role matrix, or approved requirement supports it.

## Member

An individual enrolled in a health plan.

Typical activities may include:
- View their own eligibility and benefits.
- View their own claims and applicable member responsibility.
- Search provider information.
- View applicable referral and prior-authorization information.

Tests to consider:
- A member can access only their own data and data they are explicitly authorized to manage.
- Another member's PHI or PII is not exposed in responses, URLs, exports, logs, or error messages.
- Terminated and future-effective coverage is represented accurately.

## Subscriber

The person under whose contract coverage is issued.

Tests to consider:
- Subscriber and dependent relationships are represented correctly.
- Access to dependent information follows documented authorization and age rules.
- Coverage updates do not incorrectly detach valid dependents.

## Provider

An individual or organization providing healthcare services.

Typical activities may include:
- Verify applicable member eligibility and benefits.
- Submit or review permitted claim information.
- Request referrals or prior authorization where applicable.
- Maintain permitted demographic, specialty, location, and affiliation data.

Tests to consider:
- Provider access is limited to authorized treatment, payment, or operational functions.
- A terminated or nonparticipating provider is handled according to effective-date and network rules.
- An NPI is not treated as the sole key when location, organization, specialty, or affiliation is also required.

## Provider Office User

An administrative user working on behalf of a provider or provider organization.

Typical activities may include:
- Check eligibility and benefits.
- Perform authorized claim-related activities.
- Submit supporting information.

Tests to consider:
- The user cannot access providers or members outside the permitted scope.
- Deactivated user access is removed.
- Role changes take effect according to the security requirement.

## BCBSM / BCN Business User

A business stakeholder consuming operational, financial, provider, member, claim, or analytical data.

Typical activities may include:
- Review reports and dashboards.
- Validate business outcomes.
- Perform reconciliation.
- Review exception records.

Tests to consider:
- Report filters and business definitions produce consistent totals.
- Restricted details are masked or excluded when the role does not need them.
- Exports follow the same authorization rules as the UI or source report.

## Claims or Operations Analyst

A user who researches claim, enrollment, provider, authorization, or operational exceptions.

Tests to consider:
- Search returns only authorized data.
- Adjustments, voids, and history are distinguishable.
- Audit data identifies the action without unnecessarily copying PHI into logs.

## Data Steward

A person responsible for data definitions, quality rules, ownership, and exception disposition.

Tests to consider:
- Quality-rule failures contain enough non-sensitive context for investigation.
- Corrected records can be reprocessed without duplication.
- Rule versions and dispositions are auditable when required.

## Data Engineer

A person who develops and supports ingestion, transformation, and publication pipelines.

Typical activities may include:
- Execute development and test pipelines.
- Investigate data-quality failures.
- Review operational metadata and non-production data.

Tests to consider:
- Production PHI access follows least privilege.
- Secrets and restricted values do not appear in notebooks, code, logs, or job parameters.
- Development and test data follows approved masking or synthetic-data requirements.

## QA Engineer / Tester

A person who designs, executes, and records evidence for functional and non-functional tests.

Tests to consider:
- Test data is synthetic or appropriately protected.
- Expected results are measurable and traceable to requirements.
- Test evidence does not expose unnecessary PHI or credentials.

## Production Support

A person or team supporting production pipelines and investigating failures.

Typical activities may include:
- Review job status, metrics, and logs.
- Restart or recover eligible processes.
- Investigate exceptions and rejected records.

Tests to consider:
- Restart does not introduce duplicates or skip records.
- Support logs provide useful operational information without exposing restricted data.
- Recovery resumes from the correct checkpoint or watermark.

## ETL Service Account

A non-human identity used by automated pipelines.

Expected controls:
- Only required source, target, storage, and orchestration access.
- No unnecessary interactive access.
- Credentials are managed through an approved secret mechanism.
- Credentials and tokens never appear in logs.

## Source-System Producer

A system or team that creates an inbound file, table, event, or interface.

Tests to consider:
- Contract version and schema are validated.
- Missing, duplicate, late, malformed, or out-of-order input is handled.
- A producer failure does not result in a falsely successful downstream load.

## Downstream Consumer

A system, report, extract, analytics process, or team that consumes target data.

Tests to consider:
- Published schema remains compatible unless a change is approved.
- Required records and fields are delivered completely and on time.
- Consumer-specific filters do not alter unrelated outputs.

## Unauthorized User or Service

A person or technical identity without permission for the requested resource or action.

Expected result:
- Access is denied by default.
- No PHI, PII, secrets, or sensitive metadata is returned.
- Errors do not confirm whether a protected member or record exists.
- An appropriate security or audit event is generated when required.
