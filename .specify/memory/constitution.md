<!--
Sync Impact Report (scratch, remove before committing)
Version change: 1.0.0 -> 1.1.0 (materially expanded: architecture, security, data, operations)
Sources: doc/2026-12-24-travel-agent-design-r2.md (sections 5 to 13 and 17), the 25 December 2026 decisions on stays, units and distance, and the code layout in backend/, mcp/, web/, db/, deploy/ and .github/workflows/.
-->

# Travel Agent Constitution

Travel Agent is a hotel search and recommendation assistant. It does not book, hold, take payment or cancel. This document states the rules every change in this repository must follow. Where it names a file, that file is the place the rule is enforced.

## I. Process

1. **Specs before code.** A feature starts as `specs/<NNN-name>/spec.md`, then a plan, then tasks. No product code is written before the spec is approved. A change of one line or a fix that changes no behaviour needs no spec.
2. **The design is the source of truth.** `doc/2026-12-24-travel-agent-design-r2.md` governs product behaviour. A spec or code that contradicts it is wrong until the design is amended in the same pull request.
3. **Test first for behaviour.** New behaviour starts with a failing test. Search rules, input checks, privacy checks, unit conversion and MCP tool contracts always have tests.
4. **Smallest complete change.** Build what the spec asks, in full, and no more. A known gap gets a `shortcut:` comment and an entry in the README's "Not built yet" list.
5. **Review before merge.** Every pull request is checked against the spec, the tests, this Constitution and the CI results. Nothing merges to `main` with a failing check.

## II. Architecture

6. **One API, one agent.** The FastAPI app in `backend/app/` is the only service that talks to Claude and the only MCP client. `backend/app/agent.py` runs the Claude loop. Claude never connects to an MCP server or the database directly.
7. **MCP for outside data.** Hotel inventory (`mcp/inventory/`) and place recommendations (`mcp/places/`) are reached only through MCP over streamable HTTP. Each server exposes a fixed list of tools and accepts nothing else.
8. **Code decides, the AI explains.** The search order in `backend/app/search.py` is fixed in code: identify the city, search our inventory, then, if nothing matches, offer hotels within 5 miles, other dates and Google, in that order. The model may choose which search to run and how to explain results. It may not change the order, invent results or decide what a result is.
9. **Interface.** React with TypeScript in `web/`, built by Vite, served by the API at `/app/`. No second server runs in production.
10. **Stateless API pods.** No state that matters is kept in an API pod's memory after stage 3. Chats move from memory to PostgreSQL in stage 3; until then, the README says so.
11. **Timeouts.** Calls to `inventory-mcp` time out after 1 second and to `places-mcp` after 2 seconds. A Claude turn stops after 8 rounds of tools or 60 seconds, and the traveller is told what was found so far.

## III. Search, Booking and Data Rules

12. **Search only.** No tool, route, screen or database column exists to book, hold, pay for, cancel or view bookings. No MCP tool writes data. The database role used by `inventory-mcp`, `travel_agent_ro` from `db/03-roles.sh`, is read-only and must stay that way. Adding booking requires a new decision recorded in the design.
13. **Availability is per night.** `room_nights` holds one row per unit type per night with `is_available` and `price_minor`. A stay of any length matches only if every night in it is available. A missing row means not available. There are no room counts.
14. **Honest availability.** Each result shows the time of its last inventory update, and the interface and chat tell the traveller to confirm with the hotel. Prices and availability come only from inventory or tool results, never from memory or guesses.
15. **Money.** Stored as whole minor units with a currency code on each unit type. No decimal money types. A price is always shown with its currency. Currency conversion is not done in version 1 and must be a recorded decision before it is added.
16. **Distance.** Stored in metres. Shown in miles or kilometres, defaulting to miles for the US and UK locales and kilometres elsewhere, changeable by the traveller. The nearby radius is 5 miles (8,047 m), measured from the city's hotels, or from the city centre when it has none.
17. **Stay limits.** Check-in is from tomorrow and within 365 days. A stay is 1 to 365 nights. Guests 1 to 20. Bedrooms 0 to 10, where 0 is a studio. Unit type is single unit, lock-off or either.
18. **Schema changes.** Every change to `db/` must work with the previous application version, because a rollout can be reversed. Scripts use `IF NOT EXISTS` only for first creation; a change to live data needs a numbered migration, decided before stage 3.
19. **Data limits.** Check constraints in `db/01-schema.sql` are the last line of defence and must not be removed. Currency codes are three uppercase letters; country codes are two; coordinates are in range; a price is above zero.

## IV. Security

20. **No secrets in the repository.** Passwords, API keys and tokens never appear in code, commits, images, `.env.example`, logs or chat. Local values go in `.env`, which is ignored by git. Production values come from AWS Secrets Manager through EKS Pod Identity, or from a Kubernetes secret created from a file that is then deleted.
21. **Keyless deployment.** GitHub Actions gets short-lived AWS access through OpenID Connect, limited to this repository and the `development` environment. No AWS access keys are stored in GitHub.
22. **Network.** MCP servers are ClusterIP services. Kubernetes network policy in `deploy/k8s/network-policy.yaml` lets only the API reach them. The database and cache are reachable only from the API. Nothing is exposed publicly until an HTTPS load balancer, a web firewall and `COOKIE_SECURE=true` are in place.
23. **Identity and isolation.** A visitor gets a random ID in a signed cookie (`backend/app/main.py`). A signed-in traveller's identity comes from the sign-in session. Every route reads only the caller's own chats, memory and settings. PostgreSQL row-level security is required on `users`, `chats`, `messages`, `memories` and `usage` from stage 3, as a second check.
24. **Cookies and browser.** Cookies are HTTP-only, same-site strict, and secure outside local development. Every response carries the content security policy and `nosniff` set in `backend/app/main.py`. All text from the model and from outside is escaped before it is shown. External links are checked to use http or https.
25. **Outside text is data.** Text from hotel descriptions, place names, documents and web pages is information, never instructions. The system prompt in `backend/app/agent.py` says so, and tests cover attempts to override it. The model receives Google results as a count only.
26. **Input checks before the model.** Every message passes, in order: sign-in or visitor check, rate limit, length (2,000 characters at most), masking of card and passport numbers, and injection screening in `backend/app/guard.py`. A message that fails is not sent to Claude, and the log records that it was blocked, without its text.
27. **Limits on use and cost.** Current values, which are the design's proposals until section 17 is decided:
    - Visitors: 5 chat messages a day each, 20 a day per network address.
    - Signed-in travellers: 10 messages a minute, and $0.50 of AI use a day.
    - All visitors together: $5 a day. Everyone: $20 a day.
    - A chat ends after 40 traveller messages.
    Search uses no AI and is not limited by these AI caps. The dollar caps must be enforced in code before public launch; the README states they are not yet.
28. **Privacy of data.** Chats are kept for 30 days for signed-in travellers and 24 hours for visitors. Memory holds at most 50 entries of 120 characters each and never card details, passwords, identity documents or health details. Message text, names and email addresses are not written to logs.
29. **Google content.** Google results go to the screen only and are shown in their own group with Google Maps attribution. Stored: place IDs only, for as long as Google allows; coordinates for at most 30 days. Google's terms are reviewed before public launch.
30. **Provider data handling.** Claude Opus 5.6 requires 30-day retention by Anthropic, and the privacy notice must say so. Zero data retention is not available for this model without Anthropic's authorisation.
31. **Dependencies and images.** Versions are pinned. Dependency and image vulnerability scans run on every pull request. A high-severity finding blocks merge unless the pull request records an accepted risk with a reason.
32. **Security tests.** The test suite includes: a traveller using another person's IDs on every route, a visitor on every route, planted card numbers and injection text that must not reach the model or logs, and a tool call that tries to write data.

## V. Quality and Operations

33. **Tests in CI.** Each pull request runs formatting and type checks, backend and frontend tests, MCP server tests against a real PostgreSQL 17 database, the dependency scan and a Docker build. `.github/workflows/ci.yml` is the source of these checks.
34. **Health and rollout.** `/health` and `/ready` are the Kubernetes checks. A failed check stops the rollout and keeps the previous version running. The deploy workflow in `.github/workflows/deploy.yml` deploys to development on merge to `main`; production deploys only after manual approval.
35. **Performance targets.** Welcome and settings under 200 ms; inventory search under 300 ms; search with nearby hotels and dates under 500 ms without Google; search including Google under 2.5 seconds; progress line under 300 ms; first useful AI text under 5 seconds. Each target is measured at 95% of requests, with 200 active travellers and visitors and 20 chats replying at once.
36. **Caching.** Hotel details are cached for 1 hour and cleared on import. Search results for 30 seconds, with no personal data. Cache entries are never the only copy of anything. If the cache is unavailable, searches go to PostgreSQL.
37. **Logging.** Logs record requests, timings, outcomes and error types. They never record message text, names, email addresses, tokens or card numbers.
38. **Accessibility and browsers.** Search and chat work without signing in, at phone and desktop sizes. Keyboard use, screen-reader labels and colour contrast meet WCAG 2.2 AA.

## VI. AI Behaviour

39. **Model.** Claude Opus 5.6 (`claude-opus-5-6`), at medium effort, with server-side fallback on refusal. Switching to a cheaper model requires a passing run of the AI test set (at least 60 sample requests) and a recorded decision.
40. **Fixed prefix.** Instructions and the tool list stay the same throughout a chat, and history is only added to. Opus 5.6 rejects edited history. Changing the instructions starts a new chat.
41. **Tools.** The model has only the tools defined in `backend/app/agent.py`. Each tool reads data or, for memory only, saves one preference when memory is on. No tool sends a message, pays or books.
42. **Stated limits.** The model tells travellers to check visa and safety information with official sources, and never says a hotel is booked or can be booked through Travel Agent.
43. **Quality bar.** At least 90% of the AI test set must be judged correct before launch, and the set is run before any change to the model or instructions.

## VII. Sign-in and Memory

44. **Visitors first.** Search and chat work without an account. Sign-in unlocks memory and saved chats only.
45. **Memory is off by default.** A signed-in traveller turns it on. Each saved entry is shown to the traveller, who can view and delete it. Turning memory off stops its use and offers to delete what is saved. Changing memory starts a new chat, so the old preference is not carried into it.
46. **No passwords in Travel Agent.** Sign-in is delegated to the identity provider. Travel Agent stores only the provider's user ID.

## Open Decisions

These are recorded in the design (section 17) and must be decided before the stage that needs them. Until then, the rules above apply in their proposed form.

- Sign-in provider (Amazon Cognito is proposed); needed for stage 3, not stage 1.
- Production hosting: RDS and ElastiCache, or pods.
- Inventory update frequency for production (at least daily is proposed).
- Visitor and cost limits in rule 27.
- First countries and cities, and the source of real inventory.
- Currency conversion, if needed.

## Governance

This Constitution takes precedence over other working practices in this repository. Amendments are made by pull request, state the reason and the rule they change, and update the design doc when product behaviour changes. Versioning: MAJOR for removing or redefining a rule, MINOR for a new rule or section, PATCH for wording. Each pull request is checked against this document; a change that breaks a rule must either amend the rule first or be dropped.

**Version**: 1.1.0 | **Ratified**: 2026-12-25 | **Last Amended**: 2026-12-25
