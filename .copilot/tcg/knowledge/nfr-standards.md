# Non-Functional Test Standards

## Purpose

This document defines the non-functional dimensions the test-case generator should evaluate for BCBSM/BCN application and data-engineering stories.

> **Threshold rule:** Never invent an SLA, capacity limit, recovery objective, concurrency level, response time, accessibility conformance level, or retention duration. Use an approved requirement or write the test so the measured result is compared with the agreed project threshold.

## Performance and Scalability

Generate performance tests when a story:
- Introduces or changes a data pipeline, API, report, file interface, or high-volume query.
- Adds joins, aggregations, deduplication, sorting, window functions, or complex transformations.
- Changes extract generation or delivery.
- Changes partitioning, clustering, caching, file size, or concurrency behavior.
- Is expected to process a material increase in volume.

Validate as applicable:
- End-to-end runtime against the approved SLA.
- Records processed per unit of time.
- API/report response time against the approved SLA.
- Concurrent-user or concurrent-job behavior.
- CPU and memory utilization.
- Spark/Databricks data skew, shuffle volume, spill, task imbalance, and executor failures.
- Database connection limits and query-plan regressions.
- Small-file creation and output-file requirements.
- Scalability from normal to approved peak volume.

When no figure is supplied, use:

```text
Expected result: Processing completes within the approved project SLA and
without resource exhaustion, failed tasks, or incomplete output.
```

## Security

Validate where applicable:
- Authentication is required for protected resources.
- Authorization follows defined role and data scope.
- Access is denied by default.
- Member/provider identifiers cannot be manipulated to retrieve unauthorized data.
- PHI/PII is masked or omitted based on role and environment.
- Sensitive data is protected in transit and at rest according to system standards.
- Credentials, tokens, connection strings, and secrets are not written to code, notebooks, job parameters, logs, or error responses.
- Session expiration and account deactivation follow approved requirements.
- Exports and downloads enforce the same authorization as the source function.
- Error messages do not reveal protected data or internal security details.

## Privacy

Validate where applicable:
- Only required data fields are collected and exposed.
- Non-production data is synthetic, de-identified, or masked as approved.
- Logs and monitoring events avoid unnecessary PHI/PII.
- Test evidence, screenshots, and defect attachments do not expose real PHI.
- Data retention and deletion follow approved policies when in scope.

## Data Quality

Validate:
- Completeness.
- Accuracy.
- Uniqueness.
- Validity.
- Consistency.
- Timeliness.
- Referential integrity.
- Source-to-target reconciliation.
- Effective-date integrity.

Use `data-quality-rules.md` for detailed scenario generation.

## Reliability and Recoverability

Validate:
- Controlled failure handling.
- Retry behavior.
- Restart from the correct checkpoint or watermark.
- No data loss after a recoverable failure.
- No unintended duplicates after a rerun.
- Idempotency for the defined rerun scope.
- Partial-file and partial-batch handling.
- Upstream unavailability.
- Downstream unavailability.
- Late or missing file behavior.
- Reprocessing of corrected rejected records.

## Availability and Resilience

When applicable, validate:
- Behavior during dependent-service unavailability.
- Timeouts and circuit-breaking behavior according to the approved design.
- Graceful degradation for non-critical dependencies.
- Recovery after service or cluster restart.
- Monitoring and alerting for failed or delayed critical processing.

## Auditability and Observability

Validate as applicable:
- Job start and end timestamps.
- Run identifier or correlation identifier.
- Source, processed, inserted, updated, rejected, and target counts.
- Processing status and failure reason.
- Watermark or checkpoint value.
- Rule or configuration version where required.
- Alert creation for defined failures.
- Audit entries contain useful context without unnecessary PHI or secrets.

## Accessibility

For user-facing web or mobile functions, evaluate:
- Keyboard operation.
- Logical focus order.
- Visible focus.
- Accessible names for controls.
- Labels and instructions for form fields.
- Error identification and recovery.
- Text alternatives for meaningful images.
- Color is not the only means of conveying information.
- Zoom/reflow and contrast against the organization's approved accessibility standard.

Do not state a WCAG version or conformance level unless it is specified by the project or enterprise standard.

## Compatibility

When in scope, validate:
- Approved browsers and versions.
- Approved mobile platforms and device sizes.
- Backward compatibility for schemas, APIs, files, and downstream consumers.
- Date, time-zone, encoding, and line-ending compatibility.

Do not invent the supported-browser matrix.

## Maintainability and Operability

Validate where applicable:
- Configuration is externalized rather than hard-coded.
- Environment-specific values are not embedded in code.
- Errors are actionable.
- Runbooks and support metadata are updated.
- Schema evolution is controlled.
- A release can be rolled back or safely disabled according to the deployment design.
