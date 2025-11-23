"""Entrypoint shim for mcp dev to expose the FastMCP app."""

from mcp_server.main import app

__all__ = ["app"]
