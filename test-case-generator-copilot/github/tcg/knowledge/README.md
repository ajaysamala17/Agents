# Knowledge Folder

Drop domain reference material here **before running the pipeline**. During pre-flight, the `/generate-test-cases` orchestrator lists every file in this folder and passes the file paths to every subagent, which reads them before starting its phase.

If this folder has no files besides this README, the pipeline runs without domain context and logs a warning in the final dashboard.

---

## What to include

| Type | Example | Why it helps |
|------|---------|--------------|
| **Domain glossary** | `glossary.md` — terms like "adjudication", "case worker", "FR file" | Subagents use exact domain vocabulary in test descriptions and inputs |
| **Priority policy** | `priority-policy.md` — rules for High / Medium / Low | Prioritisation stays consistent across generators |
| **Gold-standard example test cases** | `example-tests.md` — 5–10 well-written test cases from prior sprints | Anchors the quality bar to the team's actual output |
| **Persona / role definitions** | `personas.md` — actors, permissions, workflows | Subagents derive precondition and unauthorized-actor tests correctly |
| **Test data catalog** | `test-data.md` — canonical valid / invalid / boundary values per data type | Concrete inputs replace vague placeholders |
| **NFR standards** | `nfr-standards.md` — perf, security, a11y expectations | Boundary/edge specialist can cover performance thresholds |
| **Regulatory / compliance scope** | `pci-notes.md`, `hipaa-notes.md`, `gdpr-notes.md` | Negative & edge tests cover regulated data paths |
| **Prior gap-analysis lessons** | Past `tcg-validation.md` outputs (as `.md` summaries) | Prevents recurring blind spots in coverage |

---

## What NOT to include

- Raw user stories — pass those to `/generate-test-cases` as a file path or a pasted table, not here.
- The pipeline's own outputs (`TestCases.md`, `TestCaseDashboard.html`) — those land in the working directory or your output path, and hand-off files live in `.tcg-session/`.
- Very large binary files — the subagents will fail to read them and the context cost balloons.
- Secrets, credentials, or production data.

---

## Supported formats

- `.md` — preferred
- `.txt` — supported
- `.docx` — supported (converted with the bundled `.github/tcg/scripts/docx_to_md.py`, which needs only Python; no Pandoc or pip install)
- `.pdf` — supported (read directly by Copilot's file-read tool)

Everything else is skipped with a warning in dashboard Section 7.

---

## How the orchestrator uses this folder

1. **Pre-flight (before discovery):** lists every file in `knowledge/`, converts `.docx` files into `.tcg-session/converted/knowledge/`, and records the paths.
2. **Each subagent invocation:** the delegation message lists the knowledge file paths, and the subagent reads them first.
3. **Subagents use them to:**
   - Match domain terminology in test descriptions and expected results.
   - Prioritise tests consistently against documented policy.
   - Model actors and permissions in negative tests.
   - Use canonical test data instead of placeholder values.
   - Cover NFR and regulated-data paths in boundary and edge tests.

---

## Priority when knowledge conflicts with `SKILL.md`

Domain-specific files in this folder **augment** the generic rules in the `test-case-generation` skill (`.github/skills/test-case-generation/SKILL.md`) for the current run — with one exception:

- **The test case anatomy (Section 4), quality bar (Section 5), and coverage checks (Section 9) in that skill** are non-negotiable and cannot be relaxed by knowledge files.

If a knowledge file contradicts the quality bar (e.g., "we accept placeholder inputs like 'valid data'"), the subagent flags it and follows the `test-case-generation` skill — the knowledge file is treated as advisory context, not policy.

**Dashboard efficiency figures.** The dashboard shows effort-saved, automation %, and similar figures as "Not measured" because no session file contains them. If you have real numbers (for example from a previous project), put them in a file here, such as `efficiency-baseline.md`, with their source. The report will show them labelled with that source.

---

## Example folder contents

A well-set-up `knowledge/` for a claims-processing test-case run might look like:

```
knowledge/
├── README.md                    ← this file
├── glossary.md                  ← "FNOL", "adjuster", "subrogation"
├── personas.md                  ← 6 roles with permissions and workflows
├── priority-policy.md           ← High = legal/regulatory; Medium = common; Low = polish
├── test-data.md                 ← canonical valid / invalid / boundary values
├── nfr-standards.md             ← latency, retention, encryption expectations
├── compliance-scope.md          ← HIPAA + state-level insurance regs
└── example-tests.md             ← 5 gold-standard test cases from last sprint
```

Total size should stay under ~50 KB for best results. Split larger reference material into focused files rather than one dumping-ground document.
