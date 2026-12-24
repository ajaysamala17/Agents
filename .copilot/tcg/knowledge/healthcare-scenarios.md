# BCBSM / BCN Healthcare Scenario Library

## Purpose

This library helps the test-case generator identify healthcare-specific scenarios that may be relevant to a story. It does not create undocumented BCBSM/BCN business rules.

## Usage

1. Identify the story's domain entities and process.
2. Select only applicable scenario families.
3. Use the story, acceptance criteria, STM, benefit rules, and interface documents for exact outcomes.
4. If a required rule is missing, create a clarification item rather than inventing the expected result.

## Member and Enrollment

Consider:
- New enrollment.
- Active coverage.
- Future-effective coverage.
- Terminated coverage.
- Retroactive enrollment.
- Retroactive termination.
- Reinstatement.
- Subscriber with dependent.
- Multiple dependents.
- Coverage segment update.
- Multiple non-overlapping segments.
- Overlapping segments.
- Product or group change.
- Member identifier correction or source cross-reference.

Date perspectives:
- Before effective date.
- On effective date.
- During active period.
- On termination date.
- After termination date.

Questions the agent should not assume:
- Is the termination date inclusive?
- Can coverage segments overlap?
- Which identifier is the business key?
- How are retroactive corrections applied?

## Provider

Consider:
- New individual provider.
- New organizational provider.
- Active provider.
- Future-effective provider.
- Terminated provider.
- Reactivated provider.
- Missing or invalid NPI.
- NPI check-digit failure when validation is required.
- Multiple specialties.
- Multiple locations.
- Multiple affiliations.
- Multiple network/product relationships.
- Provider represented in BCBSM and BCN data where allowed.
- Same NPI in multiple inbound files.
- Duplicate complete business key.
- Demographic correction.
- Effective-dated affiliation change.
- Provider merge or cross-reference when specified.

Key warning:
- NPI alone may not distinguish location, affiliation, specialty, organization, network, product, source system, or effective period.

## Claims

Consider:
- Professional claim.
- Facility claim.
- Single-line claim.
- Multi-line claim.
- Original claim.
- Adjustment.
- Void/reversal.
- Exact duplicate.
- Corrected claim.
- Rejected claim.
- Active versus inactive member on service date.
- Active versus terminated provider on service date.
- Covered versus non-covered service when benefit logic is in scope.
- Zero, maximum, negative, or excessive-precision amount.
- Header/line reconciliation.
- Diagnosis and procedure-code validity when specified.
- Claim received before an eligibility or provider update.
- Late-arriving adjustment.

Do not invent claim-adjudication results, medical-policy decisions, pricing, or benefits.

## Benefits and Cost Sharing

When in scope, consider:
- Deductible not met, partially met, and met.
- Copay.
- Coinsurance.
- Out-of-pocket maximum not met and met.
- In-network and out-of-network benefit level.
- Covered and excluded service.
- Benefit limit boundary.
- Plan-year boundary.
- Family versus individual accumulator when specified.

Do not invent dollar amounts or percentages. Use the plan/test configuration supplied with the story.

## Referral

When referral logic is explicitly in scope, consider:
- Referral required versus not required.
- Valid referral.
- Missing referral.
- Expired referral.
- Service before referral effective date.
- Service after referral end date.
- Referred provider mismatch.
- Service/procedure mismatch.
- Usage/visit limit boundary when specified.

Do not assume all BCN/HMO services require referral.

## Prior Authorization

When authorization logic is explicitly in scope, consider:
- Authorization required versus not required.
- Approved.
- Denied.
- Pending.
- Cancelled.
- Expired.
- Service before authorization start.
- Service after authorization end.
- Member mismatch.
- Provider mismatch.
- Procedure/service mismatch.
- Units/visits within, at, and above the approved limit.
- Duplicate request.
- Authorization update.

Do not assume authorization guarantees payment.

## Provider Directory or Search

Consider:
- Search by name, NPI, specialty, location, network, or product when supported.
- Active provider returned for the requested date.
- Terminated provider excluded or labeled according to requirements.
- Multiple locations displayed correctly.
- Special characters in provider name.
- No-result behavior.
- Pagination and sorting.
- Unauthorized or suppressed data excluded.
- Results reflect the member's network/product when applicable.

## Healthcare Files and Extracts

Consider:
- Member roster.
- Provider roster/directory.
- Eligibility extract.
- Claims extract.
- Authorization/referral extract.
- Full and incremental files.
- Header/trailer and control totals.
- File with zero data records.
- Duplicate file.
- Late or missing file.
- Schema version change.
- PHI-safe file name, logs, storage, and transfer.

## Cross-Domain Scenarios

Consider interactions such as:
- Member active but provider terminated.
- Provider active but not in the member's applicable network.
- Claim service date outside member coverage.
- Authorization valid for member but not for provider/service/date.
- Retroactive eligibility update affecting previously processed downstream data.
- Provider affiliation update arriving after an extract was generated.
- Same business entity represented differently across source systems.

## Clarification Triggers

The agent should flag missing information when a story depends on:
- Business key.
- Date inclusivity.
- Duplicate-resolution precedence.
- Product/network scope.
- Allowed code list.
- SCD type and tracked attributes.
- Watermark behavior.
- Reject versus default behavior.
- Authorization/referral applicability.
- Performance SLA.
- Security role and permitted data scope.
