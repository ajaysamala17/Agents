# Compliance and Privacy Notes

## Purpose

This document guides generation of compliance-oriented test cases. It is not legal advice and does not replace BCBSM/BCN legal, privacy, security, records-management, or compliance policies.

## Core Rule

Generate a compliance test only when the story, data classification, system context, or approved requirement establishes that the regulation or control is in scope. Do not label a system HIPAA-, PCI-, or GDPR-compliant based only on generated test cases.

## HIPAA

Individually identifiable health information may be Protected Health Information (PHI) when handled by a covered entity or business associate in a regulated context.

Generate HIPAA/privacy-oriented scenarios when a story processes identifiable data involving:
- Member demographics.
- Member or subscriber identifiers.
- Enrollment and eligibility.
- Claims, diagnoses, procedures, or services.
- Referrals or prior authorizations.
- Provider-member relationships.
- Payments or member liability linked to an individual.
- Medical records or health information.

Test areas to consider:
- Authentication and role-based authorization.
- Minimum-necessary access based on approved roles.
- Unauthorized horizontal access, such as one member accessing another member's information.
- Unauthorized vertical access, such as a user performing an administrative action.
- PHI exposure in logs, URLs, query strings, notifications, exports, screenshots, and error messages.
- Approved protection of data in transit and at rest.
- Non-production masking, de-identification, or synthetic-data controls.
- Audit events for defined access and administrative actions.
- Controlled file transfer, storage, and deletion.
- Production support access and emergency-access procedures when specified.

Example expected results:
- The unauthorized request is denied and no PHI is returned.
- The error response does not confirm whether the protected member exists.
- The operational log contains a correlation ID and status but not unnecessary PHI.
- A non-production dataset contains no unapproved production PHI.

## State and Federal Privacy Requirements

BCBSM/BCN systems may be subject to additional state and federal privacy obligations. Generate specific tests only when the applicable policy or requirement is provided.

General tests to consider:
- Unauthorized access is prevented.
- Restricted data is not disclosed through exports or indirect lookup behavior.
- Data use is limited to the approved business purpose.
- Audit and retention behavior follows approved policy.

## PCI DSS

Apply PCI DSS-oriented tests only if the story processes, stores, transmits, or can affect the security of payment-card account data or the cardholder-data environment.

Do not classify ordinary health claims, member IDs, or provider payment information as payment-card data without supporting requirements.

When PCI scope is confirmed, consider:
- Card data is not stored or logged unless explicitly permitted.
- Full sensitive authentication data is not retained after authorization.
- Display and storage are masked or truncated according to the approved design.
- Access is restricted to authorized roles.
- Approved encryption and key-management controls are used.

## GDPR

Do not automatically create GDPR tests for US health-plan processing. Generate GDPR tests only when the story explicitly includes GDPR-scoped personal data, data subjects, processing, or systems.

When confirmed in scope, use the organization's privacy requirements for:
- Lawful basis and transparency.
- Data-subject rights.
- Purpose limitation and data minimization.
- Retention and deletion.
- Cross-border processing.

## CMS and Government Program Requirements

Medicare, Medicare Advantage, Medicaid, or other government-program stories may have program-specific requirements. Do not infer exact CMS rules, deadlines, code sets, or reporting requirements. Use the current approved requirement, contract, companion guide, or policy attached to the story.

Consider tests for:
- Correct product/program classification.
- Effective-date handling.
- Required data completeness.
- Reconciliation and auditability.
- Timely delivery against a specified deadline.

## Data Classification

Before generating detailed security tests, identify or request:
- Data classification.
- Applicable environment.
- Approved user roles.
- Permitted data uses.
- Retention requirements.
- Encryption requirements.
- Logging restrictions.

## Compliance Output Rule

A generated test should name:
1. The protected data or regulated process.
2. The action or control being tested.
3. The authorized and unauthorized conditions.
4. An observable expected result.
5. The requirement or policy reference when available.

Avoid vague expected results such as `System should be HIPAA compliant`.
