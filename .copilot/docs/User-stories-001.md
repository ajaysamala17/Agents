# BCBSM Sample User Stories

> The following stories are synthetic BCBSM/BCN-oriented examples created for testing the Test Case Generator. They do not represent actual BCBSM production requirements or data.

# M1 - Provider Data Processing

## US-001: Load BCBSM and BCN Provider Records to Provider Target

### Description

Enhance the provider data processing to load provider demographic and network information received from BCBSM and BCN provider source files into the provider target table. The process should support new provider records and changes to existing provider records based on the defined source-to-target mapping.

### Acceptance Criteria

1. All valid provider records received in the BCBSM and BCN input files are processed.
2. New provider records are inserted into the provider target table according to the defined source-to-target mapping.
3. Changes to existing provider records are applied according to the transformation and update rules defined in the source-to-target mapping.
4. Provider records with a missing mandatory NPI are not loaded into the provider target table.
5. An invalid provider record does not prevent other valid provider records in the same file from being processed.
6. Source, successfully processed, and rejected record counts are captured for reconciliation.

### Inputs

- BCBSM provider source file
- BCN provider source file
- Provider source-to-target mapping

### Outputs

- Provider target table
- Processing and reconciliation counts
- Rejected provider records

### Error Scenarios

- Mandatory NPI is NULL or blank
- Provider record fails a mandatory field validation
- Input file contains a mixture of valid and invalid provider records

### Assumptions Made

- Provider source files are available before the scheduled job starts.
- The source-file layouts conform to the approved interface specification.
- Mandatory provider fields and transformation rules are defined in the approved source-to-target mapping.
- All test data used for validation is synthetic.

---

# M2 - Member Eligibility Processing

## US-002: Process Member Eligibility Coverage Changes

### Description

Process BCBSM member eligibility records and maintain the member's current and historical coverage information in the eligibility target. The processing should identify new coverage, changes to existing coverage, and terminated coverage based on the effective dates and business rules defined in the source-to-target mapping.

### Acceptance Criteria

1. A new member eligibility record is loaded when no matching eligibility record exists for the defined business key.
2. Changes to attributes identified as history-tracked in the source-to-target mapping create a new historical version of the eligibility record.
3. The previous historical version is retained when a new history-tracked version is created.
4. Exactly one record is identified as current for a member coverage relationship after successful processing, unless the approved data model explicitly allows otherwise.
5. A member whose coverage is terminated before the requested service date is not identified as active for that service date.
6. A rerun of the same successfully processed input does not create unintended duplicate eligibility versions.
7. Source and target records can be reconciled using the processing counts captured for the run.

### Inputs

- BCBSM member eligibility source data
- Member eligibility source-to-target mapping
- Effective and termination dates

### Outputs

- Member eligibility target table
- Current eligibility record
- Historical eligibility records
- Processing and reconciliation counts

### Error Scenarios

- Mandatory member identifier is missing
- Coverage effective date is invalid according to the approved mapping rules
- Duplicate eligibility record is received for the same defined business key and effective period
- Identical input is reprocessed

### Assumptions Made

- The member eligibility business key is defined in the approved source-to-target mapping.
- History-tracked attributes are identified in the approved source-to-target mapping.
- Effective-date and termination-date rules are available to the processing job.
- The termination-date inclusivity rule follows the approved project specification and is not inferred by the processing logic.
- All member test data is synthetic and contains no production PHI.

---

# M3 - Claims Data Processing

## US-003: Process Incremental BCBSM Claims Data into the Claims Target

### Description

Enhance the BCBSM claims ingestion process to load new and changed claim records from the incremental claims source into the claims target. The process should validate mandatory fields, apply the transformations defined in the source-to-target mapping, prevent unintended duplicate processing, and capture information required for reconciliation.

### Acceptance Criteria

1. New valid claim records within the incremental processing scope are loaded into the claims target.
2. Changed claim records within the incremental processing scope are updated according to the rules defined in the source-to-target mapping.
3. Claim records outside the defined incremental processing scope are not processed by the current run.
4. A claim record missing a mandatory claim identifier is not loaded into the claims target.
5. A failed run can be restarted according to the documented recovery procedure without creating unintended duplicate claim records.
6. Reprocessing the same successfully completed incremental input does not create unintended duplicate claim records.
7. Source, successfully processed, updated, unchanged, and rejected counts are captured when applicable and reconcile according to the documented pipeline rules.
8. Processing errors and operational logs do not expose unnecessary member PHI or credentials.

### Inputs

- Incremental BCBSM claims source data
- Claims source-to-target mapping
- Incremental processing watermark or control value

### Outputs

- Claims target table
- Processing status
- Processing and reconciliation counts
- Rejected claim records

### Error Scenarios

- Mandatory claim identifier is NULL or blank
- Claim record fails a mandatory validation rule
- Processing fails before the incremental run is successfully completed
- Previously processed incremental input is submitted again

### Assumptions Made

- The incremental processing mechanism and watermark rules are defined in the approved technical design.
- Claim business keys and update rules are defined in the approved source-to-target mapping.
- Recovery and restart behavior follows the documented pipeline procedure.
- Sensitive values and credentials are managed through approved security mechanisms and are not included in application logs.
- Claims test data is synthetic and does not contain production PHI.
