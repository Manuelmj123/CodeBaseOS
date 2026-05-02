# CodebaseOS

CodebaseOS is an agent-powered engineering workspace for understanding, reviewing, diagramming, and debugging codebases.

It is designed to be portable, repo-aware, and easy to integrate into any software project.

## What CodebaseOS Does

CodebaseOS scans a repository and helps answer questions like:

- What kind of project is this?
- What languages and frameworks does it use?
- What services are defined in Docker Compose?
- What dependencies does the project use?
- What changed in Git?
- What architecture diagram can be generated from the repo?

## Current Features

- Repository scanning
- Project type detection
- Dependency mapping
- Docker Compose service detection
- Mermaid architecture diagram generation
- Git change review reports
- Static Docker debugging reports

## Project Concept

CodebaseOS is organized around two ideas:

### Skills

Skills are small focused capabilities.

Examples:

- scan repo files
- detect project type
- map dependencies
- inspect Docker Compose
- analyze Git changes
- generate Mermaid diagrams

### Agents

Agents combine skills into useful workflows.

Examples:

- Architecture Agent
- Diagram Agent
- Review Agent
- Debugging Agent

## Install Locally

From the root of this repo:

pip install -e .

Then run:

codebaseos scan

## Commands

### Scan a repo

codebaseos scan

### Generate an architecture report

codebaseos explain

Output:

outputs/architecture.md

### Generate a Mermaid diagram

codebaseos diagram

Output:

outputs/diagram.mmd

### Generate a Git review report

codebaseos review

Compare against a base branch:

codebaseos review --base main

Output:

outputs/review.md

### Generate a Docker debugging report

codebaseos debug

Output:

outputs/debug.md

## Run Against Another Repo

codebaseos --root ../SomeOtherRepo scan
codebaseos --root ../SomeOtherRepo explain
codebaseos --root ../SomeOtherRepo diagram

## Development Setup

python -m venv .venv

Windows PowerShell:

.venv\Scripts\Activate.ps1

macOS/Linux:

source .venv/bin/activate

Install editable package:

pip install -e .

Run a command:

codebaseos scan

## Example Output Files

Generated files are written to:

outputs/
  architecture.md
  diagram.mmd
  review.md
  debug.md

## Roadmap

Planned upgrades:

- Claude CLI setup generator
- MCP server registry
- filesystem MCP integration
- git MCP integration
- docker MCP integration
- database schema reader
- RabbitMQ topology reader
- architecture Q&A agent
- repo onboarding summary
- pipeline analyzer
- test coverage analyzer

## Why This Exists

Most AI coding tools focus on generating code.

CodebaseOS focuses on understanding the system:

- architecture
- services
- dependencies
- changes
- runtime configuration
- diagrams
- debugging context

The goal is to give engineers a portable AI workspace that can be dropped into any repo.
