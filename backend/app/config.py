import os

INVENTORY_MCP_URL = os.environ.get("INVENTORY_MCP_URL", "http://localhost:8001/mcp")
PLACES_MCP_URL = os.environ.get("PLACES_MCP_URL", "http://localhost:8002/mcp")
MODEL = os.environ.get("TRAVEL_AGENT_MODEL", "claude-opus-5-6")
SECRET_KEY = os.environ.get("SECRET_KEY", "")
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "true") == "true"
STATIC_DIR = os.environ.get("STATIC_DIR", "static")
