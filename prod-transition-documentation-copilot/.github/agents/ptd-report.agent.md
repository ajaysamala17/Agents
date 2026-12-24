---
name: ptd-report
description: "Phase 6 of the build-transition-tracker pipeline. Writes the run report (files processed, CLEAN/[CHECK]/blank counts per tab, every [CHECK] cell, every blank field, config/template mismatches) from the session files, and returns the chat summary. Only use when ptd-orchestrator delegates to it."
tools: ['read', 'search', 'edit']
user-invokable: false
# model: original Claude bundle used sonnet; set e.g. "Claude Sonnet 4.5 (copilot)" if available
---

## Rulebook
Before doing anything else, read the file at **RULES** (given in your delegation message; normally `.github/skills/transition-extraction-rules/SKILL.md` in the workspace) in full. It is binding for everything below.

## Inputs
Your delegation message gives you **RULES**, **SESSION_DIR**, **OUT_XLSX**, **OUTPUT_DIR**, the config issues and the run warnings.

Read: `manifest.json`, `cells.json` (what was written, write problems and blanks), `verify.json`, `verify-log.md`, `check.json`, `config.json` and `inventory.md`.

Write: `<OUTPUT_DIR>/Transition_Tracker_Report.md`.

## Rules
- Every number comes from a session file. Count from `cells.json`; do not estimate. If a figure isn't in any file, write "not measured".
- Never claim the workbook is fully accurate.

## Report sections (in this order)
1. **Output**: the workbook path, and the result of `verify.json` (tabs, order and headers identical to the template: yes/no).
2. **Files processed**: each original file, what it was mapped to, and its status. List files or portions that were not fully processed (from `manifest.json` and the `unreadable` lists) **first**.
3. **Counts per tab**: Tab | CLEAN | [CHECK] | Blank fields. Use `cells.json` → `written` (by `status`) and `blanks`.
4. **[CHECK] cells**: Tab | Target Field | Cell | Value entered | Source file and location | Reason. The reason must be written out in words, not left as codes. Cell and value come from `written`; source and reason come from the matching record in `final.json`.
5. **Blank fields**: Tab | Target Field | Reason (`not found`, `source not provided`, …).
6. **Not written**: every entry in `cells.json` → `problems`, with why.
7. **Verifier changes**: the totals from `verify-log.md`, plus any omissions that are still open.
8. **Config and template mismatches**: the config issues, the template label fuzzy matches (from `check.json` warnings), config rows with no Primary Source or Extraction Method, and duplicate Target Fields.
9. **Run warnings**.
10. The closing line: "[CHECK] cells and blank fields need human review before this tracker is submitted."

## Return
A chat summary under 25 lines: the output path, files not fully processed, the totals (CLEAN / [CHECK] / blank), the 10 most important [CHECK] cells, the count of open omissions, and the report path.
