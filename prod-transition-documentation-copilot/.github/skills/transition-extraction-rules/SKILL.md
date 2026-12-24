---
name: transition-extraction-rules
description: Shared rulebook for the production transition tracker pipeline - CLEAN / [CHECK] / BLANK outcomes, reason codes a-h, evidence rules, and the JSON record format every ptd-* agent reads and writes. Use whenever extracting, verifying or reporting transition tracker values from deployment documents.
---

# Transition extraction rules (shared by every ptd-* agent)

**Accuracy matters more than completeness. A blank or [CHECK] cell is always better than a wrong value.**

## 1. The rulebook files

- **Config** (`config.json`, built from `Consolidated_Field_Mapping_Catalog_All_Batches.xlsx`). One record per Target Field with an `id` (`C002` = catalog row 2) and the columns: Sheet Name, Target Field, Expected Type, Primary Source, Secondary Source, Observed Label / Pattern, Example Value, Extraction Method, Validation Rule, Confidence, Notes.
  - **Expected Type** tells you what to look for. A type difference alone is not a [CHECK] reason unless the Validation Rule requires the type.
  - **Example Value** is for orientation only. Never copy it, and never use it as a pass/fail test. A value that differs from it is NOT a [CHECK] reason.
  - **Confidence** is informational. It never triggers [CHECK] on its own, and it is never a reason to skip a field.
  - **Notes** carry fallback logic and extraction guidance. Follow them.
- **Template** (`template.json`, built from the transition template workbook): tab names, headers and row labels. The template is never altered except by filling empty cells, and only the script writes the workbook.

## 2. Sources

Every source document has been converted to a text file in `<SESSION_DIR>/sources/`. Read these files with your file-read tool. Line numbers in your evidence are the 1-based line numbers of the text file (the text-search tool reports them; when you read a line range, count from the range's first line). The checker tolerates a few lines of drift, but the quote itself must be exact.

- In `.docx` conversions, tables appear as `| cell | cell |` rows between `[TABLE]` and `[/TABLE]`, and headings start with `#`. Hyperlinks appear as `<link: TARGET | display: TEXT>`. For link fields, always take TARGET, never the display text.
- In `.xlsx` conversions, each sheet starts with `## SHEET: name` and each row is `R<n>: A=… | B=…`.
- `manifest.json` maps each text file back to the original document. Match a config source name (for example "Deployment document", "Migration form", "SB Migration List", "POM files") to the files using the mapping in `<SESSION_DIR>/inventory.md`.
- If the config's Primary and Secondary sources were not provided, the field is BLANK with the reason `source not provided`. Never fill it from another file unless the config names that file.
- Read large files section by section (chunks of up to 400 lines). Never skim, truncate or skip silently. If you could not read part of a file, say exactly which part in your summary.

## 3. Outcomes: exactly one per cell

- **CLEAN.** All of these hold: the value comes from the Primary Source, it sits under the exact Observed Label / Pattern, there is a single unambiguous candidate, and it passes the Validation Rule. The value is copied **verbatim**: no paraphrasing, normalizing, calculating, summarizing or inferring, unless the Extraction Method or Notes explicitly say so. (If they do, the value is not verbatim, so it is CHECK with reason f.)
- **CHECK.** A value was found but does not fully match the config. Give at least one reason code:
  - **a** fails the Validation Rule as written (not because it differs from the Example Value)
  - **b** the label only partially or approximately matches the Observed Label / Pattern
  - **c** multiple candidate values exist and one was chosen
  - **d** the value came from the Secondary Source or a Notes fallback
  - **e** Primary and Secondary sources disagree (enter the Primary value)
  - **f** the value is inferred, derived, summarized or interpreted rather than read directly
  - **g** the Extraction Method is ambiguous for this document's layout
  - **h** the value is truncated, garbled or poorly formatted in the source
- **BLANK.** Not found in any permitted source. Never fabricate, guess, or fill with defaults or Example Values.
- **Do NOT mark CHECK only because** the value differs from the Example Value (in content, length, wording or case), the Validation Rule is blank, or the value is longer or shorter than the example. A value clearly found under the exact label in the Primary Source that passes the rule is CLEAN.
- If you are genuinely unsure between CLEAN and CHECK, and the doubt comes from a reason in a–h, choose CHECK.

## 4. Validation Rules

Validate only against the Validation Rule, as written. A blank rule means there is nothing to validate. A format rule (a date format, a naming pattern) is checked against the rule, not against the example's characters. A rule that says "Workbook LOV" means the value must be one of the values in `template.json` → `lovs` for that column. A CLEAN value outside the LOV is rejected by the checker.

## 5. Table tabs and rows

- **Label tabs** (Project Details & Links, Test Results, Blue Access Roles): one value per label. Give `field` only.
- **Project Scope** is a grid. Give `row_label` (the scope item, exactly as in the template's column A) and `field` (`Implementation - New` or `Implementation - Change`).
- **Column tabs** (all others): one record per cell, with `row` = the data-row number (1 = the first row under the header). Every cell of one real-world item (one task, one file, one table) shares the same `row`. Rows run 1, 2, 3… with no gaps, in the order the items appear in the Primary Source.
- Follow each field's Notes about how to form rows (for example "one row per task", or "if multiple tasks produce the same file, one row per task").
- Do not merge or de-duplicate items across source files.
- Never write into a template cell that already has content. Never add tabs, columns, comments or highlighting.

## 6. Record format (`extract-<group>.json`)

```json
{
  "group": "files",
  "cells": [
    {
      "id": "C042",
      "tab": "Files - Outbound",
      "field": "File Pattern Name",
      "row": 1,
      "value": "*_MED_BCNA_YTD_YYYYMMDD_HHMMSS.txt.gz",
      "status": "CLEAN",
      "reason": "",
      "evidence": {"file": "Deployment_Doc.docx.txt", "line": 412, "quote": "| *_MED_BCNA_YTD_YYYYMMDD_HHMMSS.txt.gz | Monthly |"}
    }
  ],
  "blanks": [
    {"id": "C046", "tab": "Files - Outbound", "field": "File Contact Name #1", "reason": "not found"}
  ],
  "notes": ["Deployment_Doc.docx.txt lines 900-1020 are an image caption list; nothing extractable"]
}
```

- `value` is the bare value. **Never** include the `[CHECK] ` prefix: the script adds it from `status`.
- `reason`, when status is CHECK, starts with the code(s), then a short explanation: `"d,f: taken from Migration form; derived from task name"`.
- `evidence.quote` is copied character for character from the source text file (whitespace may differ). For CLEAN, the value must appear inside the quote. Keep quotes short: one table row or one sentence.
- Every config `id` in your group appears at least once, either in `cells` or in `blanks`. For column tabs, a field that is filled for some rows and not for others needs no blank record for the empty rows.
- Blank reasons: `not found`, `source not provided`, `no explicit relationship`, `config has no extraction rule`.
- Write the file as valid UTF-8 JSON (no comments, no trailing commas). Create or overwrite it as a whole file.

## 7. What the checker enforces (`ptd_tools.py check`)

The checker rejects any of the following: an evidence quote that is not in the file; a CLEAN value that is not inside its quote; CHECK without a code; a value equal to a long Example Value that appears in no source; a CLEAN value outside the LOV; a CLEAN Stonebranch name that is not in the inventory; a field or row label not in the template; two records for the same cell; a config id that was never covered. Errors are routed back to the agent that wrote the record.
