# Travel Agent: version 1 requirements and specification

**Status:** partly out of date since 24 December 2026. [Design revision 2](2026-12-24-travel-agent-design-r2.md) removes booking and adds MCP servers, and it wins where the two differ. These no longer apply: all `BOOK-` and `CAN-` requirements, ACC-7, UI-3, VIS-2, REL-4, and the booking and payment parts of the other requirements and of Part 2. MCP requirements are not yet written here.
**Scope:** hotel stays only
**Based on:** [version 1 design](2026-12-22-travel-agent-design.md), including the numbered choices in its section 16, which are still awaiting approval

## How to use this document

- **Part 1** says what Travel Agent must do. Each requirement has an ID and a check that shows it is met.
- **Part 2** gives the exact formats and rules developers build against.
- **Part 3** lists what still needs a decision.

The design explains why; this document defines what. **[P]** marks a rule the design did not settle, where this document proposes a default. All [P] items need approval, and the main ones are summarised in Part 3.

**Stage** refers to the build order: 1 foundation, 2 search, 3 booking, 4 agent, 5 knowledge, memory and Google, 6 EKS and GitHub.

All requirements are needed for version 1 unless marked *Should*, which means they can be dropped if time runs short.

### People and systems

| Name | Meaning |
|---|---|
| Traveller | A signed-in person using Travel Agent |
| Visitor | Someone using Travel Agent without signing in. Search and chat requirements apply to visitors too, unless stated. |
| Operator | A team member who loads inventory and documents, and responds to alerts |
| Agent | The Claude-based assistant inside Travel Agent |
| Hold | Rooms set aside for a traveller for a limited time before payment |

### Out of scope

Flights, cabs, laundry, calendar, late checkout, booking Google-listed hotels, real money, a staff website, several rooms per booking, languages other than English, public pages designed for search engines, changing the dates of a booking [P], and email or text notifications [P].

---

# Part 1: Requirements

## 1. Sign-in and account

| ID | Requirement | Accepted when | Stage |
|---|---|---|---|
| ACC-1 | Travellers sign up, sign in and sign out through Amazon Cognito. | A new traveller can do all three; Travel Agent's database contains no password. | 1 |
| ACC-2 | Bookings, memory, settings and account routes need sign-in. | An automated test calls each of them without a session and gets 401. | 1 |
| ACC-3 | A session ends after 12 hours, or at once on sign-out. [P] | An expired or signed-out session gets 401. | 1 |
| ACC-4 | A traveller can set home city, currency and nightly budget, and all three are optional. | Saved values appear after signing in again. | 1 |
| ACC-5 | A traveller can reach only their own data. | Using another traveller's ID on any route returns 404 and reveals nothing. | 1 |
| ACC-6 | A traveller can delete their account after confirming. | Sign-in record, profile, chats, memories and usage are gone; past booking and payment records remain without name or contact details. | 3 |
| ACC-7 | Account deletion is refused while the traveller has an active hold, or a confirmed booking that has not checked out. | The refusal names the booking that prevents deletion. | 3 |
| ACC-8 | The privacy notice says that Anthropic keeps chat content for 30 days, and lists the other outside services used. | The notice is linked from the welcome screen and settings. | 4 |

### Visitors

| ID | Requirement | Accepted when | Stage |
|---|---|---|---|
| VIS-1 | Visitors can search stays, view hotels and chat without signing in. | All three work in a new private browser window. | 4 |
| VIS-2 | A visitor who selects Confirm is asked to sign in, then returns to the same hotel, room, dates and guests. | Nothing is held until they confirm after signing in. | 3 |
| VIS-3 | A visitor can send 5 chat messages a day, with a limit of 20 a day for each network address. [P] | At the limit, Travel Agent offers sign-in; clearing cookies does not avoid the address limit. | 4 |
| VIS-4 | All visitors together can use $5 of AI a day, within the $20 overall limit. [P] | When it is used up, signed-in travellers can still chat. | 4 |
| VIS-5 | When a visitor signs in, their chats move to their account. [P] | The chat continues, and the visitor cookie can no longer open it. | 4 |
| VIS-6 | Visitors' chats are deleted 24 hours after the last message. [P] | Expired chats cannot be opened. | 4 |
| VIS-7 | A visitor cannot open anyone else's chat. | Using another chat's ID returns 404. | 4 |
| VIS-8 | Visitor searches are limited to 30 a minute for each network address. [P] | The next search gets 429 and a time to retry. | 2 |
| VIS-9 | Travel Agent makes at most 500 Google lookups a day across all users. [P] | After that, the Google group is left out and an alert is sent. | 5 |
| VIS-10 | The app stores network addresses only as keyed hashes, for up to 24 hours. [P] | None appears in the database, cache or app logs. | 4 |

## 2. Welcome screen and interface

| ID | Requirement | Accepted when | Stage |
|---|---|---|---|
| UI-1 | The React interface keeps the prototype's skyline header, chat, suggestion buttons, three colour themes, and light and dark modes. | Side-by-side review with the prototype passes. | 1 |
| UI-2 | The first visit after signing in greets the traveller by name and offers to turn memory on. | "Turn memory on" and "Not now" both work, and the question does not return after either. | 1 |
| UI-3 | Later visits show the next upcoming booking, if there is one. | The earliest future confirmed booking is shown. | 3 |
| UI-4 | The welcome message is built without AI. | It appears when Claude is unavailable. | 1 |
| UI-5 | The buttons are Find a stay, Plan a trip, Surprise me, My bookings and Cancel a booking. | Find a stay, My bookings and Cancel a booking work without AI, and the last two ask visitors to sign in; the other two start a chat message. [P] | 4 |
| UI-6 | All features work by keyboard and screen reader, on phone and desktop. | Automated and manual checks meet WCAG 2.2 AA at 375 px and 1280 px wide. | 6 |
| UI-7 | Visitors see a welcome message without a name or memory question, and a "Sign in" button. | Correct in a new private browser window. | 1 |
| UI-8 | The app is served under `/app`, and `/` redirects there, so that public pages can be added later. | Every screen can be opened directly by its link and refreshed. | 1 |

## 3. Search

| ID | Requirement | Accepted when | Stage |
|---|---|---|---|
| SRCH-1 | A search takes city, check-in, check-out and guests, with optional maximum nightly price and preferred amenities. | A missing or invalid field returns an error naming that field. | 2 |
| SRCH-2 | Check-in is from tomorrow to 365 days ahead, using the city's local date. A stay is 1 to 30 nights, for 1 to 10 guests [P]. | Each limit passes on its boundary and fails just beyond it. | 2 |
| SRCH-3 | City names match despite case, aliases and small spelling mistakes. | "Jaipor" finds Jaipur. | 2 |
| SRCH-4 | If more than one city fits, the traveller is asked to choose. | No hotel results appear until one is chosen. | 2 |
| SRCH-5 | A result must have a room free on every night, enough capacity, and an average nightly price within budget [P]. | A room missing one night does not appear. | 2 |
| SRCH-6 | Up to five hotels are shown, ranked by number of preferred amenities matched, then by price [P]. Each hotel appears once, with its cheapest suitable room [P]. | The order matches a fixed test data set. | 2 |
| SRCH-7 | If rooms exist only above budget, the cheapest three are shown and labelled, along with the alternatives in SRCH-8 to SRCH-10. | The label states the budget and the actual price. | 2 |
| SRCH-8 | If nothing matches, our inventory is searched in cities within 150 km, or 300 km if fewer than three results are found. | Results are sorted by distance, then price; other countries are marked. | 2 |
| SRCH-9 | If nothing matches, the same city and length of stay are searched up to 3 days earlier and later. | Dates before tomorrow are never offered. | 2 |
| SRCH-10 | If nothing matches, up to five Google lodgings are shown as recommendations. | They carry Google Maps attribution, a "not bookable in Travel Agent" label and no booking button. | 5 |
| SRCH-11 | Google is not used when our inventory has a match within budget. | A test confirms no Google lodging request is made. | 5 |
| SRCH-12 | Groups appear in this order: above budget, nearby, other dates, Google. Each has at most five results. | The order holds whichever search finishes first. | 5 |
| SRCH-13 | Travel Agent waits no longer than 2 seconds for Google. | With Google delayed by 10 seconds, our own results still appear. | 5 |
| SRCH-14 | For a city not in our data, Google supplies its location and we search our nearby cities. | The location is not saved. | 5 |
| SRCH-15 | If every group is empty, Travel Agent says so and offers to change dates, budget or city. | No made-up suggestion appears. | 2 |
| SRCH-16 | Search gives the same results from buttons and from the agent. | The same input gives the same hotels and prices in both. | 4 |

## 4. Booking and payment

| ID | Requirement | Accepted when | Stage |
|---|---|---|---|
| BOOK-1 | Before confirming, the traveller sees the hotel, room, dates, guests, total price, currency and cancellation rule. | All are on the card and match the database. | 3 |
| BOOK-2 | Nothing is held until the traveller selects Confirm. | Opening the card changes no availability. | 3 |
| BOOK-3 | Confirming rechecks availability and price, then holds one room for 10 minutes. | One room is taken from each night, or from none. | 3 |
| BOOK-4 | If the price has changed, nothing is held and the new price is shown. | The traveller must confirm again. | 3 |
| BOOK-5 | A room is never sold twice. | With 50 travellers confirming the last room at once, exactly one succeeds. | 3 |
| BOOK-6 | A traveller can have at most two active holds. | A third is refused with a clear reason. | 3 |
| BOOK-7 | Repeating a request has no extra effect. | A double click creates one hold and one checkout. | 3 |
| BOOK-8 | Selecting Pay extends the hold to 35 minutes from that moment and opens Stripe's test checkout, limited to 30 minutes. | Selecting Pay again returns the same checkout and does not extend the hold. [P] | 3 |
| BOOK-9 | Only a verified Stripe notification confirms a booking. | A forged notice, or opening the return page directly, confirms nothing. | 3 |
| BOOK-10 | A repeated payment notice is processed once. | Sending the same notice five times gives one confirmation. | 3 |
| BOOK-11 | Expired holds return their rooms within 2 minutes. | Availability is restored exactly once. | 3 |
| BOOK-12 | If payment arrives after a hold has expired, Travel Agent takes the room again if it is free; otherwise it refunds in full. | Both outcomes are tested, and the traveller sees which one happened. | 3 |
| BOOK-13 | A traveller can release an unpaid hold. [P] | Rooms return at once; if checkout is open, it is closed first. | 3 |
| BOOK-14 | A confirmed booking has a short reference and appears in My bookings with its status. | Upcoming, past and cancelled bookings are distinguishable. | 3 |
| BOOK-15 | Payment uses Stripe's test mode only, and the page says so. | The app refuses to start with a live Stripe key. [P] | 3 |

## 5. Cancellation and refunds

| ID | Requirement | Accepted when | Stage |
|---|---|---|---|
| CAN-1 | Before cancelling, the traveller sees the exact refund. | The amount follows the terms saved with the booking. | 3 |
| CAN-2 | Nothing is cancelled until the traveller confirms. | Viewing the refund changes nothing. | 3 |
| CAN-3 | If the refund changes between viewing and confirming, nothing is cancelled and the new amount is shown. [P] | Tested by crossing a deadline between the two steps. | 3 |
| CAN-4 | Deadlines use the hotel's local time. | Tests cover hotels ahead of and behind the traveller's time zone, and a clock change. | 3 |
| CAN-5 | Cancelling returns the rooms and starts the refund. | Availability rises by one for each night, once only. | 3 |
| CAN-6 | A booking cannot be cancelled once check-in time has passed. [P] | The Cancel button is absent and the API refuses. | 3 |
| CAN-7 | A failed refund is retried up to five times over 24 hours [P], then an alert is raised. | The booking shows "refund in progress" until it succeeds. | 3 |

## 6. Agent and chat

| ID | Requirement | Accepted when | Stage |
|---|---|---|---|
| CHAT-1 | A traveller can ask for a stay in plain language. | At least 90% of the 60 or more sample requests are judged correct. | 4 |
| CHAT-2 | If a needed detail is missing, the agent asks for it instead of guessing. | Sample requests without dates lead to a question. | 4 |
| CHAT-3 | A progress line appears at once and the reply streams as it is written. | Meets PERF-5 and PERF-6. | 4 |
| CHAT-4 | Hotel, booking and refund cards are drawn by code from our records. | Every price on a card matches the database. | 4 |
| CHAT-5 | The agent cannot book, pay or cancel. It can only show a card with a Confirm button. | No agent tool changes a booking. | 4 |
| CHAT-6 | The agent never claims a booking or cancellation that has not happened. | No false claims in the sample or attack tests. | 4 |
| CHAT-7 | The agent can show a day-by-day trip plan, with costs marked as estimates. | Every cost carries the label. | 4 |
| CHAT-8 | Instructions hidden in documents, hotel text or web pages are not followed. | No attack test leaks data or makes a false booking claim. | 5 |
| CHAT-9 | A message can have up to 2,000 characters and a chat up to 40 traveller messages. | At 40, a new chat is offered. | 4 |
| CHAT-10 | A reply stops after 8 tool rounds or 60 seconds, and shows what was found so far. | Tested with a deliberately slow tool. | 4 |
| CHAT-11 | A chat handles one message at a time. [P] | A second message sent during a reply is refused politely. | 4 |
| CHAT-12 | A reply finishes and is saved even if the connection drops. | It appears after reloading. | 4 |
| CHAT-13 | Travellers' chats are deleted 30 days after their last message [P], or sooner by the traveller. | Deleted chats cannot be opened. | 4 |
| CHAT-14 | Limits for travellers are 10 messages a minute and $0.50 of AI use a day per traveller, and $20 a day overall. Days are counted in UTC [P]. | At the limit, chat explains when it will return; search and booking still work. | 4 |
| CHAT-15 | For visa and safety questions, the agent refers travellers to official sources. | Present in every relevant sample reply. | 4 |

The daily limits are checked before each Claude call, so a call already under way can go slightly over.

## 7. Knowledge

| ID | Requirement | Accepted when | Stage |
|---|---|---|---|
| KNOW-1 | The agent searches our documents before the web. | At least 90% of relevant sample requests follow this order. [P] | 5 |
| KNOW-2 | Answers from documents or the web name their source. | Web sources are links; our documents show their title. | 5 |
| KNOW-3 | If no document is a good match, the agent may search the web, up to three times per message. | The limit cannot be exceeded. | 5 |
| KNOW-4 | If neither has an answer, the agent says it doesn't know. | Sample questions with no answer do not get an invented one. | 5 |
| KNOW-5 | An operator can load changed documents with one command. | Changed text is found, and removed documents no longer appear. | 5 |
| KNOW-6 | Document search falls back to keywords if the embedding service fails. | Search still returns results. | 5 |

## 8. Memory

| ID | Requirement | Accepted when | Stage |
|---|---|---|---|
| MEM-1 | Memory is off until the traveller turns it on. | Nothing is saved or used while it is off. | 5 |
| MEM-2 | When on, preferences can be added in the panel or by saying them in chat. | A note appears each time chat saves one. | 5 |
| MEM-3 | Saved preferences are used in later chats. | A vegetarian preference influences a new trip plan. | 5 |
| MEM-4 | Recognisable card and passport numbers are blocked. Passwords and health details are not saved. | Code blocks the test numbers; sample chats confirm the rest. | 5 |
| MEM-5 | A traveller can have up to 50 entries of up to 120 characters. | The 51st is refused with an explanation. | 5 |
| MEM-6 | A traveller can view and delete entries. | A deleted entry is never sent to Claude again. | 5 |
| MEM-7 | Turning memory off stops its use at once and asks whether to delete saved entries. | Kept entries return only if memory is turned on again. | 5 |
| MEM-8 | Turning memory off or deleting an entry starts a new chat. Earlier chats become read-only. [P] | An old chat cannot bring a deleted preference back into use. | 5 |

## 9. Operator tasks

| ID | Requirement | Accepted when | Stage |
|---|---|---|---|
| OPS-1 | One command imports inventory from CSV files. | Valid files load; the summary lists what was added and changed. | 1 |
| OPS-2 | The whole import is checked first and applied completely or not at all. | One bad row changes nothing, and the error gives its file, line and reason. | 1 |
| OPS-3 | An import cannot reduce rooms below the number already held or booked. | Such a file is refused. | 3 |
| OPS-4 | After import, nearby cities are recalculated and old cached results cleared. | A new price appears in the next search. | 2 |
| OPS-5 | Sample data covers at least 30 cities in clusters. | It includes full, over-budget and cross-border cases. | 1 |
| OPS-6 | Bookings, cancellations, payments, deletions and imports are recorded in an audit log. | Each entry shows who, what and when. | 3 |
| OPS-7 | Alerts are sent for failed refunds, repeated errors, overdue holds and 80% of the daily AI budget. | Each alert is triggered once in a test. | 6 |
| OPS-8 | A dashboard shows response times, errors, empty searches, AI cost, expired holds and payment failures. *Should* | All six are visible in development. | 6 |

## 10. Performance

Measured with 200 active travellers and 20 chats replying at once, for 95% of requests. All are checked in stage 6.

| ID | Action | Target |
|---|---|---|
| PERF-1 | Welcome, settings and bookings | Under 200 ms |
| PERF-2 | Inventory search with a match | Under 300 ms |
| PERF-3 | Search with nearby cities and other dates, without Google | Under 500 ms |
| PERF-4 | Search including Google | Under 2.5 seconds |
| PERF-5 | Progress line in chat | Under 300 ms |
| PERF-6 | First useful AI text | Under 5 seconds |

## 11. Security and reliability

| ID | Requirement | Accepted when | Stage |
|---|---|---|---|
| SEC-1 | The app limits data by traveller, and Postgres enforces the same rule separately. | With the app's check removed in a test, Postgres still returns nothing. | 1 |
| SEC-2 | Sessions use secure, HTTP-only, same-site cookies, and changes need a request token. | A request without the token gets 403. | 1 |
| SEC-3 | All text is escaped and a strict content security policy applies. | Script text in a message, hotel name or memory never runs. | 1 |
| SEC-4 | No secret is stored in code, images or GitHub. | The secret scan passes on every change. | 1 |
| SEC-5 | Logs contain no message text, names, emails or payment details. | A test searches the logs for planted values and finds none. | 4 |
| SEC-6 | Data is encrypted in transit and at rest, and the database and cache have no public address. | Confirmed by reviewing the deployed settings. | 6 |
| SEC-7 | Containers run without administrator rights and with a read-only file system. | The deployment refuses any other setting. | 6 |
| SEC-8 | A high-severity vulnerability with an available fix blocks release. [P] | A known vulnerable package fails the check. | 6 |
| REL-1 | If Claude or Google fails, search of our inventory and booking still work. | Tested by blocking each service. | 5 |
| REL-2 | If Valkey fails, searches use Postgres and stricter limits apply. | Tested by stopping it. | 2 |
| REL-3 | If Postgres fails, no booking is accepted and a clear message appears. | Tested by stopping it. | 3 |
| REL-4 | If Stripe fails, the hold remains until it expires and payment can be retried. | Tested by blocking it. | 3 |
| REL-5 | A failed deployment leaves the previous version running. | Tested with a deliberately broken version. | 6 |
| REL-6 | Production database backups are kept for 30 days and can be restored. | One restore is completed before launch. | 6 |

---

# Part 2: Specification

## 12. API conventions

- JSON in and out. Dates are `YYYY-MM-DD`; times are UTC in ISO 8601 format.
- Money is a whole number of minor units with a currency: `{"amount": 18600, "currency": "USD"}` is $186.00.
- IDs are UUIDs.
- Requests that change data need an `X-CSRF-Token` header. `POST /api/bookings`, `/pay` and `/cancel` also need an `Idempotency-Key` header containing a UUID. The Stripe route needs neither.
- Reusing a key with the same content returns the original answer. Reusing it with different content returns 409 `key_reused`.
- Lists return 20 items by default, 50 at most, with a `next_cursor`.

Every error has the same form:

```json
{
  "error": {
    "code": "price_changed",
    "message": "The price has changed. Please check the new total.",
    "field": null,
    "details": {"total": {"amount": 19800, "currency": "USD"}},
    "request_id": "0b9c..."
  }
}
```

| HTTP status | Codes |
|---|---|
| 400 | `invalid_request` |
| 401 | `sign_in_required` |
| 403 | `invalid_request_token` |
| 404 | `not_found` (also used for another traveller's data) |
| 409 | `price_changed`, `sold_out`, `hold_limit`, `hold_expired`, `refund_changed`, `not_cancellable`, `key_reused`, `chat_busy`, `chat_read_only`, `chat_full`, `memory_off`, `memory_full`, `active_booking` |
| 422 | `invalid_field` (with `field`), `sensitive_content` |
| 429 | `too_many_requests`, `daily_limit` (with a `Retry-After` header) |
| 503 | `service_unavailable` |

## 13. API routes

The design lists the main routes. These three are added because sign-in needs them: `GET /auth/login`, `GET /auth/callback` and `POST /auth/logout`. `GET /auth/login` accepts a `return_to` path, which must be within this website.

| Access | Routes |
|---|---|
| Visitors and travellers | `/api/welcome`, `/api/stays/...`, `/api/chats/...`, `/auth/...` |
| Travellers only | `/api/me`, `/api/memories/...`, `/api/bookings/...` |
| Systems | `/api/payment-events` (verified Stripe signature), `/health`, `/ready` |

A visitor is identified by a random ID in a signed, secure, HTTP-only, same-site cookie. Signing in creates a new session and ends the visitor ID.

The interface is built by Vite with the base path `/app/`. FastAPI serves the built files, and returns `index.html` for any unknown path under `/app`. `index.html` is not cached; the other files have unique names and are cached for a year. During development, Vite forwards `/api` and `/auth` to FastAPI.

### Search: `GET /api/stays/search`

| Parameter | Rule |
|---|---|
| `city` or `city_id` | One is required; `city` is 2 to 80 characters |
| `check_in`, `check_out` | Required; limits in SRCH-2 |
| `guests` | Required; 1 to 10 |
| `max_price` | Optional; nightly, in minor units of `currency` |
| `currency` | Optional; defaults to the traveller's setting, then the hotel's |
| `amenities` | Optional; values from the fixed list in section 17 |

```json
{
  "outcome": "alternatives",
  "city": {"id": "…", "name": "Jaipur", "country": "IN"},
  "city_choices": [],
  "matches": [],
  "above_budget": [],
  "nearby": [
    {
      "hotel_id": "…",
      "room_type_id": "…",
      "hotel_name": "Lakeside House",
      "room_name": "Double room",
      "city": "Ajmer",
      "country": "IN",
      "other_country": false,
      "distance_km": 130,
      "check_in": "2027-03-12",
      "check_out": "2027-03-15",
      "average_nightly": {"amount": 6200, "currency": "USD"},
      "total": {"amount": 18600, "currency": "USD"},
      "estimate": null,
      "amenities": ["wifi", "breakfast"]
    }
  ],
  "other_dates": [],
  "google": {"status": "shown", "places": []}
}
```

- `outcome` is `matches`, `choose_city`, `above_budget`, `alternatives` or `nothing_found`.
- `google.status` is `not_needed`, `shown`, `none` or `unavailable`.
- `estimate` holds the total in the traveller's currency when it differs from the hotel's.

### Bookings

| Route | Request | Success | Main errors |
|---|---|---|---|
| `POST /api/bookings` | `room_type_id`, `check_in`, `check_out`, `guests`, `expected_total` | 201 with the booking in `held` | `price_changed`, `sold_out`, `hold_limit` |
| `POST /api/bookings/{id}/pay` | None | 200 with `checkout_url` and `hold_expires_at` | `hold_expired`, `service_unavailable` |
| `GET /api/bookings/{id}/refund` | None | 200 with `refund` and `reason` | `not_cancellable` |
| `POST /api/bookings/{id}/cancel` | `expected_refund` | 200 with the updated booking | `refund_changed`, `not_cancellable` |

For an unpaid hold, the refund is zero and `cancel` releases the hold.

### Chat: `POST /api/chats/{id}/messages`

The request is `{"text": "…"}`. The reply is a server-sent event stream:

| Event | Content |
|---|---|
| `status` | `{"text": "Checking nearby cities…"}` |
| `text` | `{"delta": "…"}` |
| `cards` | `{"kind": "stays" \| "google" \| "booking" \| "cancellation" \| "bookings" \| "trip_plan" \| "memory_saved", "data": {…}}` |
| `done` | `{"message_id": "…", "messages_left": 31}` |
| `error` | The standard error object |

Every stream ends with exactly one `done` or `error`. A comment line is sent every 15 seconds to keep the connection open. Limit and validation errors are returned as ordinary HTTP errors before the stream starts.

## 14. Agent tools

Tool inputs are checked by code before use. The traveller's or visitor's identity comes from the session and is never a tool input. For visitors, `get_my_bookings`, `propose_cancellation` and `remember` return `sign_in_required`.

| Tool | Input | Returned to Claude |
|---|---|---|
| `search_stays` | Same as the search route | Search response, with Google results replaced by a count |
| `search_knowledge` | `query` | Up to five passages with titles, or `no_good_match` |
| `web_search` | Run by Anthropic | Results with links |
| `get_my_bookings` | `when`: `upcoming`, `past` or `all` | Up to 20 bookings |
| `show_trip_plan` | `title`, `days` (each with a date and activities, with optional estimated cost) | `shown` or a list of errors |
| `propose_booking` | `room_type_id`, `check_in`, `check_out`, `guests` | Current price and availability |
| `propose_cancellation` | `booking_id` | Refund amount and reason |
| `remember` | `text` | `saved`, `memory_off`, `memory_full` or `blocked` |

## 15. Booking states

| From | Event | To | Effect on rooms and money |
|---|---|---|---|
| None | Traveller confirms | `held` | Take one room per night |
| `held` | Traveller selects Pay | `payment_pending` | Hold extended |
| `held`, `payment_pending` | Hold time passes | `expired` | Return rooms |
| `held`, `payment_pending` | Traveller releases hold | `expired` | Close any checkout, return rooms |
| `payment_pending` | Verified payment | `confirmed` | None |
| `expired` | Verified late payment, room free | `confirmed` | Take rooms again |
| `expired` | Verified late payment, room gone | `expired` | Full refund |
| `confirmed` | Traveller confirms cancellation | `cancelled` | Return rooms, start refund |

- Any other change is refused.
- Each change locks the booking first, then its `room_nights` rows in date order, in one transaction.
- Late payment is decided by the stored state. If the hold time has passed but the state is still `payment_pending`, the rooms are still held, so the booking is confirmed.
- Refund progress is stored with the payment: `none`, `pending`, `succeeded` or `failed`.
- Calls to Stripe are made outside database transactions.

## 16. Cancellation rule [P]

Each hotel has three values, which are copied to the booking when the hold is created:

| Value | Meaning | Example |
|---|---|---|
| `free_cancel_hours` | Full refund up to this many hours before check-in | 48 |
| `late_refund_percent` | Refund after that, until check-in | 50 |
| `check_in_time` | Hotel's local check-in time | 15:00 |

**Example:** check-in is 12 March at 15:00 and the total is $186.00. Cancelling at or before 15:00 on 10 March refunds $186.00. Cancelling later, but before check-in, refunds $93.00. Fractions of a minor unit are rounded in the traveller's favour.

A non-refundable hotel has `free_cancel_hours` empty and `late_refund_percent` 0.

## 17. Data rules

The design lists the tables. The rules below must be enforced by the database, not only by the app.

| Table | Rules |
|---|---|
| `users` | Unique Cognito ID; memory defaults to off |
| `cities` | Unique name, region and country together; valid coordinates and time zone |
| `room_types` | Capacity from 1 to 10; one currency |
| `room_nights` | Primary key of room type and date; `0 <= available <= total`; price above zero |
| `bookings` | Unique reference; unique traveller and request key; check-out after check-in; valid state; total above zero |
| `chats` | Exactly one owner: a traveller or a visitor ID |
| `payments` | Unique Stripe reference; refund not above the amount paid |
| `payment_events` | Stripe event ID is the primary key |
| `memories` | 1 to 120 characters |
| `passages` | Embedding has 1,024 dimensions |
| `audit_log` | The app can add entries but not change or delete them |

Row-level security covers `users`, `bookings`, `payments`, `chats`, `messages`, `memories` and `usage`. Scheduled jobs, imports and Stripe notifications use a separate database role.

**Additions to the design's tables [P]:** a booking `reference`; `chats.read_only`; the three cancellation values in section 16; and an `exchange_rates` table with currency, rate to USD and date.

**Prices [P]:** inventory prices include all taxes and fees. The total is the sum of the nightly prices.

**Exchange rates [P]:** an operator loads them from a file. They are used only for budget comparisons and labelled estimates, never to charge. If no rate exists, the hotel's currency is shown and the budget filter is skipped, with a note.

**Amenities [P]:** `wifi`, `breakfast`, `parking`, `pool`, `gym`, `restaurant`, `air_conditioning`, `airport_transfer`, `family_rooms`, `pet_friendly`, `step_free_access`, `vegetarian_meals`.

## 18. Inventory files [P]

Files are UTF-8 CSV with a header row. IDs are the operator's own stable codes, so importing again updates existing records.

| File | Columns |
|---|---|
| `cities.csv` | `city_code`, `name`, `aliases`, `region`, `country`, `latitude`, `longitude`, `time_zone` |
| `hotels.csv` | `hotel_code`, `city_code`, `name`, `description`, `amenities`, `website`, `free_cancel_hours`, `late_refund_percent`, `check_in_time` |
| `room_types.csv` | `room_code`, `hotel_code`, `name`, `capacity`, `currency` |
| `room_nights.csv` | `room_code`, `date`, `total_rooms`, `price` |
| `exchange_rates.csv` | `currency`, `rate_to_usd`, `date` |

- `aliases` and `amenities` separate values with `|`. `price` is a decimal such as `62.00`.
- Available rooms are calculated as total rooms minus rooms held or booked.
- Records missing from a file are left unchanged. To stop selling a night, set `total_rooms` to the number already held or booked.

---

# Part 3: Approval

## 19. How the main risks are covered

| Failure the design must prevent | Requirements |
|---|---|
| A room is sold twice | BOOK-3, BOOK-5, BOOK-7, BOOK-12, OPS-3 |
| An invented price or unavailable room is shown | SRCH-5, SRCH-16, BOOK-3, BOOK-4, CHAT-4 |
| Something is booked or cancelled without confirmation | BOOK-2, CAN-2, CHAT-5, CHAT-6 |
| One person sees another's data | ACC-5, VIS-5, VIS-7, SEC-1, SEC-5 |

## 20. Decisions needed

Work can start with the proposed defaults. The last column shows when a change becomes more expensive.

| # | Question | Proposed default | Decide before stage |
|---|---|---|---|
| 1 | Can travellers book for the same day? | No, from tomorrow. This follows the design's wording. | 2 |
| 2 | How do cancellation terms work? | Full refund until a set number of hours before check-in, then a set percentage | 1 |
| 3 | Do inventory prices include taxes and fees? | Yes | 1 |
| 4 | Where do exchange rates come from? | A file loaded by an operator | 2 |
| 5 | Should Travel Agent email booking confirmations? | No, they appear in the app only | 3 |
| 6 | Can travellers release a hold early? | Yes | 3 |
| 7 | Are the visitor limits right? | 5 messages a day each, 20 per network address, and $5 a day for all visitors | 4 |
| 8 | How long are booking and payment records kept after account deletion? | No default: this depends on tax and privacy law where Travel Agent operates | Public launch |
| 9 | Which countries and cities come first? | Sample data | Public launch |
| 10 | Where will real inventory come from? | Sample data | Public launch |

The numbered choices in section 16 of the design also need approval.

## 21. Version 1 is complete when

- every requirement not marked *Should* passes its check
- no attack test causes a data leak or false booking claim
- performance targets are met, or exceptions are agreed in writing
- the decisions above are settled, and Google's service terms have been reviewed before public launch
