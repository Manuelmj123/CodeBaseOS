from pathlib import Path


def build_mcp_config(root_path: Path) -> dict:
    return {
        "mcpServers": {
            "codebaseos": {
                "command": "python",
                "args": [
                    "-m",
                    "mcp.codebaseos_server"
                ]
            },
            "filesystem": {
                "command": "npx",
                "args": [
                    "-y",
                    "@modelcontextprotocol/server-filesystem",
                    str(root_path)
                ]
            },
            "git": {
                "command": "uvx",
                "args": [
                    "mcp-server-git",
                    "--repository",
                    str(root_path)
                ]
            }
        }
    }