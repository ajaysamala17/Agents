# Example High-Quality Test Cases

## Purpose

These examples establish the expected structure, traceability, healthcare terminology, test-data specificity, and quality bar for generated tests. They are patterns, not universal BCBSM/BCN business rules.

## Required Test-Case Structure

Each generated test case should include:
- Test Case ID
- Title
- Requirement / Acceptance-Criteria Reference
- Category
- Priority and rationale
- Preconditions
- Synthetic test data
- Steps
- Expected results
- Evidence or reconciliation notes, when applicable

---

## TC-ELG-001: Validate Active Member Eligibility on the Service Date

**Requirement reference:** Replace with story/acceptance-criteria ID  
**Category:** Functional, positive, effective dating  
**Priority:** High  
**Priority rationale:** Incorrect eligibility could affect member access, claim processing, or benefit decisions.

### Preconditions
- A synthetic member and coverage segment exist in the inbound source.
- The service date falls within the documented active coverage period.
- Effective-date inclusivity rules are available.

### Test Data
- Member ID: `MBR000000001`
- Coverage effective date: `2026-01-01`
- Coverage termination date: `2026-12-31`
- Service date: `2026-06-15`

### Steps
1. Load or submit the member eligibility record.
2. Execute the applicable processing job or service.
3. Retrieve the target eligibility result for the synthetic member and service date.
4. Compare the source and target coverage attributes.

### Expected Results
- The member is represented as eligible for the service date according to the documented inclusive/exclusive date rule.
- The applicable product, group, and coverage attributes match the approved mapping.
- Exactly the expected number of active records exists for the business key and service date.
- No unrelated member record is created or updated.

---

## TC-ELG-002: Validate a Member Terminated Before the Service Date

**Category:** Functional, negative, effective dating  
**Priority:** High  
**Priority rationale:** Reporting inactive coverage as active could affect access to care and claim processing.

### Preconditions
- A synthetic coverage segment terminates before the test service date.

### Test Data
- Member ID: `MBR000000002`
- Coverage effective date: `2026-01-01`
- Coverage termination date: `2026-03-31`
- Service date: `2026-04-01`

### Steps
1. Process the eligibility input.
2. Request or query eligibility for the service date.
3. Query historical target records for the member.

### Expected Results
- The member is not returned as active for the service date.
- Historical coverage is retained when required by the target design.
- The reason/status follows the documented interface behavior.

---

## TC-PRV-001: Validate Duplicate Provider Business-Key Handling

**Category:** Negative, data quality, duplicate handling  
**Priority:** High  
**Priority rationale:** Uncontrolled provider duplication can produce incorrect network, affiliation, or downstream results.

### Preconditions
- The provider business key and duplicate-resolution rule are documented.
- Two inbound records contain the same complete business key.

### Test Data
- Use a project-approved synthetic NPI.
- Keep the NPI, source system, affiliation, location, and effective period identical when those fields form the business key.

### Steps
1. Place both records in the same inbound batch.
2. Execute provider processing.
3. Query the target and reject/quarantine outputs.
4. Review processing counts.

### Expected Results
- Duplicate handling follows the documented rule: reject, merge, select, or load once.
- No unintended duplicate target records are produced.
- Counts reconcile between source, accepted, rejected, and target records.
- No unrelated provider is affected.

---

## TC-PRV-002: Validate the Same NPI Across Distinct Valid Affiliations

**Category:** Functional, relationship, key validation  
**Priority:** High  
**Priority rationale:** Treating NPI as the only key could incorrectly collapse valid provider relationships.

### Preconditions
- Requirements allow the same provider NPI to have multiple affiliations or locations.

### Test Data
- Same approved synthetic NPI.
- Affiliation A and Affiliation B have distinct documented key values.
- Both effective periods are valid.

### Steps
1. Load both provider-affiliation records.
2. Execute processing.
3. Query target records by NPI and affiliation.

### Expected Results
- Both valid affiliations are retained as separate relationships.
- No record is treated as a duplicate solely because the NPI matches.
- Target keys and effective dates follow the approved model.

---

## TC-SCD-001: Validate SCD Type 2 Processing for a Tracked Attribute Change

**Category:** Data transformation, history, incremental load  
**Priority:** High  
**Priority rationale:** Overwriting history can make historical reporting and effective-date results incorrect.

### Preconditions
- An active target record exists.
- The incoming record changes a documented Type 2-tracked attribute.
- Effective-date and current-record rules are documented.

### Steps
1. Capture the existing target version.
2. Process the changed source record.
3. Query all target versions for the business key.
4. Validate current-record indicators and effective periods.

### Expected Results
- The previous version remains in the target.
- The previous version is closed according to the documented date/timestamp rule.
- A new version is created with the changed value.
- Exactly one current version exists.
- There is no unintended gap or overlap between versions unless explicitly allowed.

---

## TC-SEC-001: Deny Unauthorized Access to Member PHI

**Category:** Security, privacy, negative authorization  
**Priority:** High  
**Priority rationale:** Failure could expose a member's protected information.

### Preconditions
- A synthetic member record exists.
- The test identity is authenticated but not authorized for the member or operation.

### Steps
1. Authenticate as the unauthorized identity.
2. Request the protected member resource or export.
3. Review the response, UI, logs visible to the caller, and audit event where applicable.

### Expected Results
- Access is denied using the documented status or error behavior.
- No PHI or PII is returned.
- The response does not confirm protected details beyond what is permitted.
- An audit/security event is generated when required.
- Logs do not include unnecessary member data or credentials.

---

## TC-ETL-001: Validate Incremental-Load Idempotency

**Category:** Reliability, incremental load, rerun  
**Priority:** High  
**Priority rationale:** A rerun could create duplicate records or inconsistent history.

### Preconditions
- A defined incremental input and successful-load watermark exist.

### Steps
1. Execute the incremental load with the test input.
2. Record run ID, watermark, target counts, and business keys.
3. Rerun the same input without changes under the documented rerun procedure.
4. Compare the target before and after the rerun.

### Expected Results
- No unintended duplicate business or history records are created.
- Unchanged records are not incorrectly updated.
- Counts and watermark behavior match the documented rerun design.
- The rerun status and audit metrics are accurate.

---

## TC-ETL-002: Validate Source-to-Target Reconciliation With Rejected Records

**Category:** Data quality, reconciliation, negative data  
**Priority:** High  
**Priority rationale:** Unexplained record loss can produce incomplete downstream data.

### Preconditions
- The batch contains known valid and invalid synthetic records.
- Rejection rules are documented.

### Steps
1. Calculate the in-scope source count.
2. Execute the pipeline.
3. Capture processed, inserted, updated, unchanged, and rejected counts.
4. Query accepted target records and reject/quarantine records.
5. Reconcile counts according to the documented load behavior.

### Expected Results
- Every in-scope source record is accounted for as successful, unchanged, filtered by an approved rule, or rejected.
- Rejected records include the expected rule/error code without unnecessary sensitive data.
- Valid records load successfully despite invalid records when partial acceptance is supported.
- No unexplained loss or duplication occurs.

---

## TC-FILE-001: Reject a Malformed Inbound File Without Partial Publication

**Category:** Interface, failure handling, recovery  
**Priority:** High  
**Priority rationale:** Partial publication can leave downstream data inconsistent.

### Preconditions
- The file contract and atomic-publication behavior are documented.

### Test Data
- A file with a valid name but an invalid header, schema, delimiter, or record structure.

### Steps
1. Place the malformed file in the inbound location.
2. Execute or wait for ingestion.
3. Review landing, processing, quarantine, target, audit, and alert results.

### Expected Results
- The file is rejected or quarantined according to the contract.
- No partial target data is published when atomic processing is required.
- A useful non-sensitive error and run status are recorded.
- The corrected file can be reprocessed according to the recovery procedure.

---

## TC-NFR-001: Validate Peak-Volume Processing Against the Approved SLA

**Category:** Performance, scalability  
**Priority:** Use story impact  
**Priority rationale:** Set according to the impact of missing the processing or delivery window.

### Preconditions
- Approved normal volume, peak volume, SLA, cluster/compute configuration, and downstream delivery deadline are available.

### Steps
1. Prepare representative synthetic data at the approved peak volume and distribution.
2. Execute processing on the approved performance-test configuration.
3. Capture end-to-end runtime, throughput, failures, retries, skew, shuffle/spill, and resource metrics.
4. Validate target completeness and accuracy after the run.

### Expected Results
- Processing completes within the approved SLA.
- Output is complete and correct.
- No unhandled executor, memory, connection, or storage failure occurs.
- No single skewed partition/task causes unacceptable delay according to the approved threshold.
