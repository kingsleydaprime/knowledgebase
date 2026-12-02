---
id: 6e401394-781b-4695-8272-cced74162e20
---

# Observability 1: Logs You Can Search

**A log is only useful if you can find the lines about one request among millions: structured logs write each line as fields, and a request id on every line ties together everything that happened to one request, even when hundreds run at once.**

## What observability is
<!-- bite: a8093c45-56e4-4ed3-863e-cbf57dd12ece -->

Once Mama Put is live, the question changes from "does it work?" to "what is it doing right now, and what happened to Ada's order at 12:41?" **Observability** is being able to answer questions like that from what the system records about itself, without adding code and redeploying first. It rests on three kinds of record: **logs** (what happened, line by line), **metrics** (counts and timings, added up), and **traces** (one request's path through every service).

This lesson is about logs. A server handling 100 orders at once writes their lines interleaved: "order received", "price looked up", "order received", "payment taken"… Plain text lines can't be sorted back into requests. **Structured logs** write each line as JSON with named fields, and a **request id** on every line of a request means one filter returns its whole story, in order.

## Before you start
<!-- bite: ce086806-cca8-42af-8db1-df688b9a14d0 -->

You should have finished [[backend/13-cloud-and-infrastructure/index|section 13, Cloud and Infrastructure]]. [[devops/07-observability/index|Observability]] in the DevOps subject covers the tools that collect and search logs.

After this lesson you will be able to:

1. Say what logs, metrics and traces each answer.
2. Write structured log lines with a request id on every line of a request.
3. Pass a request id in from the caller and back out in the answer.
4. Use log levels, and keep secrets out of logs.

## Where we stopped
<!-- bite: db1b30ed-47b3-4441-893f-0a7d510be086 -->

Mama Put runs on Kubernetes, and its pods print whatever `console.log` was given. Today we start `ops/` with `log.ts`: a structured logger, and a wrapper that gives every request an id and a "request finished" line. The lab sends 100 orders at once, one of them slow.

## Think of it like this
<!-- bite: 7dcf2d17-5bbe-4fd1-a135-9812e792acb0 -->

Mama Put's cooks shout what they're doing, and a boy writes it all down: "rice on", "chicken in", "plate out", "rice on". At the end of the day a customer complains her order took an hour. The boy's book is full of "plate out", and none of them say whose.

So every order now gets a number on a ticket, and the cooks shout the number with everything: "order 42: rice on". The boy writes it down. To find out what happened to order 42, Mama Put reads only the lines that start "42".

**Where the picture stops working.** The cooks also used to shout the customer's card number when taking payment, and the boy wrote that down too. Some things must never go in the book.

## Terms used in this lesson
<!-- bite: 942a0e42-3fb5-4259-9445-b9c2e0bdcbad -->

1. **Observability**: This is being able to answer new questions about a running system from what it records: logs, metrics and traces.
2. **Structured log**: This is a log line written as named fields, usually JSON, instead of free text.
3. **Request id**: This is a unique id given to one request and put on every log line about it. Often called a correlation id.
4. **Log level**: This is how serious a line is: `debug`, `info`, `warn` or `error`. A service is set to write only lines at or above one level.
5. **Redaction**: This is replacing sensitive values, such as tokens and card numbers, before they're written.

## Step 1: the logger
<!-- bite: 04c8de9a-6cee-4d7e-8a95-2986f4e87867 -->

Create `log.ts`:

```ts
import { randomUUID } from "node:crypto";
import { createServer, type IncomingMessage, type ServerResponse } from "node:http";

const LEVELS = { debug: 10, info: 20, warn: 30, error: 40 } as const;
type Level = keyof typeof LEVELS;
// Keys whose values must never reach a log, at any depth.
const SECRET = /^(authorization|cookie|password|token|card(_?number)?|cvv|secret)$/i;

function redact(v: unknown): unknown {
  if (Array.isArray(v)) return v.map(redact);
  if (v && typeof v === "object") {
    return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, SECRET.test(k) ? "[redacted]" : redact(x)]));
  }
  return v;
}

// A structured logger: every line is one JSON object with a time, a level, a message and fields. `child`
// adds fields to every line it writes, which is how each request's lines all carry its request id.
export function logger(write: (line: string) => void, min: Level = "info", fields: Record<string, unknown> = {}) {
  const log = (level: Level, msg: string, extra: Record<string, unknown> = {}) => {
    if (LEVELS[level] < LEVELS[min]) return;
    write(JSON.stringify({ time: new Date().toISOString(), level, msg, ...(redact({ ...fields, ...extra }) as object) }));
  };
  return {
    debug: (m: string, x?: Record<string, unknown>) => log("debug", m, x),
    info: (m: string, x?: Record<string, unknown>) => log("info", m, x),
    warn: (m: string, x?: Record<string, unknown>) => log("warn", m, x),
    error: (m: string, x?: Record<string, unknown>) => log("error", m, x),
    child: (more: Record<string, unknown>) => logger(write, min, { ...fields, ...more }),
  };
}
export type Logger = ReturnType<typeof logger>;

// Wrap a handler so each request gets a request id (the caller's x-request-id if it sent one), a logger that
// stamps that id on every line, one "request finished" line with status and duration, and the id in the answer.
export function withRequestLog(base: Logger, handle: (req: IncomingMessage, res: ServerResponse, log: Logger) => Promise<void>) {
  return createServer(async (req, res) => {
    const id = String(req.headers["x-request-id"] ?? randomUUID());
    const log = base.child({ request_id: id, method: req.method, path: req.url });
    const start = performance.now();
    res.setHeader("x-request-id", id);
    try {
      await handle(req, res, log);
    } catch (e) {
      log.error("request failed", { error: (e as Error).message });
      res.statusCode = 500;
      res.end();
    }
    log.info("request finished", { status: res.statusCode, ms: Math.round(performance.now() - start) });
  });
}
```

1. **`logger`** writes one JSON object per line, through a `write` function, so the lab can collect lines and production can send them to standard output, where Kubernetes collects them.
2. **`child`** returns a logger with extra fields on every line. Each request gets a child with its `request_id`.
3. **`redact`** replaces the values of keys that look secret, at any depth, before anything is written.
4. **`withRequestLog`** reuses an incoming `x-request-id`, so the id the gateway gave a request carries through every service, as in [[backend/12-microservices/08-api-gateways/index|API Gateways]].

**Done when** `log.ts` exists.

## Step 2: plain text, 100 orders at once
<!-- bite: 04ee44df-3da3-49cb-85c5-77f318f76e78 -->

Send 100 orders at the same time to a handler that logs each step as plain text, one of them slow at the payment step.

<details><summary>What you should see</summary>

400 lines, 100 of them saying "payment taken", none saying which order. The slow order's lines are in there somewhere, mixed with 99 others. You know it happened, and you can't find it.

</details>

**Done when** you've seen that no line names the order.

## Step 3: structured, with a request id
<!-- bite: 2e4e9920-0c6e-48eb-8352-3a12a54425cc -->

Do the same with the structured logger. Find the slowest "request finished" line and filter every line by its `request_id`.

<details><summary>What you should see</summary>

The slowest request is the 0042 order at about 300 ms, and its five lines in order: order received, price looked up, payment taken, order saved, request finished. In a real log store (Loki, CloudWatch, Elasticsearch), that's one query: `request_id = "…"`. Add the fields you'll want to search by, such as `order_id` and `customer`, the same way.

</details>

![100 orders at once: text lines interleave and can't be told apart; with a request id on every line, one filter returns the slow order's five lines in order](../../images/bo-request-id.svg)

**Done when** one filter gave the slow order's whole story.

## Step 4: an id from the caller
<!-- bite: bcf22ec6-6a84-4859-b5a8-265653e7562e -->

Send a request with `x-request-id: gw-7f3a`.

<details><summary>What you should see</summary>

The answer carries `x-request-id: gw-7f3a`, and so does the log line. When the gateway, orders and payments all reuse the same id, one search finds the request in every service's logs. The next lesson but one, tracing, takes this further.

</details>

**Done when** the id came back and was logged.

## Step 5: levels and secrets
<!-- bite: e4b3a4bb-5ab1-4904-b82b-d0591ca6d79e -->

Log 10 `debug` and 10 `info` lines at level `info`, then at `debug`. Then log a payment request with an `authorization` header and a card.

<details><summary>What you should see</summary>

10 lines at `info`, 20 at `debug`: run production at `info` and switch one service to `debug` while investigating. The payment line shows `[redacted]` where the token and the card were. A token in a log is a token anyone with log access can use, and card numbers in logs break the card industry's rules (PCI DSS). Redacting by key name is a safety net, not a plan: log what you need, not whole objects.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py observability-1/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** no secret appeared in the line.

## Step 6: your turn
<!-- bite: fd99a85f-4261-48c7-b2f8-452bfdb53edb -->

On your own, without the lab: Mama Put logs 2,000 lines a second at `info`, and the log bill is the second-biggest line on the AWS invoice. List what you'd change, without losing the lines you'd need in an incident.

<details><summary>What you should see</summary>

Drop the lines nobody reads: "request started" when "request finished" has the same fields; health check requests (thousands a day, never interesting); per-item lines inside loops. Keep one line per request with everything useful (status, duration, ids), and every `warn` and `error`. Sample the healthy successes (keep 1 in 10 `200`s, all errors). Set a retention: 14 to 30 days searchable, then archive cheaply or delete. Move counts and timings into metrics, the next lesson, which cost almost nothing per request.

</details>

**Done when** you have a smaller log plan that still answers "what happened to this order?"

## Check your understanding
<!-- bite: b91f5333-67d7-4938-a39b-d56eee17780b -->

Try each one before you open the answer.

1. <!-- q: mcq id="da00d8b5" -->
   Why can't plain text lines from concurrent requests be sorted back into requests?

   - [ ] they're written out of order
   - [x] nothing on each line says which request it belongs to, and lines from different requests interleave
   - [ ] text is slower to search
   - [ ] timestamps are missing

   <details><summary>Answer</summary>

   Concurrency interleaves lines. Without an id on each one, a line can't be tied to its request.

   </details>

2. <!-- q: exact id="68107daa" answer="5" -->
   With this lesson's logger, how many lines does one order write: its four steps plus the wrapper's own line?

   <details><summary>Answer</summary>

   4 steps + 1 "request finished" = 5, all with the same `request_id`.

   </details>

3. <!-- q: mcq id="7d834716" -->
   Why does `withRequestLog` reuse an incoming `x-request-id` instead of always making a new one?

   - [ ] to save time
   - [x] so the same id runs through the gateway and every service the request reaches, and one search finds it everywhere
   - [ ] HTTP requires it
   - [ ] to stop duplicates

   <details><summary>Answer</summary>

   A new id per service would split one request's story into several. Reusing the caller's id joins them.

   </details>

4. <!-- q: mcq id="be835e43" -->
   A developer logs the whole incoming request to debug a bug: `log.info("request", { req })`. What's the risk?

   - [ ] logs get too long
   - [x] headers and bodies carry tokens, passwords and card numbers, which end up readable by anyone with log access
   - [ ] the server slows down
   - [ ] JSON can't hold requests

   <details><summary>Answer</summary>

   Logs are copied to many places and kept for weeks. Log the fields you need; redaction catches some mistakes, not all.

   </details>

5. <!-- q: open id="cfefcaee" -->
   A customer says her order on Tuesday at about 12:40 "spun for ages and then failed". Describe, step by step, how you'd find out what happened using structured logs, and which fields you'd need to have logged.

   <details><summary>Answer</summary>

   Find her requests: search `customer` or `phone` (if logged, as an id rather than the raw number where possible) between 12:35 and 12:45 for `msg = "request finished"`, and look for one with a long `ms` and a `status` of 500 or 504. Take its `request_id` and search every service's logs for it, which gives the gateway's, orders' and payments' lines in time order. Read where the time went (the gap between "price looked up" and "payment taken", say) and the `error` line with its message. That needs, on every line: `request_id`, a timestamp, the service name and level; on the "finished" line: `status`, `ms`, `path`; on the order lines: `order_id` and a customer id; and errors logged with their message. The [[backend/14-production-engineering/03-distributed-tracing/index|Distributed Tracing]] lesson turns this search into one picture.

   </details>

## Before moving on
<!-- bite: da514d66-d4f6-4dde-8621-aee82de8a5ea -->

Logs tell you what happened to one request. They're a poor way to ask "how many orders are failing right now?" or "is checkout slower than yesterday?", which means counting millions of lines. [[backend/14-production-engineering/02-observability-2/index|Observability 2]] adds metrics: counts and timings added up as they happen.

## Related
<!-- bite: 8f1bed27-3075-4cbf-9df7-9b06efe37005 -->

- [[devops/07-observability/index|Observability]]: the stack that stores and searches logs.
- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]]: what to log when something fails.
- [[backend/12-microservices/08-api-gateways/index|API Gateways]]: where a request's id is first given.

## About this lesson
<!-- bite: 63f9a206-5659-4a3c-a786-bdb037e3de77 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 1 of 2 on observability, backend section 14.
- **Checked (once run):** the lab runs the order handler in the test process with 100 orders at once and asserts: as plain text it writes 400 lines and none names the slow order; structured, the slowest "request finished" is the 0042 order, and filtering by its `request_id` gives exactly its five lines in order; an incoming `x-request-id` is sent back and logged; 10 `debug` and 10 `info` calls write 10 lines at `info` and 20 at `debug`; a logged token and card number are replaced by `[redacted]`. Step 6 is the learner's own and isn't in the lab.
