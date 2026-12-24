---
name: test-case-generation
description: Craft-level quality bar for generating execution-ready test cases from user stories and acceptance criteria - inventory hygiene, test-case anatomy, positive / negative / boundary / edge rules, coverage checks A-F, and report data provenance. Use whenever building a user-story inventory, generating or validating test cases, or reporting on a test suite.
---

# Test Case Generation Skill

This skill is the **quality bar and craft reference** for every subagent in the `/generate-test-cases` pipeline. The orchestrator handles *what runs when*; this file handles *what "good" looks like* for the generated test cases themselves.

Every `tcg-*` subagent reads this file first: the orchestrator passes its absolute path as `SKILL_FILE` in every delegation message. Anything below overrides looser defaults in the subagent prompts.

`<SESSION_DIR>` below means the absolute session folder path the orchestrator gives you in its delegation message.

---

## 1. When to apply

| Subagent | How to use this skill |
|----------|------------------------|
| `tcg-discovery` | Sections 2, 3 - inventory hygiene & atomic AC extraction |
| `tcg-positive-tests` | Sections 4, 5, 6 - happy-path structure & AC-mapping rules |
| `tcg-negative-error-tests` | Sections 4, 5, 7 - negative/error scenarios & ERR-mapping |
| `tcg-boundary-edge-tests` | Sections 4, 5, 8 - boundary vs edge classification |
| `tcg-validation` | Sections 9, 10 - five coverage checks & gap routing |
| `tcg-report` | Sections 11, 12 - report integrity & data provenance |

---

## 2. Core principles

**Every test traces to at least one requirement artifact.**
- Every test case must reference at least one `US-xxx` (through its Test Case ID) and at least one bracketed inventory ID: `[AC-xxx-n]`, `[ERR-xxx-n]`, `[IN-xxx-n]`, or `[OUT-xxx-n]`.
- Untraceable test cases are invalid - reject or rewrite them.

**Preserve exact AC wording in the inventory.**
- The discovery phase never paraphrases. Downstream subagents match on exact IDs and reference exact text.

**Concrete inputs, deterministic outcomes.**
- Test cases use specific example data (`amount = 10000.00 USD`, not `a large amount`).
- Expected results are observable without inspecting internal state.

**One subagent, one job.**
- Positive subagent produces ONLY `Type: Positive`.
- Negative subagent produces ONLY `Type: Negative`.
- Boundary/Edge subagent produces ONLY `Type: Boundary` or `Type: Edge`.
- Cross-type generation belongs to no one - it violates the pipeline contract.

**Never invent requirements.**
- If the user story lacks an input, output, or error scenario, the subagent flags the assumption in the test case's Description - it does not silently invent one, and it never creates new inventory IDs.

---

## 3. Discovery - required inventory shape

The `tcg-discovery` subagent writes `<SESSION_DIR>/tcg-inventory.md` with, per user story:

- `US-xxx` - user-story ID, preserved from input if present, else auto-assigned sequentially (`US-001`, `US-002`, ...).
- `Epic`, `Actor`, `Module`, `Story Type`, `BRD Reference` - copied as-is (`(none provided)` if absent).
- `User Story` - full As-a / I-want / So-that text, verbatim.
- `AC-<key>-1`, `AC-<key>-2`, ... - each acceptance criterion as an atomic item, tagged `(success)` or `(error)`.
- `IN-<key>-n` - each input field / parameter.
- `OUT-<key>-n` - each output field / observable result.
- `ERR-<key>-n` - each explicit error scenario.

`<key>` is the story ID without its `US-` prefix (`US-01` → `AC-01-1`; `US-007` → `AC-007-1`). If the story ID has no `US-` prefix, use the whole ID.

**AC kind tag.** `(error)` when the AC describes rejection, an error message, a failure, a rollback, or other error-handling behavior; otherwise `(success)`. The tag decides which generator owns the AC (Section 9). It is the only thing discovery adds to the line; the AC text after it stays verbatim.

**Rules:**
- Split ACs by newline, bullet, or numbered item - one atomic AC per ID.
- **Gherkin ACs:** each `Then` clause and each `And` / `But` clause that follows a `Then` is one AC. `Given` / `When` clauses (and `And` clauses before the first `Then`) are scenario context, not ACs: record them verbatim under the story's Scenario Context. Multiple `Scenario:` blocks continue the same AC numbering.
- Never merge two ACs into one entry.
- Never drop a row because it has empty columns - record `(none provided)` and let generators derive from context.
- IDs are stable within a run; downstream subagents match on exact IDs.

---

## 4. Test case anatomy - the required shape

Every test case in every generator's output must have this exact structure:

```markdown
### Test Case ID: TC_<US-ID>_<TypeCode><NN>
**Title:** <short descriptive title>
**Type:** Positive | Negative | Boundary | Edge
**Priority:** High | Medium | Low

**Description:**
<what this test validates in one sentence; note any assumption here>

**Preconditions:**
- <condition 1>
- <condition 2>

**Inputs:**
- [IN-xxx-n] <input field> = <concrete value>
- <additional input> = <concrete value>

**Test Steps:**
1. <step 1>
2. <step 2>
3. <step 3>

**Expected Results:**
- [OUT-xxx-n] <observable outcome tied to an inventory output>
- <other observable outcome>

**Acceptance Criteria Covered:**
- [AC-xxx-n] <exact AC text>

**Error Scenarios Covered:**
- [ERR-xxx-n] <exact error text>   ← or "(none - positive test)" / "(none - boundary test)" / "(none - edge test)"
```

- **TypeCode:** `P` (Positive), `N` (Negative), `B` (Boundary), `E` (Edge). `NN` is a two-digit sequence **per story per type code**, starting at `01` (`TC_US-01_P01`, `TC_US-01_P02`, `TC_US-01_N01`, ...). A gap-fill uses the next unused number for that story and type.
- **Tagging inputs and outputs:** when an Inputs line uses an inventory input, start it with that `[IN-xxx-n]`. When an Expected Results line checks an inventory output, start it with that `[OUT-xxx-n]`. Check D counts these tags.
- **Priority:** follow a priority policy from the knowledge folder if one exists. Otherwise: High = core business rule, data integrity, money, security, or regulatory behavior; Medium = common path or common error; Low = cosmetic or rare.
- Separate test cases with a line containing only `---`.

---

## 5. Quality bar - non-negotiable per test

A test case is valid ONLY when ALL of these hold:

- [ ] Traces to exactly one `US-xxx`, through its Test Case ID.
- [ ] References at least one bracketed `AC-`, `ERR-`, `IN-`, or `OUT-` ID that exists in the inventory for that same story.
- [ ] `Type` is exactly one of `Positive` / `Negative` / `Boundary` / `Edge` - no compound types.
- [ ] Inputs use concrete example values, not placeholders like "valid value" or `<value>`.
- [ ] Expected Results are observable (UI state, data change, response payload, error code, file content, log entry) - never "the system works".
- [ ] Preconditions establish enough state that Test Steps are deterministic.
- [ ] Every Input field in the inventory appears (as `[IN-...]`) in at least one test's Inputs/Test Steps for that story.
- [ ] Every Output field in the inventory appears (as `[OUT-...]`) in at least one test's Expected Results for that story.

---

## 6. Positive test rules

- At least ONE positive test per user story that has at least one `(success)` AC.
- At least ONE positive test per `(success)` AC.
- Inputs are valid, preconditions are normal, outcome is a success path.
- The `Acceptance Criteria Covered` list must reference the exact `AC-xxx-n` IDs the test validates.
- `Error Scenarios Covered` is `(none - positive test)`.

**Do NOT** generate any negative, boundary, or edge tests, and do not cover `(error)` ACs - those belong to the negative specialist.

---

## 7. Negative & error test rules

- At least ONE negative test per `ERR-xxx-n` in the inventory.
- At least ONE negative test per `(error)` AC, referencing that AC ID in `Acceptance Criteria Covered`.
- Explicit error scenarios come first - every ERR ID must appear in an `Error Scenarios Covered` line in `tcg-negative.md`.
- Derived negatives cover: invalid input types/formats/ranges, missing mandatory fields, unauthorized actors (when the Actor field implies roles), precondition violations, malformed data. A derived negative still needs at least one inventory ID (usually the `[IN-...]` it corrupts, or the AC it protects).
- Expected Results assert the specific error-handling response (error code, message, rollback, retry) - never "the operation fails".

**Do NOT** generate positive, boundary, or edge tests.

---

## 8. Boundary vs edge - precise classification

| Type | Trigger | Examples |
|------|---------|----------|
| **Boundary** | Numeric range, string length, date range, collection size implied by Inputs/ACs | min valid, max valid, one below min, one above max, exact threshold |
| **Edge** | Unusual-but-valid condition without a numeric boundary | empty collection, single-item collection, max capacity, Unicode/emoji, concurrent access, DST transition |

**Rules:**
- Tag every test with `Type: Boundary` OR `Type: Edge` - never both.
- At least ONE boundary or edge test per user story (satisfies test type diversity in Check E).
- Boundary tests reference the specific input/AC that defines the range (`[IN-...]` in Inputs and/or `[AC-...]` in Acceptance Criteria Covered).
- Edge tests describe the unusual condition explicitly in Description and still carry at least one inventory ID.

**Do NOT** generate happy-path or explicit-error tests.

---

## 9. Validation - the five checks

`tcg-validation` runs these against the three generator files, using the deterministic checker (`.github/tcg/scripts/tcg_tools.py check`) when Python is available. All must PASS before Phase 6.

| Check | Rule | Route gap to |
|-------|------|--------------|
| **A: User Story Coverage** | Every `US-xxx` in inventory has ≥1 test in any generator file | `tcg-positive-tests` |
| **B: Acceptance Criteria Coverage** | Every `AC-xxx-n` in inventory appears in ≥1 test's `Acceptance Criteria Covered` | `tcg-positive-tests` for `(success)` ACs; `tcg-negative-error-tests` for `(error)` ACs |
| **C: Error Scenario Coverage** | Every `ERR-xxx-n` in inventory appears in ≥1 test's `Error Scenarios Covered` in `tcg-negative.md` | `tcg-negative-error-tests` |
| **D: Input/Output Field Coverage** | Every `IN-xxx-n` appears in ≥1 test's Inputs/Test Steps; every `OUT-xxx-n` appears in ≥1 test's Expected Results | `tcg-positive-tests` (default) |
| **E: Test Type Diversity** | Every `US-xxx` has ≥2 distinct Test Types across all generator files | No Boundary/Edge yet → `tcg-boundary-edge-tests`; else no Negative → `tcg-negative-error-tests`; else `tcg-positive-tests` |

A check with nothing to cover (for example, zero ERR items in the inventory) is PASS with coverage `N/A`.

**Gap format is fixed and machine-routable** - see `tcg-validation` for the exact line format.

**Retry budget:** up to 4 retries per check per run. After that, log a warning in the final dashboard and proceed.

---

## 10. Anti-patterns - reject or flag on sight

1. **Untraceable test** - no `US-xxx`, `AC-xxx-n`, `ERR-xxx-n`, `IN-xxx-n`, or `OUT-xxx-n` reference. Reject.
2. **Compound-type test** - `Type: Positive/Negative`. Split into two tests.
3. **Vague expected result** - `Then the system works` / `Then the response is correct`. Rewrite with observable outcome.
4. **Placeholder inputs** - `Input: valid data`. Replace with concrete example.
5. **Paraphrased AC in inventory** - discovery must preserve exact wording. Rewrite verbatim.
6. **Missing AC coverage** - an AC in the inventory with no matching `AC-xxx-n` in any test's `Acceptance Criteria Covered`. Route per Check B.
7. **Silent ERR skip** - an ERR in the inventory with no matching test in `tcg-negative.md`. Route to the negative specialist.
8. **Boundary test tagged as Edge (or vice versa)** - mis-classification breaks Check E. Retag per Section 8.
9. **Cross-type generation** - a specialist emitting a test outside its type. Move the test to the correct file.
10. **Fabricated inventory items** - a generator inventing an AC/ERR/IN/OUT ID not present in `tcg-inventory.md`. Drop and log.
11. **Invented metrics in the report** - the report subagent computing or estimating numbers from anything other than session files. Rederive from `<SESSION_DIR>/tcg-metrics.json` / `tcg-validation.md`.
12. **Duplicate Test Case IDs** - two tests with the same ID. Renumber the later one to the next unused number.

---

## 11. Report integrity - Check F

`tcg-report` MUST verify all of these before returning (`tcg_tools.py verify` automates them):

- [ ] `TestCases.md` and `TestCaseDashboard.html` both exist at the output path.
- [ ] `TestCases.md` contains every test case from the generator files, and no others.
- [ ] Every test case ID also appears in the HTML dashboard (Test Case Index appendix).
- [ ] Every number on the dashboard that comes from session data is wrapped in an element with a `data-metric="<key>"` attribute, and equals the value of that key in `tcg-metrics.json` (percentages within ±1%).
- [ ] The dashboard is self-contained (no external CDN scripts, fonts, stylesheets, or images).
- [ ] Every `US-xxx` from the inventory appears in the dashboard - including 0-test rows if the story has zero tests.

Any failure → regenerate the affected artifact once; if it still fails, log the discrepancy in dashboard Section 7 and surface it to the orchestrator.

---

## 12. Data provenance - where every number comes from

| Value | Source |
|-------|--------|
| Total test cases, by type, by priority | `tcg-metrics.json` → `counts` |
| Coverage % per check | `tcg-metrics.json` → `checks` (same numbers as `tcg-validation.md`) - never recompute in the report |
| AC / ERR / IN / OUT gap lists | `tcg-validation.md` - "Check B/C/D Gaps" |
| Per-story and per-epic counts, epic coverage %, risk level | `tcg-metrics.json` → `stories`, `epics` |
| Test Quality Index and sub-scores | `tcg-metrics.json` → `quality` (formula in Section 13) |
| Attempts per check | `tcg-validation.md` - Summary table |
| Check F status | `tcg-checkf.json` |

The report subagent is aggregation-only. **No recomputation, no derivation, no invention.** If a value is missing, render `—`.

Dashboard figures that no session file can supply - defect detection potential, AI confidence, defect leakage reduction, effort saved, execution time reduction, regression acceleration, automation %, forecasts, "autonomous simulation" results - render as `—` with the note "Not measured in this run". The one exception: a knowledge-folder file that states the value and its source (for example, an efficiency baseline from a prior project). Then show the value labelled with that source.

---

## 13. Derived figures with fixed formulas

These are computed by `.github/tcg/scripts/tcg_tools.py check`, never by hand:

- **Epic coverage %** = the lower of the epic's AC coverage % and ERR coverage % (ignoring whichever is N/A).
- **Epic risk level** = Low (≥95%), Medium (80-94.9%), High (<80%), N/A if nothing to cover.
- **Quality sub-scores** (each 0-100): Coverage = mean of checks A-E coverage %; Traceability = % of tests with a valid, same-story inventory ID and no fabricated IDs; Concreteness = % of tests with no placeholder input or vague expected result flagged; Structure = % of tests with every required section, valid Type/Priority, matching ID code, no duplicate ID, and no cross-type placement.
- **Test Quality Index** = rounded mean of the four sub-scores.

---

## 14. Quick self-check before emitting a phase output

Ask, in order:
1. Does every test in my output trace to a real inventory ID for the same story?
2. Are my `Type:` values exactly one of Positive / Negative / Boundary / Edge?
3. Are Inputs and Expected Results concrete and observable, with `[IN-...]` / `[OUT-...]` tags where they apply?
4. Have I stayed inside my specialist role - no cross-type generation?
5. Are there any anti-patterns from Section 10 in my output?

If any answer is uncertain, the phase output is not ready.

---

## 15. Interaction with the orchestrator

- **Phase 5 validation** treats Section 9's routing table as authoritative - every gap goes to exactly one specialist.
- **Gap-fill retries** use narrow instructions (e.g., "Generate ONLY the missing negative test for ERR-02-3"). The specialist appends to its existing session file rather than rewriting it.
- **Self-learning:** `tcg-validation` lists any *new* anti-pattern it notices under "Learning Candidates" in its report, as a candidate addition to Section 10. A human decides whether to add it here.
- When the knowledge folder contains domain glossaries or coverage policies, they augment - but do not override - the quality bar in Section 5 or the coverage checks in Section 9. If a knowledge file contradicts them, flag it and follow this skill.
