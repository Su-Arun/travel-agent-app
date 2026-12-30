# HTTP API Contract: Stage 1

**Date**: 2026-12-28 | **Plan**: [../plan.md](../plan.md) | **Design**: section 11

Only the routes needed for Stage 1 are listed. Chat, settings, memory and hotel details come in later stages. All responses carry the content security policy and `nosniff` headers (rule 24). Search and welcome need no session (NFR-002).

## GET /api/welcome

Welcome text and example searches for the welcome screen.

**Response 200**

```json
{
  "message": "Find a place to stay. Search a city, dates and room needs.",
  "signed_in": false,
  "examples": [{"city": "Orlando", "bedrooms": 2, "unit_type": "single", "guests": 4}]
}
```

## GET /api/stays/search

**Query parameters**

| Name | Required | Rules |
|---|---|---|
| city | yes | text, 1 to 100 characters; matched against city names and aliases |
| check_in | yes | ISO date; tomorrow to 365 days ahead (rule 17) |
| check_out | yes | ISO date; after check_in; 1 to 365 nights |
| bedrooms | yes | integer 0 to 10 |
| unit_type | yes | `single`, `lockoff` or `either` |
| guests | yes | integer 1 to 20 |

**Response 200**

```json
{
  "city": {"id": "orlando", "name": "Orlando"},
  "results": [
    {
      "hotel_id": "string",
      "hotel_name": "string",
      "room_type_id": "string",
      "room_name": "string",
      "distance_m": 0,
      "nightly_price_minor": 0,
      "total_price_minor": 0,
      "currency": "USD",
      "last_updated": "2026-12-28T09:00:00Z"
    }
  ],
  "nearby": false
}
```

- `nearby` is `true` when the results are from hotels within 8,047 m (5 miles) because the city has no matching room (spec US3, acceptance 2).
- Stays where any night is unavailable are not listed (FR-003).
- `total_price_minor` is the sum of all nightly rows; prices are whole minor units (rule 15).
- Distances are in metres; the client converts for display (rule 16).

**Response 200 with no results**

```json
{"city": {"id": "orlando", "name": "Orlando"}, "results": [], "nearby": false}
```

**Errors**

| Status | When | Body |
|---|---|---|
| 400 | A parameter fails validation, or check-in is not tomorrow or later | `{"error": "check_in_invalid", "message": "Check-in must be from tomorrow."}` |
| 404 | No city matches | `{"error": "city_not_found"}` |
| 503 | `inventory-mcp` does not answer within 1 second | `{"error": "inventory_unavailable", "message": "Results are temporarily unavailable."}` |

Validation runs before any call to `inventory-mcp`.

## GET /auth/login

Redirects (302) to the Cognito hosted sign-in with `response_type=code`, the client ID, a PKCE challenge, a random `state`, and the callback URL. The `state` and PKCE verifier are stored in a short-lived signed cookie.

## GET /auth/callback

Query: `code`, `state`. Checks `state`, exchanges the code with the PKCE verifier, validates the ID token (signature, issuer, audience, expiry), sets the session cookie, and redirects (302) to `/app/`.

**Errors**: a missing or mismatched `state`, or a failed token check, redirects to `/app/?signin=failed`. No detail is shown and no token is logged (rule 37).

## POST /auth/logout

Clears the session cookie and redirects (302) to `/app/`. Cognito's logout endpoint is used for the browser session.

## GET /health and GET /ready

Open. `/health` returns 200 when the process runs. `/ready` returns 200 when the database and `inventory-mcp` can be reached, otherwise 503 (rule 34).
