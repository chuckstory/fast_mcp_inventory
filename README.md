# FastMCP Inventory Server

A minimal FastMCP server that exposes inventory management tools backed by PostgreSQL.

## Project Layout

```text
mcp_server/
  main.py              # FastMCP entrypoint
  db/
    connection.py      # Async database pool helpers
    seed_data.py       # Idempotent seed routine
  models/
    inventory_model.py # Pydantic schemas
  tools/
    inventory_tools.py # MCP tools
Dockerfile             # Runtime image for the MCP server
requirements.txt       # Python dependencies
docker-compose.yml     # Local stack with PostgreSQL + server
```

## Running with Docker Compose

```bash
docker-compose up --build
```

The command starts PostgreSQL and the FastMCP server (listening on `http://localhost:8000`). The database is automatically migrated and seeded on startup.
