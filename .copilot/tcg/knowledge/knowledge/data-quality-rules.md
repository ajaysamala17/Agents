# Data Quality Rules for BCBSM / BCN Data Stories

## Purpose

Use this file to derive data-quality and source-to-target test cases for Databricks, Spark, ETL, EDW, file, database, and reporting stories.

> **Precedence rule:** The story, STM, data dictionary, interface contract, and approved business rules override these general scenario prompts.

## Required Quality Dimensions

For each data story, determine whether the following dimensions apply:
- Completeness
- Accuracy
- Uniqueness
- Validity
- Consistency
- Timeliness
- Referential integrity
- Effective-date integrity
- Reconciliation

## Completeness

Evaluate:
- All in-scope source records are processed.
- Mandatory target fields are populated.
- Approved filters exclude only intended records.
- All required file partitions, extracts, tables, or downstream outputs are created.
- NULL values are preserved, defaulted, rejected, or transformed according to the mapping.

Generate tests for:
- Zero input records.
- One input record.
- Mixed valid and invalid records.
- Missing file or table partition.
- Missing mandatory field.
- Unexpected source column omission.

## Accuracy

Evaluate:
- Direct mappings equal source values after documented formatting.
- Derived values follow the formula or lookup rule.
- Date/time and time-zone conversions are correct.
- Numeric precision and scale are preserved.
- Code translations use the correct reference-data version.
- Aggregations are calculated at the correct grain.

Generate tests for:
- Each transformation branch.
- Rounding boundaries.
- Leading-zero preservation.
- Case and whitespace handling.
- Lookup match and no-match behavior.

## Uniqueness

Evaluate:
- The documented business key is unique at the required grain.
- Source duplicates follow the approved duplicate-resolution rule.
- Reruns do not create unintended duplicates.
- Multiple valid relationships are not incorrectly collapsed.

Important provider rule:
- Do not assume NPI alone is unique across files, source systems, locations, affiliations, specialties, tax entities, products, networks, or effective periods.

Generate tests for:
- Exact duplicate.
- Same business key with conflicting values.
- Same NPI with distinct valid business-key components.
- Duplicate across batch boundaries.
- Duplicate arriving after the original record.

## Validity

Evaluate:
- Data type.
- Length.
- Format.
- Allowed values.
- Required check digits.
- Date ranges.
- Numeric range and sign.
- Referential lookup validity.

Generate tests for:
- Valid value.
- NULL.
- Blank.
- Minimum and maximum.
- Maximum plus one.
- Unknown code.
- Expired code.
- Future-effective code.

## Consistency

Evaluate:
- The same definition produces the same result across tables, files, reports, and interfaces.
- Status agrees with effective dates.
- Current-record flag agrees with the current effective period.
- Member, provider, plan, and claim relationships do not conflict.
- Summary totals equal underlying detail at the defined grain.

## Referential Integrity

Evaluate required relationships such as:
- Subscriber to dependent.
- Member to coverage.
- Claim to member.
- Claim line to claim header.
- Claim to provider.
- Provider to location, specialty, affiliation, or network.
- Fact to dimension surrogate key.

Generate tests for:
- Valid parent and child.
- Missing parent.
- Parent arriving late.
- Parent terminated before child effective date.
- Multiple possible parent matches.

Do not invent which relationships are mandatory.

## Effective Dating

Evaluate:
- Effective date precedes or equals termination date according to the approved rule.
- Date inclusivity/exclusivity is correct.
- Current record is correctly identified.
- Gaps and overlaps follow business requirements.
- Retroactive and future-effective changes are handled.
- Historical facts resolve to the correct dimension version.

Generate tests for:
- Before effective date.
- On effective date.
- During active period.
- On termination date.
- After termination date.
- Adjacent periods.
- Overlapping periods.
- Same-day change.
- Retroactive correction.
- Late-arriving history.

## SCD Type 1

When Type 1 applies, validate:
- The existing target value is overwritten.
- No unintended new history row is created.
- Unchanged records are not rewritten unless designed.
- Audit metadata is correct.

## SCD Type 2

When Type 2 applies, validate:
- A tracked change closes the prior version and creates a new version.
- A non-tracked change follows its documented behavior.
- Exactly one current record exists unless the model explicitly allows otherwise.
- Effective periods have no unintended gap or overlap.
- Historical records remain unchanged.
- A rerun does not create another version for the same change.
- Retroactive changes follow the approved history-rewrite rule.

## Incremental Loads

Generate tests for:
- New record.
- Changed record.
- Unchanged record.
- Deleted or terminated record.
- Late-arriving record.
- Record exactly at the watermark.
- Record immediately before and after the watermark.
- Multiple updates to the same key in one batch.
- Failed run before watermark commit.
- Rerun of identical input.
- Out-of-order input.

Validate that the watermark advances only according to the approved success rule.

## NULL Handling

Test NULL independently from:
- Empty string.
- Whitespace.
- Zero.
- Default value.
- Unknown/not-applicable code.

Validate whether NULL is preserved, defaulted, rejected, or converted. Do not infer equivalence.

## Numeric Precision and Scale

Validate:
- Maximum supported precision.
- Expected scale.
- Rounding versus truncation.
- Overflow.
- Negative value handling.
- Sum and aggregation precision.
- Currency calculations when in scope.

## Reconciliation

Capture, where applicable:
- Source records received.
- Records outside scope by approved filter.
- Records processed.
- Records inserted.
- Records updated.
- Records unchanged.
- Records rejected/quarantined.
- Target records published.

Use a reconciliation equation that matches the pipeline design. A common pattern is:

```text
In-Scope Source = Successful + Unchanged + Rejected
```

Do not use the pattern if one source record can split into multiple targets, multiple sources can merge into one target, or the design uses another grain. In those cases reconcile by both record count and business key/control totals.

## File Processing

When files are used, validate:
- File name and path.
- Header/trailer if applicable.
- Delimiter, quote, escape, encoding, and line endings.
- Column order when positional.
- Schema and data types.
- Empty file behavior.
- Duplicate file behavior.
- Partial file behavior.
- Late and missing file behavior.
- Record count or control total.
- Archive and reprocessing behavior.

## Output Quality

Each generated data test should identify:
- Input condition.
- Business key and grain.
- Transformation or quality rule.
- Target query or observable output.
- Expected accepted/rejected behavior.
- Reconciliation evidence.
