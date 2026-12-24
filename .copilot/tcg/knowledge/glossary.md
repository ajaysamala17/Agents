# BCBSM / BCN Domain Glossary

## Purpose

This glossary provides consistent terminology for test cases created from story cards involving Blue Cross Blue Shield of Michigan (BCBSM), Blue Care Network (BCN), health-plan operations, and healthcare data engineering.

> **Usage rule:** Use the terminology defined in the story card, source-to-target mapping (STM), interface specification, or approved project document when it differs from this glossary. Do not infer an undocumented business rule from a general healthcare definition.

## Organizations and Products

### BCBSM
Blue Cross Blue Shield of Michigan, a Michigan health insurance organization.

### BCN
Blue Care Network of Michigan, an HMO-focused health plan organization associated with BCBSM.

### Commercial Plan
A non-government health benefit plan generally offered to individuals or employer groups.

### Medicare Advantage
A Medicare health plan offered by a private organization approved by Medicare. Use only when the story or source data is explicitly Medicare-related.

### HMO
Health Maintenance Organization. A plan model that commonly uses a defined provider network and may require a Primary Care Provider (PCP) and referrals.

### PPO
Preferred Provider Organization. A plan model that generally provides different benefit levels for in-network and out-of-network services.

## Member and Enrollment

### Member
An individual enrolled in a health benefit plan. Use **member**, not customer or patient, when describing eligibility, enrollment, benefits, or claims from the health-plan perspective.

### Subscriber
The person under whose contract coverage is issued. A subscriber may have dependents covered under the same contract.

### Dependent
A person receiving coverage through a subscriber's contract.

### Group
An employer or other organization through which health coverage is provided.

### Group Number
An identifier associated with an employer or group health plan.

### Member ID / Subscriber ID
An identifier used for eligibility, benefits, claims, and other plan operations. Do not assume its format, length, uniqueness scope, or relationship to a person unless specified by an approved requirement.

### Contract Number
A number identifying a subscriber contract. The exact relationship among member ID, subscriber ID, suffix, and contract number must come from project documentation.

### Eligibility
Determination of whether a member has active coverage for a specified date, service, product, or benefit.

### Enrollment
The process and data representing membership in a health plan.

### Coverage
Health benefits available to an enrolled member under a plan.

### Coverage Segment
An effective-dated period during which a member has specified coverage.

### Effective Date
The date on which a record, enrollment, affiliation, benefit, or other business relationship becomes valid.

### Termination Date
The date on which a record, enrollment, affiliation, benefit, or other business relationship ends. Whether the date is inclusive or exclusive must be defined by the applicable requirement.

### Retroactive Update
A correction or change received after the affected effective period has already begun or ended.

## Provider

### Provider
An individual or organization delivering healthcare services.

### NPI
National Provider Identifier. A 10-digit identifier assigned to healthcare providers in the United States. An NPI alone may not uniquely identify every provider location, specialty, contract, or network relationship.

### Individual Provider
A healthcare professional, such as a physician, nurse practitioner, or therapist.

### Organizational Provider
A healthcare organization, such as a hospital, facility, laboratory, or provider group.

### PCP
Primary Care Provider or Primary Care Physician. The main point of contact for care in plans that require PCP selection.

### Provider Network
A collection of providers contracted for a particular plan, product, or network arrangement.

### In-Network Provider
A provider participating in the member's applicable network for the relevant dates and service.

### Out-of-Network Provider
A provider who does not participate in the member's applicable network for the relevant dates and service.

### Provider Affiliation
A relationship between a provider and another provider, group, facility, network, location, or organization.

### Provider Specialty
A clinical or professional specialty associated with a provider, such as Family Medicine or Cardiology.

### Provider Location
A service, billing, mailing, or practice location associated with a provider. Location type and business key must come from project requirements.

### Referral
Direction or authorization for a member to receive certain services from another provider. Referral rules vary by plan and benefit.

## Claims

### Claim
A request for payment or adjudication for healthcare services provided to a member.

### Claim Line
An individual service or procedure within a claim.

### Service Date
The date on which a healthcare service was provided. A claim may contain a service-date range.

### Diagnosis Code
A code representing a diagnosis, commonly ICD-10-CM. Code set and version must be taken from project requirements.

### Procedure Code
A code representing a service or procedure, commonly CPT or HCPCS. Code set and version must be taken from project requirements.

### Billed Amount
The amount submitted by the provider for a service.

### Allowed Amount
The amount recognized by the health plan for a covered service according to applicable rules.

### Paid Amount
The amount paid by the health plan after adjudication.

### Member Liability
The amount the member is responsible for paying.

### Adjudication
The process of evaluating a claim against eligibility, benefits, pricing, authorization, and other applicable rules.

### Adjustment
A subsequent transaction that changes the result of a previously processed claim.

### Void
A transaction that cancels or reverses a previously processed claim according to defined business rules.

## Benefits and Utilization Management

### Deductible
The applicable amount a member pays before specified plan benefits begin paying.

### Copay
A fixed member payment associated with a covered health service.

### Coinsurance
A percentage of an allowed amount paid by the member.

### Out-of-Pocket Maximum
The maximum applicable member cost-sharing amount during a defined plan period.

### Prior Authorization
Approval required before certain services are provided or paid. Authorization does not by itself guarantee payment unless the applicable requirements state otherwise.

### Medical Necessity
Criteria used to determine whether a healthcare service is clinically appropriate under applicable policy.

## Data Engineering

### Source System
The system from which data originates.

### Target System
The database, file, application, or platform receiving processed data.

### STM
Source-to-Target Mapping that describes source fields, transformations, validations, and target fields.

### Business Key
One field or a combination of fields used to identify a business entity or relationship. Never assume that NPI alone is the business key unless the requirement explicitly defines it.

### Surrogate Key
A system-generated identifier used internally to identify a target record.

### SCD Type 1
Dimension processing in which an existing attribute value is overwritten and previous values are not retained in that table.

### SCD Type 2
Dimension processing in which history is retained by creating multiple effective-dated versions of a business record.

### Current Record
The version considered active or current under the target model's current-record rule.

### Effective-Dated Record
A record whose validity is controlled by effective and termination dates or timestamps.

### Incremental Load
Processing records added or changed since a prior successful processing point.

### Full Load
Processing the complete in-scope source dataset.

### Watermark
A value, timestamp, sequence, or other marker used to determine incremental-processing scope.

### Reject Record
A record that cannot be processed because it violates a validation or technical rule.

### Quarantine
A controlled location for records requiring correction, investigation, or reprocessing.

### Duplicate
Multiple records that represent the same business key and applicable effective period according to documented rules.

### Idempotency
The property that rerunning the same input does not create unintended duplicate records or inconsistent results.

### Reconciliation
Comparison of source, processed, rejected, and target data to confirm completeness and correctness.
