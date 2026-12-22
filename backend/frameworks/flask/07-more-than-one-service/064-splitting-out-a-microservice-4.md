---
id: 3729cef6-4a19-4091-a749-cd18e757dc97
---

# Splitting Out a Microservice 4: A Notification Platform

**A notification platform is one service that every part of a system hands its "tell the customer" work to.**

## Before you start
<!-- bite: 2bc895f1-e973-4f95-979f-a74f78a299df -->

You should have the notifications service from [[backend/frameworks/flask/07-more-than-one-service/063-splitting-out-a-microservice-3|Splitting Out a Microservice 3: Consumers and the Notifications Service]]: the consumer group on `events:orders`, the handlers for `order.paid` and `order.ready`, `sent_notifications`, and `preferences`.

After this lesson you will be able to:

1. Keep message wording in versioned templates that can change without a deploy.
2. Send through several channels, chosen per customer, behind one interface.
3. Hold messages during quiet hours and cap how many a customer gets.
4. Use providers' delivery receipts to know what arrived, and fall back to another channel when one fails.

## What a notification platform is
<!-- bite: bde60acd-6f86-43d2-b747-7ba2f745a16c -->

The notifications service sends two messages today, and their wording is written in its code. Mama's new helper wants to change words without a deploy, add WhatsApp, stop texting people at midnight, and know whether a text really arrived. So what turns a service that sends two messages into a platform for all of them? **A notification platform owns the wording (templates), the routes (channels like email, SMS and WhatsApp), the manners (quiet hours and limits), and the record of what was sent and whether it arrived.** Nobody else in the system decides how a message is worded or sent; they only say what happened.

This is part 4 of 4 on splitting out a microservice. Parts 1 to 3 cut notifications out of the API and fed it events. This part grows it from two hard-coded messages into the platform that stage 12 of the core's real systems describes.

## Where we stopped
<!-- bite: 740547fa-3f12-466f-9ad4-ae74605c294f -->

Look at `handlers.py` from part 3. Each handler does five jobs at once:

1. Decides whether this event deserves a message.
2. Picks the channel (email for receipts, SMS for "ready").
3. Writes the words, in a string inside the code.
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
<!-- bite: 7b82bc76-a381-4a84-a3dd-40c0ac5d75a2 -->

Think of the boy who calls names from part 1, the day he becomes a proper message office.

He keeps a **book of message cards**, written by Funke, with blanks for the name and the order: "Thank you, ____! Your ____ is ready." He has **three ways** to reach people: a phone for texts, WhatsApp, and email. He knows **manners**: no texts after 9 at night unless the food is actually ready, and no more than one advert a day. And he keeps a **logbook**: what he sent, how, when, and whether the phone company said it arrived.

When a text bounces and the food is waiting, he doesn't shrug. He tries WhatsApp.

**Where the picture stops working.** The boy remembers each customer's face. Our service can't: it only knows ids, and asks the API for contact details each time, as part 3 set up. And the boy is one person; our service is several copies, so the logbook has to stop two copies sending the same card.

## Terms used in this lesson
<!-- bite: 39cb8784-7c0e-4b08-a98e-4d20f19f420a -->

1. **Template**: This is a message's wording with blanks, like `Thank you, {{first_name}}!`. A template has a key (`receipt`), a channel and a version.
2. **Channel**: This is one way of reaching a person: email, SMS or WhatsApp. Each has its own provider and its own limits.
3. **Category**: This is how pushy a message is allowed to be. **Urgent** messages (your food is ready) always go. **Normal** ones (a receipt, a feedback request) wait out quiet hours. **Marketing** ones (a lunch special) also count against a limit.
4. **Quiet hours**: This is the time, 21:00 to 07:00 in Lagos, when only urgent messages are sent. Others are held until 07:00.
5. **Delivery receipt**: This is a provider's message back to us, usually a webhook, saying whether a message reached the phone: delivered, failed, or undelivered.
6. **Fallback**: This is trying the customer's next channel when one fails.

## Step 1: templates as data
<!-- bite: 2936995f-22d0-442c-9542-11b96bc9ec2d -->

Templates move out of the code into notifications' own database. This subject's notifications migrations run their own sequence (part 1 created `001`), so this lesson adds `notifications/migrations/002_templates.sql`:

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

## Step 1 (continued): filling in the blanks
<!-- bite: 24563475-0c45-40e1-a8a1-2abf95fdcbd5 -->

`notifications/templates_render.py`:

```python
import re

BLANK = re.compile(r"\{\{\s*([a-zA-Z_]+)\s*\}\}")


class TemplateError(ValueError):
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

1. **Only blanks, no code.** The template can't call functions, loop or read files. Funke is trusted, but a template language that runs code turns a typo into a security hole. Blanks are enough for messages. (This is also why this subject does not reach for Jinja here: a full template engine is a programming language, and we only want substitution.)
2. **A missing value is an error, not an empty space.** "Thank you, ! Your  is ready" is worse than a message a minute late. The sender raises, the delivery stays queued for a fix, and the log says which blank was missing.
3. **Values are plain text.** For HTML email, the email channel escapes every value before it goes into the HTML, so a dish named `<b>Suya</b>` stays text.

Funke edits templates through small admin routes on notifications' HTTP server, `PUT /admin/templates/<key>/<channel>`, which saves a new inactive version, and `POST /admin/templates/<key>/<channel>/<version>/activate`. Saving also renders the template with sample values, so a template with an unknown blank is refused before it's ever active. For now those routes are only reachable on the internal network; [[backend/frameworks/flask/07-more-than-one-service/070-api-gateway|the API Gateway lesson]] puts them behind a staff login.

## Step 2: channels behind one interface
<!-- bite: e2145af7-fa38-4ff6-9ccc-34ebcc3170ef -->

Every channel does the same thing, so it gets one shape — a `typing.Protocol`, this subject's interface spelling from Wiring Dependencies:

```python
# notifications/channels.py
from typing import Protocol


class RenderedMessage:
    def __init__(self, subject: str | None, body: str):
        self.subject, self.body = subject, body


class Channel(Protocol):
    name: str  # "email" | "sms" | "whatsapp"

    def send(self, to: str, message: RenderedMessage, our_id: str) -> str:
        """Send and return the provider's message id (receipts find the row by it)."""
        ...
```

`email.py`, `sms.py` and `whatsapp.py` each wrap one provider's API over a sync `httpx.Client` — built in the factory and injected, never module-global, the Payments and Webhooks 1 rule. This subject's timeouts are written with all four parts named, because `httpx.Timeout` refuses a connect/read-only spelling: `httpx.Timeout(connect=1.0, read=5.0, write=5.0, pool=1.0)` (verified in scratch: the two-part form raises `ValueError`). Calling Other Services Safely 1 turns that into proper deadlines and retries. Each channel passes **our** delivery id to the provider as its reference where the provider allows one, so a retry after a timeout doesn't send twice. For development, each has a console version that prints instead of sending.

Which channel does a customer get? The `preferences` table from part 1 had two yes/no columns. It becomes an ordered list, `003_channel_order.sql`:

```sql
ALTER TABLE preferences ADD COLUMN channels text[] NOT NULL DEFAULT '{sms,email}';
ALTER TABLE preferences ADD COLUMN marketing boolean NOT NULL DEFAULT false;
UPDATE preferences SET channels = array_remove(array_remove(ARRAY['sms','email'],
         CASE WHEN wants_sms THEN NULL ELSE 'sms' END), CASE WHEN wants_email THEN NULL ELSE 'email' END);
```

Ada's row says `{whatsapp,sms}`: WhatsApp first, SMS if that fails, never email. Marketing is **off** unless a customer turned it on. Nobody gets a lunch special they didn't ask for.

A message goes to the **first** channel in the customer's list that has an active template for that key. The receipt has an email template and a WhatsApp template; if Ada's list is `{whatsapp,sms}`, she gets it on WhatsApp.

## Step 3: one table for every message
<!-- bite: 2bc68223-769f-44a3-af82-4604f35f9520 -->

`sent_notifications` only said "sent". The platform needs a message's whole life, so it becomes `deliveries`, `004_deliveries.sql`:

```sql
CREATE TABLE deliveries (
  id                  uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  event_id            uuid        NOT NULL,
  template_key        text        NOT NULL,
  template_version    integer     NOT NULL,
  channel             text        NOT NULL,
  customer_id         text        NOT NULL,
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
def on_order_paid(envelope):
    data = EVENT_TYPES["order.paid"][1].model_validate(envelope["data"])
    deps.deliveries.plan(
        event_id=envelope["id"], template_key="receipt",
        customer_id=str(data.customer_id),
        fixed_values={"order_id": str(data.order_id),
                      "quantity": str(data.quantity),
                      "total": f"{data.total_kobo / 100:,.0f}"},
        dish_id=data.dish_id)
```

`plan` picks the channel from preferences and templates, works out `send_after` (Step 4), and inserts a row with `ON CONFLICT DO NOTHING`. The handler returns, and the event is acked. A separate **sender loop** — a thread in the notifications factory beside the consumer thread — sends what's due: `SELECT ... WHERE status IN ('queued','held') AND send_after <= now() ORDER BY send_after LIMIT 20 FOR UPDATE SKIP LOCKED`, marks each row `sending`, calls the channel, and marks it `sent` with the provider's id. It's the shape of Payments and Webhooks 3's webhook sender, and two copies of notifications share the work the same way.

The blanks that need contact details (first name, the dish's name) are filled by the sender, not the handler, at the moment of sending. A message held overnight uses the name as it is at 07:00, not as it was at 23:00.

## Step 4: quiet hours
<!-- bite: 68358621-8455-4a4a-bc04-4ba8b9c34e76 -->

Funke's rule, written as code in `notifications/rules.py`:

```python
from datetime import datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

LAGOS = ZoneInfo("Africa/Lagos")
QUIET_START, QUIET_END = 21, 7          # Lagos hours


def send_after(category: str, now: datetime) -> datetime:
    """When may a message of this category go out, if planned at aware-UTC `now`?"""
    if category == "urgent":
        return now
    lagos_now = now.astimezone(LAGOS)
    if lagos_now.hour >= QUIET_START:
        day = lagos_now.date() + timedelta(days=1)
    elif lagos_now.hour < QUIET_END:
        day = lagos_now.date()
    else:
        return now
    quiet_end = datetime.combine(day, time(hour=QUIET_END), tzinfo=LAGOS)
    return quiet_end.astimezone(timezone.utc)
```

`ZoneInfo("Africa/Lagos")` is asked by name, never the server's clock, for the same reason Background Jobs 3's scheduler did: the container runs on UTC. Lagos is UTC+1 all year, but the code asks for the zone by name.

Worked through for one evening:

1. A "how was your food?" message (normal) planned at **22:30** Lagos is held until **07:00 the next day**.
2. The same message planned at **06:59** waits one minute, until **07:00 the same day**.
3. Planned at **07:00** exactly, it goes **now**: 07:00 is the first minute that isn't quiet.
4. An "order ready" text (urgent) at **23:00** goes **now**. The food is ready; the customer is waiting for it.
5. A lunch special (marketing) at **20:50** goes **now**. Quiet hours start at 21:00.

Held rows have `status = 'held'` and a `send_after` in the future. The sender loop doesn't care why a row is waiting; it just sends rows whose time has come.

## Seeing quiet hours
<!-- bite: d65e65b4-df88-48ef-83af-32c3bdc7b250 -->

Five messages, one evening, and when each goes out.

![Quiet hours from 21:00 to 07:00 Lagos: a normal message planned at 22:30 is held until 07:00 the next day; one at 06:59 waits one minute until 07:00 the same day; one at 07:00 goes at once; an urgent ready text at 23:00 goes at once; a marketing message at 20:50 goes at once because quiet hours have not started.](../../../images/fl10-quiet-hours.svg)

## Step 5: limits per customer
<!-- bite: afd51fd0-cc59-4d38-99ab-ffa46c780f9b -->

Marketing gets two more rules: **at most 1 a Lagos day, and at most 3 in any 7 days.** And only to customers who turned marketing on.

The check reads the customer's own history from `deliveries`, inside `plan`:

```sql
SELECT count(*) FILTER (WHERE created_at >= %s)            AS today,
       count(*) FILTER (WHERE created_at >= now() - interval '7 days')   AS week
  FROM deliveries
 WHERE customer_id = %s AND category = 'marketing' AND status <> 'refused'
```

The first parameter is the start of today in Lagos, from the same helper. If `today >= 1` or `week >= 3`, the row is still inserted, with `status = 'refused'` and `last_error = 'marketing-limit'`. Recording the refusal matters: when Funke asks "why didn't Bayo get Friday's special?", the answer is in the table.

Worked through for Bayo, who has marketing on:

1. Specials go out on **Monday 7 December**, **Wednesday 9** and **Thursday 10**. Each is the first that day, and the week's count is under 3. All sent.
2. **Friday 11**: the last 7 days hold Monday, Wednesday and Thursday. That's 3, so Friday's is refused.
3. **Tuesday 15**: the last 7 days now start on Tuesday 8. Monday 7 has dropped out, leaving Wednesday and Thursday: 2. Tuesday's is sent.

Two copies of notifications could check Bayo's count at the same moment and both send. For a limit on adverts, one extra message in a rare race is acceptable, and the honest choice is to say so here rather than lock every marketing send. (If it mattered more, you'd lock the customer's `preferences` row with `FOR UPDATE` while counting, as Transactions and Isolation 1 taught.)

## Seeing the marketing limit
<!-- bite: 51133e25-994b-447f-9f25-3d6272eba4d5 -->

Bayo's week, with a rolling window.

![Marketing limit of 1 a day and 3 in any 7 days: specials on Monday 7, Wednesday 9 and Thursday 10 December are sent; Friday 11 is refused because the last 7 days already hold 3; on Tuesday 15 December the window starts on Tuesday 8, so only 2 are inside it and the special is sent.](../../../images/fl10-marketing-limit.svg)

## Step 6: did it arrive?
<!-- bite: 90d419c1-9cf7-4eaa-b88d-9d31c34fc3a3 -->

"Sent" means the provider accepted the message. It doesn't mean Ada's phone got it. Phones are off, numbers are wrong, WhatsApp isn't installed. Providers find out later, and tell you with a **delivery receipt**: a webhook to a URL you give them, saying `delivered` or `failed` for their message id.

`POST /providers/<channel>/receipts` on notifications' HTTP server, in the Flask shape this subject already knows from Payments and Webhooks 2 — raw body first, signature before parsing:

```python
@app.post("/providers/<channel>/receipts")
def provider_receipt(channel):
    raw = request.get_data()                       # exact bytes, Werkzeug caches them
    if not valid_signature(channel, raw, request.headers.get("X-Signature", "")):
        return problem(401, "bad-receipt-signature")
    body = json.loads(raw)                         # only now is it JSON
    ...
```

1. **Checks the provider's signature**, exactly as Payments and Webhooks 2 checked Paystack's: raw body, HMAC, constant-time compare. Without it, anyone could mark messages delivered.
2. **Finds the row** by `(channel, provider_message_id)`, which is why that index is unique.
3. **Moves it forward only**: `sent → delivered` or `sent → failed`, with the `UPDATE ... WHERE status = 'sent'`. A receipt that arrives twice, or a late `failed` after `delivered`, changes nothing. Statuses only move forward, like the payment states in Payments and Webhooks 2.
4. **Answers 200 quickly**, and does any further work after.

Receipts for a message we've never heard of get a 200 and a log line, like Paystack's events we don't use. A 404 would only make the provider retry.

## Step 6 (continued): falling back
<!-- bite: 2b7b6ebb-4220-4b7e-80bd-f13cf68ba42a -->

When an **urgent** message fails, the customer still needs it. The receipt handler plans the same message on the customer's **next** channel:

```python
if row["category"] == "urgent" and new_status == "failed":
    nxt = next_channel(prefs["channels"], row["channel"])   # after whatsapp comes sms
    if nxt:
        deliveries.plan_from_row(row, channel=nxt)
```

Because the unique key includes the channel, the fallback is a new row, and a second `failed` receipt for the WhatsApp message can't plan a second SMS. Normal and marketing messages don't fall back: a receipt that only reached Ada's email is fine, and an advert that didn't arrive is no loss.

What if a provider never sends a receipt? Some don't, for some countries. A row left in `sent` for over 30 minutes is treated as "probably arrived" for normal messages, and for urgent ones the sweep plans the fallback. That timeout is a guess written down in one place; change it when the providers' real behaviour is known.

## Seeing a fallback
<!-- bite: 6317c478-958b-474b-853e-d1d27c35f208 -->

Ada's "order ready" message, when WhatsApp can't reach her.

![Ada's urgent order-ready message with channels WhatsApp then SMS: it is sent on WhatsApp first; the provider's signed receipt says failed; a new delivery row is planned on SMS with the same event id and template; the SMS receipt says delivered; a second failed receipt for the WhatsApp message changes nothing because the SMS row already exists under the unique key.](../../../images/fl10-channel-fallback.svg)

## Step 7: what Funke can now do
<!-- bite: 6e51eea6-b9c2-4957-9e2b-2d9669922587 -->

Count her list against the platform:

1. **Change wording**: a new template version, activated, with no deploy of anything.
2. **WhatsApp**: a third channel behind the same interface, chosen by each customer.
3. **No midnight texts**: quiet hours on every message that isn't urgent.
4. **Lunch specials, politely**: marketing only to those who asked, at most once a day and three times a week.
5. **"Did it go?"**: `GET /admin/deliveries?customer_id=...` shows every message, its template version, channel, status and the provider's last word.

And the API didn't change at all, except one deliberate addition: the lunch special is a new event, `promotion.published` (added to `contracts/events.py` as `PromotionPublishedV1`), which the API's admin route `POST /admin/promotions` writes to the outbox in its transaction when Mama posts a special. Notifications turns it into one planned message per customer whose `preferences` row has marketing on, and the limits do the rest. That route is mounted once and documented like the other admin routes, so the contract pin moves **56 → 57** in this lesson (one new operation; notifications' own routes live on the second app and its separate spec, and never counted toward the API's pin).

## The Python in this lesson
<!-- bite: e181b33f-dee9-41bd-ab01-b6197524d26e -->

1. **`BLANK.sub(fill, text)` where `fill` is a function**: `re.sub` calls the function once per match with the match object, and uses its return value as the replacement. Collecting missing names inside `fill` is how a pure substitution reports *every* missing blank, not just the first.
2. **`class Channel(Protocol)`**: a structural interface — any object with a `name` and a compatible `send` *is* a channel, with no inheritance. The sender loop treats the three providers, and the console fakes, alike.
3. **`datetime.combine(day, time(hour=7), tzinfo=LAGOS)`**: building "07:00 Lagos on that date" as a zone-aware instant, then converting to UTC for storage. The zone is named once, at the top of the module.
4. **`request.get_data()` before `json.loads`**: Flask's cached raw body — the exact bytes the HMAC was computed over, read before any parsing exists. The Payments and Webhooks 2 rule, at view level.

## Your project so far
<!-- bite: 3af448cc-d195-43c8-beb3-e234eec00c5f -->

```text
mama-put/
├── contracts/events.py                   ← PromotionPublishedV1 added
├── app/admin/promotions.py               ← NEW: POST /admin/promotions writes promotion.published (pin 56 -> 57)
└── notifications/
    ├── migrations/
    │   ├── 002_templates.sql             ← NEW: versioned templates, one active per key and channel
    │   ├── 003_channel_order.sql         ← NEW: preferences.channels, preferences.marketing
    │   └── 004_deliveries.sql            ← NEW: every message's life; supersedes sent_notifications
    ├── handlers.py                       ← decide and plan only
    ├── deliveries.py                     ← NEW: plan (channel, send_after, limits), the sender loop thread
    ├── templates_render.py               ← NEW: blanks only; a missing value is an error
    ├── channels.py                       ← NEW: Channel protocol + email/sms/whatsapp (+ console versions)
    ├── rules.py                          ← NEW: quiet hours (zoneinfo), marketing window start
    ├── receipts_routes.py                ← NEW: signed delivery receipts; fallback for urgent messages
    └── admin_routes.py                   ← NEW: templates and deliveries (internal network only, for now)
```

Only the new and changed files are shown. `sent_notifications` is copied into `deliveries` by `004` and dropped in a later migration, once nothing reads it (the expand-and-contract habit CI and Deployment 3 names).

## Common mistakes
<!-- bite: 8e1ec2ea-423c-4f3a-978c-9f348d96c78f -->

1. **Wording in code.** Every change becomes a deploy, and the person who owns the words can't touch them.
2. **Editing a template in place.** You lose what was sent before and the easy way back. Add a version.
3. **Quiet hours from the server's clock.** In a UTC container, "21:00" starts at 22:00 in Lagos.
4. **Treating "sent" as "delivered".** Only the provider's receipt says it arrived.
5. **Falling back on every failure.** A receipt or an advert that fails once doesn't need three channels. Save fallbacks for urgent messages.
6. **Not recording refusals.** "Why didn't Bayo get it?" then has no answer.

## Limits and tradeoffs
<!-- bite: c1d69d2d-d640-456e-8733-d5c96843aaac -->

1. **The marketing race is accepted, on purpose.** Two copies can both pass the count in the same instant and send a second advert. The alternative — locking the preferences row on every plan — costs more than one rare extra advert. It is stated here, not hidden.
2. **A missing receipt is a guess.** The 30-minute `sent` sweep treats silence as "probably arrived" (normal) or plans the urgent fallback. Either can be wrong for a provider that simply never sends receipts; the timeout lives in one place to change when that is known.
3. **Quiet hours pause normal messages overnight.** A receipt planned at 23:00 arrives at 07:00. That is Funke's rule working as intended — but it means `deliveries` must be watched for rows stuck in `held` past their `send_after`, which is a sender-loop outage, not manners.

## Check your understanding
<!-- bite: 6f96dd89-196e-40b5-bbd1-7c9c0a427511 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c51ce6e9" -->
   Quiet hours are 21:00 to 07:00 Lagos. A normal-category "how was your food?" message is planned at 23:15 Lagos on Tuesday. When does it go out?

   - [x] 07:00 on Wednesday
   - [ ] 23:15 on Tuesday
   - [ ] 07:00 on Tuesday
   - [ ] 21:00 on Wednesday

   <details><summary>Answer</summary>

   07:00 on Wednesday. 23:15 is after 21:00, so a normal message is held until the end of quiet hours, which is 07:00 the next day. Only urgent messages go during quiet hours.

   </details>

2. <!-- q: mcq id="649eba44" -->
   The same rule, but the message is an urgent "your order is ready" text planned at 23:15. When does it go out?

   - [x] At once, 23:15
   - [ ] 07:00 the next day
   - [ ] 21:00 the next day
   - [ ] It is refused

   <details><summary>Answer</summary>

   At once. Urgent messages ignore quiet hours: the food is ready and the customer is waiting for it.

   </details>

3. <!-- q: mcq id="6745f835" -->
   The marketing limit is 1 per Lagos day and 3 in any 7 days. Kemi, who has marketing on, was sent specials on Thursday 3, Saturday 5 and Sunday 6 December. Which of these is sent?

   - [x] A special on Friday 11 December
   - [ ] A second special on Sunday 6 December
   - [ ] A special on Monday 7 December
   - [ ] A special on Tuesday 8 December

   <details><summary>Answer</summary>

   Friday 11. The 7 days before it start on Friday 4, so only Saturday 5 and Sunday 6 are inside: 2, and none that day. A second on Sunday 6 breaks the 1-a-day rule. Monday 7 and Tuesday 8 each have all three of 3, 5 and 6 inside the last 7 days.

   </details>

4. <!-- q: open id="8fa3ff8e" -->
   Why does `deliveries` have a unique key on `(event_id, template_key, channel)` and not just `(event_id, template_key)`?

   <details><summary>Answer</summary>

   So that a fallback on a second channel can be a row of its own, while each channel still gets at most one message per event. With only `(event_id, template_key)`, the SMS fallback for a failed WhatsApp message would clash with the WhatsApp row. With the channel included, a repeated event, or a second `failed` receipt, still can't create a second message on the same channel.

   </details>

5. <!-- q: open id="aa8611e8" -->
   Funke wants to try a new receipt wording, and go back quickly if customers complain. What does she do, step by step, and what never happens to the old wording?

   <details><summary>Answer</summary>

   She saves a new version of the `receipt` template (the save renders it with sample values, so a bad blank is refused), then activates it, which makes the old version inactive. To go back, she activates the old version again. The old version is never edited or deleted, so earlier deliveries still point at the exact words they used.

   </details>

6. <!-- q: mcq id="82a7cc5f" -->
   A delivery receipt arrives saying a WhatsApp message `failed`, but that row is already `delivered`. What should the receipt handler do?

   - [x] Change nothing and answer 200
   - [ ] Mark it failed and plan an SMS
   - [ ] Answer 409 so the provider stops sending
   - [ ] Answer 404 because the status is wrong

   <details><summary>Answer</summary>

   Change nothing and answer 200. Statuses only move forward (the update is guarded by `WHERE status = 'sent'`), so a late or out-of-order receipt can't undo `delivered`. Answering anything but 2xx only makes the provider retry.

   </details>

7. <!-- q: exact id="9a729dce" answer="1|one" -->
   A normal message is planned at 06:59 Lagos. How many minutes does it wait for quiet hours to end?

   <details><summary>Answer</summary>

   1 minute, until 07:00 the same day. At 07:00 exactly the message goes at once — that hour is the first minute that isn't quiet.

   </details>

8. <!-- q: open id="71dec83b" -->
   Bayo's Friday special was refused. Two weeks later Funke asks why. Where is the answer, and why does it still exist?

   <details><summary>Answer</summary>

   In `deliveries`: the row was inserted with `status = 'refused'` and `last_error = 'marketing-limit'`, even though nothing was sent. Refusals are recorded rows, not skipped plans, so the reason survives as long as the table does.

   </details>

9. <!-- q: mcq id="0371797a" -->
   A template is saved holding `Thank you, {{first_name}}! Order {{order_id}} — {{dish_name}}.` and the sender's values have no `dish_name` that day. What happens?

   - [x] `render` raises `TemplateError` naming the missing blank; the delivery is not sent with an empty hole in it
   - [ ] The blank is replaced with an empty string and the message goes out
   - [ ] Python's `str.format` fills it from the delivery row automatically
   - [ ] The template is edited in place to remove the blank

   <details><summary>Answer</summary>

   A missing value is an error. The sender logs which blank was missing and the row stays queued for a fix — "Thank you, Ada! Order 42 — ." is worse than a message a minute late.

   </details>

10. <!-- q: mcq id="475a348a" -->
    Why does the contract pin move 56 → 57 in this lesson, and no further?

    - [x] `POST /admin/promotions` is one new documented operation on the API app; notifications' own routes are on the second app and its spec, which the API pin never counted
    - [ ] Every notifications route also adds an operation to the API spec
    - [ ] The pin counts processes, and a second process adds one
    - [ ] It doesn't move: admin routes are never documented in this subject

    <details><summary>Answer</summary>

    One operation, `POST /admin/promotions`, mounted once on the API and documented like the other admin routes. The pin is a count over the API app's served spec; the notifications app has its own routes and its own document, so its templates, receipts and deliveries routes never entered this count.

    </details>

## Practice
<!-- bite: 8ac73345-70af-4e16-a9b1-1c0d81ba793f -->

1. Add `002` to `004`, `render`, the channel protocol with console channels, and move the two handlers to `plan`.
2. Write the sender loop thread with `FOR UPDATE SKIP LOCKED`, and `send_after` with tests for the five times in Step 4.
3. Write the marketing check and tests for Bayo's week in Step 5.
4. Write the receipts route with a signature check and the forward-only rule, and the fallback for urgent messages.
5. Add `promotion.published` to the contract, the API's admin route that writes it, and the handler that plans one message per customer with marketing on.

**Done when** a receipt template change takes effect with no deploy; a "how was your food?" message planned at 22:30 waits in `held` until 07:00; Bayo's Friday special is `refused` with `marketing-limit`; and a faked `failed` receipt for an urgent WhatsApp message produces exactly one SMS, even when the receipt is sent twice.

## Before moving on
<!-- bite: 6d277e79-f4b8-4be5-8c7c-ef2c04ae90ea -->

Notifications is now a platform: Funke owns the words, customers own their channels, quiet hours and limits keep Mama Put polite, and every message has a record that ends in "delivered" or says why not.

All of it rests on one stream in Redis. And in part 3 you built by hand some things a message broker would have given you: dead letters by counting deliveries, retries that come back after one fixed pause instead of growing ones. Before Mama Put grows a third service, it's worth meeting the tools built for this job, and knowing when to switch.

**Next:** [[backend/frameworks/flask/07-more-than-one-service/065-message-brokers-1|Message Brokers 1: RabbitMQ, Retries and Dead Letters]]. Exchanges, queues, retries that wait, and a place for messages that never work.

## Related
<!-- bite: 42277677-4c3a-4a6f-808f-d7a3330428c0 -->

- [[backend/frameworks/flask/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2]] — checking a webhook's signature over exact bytes, the same way delivery receipts are checked
- [[backend/frameworks/flask/07-more-than-one-service/063-splitting-out-a-microservice-3|Previous: Splitting Out a Microservice 3]]

## About this lesson
<!-- bite: 5f806a95-0a33-4b61-9de3-1d7fbb2d1931 -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out 4]] in Flask idiom (blanks-only renderer as a `re.sub` function so *every* missing blank is reported, explicitly not Jinja — a template engine is a programming language and Funke only needs substitution; channels behind a `typing.Protocol` over factory-built sync `httpx.Client`s whose timeouts name all four parts, the two-part `httpx.Timeout` spelling verified to raise `ValueError` in scratch; quiet hours by `zoneinfo` name with the five worked times asserted in the diagram script; deliveries planned by handlers and sent by a factory thread claiming `FOR UPDATE SKIP LOCKED`; receipts read with `request.get_data()` before parsing, the Payments and Webhooks 2 rule at view level; notifications' own migration sequence continues 002–004 because part 1 already created its 001), and not run as a whole. Verified in scratch while writing against Postgres (locally-present `postgres:16-alpine`; lessons pin `postgres:17`): the one-active partial index, the `array_remove` channel-order migration (SMS off leaves `['email']`, marketing defaulting false), the deliveries unique key absorbing a repeated plan, and the marketing `FILTER` counts. Contract pin: **56 → 57** (`POST /admin/promotions`, mounted once and documented; the notifications app's routes never counted toward the API pin).
- **Level:** Advanced. Lesson 64, part 4 of 4 in this subject's splitting arc, in [[backend/frameworks/flask/index|Flask]]. Covers versioned templates kept as data, a blanks-only renderer, channels behind one interface with an ordered list per customer, a deliveries table for every message's life, quiet hours in Lagos time, a marketing limit of 1 a day and 3 in 7 days, signed delivery receipts with forward-only statuses, and fallback to the next channel for urgent messages.
