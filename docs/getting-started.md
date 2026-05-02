# Getting Started with CodebaseOS

CodebaseOS is an agent-powered workspace for understanding, reviewing, diagramming, and debugging software repositories.

## Requirements

- Python 3.11 or later
- Git
- Optional: Claude Code / Claude CLI
- Optional: Node.js (for filesystem MCP via npx)
- Optional: uv (for Python MCP servers via uvx)

## Install

From the CodebaseOS project root:

python -m pip install -e .

## Verify Install

codebaseos scan

## Initialize a Repo

codebaseos init

## Run Core Commands

codebaseos scan
codebaseos explain
codebaseos diagram
codebaseos debug

If the repository is a Git repo:

codebaseos review

## Generate Claude Setup

codebaseos claude-setup

This creates:

.claude/
  agents/
  commands/
  mcp.json

## Output Files

outputs/
  architecture.md
  diagram.mmd
  review.md
  debug.md
