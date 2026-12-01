---
id: ab81eb7d-b5c9-4878-aeac-a9daca477d39
---

# Dependency Injection 2: The Scope Bug and Other Ways It Goes Wrong

**The scope bug is per-request data, such as the current customer, stored on an object that every request shares, so two requests at the same moment can read each other's data.**

## What this lesson is about
<!-- bite: d4837668-6b50-4ad7-9b5b-270e36a68660 -->

[[backend/04-structuring-a-backend/07-dependency-injection-1/index|Dependency Injection 1]] built each object once and handed it to everything that needs it. That's right for a pot or an SMS sender. It's wrong for anything that belongs to one request.

This lesson reproduces that bug on purpose in Mama Put's audit log, fixes it two ways, then goes through the three other ways dependency injection goes wrong in real codebases.

## Before you start
<!-- bite: 99b635cf-c0ae-45c2-adb6-a82d1cfe6035 -->

You should have finished [[backend/04-structuring-a-backend/07-dependency-injection-1/index|Dependency Injection 1]], and know that `await` pauses a function and lets other work run. → [[backend/01-foundations/07-runtime-and-concurrency-models-2/index|Runtime and Concurrency Models 2]]

After this lesson you will be able to:

1. Reproduce the scope bug with two requests at once, and explain the order things run in.
2. Fix it by passing the data as an argument, or with `AsyncLocalStorage`, and say when to use which.
3. Spot a dependency cycle, a container used as a service locator, and an over-abstracted database.

## The kid version first
<!-- bite: 734ce033-7c7c-451d-9e41-da3bd9907f01 -->

At Mama Put's buka there's one whiteboard by the pass. A waiter writes "Table: Ada" on it, then goes to fetch a drink. While they're away, a second waiter wipes it and writes "Table: Bola". The first waiter comes back, reads the board, and carries Ada's food to Bola.

The whiteboard is a **shared object**. Writing one customer's name on it is safe only if nobody else can use it in between.

**Where the analogy stops working.** In the buka you'd notice two waiters at the board. In code it happens in milliseconds, only when two requests arrive close together, so it passes every test you run one at a time.

## Why this exists
<!-- bite: d647fdbe-4747-4192-aee9-839f5ba38e53 -->

Mama Put keeps an audit log: who looked at which order, because order details include phone numbers and addresses. The audit service is built once, in the composition root, like everything else. Someone adds a `currentUser` field to it, set at the start of each request.

It works in every test. In production, under load, the log sometimes says Bola looked at Ada's order when she didn't. An audit log that lies is worse than none.

## Terms used in this lesson
<!-- bite: d22b0b1e-60af-4d49-bb36-0b588ec3be9a -->

1. **Scope**: This is how long an object lives and who shares it. **Singleton scope** means one object for the whole app; **request scope** means a new object for each request.
2. **Interleaving**: This is two pieces of work taking turns: one runs until it awaits, then the other runs.
3. **AsyncLocalStorage**: This is a Node.js tool that keeps a value attached to one chain of asynchronous work, so two requests running at once each see their own value.
4. **Service locator**: This is code that fetches its dependencies from a global registry while it runs, such as `container.get("Sms")`, instead of being handed them.
5. **Circular dependency**: This is two classes that each need the other in their constructor, so neither can be built first.

## Step 1: the bug, on purpose
<!-- bite: 528b1f13-a6c1-4588-865d-3fd8f93f238f -->

Create `api/scope.ts`. It holds the buggy audit service and both fixes:

```ts
// Mama Put's audit log: who looked at which order. A manual composition root, and the scope bug it makes visible.
import { AsyncLocalStorage } from "node:async_hooks";

const tick = () => new Promise((resolve) => setTimeout(resolve, 5));

// ---- the dependencies ----
export type AuditLog = { entries: string[] };

// BUG: built once at startup, but holds per-request data.
export class AuditServiceWithUserField {
  log: AuditLog;
  currentUser = "nobody";
  constructor(log: AuditLog) {
    this.log = log;
  }
  setUser(user: string) {
    this.currentUser = user;
  }
  async record(action: string) {
    await tick(); // any await lets another request run in between
    this.log.entries.push(`${this.currentUser}: ${action}`);
  }
}

// FIX 1: request data is a method argument.
export class AuditService {
  log: AuditLog;
  constructor(log: AuditLog) {
    this.log = log;
  }
  async record(user: string, action: string) {
    await tick();
    this.log.entries.push(`${user}: ${action}`);
  }
}

// FIX 2: ambient per-request context, for things every layer needs (trace IDs, the current user).
export const requestContext = new AsyncLocalStorage<{ user: string }>();
export class ContextAuditService {
  log: AuditLog;
  constructor(log: AuditLog) {
    this.log = log;
  }
  async record(action: string) {
    await tick();
    this.log.entries.push(`${requestContext.getStore()?.user ?? "nobody"}: ${action}`);
  }
}

// ---- the composition root: the only place that knows concrete types ----
export function compose() {
  const log: AuditLog = { entries: [] };
  return {
    log,
    buggy: new AuditServiceWithUserField(log),
    audit: new AuditService(log),
    contextAudit: new ContextAuditService(log),
  };
}
```

`tick()` waits 5 milliseconds, standing in for a database write. Any `await` there lets another request run in between.

**Done when** `api/scope.ts` exists, and you've predicted the answer below before reading it.

## Step 2: predict, then test
<!-- bite: 61bedb59-5b53-4665-a25d-865d97cc8b2d -->

Two requests, Ada's and Bola's, arrive at the same time, and both go through the buggy service. What are the two audit entries? Predict before you look at the test.

```ts
import { test } from "node:test";
import assert from "node:assert/strict";
import { compose, requestContext } from "./scope.ts";

const report = (s: string) => console.log(`  # ${s}`);

test("BUG: a per-request field on a shared instance records the wrong user", async () => {
  const { log, buggy } = compose();
  const handle = async (user: string) => {
    buggy.setUser(user);
    await buggy.record("viewed order 7");
  };
  await Promise.all([handle("ada"), handle("bola")]); // two requests at once
  report(`buggy: ${log.entries.join(" | ")}`);
  assert.deepEqual(log.entries, ["bola: viewed order 7", "bola: viewed order 7"]);
});

test("FIX 1: pass request data as an argument", async () => {
  const { log, audit } = compose();
  await Promise.all([audit.record("ada", "viewed order 7"), audit.record("bola", "viewed order 7")]);
  assert.deepEqual(log.entries.sort(), ["ada: viewed order 7", "bola: viewed order 7"]);
});

test("FIX 2: AsyncLocalStorage gives each request its own context", async () => {
  const { log, contextAudit } = compose();
  const handle = (user: string) => requestContext.run({ user }, () => contextAudit.record("viewed order 7"));
  await Promise.all([handle("ada"), handle("bola")]);
  assert.deepEqual(log.entries.sort(), ["ada: viewed order 7", "bola: viewed order 7"]);
});
```

## Step 3: why bola twice
<!-- bite: 0476f0af-c46a-4cdb-97a4-8ffb60bf8817 -->

The first test asserts the **wrong** answer on purpose, so the bug is visible:

![Ada's request calls setUser(ada), so the shared object's currentUser is ada, then awaits. Bola's request calls setUser(bola), so currentUser becomes bola, then awaits. Ada's request resumes and writes "bola: viewed order 7"; Bola's writes "bola: viewed order 7". The log has bola twice](../../images/bl-scope-bug.svg)

**`bola` twice.** Ada's request sets the user, reaches `await`, and pauses. Bola's request sets the user to `bola` on the **same object**. When Ada's request resumes, it reads `bola`.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py dependency-injection-2/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

<details><summary>What you should see</summary>

```text
  # buggy: bola: viewed order 7 | bola: viewed order 7
ℹ tests 3
ℹ pass 3
ℹ fail 0
```

</details>

**Done when** all three tests pass, and you can explain why the first one's "wrong" answer is the one it checks for.

## Two fixes, and which to use
<!-- bite: 8bea0170-278b-40a1-90bf-e69ae3408087 -->

The second and third tests use the two fixes. Both give one entry for Ada and one for Bola:

![A table. A field on a shared service: two requests at once both write bola; use it never. A method argument, record(user, action): ada and bola, right; use it for almost everything, because it shows in the signature. AsyncLocalStorage with requestContext.run: ada and bola, right; use it for data every layer needs, such as a trace id or the tenant](../../images/bl-scope-fixes.svg)

1. **Pass it as an argument** whenever you can: `record(user, action)`. The dependency is visible in the signature, and nothing is shared.
2. **Use `AsyncLocalStorage`** for data every layer needs, which would otherwise be threaded through dozens of functions: a trace id, the current tenant.

**What NestJS does instead.** Nest can make a provider request-scoped (`@Injectable({ scope: Scope.REQUEST })`), so each request gets a new instance. It's correct, but that scope spreads to everything that injects it, and it costs a new object per request. Most Nest codebases pass the user as an argument instead.

## Where DI goes wrong 1: cycles
<!-- bite: f04f7949-82cb-424d-b6fb-3ad69517ebff -->

`OrdersService` needs `PaymentsService` to charge, and `PaymentsService` needs `OrdersService` to mark the order paid. With constructor injection, neither can be built first, and the app refuses to start. **That's correct**: it's a design problem, not a wiring one.

![Three pictures. A cycle: OrdersService needs PaymentsService, which needs OrdersService; constructor injection refuses it. Fix 1: pull the shared part out into OrderTotals, which both use. Fix 2: OrdersService calls PaymentsService, and PaymentsService sends a PaymentReceived event back instead of calling OrdersService](../../images/bl-cycle.svg)

NestJS offers `forwardRef()` to make the cycle build anyway. **`forwardRef` is a smell, not a fix.** Pull the shared logic into a third service both can use, or have one side send an event instead of calling the other. → [[backend/04-structuring-a-backend/11-modular-monolith-to-services-1/index|Modular Monolith to Services 1]]

## Where DI goes wrong 2 and 3
<!-- bite: 84ddd45b-49e6-4b6c-9629-0c1be72e9251 -->

**The container as a service locator.** Injecting the container itself and calling `container.get("Sms")` inside a method throws away every benefit. The dependencies are hidden again, as with a global, and a missing one fails when that line runs, perhaps in production at 2 a.m., instead of at startup.

**Over-abstracting the database.** Wrapping the ORM in a repository interface, *and* a service interface, *and* a unit-of-work interface, for one implementation that will never change, is architecture as ritual. Each layer of interface should answer "what's the second implementation?" If there isn't one, it's [[backend/04-structuring-a-backend/02-layers-2/index|the anaemic pass-through]] again.

## Check your understanding
<!-- bite: afac808f-48d4-4fe4-9157-399be761c7bb -->

Try each one before you open the answer.

1. <!-- q: mcq id="2e9b7c41" -->
   In the buggy service, suppose `record` had no `await` in it. Would Ada's and Bola's requests still mix up names?

   - [ ] yes, always
   - [x] no: JavaScript runs one piece of synchronous code at a time, so `setUser` and the write run back to back
   - [ ] only on a computer with more than one core
   - [ ] only if Bola's request arrives first

   <details><summary>Answer</summary>

   Without an `await` between setting and reading, nothing else can run in between. Real code almost always has one, a database write or an HTTP call, which is why the bug is real.

   </details>

2. <!-- q: exact id="a4f1d806" answer="3" accept="three" -->
   Three requests, from Ada, Bola and Chidi, start at the same moment through the buggy service, in that order, and each awaits once. How many of the three log entries say "chidi"?

   <details><summary>Answer</summary>

   3. All three set the user before any of them resumes, so the shared field ends up as `chidi`, and all three writes read it.

   </details>

3. <!-- q: mcq id="5c7a2e93" -->
   Mama Put wants every log line, in every layer, to carry the request's trace id. Which fix fits best?

   - [ ] a `traceId` field on each shared service
   - [ ] a `traceId` argument added to every function in every layer
   - [x] `AsyncLocalStorage`, set once when the request arrives
   - [ ] a request-scoped provider for every service

   <details><summary>Answer</summary>

   A trace id is ambient: every layer needs it, and threading it through every signature would touch dozens of functions. `AsyncLocalStorage` gives each request its own, set once.

   </details>

4. <!-- q: gap id="e0d39b5a" answers="third|new|separate;event" -->
   Two services that need each other are fixed by moving the shared logic into a ___ service, or by having one side send an ___ instead of calling the other.

   <details><summary>Answer</summary>

   A third service; an event.

   </details>

5. <!-- q: open id="81b6f2c7" -->
   Why is a method that calls `container.get("Payments")` worse than a class that's handed `payments` in its constructor, even though both get the same object?

   <details><summary>Answer</summary>

   The constructor shows every dependency, and the class can't be built without them, so a missing one fails at startup and a test can hand in a fake. With `container.get`, the dependency is hidden inside a method, a missing one fails only when that line runs, and a test has to set up the global container instead of passing a fake.

   </details>

## Your turn
<!-- bite: 5d76c95d-3f82-469d-bcf2-510344d24b35 -->

On your own, without the lab: search a project of yours (or Mama Put's) for per-request data stored on a long-lived object. From the project root:

```bash
grep -rn "this.currentUser\|this.user =\|this.tenant" src/
```

Pick one you find, or add a `this.currentTable` field to the audit service, and write a test like Step 2's that runs two requests with `Promise.all` and fails. Then fix it with an argument.

<details><summary>What you should see</summary>

Before the fix, the test's two entries both carry the second request's value. After moving the value to an argument (`record(table, action)`), the entries are one each, in any order, so compare them sorted, as Step 2's fixes do.

</details>

**Done when** your concurrency test fails before the fix and passes after.

## Before moving on
<!-- bite: 1831beaa-4183-43ee-8141-9f319de32bc8 -->

You can reproduce the scope bug, fix it two ways and choose between them, and name the other three ways DI goes wrong.

Layers, folders and DI still leave one question open: the service is handed an `Sms`, but who decides what an `Sms` is? If the service imports the type from the SMS provider's library, the rules still depend on the outside world. [[backend/04-structuring-a-backend/09-hexagonal-and-clean-architecture-1/index|Hexagonal and Clean Architecture 1]] turns that dependency round.

## Related
<!-- bite: 0fb98c4d-9da8-43db-b489-3571732eada8 -->

- [[backend/04-structuring-a-backend/07-dependency-injection-1/in-other-languages|Dependency injection in other languages]]: what Python, Go, Java, Rust, C, C++ and C# do about the scope bug, and which catch it for you.
- [[backend/01-foundations/08-runtime-and-concurrency-models-3/index|Runtime and Concurrency Models 3]]: the event loop that makes the interleaving possible.

## About this lesson
<!-- bite: ab3f3cfb-630b-4501-bc21-e1d21d338bb6 -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet". It's the earlier, run lab, with Mama Put's names (Ada, Bola, order 7) and one line added that prints the buggy log.
- **Level:** intermediate. Backend section 04, part 2 of 2 on dependency injection.
- **Checked (once run):** the lab asserts two requests through the shared field write `bola: viewed order 7` twice; with the user as an argument, and with `AsyncLocalStorage`, one entry each for ada and bola. The picture script replays the same interleaving step by step and asserts the same entries.
- **History:** split on 2026-12-01 from the August 2026 lesson "Dependency Injection & Wiring": its failure modes, its worked example and its practice task.
