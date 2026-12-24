---
name: production-transition-documentation
description: Consolidates deployment transition documents (Deployment Document, DFF migration form, Stonebranch scheduler change form, SB Mapping Workbook, POM xml, and other supporting files) into a standardized multi-tab Excel transition tracker, using a config-driven field mapping catalog and a fixed transition template. Use this skill whenever the user asks to build, populate, or refresh a transition tracker, production transition workbook, or solution design and production transition sheet from release or deployment documents, even if they do not mention the config or template by name. Values are copied verbatim, fields not found are left blank, and any value that does not match the config is prefixed with "[CHECK]" for human review.
---

# Production Transition Documentation

Consolidate release/deployment transition documents into a standardized, multi-tab Excel transition tracker.

**Accuracy matters more than completeness. A blank or [CHECK] cell is always better than a wrong value.**

## Bundled reference files (the rulebook)

Keep these two files in this skill folder, under `references/`. Always read the current versions from the folder. Never rely on values remembered from earlier conversations. If either file is updated, the new version is authoritative.

1. `references/Consolidated_Field_Mapping_Catalog_All_Batches.xlsx` is the CONFIG SHEET. Its columns:
   - **Sheet Name**: the output tab this field belongs to
   - **Target Field**: the column header to populate
   - **Expected type**: the kind of value expected (for example text, date, number). Use it to know what to look for. A type difference alone is NOT a reason to mark [CHECK] unless the Validation Rule requires that type.
   - **Primary Source**: the document to check first
   - **Secondary Source**: the fallback document if not found in the Primary Source
   - **Observed Label/Pattern**: the label, heading, or pattern to scan for in the source
   - **Example Value**: a sample of what the value looks like, for orientation only. Never copy it into the output, and never use it as a pass/fail test. A value that differs from the Example Value is NOT a reason to mark [CHECK]. Real values will almost always differ from the example.
   - **Extraction Method**: how to extract it (value lookup, table scan, title scan, etc.)
   - **Validation Rule**: the rule the extracted value must satisfy
   - **Confidence**: the config's own confidence rating for this mapping. Informational only. It does not by itself trigger [CHECK] and must not be used to skip a field.
   - **Notes**: additional fallback logic or extraction guidance. Follow it when locating the value.
2. `references/Informatics Environment - Data Engg - Solution Design & Production Transition (Template).xlsx` is the TRANSITION TEMPLATE. It defines tab names, tab order, column headers, and formatting. **The template must not be altered** beyond filling in values.

## Input files (provided by the user each run)

1. Deployment Document (Word)
2. DFF migration form (Word) [optional]
3. Stonebranch (SB) scheduler change form (Excel) [optional]
4. SB Mapping Workbook [optional]
5. POM file (xml) [optional]
6. Others (Word, Excel, XML, PDF, PowerPoint, etc.) [optional]

If an optional file is not provided, leave its fields blank and report them as "source not provided". Never fill them from another file unless the config names that file as the source.

## Processing rules

- Process large files section by section. Never skim, truncate, or skip content silently.
- If any file cannot be fully processed, state exactly which file and which portion at the start of the response.
- Extract only what is explicitly written in the source. Copy values verbatim.
- Do not paraphrase, normalize, calculate, summarize, or infer values from context, file names, or general knowledge, unless the config's Extraction Method or Notes explicitly instructs it.

## How to build the output

1. Read the config sheet and the template fully before extracting anything.
2. Start from a copy of the template. Keep its tab names, tab order, column headers, and formatting exactly. Do NOT add tabs, columns, rows, comments, notes, highlighting, or any other content. The only permitted marking is the `[CHECK] ` prefix described below.
3. For each Target Field, check the Primary Source first, then the Secondary Source if not found, following the Notes column. Locate the value using Observed Label/Pattern and Extraction Method.
4. Validate every extracted value against its Validation Rule, and ONLY the Validation Rule. Do not compare the value to the Example Value, and do not infer extra rules from it. If the Validation Rule is blank, there is nothing to validate, so skip this step for that field. If the Validation Rule describes a format (for example a date format or a naming pattern), check the value against that rule as written, not against the example's exact characters, length, or wording.
5. Apply exactly one outcome per cell:
   - **CLEAN**: the value comes from the Primary Source, matches the Observed Label/Pattern exactly, has a single unambiguous candidate, and passes the Validation Rule. Enter it as is.
   - **[CHECK]**: a value was found but does not match the config. Enter the value prefixed with `[CHECK] `. Use this when any of these apply:
     - a. the value fails the Validation Rule as written in the config (not because it differs from the Example Value)
     - b. the label only partially or approximately matches the Observed Label/Pattern
     - c. multiple candidate values exist and one was chosen
     - d. the value came from the Secondary Source or a Notes-column fallback
     - e. Primary and Secondary sources disagree (enter the Primary value)
     - f. the value is inferred or interpreted rather than read directly
     - g. the Extraction Method is ambiguous for this document's layout
     - h. the value is truncated, garbled, or poorly formatted in the source
   - **BLANK**: not found in any permitted source. Leave the cell empty. Never fabricate, guess, or fill with defaults or Example Values.
   - **Do NOT mark [CHECK]** for any of these reasons alone:
     - the value differs from the Example Value in content, length, wording, or capitalization
     - the value is longer, shorter, or structured differently than the example
     - the Validation Rule is blank
     - the value is clearly found under the exact Observed Label/Pattern in the Primary Source and passes the Validation Rule
6. If you are genuinely unsure whether a cell is CLEAN or [CHECK] for a reason listed in a-h, use [CHECK]. Uncertainty must come from one of the listed triggers, not from the value looking different from the Example Value.
7. Do not merge or de-duplicate items across source files. Each source's data goes in its designated tab/column per the config, tagged with Source File only where the template already has a column for it.
8. If the config references a tab or field that does not exist in the template, follow the template. Do not create anything. Report the mismatch in the chat response.
9. Save the result as a single Excel workbook that matches the template exactly. After saving, reopen it and confirm that tab names, tab order, and column headers are identical to the template.

## Final response

All explanations go in the chat response, never in the workbook. After the file path or link, provide:

- Files processed, and any not fully processed (which file, which portion)
- Counts of CLEAN / [CHECK] / blank cells per tab
- A table of every [CHECK] cell: Tab | Target Field | Cell | Value entered | Source file and location | Reason
- A table of every blank field: Tab | Target Field | Reason (not found, or source not provided)
- Config or template mismatches, plus config rows with a missing Primary Source or Extraction Method, or duplicate Target Fields (do not improvise rules for these)

Do not claim the output is fully accurate. State that [CHECK] cells need human review.