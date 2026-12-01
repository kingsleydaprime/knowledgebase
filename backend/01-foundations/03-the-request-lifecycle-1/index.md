---
id: 01ea2f2c-e07a-4118-9f9a-03451ca2cce9
---

# The Request Lifecycle 1: Nine Stages and the Onion

**The request lifecycle is the list of stages a backend takes every request through, from the moment its bytes arrive to the moment the answer leaves.**

## What the request lifecycle is
<!-- bite: f501c7b1-d954-458c-b74b-752b0b617fc8 -->

In [[backend/01-foundations/02-http-servers/index|HTTP Servers]] a request went through middleware, a router and a handler. That was the short version. A real backend has nine stages, and every framework has the same nine, only with different names. Learn them once and you can find your way around Express, NestJS, Django or Spring in an afternoon.

This lesson names the nine stages and builds the "onion" that runs them, where every layer acts on the way in and again on the way out. The next two lessons go stage by stage.

## Before you start
<!-- bite: 4de11397-ca10-4b54-97c1-57172b5e6aa4 -->

You should have finished [[backend/01-foundations/02-http-servers/index|HTTP Servers]], and be able to write `async` functions and `await` a promise in TypeScript.

After this lesson you will be able to:

1. Name the nine stages of a request in order, and say which doubt each early stage removes.
2. Write middleware as an onion with `await next()`, and predict the order things run in.
3. Predict what runs, and what's skipped, when the handler throws.

## The kid version first
<!-- bite: 0e803ead-3925-4d69-997d-65304cfb9a22 -->

A letter arrives at a big office. Before it reaches the person who answers it, it passes a row of desks: security (are you allowed in?), the mailroom (which department?), a clerk (is the form filled in properly?), and then **the person who actually answers**. On the way out, the reply passes a desk that puts it in an envelope and stamps it.

Every backend framework is that corridor of desks. The desks are **middleware**; the person at the end is the **handler**.

**Where the analogy stops working.** In an office, each desk is passed once, going in. Middleware is passed twice: once on the way in and again, in reverse order, on the way out. That's how one piece of code can start a timer before the handler and stop it after. And in an office, swapping two desks changes little. In a backend, swapping two pieces of middleware can let attackers guess passwords for free, or break every browser while every test you run with `curl` still passes. That's lesson 3.

## Why this exists
<!-- bite: 6669ad03-f8d2-44fc-b10f-26edaa9c4d8b -->

Mama Put's API works in every test the team runs with `curl`. Then four things happen in one week:

1. The new web app can't place orders, although the same request works from Postman.
2. Ada notices that `GET /me` returns her password hash.
3. Bola reads Ada's order by changing `o2` to `o1` in the address.
4. The metrics server falls over, because a dashboard keyed by address now has a million lines, one per order.

None of these is about jollof, plates or prices, the actual business. Each is one stage of the lifecycle done wrong, or done in the wrong order. These three lessons fix all four.

## Terms used in this lesson
<!-- bite: fa8ecf05-82bf-4c31-a596-219c6e3c767c -->

1. **Middleware**: This is a function that runs for a request before (and usually after) the handler, doing one job such as logging or authentication, and passing the request on with `next()`.
2. **Handler**: This is the function that does the one thing a route is for, such as placing an order.
3. **Authentication**: This is working out who the caller is, from a session cookie or a token. It's often shortened to **authn**.
4. **Authorisation**: This is deciding whether that caller may do this particular thing to this particular record. It's often shortened to **authz**.
5. **Validation**: This is checking that the input is the right shape before anything uses it.
6. **Serialisation**: This is turning the backend's own objects into the bytes of the response, usually JSON.
7. **Context**: This is one object, made fresh for each request, that every stage reads and writes: the method, the path, who the caller is, the status and body of the answer. Express calls it `req` and `res`; Koa calls it `ctx`.

## The nine stages
<!-- bite: 6178a46a-ab8d-4110-b47d-c5773fba9333 -->

Here they are, in the order a request meets them:

1. **Accept and parse.** The server accepts the connection and turns bytes into a request. Size limits on headers and body live here, and they're a security control: a server that will read a 2 GB body will be sent one.
2. **Global middleware.** This runs for every request: give the request an id, then CORS, rate limiting, reading the body, compression.
3. **Routing.** Match the method and path to a handler, and pull out the path parameters.
4. **Authentication, then authorisation.** Who are you? Then: may you do this, to this record?
5. **Validation.** Turn the untrusted body into a typed value, or refuse it.
## The nine stages: the handler and the way out
<!-- bite: 18d628dd-037d-47fa-a565-6f1b52d2cae7 -->

The last four stages do the work and shape what leaves.

6. **The handler.** The only stage about *your product*. The other eight are plumbing. → [[backend/04-structuring-a-backend/01-layers-controllers-services-repositories/index|layers]]
7. **Serialisation.** Turn the result into a response, through an explicit list of the fields that may leave.
8. **Error mapping.** Turn whatever went wrong into a status code, in one place.
9. **Response middleware.** Headers, the access log, metrics.

## A funnel of decreasing distrust
<!-- bite: 6a6ca70c-53c5-474b-be8f-1383105ce9ea -->

Look at the first five stages again. At stage 1 you trust nothing: these are bytes from a stranger. Each stage removes one doubt. Is it well-formed? Who are you? May you? Is the input right? By stage 6, the handler works on checked, typed data, and can think about jollof instead of attackers.

![The nine stages as a funnel: accept and parse, global middleware, routing, authentication then authorisation, and validation narrow down from trust nothing to typed, trusted data at the handler; serialisation, error mapping and response middleware shape what leaves](../../images/bf-nine-stages.svg)

**When a backend feels tangled, the funnel is usually out of order**: validation after the handler has already used the input, authorisation hidden inside one controller, error handling spread across forty `catch` blocks.

But how do nine stages actually run, one inside the next? That's the onion.

## Middleware is an onion, not a queue
<!-- bite: b9183244-321c-49ae-a9f4-79307b2efac0 -->

In [[backend/01-foundations/02-http-servers/index|HTTP Servers]], `next()` was a plain function: it started the next desk and returned. So a middleware could only act on the way in. Here, `next()` returns a promise that finishes when **everything inside has finished**. Code before `await next()` runs on the way in; code after it runs on the way out:

```ts
const timing: Middleware = async (ctx, next) => {
  const start = performance.now(); // on the way in
  await next();                     // everything inside: other middleware, then the handler
  record(performance.now() - start); // on the way out
};
```

This is Koa's middleware, ASP.NET Core's pipeline and Go's `func(http.Handler) http.Handler` wrappers. One function, `compose`, is the whole mechanism.

## Step 1: compose
<!-- bite: 1a900535-8985-4eac-a407-923219c464b1 -->

Create `server/onion.ts`:

```ts
// The onion that every framework's middleware chain is: each middleware gets `next`, which runs everything inside it.
// Code before `await next()` runs on the way in, code after it on the way out.
export type Next = () => Promise<void>;
export type Middleware<C> = (ctx: C, next: Next) => Promise<void>;

export function compose<C>(stack: Middleware<C>[]): (ctx: C) => Promise<void> {
  return (ctx) => {
    let last = -1;
    const run = async (i: number): Promise<void> => {
      if (i <= last) throw new Error("next() called twice");
      last = i;
      if (i < stack.length) await stack[i](ctx, () => run(i + 1));
    };
    return run(0);
  };
}

// The smallest context: a list each layer writes to, so we can see the order things ran in.
export type Traced = { trace: string[] };

// A layer that says when it goes in and when it comes out.
export const layer = (name: string): Middleware<Traced> => async (ctx, next) => {
  ctx.trace.push(`${name} in`);
  await next();
  ctx.trace.push(`${name} out`); // skipped if anything inside throws
};

// A timer that records every request, failures too, because it stops the clock in a `finally`.
export const timing = (durations: number[]): Middleware<Traced> => async (ctx, next) => {
  const start = performance.now();
  try {
    await next();
  } finally {
    durations.push(performance.now() - start);
    ctx.trace.push("timing out (finally)");
  }
};

// Catches whatever is thrown inside it and writes it down instead.
export const catcher: Middleware<Traced> = async (ctx, next) => {
  try {
    await next();
  } catch (err) {
    ctx.trace.push(`caught: ${(err as Error).message}`);
  }
};
```

`compose` takes the list of middleware and returns one function. `run(i)` calls middleware `i`, and hands it `() => run(i + 1)` as its `next`. So middleware 0 calls `next`, which runs middleware 1, which calls its `next`, which runs middleware 2, and so on. They're **nested function calls**, and that's why the first one in is the last one out. The `last` counter catches a middleware that calls `next()` twice, which would run everything inside it twice.

**Done when** `server/onion.ts` exists.

## Step 2: the trace
<!-- bite: f5e2dcc9-a045-49b0-bd04-30b32bfbe61e -->

The stack is `[layer("timing"), layer("auth"), handler]`. Each `layer` writes `"<name> in"`, awaits `next()`, then writes `"<name> out"`. The handler writes `"handler"`. Predict the trace.

<details><summary>What you should see</summary>

`timing in → auth in → handler → auth out → timing out`. The first in is the last out, like nested function calls, because that's exactly what they are.

</details>

![Nested boxes, timing around auth around the handler, with the trace beside them: timing in, auth in, handler, auth out, timing out](../../images/bf-onion.svg)

**Done when** the first test passes.

## Step 3: when the handler throws
<!-- bite: 5eb70bdd-359f-4082-b086-93414552812b -->

Now the stack is `[catcher, timing, layer("auth"), boom, handler]`. `catcher` wraps `next()` in `try`/`catch`. `timing` stops its clock in a `finally`. `auth` writes "auth out" after `await next()`, with no `try`. `boom` throws. Predict the trace.

<details><summary>What you should see</summary>

`auth in → timing out (finally) → caught: boom`. The throw skips the handler (the rest of the way in), and skips `auth`'s line after `await next()`, which is never reached. `timing`'s `finally` still runs, so the failed request is still timed, and `catcher` catches.

</details>

![Nested boxes, catcher around timing around auth around a handler that throws boom, with the trace: auth in, boom thrown, auth out skipped because there is no finally, timing out in its finally, caught boom](../../images/bf-onion-throw.svg)

## Two rules from the throw
<!-- bite: f0b332df-0b19-4041-953c-9820e2d0e487 -->

So two rules come out of this:

1. **The error handler goes outermost**, so it wraps everything that can throw.
2. **Anything that must run on failure uses `finally`.** Code after `await next()` without one silently doesn't run when something fails. Metrics that skip every failed request look wonderful, and lie.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py the-request-lifecycle-1/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** all four tests pass, including the one where nothing catches and the error escapes the whole stack.

## Three consequences of the onion
<!-- bite: 638b8aa1-e85b-4bf6-9231-53eeace70213 -->

1. **Order matters enormously.** Each layer sees only what the layers outside it have already done. [[backend/01-foundations/05-the-request-lifecycle-3/index|Lesson 3]] has three worked examples.
2. **An error unwinds outward through every layer**, so only `finally` and `catch` blocks run on the way out.
3. **Global middleware runs on every request, including the health check.** Slow global middleware is a tax on all traffic.

## Check your understanding
<!-- bite: d3d1cb5b-c327-43d8-a157-c9c58b8bca93 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ee94761e" -->
   A stack is `[A, B, C]`, where each one writes "in", awaits `next()`, then writes "out", and C is last. What does B write second?

   - [ ] "B out", before C runs
   - [x] "B out", after C has finished
   - [ ] nothing: B only runs on the way in
   - [ ] "B in" again

   <details><summary>Answer</summary>

   B's `await next()` runs C completely first. Then B writes "B out", and then A writes "A out".

   </details>

2. <!-- q: exact id="81ad7520" answer="validation" accept="5|stage 5|validate" -->
   Which stage turns an untrusted request body into a typed value, or refuses it? Give its name.

   <details><summary>Answer</summary>

   Validation, stage 5. It comes after authentication and authorisation, and before the handler.

   </details>

3. <!-- q: mcq id="539c15a8" -->
   A stack is `[metrics, errors, auth, handler]`. `metrics` records the status after `await next()`, with no `finally`. `errors` catches anything thrown and sets a 500. The handler throws. Does `metrics` record the request?

   - [x] yes, with status 500, because `errors` caught the throw inside it
   - [ ] no, because the handler threw
   - [ ] yes, with status 200
   - [ ] only if `auth` has a `finally`

   <details><summary>Answer</summary>

   The throw stops at `errors`, which turns it into a 500 and returns normally. So `metrics`' `await next()` finishes without throwing, and the line after it runs. Put `metrics` inside `errors` instead and it would miss the failure.

   </details>

4. <!-- q: gap id="fb97bc1e" answers="outermost|first|outside;finally" -->
   The error handler goes ___ in the stack, and code that must run even when something fails goes in a ___ block.

   <details><summary>Answer</summary>

   Outermost; `finally`.

   </details>

5. <!-- q: open id="f0457b65" -->
   A team's dashboard says their API has never returned a 500, but customers report errors every day. Their stack is `[errors, metrics, auth, router]`, and `metrics` records the status on the line after `await next()`, with no `finally`. Explain what's going on and how to fix it.

   <details><summary>Answer</summary>

   When a handler throws, the error unwinds through `metrics` on its way out to `errors`, and the line after `await next()` is skipped. So failures are never recorded: only successful requests reach that line, and the dashboard shows only successes. The fix: move `metrics` outside `errors`, so the error has already become a 500 when `metrics` reads the status, and record in a `finally` so nothing can skip it.

   </details>

## Your turn
<!-- bite: 6f2d23b3-32de-45a6-9415-5f747dbc1e72 -->

On your own, without the lab: write a middleware `deadline(ms)` that fails a request with a "too slow" error if everything inside it takes longer than `ms`. Use it in a stack with `catcher` outside it and a handler that waits 200 ms, and a deadline of 100 ms.

<details><summary>What you should see</summary>

`deadline` races `next()` against a timer: `await Promise.race([next(), new Promise((_, reject) => setTimeout(() => reject(new Error("too slow")), ms))])`. The catcher writes "caught: too slow" after about 100 ms. One catch: the handler is still running in the background, because a promise can't be cancelled. Real frameworks pass an `AbortSignal` in the context so the handler can stop its own work; clear the timer in a `finally` too, or it keeps the process alive.

</details>

**Done when** the trace says "caught: too slow" and the test finishes in well under 200 ms.

## Before moving on
<!-- bite: 0e7a75a0-94d8-4245-ae50-570435bcfdd3 -->

You can name the nine stages in order, write `compose`, and predict the trace of an onion with and without a throw.

The onion says *how* stages run. But three of Mama Put's four bad weeks (the password hash, Bola reading Ada's order, and an error page that tells attackers too much) happen inside stages 4, 5, 7 and 8. [[backend/01-foundations/04-the-request-lifecycle-2/index|The Request Lifecycle 2]] makes those stages honest.

## Related
<!-- bite: 912a42a9-3e7a-4c25-892c-297b832947b3 -->

- [[backend/01-foundations/02-http-servers/index|HTTP Servers]]: the layer underneath.
- [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|Runtime and Concurrency Models 1]]: how stage 6 actually runs, and what blocks it.
- [[backend/04-structuring-a-backend/01-layers-controllers-services-repositories/index|Layers]]: what stage 6 looks like inside.

## About this lesson
<!-- bite: 95b1723a-c4f4-433f-8604-1d61700129e6 -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet". Its `compose` is the one from the earlier lab, which was run and passed.
- **Level:** beginner to intermediate. Backend section 01, part 1 of 3 on the request lifecycle.
- **Checked (once run):** the lab asserts the trace `timing in, auth in, handler, auth out, timing out`; with a throw, `auth in, timing out (finally), caught: boom`, and the failed request still timed; an error with nothing to catch it escapes the stack; and `next()` called twice is refused.
- **History:** split on 2026-12-01 from the August 2026 lesson "The Request Lifecycle" (about 7,900 words), which kept its id here; parts 2 and 3 took its sections on stages 4 to 9.
