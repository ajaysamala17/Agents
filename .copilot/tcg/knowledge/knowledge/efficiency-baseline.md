# Test Case Generation Efficiency Baseline

## Current Status

**Baseline not yet established.**

Do not report invented effort savings or present assumptions as measured results. Until approved measurements are available, dashboards and reports should display:

```text
Not yet measured
```

## Objective

Measure whether agent-assisted test-case creation reduces effort while maintaining or improving completeness, accuracy, traceability, and reviewer acceptance.

## Measurement Unit

Capture metrics per story card and summarize by sprint, release, application, domain, and story complexity when enough observations exist.

## Metrics to Capture

| Metric | Definition |
|---|---|
| Story ID | Work-item or story-card identifier |
| Complexity | Approved Small/Medium/Large or team scale |
| Manual baseline minutes | Time required to create an equivalent approved test set manually |
| Agent generation minutes | Elapsed time to generate the initial test set |
| Human review minutes | Time spent validating, correcting, removing, and adding cases |
| Total AI-assisted minutes | Generation minutes plus human review minutes |
| Generated cases | Number of cases generated initially |
| Accepted unchanged | Generated cases approved without content changes |
| Accepted with changes | Generated cases retained after modification |
| Rejected cases | Generated cases removed as irrelevant, duplicate, or incorrect |
| Human-added cases | Required cases missed by the agent and added during review |
| Final approved cases | Number of approved cases after review |
| Requirement coverage | Applicable acceptance criteria mapped to at least one approved case |
| Defects from missed scenarios | Defects attributable to scenarios absent from the approved test set |
| Measurement source | Time entry, work-item history, reviewer log, or approved study |

## Calculations

### AI-Assisted Effort

```text
AI-Assisted Effort = Agent Generation Time + Human Review Time
```

### Effort Saved

```text
Effort Saved = Manual Baseline Effort - AI-Assisted Effort
```

### Effort Saving Percentage

```text
Effort Saving % = (Effort Saved / Manual Baseline Effort) * 100
```

Do not calculate a percentage when the manual baseline is zero or unavailable.

### Unchanged Acceptance Rate

```text
Unchanged Acceptance Rate % =
Accepted Unchanged / Generated Cases * 100
```

### Useful Retention Rate

```text
Useful Retention Rate % =
(Accepted Unchanged + Accepted With Changes) / Generated Cases * 100
```

### Miss Rate

```text
Human-Added Case Rate % =
Human-Added Cases / Final Approved Cases * 100
```

## Baseline Collection Method

1. Select a representative sample across member, provider, claims, ETL, and reporting stories.
2. Include multiple story complexities.
3. Define when timing starts and stops.
4. Capture a manual baseline from historical work or a controlled comparison.
5. Run the agent using the approved knowledge version.
6. Have a qualified tester review the output.
7. Record changes and missing scenarios.
8. Report median and range, not only an average, after a sufficient approved sample exists.
9. Record the sample size and measurement period with every summary.

## Quality Gates

Efficiency savings must not be reported alone. Pair them with:
- Requirement coverage.
- Reviewer acceptance.
- Human-added cases.
- Duplicate/irrelevant case rate.
- Defects associated with missed scenarios.

## Required Source Citation

Every reported figure must state:
- Measurement period.
- Sample size.
- Included team/application scope.
- Data source.
- Calculation method.
- Knowledge-pack or agent version when available.

## Example Recording Template

| Story ID | Complexity | Manual min | Generation min | Review min | Generated | Unchanged | Modified | Rejected | Human-added | Source |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `<story>` | `<S/M/L>` | `<measured>` | `<measured>` | `<measured>` | `<count>` | `<count>` | `<count>` | `<count>` | `<count>` | `<source>` |

The row above is a template and must not be treated as measured data.
