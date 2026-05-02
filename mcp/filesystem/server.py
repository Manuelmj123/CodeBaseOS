from mcp.server.fastmcp import FastMCP
from pathlib import Path

mcp = FastMCP("CodebaseOS Filesystem")


@mcp.tool()
def list_repo_files(root_path: str = "."):
    root = Path(root_path).resolve()

    return [
        str(path.relative_to(root))
        for path in root.rglob("*")
        if path.is_file()
    ]


if __name__ == "__main__":
    mcp.run()