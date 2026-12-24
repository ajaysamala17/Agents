# Production Transition Documentation — GitHub Copilot multi-agent bundle

This is the GitHub Copilot (VS Code agent mode) version of the Claude Code bundle. It turns one release's deployment documents (Deployment Document, DFF migration form, Stonebranch change form, SB Mapping Workbook, POM xml and others) into the standardized **Solution Design & Production Transition** workbook. The rules, phases, agents and Python checks are the same as in the Claude version. Only the packaging changed.

`/build-transition-tracker` runs the pipeline:

```
pre-flight (scripts) → ptd-intake → 4 extractors → check/repair loop (≤3)
   → ptd-verify (independent) → [gap-fill once] → write + verify workbook (scripts) → ptd-report
```

## Layout

```
prod-transition-documentation-copilot/
├── .github/                                   ← copy this folder into your workspace root
│   ├── agents/
│   │   ├── ptd-orchestrator.agent.md          ← runs the pipeline (selectable in the agent picker)
│   │   ├── ptd-intake.agent.md                ← Phase 1: source map + verbatim inventory
│   │   ├── ptd-extract-project.agent.md       ← Phase 2: Project Details, Scope, Test Results, Checklist, …
│   │   ├── ptd-extract-scheduler.agent.md     ← Phase 2: SB Trigger / Workflows / Monitors / Success Flags / Task details
│   │   ├── ptd-extract-data.agent.md          ← Phase 2: Scala tabs, JAR to Scala, Views, UI
│   │   ├── ptd-extract-files.agent.md         ← Phase 2: Files Inbound/Outbound, Outbound File Format
│   │   ├── ptd-verify.agent.md                ← Phase 4: independent verifier (can only downgrade/remove)
│   │   └── ptd-report.agent.md                ← Phase 6: report + chat summary
│   ├── prompts/
│   │   └── build-transition-tracker.prompt.md ← the /build-transition-tracker command
│   ├── skills/
│   │   └── transition-extraction-rules/SKILL.md ← the shared rulebook, read first by every agent
│   └── ptd/
│       ├── scripts/ptd_tools.py               ← convert / config / check / write / verify
│       └── knowledge/                         ← the catalog + template (the rulebook files)
├── .vscode/settings.json                      ← turns on agent mode, skills, custom agents as subagents
├── Skill/SKILL.md                             ← the original single skill (kept as the baseline)
└── Knowledge/                                 ← the original knowledge files (unchanged)
```

## How the Claude pieces were mapped

| Claude Code | GitHub Copilot |
|---|---|
| `.claude/agents/*.md` (subagents) | `.github/agents/*.agent.md` custom agents, hidden from the picker (`user-invokable: false`) and called as subagents |
| `.claude/skills/build-transition-tracker/SKILL.md` (orchestrator, `/build-transition-tracker`) | `ptd-orchestrator.agent.md` + `prompts/build-transition-tracker.prompt.md` (the slash command) |
| `skills:` preload of `transition-extraction-rules` | `.github/skills/transition-extraction-rules/SKILL.md`; each agent is told to read it first, so it is always loaded |
| `${CLAUDE_SKILL_DIR}/scripts`, `/knowledge` | `.github/ptd/scripts`, `.github/ptd/knowledge` |
| Tools `Read`, `Grep`/`Glob`, `Write`, `Bash`/`PowerShell`, `Agent` | Tool sets `read`, `search`, `edit`, `execute`, `agent` |
| `model: opus` / `sonnet` | A commented `# model:` line in each agent. Uncomment it and set a model name your Copilot plan offers |
| `CLAUDE_CODE_FORK_SUBAGENT=0` | Not needed. Copilot subagents always start with a clean context |
| Claude's PDF reader | The orchestrator reads PDFs only if its tools can. Otherwise save them as `.docx` or `.txt` |

`ptd_tools.py` is unchanged except that `convert` now also skips `.github` and `.vscode` folders, so the knowledge workbooks are never read as sources.

## Install

1. Copy `.github/` (and `.vscode/settings.json`, or merge its three settings into yours) into the root of the folder you open in VS Code. If the folder already has a `.github/` folder, merge them.
2. Use a recent VS Code with GitHub Copilot Chat. Custom agents, agent skills and running custom agents as subagents must be available. `chat.customAgentInSubagent.enabled` is the setting that lets the orchestrator call the `ptd-*` agents. On newer versions some of these settings may already be on by default, or may not exist any more.
3. Make sure Python 3.8+ is installed (`python --version`). The script uses only the standard library, so no `pip install` is needed. **Python is required**: the accuracy checks depend on it.
4. Open Copilot Chat in **Agent** mode. Type `/` and look for `build-transition-tracker`. `ptd-orchestrator` should appear in the agent picker.
5. Optional: set a model. Each agent file has a commented `# model:` line. The Claude version used the strongest model for every agent except `ptd-report`. The extractors are where model quality matters most.
6. To update the rulebook, replace the two files in `.github/ptd/knowledge/`. Each run reads them fresh.

## Run

Put one release's documents in a folder, then in Copilot Chat:

```
/build-transition-tracker C:\Releases\SBP1015618 C:\Releases\SBP1015618\out
```

You can also pick **ptd-orchestrator** in the agent picker and type the two folders.

The pipeline runs many terminal commands and writes many session files. Approve them when Copilot asks, or allow-list `python` / `py` terminal commands for this workspace so the run is not interrupted.

**Outputs:**
- `out/Transition_Tracker_<id>.xlsx`
- `out/Transition_Tracker_Report.md`
- `.ptd-session/`: every intermediate file. Earlier sessions are renamed, never deleted.

## Things to know

- **Subagents are required.** If the orchestrator cannot call the `ptd-*` agents, it stops and tells you, rather than doing the work itself. The verifier is only independent if it is a separate agent.
- **Parallel extractors.** The four extractors run in parallel if your Copilot version runs subagents in parallel. Otherwise they run one after another. The result is the same either way.
- **Copilot coding agent / Copilot CLI.** They also read `.github/agents` and `.github/skills`. The pipeline is written for VS Code agent mode, but it should work wherever custom agents can be called as subagents and Python can run.
- **Project Scope** is a grid: scope items × *Implementation - New / Change*. The extractor puts "Yes" in the column the evidence supports, and never writes "No" based only on absence.
- **Three config rows have no Primary Source** (C010–C012: Data Flow Diagram, Agile/BRD and Post-Implementation Validation links). They are always left blank, and the report lists them.
- **Catalog and template label typos** (for example "Physical" vs "Physcial") are matched approximately, and listed in the report as mismatches.
- `.doc` and `.xls` files must be saved as `.docx` / `.xlsx`. Embedded Excel/Word files inside Word documents are extracted as their own sources.
- **Accuracy:** every cell carries a verbatim evidence quote that `ptd_tools.py check` verifies against the source text, and `write` refuses anything ungrounded. [CHECK] cells and blank fields still need human review.
