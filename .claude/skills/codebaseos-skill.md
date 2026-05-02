---
name: codebaseos-skill
description: Use CodebaseOS MCP tools to scan, explain, diagram, review, and debug repositories.
---

Use CodebaseOS when the user asks to understand, analyze, review, diagram, or debug a repository.

Available MCP tools:

- scan_repo
- explain_architecture
- generate_diagram
- review_changes
- debug_environment

Preferred workflow:

1. Use scan_repo first to understand the repository.
2. Use explain_architecture for a full architecture report.
3. Use generate_diagram when the user wants a visual.
4. Use review_changes when the user asks about Git changes or PR-style review.
5. Use debug_environment when the user asks why the repo may not run locally.

When explaining results, summarize the MCP tool output in plain English.

If an output file is generated, mention the path.