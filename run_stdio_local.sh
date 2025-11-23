#!/bin/bash
# Wrapper script to run the stdio server locally with Docker network access

docker exec -i fastmcp-mcp_server-1 python stdio_server.py
