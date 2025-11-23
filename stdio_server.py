#!/usr/bin/env python3
"""Dedicated stdio server for Claude Desktop."""
import asyncio
import sys
import os

# Suppress FastMCP banner and logs
os.environ["FASTMCP_LOG_ENABLED"] = "false"

from contextlib import asynccontextmanager
from fastmcp import FastMCP
from mcp_server.db.connection import close_pool, init_db
from mcp_server.tools.inventory_tools import register_inventory_tools


@asynccontextmanager
async def lifespan(app: FastMCP):
    await init_db()
    try:
        yield {}
    finally:
        await close_pool()


# Create app instance
app = FastMCP(
    name="inventory-mcp",
    instructions="Manage a simple inventory catalog stored in PostgreSQL.",
    lifespan=lifespan,
)
register_inventory_tools(app)

if __name__ == "__main__":
    # Run with stdio transport, no banner
    app.run(transport="stdio", show_banner=False)
