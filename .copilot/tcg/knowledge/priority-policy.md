# Test Case Priority Policy

## Purpose

This policy standardizes the assignment of **High**, **Medium**, and **Low** priorities across generated test cases.

## General Rules

1. Assign priority based on the impact if the behavior fails in production, not on how easy the test is to execute.
2. Use the story's explicitly approved priority policy when it differs from this document.
3. If a test covers multiple impacts, use the highest applicable priority.
4. Do not mark every generated test High. State the impact that justifies the priority.

## High Priority

Assign **High** when failure could cause one or more of the following:

- Incorrect member eligibility, enrollment, or coverage dates.
- Incorrect claim adjudication, payment, adjustment, or member liability.
- Incorrect provider participation, affiliation, or network status where it affects care, payment, or access.
- Unauthorized access to PHI, PII, financial data, credentials, or restricted business data.
- Loss, corruption, duplication, or permanent omission of production records.
- Incorrect SCD Type 2 history or multiple current records for one effective business relationship.
- Failure of a critical source-to-target transformation or reconciliation.
- Failure to process a required production feed or deliver a required downstream extract.
- Regulatory, legal, contractual, or material audit impact.
- Inability to restart or recover a critical load without data inconsistency.

Examples:
- An active member is reported as terminated on the date of service.
- A claim paid amount or member responsibility is calculated incorrectly.
- Member A can retrieve Member B's protected information.
- An incremental load permanently skips changed records after a failed run.
- A Type 2 update overwrites the historical row.
- A terminated provider is incorrectly reported as active for the applicable date.

## Medium Priority

Assign **Medium** when failure materially affects functionality, operations, or data quality but does not normally create critical financial, eligibility, privacy, compliance, or data-loss impact.

Examples:
- A non-key descriptive attribute is mapped incorrectly.
- A recoverable batch exception requires manual intervention.
- A non-critical report column has wrong formatting or labeling that could confuse a business user.
- Data is delivered late but remains correct and within an approved recovery window.
- An operational metric is inaccurate but core processing is unaffected.

## Low Priority

Assign **Low** when failure has limited business impact and does not affect protected data, core processing, financial results, or required operations.

Examples:
- Minor display-label formatting.
- Optional informational message wording.
- Non-critical sort order when users can still access all results.
- Cosmetic alignment or spacing issue.

## Mandatory Escalation to High

Use High whenever the scenario validates:

- PHI or PII confidentiality.
- Authentication or authorization for protected information.
- Member eligibility on a service date.
- Claim payment, pricing, or member liability.
- Data loss, permanent omission, or uncontrolled duplication.
- A critical recovery, restart, or idempotency requirement.
- A mandatory regulatory or contractual control.

## Boundary and Negative Tests

Boundary or negative tests are not automatically High. Set priority according to production impact.

Examples:
- Invalid member identifier is rejected without exposing PHI: High if a failure could cause misidentification or disclosure.
- Maximum optional description length: Medium or Low depending on downstream impact.
- Invalid optional display color: Low.

## Priority Output Format

Each generated test case should include:

```text
Priority: High | Medium | Low
Priority rationale: <one concise impact statement>
```
