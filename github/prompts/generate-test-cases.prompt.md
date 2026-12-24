---
name: generate-test-cases
description: "Generate an execution-ready test suite and HTML dashboard from user stories."
argument-hint: "<user-stories file or pasted table> [output folder]"
agent: TestCaseGenerator
---

Run the full TestCaseGenerator pipeline (pre-flight, phases 1-6, final summary) as defined in your agent instructions.

Arguments: the text the user typed after this command. The first path is the user-story input (or a pasted table follows); a second path, if present, is the output folder. If no input is given, use input auto-discovery.
