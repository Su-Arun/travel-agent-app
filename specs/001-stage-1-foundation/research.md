# Research: Stage 1 Foundation

**Date**: 2026-12-28 | **Plan**: [plan.md](./plan.md)

All NEEDS CLARIFICATION items are resolved below. The sign-in provider is decided (Amazon Cognito, spec Clarifications, 2026-12-28).

## 1. Sign-in flow

**Decision**: Cognito hosted sign-in, OpenID Connect authorization-code flow with PKCE. Routes `GET /auth/login` (redirect to Cognito with a PKCE challenge and a state value), `GET /auth/callback` (exchange the code, validate tokens, set the session cookie, redirect to `/app/`), `POST /auth/logout` (clear the cookie, redirect to Cognito's logout endpoint).

**Rationale**: the design names Cognito. Hosted sign-in keeps passwords out of Travel Agent (FR-008, rule 46) and gives the sign-in page, password reset and MFA without new code. PKCE protects the code exchange without a client secret in the browser.

**Alternatives considered**:
- Custom sign-in form in the React app: would require handling passwords, which the spec forbids.
- Amplify client libraries in the browser: adds a large frontend dependency; the API already owns the session.
- Implicit flow: deprecated for this use case.

## 2. Token validation

**Decision**: the API fetches Cognito's JSON Web Key Set once per process, caches it, and validates the ID token's signature, issuer, audience (client ID), expiry and token use. Libraries: PyJWT with cryptography; httpx for the token request.

**Rationale**: validating signatures is required before the Cognito user ID (`sub`) is trusted for any later data access (rule 23).

**Alternatives considered**: decoding without verification (rejected: insecure); Authlib (more features than needed for one provider).

## 3. Session cookie

**Decision**: after a successful callback, the API sets one cookie holding a signed value with the Cognito `sub` and an expiry. Cookie flags: HTTP-only, `SameSite=Strict`, `Secure` unless local development (`COOKIE_SECURE=false` in Compose, as in the existing `docker-compose.yml`). Signing uses `SECRET_KEY` from the environment.

**Rationale**: rule 24 requires these flags; rule 10 keeps API pods stateless, so the session lives in the cookie rather than in memory.

**Check**: `SameSite=Strict` cookies are not sent on cross-site navigations, but the cookie is set by our own callback response and only read on our own requests, so the flow works.

**Alternatives considered**: server-side session table (adds a table in Stage 1 with no other need; the design puts sessions with users in Stage 3); JWT in local storage (rejected: readable by scripts).

## 4. Users table in Stage 1

**Decision**: no `users` table in Stage 1. The Cognito `sub` lives in the signed cookie only. The `users` table (design section 10) comes in Stage 3, when saved settings and memory need it.

**Rationale**: the spec says the distance unit is stored in the browser only in Stage 1 (Assumptions), and the constitution places sign-in's data needs in stage 3. Adding the table now would store data with no use yet.

**Alternatives considered**: create `users` now with Cognito ID only (small, but an unused table; the schema rule 18 makes later changes harder if its shape is wrong).

## 5. Search path

**Decision**: the API calls `inventory-mcp` over streamable HTTP for `find_city`, `get_room_options` and `get_nearby_room_options`. The API applies the search rules in `search.py` (order, filters, 5-mile radius, validation) and returns results. The client has a 1 second timeout (rule 11).

**Rationale**: constitution rules 6 and 7 require inventory to go through MCP. `mcp/inventory/server.py` already exposes these tools, and its database role is read-only (rule 12).

**Alternatives considered**: direct SQL from the API (violates rule 7); putting search rules in the MCP server (rule 8 puts them in the API).

## 6. Distance and nearby search

**Decision**: distances use `earthdistance` (`ll_to_earth`, `earth_distance`) and are returned in metres. The nearby radius is 8,047 m (5 miles), measured from the city's hotels, or from the city centre if it has none (rule 16).

**Rationale**: the extension is already in `db/01-schema.sql` and the design names it.

## 7. Miles or kilometres

**Decision**: the default comes from the browser language tag: `en-US` and `en-GB` default to miles; other tags default to kilometres. The visitor's choice is saved in `localStorage` under one key and read on load. The conversion is a pure function in `web/src/units.ts` and in `backend/app/units.py` (1 mile = 1609.344 m), both covered by tests.

**Rationale**: spec FR-005 and US2 require browser-only storage in Stage 1.

**Alternatives considered**: a cookie (sent to the server on every request, not needed for search); server-side detection from request headers (unreliable and not in the spec).

## 8. Local run

**Decision**: Docker Compose with `pgvector/pgvector:pg17`, `inventory-mcp`, `places-mcp` and `app`, as in the existing `docker-compose.yml`. Valkey is not added in Stage 1.

**Rationale**: FR-007 lists the database, both MCP servers and the API. Cache is Stage 2 (design build order). Rule 36 says the app works without cache, so search goes to PostgreSQL through the MCP server.

## 9. Testing tools

**Decision**: pytest for backend and MCP tests (MCP tests run against a real PostgreSQL 17 container, as rule 33 requires). Schema check: a pytest test that applies `db/01-schema.sql` to a fresh database and checks the constraints in rule 19. Browser checks for welcome and search: Playwright, which the design names in its test list for Stage 3, added here only for the Stage 1 screens. `npm run build` and `npm audit --audit-level=high` stay in CI.

**Alternatives considered**: no browser test in Stage 1 (leaves the units and form rules untested in the real page); Cypress (no reason to add a second browser tool).

## 10. Google Places

**Decision**: `places-mcp` starts in Compose but is not called. The app does not call Google in Stage 1 (spec Assumptions).

## Sources

- `doc/2026-12-24-travel-agent-design-r2.md`: sections 5, 6, 7, 10, 11, 14, 15
- `.specify/memory/constitution.md`: rules 6, 7, 10, 11, 16, 23, 24, 36, 46
- `specs/001-stage-1-foundation/spec.md`: Clarifications, FR-001 to FR-009, NFR-001, NFR-002, Assumptions
