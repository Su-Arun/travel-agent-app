# Feature Specification: Stage 1 Foundation

**Feature Branch**: `main` (no branch created yet)

**Created**: 2026-12-25

**Status**: Draft, awaiting approval

**Source**: `doc/2026-12-24-travel-agent-design-r2.md`, section 15, stage 1; decisions of 25 December 2026 on stays and units.

**Input**: Build the foundation: the repository, local containers, the database schema with sample inventory, sign-in, and the welcome and search screens.

## Clarifications

### Session 2026-12-28

- Q: Should Stage 1 use Amazon Cognito for sign-in, as the design proposes, or leave sign-in as a placeholder until a later stage? → A: Use Amazon Cognito for sign-in

## Scope

In scope: repository layout, local containers, database schema and sample inventory, the welcome and search screens, and sign-in.

Out of scope (later stages): the chat, Claude, MCP-based search, Google recommendations, memory, documents, cache, and deployment to EKS.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Search a city without signing in (Priority: P1)

A visitor opens the welcome page, enters a city, dates, bedrooms, unit type and guests, and sees the stays that are available for every night.

**Why this priority**: this is the core of the product, and it must work for visitors before sign-in exists.

**Independent Test**: open the app with no account, run a search for Orlando on dates with known availability, and check the results against the sample data.

**Acceptance Scenarios**:

1. **Given** no account, **When** the visitor searches Orlando for 2 bedrooms, single unit, 4 guests on available dates, **Then** the matching stays are listed with nightly price, total price and the date of the last inventory update.
2. **Given** a stay where one night is not available, **When** the visitor searches those dates, **Then** that stay is not listed.
3. **Given** a stay of 1 night or of 30 nights, **When** the visitor searches, **Then** both lengths are accepted.
4. **Given** check-in on or before today, **When** the visitor searches, **Then** the form shows a message and no search is sent.

### User Story 2 - Choose miles or kilometres (Priority: P1)

The visitor sees distances in miles or kilometres. The default follows the browser's locale, and the visitor can change it.

**Why this priority**: distances appear on every result card and must be right from the first release.

**Independent Test**: set the browser locale to US and then to a European locale, and check the default; change the setting and check the distance text updates.

**Acceptance Scenarios**:

1. **Given** a US or UK browser locale, **When** the page loads, **Then** distances default to miles.
2. **Given** any other locale, **When** the page loads, **Then** distances default to kilometres.
3. **Given** the visitor changes the unit, **When** the page reloads, **Then** the chosen unit is kept in the browser.

### User Story 3 - Sample inventory and local run (Priority: P2)

A developer runs the whole stack locally and gets sample inventory for Orlando, Kissimmee, Lake Buena Vista and Clermont.

**Why this priority**: every later stage needs a working local stack and data to test against.

**Independent Test**: run the local containers from a clean checkout and confirm the sample data loads and the search returns results.

**Acceptance Scenarios**:

1. **Given** a clean checkout and a filled-in `.env`, **When** the developer starts the containers, **Then** the database has the sample cities, hotels, unit types and nightly rows, and no script fails.
2. **Given** the sample data, **When** the developer searches Orlando for a 2-bedroom single unit on dates where the sample unit is taken, **Then** no stay in Orlando is listed and nearby hotels within 5 miles are offered.

### User Story 4 - Sign in (Priority: P3)

A traveller can sign in to reach saved preferences and chats. Visitors can use the rest of the app without it.

**Why this priority**: sign-in unlocks memory and saved chats, which come in later stages. Stage 1 only needs the sign-in path in place.

**Independent Test**: sign in and out, and check that the session is kept and cleared.

**Acceptance Scenarios**:

1. **Given** a visitor, **When** they choose sign in and complete it, **Then** they return to the app signed in, and no password is stored by Travel Agent.
2. **Given** a signed-in traveller, **When** they sign out, **Then** the session ends and the search still works.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The app MUST let a visitor search without signing in.
- **FR-002**: A search MUST accept a city name, check-in and check-out dates, bedrooms (0 to 10, 0 for a studio), unit type (single unit, lock-off or either), and guests (1 to 20).
- **FR-003**: A stay MUST be listed only if every night in it is available for the chosen unit type.
- **FR-004**: Each result MUST show the nightly price, the total price, the currency, and the date and time of the last inventory update.
- **FR-005**: The interface MUST show distances in miles or kilometres, with the default taken from the browser locale and a control to change it.
- **FR-006**: The database MUST be created from the schema in `db/` and sample data in `db/`, and the read-only role MUST be created by the role script.
- **FR-007**: The repository MUST include local container definitions that start the database, both MCP servers and the API.
- **FR-008**: Sign-in MUST NOT store passwords in Travel Agent.
- **FR-009**: Sign-in MUST use Amazon Cognito as the identity provider.

### Key Entities

- **City**: name, country, region, coordinates, time zone.
- **Hotel**: city, name, coordinates, description, website.
- **Unit type**: hotel, name, bedrooms, single unit or lock-off, guest capacity, currency.
- **Night**: unit type, date, available or not, price per night, last updated.

### Non-Functional Requirements

- **NFR-001**: An inventory search MUST return within 300 ms for the sample data.
- **NFR-002**: Search MUST show no personal data, and the search endpoint MUST work without a session.

## Success Criteria *(mandatory)*

- **SC-001**: All acceptance scenarios in User Stories 1 to 4 pass, with User Story 4 completed.
- **SC-002**: A clean checkout starts with `docker compose up --build`, and the sample search returns the expected results.
- **SC-003**: The search rules tests and the schema check pass in CI.
- **SC-004**: No write tool exists in either MCP server.

## Assumptions

- Dates are interpreted in each city's time zone; the sample cities use America/New_York.
- Prices are shown in the currency stored on the unit type; no conversion is done in Stage 1.
- Google Places is not called in Stage 1.
- The user's distance unit is stored in the browser only in Stage 1; saving it to an account comes with sign-in in a later stage.
