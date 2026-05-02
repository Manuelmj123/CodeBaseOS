# CodebaseOS Architecture

CodebaseOS is organized around a simple idea:

Skills inspect things. Agents combine skills into useful workflows.

## Main Layers

CodebaseOS
  cli/
  agents/
  skills/
  core/
  config/
  mcp/
  templates/
  outputs/

## CLI Layer

User-facing entry point:

codebaseos init
codebaseos scan
codebaseos explain
codebaseos diagram
codebaseos review
codebaseos debug
codebaseos claude-setup

## Skills Layer

Focused capabilities:

RepoScanner
ProjectDetector
DependencyMapper
DockerDetector
GitAnalyzer
MermaidGenerator
ClaudeSetupGenerator

## Agents Layer

Workflow orchestrators:

ArchitectureAgent
DiagramAgent
ReviewAgent
DebuggingAgent

## Core Layer

Shared models + utilities:

ProjectScanResult
DetectedFile
DetectedDependency
DetectedService
ArchitectureNode
ArchitectureEdge
CodebaseOSResult
FileWriter
