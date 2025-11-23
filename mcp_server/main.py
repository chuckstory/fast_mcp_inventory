"""Entry point for the FastMCP inventory server."""

from __future__ import annotations

import os
import sys
from contextlib import asynccontextmanager

from fastmcp import FastMCP

from mcp_server.db.connection import close_pool, init_db
from mcp_server.tools.inventory_tools import register_inventory_tools


@asynccontextmanager
async def lifespan(app: FastMCP):
    # Initialize database schema + seed on startup
    await init_db()
    try:
        yield {}
    finally:
        await close_pool()


app = FastMCP(
    name="inventory-mcp",
    instructions="Manage a simple inventory catalog stored in PostgreSQL.",
    lifespan=lifespan,
)
register_inventory_tools(app)


def main() -> None:
    # Check if running in stdio mode for Claude Desktop
    if "--stdio" in sys.argv or os.getenv("MCP_TRANSPORT") == "stdio":
        app.run(transport="stdio", show_banner=False)
    else:
        # Run with SSE transport for HTTP access
        port = int(os.getenv("PORT", "8000"))
        app.run(transport="sse", host="0.0.0.0", port=port)


if __name__ == "__main__":
    main()
