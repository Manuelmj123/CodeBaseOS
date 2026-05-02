# Claude CLI Setup

Generate Claude workspace files:

codebaseos claude-setup

Creates:

.claude/
  agents/
  commands/
  mcp.json

## Agents

architecture-agent
diagram-agent
review-agent
debugging-agent

Agents define Claude’s behavior when analyzing repositories.

## Commands

explain
diagram
review
debug

Commands define reusable workflows.

## MCP Config

Enabled by default:

filesystem
git

Example:

{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "."]
    },
    "git": {
      "command": "uvx",
      "args": ["mcp-server-git", "--repository", "."]
    }
  }
}
