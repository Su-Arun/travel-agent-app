# Quickstart: Stage 1 Foundation

**Date**: 2026-12-28 | **Plan**: [plan.md](./plan.md) | **Spec**: [spec.md](./spec.md)

Use these steps to check the Stage 1 acceptance scenarios on a local machine. Commands are written for PowerShell or Git Bash in the `travel-agent-app` folder.

## Prerequisites

- Docker Desktop running
- Python 3.12 and Node.js 22 (only for running tests outside containers)
- A `.env` file created from `.env.example`, with `POSTGRES_PASSWORD`, `INVENTORY_DB_PASSWORD` and `SECRET_KEY` set (values stay in `.env`, not in code)
- For sign-in: Cognito user pool, app client ID and hosted domain, set in `.env` (see the Open items in the plan: the pool needs approval before it is created)

## 1. Start the stack from a clean checkout

```text
docker compose up --build
```

Expected: `postgres`, `inventory-mcp`, `places-mcp` and `app` start. The database runs `db/01-schema.sql`, `db/02-sample-data.sql` and `db/03-roles.sh` on first start. No script fails (User Story 3, scenario 1).

## 2. Check the sample data

Open the database with `docker compose exec postgres psql -U travel_agent -d travel_agent` and run:

```sql
SELECT name FROM cities ORDER BY name;
SELECT count(*) FROM room_nights;
```

Expected: Orlando, Kissimmee, Lake Buena Vista and Clermont are present, with nightly rows.

## 3. Search without signing in (User Story 1)

Open `http://localhost:8000/app/`. Search Orlando, 2 bedrooms, single unit, 4 guests, on dates with known availability.

Expected: matching stays show nightly price, total price, currency and the last inventory update time. Stays with any unavailable night are not listed. Stays of 1 night and of 30 nights both work. A check-in date of today or earlier shows a message and sends no search (check the browser network panel: no request).

## 4. Nearby hotels (User Story 3, scenario 2)

Search Orlando for the sample unit's taken dates. Expected: no Orlando stay is listed and hotels within 5 miles are offered, marked as nearby.

## 5. Miles or kilometres (User Story 2)

Set the browser language to `en-US`, then `fr-FR`, and reload. Expected: distances show miles for `en-US` and kilometres for `fr-FR`. Change the unit with the control, reload, and confirm the choice is kept.

## 6. Sign in and out (User Story 4)

Choose Sign in, complete the Cognito sign-in, and confirm you return to `/app/` signed in. Check the browser cookies: the session cookie is present, HTTP-only, and holds no password. Choose Sign out: the session cookie is cleared, and search still works.

## 7. Run the automated checks

```text
pip install -e "backend[dev]" -r mcp/inventory/requirements.txt -r mcp/places/requirements.txt
pytest backend
pytest mcp/inventory
cd web && npm install && npm run build && npm audit --audit-level=high
docker build -t app . && docker build -t inventory mcp/inventory && docker build -t places mcp/places
```

Expected: all pass. Search rules, unit conversion, sign-in token checks, MCP tools against a real PostgreSQL 17 (read-only role cannot write, SC-004), and the schema check (SC-003) are covered.

## 8. Confirm the clean-checkout success criterion (SC-002)

Clean checkout, `.env` filled in, then `docker compose up --build`. The sample search from step 3 returns the expected results.
