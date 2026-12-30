# Implementation Plan: Stage 1 Foundation

**Branch**: `main` (no feature branch yet) | **Date**: 2026-12-28 | **Spec**: [spec.md](./spec.md)

## Summary

Stage 1 delivers the local foundation: repository layout, Docker Compose stack, PostgreSQL schema with sample inventory for Orlando, Kissimmee, Lake Buena Vista and Clermont, Amazon Cognito sign-in (no passwords stored), and the React welcome and search screens with a miles/kilometres switch.

Technical approach, from the design (`doc/2026-12-24-travel-agent-design-r2.md`) and the constitution:
- The FastAPI app serves the API and the built React app. Search runs in `backend/app/search.py`; hotel inventory is read through `inventory-mcp` over streamable HTTP (constitution rules 6 and 7), not by the API querying tables directly.
- PostgreSQL 17 with `earthdistance`, `cube` and `pg_trgm` for distances and city matching.
- Sign-in uses Cognito's hosted sign-in with the OpenID Connect authorization-code flow and PKCE. The API keeps only the Cognito user ID in a signed, HTTP-only cookie.

Research decisions are in [research.md](./research.md). Entities are in [data-model.md](./data-model.md). Routes are in [contracts/http-api.md](./contracts/http-api.md). Run steps are in [quickstart.md](./quickstart.md).

## Technical Context

**Language/Version**: Python 3.12 (API and MCP servers); TypeScript 5 with Node.js 22 (web build)

**Primary Dependencies**: FastAPI, uvicorn, `mcp` >= 2.4 < 3 (Python MCP SDK, streamable HTTP); React 19, Vite 6; PyJWT and httpx for sign-in (new, see research)

**Storage**: PostgreSQL 17 (`pgvector/pgvector:pg17` image) with extensions `earthdistance`, `cube`, `pg_trgm`, `vector`. A read-only role `travel_agent_ro` is used by `inventory-mcp`. No Valkey in Stage 1 (see research).

**Testing**: pytest (search rules, input checks, unit conversion, route tests, MCP tool tests against a real PostgreSQL 17 database); a schema check in CI (SC-003); `npm run build` and `npm audit` for the web app; browser checks for the welcome and search screens (Playwright, see research)

**Target Platform**: Linux containers. Local: Docker Compose. Development: EKS (deployment is Stage 5, not in this plan).

**Project Type**: web application (API + SPA) plus two MCP servers

**Performance Goals**: inventory search under 300 ms (NFR-001, constitution rule 35); welcome page under 200 ms; both measured at the 95th percentile

**Constraints**: no passwords stored (FR-008, rule 46); search works without a session (NFR-002); no write tool in either MCP server (SC-004, rule 12); money in whole minor units with currency (rule 15); distances in metres (rule 16); cookies HTTP-only, same-site strict, secure outside local development (rule 24); every response carries the content security policy and `nosniff` headers (rule 24); not exposed publicly (rule 22)

**Scale/Scope**: sample data for 4 Stage 1 cities (spec) with at least 30 cities required by the design for later stages; sample hotels close enough to test the 5-mile radius

## Constitution Check

*GATE: must pass before Phase 0 research. Re-checked after Phase 1 design.*

| Rule | Check for Stage 1 | Status |
|---|---|---|
| 1. Specs before code | Spec exists and was clarified 2026-12-28. Spec status still reads "Draft, awaiting approval". Existing code in `backend/app/` (`agent.py`, `guard.py`, `limits.py`) and `mcp/inventory/server.py` predates this spec. | **Condition**: approve the spec; decide what to do with code outside Stage 1 scope (see Open items) |
| 2. Design is source of truth | Plan follows the design's stack (Python 3.12/FastAPI, React/Vite, Cognito, PostgreSQL 17). | Pass |
| 3. Test first | Search rules, unit conversion, input checks and the read-only role each get a failing test before code. | Pass (applies to tasks) |
| 4. Smallest complete change | Stage 1 excludes chat, Claude, Google, memory, cache. Valkey is not added. | Pass |
| 5. Review before merge | CI covers backend, MCP, web and image build. | Pass |
| 6. One API, one agent | API is the only service in Stage 1. No Claude calls. | Pass |
| 7. MCP for outside data | Inventory reached via `inventory-mcp` over streamable HTTP. | Pass |
| 8. Code decides order | Search order fixed in `search.py`. Stage 1 only needs step 2 (own inventory) and, per the spec's US3, the 5-mile nearby step. | Pass (see Open items: scope) |
| 9. Interface | React and TypeScript in `web/`, built by Vite, served at `/app/`. | Pass |
| 10. Stateless pods | No state kept in pod memory; sign-in state is in the signed cookie. | Pass |
| 11. Timeouts | `inventory-mcp` call timeout 1 second. | Pass (task) |
| 12. Search only | No booking route, tool or column. | Pass |
| 13. Per-night availability | `room_nights` one row per room type per night; missing row = unavailable. | Pass |
| 14. Honest availability | Each result shows last inventory update; UI tells traveller to confirm with hotel. | Pass |
| 15. Money | Whole minor units plus currency per room type. | Pass |
| 16. Distance | Stored in metres; miles default for en-US and en-GB; km otherwise; 5 miles = 8,047 m. | Pass |
| 17. Stay limits | Check-in from tomorrow, within 365 days; 1 to 365 nights; guests 1 to 20; bedrooms 0 to 10. | Pass (validation task) |
| 18. Schema changes | First creation uses `IF NOT EXISTS`; no migrations needed yet. | Pass |
| 19. Data limits | Check constraints in `db/01-schema.sql` kept. | Pass (verify in schema check) |
| 20. No secrets in repo | Values from `.env` (git-ignored); `.env.example` has names only. | Pass |
| 21. Keyless deployment | Not in Stage 1. | N/A |
| 22. Network | Only the API port is published, bound to 127.0.0.1. | Pass |
| 23. Identity and isolation | Visitor cookie not needed in Stage 1 (search has no personal data). Signed-in identity from Cognito session. | Pass |
| 24. Cookies and browser | HTTP-only, same-site strict, secure outside local dev; CSP and `nosniff` on responses; text escaped in React. | Pass (task) |
| 25–43 (AI, memory, limits, chat) | Not in Stage 1. | N/A |
| 44. Visitors first | Search works without an account. | Pass |
| 45. Memory off by default | Memory not built in Stage 1. | N/A |
| 46. No passwords | Cognito hosted sign-in; only Cognito user ID stored. | Pass |

**Result**: no unjustified violations. Two conditions are noted above: spec approval (rule 1) and the code that already exists outside Stage 1 scope.

## Open items

1. **Scope of the nearby-hotels step.** The design puts nearby search in Stage 2. Spec User Story 3 (acceptance scenario 2) requires nearby hotels within 5 miles in Stage 1. This plan includes it, because the approved spec asks for it. If you want it moved to Stage 2, the spec needs an amendment first.
2. **Constitution wording on sign-in.** The constitution's Open Decisions list says sign-in is "needed for stage 3, not stage 1", and the constitution's "Open Decisions" line still lists Cognito as proposed. The spec now requires Cognito in Stage 1 (FR-009). Constitution amendments go by pull request (governance section), so this needs an amendment.
3. **Existing code outside Stage 1.** `backend/app/agent.py`, `guard.py`, `limits.py`, the chat routes in `main.py`, and `mcp/inventory/server.py` already exist. Constitution rule 1 says no product code before spec approval. Decide whether these stay in the branch, are moved out, or are reviewed against later stage specs.
4. **Cognito user pool.** Creating a Cognito user pool is a cloud resource that is not free beyond Cognito's free tier. It needs your approval before anyone creates it. The plan uses configuration values and does not create the pool.

## Project Structure

### Documentation (this feature)

```text
specs/001-stage-1-foundation/
├── spec.md
├── plan.md                 # this file
├── research.md             # Phase 0
├── data-model.md           # Phase 1
├── quickstart.md           # Phase 1
├── contracts/
│   └── http-api.md         # Phase 1
└── tasks.md                # created by /speckit-tasks, not by this plan
```

### Source Code (repository root)

```text
backend/
├── pyproject.toml          # add PyJWT and cryptography for sign-in
├── app/
│   ├── main.py             # app, static files at /app, security headers, health, search, auth routes
│   ├── config.py           # settings from environment (Cognito pool, client ID, domain, cookie secure flag)
│   ├── search.py           # search rules (step 1 city, step 2 own inventory, step 5 nearby)
│   ├── mcp_clients.py      # streamable HTTP client to inventory-mcp (1 s timeout)
│   ├── auth.py             # Cognito OIDC login, callback, logout, session cookie
│   ├── units.py            # miles/kilometres and 5-mile radius constants
│   └── routes/             # welcome and search routes if split from main.py
└── tests/
    ├── test_search.py      # existing; extend for Stage 1 rules
    ├── test_units.py
    ├── test_auth.py
    ├── test_routes.py
    └── test_schema.py      # schema check for SC-003

mcp/
├── inventory/              # existing server; Stage 1 uses find_city, get_room_options, get_nearby_room_options
│   └── tests/              # MCP tool tests against real PostgreSQL 17
└── places/                 # starts in Compose (FR-007), not called in Stage 1

web/
├── src/
│   ├── App.tsx             # welcome and search screens
│   ├── Results.tsx         # result cards with nightly price, total, currency, last update
│   ├── units.ts            # locale default and stored choice (localStorage)
│   ├── api.ts              # calls /api/welcome and /api/stays/search
│   └── auth.ts             # sign-in and sign-out links
└── tests/                  # component tests for form validation and units

db/
├── 01-schema.sql           # existing: cities, hotels, room_types, room_nights, extensions
├── 02-sample-data.sql      # existing: sample cities and nightly rows
└── 03-roles.sh             # existing: travel_agent_ro read-only role

docker-compose.yml          # postgres, inventory-mcp, places-mcp, app (existing; add env for Cognito)
```

**Structure Decision**: keep the layout in the design (section 14). Stage 1 adds `auth.py`, `units.py`, and a `web/` unit-conversion module, and extends existing files. No new services.

## Phase 0 and Phase 1 outputs

- [research.md](./research.md): decisions on sign-in flow, token checks, session cookie, search path, distance and units, local run, and test tools.
- [data-model.md](./data-model.md): the four tables used by Stage 1, plus session and settings held outside the database.
- [contracts/http-api.md](./contracts/http-api.md): Stage 1 routes only.
- [quickstart.md](./quickstart.md): steps to start the stack and check the acceptance scenarios.

## Complexity Tracking

No unjustified violations. Two items are justified by the spec: the nearby-hotel search in Stage 1 (spec US3) is a scope conflict noted in Open items; the sign-in libraries (PyJWT, cryptography) are needed to validate Cognito tokens safely.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Extra libraries for sign-in (PyJWT, cryptography) | Validate Cognito ID tokens against the pool's signing keys | Trusting the token without signature checks would break the no-data-leak rule |
