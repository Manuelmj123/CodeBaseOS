import subprocess
from pathlib import Path
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("CodebaseOS Git")


@mcp.tool()
def git_status(root_path: str = "."):
    result = subprocess.run(
        ["git", "status", "--short"],
        cwd=Path(root_path),
        capture_output=True,
        text=True
    )

    return result.stdout


if __name__ == "__main__":
    mcp.run()