---
name: build-transition-tracker
description: Build the Solution Design & Production Transition tracker workbook from one release's deployment documents, using the ptd-* multi-agent pipeline.
argument-hint: "<input-folder> [output-folder]"
agent: ptd-orchestrator
---

Run the full transition tracker pipeline, Phase 0 to Phase 6, exactly as your agent instructions describe.

Arguments (input folder, then optional output folder) are the text the user typed after `/build-transition-tracker`. If no input folder was given, ask for it and stop.
