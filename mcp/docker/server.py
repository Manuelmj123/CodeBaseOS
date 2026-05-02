import subprocess
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("CodebaseOS Docker")


@mcp.tool()
def list_containers():
    result = subprocess.run(
        ["docker", "ps"],
        capture_output=True,
        text=True
    )

    return result.stdout


if __name__ == "__main__":
    mcp.run()