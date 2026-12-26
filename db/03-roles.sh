#!/bin/sh
# Read-only login for inventory-mcp. The password comes from the environment, never from git.
psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v pw="$INVENTORY_DB_PASSWORD" <<'SQL'
CREATE ROLE travel_agent_ro LOGIN PASSWORD :'pw';
ALTER ROLE travel_agent_ro SET default_transaction_read_only = on;
GRANT SELECT ON cities, hotels, room_types, room_nights TO travel_agent_ro;
SQL
