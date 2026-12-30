import os

INVENTORY_MCP_URL = os.environ.get("INVENTORY_MCP_URL", "http://localhost:8001/mcp")
PLACES_MCP_URL = os.environ.get("PLACES_MCP_URL", "http://localhost:8002/mcp")
MODEL = os.environ.get("TRAVEL_AGENT_MODEL", "claude-opus-5-6")
SECRET_KEY = os.environ.get("SECRET_KEY", "")
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "true") == "true"
# Amazon Cognito sign-in (spec FR-009). Values come from the environment, never from code.
COGNITO_REGION = os.environ.get("COGNITO_REGION", "")
COGNITO_USER_POOL_ID = os.environ.get("COGNITO_USER_POOL_ID", "")
COGNITO_CLIENT_ID = os.environ.get("COGNITO_CLIENT_ID", "")
COGNITO_DOMAIN = os.environ.get("COGNITO_DOMAIN", "")
STATIC_DIR = os.environ.get("STATIC_DIR", "static")
