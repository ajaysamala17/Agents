# Standard Synthetic Test Data

## Purpose

This document defines reusable valid, invalid, boundary, and relationship-oriented data patterns for BCBSM/BCN test cases.

> **Safety rule:** All examples must be synthetic. Never place real member PHI, production credentials, real claim details, or unapproved production identifiers in generated test cases.

## General Test-Data Principles

- Use values that make the tested condition obvious.
- Preserve referential relationships across member, enrollment, provider, and claim records.
- Do not assume that NULL, empty string, spaces, zero, and an unknown code are equivalent.
- For identifiers, follow the format in the story, STM, data dictionary, or interface specification.
- When a check digit or code-set validation is required, use a project-approved generator or validator rather than inventing a value.

## Synthetic Person Data

Valid examples:
- First name: `Avery`
- Last name: `Testmember`
- Date of birth: `1984-06-15`
- Synthetic address: `100 Test Data Way, Lansing, MI 48900`

Boundary and invalid examples:
- NULL mandatory name.
- Maximum supported name length.
- Maximum length plus one character.
- Apostrophe: `O'Test`.
- Hyphen: `Test-Smith`.
- Leading or trailing spaces.
- Future date of birth.
- Invalid calendar date.

Do not use realistic combinations copied from production.

## Member and Subscriber Identifiers

Use project-defined format. Example placeholders:
- `MBR000000001`
- `SUB000000001`
- `GRP000001`

Scenarios:
- Valid member and subscriber relationship.
- Subscriber with one dependent.
- Subscriber with multiple dependents.
- Duplicate member identifier.
- Same person associated with multiple coverage segments where allowed.
- NULL or blank mandatory identifier.
- Identifier exceeding maximum length.
- Same identifier arriving from different source systems.

## Provider NPI

An NPI is a 10-digit identifier; use an approved synthetic NPI value that passes the required check-digit validation when the validation is in scope.

Valid categories:
- Active individual provider.
- Active organizational provider.
- Provider with one specialty and location.
- Provider with multiple specialties, locations, or affiliations.
- Provider present in both BCBSM and BCN source scopes when allowed.

Invalid and boundary categories:
- NULL when mandatory.
- 9 digits.
- 11 digits.
- Alphabetic characters.
- Special characters.
- Invalid check digit when check-digit validation is required.
- Duplicate NPI with the same business-key components.
- Same NPI with different valid locations, affiliations, networks, or source systems.

> Do not assume `NPI` alone is the target business key. Use the story or STM to identify additional key fields.

## Dates and Timestamps

Valid categories:
- Current date.
- Past effective date.
- Future effective date when allowed.
- Timestamp before and after the incremental watermark.

Boundary categories:
- Effective date equals termination date.
- Effective date one day before termination date.
- Service date equals effective date.
- Service date equals termination date.
- One millisecond/second before and after a timestamp boundary, based on target precision.
- End of month and start of month.
- End of year and start of year.
- Leap day.
- Daylight-saving transition where local time is used.

Invalid categories:
- Effective date after termination date.
- Invalid calendar date.
- Unsupported format.
- NULL mandatory date.
- Time-zone offset inconsistent with interface rules.

> Whether a termination date is inclusive must be stated in the applicable requirement; do not assume it.

## Member Eligibility

Create synthetic records for:
- Active member on the service date.
- Future-effective member.
- Member terminated before the service date.
- Member active exactly on an effective-date boundary.
- Member evaluated exactly on a termination-date boundary.
- Subscriber and dependent with aligned coverage.
- Dependent with a different coverage period where permitted.
- Multiple non-overlapping eligibility segments.
- Overlapping segments requiring rejection or resolution.
- Retroactive enrollment update.
- Retroactive termination.

## Provider Data

Create synthetic records for:
- New provider.
- Existing unchanged provider.
- Updated Type 1 attribute.
- Updated Type 2-tracked attribute.
- Active provider.
- Future-effective provider.
- Terminated provider.
- Multiple specialties.
- Multiple locations.
- Multiple network affiliations.
- Missing mandatory value.
- Invalid code.
- Duplicate business key.
- Late-arriving affiliation.

## Claims

Amount values:
- `0.00`
- `0.01`
- Typical valid positive amount.
- Maximum supported precision and scale.
- Maximum value plus the smallest supported unit.
- Negative value where not allowed.
- More decimal places than supported.

Claim scenarios:
- Single-line claim.
- Multi-line claim.
- Original claim.
- Adjusted claim.
- Voided claim.
- Exact duplicate claim.
- Same member and provider with a distinct claim key.
- Active member on service date.
- Inactive member on service date.
- Active provider on service date.
- Provider terminated before service date.
- Covered service.
- Non-covered service when benefit processing is in scope.

## Code Values

Test:
- Valid active code.
- Valid code with leading zero.
- Expired code.
- Future-effective code.
- Unknown code.
- Lowercase versus uppercase when case sensitivity matters.
- Leading/trailing spaces.
- NULL and blank.

Never invent the allowed code list. Retrieve it from the applicable reference table, data dictionary, or story attachment.

## NULL and Blank Values

Test these separately where the data type allows them:
- NULL.
- Empty string.
- One space.
- Multiple spaces.
- Valid value surrounded by spaces.
- Default value.
- Explicit unknown value.
- Zero for numeric fields.

## Strings

Test:
- Minimum valid length.
- Maximum valid length.
- Maximum plus one.
- Leading/trailing spaces.
- Apostrophe.
- Hyphen.
- Comma.
- Ampersand.
- Supported Unicode characters.
- Line break or tab in inbound files when relevant.
- Delimiter and quote characters in delimited files.

## Numeric Fields

Test:
- Zero.
- Smallest positive supported value.
- Maximum supported value.
- Maximum plus one unit.
- Negative value.
- Unexpected decimal scale.
- Leading sign.
- Numeric value represented as text.
- Overflow and underflow.

## Batch and Volume Profiles

Use:
- 0 records.
- 1 record.
- A small mixed batch containing valid and invalid records.
- Normal expected batch volume from approved project metrics.
- Peak expected volume from approved project metrics.
- Volume exceeding the peak when stress testing is approved.
- Duplicate-heavy batch.
- Highly skewed batch around one key.

If measured volumes are unavailable, state the volume parameter and request it rather than inventing a number.
