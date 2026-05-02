from mcp.server.fastmcp import FastMCP

mcp = FastMCP("CodebaseOS Database")


@mcp.tool()
def list_tables():
    return "Database MCP not configured yet."


if __name__ == "__main__":
    mcp.run()