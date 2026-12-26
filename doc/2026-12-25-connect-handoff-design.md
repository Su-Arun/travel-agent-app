# Travel Agent: Amazon Connect handoff, design addition

**Status:** draft for approval, 25 December 2026
**Scope:** adds human handoff to the chat, using Amazon Connect. Amends the 24 December design (revision 2) where the two differ.
**Audience:** the developer, and the person who will operate the Connect setup.

## 1. Summary

When the Travel Agent's AI cannot help, or the traveller asks for a person, the chat is handed to a human agent through Amazon Connect. The agent sees the conversation and can reply in English or Tamil. The Travel Agent stays read-only: no booking, payment, cancellation, or changes to inventory, by the AI or by agents.

This is a learning build. It is set up manually in the AWS console, one step at a time, and it is kept small so each piece can be understood.

## 2. Changes from revision 2

| Topic | Revision 2 | This addendum |
|---|---|---|
| Nothing found | Show nearby hotels, other dates, and Google places (SRCH-8 to SRCH-10) | Offer a handoff to a person. Nearby and other-date results are not shown in this version. |
| Languages | English only | English and Tamil for chat text. The interface stays in English. |
| Human support | None | Handoff to a person through Amazon Connect chat |
| Voice | Not in version 1 | Later stage (section 9). US phone number first. |

Google Places and `places-mcp` remain in the design for recommendations. Whether they stay in this version is decision D4 (section 10).

## 3. Scope

**In scope (MVP)**
- Search and recommendations, read-only.
- Handoff to a person from chat, when the traveller asks or when a search finds nothing.
- Agent replies in English or Tamil, as text.
- A single Connect instance in one region, with one queue, one hours schedule, and one contact flow.

**Out of scope (MVP)**
- Voice, phone numbers, and transfers to phone numbers (later stage).
- Lex bots, Polly, and Contact Lens (later stage, when voice is added).
- Human-in-the-loop approval of AI actions (later stage). There are no AI write actions to approve.
- Booking, payment, cancellation, and refunds (still not planned).
- Connect voice in Tamil. Connect does not yet support it in the way needed for this (see section 7).

## 4. User flows

**Flow A: traveller asks for a person**
1. Traveller clicks "Talk to a person" or types a request for one.
2. The Travel Agent API sets the chat to `handoff_requested`.
3. The Travel Agent API starts a Connect chat contact (section 5) and returns the connection details to the browser.
4. The traveller sees "Connecting you to a team member. Typical wait: check the status line."
5. If an agent accepts, messages go to the agent. The AI stops replying in this chat until the agent ends it.
6. If no agent is free or it is outside hours, the traveller sees a message and can leave a note.

**Flow B: search finds nothing**
1. `search_stays` returns `nothing_found`.
2. The AI says there are no results for those dates and offers a handoff. No alternative hotels are suggested.
3. The traveller accepts or declines. Accepting runs Flow A.

**Flow C: AI cannot answer**
Repeated tool failures, or the reply limit (8 tool rounds or 60 seconds, CHAT-10), offer a handoff in the same way.

## 5. Connect components (MVP)

| Component | Purpose | Notes |
|---|---|---|
| Instance | One Connect environment | Region to be confirmed (decision D1). Chat only. |
| Users | Agent accounts | Built-in Connect users for MVP. The developer is the first agent. |
| Security profile | What agents can do | Agent role only, with chat permissions. |
| Routing profile | Which queues an agent handles, and how many chats at once | One chat queue. Concurrency set to 2 for the test. |
| Hours of operation | When handoffs are accepted | Default schedule, changeable later. |
| Queue | Holds chats waiting for an agent | Named `travel-agent-travel-support`. |
| Contact flow | Routing logic for handoff chats | Named `travel-agent-chat-handoff`. Hours check, queue, message if closed, disconnect. |
| Contact attributes | Context the Travel Agent API sends | See section 6. |

Naming: prefix everything with `travel-agent-` so it is easy to find and to delete later.

## 6. Travel Agent API changes

**New route:** `POST /api/chats/{id}/handoff`
- Allowed for travellers and visitors, using the same checks as chat messages (sign-in or visitor ID, rate limit, input checks).
- Response: `{ "status": "connecting" | "unavailable", "contact_id": "...", "participant_token": "...", "connection_token": "..." }`.
- Returns `503 service_unavailable` if Connect is down. Chat continues with the AI.

**Contact attributes sent to Connect**

| Attribute | Value | Why |
|---|---|---|
| `travel_agent_chat_id` | The chat's UUID | Links to the Travel Agent's record |
| `handoff_reason` | `traveller_request`, `no_results`, or `ai_unable` | Routing and reporting |
| `city`, `check_in`, `check_out`, `guests` | From the last search, if any | Context for the agent |
| `language` | `en` or `ta` | Routing later |

Not sent: names, emails, the visitor ID, IP addresses, card or passport numbers, or the full message text. The agent reads the transcript inside Connect.

**Database:** one new table, `handoffs`:

| Column | Notes |
|---|---|
| `id` | UUID |
| `chat_id` | Foreign key to `chats` |
| `connect_contact_id` | Connect's contact ID |
| `reason` | As above |
| `status` | `requested`, `connecting`, `unavailable`, `ended` |
| `created_at`, `ended_at` | Timestamps |

No copy of the transcript is kept in the Travel Agent's database for MVP.

## 7. Languages

- **Chat text:** Claude replies in the language the traveller writes in (English or Tamil). This is a prompt instruction, tested in the AI sample set.
- **Agent side:** the developer reads and writes Tamil as needed. Connect's chat supports Unicode.
- **Interface:** English only. Tamil labels are out of scope.
- **Connect voice in Tamil:** Connect's language table lists Tamil for some AI features, but real-time analytics and several voice features are not marked as supported. This is why voice is a later stage and needs its own check before it is built.

## 8. Security, privacy, and retention

- **Least privilege for the Travel Agent API.** A dedicated IAM role or user allows only the Connect actions it needs (for example `connect:StartChatContact` on the instance, and `connectparticipant:CreateParticipantConnection`). Exact action names to be confirmed in the API reference.
- **No AWS keys in code or in GitHub.** Local development uses a profile in the AWS CLI configuration, outside the repository. The Kubernetes deployment uses Pod Identity later.
- **Connect instance settings:** chat transcripts are stored in Connect. Retention is set in the instance and should match the 30-day chat retention in CHAT-13. Decision D3.
- **Privacy notice (ACC-8):** must list Amazon Connect as an outside service, and say that handoff chats are stored by Connect.
- **Logs:** the Travel Agent API still logs no message text (SEC-5). Connect's logs are separate and must be checked for personal data before the test.
- **Agent access:** Connect built-in users with strong passwords and MFA. SAML sign-in is a later improvement.

## 9. Later stages

**Stage 7: Chat handoff (this addendum).** As described above.

**Stage 8: Voice with a US phone number**
- A US DID number, with a contact flow that takes voice input, plays prompts, and transfers to a phone number.
- The hotel front desk for the test is the developer's own mobile number, entered as a phone number destination.
- Lex (speech recognition) and Polly (spoken replies) are added here, English only at first.
- Contact Lens is switched on for transcripts and sentiment.
- Recording is off by default. A short disclosure plays at the start of each call.

**Stage 9: Human-in-the-loop.** When AI actions exist, a proposed action is shown to the agent for approval before anything runs. Not needed while the app is read-only.

**Later enhancement: India phone number.** A separate Connect number for India, once telephony rates and number availability are checked.

## 10. Decisions

| # | Question | Proposed default |
|---|---|---|
| D1 | Which AWS region for Connect? | The region Connect supports closest to the EKS cluster (us-east-2), if available. Otherwise us-east-1. Check in the console first. |
| D2 | Who answers handoffs in the test? | The developer, as the only agent. |
| D3 | How long does Connect keep chat transcripts? | 30 days, to match CHAT-13. |
| D4 | Keep Google Places recommendations in this version? | Yes, for matched searches only, as in revision 2. Decide before stage 7 is built. |
| D5 | Does a visitor get handoff? | Yes, with the same limits as chat. |
| D6 | What does the traveller see when no one is free? | A message saying so, and a note that can be left for later. Email is not sent (out of scope). |
| D7 | Monthly budget for the test | $10 alarm, set before any resources are created. |

## 11. Testing

- **Connect flow:** the test chat in the flow designer, for each branch: open, closed, and no agent.
- **Travel Agent API:** the handoff route with a mocked Connect client in unit tests, plus one manual run against the real instance.
- **Privacy:** a test confirms that no attribute contains a name, email, IP address, or card number.
- **Language:** a Tamil message gets a Tamil reply, and an English message gets an English reply. Five samples each.
- **No results:** a search with no matches offers a handoff and shows no alternative hotels.
- **Failure:** with Connect unreachable, the chat continues with the AI and the traveller sees a clear message.

## 12. Cost

Chat is billed per message sent or received. The estimate for the MVP is about $10 a month for 50 handoff chats of about 20 messages each. Voice is extra (see the pricing summary in the chat). Set a $10 budget alarm before creating anything.

## 13. Approval

Approve this addendum, and decide D1 to D7, before the Connect instance is created. Then follow the manual walkthrough: `doc/2026-12-25-connect-manual-setup.md`.
