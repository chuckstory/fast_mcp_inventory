#!/usr/bin/env python3
"""Stdio server that runs locally and connects to PostgreSQL in Docker."""
import sys
import os

# Suppress all logging
import logging
logging.disable(logging.CRITICAL)

os.environ["MCP_TRANSPORT"] = "stdio"

# Database connection to Docker postgres
os.environ["DATABASE_HOST"] = "localhost"
os.environ["DATABASE_PORT"] = "5432"
os.environ["DATABASE_USER"] = "admin"
os.environ["DATABASE_PASSWORD"] = "admin123"
os.environ["DATABASE_NAME"] = "inventorydb"

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp_server.main import app

if __name__ == "__main__":
    app.run(transport="stdio", show_banner=False)
