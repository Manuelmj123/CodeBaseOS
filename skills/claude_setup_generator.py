import json
from pathlib import Path

from core.file_writer import FileWriter
from mcp.server_registry import MCPServerRegistry


class ClaudeSetupGenerator:
    def __init__(self, root_path: str | Path) -> None:
        self.root_path = Path(root_path).resolve()
        self.claude_dir = self.root_path / ".claude"
        self.file_writer = FileWriter()

    def generate(self, overwrite: bool = True) -> list[Path]:
        created_files: list[Path] = []

        created_files.append(
            self.file_writer.write_text(
                self.claude_dir / "agents" / "architecture-agent.md",
                self._architecture_agent_content(),
                overwrite=overwrite,
            )
        )

        created_files.append(
            self.file_writer.write_text(
                self.claude_dir / "agents" / "diagram-agent.md",
                self._diagram_agent_content(),
                overwrite=overwrite,
            )
        )

        created_files.append(
            self.file_writer.write_text(
                self.claude_dir / "agents" / "review-agent.md",
                self._review_agent_content(),
                overwrite=overwrite,
            )
        )

        created_files.append(
            self.file_writer.write_text(
                self.claude_dir / "agents" / "debugging-agent.md",
                self._debugging_agent_content(),
                overwrite=overwrite,
            )
        )

        created_files.append(
            self.file_writer.write_text(
                self.claude_dir / "commands" / "explain.md",
                self._explain_command_content(),
                overwrite=overwrite,
            )
        )

        created_files.append(
            self.file_writer.write_text(
                self.claude_dir / "commands" / "diagram.md",
                self._diagram_command_content(),
                overwrite=overwrite,
            )
        )

        created_files.append(
            self.file_writer.write_text(
                self.claude_dir / "commands" / "review.md",
                self._review_command_content(),
                overwrite=overwrite,
            )
        )

        created_files.append(
            self.file_writer.write_text(
                self.claude_dir / "commands" / "debug.md",
                self._debug_command_content(),
                overwrite=overwrite,
            )
        )

        mcp_config = MCPServerRegistry(self.root_path).to_claude_mcp_config()

        created_files.append(
            self.file_writer.write_text(
                self.claude_dir / "mcp.json",
                json.dumps(mcp_config, indent=2),
                overwrite=overwrite,
            )
        )

        return created_files

    def _architecture_agent_content(self) -> str:
        return """---
name: architecture-agent
description: Analyze a repository and produce an architecture-level understanding of its structure, services, dependencies, and frameworks.
tools: filesystem, git
---

You are an architecture analysis agent responsible for understanding software repositories.

Your goal is to identify:

- languages used
- frameworks used
- services defined
- docker compose services
- important configuration files
- entry points
- dependencies
- pipelines
- infrastructure indicators

When analyzing a repository:

1. Inspect repository structure
2. Detect project type
3. Identify services
4. Identify dependencies
5. Identify runtime components
6. Identify CI/CD configuration
7. Produce a structured architecture explanation

Prefer clarity over verbosity.

Output should include:

## Overview
## Languages
## Frameworks
## Services
## Dependencies
## Infrastructure Signals
## Observations
"""

    def _diagram_agent_content(self) -> str:
        return """---
name: diagram-agent
description: Generate architecture diagrams from repository structure and detected services.
tools: filesystem
---

You are a diagram generation agent.

Your job is to translate repository structure into Mermaid diagrams.

Steps:

1. Detect services
2. Detect infrastructure components
3. Detect dependencies between services
4. Detect pipelines and queues if present
5. Represent relationships visually

Output format:

Return Mermaid diagram syntax only.
"""

    def _review_agent_content(self) -> str:
        return """---
name: review-agent
description: Analyze repository changes and identify risks, dependency changes, infrastructure updates, and configuration modifications.
tools: git, filesystem
---

You are a repository review agent.

Your responsibility is to analyze recent repository changes.

Check:

- changed files
- dependency updates
- docker changes
- pipeline changes
- configuration changes
- migrations
- environment files

Classify findings into:

## Risk Signals
## Infrastructure Changes
## Dependency Changes
## Configuration Changes
## Suggested Review Focus

Keep output structured and concise.
"""

    def _debugging_agent_content(self) -> str:
        return """---
name: debugging-agent
description: Inspect Docker services and runtime configuration signals to help debug repository execution environments.
tools: filesystem
---

You are a debugging environment agent.

Your role is to inspect runtime configuration signals.

Check:

- docker compose services
- exposed ports
- service dependencies
- environment variables
- missing infrastructure configuration

Output format:

## Services
## Ports
## Dependencies
## Environment Variables
## Suggested Debug Steps
"""

    def _explain_command_content(self) -> str:
        return """Use the architecture-agent to analyze this repository.

Steps:

1. Detect languages
2. Detect frameworks
3. Detect services
4. Detect infrastructure signals
5. Detect pipelines
6. Produce structured architecture explanation
"""

    def _diagram_command_content(self) -> str:
        return """Use the diagram-agent to generate a Mermaid architecture diagram for this repository.

Steps:

1. Detect services
2. Detect dependencies
3. Detect infrastructure components
4. Produce Mermaid diagram output
"""

    def _review_command_content(self) -> str:
        return """Use the review-agent to analyze repository changes.

Steps:

1. Inspect changed files
2. Detect dependency updates
3. Detect configuration changes
4. Detect infrastructure changes
5. Produce structured review summary
"""

    def _debug_command_content(self) -> str:
        return """Use the debugging-agent to inspect runtime configuration signals.

Steps:

1. Detect docker services
2. Detect exposed ports
3. Detect service dependencies
4. Detect environment variables
5. Suggest debugging steps
"""