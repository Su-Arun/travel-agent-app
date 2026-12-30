# Data Model: Stage 1 Foundation

**Date**: 2026-12-28 | **Plan**: [plan.md](./plan.md) | **Source**: `db/01-schema.sql`, design section 10

Stage 1 uses four tables from the existing schema. No new tables are added (see research item 4).

## Tables used in Stage 1

### cities

| Field | Type | Rules |
|---|---|---|
| id | text, primary key | |
| name | text | required; matched with `pg_trgm` for spelling tolerance (search step 1) |
| aliases | text array | default empty |
| region | text | default empty |
| country | text | required; two uppercase letters required by rule 19 (check constraint to be added) |
| latitude, longitude | double precision | required; in range (rule 19 check to be added); used for nearby centre when a city has no hotels |
| time_zone | text | required; sample cities use `America/New_York` (spec Assumptions) |

Unique on (`name`, `region`, `country`).

### hotels

| Field | Type | Rules |
|---|---|---|
| id | text, primary key | |
| city_id | references cities | required |
| name | text | required |
| latitude, longitude | double precision | in range (-90 to 90, -180 to 180); used for the 5-mile radius |
| description | text | default empty |
| amenities | text array | default empty |
| website | text | optional; http or https only (rule 24, check to be added) |

### room_types

| Field | Type | Rules |
|---|---|---|
| id | text, primary key | |
| hotel_id | references hotels | required |
| name | text | required |
| bedrooms | smallint | 0 to 10; 0 is a studio (rule 17) |
| is_lockoff | boolean | default false; false means single unit (rule 17: "either" is a search filter, not stored) |
| capacity | int | 1 to 20 guests (rule 17) |
| currency | char(3) | required; three uppercase letters (rule 19, check to be added); required for every price (rule 15) |

### room_nights

| Field | Type | Rules |
|---|---|---|
| room_type_id | references room_types | |
| night | date | one row per room type per night |
| is_available | boolean | a missing row means not available (rule 13) |
| price_minor | int | whole minor units; above zero (rules 15, 19) |
| updated_at | timestamptz | shown as the last inventory update (rule 14, FR-004) |

Primary key: (`room_type_id`, `night`). A stay matches only if every night from check-in up to, but not including, check-out has an `is_available = true` row (FR-003).

## Session data (not in the database)

| Item | Where | Contents | Lifetime |
|---|---|---|---|
| Signed-in session | HTTP-only cookie | Cognito user ID (`sub`), expiry, signature | Set on callback; cleared on logout |
| Distance unit | `localStorage` in the browser | `miles` or `kilometres` | Until changed |

## Validation rules (from the spec and the constitution)

- Check-in: from tomorrow and within 365 days; check-out after check-in; 1 to 365 nights (rule 17).
- Guests: 1 to 20. Bedrooms: 0 to 10. Unit type: `single`, `lockoff` or `either`.
- Any price returned includes its currency (rule 15).
- Results include the last inventory update time (rule 14).
- Distances are stored and compared in metres (rule 16).

## Relationships

- City 1 to many hotels.
- Hotel 1 to many room types.
- Room type 1 to many nightly rows.
