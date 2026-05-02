# MCP Overview

MCP stands for Model Context Protocol.

It allows Claude to interact with tools safely and structurally.

## Supported Servers

filesystem
git
docker (planned)
database (planned)
rabbitmq (planned)

## Why MCP Matters

Without MCP:
Claude only knows what you paste.

With MCP:
Claude can inspect repositories, commits, configs, and infrastructure automatically.

Registry location:

mcp/server_registry.py

Generated config:

.claude/mcp.json
