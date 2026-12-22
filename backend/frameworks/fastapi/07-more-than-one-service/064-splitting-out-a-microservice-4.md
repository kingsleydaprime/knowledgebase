---
id: b5a5658e-391f-41a4-b455-aae28a39190a
---

# Splitting Out a Microservice 4: A Notification Platform

**A notification platform is one service that every part of a system hands its "tell the customer" work to.**

## Before you start
<!-- bite: 879b7ee2-6a9c-4233-b146-e94a3a833fbb -->

You should have the notifications service from [[backend/frameworks/fastapi/07-more-than-one-service/063-splitting-out-a-microservice-3|Splitting Out a Microservice 3]]: the consumer group on `events:orders`, the handlers for `order.paid` and `order.ready`, `sent_notifications`, and `preferences`.

After this lesson you will be able to:

1. Keep message wording in versioned templates that can change without a deploy.
2. Send through several channels, chosen per customer, behind one interface.
3. Hold messages during quiet hours and cap how many a customer gets.
4. Use providers' delivery receipts to know what arrived, and fall back to another channel when one fails.

## What a notification platform is
<!-- bite: e4c1f535-9d1a-4b14-bb0b-c64f512abb84 -->

The notifications service sends two messages today, and their wording is written in its code. Mama's new helper wants to change words without a deploy, add WhatsApp, stop texting people at midnight, and know whether a text really arrived. So what turns a service that sends two messages into a platform for all of them? **A notification platform owns the wording (templates), the routes (channels like email, SMS and WhatsApp), the manners (quiet hours and limits), and the record of what was sent and whether it arrived.** Nobody else in the system decides how a message is worded or sent; they only say what happened.

This is part 4 of 4 on splitting out a microservice. Parts 1 to 3 cut notifications out of the API and fed it events. This part grows it from two hard-coded messages into the platform that stage 12 of the core's real systems describes.

## Where we stopped
<!-- bite: 8302f054-0596-4ec9-a7bc-c25e9f6908eb -->

Look at the handlers from part 3. Each handler does five jobs at once:

1. Decides whether this event deserves a message.
2. Picks the channel (email for receipts, SMS for "ready").
3. Writes the words, in a template string inside the code.
4. Sends.
5. Records that it sent.

That was fine for two messages. Now the list Mama's helper, Funke, has written:

1. "I want to change the receipt's wording myself, today, without waiting for a developer."
2. "Half our customers read WhatsApp, not SMS."
3. "Nobody should get a 'how was your food?' text at 11 at night."
4. "We'll start sending a lunch special. Not more than once a day, or people block us."
5. "Ada says she never got her 'ready' text. Did it go?"

Each one is a job the handler shouldn't be doing in code. This lesson pulls them apart.

## Think of it like this
<!-- bite: e5883409-8495-4eaf-acf2-db8792403f1b -->

Think of the boy who calls names from part 1, the day he becomes a proper message office.

He keeps a **book of message cards**, written by Funke, with blanks for the name and the order: "Thank you, ____! Your ____ is on its way." He has **three ways** to reach people: a phone for texts, WhatsApp, and email. He knows **manners**: no texts after 9 at night unless the food is actually ready, and no more than one advert a day. And he keeps a **logbook**: what he sent, how, when, and whether the phone company said it arrived.

When a text bounces and the food is waiting, he doesn't shrug. He tries WhatsApp.

**Where the picture stops working.** The boy remembers each customer's face. Our service can't: it only knows ids, and asks the API for contact details each time, as part 3 set up. And the boy is one person; our service is several copies, so the logbook has to stop two copies sending the same card.

## Terms used in this lesson
<!-- bite: 48575024-1887-4959-bb64-03ba960fd2d1 -->

1. **Template**: This is a message's wording with blanks, like `Thank you, {{firstName}}!`. A template has a key (`receipt`), a channel and a version.
2. **Channel**: This is one way of reaching a person: email, SMS or WhatsApp. Each has its own provider and its own limits.
3. **Category**: This is how pushy a message is allowed to be. **Urgent** messages (your food is ready) always go. **Normal** ones (a receipt, a feedback request) wait out quiet hours. **Marketing** ones (a lunch special) also count against a limit.
4. **Quiet hours**: This is the time, 21:00 to 07:00 in Lagos, when only urgent messages are sent. Others are held until 07:00.
5. **Delivery receipt**: This is a provider's message back to us, usually a webhook, saying whether a message reached the phone: delivered, failed, or undelivered.
6. **Fallback**: This is trying the customer's next channel when one fails.

## Step 1: templates as data
<!-- bite: da4b1448-7996-4716-9959-0d4b97904ee8 -->

Templates move out of the code into notifications' own database, `notifications/migrations/003_templates.sql`:

```sql
CREATE TABLE templates (
  key        text    NOT NULL,                    -- 'receipt', 'order-ready', 'lunch-special'
  channel    text    NOT NULL CHECK (channel IN ('email', 'sms', 'whatsapp')),
  version    integer NOT NULL,
  category   text    NOT NULL CHECK (category IN ('urgent', 'normal', 'marketing')),
  subject    text,                                -- email only
  body       text    NOT NULL,
  active     boolean NOT NULL DEFAULT false,
  created_by text    NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (key, channel, version)
);
-- at most one active version per key and channel
CREATE UNIQUE INDEX templates_one_active_idx ON templates (key, channel) WHERE active;
```

A change is a **new version**, never an edit of an old one. Funke writes version 3 of the receipt, tries it, then makes it active; version 2 stays in the table. If version 3 has a mistake, making version 2 active again is one statement. And every sent message records which version it used, so "what exactly did Ada get on Tuesday?" has an answer.

The **category** lives on the template, not in the handler. Whether a message is urgent is a fact about the message, and Funke is the one who knows it.

Filling in the blanks is deliberately small — `re.sub` over `{{name}}` blanks, nothing else:

```python
import re

BLANK = re.compile(r"\{\{\s*([a-zA-Z]+)\s*\}\}")


class TemplateError(Exception):
    pass


def render(text: str, values: dict[str, str]) -> str:
    missing: list[str] = []

    def fill(match: re.Match) -> str:
        name = match.group(1)
        if name not in values:
            missing.append(name)
            return ""
        return values[name]

    out = BLANK.sub(fill, text)
    if missing:
        raise TemplateError(f"missing values: {', '.join(sorted(set(missing)))}")
    return out
```

Three choices worth seeing:

1. **Only blanks, no code.** The template can't call functions, loop or read files. Funke is trusted, but a template language that runs code turns a typo into a security hole. Blanks are enough for messages. (Python's `string.Template` exists, but its `$name` shape and silent-missing behaviour are worse fits than twenty lines we control.)
2. **A missing value is an error, not an empty space.** "Thank you, ! Your  is ready" is worse than a message a minute late. The sender throws, the delivery stays un-sent for a retry, and the log says which blank was missing.
3. **Values are plain text.** For HTML email, the email channel escapes every value before it goes into the HTML, so a dish named `<b>Suya</b>` stays text.

Funke edits templates through a small admin route on notifications' HTTP server, `PUT /admin/templates/{key}/{channel}`, which saves a new inactive version, and `POST /admin/templates/{key}/{channel}/{version}/activate`. Saving also renders the template with sample values, so a template with an unknown blank is refused before it's ever active. For now that route is only reachable on the internal network; [[backend/frameworks/fastapi/07-more-than-one-service/070-api-gateway|the API Gateway lesson]] puts it behind a staff login.

## Step 2: channels behind one interface
<!-- bite: 58f82670-e5a8-44d1-8fec-4dcc92010d76 -->

Every channel does the same thing, so it gets one shape — a Python `Protocol`, the subject's interface habit:

```python
from typing import Protocol


class Channel(Protocol):
    name: str                                # "email" | "sms" | "whatsapp"

    async def send(self, to: str, subject: str | None, body: str, our_id: str) -> str:
        """Send one rendered message; return the provider's message id."""
        ...
```

`email`, `sms` and `whatsapp` channel modules each wrap one provider's API. Give every call a deadline (`httpx` timeouts, Payments and Webhooks 1's habit); Calling Other Services Safely 1 turns that into the full deadline/retry discipline. Each passes **our** delivery id to the provider as its reference where the provider allows one, so a retry after a timeout doesn't send twice. For development, each has a console version that prints instead of sending.

Which channel does a customer get? The `preferences` table from part 3 had two yes/no columns. It becomes an ordered list, `004_channel_order.sql`:

```sql
ALTER TABLE preferences ADD COLUMN channels text[] NOT NULL DEFAULT '{sms,email}';
ALTER TABLE preferences ADD COLUMN marketing boolean NOT NULL DEFAULT false;
UPDATE preferences SET channels = array_remove(array_remove(ARRAY['sms','email'],
         CASE WHEN wants_sms THEN NULL ELSE 'sms' END), CASE WHEN wants_email THEN NULL ELSE 'email' END);
```

Ada's row says `{whatsapp,sms}`: WhatsApp first, SMS if that fails, never email. Marketing is **off** unless a customer turned it on. Nobody gets a lunch special they didn't ask for.

A message goes to the **first** channel in the customer's list that has an active template for that key. The receipt has an email template and a WhatsApp template; if Ada's list is `{whatsapp,sms}`, she gets it on WhatsApp.

## Step 3: one table for every message
<!-- bite: 4c842055-e8d6-45d7-9339-18a8780054c3 -->

`sent_notifications` only said "sent". The platform needs a message's whole life, so it becomes `deliveries`, `005_deliveries.sql`:

```sql
CREATE TABLE deliveries (
  id                  uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  event_id            uuid        NOT NULL,
  template_key        text        NOT NULL,
  template_version    integer     NOT NULL,
  channel             text        NOT NULL,
  customer_id         bigint    NOT NULL,
  category            text        NOT NULL,
  status              text        NOT NULL DEFAULT 'queued'
                      CHECK (status IN ('queued', 'held', 'sending', 'sent', 'delivered', 'failed', 'refused')),
  send_after          timestamptz NOT NULL DEFAULT now(),
  attempts            integer     NOT NULL DEFAULT 0,
  provider_message_id text,
  last_error          text,
  created_at          timestamptz NOT NULL DEFAULT now(),
  updated_at          timestamptz NOT NULL DEFAULT now(),
  UNIQUE (event_id, template_key, channel)
);
CREATE INDEX deliveries_due_idx ON deliveries (send_after) WHERE status IN ('queued', 'held');
CREATE UNIQUE INDEX deliveries_provider_idx ON deliveries (channel, provider_message_id);
```

The unique key does what `(event_id, kind)` did: one event, one message per template and channel, however often the event arrives. Including the channel lets a fallback on a second channel be a row of its own.

Handlers now only **decide and record**. They don't send. `on_order_paid` becomes planning:

```python
await deliveries.plan(
    event_id=event.id, template_key="receipt", customer_id=data.customer_id,
    values={
        "orderId": str(data.order_id), "quantity": str(data.quantity),
        "total": naira(data.total_kobo),
    },
    dish_id=data.dish_id,
)
```

`plan` picks the channel from preferences and templates, works out `send_after` (Step 4), and inserts a row `ON CONFLICT DO NOTHING`. The handler returns, and the event is acked. A separate **sender loop** sends what's due: `SELECT ... WHERE status IN ('queued','held') AND send_after <= now() ORDER BY send_after LIMIT 20 FOR UPDATE SKIP LOCKED`, marks each row `sending`, calls the channel, and marks it `sent` with the provider's id. It's the shape of Payments and Webhooks 3's webhook sender, and two copies of notifications share the work the same way.

The blanks that need contact details (first name, the dish's name) are filled by the sender, not the handler, at the moment of sending. A message held overnight uses the name as it is at 07:00, not as it was at 23:00.

## Step 4: quiet hours
<!-- bite: 4b23c1ca-46f7-4047-8cf5-66d640b068ad -->

Funke's rule, written as code in `notifications/app/rules/quiet_hours.py`, on Background Jobs 3's `zoneinfo` Lagos clock (the injected one, never the container's):

```python
from zoneinfo import ZoneInfo

LAGOS = ZoneInfo("Africa/Lagos")
QUIET_START, QUIET_END = 21, 7


def send_after(category: str, now: datetime) -> datetime:
    local = now.astimezone(LAGOS)
    if category == "urgent":
        return now
    if local.hour >= QUIET_START:
        return (local + timedelta(days=1)).replace(hour=QUIET_END, minute=0, second=0, microsecond=0)
    if local.hour < QUIET_END:
        return local.replace(hour=QUIET_END, minute=0, second=0, microsecond=0)
    return now
```

Worked through for one evening:

1. A "how was your food?" message (normal) planned at **22:30** Lagos is held until **07:00 the next day**.
2. The same message planned at **06:59** waits one minute, until **07:00 the same day**.
3. Planned at **07:00** exactly, it goes **now**: 07:00 is the first minute that isn't quiet.
4. An "order ready" text (urgent) at **23:00** goes **now**. The food is ready; the customer is waiting for it.
5. A lunch special (marketing) at **20:50** goes **now**. Quiet hours start at 21:00.

Held rows have `status = 'held'` and a `send_after` in the future. The sender loop doesn't care why a row is waiting; it just sends rows whose time has come.

## Seeing quiet hours
<!-- bite: 8659896d-f6b2-49ec-b628-2dc90b4eaa5b -->

Five messages, one evening, and when each goes out — plus the marketing cap asserted alongside.

![Quiet hours from 21:00 to 07:00 Lagos: a normal message planned at 22:30 is held until 07:00 the next day; one at 06:59 waits until 07:00 the same day; one at 07:00 goes at once; an urgent ready text at 23:00 goes at once; a marketing message at 20:50 goes at once because quiet hours have not started; marketing is also capped at 1 a day and 3 in any rolling 7 days](../../../images/fa-quiet-hours.svg)

## Step 5: limits per customer
<!-- bite: e9fc3b75-5b1d-4bb0-a9d5-fa0aa47bf5ce -->

Marketing gets two more rules: **at most 1 a Lagos day, and at most 3 in any 7 days.** And only to customers who turned marketing on.

The check reads the customer's own history from `deliveries`, inside `plan`:

```sql
SELECT count(*) FILTER (WHERE created_at >= $2::timestamptz)            AS today,
       count(*) FILTER (WHERE created_at >= now() - interval '7 days')   AS week
  FROM deliveries
 WHERE customer_id = $1 AND category = 'marketing' AND status <> 'refused'
```

`$2` is the start of today in Lagos, from the same helper. If `today >= 1` or `week >= 3`, the row is still inserted, with `status = 'refused'` and `last_error = 'marketing-limit'`. Recording the refusal matters: when Funke asks "why didn't Bayo get Friday's special?", the answer is in the table.

Worked through for Bayo, who has marketing on:

1. Specials go out on **Monday 7 December**, **Wednesday 9** and **Thursday 10**. Each is the first that day, and the week's count is under 3. All sent.
2. **Friday 11**: the last 7 days hold Monday, Wednesday and Thursday. That's 3, so Friday's is refused.
3. **Tuesday 15**: the last 7 days now start on Tuesday 8. Monday 7 has dropped out, leaving Wednesday and Thursday: 2. Tuesday's is sent.

Two copies of notifications could check Bayo's count at the same moment and both send. For a limit on adverts, one extra message in a rare race is acceptable, and the honest choice is to say so here rather than lock every marketing send. (If it mattered more, you'd lock the customer's `preferences` row with `FOR UPDATE` while counting, as Transactions and Isolation 1 taught.)

## Step 6: did it arrive?
<!-- bite: 3c561c61-0bcf-42de-93f0-dcf6554bc883 -->

"Sent" means the provider accepted the message. It doesn't mean Ada's phone got it. Phones are off, numbers are wrong, WhatsApp isn't installed. Providers find out later, and tell you with a **delivery receipt**: a webhook to a URL you give them, saying `delivered` or `failed` for their message id.

`POST /providers/{channel}/receipts` on notifications' HTTP server:

1. **Checks the provider's signature**, exactly as Payments and Webhooks 2 checked Paystack's: raw body via `await request.body()`, HMAC, constant-time compare. Without it, anyone could mark messages delivered.
2. **Finds the row** by `(channel, provider_message_id)`, which is why that index is unique.
3. **Moves it forward only**: `sent → delivered` or `sent → failed`. A receipt that arrives twice, or a late `failed` after `delivered`, changes nothing. Statuses only move forward, like the payment states in Payments and Webhooks 2.
4. **Answers 200 quickly**, and does any further work after.

Receipts for a message we've never heard of get a 200 and a log line, like Paystack's events we don't use. A 404 would only make the provider retry.

## Step 6 (continued): falling back
<!-- bite: a1e785be-80ab-49dc-8192-c450a2e63a36 -->

When an **urgent** message fails, the customer still needs it. The receipt handler plans the same message on the customer's **next** channel:

```python
if row["category"] == "urgent" and new_status == "failed":
    nxt = next_channel(prefs_channels, row["channel"])        # after whatsapp comes sms
    if nxt:
        await deliveries.plan_from(row, channel=nxt, reason=f"fallback from {row['channel']}")
```

Because the unique key includes the channel, the fallback is a new row, and a second `failed` receipt for the WhatsApp message can't plan a second SMS. Normal and marketing messages don't fall back: a receipt that only reached Ada's email is fine, and an advert that didn't arrive is no loss.

What if a provider never sends a receipt? Some don't, for some countries. A row left in `sent` for over 30 minutes is treated as "probably arrived" for normal messages, and for urgent ones the sweep plans the fallback. That timeout is a guess written down in one place; change it when the providers' real behaviour is known.

## Step 7: what Funke can now do
<!-- bite: a15f6d42-b9e5-4524-9d0c-f80ca47d141d -->

Without a deploy: reword any message (new template version, activate), add a channel (new provider module behind the `Channel` protocol), change quiet hours or the marketing limits (two constants and a SQL window), and answer "did Ada get it?" from `deliveries` — which template version, which channel, delivered or failed, and what fell back to what. The API team is untouched by all of it; the split in part 1 is what bought this.

## The Python in this lesson
<!-- bite: 142a3509-1383-4122-9c28-2d63acbc82d8 -->

1. **`re.sub` with a function**: The replacement callable receives each match and returns the filled blank; collecting `missing` inside it turns "unknown blank" into a loud `TemplateError` instead of a silent empty string.
2. **`class Channel(Protocol)`**: Structural typing — any class with `name` and an async `send` *is* a channel, no inheritance ceremony. The sender loop depends on the protocol, each provider module satisfies it.
3. **`count(*) FILTER (WHERE ...)`**: Conditional aggregation in one pass — today's count and this week's count from a single scan of the customer's rows.
4. **`ON CONFLICT ... DO NOTHING` on `(event_id, template_key, channel)`**: `plan` is safe to call on every redelivery; the unique key is the dedupe, the channel in it is what lets a fallback be its own row.
5. **`FOR UPDATE SKIP LOCKED` in the sender loop**: Two notifications copies divide due deliveries instead of racing the same rows — the webhook sender's claim, reused.

## Your project so far
<!-- bite: ff63cb51-d0e9-4a4e-b7e6-2cfbdcb05353 -->

```text
mama-put/
└── notifications/
    ├── migrations/
    │   ├── 001_sent_notifications.sql · 002_preferences.sql
    │   ├── 003_templates.sql          ← NEW: versioned templates, one active per key+channel
    │   ├── 004_channel_order.sql      ← NEW: ordered channels + marketing opt-in
    │   └── 005_deliveries.sql         ← NEW: the whole life of a message
    └── app/
        ├── templates.py              ← NEW: render() — blanks only, missing is an error
        ├── channels/                 ← NEW: Channel protocol; email/sms/whatsapp (+ console)
        ├── deliveries.py             ← NEW: plan() (quiet hours + marketing cap), sender loop
        ├── rules/quiet_hours.py      ← NEW: send_after() on Lagos zoneinfo
        └── routes.py                 ← NEW: template admin, provider receipts (signed raw body)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 8744e919-1a6c-4e2b-b317-74cb84a65f6b -->

1. **Wording in code.** Every reword becomes a deploy of the wrong service. Templates are data, versioned, activatable.
2. **A template language that runs code.** Blanks only. A typo should be an error at save time, not a security hole at send time.
3. **Sending at plan time instead of due time.** Held messages need fresh contact details at send time, and a loop that sends what's due.
4. **Marketing without a recorded refusal.** If the limit silently drops the row, "why didn't Bayo get it?" has no answer. Refused rows are data too.
5. **Unsigned delivery receipts.** Anyone could mark messages delivered. Raw-body HMAC, forward-only transitions, fast 200.

## Check your understanding
<!-- bite: c52232f0-e5b7-4061-994a-81c94b41b1e9 -->

Try each one before you open the answer.

1. <!-- q: exact id="d6bdc907" answer="7" accept="07:00" -->
   A normal message is planned at 22:30 Lagos. At what Lagos hour next morning is it first sent? (Answer with the hour number.)

   <details><summary>Answer</summary>

   07:00 next day. Planned at 22:30 (≥21:00), `send_after` holds it to 07:00 tomorrow; planned at 06:59 it would wait one minute to 07:00 today; urgent always goes now.

   </details>

2. <!-- q: mcq id="f607585e" -->
   Bayo (marketing on) got specials Mon 7, Wed 9, Thu 10. Friday 11's special: what happens, and where is that recorded?

   - [x] Planned as a `refused` row with `last_error='marketing-limit'` — the last 7 days already hold 3
   - [ ] Sent anyway; the cap is per calendar week
   - [ ] Silently dropped, nothing recorded
   - [ ] Held until Monday

   <details><summary>Answer</summary>

   Refused and recorded. The rolling 7-day window (not calendar week) holds Mon/Wed/Thu = 3, so Friday is planned with status `refused` — which is how Funke can answer "why didn't Bayo get it?".

   </details>

3. <!-- q: open id="c50e55f6" -->
   Ada's urgent "ready" text fails delivery on WhatsApp. Walk what happens next, and why no second SMS can be planned by a duplicate receipt.

   <details><summary>Answer</summary>

   The receipt moves the WhatsApp row to `failed`; because the category is urgent, the handler plans the same message on Ada's next channel (SMS). The unique key `(event_id, template_key, channel)` makes the fallback its own row, and a repeat `failed` receipt finds no forward transition left to re-plan from.

   </details>

4. <!-- q: exact id="6e13e8bc" answer="3" accept="three" -->
   A template is rendered with a blank `{{dishName}}` but the values passed have no `dishName`. How many times does `render` raise before returning anything? (Answer with the count of errors raised per call.)

   <details><summary>Answer</summary>

   1: `render` collects every missing blank during the substitution, then raises a single `TemplateError` naming them all — never a half-filled message.

   </details>

5. <!-- q: open id="23c0867e" -->
   Why are contact details filled in by the sender loop at send time, not by the handler at plan time?

   <details><summary>Answer</summary>

   A held message goes out hours later, at 07:00. The sender reads fresh details then — current phone, current first name ("as it is at 07:00, not as it was at 23:00"). The handler only decides and records; the sender loop owns the moment of sending.

   </details>

## Practice
<!-- bite: ec0def1b-74dd-4cab-83dc-b8d558228475 -->

1. Add migrations 003–005, `render`, the three channels (console versions fine), `plan`, the sender loop, quiet hours and the marketing cap.
2. Add the template admin routes with the sample-render guard, and the signed receipts route.

**Done when** Funke can activate a reworded receipt with no deploy and Tuesday's message shows its template version; a normal message planned at 22:30 waits until 07:00 while an urgent one goes at 23:00; Bayo's Friday special is a recorded `refused` row; and a failed urgent WhatsApp delivery falls back to exactly one SMS row.

## Before moving on
<!-- bite: 15697b12-ac85-410e-bffb-79c30e0ac585 -->

Notifications is now a platform: wording as versioned data, channels behind one interface, manners in code, and a logbook that can answer "did it arrive?" — all without the API team being involved.

But look at the machinery underneath: a hand-rolled consumer group with hand-counted retries, hand-made dead letters, and a sender loop claiming rows by hand. It works here because we built it piece by piece. What does a tool built for messages give instead — and would Mama Put ever run one?

**Next:** [[backend/frameworks/fastapi/07-more-than-one-service/065-message-brokers-1|Message Brokers 1: RabbitMQ, Retries and Dead Letters]]. One interface for the bus, publisher confirms, retries that wait, and dead letters.

## Related
<!-- bite: 74cfef77-70a5-4601-8542-f2bff7aebdda -->

- [[backend/frameworks/fastapi/07-more-than-one-service/063-splitting-out-a-microservice-3|Previous: Splitting Out a Microservice 3]]
- [[backend/frameworks/fastapi/05-what-real-products-need/040-background-jobs-2|Background Jobs 2]] — the sweeper whose logic this message lifecycle absorbs
- [[backend/frameworks/fastapi/05-what-real-products-need/048-real-time-1|Real-time Updates 1]] — raw-body HMAC, reused for provider receipts

## About this lesson
<!-- bite: 1cf5eb88-9b82-412c-af62-1d58de86c613 -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out a Microservice 4]] in FastAPI/asyncpg idiom, and not run. Adaptations pinned: templates are data with versioned activation (one active per key+channel partial index) rendered by a blanks-only `re.sub` filler that errors on missing values; channels sit behind a Python `Protocol` with deadline-bound `httpx` provider calls; handlers now only *plan* rows into a `deliveries` lifecycle table (unique on event+template+channel, forward-only statuses) sent by a `FOR UPDATE SKIP LOCKED` sender loop; quiet hours and the marketing cap (1/day, 3 per rolling 7 days, refusals recorded) run on Background Jobs 3's Lagos `zoneinfo` clock; provider receipts are raw-body HMAC-verified (`await request.body()`, Payments and Webhooks 2's mechanism) with urgent-only channel fallback. Notifications' own migrations 003–005 continue its private sequence. Live-check risks: `re.sub` callable semantics under concurrent renders (per-call state only), `FILTER` aggregate syntax, partial-index inference for the deliveries upserts, and sender-loop claim behaviour under two copies.
- **Level:** Intermediate → Advanced. Lesson 64, part 4 of 4 on splitting out a microservice, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers versioned templates as data, channels behind a Protocol interface, a deliveries lifecycle table with a claiming sender loop, Lagos quiet hours, per-customer marketing limits with recorded refusals, signed delivery receipts, and urgent-channel fallback.
