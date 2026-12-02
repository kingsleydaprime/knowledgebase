---
id: 0a4949ab-bda0-436a-8505-1cda86ec3b8d
---

# Distributed Tracing: One Request Across Every Service

**A trace follows one request through every service it touches: each service records its steps as spans carrying the same trace id, passed along in the `traceparent` header, so a slow or failed request can be drawn as one timeline that shows where its time went.**

## What a trace is
<!-- bite: b400d413-ac90-4cae-8461-ee6e1edd3ee2 -->

[[backend/14-production-engineering/02-observability-2/index|Observability 2]] showed the p99 of an order is 750 ms. An order touches the gateway, the orders service, its database and the payments service, which calls a card provider. Which one took the time? Each service's logs and metrics only see their own part.

A **trace** is one request's whole journey. Each step is a **span**: a name, a service, a start and an end, and the id of the span that called it. Every span in one request shares a **trace id**. When a service calls another, it sends the trace id and its own span id in the **`traceparent`** header, a W3C standard, so the next service's spans join the same trace. A tracing backend (Jaeger, Tempo, or a vendor) collects the spans and draws them as a timeline.

In production you'd use **OpenTelemetry**, which does all of this for most libraries without code. This lesson writes a small tracer by hand, so the parts are visible, then breaks it two ways.

## Before you start
<!-- bite: 8d382e30-23d5-46eb-89cc-9f1b20ef7684 -->

You should have finished [[backend/14-production-engineering/02-observability-2/index|Observability 2]] and [[backend/12-microservices/02-service-boundaries-2/index|Service Boundaries 2]].

After this lesson you will be able to:

1. Explain traces, spans and how a trace crosses services.
2. Pass trace context in the `traceparent` header and continue it on the other side.
3. Find the step that made a request slow.
4. Sample traces so whole traces are kept, never halves.

## Where we stopped
<!-- bite: c2f40359-0576-4957-9fa3-1427bf34a910 -->

Each service logs with a request id and counts with metrics. Today `trace.ts` adds spans, the `traceparent` header, sampling and `slowestStep`. The lab runs a gateway, orders and payments as servers in one process; payments' card provider takes 400 ms.

## Think of it like this
<!-- bite: 4a6770e0-0f88-45ba-b6b7-8986cde7bcc9 -->

An order goes from the counter to the kitchen to the cashier. Each of them writes down when they started and finished their part, on a slip that travels with the order. The slip has the order's number, and each person writes who handed it to them.

At closing, Mama Put lays out the slips for order 42 in time order. The counter took a minute, the kitchen ten, and the cashier forty: the card machine was slow. Without the slips, she'd only know order 42 took an hour.

If one of them forgets to pass the slip on, the next starts a fresh slip with no number, and order 42's story ends at the kitchen.

**Where the picture stops working.** Writing slips for every order is a lot of paper. Mama Put keeps one order in ten, but always all the slips of an order or none, never half.

## Terms used in this lesson
<!-- bite: e0630143-2445-454a-bd4e-9860284212ce -->

1. **Trace**: This is the record of one request's path through every service, made of spans sharing a trace id.
2. **Span**: This is one timed step in one service, with a name, a start, an end and its parent span.
3. **Context propagation**: This is passing the trace id and parent span id from one service to the next, here in a header.
4. **`traceparent`**: This is the W3C header that carries trace context: version, trace id, parent span id and a sampled flag.
5. **Sampling**: This is keeping only some traces, decided once at the start and followed by every service.
6. **OpenTelemetry**: This is the standard set of libraries and formats for producing traces, metrics and logs.

## Step 1: the tracer
<!-- bite: 09ff5595-41ef-4126-97b0-ced1cb636044 -->

Create `trace.ts`:

```ts
import { randomBytes } from "node:crypto";

// One timed step of a request, in one service. Spans with the same traceId are one request's whole journey;
// parentId says which span called this one.
export type Span = { traceId: string; spanId: string; parentId: string | null; service: string; name: string;
                     start: number; end: number; sampled: boolean };

const hex = (bytes: number) => randomBytes(bytes).toString("hex");

// Where finished spans go. In production an OpenTelemetry exporter sends them to Jaeger, Tempo or a vendor.
export const collected: Span[] = [];

// W3C Trace Context: "00-<trace id, 32 hex>-<parent span id, 16 hex>-<flags: 01 sampled, 00 not>".
export const traceparent = (s: Span) => `00-${s.traceId}-${s.spanId}-${s.sampled ? "01" : "00"}`;
export function parseTraceparent(h: string | null | undefined) {
  const m = /^00-([0-9a-f]{32})-([0-9a-f]{16})-0([01])$/.exec(h ?? "");
  return m ? { traceId: m[1], parentId: m[2], sampled: m[3] === "1" } : null;
}

// Keep 1 trace in `every`, decided once, from the trace id, by the first service. Every later service follows
// the sampled flag in the header, so a trace is kept whole or not at all.
export const sampleFor = (traceId: string, every: number) => parseInt(traceId.slice(0, 8), 16) % every === 0;

// Start a span: a child of `parent` (a span in this service, or one parsed from an incoming header), or the
// root of a new trace. `run` does the work; the span ends when it finishes, even if it throws.
export async function span<T>(service: string, name: string,
                              parent: { traceId: string; spanId?: string; parentId?: string; sampled: boolean } | null,
                              run: (s: Span) => Promise<T>, every = 1): Promise<T> {
  const traceId = parent?.traceId ?? hex(16);
  const s: Span = { traceId, spanId: hex(8), parentId: parent ? (parent.spanId ?? parent.parentId ?? null) : null,
                    service, name, start: performance.now(), end: 0, sampled: parent ? parent.sampled : sampleFor(traceId, every) };
  try {
    return await run(s);
  } finally {
    s.end = performance.now();
    if (s.sampled) collected.push(s);
  }
}

// The span in a trace whose own time, not counting its children, is the longest: usually where to look first.
export function slowestStep(trace: Span[]) {
  const self = (s: Span) => (s.end - s.start) -
    trace.filter((c) => c.parentId === s.spanId).reduce((t, c) => t + (c.end - c.start), 0);
  return [...trace].sort((a, b) => self(b) - self(a))[0];
}
```

1. **`span`** starts a span as a child of a parent, either a span in the same service or one parsed from a header, or as a new trace's root. It ends the span even if the work throws.
2. **`traceparent`** and **`parseTraceparent`** write and read the header.
3. **`sampleFor`** decides from the trace id, so the decision is the same wherever it's made.
4. **`slowestStep`** works out each span's own time, its length minus its children's, and returns the largest.

**Done when** `trace.ts` exists.

## Step 2: one order, one trace
<!-- bite: deb9536c-a4e1-4357-94b5-b3c3b84c173c -->

Place an order through the gateway and look at the collected spans.

<details><summary>What you should see</summary>

7 spans from 3 services, one trace id, one root (the gateway's `POST /orders`), and every other span's parent among them. Drawn by start time and nested by parent, that's the waterfall a tracing UI shows.

</details>

![One order's trace as a waterfall: the gateway's request contains the login check and the call to orders; orders' request contains the INSERT and the call to payments; payments' request contains the 400 ms card provider charge](../../images/bo-trace.svg)

**Done when** you've seen one trace id and no orphans.

## Step 3: the slow step
<!-- bite: e5c3b78a-3c26-4aa8-9e09-be84d215c5a3 -->

Run `slowestStep` on the trace.

<details><summary>What you should see</summary>

payments' "card provider charge", at about 400 ms. Every span above it is long too, because they contain it, which is why the useful measure is each span's own time. The fix lies in payments: a timeout, a faster provider, or answering the customer before the charge completes. A trace turns "orders are slow" into "this call, in this service".

</details>

**Done when** the slowest step was the card provider.

## Step 4: a service that drops the header
<!-- bite: c80aedff-27c6-4ed4-9e6b-68c716b9d9e4 -->

Make orders call payments without passing `traceparent`, and count the traces for one order.

<details><summary>What you should see</summary>

2 traces: one with the gateway and orders, one starting in payments with no parent. In a tracing UI, the order seems to end at orders, and payments has a stream of traces with no cause. Every hop has to propagate: HTTP clients, message producers (put `traceparent` in the message headers, for section 10's brokers), and job queues. OpenTelemetry's instrumentation does this for common libraries; your own clients need checking.

</details>

**Done when** you've seen the trace split in two.

## Step 5: sampling
<!-- bite: d2a7adf9-4520-423c-9b71-b88afea3453d -->

Send 100 orders through a gateway that samples 1 in 10, and count the traces kept and their sizes.

<details><summary>What you should see</summary>

About 10 traces, and every one has all 7 spans. The gateway decided and set the sampled flag in `traceparent`; orders and payments followed it. If each service decided for itself, you'd keep gateway spans for some orders and payments spans for others, and few traces would be complete. Many teams also keep every trace that ended in an error, decided at the end ("tail sampling") by the collector.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py distributed-tracing/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** every kept trace had all 7 spans.

## Step 6: your turn
<!-- bite: da4f5f56-ba24-4fb5-9898-1d0c4d8a143f -->

On your own, without the lab: section 10's job worker sends the order text after the request has finished. Work out how its spans can join the order's trace, and whether they should.

<details><summary>What you should see</summary>

Store the `traceparent` of the span that added the job in the job row (or a message's headers), and have the worker start its span from it. The worker's span then appears in the order's trace, starting after the request ended. Whether it should: for "why did this customer's text arrive late?", yes, it's the most useful view. For long-running or batch work, a span much later than its parent makes the trace hard to read, so OpenTelemetry also offers **span links**: a new trace for the job, linked to the order's trace instead of nested in it. Either way, log the job with the order's trace id.

</details>

**Done when** you can say how the job's span finds its parent.

## Check your understanding
<!-- bite: 97291bac-5c50-455f-a052-0a470550273a -->

Try each one before you open the answer.

1. <!-- q: mcq id="d3be32f7" -->
   How do spans in different services end up in the same trace?

   - [ ] they're matched by time afterwards
   - [x] each service passes the trace id and its span id to the next in the `traceparent` header, and the next continues from it
   - [ ] the tracing backend guesses from service names
   - [ ] they share a database

   <details><summary>Answer</summary>

   Context propagation is the whole trick. One hop without it splits the trace.

   </details>

2. <!-- q: exact id="0270d705" answer="32" -->
   How many hex characters long is the trace id in a `traceparent` header?

   <details><summary>Answer</summary>

   32: 16 bytes written as hex. The parent span id is 16 hex characters.

   </details>

3. <!-- q: mcq id="8205e44a" -->
   A span of 600 ms contains two child spans of 250 ms each. How much of its time is its own?

   - [ ] 600 ms
   - [x] 100 ms
   - [ ] 350 ms
   - [ ] 0 ms

   <details><summary>Answer</summary>

   600 − 250 − 250 = 100 ms. Own time points at the step that's slow itself, not just one that contains slow steps.

   </details>

4. <!-- q: mcq id="8279fa7e" -->
   Why must the sampling decision be made once and passed on, rather than by each service?

   - [ ] to save CPU
   - [x] so a trace is kept whole: if services decided separately, most kept traces would be missing parts
   - [ ] the W3C requires it
   - [ ] so errors are always kept

   <details><summary>Answer</summary>

   Three services each keeping 1 in 10 on their own would keep all three parts of only about 1 trace in 1,000.

   </details>

5. <!-- q: open id="8b0e6b65" -->
   Mama Put's p99 for orders jumped from 400 ms to 2 seconds after Tuesday's deploy. Describe how you'd use metrics, traces and logs together to find the cause, in order.

   <details><summary>Answer</summary>

   Metrics first: confirm the jump on the order route's duration histogram, check which services' p99s rose at the same time and whether error rates moved, and line it up with the deploy time. Then traces: pick a few slow traces from after the deploy (most UIs filter by duration) and compare them with traces from before; look for the span whose own time grew, or a new span, such as an extra database query or a call that used to be cached. Then logs: take that trace's id and read the service's lines for it, which hold the details a span doesn't, such as the query text, the cache miss, or the error that was retried. Metrics say when and how much, traces say where, logs say why.

   </details>

## Before moving on
<!-- bite: fb34fe2d-e881-4451-87c8-6c17fb172125 -->

Logs, metrics and traces tell you what the service is doing. They don't say whether that's good enough. Is a 3% error rate a crisis or a normal Tuesday? [[backend/14-production-engineering/04-slos-and-slis/index|SLOs and SLIs]] sets a target, works out how much failure it allows, and alerts only when that allowance is being spent too fast.

## Related
<!-- bite: bd321be3-8477-479d-8ae7-db192c9c3dfc -->

- [[backend/14-production-engineering/01-observability-1/index|Observability 1]]: request ids, which a trace id can replace.
- [[backend/12-microservices/02-service-boundaries-2/index|Service Boundaries 2]]: call depth, which a trace draws.
- [[devops/07-observability/02-the-observability-stack|The Observability Stack]]: OpenTelemetry, Jaeger and Tempo.

## About this lesson
<!-- bite: ce8abab8-39af-4f2b-9ce2-a2cf491ef038 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 14.
- **Checked (once run):** the lab runs a gateway, orders and payments as servers in the test process and asserts: one order gives 7 spans in 3 services with one trace id, one root and no orphans; `slowestStep` is "card provider charge" at 400 ms or more; without propagation from orders to payments, one order gives 2 trace ids; 100 orders sampled 1 in 10 keep between 2 and 25 traces, each with 7 spans; the header matches the W3C shape. "About 10 traces" is worked out, not measured. Step 6 is the learner's own and isn't in the lab.
