# Tasks: Stage 1 Foundation

**Input**: Design documents from `/specs/001-stage-1-foundation/`

**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/http-api.md, quickstart.md

**Tests**: included. The spec does not ask for tests, but constitution rule 3 requires a failing test before new behaviour, and SC-003 requires the search rules and schema check to run in CI. Each test task comes before the implementation task it covers.

**Organization**: grouped by user story (spec priorities: US1 P1, US2 P1, US3 P2, US4 P3).

**Data citations**: a task that touches a constrained field cites `data-model.md` as `Entity.field`, for example `cities.country`.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run in parallel (different files, no dependency on an incomplete task)
- **[Story]**: user story label (US1 to US4), used in story phases only

---

## Phase 1: Setup (shared)

**Purpose**: dependencies and configuration names

- [X] T001 Add `PyJWT` and `cryptography` with pinned versions to `backend/pyproject.toml` (rule 31)
- [ ] T002 [P] Add `vitest` and `@testing-library/react` as dev dependencies in `web/package.json`, with a `test` script, for tests in `web/tests/`
- [X] T003 [P] Add the names `COGNITO_USER_POOL_ID`, `COGNITO_CLIENT_ID`, `COGNITO_DOMAIN`, `COGNITO_REGION` to `.env.example`, with no values (rule 20)
- [X] T004 [P] Add the Cognito variables and `COOKIE_SECURE` to the `app` service in `docker-compose.yml`, with values taken from `.env`

---

## Phase 2: Foundational (blocks all user stories)

**Purpose**: schema, configuration, read-only role, security headers, health checks, MCP client, static app

**⚠️ CRITICAL**: no user story work starts until this phase is done

- [ ] T005 [P] Write a failing schema check in `backend/tests/test_schema.py` that loads `db/01-schema.sql` into a fresh PostgreSQL 17 database and asserts the rule 19 checks: `cities.country` is two uppercase letters, `cities.latitude` and `cities.longitude` are in range, `room_types.currency` is three uppercase letters, `hotels.website` is http or https when set (SC-003)
- [ ] T006 Add the missing check constraints to `db/01-schema.sql` so T005 passes, for `cities.country`, `cities.latitude`, `cities.longitude`, `room_types.currency` and `hotels.website`; keep `IF NOT EXISTS` (rule 18)
- [ ] T007 Check `db/02-sample-data.sql` against `db/01-schema.sql`: Orlando, Kissimmee, Lake Buena Vista and Clermont present; hotels in range of the 5-mile radius; `room_nights` rows with `price_minor` above zero (`room_nights.price_minor`). Fix the file where it does not match
- [ ] T008 [P] Write a failing test in `mcp/inventory/tests/test_read_only.py` that the `travel_agent_ro` role cannot INSERT, UPDATE or DELETE on any table (SC-004, rule 12)
- [ ] T009 Make `db/03-roles.sh` grant only SELECT to `travel_agent_ro`, so T008 passes
- [X] T010 [P] Create `backend/app/units.py` with `METRES_PER_MILE = 1609.344` and `NEARBY_RADIUS_M = 8047` (rule 16)
- [X] T011 Update `backend/app/config.py` to read `SECRET_KEY`, `COOKIE_SECURE`, `INVENTORY_MCP_URL` and the `COGNITO_*` values from the environment; fail at start-up if `SECRET_KEY` is missing (rule 20)
- [ ] T012 [P] Write a failing test in `backend/tests/test_security_headers.py` that every response carries a content security policy and `X-Content-Type-Options: nosniff` (rule 24)
- [ ] T013 Confirm or correct the `security_headers` middleware in `backend/app/main.py` so T012 passes
- [ ] T014 Separate `/health` from `/ready` in `backend/app/main.py`: `/health` returns 200; `/ready` checks PostgreSQL and `inventory-mcp` and returns 503 if either fails (rule 34). Test in `backend/tests/test_health.py`
- [ ] T015 Create the streamable HTTP client to `inventory-mcp` in `backend/app/mcp_clients.py` with a 1-second timeout (rule 11); test with a stub server in `backend/tests/test_mcp_clients.py`
- [ ] T016 Serve the built React files at `/app/` from `backend/app/main.py` (rule 9); test in `backend/tests/test_static.py`

**Checkpoint**: schema check, read-only check, security headers, health checks and MCP client all pass; user story work can begin

---

## Phase 3: User Story 1, search without signing in (P1) 🎯 MVP

**Goal**: a visitor searches a city, dates, bedrooms, unit type and guests, and sees stays available every night

**Independent Test**: open the app with no account, search Orlando for 2 bedrooms, single unit, 4 guests on dates with known availability, and compare the results with the sample data (spec US1)

### Tests for User Story 1

- [ ] T017 [P] [US1] Write failing tests in `backend/tests/test_search.py`: a stay is listed only if every night is available (FR-003); a night with no `room_nights` row counts as unavailable (`room_nights.is_available`)
- [ ] T018 [P] [US1] Write failing tests in `backend/tests/test_search.py`: check-in today or earlier is rejected; check-in tomorrow is accepted; more than 365 days ahead is rejected; 1-night and 30-night stays are accepted (spec US1 scenarios 3 and 4; rule 17)
- [ ] T019 [P] [US1] Write failing route tests in `backend/tests/test_routes_search.py`: 400 for invalid parameters with no MCP call; 404 for an unknown city; 503 when `inventory-mcp` times out; success response matches `contracts/http-api.md`
- [ ] T020 [P] [US1] Write a failing test in `web/tests/search-form.test.tsx`: check-in on or before today shows a message and sends no request (spec US1 scenario 4)

### Implementation for User Story 1

- [ ] T021 [US1] Implement validation and the all-nights availability rule in `backend/app/search.py` (`room_nights.is_available`, `room_types.capacity`, `room_types.bedrooms`)
- [ ] T022 [US1] Implement city matching through the `find_city` tool in `backend/app/mcp_clients.py`, used by `backend/app/search.py` (`cities.name`, `cities.aliases`)
- [ ] T023 [US1] Implement the `get_room_options` call and nightly and total price calculation in `backend/app/search.py` (`room_nights.price_minor`, `room_types.currency`)
- [ ] T024 [US1] Implement `GET /api/stays/search` in `backend/app/main.py` per `contracts/http-api.md`, including `last_updated` (FR-004; `room_nights.updated_at`)
- [ ] T025 [US1] Implement `GET /api/welcome` in `backend/app/main.py` per `contracts/http-api.md`
- [ ] T026 [P] [US1] Implement the search form in `web/src/App.tsx`: city, check-in, check-out, bedrooms, unit type, guests; check-in message as in T020
- [ ] T027 [P] [US1] Implement result cards in `web/src/Results.tsx`: nightly price, total, currency and last update time (FR-004)
- [ ] T028 [US1] Connect `web/src/api.ts` to `GET /api/stays/search` and `GET /api/welcome`

**Checkpoint**: User Story 1 works end to end with no account

---

## Phase 4: User Story 2, miles or kilometres (P1)

**Goal**: distances show in miles or kilometres, defaulting from the browser locale, changeable and kept in the browser

**Independent Test**: set the browser to `en-US`, then `fr-FR`, check the default, change the unit, reload and check it is kept (spec US2)

### Tests for User Story 2

- [ ] T029 [P] [US2] Write failing tests in `backend/tests/test_units.py`: `NEARBY_RADIUS_M` equals 5 miles (8,047 m when rounded); a distance in metres converts to miles and kilometres correctly (rule 16)
- [ ] T030 [P] [US2] Write failing tests in `web/tests/units.test.ts`: `en-US` and `en-GB` default to miles; other locales default to kilometres; a chosen unit is saved and read back from `localStorage`

### Implementation for User Story 2

- [ ] T031 [US2] Implement `web/src/units.ts`: default from `navigator.language`, conversion from metres, read and write of the stored choice
- [ ] T032 [US2] Add the miles or kilometres control to `web/src/App.tsx` and show distances in `web/src/Results.tsx`, updating without a reload

**Checkpoint**: units behave as spec US2 describes

---

## Phase 5: User Story 3, sample inventory and local run (P2)

**Goal**: a developer runs the full stack locally, with sample data for Orlando, Kissimmee, Lake Buena Vista and Clermont, and nearby hotels offered when Orlando has no match

**Independent Test**: run the containers from a clean checkout and confirm the sample data loads, no script fails, and the search returns results (spec US3)

### Tests for User Story 3

- [ ] T033 [P] [US3] Write a failing test in `mcp/inventory/tests/test_nearby.py`: with the Orlando unit taken, `get_nearby_room_options` returns hotels within 8,047 m, and no Orlando stay (spec US3 scenario 2)
- [ ] T034 [P] [US3] Write a failing test in `backend/tests/test_nearby.py`: with no Orlando match, the search returns `nearby: true`, only hotels within 5 miles, sorted by distance then price (`hotels.latitude`, `hotels.longitude`)

### Implementation for User Story 3

- [ ] T035 [US3] Implement the nearby fallback in `backend/app/search.py`: centre from the city's hotels, or the city centre when it has none; radius `NEARBY_RADIUS_M`
- [ ] T036 [US3] Add the `get_nearby_room_options` call to `backend/app/mcp_clients.py` and use it in `backend/app/search.py`
- [ ] T037 [US3] Check `mcp/inventory/server.py` `get_nearby_room_options` uses `earthdistance` and the 8,047 m radius; correct it if T033 fails
- [ ] T038 [US3] Add a job to `.github/workflows/ci.yml` that runs `mcp/inventory/tests` against PostgreSQL 17 (rule 33)
- [ ] T039 [US3] Add the schema check from T005 to `.github/workflows/ci.yml` (SC-003)
- [ ] T040 [US3] Check `docker-compose.yml` starts `postgres`, `inventory-mcp`, `places-mcp` and `app` (FR-007), and publishes only the API port on `127.0.0.1` (rule 22)
- [ ] T041 [US3] Run `quickstart.md` sections 1 and 2 on a clean checkout; fix any failing script in `db/` (SC-002)

**Checkpoint**: a clean checkout starts with `docker compose up --build` and returns sample search results

---

## Phase 6: User Story 4, sign in (P3)

**Goal**: a traveller signs in through Amazon Cognito and signs out; visitors can use everything else without signing in

**Independent Test**: sign in and out; the session is kept and cleared; search still works after sign-out (spec US4)

### Tests for User Story 4

- [ ] T042 [P] [US4] Write failing tests in `backend/tests/test_auth.py`: the login redirect has a PKCE `S256` challenge and a `state`; a callback with a mismatched `state` redirects to `/app/?signin=failed` and sets no session; logout clears the cookie (research 1)
- [ ] T043 [P] [US4] Write failing tests in `backend/tests/test_auth_tokens.py`: an ID token with a bad signature, wrong issuer, wrong audience or past expiry is rejected, using a locally generated key and a JWKS stub (research 2)
- [ ] T044 [P] [US4] Write failing tests in `backend/tests/test_session_cookie.py`: the cookie is HTTP-only, `SameSite=Strict`, and `Secure` unless `COOKIE_SECURE=false`; a tampered signature is rejected (rule 24; research 3)
- [ ] T045 [P] [US4] Write failing tests in `web/tests/auth-links.test.tsx`: a signed-out page shows Sign in; a signed-in page shows Sign out; search works when signed out (spec US4 scenario 2)

### Implementation for User Story 4

- [ ] T046 [US4] Implement `backend/app/auth.py`: PKCE and `state` generation, login redirect to Cognito hosted sign-in (research 1)
- [ ] T047 [US4] Implement JWKS fetch and ID token validation in `backend/app/auth.py` with PyJWT (research 2)
- [ ] T048 [US4] Implement the callback, session cookie set and clear, and logout in `backend/app/auth.py`, and mount `/auth/login`, `/auth/callback` and `POST /auth/logout` in `backend/app/main.py` (`contracts/http-api.md`)
- [ ] T049 [US4] Read the signed-in state from the cookie in `backend/app/main.py` and return it as `signed_in` from `GET /api/welcome`
- [ ] T050 [US4] Add Sign in and Sign out controls to `web/src/App.tsx`, calling `/auth/login` and `POST /auth/logout`
- [ ] T051 [US4] Write `backend/tests/test_no_passwords.py` to check that no password field or password storage exists in `backend/app/` (FR-008, rule 46)

**Checkpoint**: sign-in works, and no password is stored

---

## Final Phase: Polish and cross-cutting

- [ ] T052 [P] Check the search form, unit control and sign-in controls for keyboard use, screen-reader labels and contrast in `web/src/App.tsx` and `web/src/Results.tsx` (rule 38; WCAG 2.2 AA)
- [ ] T053 [P] Update `README.md`: Stage 1 status and the "Not built yet" list (rule 4)
- [ ] T054 Add a `shortcut:` comment and a README entry for each known gap found during the build (rule 4)
- [ ] T055 Write `backend/tests/test_performance.py` to check that search with the sample data returns within 300 ms (NFR-001, rule 35)
- [ ] T056 Run `quickstart.md` sections 3 to 6 by hand and record the results in the pull request description

---

## Dependencies & Execution Order

### Phase dependencies

- **Setup (Phase 1)**: no dependencies
- **Foundational (Phase 2)**: depends on Setup; blocks all stories
- **User stories (Phases 3 to 6)**: start after Foundational. US1 and US2 can run in parallel. US3 depends on US1 search code (T021 to T024). US4 depends only on Foundational.
- **Polish (Final Phase)**: after the stories it checks

### Within each story

- Tests are written first and must fail
- Data access before search rules; search rules before routes; routes before web screens

### Parallel examples

```text
Phase 2: T005 and T008 and T010 and T012 can start together (different files)
US1 tests: T017, T018, T019, T020 together
US2 tests: T029 and T030 together
US4 tests: T042, T043, T044, T045 together
```

## Implementation Strategy

### MVP (User Story 1 and User Story 2)

1. Setup (Phase 1)
2. Foundational (Phase 2)
3. User Story 1 (Phase 3)
4. User Story 2 (Phase 4)
5. Stop and check the US1 and US2 independent tests in `quickstart.md`

### Full Stage 1

Then User Story 3 (Phase 5) for nearby hotels and the local run, User Story 4 (Phase 6) for sign-in, and the Final Phase.

## Notes

- Open items from the plan affect these tasks: the nearby search in US3 (plan open item 1), the sign-in configuration in T003 and T004 (plan open item 4, the Cognito user pool needs approval first), and the constitution wording on sign-in (plan open item 2).
- Existing code outside Stage 1 scope (`backend/app/agent.py`, `guard.py`, `limits.py`, chat routes) is not changed by these tasks (plan open item 3).
