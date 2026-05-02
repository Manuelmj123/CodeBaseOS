from mcp.server.fastmcp import FastMCP

mcp = FastMCP("CodebaseOS RabbitMQ")


@mcp.tool()
def list_queues():
    return "RabbitMQ MCP not configured yet."


if __name__ == "__main__":
    mcp.run()