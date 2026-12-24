# Test Case Generator — GitHub Copilot Bundle

Turns a user-story backlog into an execution-ready test suite (positive, negative, boundary and edge tests) with coverage validation and a self-contained HTML dashboard.

The `TestCaseGenerator` agent drives six subagents one after another: discovery → positive → negative & error → boundary & edge → validation (up to 4 gap-fill retries per check) → report.

---

## Layout

```
test-case-generator-copilot/
├── README.md
└── .github/                                   ← copy this folder into your project root
    ├── agents/
    │   ├── TestCaseGenerator.agent.md         ← orchestrator (pick it in the agents dropdown)
    │   ├── tcg-discovery.agent.md             ← Phase 1
    │   ├── tcg-positive-tests.agent.md        ← Phase 2
    │   ├── tcg-negative-error-tests.agent.md  ← Phase 3
    │   ├── tcg-boundary-edge-tests.agent.md   ← Phase 4
    │   ├── tcg-validation.agent.md            ← Phase 5
    │   └── tcg-report.agent.md                ← Phase 6
    ├── prompts/
    │   └── generate-test-cases.prompt.md      ← /generate-test-cases slash command
    ├── skills/
    │   └── test-case-generation/SKILL.md      ← quality bar every subagent reads first
    └── tcg/
        ├── scripts/
        │   ├── tcg_tools.py                   ← coverage checker, assembler, Check F verifier
        │   └── docx_to_md.py                  ← Word → Markdown (standard library only)
        └── knowledge/
            └── README.md                      ← drop domain reference files here (empty by default)
```

## Requirements

- VS Code with GitHub Copilot Chat, in **Agent** mode, with custom agents and subagents available (a recent VS Code release).
- Python 3.8+ on the PATH (`python3`, `python` or `py -3`). The scripts use only the standard library — no `pip install`. Without Python the pipeline still runs, but validation and Check F are counted by the model, which is less reliable.

## Install

1. Copy the `.github/` folder into the root of the project you open in VS Code. If the project already has `.github/`, merge the folders.
2. Reload VS Code.
3. Check it loaded: in Copilot Chat the agents dropdown should list **TestCaseGenerator**, and typing `/` should show **generate-test-cases**. The six `tcg-*` agents are hidden from the dropdown (`user-invocable: false`) because only the orchestrator should call them.

## Run

Put your stories in the project, for example `docs/02-user-stories.md`, then in Copilot Chat:

```
/generate-test-cases docs/02-user-stories.md
```

or with an output folder:

```
/generate-test-cases docs/02-user-stories.md output
```

You can also pick **TestCaseGenerator** in the agents dropdown and paste a user-story table. With no input it looks for `02-user-stories*.md` or `user-stories/*.md`.

Accepted inputs: Markdown or text (table format, or section format with Gherkin acceptance criteria), Word `.docx`, or PDF. Domain knowledge (glossary, personas, test data, priority policy...) goes in `.github/tcg/knowledge/` — see the README there.

**Approvals.** The pipeline creates many files in `.tcg-session/` and runs Python in the terminal. Allow those tools for the session (or enable auto-approve for this workspace) to avoid approving each step.

**Model.** No `model:` is set, so every agent uses the model picked in the chat. To pin one, add a `model:` line to the frontmatter of any `.agent.md` file (for example a cheaper model for `tcg-validation` and `tcg-report`, since the scripts do their counting).

## Outputs

| File | Written by |
|------|-----------|
| `<output>/TestCases.md` | tcg-report (via `tcg_tools.py assemble`) |
| `<output>/TestCaseDashboard.html` | tcg-report |
| `.tcg-session/tcg-inventory.md` | tcg-discovery |
| `.tcg-session/tcg-positive.md`, `tcg-negative.md`, `tcg-boundary-edge.md` | the three generators |
| `.tcg-session/tcg-validation.md`, `tcg-metrics.json` | tcg-validation (via `tcg_tools.py check`) |
| `.tcg-session/tcg-checkf.json` | tcg-report (via `tcg_tools.py verify`) |

Nothing is deleted between runs: each run moves the previous session files, plus copies of the previous outputs, into `.tcg-session/previous-run-<timestamp>/`. Consider adding `.tcg-session/` to `.gitignore`.

## Troubleshooting

- **Tool names.** The agents use the Copilot tool sets `read`, `edit`, `search`, `execute`, `todo` and `agent`. Older VS Code versions named some differently (`runCommands` for `execute`, `runSubagent` for `agent`). If an agent can't run commands or call subagents, update VS Code or rename those entries in the `tools:` lines.
- **Subagents not found.** The orchestrator's `agents:` list must match the `name:` of each `tcg-*` file exactly.
- **No Python found.** The pipeline continues in manual mode and says so in dashboard Section 7.

---

## License

Internal Accenture use. Do not redistribute outside client engagements without approval.
