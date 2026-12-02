---
id: c0edf9a3-fd77-406d-82b7-47c9051ebb4e
---

# A Notification Platform: The Right Message, Once, at the Right Time

**A notification platform is one service every other part of the backend asks to tell a customer something; it decides which channels to use from the customer's preferences, sends each event once, holds marketing until waking hours, caps how much one customer gets, and falls back to a second provider when the first fails.**

## What the system must do
<!-- bite: 35329e72-ad64-4859-b71f-51c08dbceac2 -->

Mama Put sends messages from everywhere: orders ("your jollof is on its way"), payments ("receipt for ₦3,000"), the rider app ("your rider is outside"), marketing ("free dodo on Friday"). If each service sends its own texts, customers get duplicates, promos at 3 a.m., and no way to say "texts for orders, push for everything else".

So every service sends an **event** to one **notification platform**, and it decides. **Must do**: deliver by SMS, email and push; respect preferences; never send one event twice. **Must be**: quiet at night for anything that can wait, never more than a few promos a day per customer, and still working when an SMS provider has an outage, which in practice happens monthly. **Scale**: a few messages per order, thousands of orders a day, and occasional campaigns to every customer at once.

This lesson designs the platform and builds its decision core, tested against a clock and providers the test controls.

## Before you start
<!-- bite: e2559aa3-d349-4ddb-bcb4-888fc9defca7 -->

You should have finished [[backend/16-build-real-systems/02-payment-processing/index|Payment Processing]]. This lesson uses [[backend/11-system-design/08-event-driven-architecture-1/index|Event-Driven Architecture 1]], [[backend/15-testing-and-hardening/04-testing-a-backend-2/index|Testing a Backend 2]]'s clock, and [[backend/14-production-engineering/05-chaos-testing/index|Chaos Testing]].

After this lesson you will be able to:

1. Separate "something happened" (an event) from "how to tell the customer" (the platform's decision).
2. Apply preferences, quiet hours in local time, and frequency caps.
3. Deduplicate events, and say how long to remember them.
4. Fail over between providers, and keep what couldn't be sent for a retry.

## Where we stopped
<!-- bite: 22541ceb-40ec-4cba-b521-7195e7704db7 -->

Payments post to a ledger and fire events. Today `notify.ts` is the notification platform's core: `notify` for each event, `release` for promos held overnight, and lists of deliveries, failures and deferrals.

## Think of it like this
<!-- bite: a6742b5b-0b56-4fc5-b0ba-8d4dc6d0c0d5 -->

Mama Put used to have every cook shout news to customers themselves. Customers heard "your order's ready" three times from three cooks, and the woman who shouts about specials shouted at midnight.

Now there's one messenger. Cooks tell the messenger what happened; the messenger knows each customer's wishes ("Ada: whisper, don't shout"), never repeats news, keeps specials until morning, and won't tell anyone about more than five specials a day. When her loudspeaker breaks, she uses the spare.

**Where the picture stops working.** A messenger remembers what she's said. The platform has to store it, and choose how long, because remembering forever costs and forgetting too soon sends repeats.

## Terms used in this lesson
<!-- bite: 01fce86f-ee80-4674-a41c-b88f75c0ae76 -->

1. **Transactional message**: This is a message about something the customer did, such as an order update. It must arrive.
2. **Marketing message**: This is a promotion. It's optional, capped, and must respect quiet hours and opt-outs.
3. **Quiet hours**: These are the hours, in the customer's local time, when optional messages wait.
4. **Frequency cap**: This is the most messages of one kind a customer gets in a period.
5. **Failover**: This is sending through a second provider when the first fails.

## The design
<!-- bite: a4b71a61-68cc-4586-8b47-035deffce70f -->

![The notification platform: services send events; the platform deduplicates, reads preferences, applies the promo cap and quiet hours, and sends through each channel's providers in turn, keeping failures for a retry job](../../images/br-notify.svg)

Events arrive from a queue or event stream (section 10), carrying an id, a customer, a kind and the text. The platform's decisions are pure rules over the event, the customer's preferences and the time, which is what makes them testable. The sending is the slow, failure-prone part, so it's done per channel, with providers in order of preference, and anything that couldn't be sent waits for a retry job.

## Step 1: the core
<!-- bite: 33327f05-ed17-418e-9680-9eddb5b14e25 -->

Create `notify.ts`:

```ts
export type Channel = "sms" | "email" | "push";
export type Kind = "order_update" | "promo";              // order updates must go; promos are optional
export type Event = { id: string; customer: string; kind: Kind; text: string };
export type Provider = { name: string; send(to: string, text: string): Promise<void> };
export type Delivery = { event: string; channel: Channel; via: string; at: string };
type Prefs = Record<string, Partial<Record<Kind, Channel[]>>>;

const DEFAULT: Record<Kind, Channel[]> = { order_update: ["sms", "push"], promo: ["push"] };
const PROMOS_PER_DAY = 5;
// Lagos local hour and date, from any instant.
const lagos = (d: Date) => {
  const parts = new Intl.DateTimeFormat("en-CA", { timeZone: "Africa/Lagos", hour12: false, year: "numeric",
    month: "2-digit", day: "2-digit", hour: "2-digit" }).formatToParts(d);
  const get = (t: string) => parts.find((p) => p.type === t)!.value;
  return { day: `${get("year")}-${get("month")}-${get("day")}`, hour: Number(get("hour")) % 24 };
};

// One notification service for all of Mama Put. Each event goes through, in order: deduplication, the
// customer's preferences, the daily promo cap, quiet hours (22:00 to 07:00 Lagos time, promos only),
// then each channel's providers in turn until one succeeds.
export function notifier(o: { clock: () => Date; prefs: Prefs; providers: Record<Channel, Provider[]> }) {
  const seen = new Map<string, number>();           // event id → when it was handled
  const promosSent = new Map<string, number>();      // "customer day" → promos sent that day
  const deferred: Event[] = [];
  const deliveries: Delivery[] = [];
  const failed: { event: string; channel: Channel }[] = [];

  async function deliver(e: Event) {
    for (const channel of o.prefs[e.customer]?.[e.kind] ?? DEFAULT[e.kind]) {
      let sent = false;
      for (const p of o.providers[channel]) {
        try { await p.send(e.customer, e.text); deliveries.push({ event: e.id, channel, via: p.name, at: o.clock().toISOString() }); sent = true; break; }
        catch { /* try the next provider */ }
      }
      if (!sent) failed.push({ event: e.id, channel });          // a job retries these later
    }
  }

  return {
    deliveries, failed, deferred,
    async notify(e: Event) {
      const now = o.clock().getTime();
      if (seen.has(e.id) && now - seen.get(e.id)! < 86_400_000) return "duplicate";
      seen.set(e.id, now);
      const { day, hour } = lagos(o.clock());
      if (e.kind === "promo") {
        const key = `${e.customer} ${day}`;
        if ((promosSent.get(key) ?? 0) >= PROMOS_PER_DAY) return "over the daily limit";
        promosSent.set(key, (promosSent.get(key) ?? 0) + 1);
        if (hour >= 22 || hour < 7) { deferred.push(e); return "deferred to 07:00"; }
      }
      await deliver(e);
      return "sent";
    },
    // Run every few minutes: send deferred promos once quiet hours are over.
    async release() {
      const { hour } = lagos(o.clock());
      if (hour >= 22 || hour < 7) return 0;
      const due = deferred.splice(0);
      for (const e of due) await deliver(e);
      return due.length;
    },
  };
}
```

1. **Deduplication** remembers event ids for a day. Producers retry, brokers redeliver (Kafka 2), so the same event will arrive twice.
2. **Preferences** fall back to defaults: order updates by SMS and push, promos by push only.
3. **The promo cap** is per customer per Lagos day, and counts deferred promos too, so the morning can't release more than the cap.
4. **Quiet hours** are worked out in `Africa/Lagos`, never by adding an hour to UTC, and only delay promos: an order update at 23:00 still goes.
5. **Failover** tries each provider for a channel in order and records the channel as failed only if all of them fail.

**Done when** `notify.ts` exists.

## Step 2: preferences
<!-- bite: 947261c9-5033-4fcd-8b63-deb2203e9696 -->

Ada has chosen push only for order updates. Send an order update to Ada and one to Bola, who chose nothing.

<details><summary>What you should see</summary>

Ada: push. Bola: SMS and push, the defaults. A customer who's turned something off and still gets it will turn everything off, or report it as spam, which hurts delivery for every customer. Store preferences per kind and channel, and make "stop" in a text reply work too.

</details>

**Done when** each customer got their own channels.

## Step 3: quiet hours
<!-- bite: 3ae95819-93ec-4f1b-be75-a2f5797950c4 -->

At 23:00 Lagos time, send an order update and a promo. Release deferred promos at night, then at 07:05.

<details><summary>What you should see</summary>

The order update is sent at once; the promo is "deferred to 07:00". Releasing at night sends nothing; releasing at 07:05 sends the promo. If the customer has a time zone of their own, use it; for Mama Put, Lagos time is everyone's. A campaign to every customer released at exactly 07:00 is a spike, Load Testing 2's problem, so release deferred messages gradually.

</details>

**Done when** the promo waited until morning.

## Step 4: the same event twice
<!-- bite: 98b66bd3-b17b-4e24-992a-786bdd91b67e -->

Send one order event twice.

<details><summary>What you should see</summary>

"sent", then "duplicate", and 2 deliveries in all, one by SMS and one by push, for the one event. Without deduplication, every redelivery from the broker is another text the customer pays attention to and Mama Put pays for. In production, keep the ids in Redis with a 24-hour expiry, or in a table with a unique index, as in Event-Driven Architecture 2.

</details>

**Done when** the repeat was skipped.

## Step 5: the daily cap
<!-- bite: 21666d19-38d6-476b-8ef7-f2f78f999a3b -->

Send 8 promos to Ada in one day, then 8 order updates.

<details><summary>What you should see</summary>

5 promos sent, 3 dropped "over the daily limit", and all 8 order updates sent. Caps belong to optional messages only: never drop "your order is on its way" because marketing was busy that day.

</details>

**Done when** promos stopped at 5 and order updates didn't.

## Step 6: a provider goes down
<!-- bite: 08376d0b-df35-47ea-88f0-3bd0f51d852b -->

Mark the main SMS provider as down and send an order update; then mark the second down too and send another.

<details><summary>What you should see</summary>

The first goes via `sms-b`. The second can't be sent by SMS and is kept as failed for the retry job, while its push still went. A retry job should use backoff with jitter and a breaker per provider (Chaos Testing), and give up after a while for messages that stop mattering: a "rider is outside" text two hours late is worse than none.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py a-notification-platform/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** the second provider took over.

## Where it fails, and what each section adds
<!-- bite: d9ca2da9-07ed-4f0f-a973-aff64cedbf02 -->

1. **A campaign to 200,000 customers**: a spike on the platform and on providers' rate limits. Queue it, send at a controlled rate, and shed or slow down on `429`s from the provider. Sections 10 and 15.
2. **Two copies of the platform**: dedup and caps need shared state, Redis `SET NX` and `INCR` with expiry. Section 11's Horizontal Scaling 2.
3. **Did the customer get it?**: providers report delivery by webhook; record it, the same way as Payment Processing's webhooks, verified and idempotent.
4. **Content**: one template per event kind and channel, filled from the event, so a text fits 160 characters and an email can carry the receipt.
5. **Privacy**: messages carry personal data; log ids and outcomes, not the text. Section 14's Observability 1.

## Your turn
<!-- bite: 062a105f-8dac-4fd1-b292-4150a8420cd2 -->

On your own, without the lab: Mama Put adds WhatsApp as a channel, preferred by most customers, more expensive than SMS for some messages, and only allowed to send templated messages outside a 24-hour window after the customer's last reply. Change the design: preferences, failover order, and the rule about the window.

<details><summary>What you should see</summary>

Add `whatsapp` as a channel with its own provider list, and make it the default for order updates for customers who've opted in (WhatsApp requires opt-in), falling back to SMS when WhatsApp fails or the customer isn't reachable there. The 24-hour rule becomes part of the decision: store each customer's last inbound WhatsApp message time; inside 24 hours, free-form text is allowed; outside, only pre-approved templates, so each event kind needs an approved template, or the platform falls back to SMS. Cost becomes an input: for promos, maybe push first, WhatsApp only to customers who've engaged recently. Test it with the clock at 23 and 25 hours after the last reply.

</details>

**Done when** your design says what happens just inside and just outside the window.

## Check your understanding
<!-- bite: 5af2a14b-e0c6-4518-bf74-46548b67bdb8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2dfe8b95" -->
   Why do services send events to one platform rather than sending texts themselves?

   - [ ] texts are cheaper that way
   - [x] one place can apply preferences, quiet hours, caps and deduplication across everything a customer is sent
   - [ ] services can't call SMS providers
   - [ ] for faster delivery

   <details><summary>Answer</summary>

   Rules about the customer's experience need to see all their messages. Spread across services, nobody can.

   </details>

2. <!-- q: exact id="65cb9f48" answer="7" -->
   Quiet hours run from 22:00 to 07:00. A promo is created at 02:30. At what hour (24-hour clock, the hour only) is it released?

   <details><summary>Answer</summary>

   7: at the end of quiet hours, 07:00.

   </details>

3. <!-- q: mcq id="36f4b083" -->
   An order update arrives at 23:30. What should happen?

   - [x] send it now: it's about the customer's own order, which they're waiting for
   - [ ] hold it until 07:00
   - [ ] drop it
   - [ ] send it by email only

   <details><summary>Answer</summary>

   Quiet hours are for messages that can wait. A customer awake and waiting for their food wants the update.

   </details>

4. <!-- q: mcq id="5075eebd" -->
   Both SMS providers fail for an order update. What should the platform do?

   - [ ] tell the order service the order failed
   - [x] still send the other channels, and keep the SMS for a retry job with backoff, giving up once it no longer matters
   - [ ] retry in a tight loop until it works
   - [ ] drop it silently

   <details><summary>Answer</summary>

   A notification failing must not fail the order. Retry with backoff and a deadline, and alert if failures pile up.

   </details>

5. <!-- q: open id="63ebf928" -->
   Customers complain about getting the same "your order is on its way" text two or three times. Dedup is in place. Give two ways duplicates can still happen, and how you'd fix each.

   <details><summary>Answer</summary>

   The events themselves are different: the order service publishes a new event (with a new id) each time it retries a failed publish, or two services both emit "on its way" for the same order. Fix by giving events stable ids derived from what happened (`order:512:dispatched`), so a retry has the same id, and by making one service the owner of each event kind. Or dedup memory is per copy: with three copies of the platform, each remembers only what it handled, so a redelivery to another copy is "new". Fix with shared dedup state (Redis `SET NX` with a 24-hour expiry, or a unique index) checked before sending. A third, provider-side cause: a timeout on the SMS request that actually succeeded, retried; pass an idempotency key to the provider if it supports one, or accept the rare duplicate and log it.

   </details>

## Before moving on
<!-- bite: 5fdae81f-d79d-42fe-b371-88a9c4c5025f -->

Promos released at 07:00, retries, reconciliation every night: all of these are jobs that must run on a schedule, once, even with several copies of every service running. [[backend/16-build-real-systems/04-a-distributed-job-scheduler/index|A Distributed Job Scheduler]] builds the thing that runs them.

## Related
<!-- bite: 62491939-8afa-4002-a101-71e890476ec6 -->

- [[backend/11-system-design/08-event-driven-architecture-1/index|Event-Driven Architecture 1]]: services announcing events.
- [[backend/14-production-engineering/05-chaos-testing/index|Chaos Testing]]: breakers for providers.
- [[backend/15-testing-and-hardening/04-testing-a-backend-2/index|Testing a Backend 2]]: Lagos time and injected clocks.

## About this lesson
<!-- bite: c857768f-9bfe-41b9-8aa5-519b58c8b78c -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 16.
- **Checked (once run):** the lab runs the notifier with fake providers and a fake clock and asserts: Ada's order update goes by push only and Bola's by SMS and push; at 23:00 Lagos an order update is sent and a promo deferred, released 0 at night and 1 at 07:05; one event sent twice gives "sent", "duplicate" and 2 deliveries; of 8 promos in a day 5 are sent, and all 8 order updates are; with `sms-a` down the SMS goes via `sms-b`, and with both down it's recorded as failed. The design exercise is the learner's own and isn't in the lab.
