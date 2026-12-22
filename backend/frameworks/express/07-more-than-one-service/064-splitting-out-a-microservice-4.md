---
id: f9edcd74-e82f-46df-9f26-0864a0be3264
---

# Splitting Out a Microservice 4: A Notification Platform

**A notification platform is one service that every part of a system hands its "tell the customer" work to.**

## Before you start
<!-- bite: b1d6f194-8ef2-4767-99ca-1c5b2c97324b -->

You should have the notifications service from [[backend/frameworks/express/07-more-than-one-service/063-splitting-out-a-microservice-3|Splitting Out a Microservice 3]]: the consumer group on `events:orders`, the handlers for `order.paid` and `order.ready`, `sent_notifications`, and `preferences`.

After this lesson you will be able to:

1. Keep message wording in versioned templates that can change without a deploy.
2. Send through several channels, chosen per customer, behind one interface.
3. Hold messages during quiet hours and cap how many a customer gets.
4. Use providers' delivery receipts to know what arrived, and fall back to another channel when one fails.

## What a notification platform is
<!-- bite: 65d55f68-c8c8-410b-a1b2-2bab1749f733 -->

The notifications service sends two messages today, and their wording is written in its code. Mama's new helper wants to change words without a deploy, add WhatsApp, stop texting people at midnight, and know whether a text really arrived. So what turns a service that sends two messages into a platform for all of them? **A notification platform owns the wording (templates), the routes (channels like email, SMS and WhatsApp), the manners (quiet hours and limits), and the record of what was sent and whether it arrived.** Nobody else in the system decides how a message is worded or sent; they only say what happened.

This is part 4 of 4 on splitting out a microservice. Parts 1 to 3 cut notifications out of the API and fed it events. This part grows it from two hard-coded messages into the platform that stage 12 of the core's real systems describes.

## Where we stopped
<!-- bite: b8ddf293-6fac-4beb-8e0b-bb5d6b7d7d91 -->

Look at `handlers.ts` from part 3. Each handler does five jobs at once:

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
<!-- bite: dd8eb122-3bb2-47e7-90fe-ea5bdeab6290 -->

Think of the boy who calls names from part 1, the day he becomes a proper message office.

He keeps a **book of message cards**, written by Funke, with blanks for the name and the order: "Thank you, ____! Your ____ is on its way." He has **three ways** to reach people: a phone for texts, WhatsApp, and email. He knows **manners**: no texts after 9 at night unless the food is actually ready, and no more than one advert a day. And he keeps a **logbook**: what he sent, how, when, and whether the phone company said it arrived.

When a text bounces and the food is waiting, he doesn't shrug. He tries WhatsApp.

**Where the picture stops working.** The boy remembers each customer's face. Our service can't: it only knows ids, and asks the API for contact details each time, as part 3 set up. And the boy is one person; our service is several copies, so the logbook has to stop two copies sending the same card.

## Terms used in this lesson
<!-- bite: 014572c4-c70e-4348-a239-ca7ab4c1edbe -->

1. **Template**: This is a message's wording with blanks, like `Thank you, {{firstName}}!`. A template has a key (`receipt`), a channel and a version.
2. **Channel**: This is one way of reaching a person: email, SMS or WhatsApp. Each has its own provider and its own limits.
3. **Category**: This is how pushy a message is allowed to be. **Urgent** messages (your food is ready) always go. **Normal** ones (a receipt, a feedback request) wait out quiet hours. **Marketing** ones (a lunch special) also count against a limit.
4. **Quiet hours**: This is the time, 21:00 to 07:00 in Lagos, when only urgent messages are sent. Others are held until 07:00.
5. **Delivery receipt**: This is a provider's message back to us, usually a webhook, saying whether a message reached the phone: delivered, failed, or undelivered.
6. **Fallback**: This is trying the customer's next channel when one fails.

## Step 1: templates as data
<!-- bite: 6f23e8ed-68b8-4a4d-8011-4e6fd4750838 -->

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

## Step 1: filling in the blanks
<!-- bite: 38b3c46d-7457-4248-952f-6864e84e26a8 -->

`notifications/src/templates/render.ts`:

```ts
const BLANK = /\{\{\s*([a-zA-Z]+)\s*\}\}/g;

export function render(text: string, values: Record<string, string>) {
  const missing: string[] = [];
  const out = text.replace(BLANK, (_, name: string) => {
    const value = values[name];
    if (value === undefined) { missing.push(name); return ""; }
    return value;
  });
  if (missing.length) throw new TemplateError(`missing values: ${missing.join(", ")}`);
  return out;
}
```

Three choices worth seeing:

1. **Only blanks, no code.** The template can't call functions, loop or read files. Funke is trusted, but a template language that runs code turns a typo into a security hole. Blanks are enough for messages.
2. **A missing value is an error, not an empty space.** "Thank you, ! Your  is ready" is worse than a message a minute late. The handler throws, the message isn't acked, and the log says which blank was missing.
3. **Values are plain text.** For HTML email, the email channel escapes every value before it goes into the HTML, so a dish named `<b>Suya</b>` stays text.

Funke edits templates through a small admin route on notifications' HTTP server, `PUT /admin/templates/:key/:channel`, which saves a new inactive version, and `POST /admin/templates/:key/:channel/:version/activate`. Saving also renders the template with sample values, so a template with an unknown blank is refused before it's ever active. For now that route is only reachable on the internal network; [[backend/frameworks/express/07-more-than-one-service/070-api-gateway|the API Gateway lesson]] puts it behind a staff login.

## Step 2: channels behind one interface
<!-- bite: 63827371-46e2-46e2-b175-0084e2a6d42a -->

Every channel does the same thing, so it gets one shape, `notifications/src/channels/channel.ts`:

```ts
export type Rendered = { subject?: string; body: string };

export interface Channel {
  name: "email" | "sms" | "whatsapp";
  // Returns the provider's id for this message, so a delivery receipt can find it later.
  send(to: string, message: Rendered, ourId: string): Promise<{ providerMessageId: string }>;
}
```

`email.ts`, `sms.ts` and `whatsapp.ts` each wrap one provider's API. Give every call a timeout for now (`AbortSignal.timeout(5000)` on `fetch`); Calling Other Services Safely 1 turns that into proper deadlines and retries. Each passes **our** delivery id to the provider as its reference where the provider allows one, so a retry after a timeout doesn't send twice. For development, each has a console version that prints instead of sending.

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
<!-- bite: cf0de3cb-f311-4ae5-8790-74383951ecc5 -->

`sent_notifications` only said "sent". The platform needs a message's whole life, so it becomes `deliveries`, `005_deliveries.sql`:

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

Handlers now only **decide and record**. They don't send. `onOrderPaid` becomes:

```ts
async function onOrderPaid(event: Envelope) {
  const data = EVENTS["order.paid"][1].parse(event.data);
  await deps.deliveries.plan({ eventId: event.id, templateKey: "receipt", customerId: data.customerId,
                               values: { orderId: data.orderId, quantity: String(data.quantity),
                                         total: naira(data.totalKobo) }, dishId: data.dishId });
}
```

`plan` picks the channel from preferences and templates, works out `send_after` (step 4), and inserts a row with `ON CONFLICT DO NOTHING`. The handler returns, and the event is acked. A separate **sender loop** sends what's due: `SELECT ... WHERE status IN ('queued','held') AND send_after <= now() ORDER BY send_after LIMIT 20 FOR UPDATE SKIP LOCKED`, marks each row `sending`, calls the channel, and marks it `sent` with the provider's id. It's the shape of Payments and Webhooks 3's webhook sender, and two copies of notifications share the work the same way.

The blanks that need contact details (first name, the dish's name) are filled by the sender, not the handler, at the moment of sending. A message held overnight uses the name as it is at 07:00, not as it was at 23:00.

## Step 4: quiet hours
<!-- bite: 6a549394-0e23-429e-a48d-0bc58cc7d4f0 -->

Funke's rule, written as code in `notifications/src/rules/quiet-hours.ts`:

```ts
const QUIET_START = 21, QUIET_END = 7;   // Lagos hours

// When may a message of this category go out, if it was planned at `now`?
export function sendAfter(category: Category, now: Date): Date {
  if (category === "urgent") return now;
  const hour = lagosHour(now);
  if (hour >= QUIET_START) return lagosTime(now, { addDays: 1, hour: QUIET_END });
  if (hour < QUIET_END) return lagosTime(now, { addDays: 0, hour: QUIET_END });
  return now;
}
```

`lagosHour` and `lagosTime` use `Intl.DateTimeFormat` with `timeZone: "Africa/Lagos"`, never the server's clock, for the same reason as Background Jobs and Queues 3's scheduler: the container runs on UTC. Lagos is UTC+1 all year, but the code asks for the zone by name.

Worked through for one evening:

1. A "how was your food?" message (normal) planned at **22:30** Lagos is held until **07:00 the next day**.
2. The same message planned at **06:59** waits one minute, until **07:00 the same day**.
3. Planned at **07:00** exactly, it goes **now**: 07:00 is the first minute that isn't quiet.
4. An "order ready" text (urgent) at **23:00** goes **now**. The food is ready; the customer is waiting for it.
5. A lunch special (marketing) at **20:50** goes **now**. Quiet hours start at 21:00.

Held rows have `status = 'held'` and a `send_after` in the future. The sender loop doesn't care why a row is waiting; it just sends rows whose time has come.

## Seeing quiet hours
<!-- bite: c04f29ba-9624-49bc-a218-83603be9a8ef -->

Five messages, one evening, and when each goes out.

![Quiet hours from 21:00 to 07:00 Lagos: a normal message planned at 22:30 is held until 07:00 the next day; one at 06:59 waits until 07:00 the same day; one at 07:00 goes at once; an urgent ready text at 23:00 goes at once; a marketing message at 20:50 goes at once because quiet hours have not started](../../../images/ex-quiet-hours.svg)

## Step 5: limits per customer
<!-- bite: e36ae0d2-e2b3-4fb3-8a67-60a54c465017 -->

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

Two copies of notifications could check Bayo's count at the same moment and both send. For a limit on adverts, one extra message in a rare race is acceptable, and the honest choice is to say so here rather than lock every marketing send. (If it mattered more, you'd lock the customer's `preferences` row with `FOR UPDATE` while counting, as Batch A taught.)

## Seeing the marketing limit
<!-- bite: f1670056-566e-4c22-9ce4-166ba7be3c9c -->

Bayo's week, with a rolling window.

![Marketing limit of 1 a day and 3 in any 7 days: specials on Monday 7, Wednesday 9 and Thursday 10 December are sent; Friday 11 is refused because the last 7 days already hold 3; on Tuesday 15 the window starts at Tuesday 8, so only 2 are inside it and the special is sent](../../../images/ex-marketing-limit.svg)

## Step 6: did it arrive?
<!-- bite: 3430d089-b054-4193-927f-b1ff51fd867e -->

"Sent" means the provider accepted the message. It doesn't mean Ada's phone got it. Phones are off, numbers are wrong, WhatsApp isn't installed. Providers find out later, and tell you with a **delivery receipt**: a webhook to a URL you give them, saying `delivered` or `failed` for their message id.

`POST /providers/:channel/receipts` on notifications' HTTP server:

1. **Checks the provider's signature**, exactly as Payments and Webhooks 2 checked Paystack's: raw body, HMAC, constant-time compare. Without it, anyone could mark messages delivered.
2. **Finds the row** by `(channel, provider_message_id)`, which is why that index is unique.
3. **Moves it forward only**: `sent → delivered` or `sent → failed`. A receipt that arrives twice, or a late `failed` after `delivered`, changes nothing. Statuses only move forward, like the payment states in Payments and Webhooks 2.
4. **Answers 200 quickly**, and does any further work after.

Receipts for a message we've never heard of get a 200 and a log line, like Paystack's events we don't use. A 404 would only make the provider retry.

## Step 6: falling back
<!-- bite: 6e5101a3-1980-46fb-ac60-48c038dc599f -->

When an **urgent** message fails, the customer still needs it. The receipt handler plans the same message on the customer's **next** channel:

```ts
if (row.category === "urgent" && newStatus === "failed") {
  const next = nextChannel(prefs.channels, row.channel);           // after whatsapp comes sms
  if (next) await deliveries.plan({ ...fromRow(row), channel: next, reason: `fallback from ${row.channel}` });
}
```

Because the unique key includes the channel, the fallback is a new row, and a second `failed` receipt for the WhatsApp message can't plan a second SMS. Normal and marketing messages don't fall back: a receipt that only reached Ada's email is fine, and an advert that didn't arrive is no loss.

What if a provider never sends a receipt? Some don't, for some countries. A row left in `sent` for over 30 minutes is treated as "probably arrived" for normal messages, and for urgent ones the sweep plans the fallback. That timeout is a guess written down in one place; change it when the providers' real behaviour is known.

## Seeing a fallback
<!-- bite: 1ae75da7-654a-4939-b1a4-07d674d3c41c -->

Ada's "order ready" message, when WhatsApp can't reach her.

![The order-ready message is urgent and Ada's channels are WhatsApp then SMS: it is sent on WhatsApp; the provider's receipt says failed; a new delivery row is planned on SMS; the SMS provider's receipt says delivered; a second failed receipt for the WhatsApp message changes nothing because the SMS row already exists](../../../images/ex-channel-fallback.svg)

## Step 7: what Funke can now do
<!-- bite: dbc5149f-0402-47b6-92ee-6af0c58a1042 -->

Count her list against the platform:

1. **Change wording**: a new template version, activated, with no deploy of anything.
2. **WhatsApp**: a third channel behind the same interface, chosen by each customer.
3. **No midnight texts**: quiet hours on every message that isn't urgent.
4. **Lunch specials, politely**: marketing only to those who asked, at most once a day and three times a week.
5. **"Did it go?"**: `GET /admin/deliveries?customerId=...` shows every message, its template version, channel, status and the provider's last word.

And the API didn't change at all. It still says `order.paid` and `order.ready`. The lunch special is the one exception: it's a new event, `promotion.published`, which the API's admin route writes to the outbox when Mama posts a special. Notifications turns it into one planned message per customer who wants marketing, and the limits do the rest.

## The TypeScript in this lesson
<!-- bite: 7030c58a-8c2a-4c3a-9405-47ef9c557f98 -->

1. **`text.replace(BLANK, (_, name: string) => ...)`**: `replace` with a function: it's called once per match, with the whole match first (ignored as `_`) and then each captured group.
2. **`Record<string, string>`**: An object whose keys and values are all strings, such as `{ firstName: "Ada" }`.
3. **`interface Channel { name: "email" | "sms" | "whatsapp"; send(...): Promise<...> }`**: Every channel must have exactly this shape, so the sender can treat them alike.
4. **`{ ...fromRow(row), channel: next }`**: Spread copies every field of an object, and the field after it replaces one. The fallback is the same delivery on a different channel.

## Your project so far
<!-- bite: 2c19255c-ad6e-43df-af33-cc90dccaa947 -->

```text
mama-put/
├── api/
│   └── src/admin/promotions.ts           ← NEW: POST /v2/admin/promotions writes promotion.published
├── contracts/events.ts                   ← PromotionPublishedV1
└── notifications/
    ├── migrations/
    │   ├── 003_templates.sql             ← NEW: versioned templates, one active per key and channel
    │   ├── 004_channel_order.sql         ← NEW: preferences.channels, preferences.marketing
    │   └── 005_deliveries.sql            ← NEW: every message's life; replaces sent_notifications
    └── src/
        ├── handlers.ts                   ← decide and plan only
        ├── deliveries.ts                 ← NEW: plan (channel, send_after, limits), the sender loop
        ├── templates/render.ts           ← NEW: blanks only; a missing value is an error
        ├── channels/                     ← NEW: channel.ts, email.ts, sms.ts, whatsapp.ts (+ console versions)
        ├── rules/                        ← NEW: quiet-hours.ts, marketing-limit.ts
        ├── receipts.routes.ts            ← NEW: signed delivery receipts; fallback for urgent messages
        └── admin.routes.ts               ← NEW: templates and deliveries (internal network only, for now)
```

Only the new and changed files are shown. `sent_notifications` is copied into `deliveries` by `005` and dropped in a later migration, once nothing reads it (the expand-and-contract habit [[backend/frameworks/express/08-production/095-ci-and-deployment-3|CI and Deployment 3]] names).

## Common mistakes
<!-- bite: 426ec560-cb49-46a7-aa0e-3b491d81f971 -->

1. **Wording in code.** Every change becomes a deploy, and the person who owns the words can't touch them.
2. **Editing a template in place.** You lose what was sent before and the easy way back. Add a version.
3. **Quiet hours from the server's clock.** In a UTC container, "21:00" starts at 22:00 in Lagos.
4. **Treating "sent" as "delivered".** Only the provider's receipt says it arrived.
5. **Falling back on every failure.** A receipt or an advert that fails once doesn't need three channels. Save fallbacks for urgent messages.
6. **Not recording refusals.** "Why didn't Bayo get it?" then has no answer.

## Check your understanding
<!-- bite: e9156685-f05b-42c5-a231-c34028e9f55a -->

Try each one before you open the answer.

1. <!-- q: mcq id="40bbe6a7" -->
   Quiet hours are 21:00 to 07:00 Lagos. A normal-category "how was your food?" message is planned at 23:15 Lagos on Tuesday. When does it go out?

   - [x] 07:00 on Wednesday
   - [ ] 23:15 on Tuesday
   - [ ] 07:00 on Tuesday
   - [ ] 21:00 on Wednesday

   <details><summary>Answer</summary>

   07:00 on Wednesday. 23:15 is after 21:00, so a normal message is held until the end of quiet hours, which is 07:00 the next day. Only urgent messages go during quiet hours.

   </details>

2. <!-- q: mcq id="87a53d60" -->
   The same rule, but the message is an urgent "your order is ready" text planned at 23:15. When does it go out?

   - [x] At once, 23:15
   - [ ] 07:00 the next day
   - [ ] 21:00 the next day
   - [ ] It is refused

   <details><summary>Answer</summary>

   At once. Urgent messages ignore quiet hours: the food is ready and the customer is waiting for it.

   </details>

3. <!-- q: mcq id="2306f0b9" -->
   The marketing limit is 1 per Lagos day and 3 in any 7 days. Kemi, who has marketing on, was sent specials on Thursday 3, Saturday 5 and Sunday 6 December. Which of these is sent?

   - [x] A special on Friday 11 December
   - [ ] A second special on Sunday 6 December
   - [ ] A special on Monday 7 December
   - [ ] A special on Tuesday 8 December

   <details><summary>Answer</summary>

   Friday 11. The 7 days before it start on Friday 4, so only Saturday 5 and Sunday 6 are inside: 2, and none that day. A second on Sunday 6 breaks the 1-a-day rule. Monday 7 and Tuesday 8 each have all three of 3, 5 and 6 inside the last 7 days.

   </details>

4. <!-- q: open id="6daab043" -->
   Why does `deliveries` have a unique key on `(event_id, template_key, channel)` and not just `(event_id, template_key)`?

   <details><summary>Answer</summary>

   So that a fallback on a second channel can be a row of its own, while each channel still gets at most one message per event. With only `(event_id, template_key)`, the SMS fallback for a failed WhatsApp message would clash with the WhatsApp row. With the channel included, a repeated event, or a second `failed` receipt, still can't create a second message on the same channel.

   </details>

5. <!-- q: open id="c5974680" -->
   Funke wants to try a new receipt wording, and go back quickly if customers complain. What does she do, step by step, and what never happens to the old wording?

   <details><summary>Answer</summary>

   She saves a new version of the `receipt` template (the save renders it with sample values, so a bad blank is refused), then activates it, which makes the old version inactive. To go back, she activates the old version again. The old version is never edited or deleted, so earlier deliveries still point at the exact words they used.

   </details>

6. <!-- q: mcq id="e3cfdd1b" -->
   A delivery receipt arrives saying a WhatsApp message `failed`, but that row is already `delivered`. What should the receipt handler do?

   - [x] Change nothing and answer 200
   - [ ] Mark it failed and plan an SMS
   - [ ] Answer 409 so the provider stops sending
   - [ ] Answer 404 because the status is wrong

   <details><summary>Answer</summary>

   Change nothing and answer 200. Statuses only move forward, so a late or out-of-order receipt can't undo `delivered`. Answering anything but 2xx only makes the provider retry.

   </details>

## Practice
<!-- bite: e6a87de6-6020-4f54-b3c6-68d79ca920c7 -->

1. Add `003` to `005`, `render`, the channel interface with console channels, and move the two handlers to `plan`.
2. Write the sender loop with `FOR UPDATE SKIP LOCKED`, and `sendAfter` with tests for the five times in step 4.
3. Write the marketing check and tests for Bayo's week in step 5.
4. Write the receipts route with a signature check and the forward-only rule, and the fallback for urgent messages.
5. Add `promotion.published` to the contract, the API's admin route that writes it, and the handler that plans one message per customer with marketing on.

**Done when** a receipt template change takes effect with no deploy; a "how was your food?" message planned at 22:30 waits in `held` until 07:00; Bayo's Friday special is `refused` with `marketing-limit`; and a faked `failed` receipt for an urgent WhatsApp message produces exactly one SMS, even when the receipt is sent twice.

## Before moving on
<!-- bite: f28c7736-a2e3-4a04-999e-08f7074474a9 -->

Notifications is now a platform: Funke owns the words, customers own their channels, quiet hours and limits keep Mama Put polite, and every message has a record that ends in "delivered" or says why not.

All of it rests on one stream in Redis. And in part 3's practice, you built by hand some things a message broker would have given you: dead letters by counting `XPENDING`, retries that come back at once instead of after a pause. Before Mama Put grows a third service, it's worth meeting the tools built for this job, and knowing when to switch.

**Next:** [[backend/frameworks/express/07-more-than-one-service/065-message-brokers-1|Message Brokers 1: RabbitMQ, Retries and Dead Letters]]. Exchanges, queues, retries that wait, and a place for messages that never work.

## Related
<!-- bite: 95d5e01e-4fbd-42b6-a641-b29d16ec37d3 -->

- [[backend/16-build-real-systems/03-a-notification-platform/index|A Notification Platform]]: the same platform in the core, without a framework
- [[backend/frameworks/express/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2]]: checking a webhook's signature, the same way delivery receipts are checked
- [[backend/frameworks/express/07-more-than-one-service/063-splitting-out-a-microservice-3|Previous: Splitting Out a Microservice 3]]

## About this lesson
<!-- bite: 83643072-0ac0-4775-bf2d-1329d556701f -->

**Level:** Advanced. Lesson 64, part 4 of 4 on splitting out a microservice, in [[backend/frameworks/express/index|Express]]. Covers versioned templates kept as data, a blanks-only renderer, channels behind one interface with an ordered list per customer, a deliveries table for every message's life, quiet hours in Lagos time, a marketing limit of 1 a day and 3 in 7 days, signed delivery receipts with forward-only statuses, and fallback to the next channel for urgent messages. Added on 2026-12-10 as one of the missing Mama Put steps (stage 12's notification platform). Written against `pg` 8, ioredis 5 and PostgreSQL 17; not run yet (see the subject's live-run list).
