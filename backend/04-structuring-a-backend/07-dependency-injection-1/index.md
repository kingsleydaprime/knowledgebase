---
id: ee53633f-6e52-47e2-b8ea-b74a5db828b9
---

# Dependency Injection 1: Be Handed Your Tools

**Dependency injection means a piece of code is handed the things it needs, such as the pots or the SMS sender, instead of creating them itself.**

## What dependency injection is
<!-- bite: f9024a30-d0d2-47bc-b210-6bf45c2089e3 -->

The service in [[backend/04-structuring-a-backend/01-layers-1/index|Layers 1]] was already handed its repository: `makeOrdersService(repo)`. That's dependency injection. This lesson says why it matters, how to do it well, and where all the real pieces get built: one function called the **composition root**.

[[backend/04-structuring-a-backend/08-dependency-injection-2/index|Dependency Injection 2]] is about how it goes wrong, including a bug where Ada's audit log entry gets Bola's name.

## Before you start
<!-- bite: bae18ea2-27bc-4f7d-8743-7a56d6d88e35 -->

You should have finished [[backend/04-structuring-a-backend/02-layers-2/index|Layers 2]], and be able to write a TypeScript class with a constructor.

After this lesson you will be able to:

1. Write a service that takes its tools through its constructor, and test it with fakes.
2. Write a composition root that builds the real pieces once, and lets a test swap one.
3. Say what field injection hides, and when an interface is worth writing.

## Think of it like this
<!-- bite: 38c668e5-0577-4b4a-94fc-ffabfefbe847 -->

A cook needs a pot.

- **Option A:** the cook *builds a pot* the moment they need one, from a supplier they've memorised. Now the cook can only work where that supplier delivers. Want to try a recipe without lighting a real fire? You can't.
- **Option B:** the cook is *handed* a pot at the start of the shift. They don't care where it came from. Hand them a real one at the buka, a toy one in a cooking class.

That's all dependency injection is: **be handed your tools instead of making them.** Everything else is plumbing.

**Where the analogy stops working.** A pot belongs to one cook at a time. In code, the same object can be handed to a thousand requests at once, so if anyone writes today's customer on it, the next customer gets the wrong name. That's the scope bug in part 2.

## Why this exists
<!-- bite: 7489d284-6274-440a-8f51-4c6e3664787a -->

Mama Put's orders service creates its own SMS sender: `new HttpSms(process.env.SMS_URL)`. To test a pricing rule, you now need the SMS provider reachable and the right environment variable set, and every test texts a real phone. When the provider changes its address, every class that wrote `new HttpSms` has to change.

![On the left, a service that builds its own SMS sender: a test places an order, the real provider is called, and with no provider the test fails. On the right, a service handed its SMS sender: a test hands it a fake, which writes the text down, and the test runs with no network](../../images/bl-handed-vs-builds.svg)

**Creating your tools inside a class welds it to one supplier and spreads configuration everywhere.** Dependency injection moves both to one place.

## Terms used in this lesson
<!-- bite: 090c23e8-c612-4d4c-97aa-4d10db3513b0 -->

1. **Dependency**: This is anything a piece of code needs to work: a database client, another service, a logger, a setting.
2. **Dependency injection (DI)**: This is giving a class its dependencies from outside, usually through its constructor, instead of letting it create or fetch them.
3. **Composition root**: This is the one place, at startup, where the real objects are created and connected. It's the only code that knows every concrete class.
4. **Fake**: This is a small stand-in for a real dependency, used in tests, that does just enough: a fake SMS sender writes the text into a list instead of sending it.
5. **Container**: This is a library that builds the objects for you from declarations, such as NestJS's injector or Spring. It's also called an **IoC container**, for inversion of control.
6. **Constructor injection**: This is passing dependencies as constructor parameters. **Field injection** sets them on fields after the object exists.

## What it actually buys you
<!-- bite: ff3aae39-632f-4aab-a4c9-d2778cb43697 -->

The usual answer is "decoupling", which is too vague to act on. The concrete wins:

1. **Testing without a network or a database.** `new OrdersService(fakePots, fakeSms)`: no container, no HTTP, no provider. This is the biggest payoff by far.
2. **One place that knows how things are built.** Addresses, pool sizes and retry settings live in the composition root, not in every class that needs a client.
3. **Sharing, on purpose.** One pot, one database pool, one logger, handed to everything that needs it.
4. **Honest feedback.** A constructor with nine parameters is telling you the class does too much.

## Constructor injection, not field injection
<!-- bite: c906bd0e-dcf0-4ed5-ac90-2597a09a25d3 -->

Pass dependencies through the constructor. Frameworks also offer field injection (`@Autowired` on a field in Spring, `@Inject()` on a property), and it hides things:

![Field injection: the object exists before its tools, anything in between sees undefined, nine dependencies look like none, and it needs the container to build it. Constructor injection: no tools, no object; never half-built; nine parameters show the class does too much; and a test builds it with new OrdersService(pots, sms)](../../images/bl-constructor-vs-field.svg)

**Setter injection**, a `setX()` method, is for the rare dependency that's truly optional.

## Interfaces: when they earn their place
<!-- bite: 70140000-fc5d-45f1-93a9-f17f08095d53 -->

The purist rule is "always depend on an interface". That's over-applied. An interface earns its place when:

1. **There will really be more than one implementation**: the real SMS sender and a fake, or Paystack and Flutterwave.
2. **You're crossing an architectural boundary**: the "port" in [[backend/04-structuring-a-backend/09-hexagonal-and-clean-architecture-1/index|hexagonal architecture]].

It doesn't when there's one implementation and always will be. `IOrderService` with one `OrderServiceImpl` and identical methods is ceremony. **In TypeScript, a plain object with the right functions already fits a type**: the test's `fakeSms` below is just `{ send: async (...) => ... }`, with no class and no `implements`.

## Step 1: a service handed its tools
<!-- bite: 6e0b9a3d-41c7-4f28-8d95-c2a7f1e0b364 -->

Create `api/wiring.ts`. The top half says what the service needs, by what each tool does, and hands both through the constructor:

```ts
// Dependency injection for Mama Put's orders: each class is handed what it needs,
// and one function, the composition root, builds the real ones.
export type Line = { dish: string; plates: number };

// ---- what the service needs, described by what it does ----
export interface Pots {
  platesLeft(dish: string): number;
  take(dish: string, plates: number): void;
}
export interface Sms {
  send(phone: string, text: string): Promise<void>;
}

// ---- the service: handed its tools through the constructor ----
export class OrdersService {
  pots: Pots;
  sms: Sms;
  constructor(pots: Pots, sms: Sms) {
    this.pots = pots;
    this.sms = sms;
  }
  async place(phone: string, lines: Line[]): Promise<string> {
    for (const line of lines) {
      if (this.pots.platesLeft(line.dish) < line.plates) return `sold out: ${line.dish}`;
    }
    for (const line of lines) this.pots.take(line.dish, line.plates);
    await this.sms.send(phone, `Mama Put: ${lines.map((l) => `${l.plates} ${l.dish}`).join(", ")} is on its way`);
    return "placed";
  }
}

// ---- the real implementations ----
export class MemoryPots implements Pots {
  plates: Record<string, number>;
  constructor(plates: Record<string, number>) {
    this.plates = { ...plates };
  }
  platesLeft(dish: string) {
    return this.plates[dish] ?? 0;
  }
  take(dish: string, plates: number) {
    this.plates[dish] -= plates;
  }
}

export class HttpSms implements Sms {
  url: string;
  constructor(url: string) {
    this.url = url;
  }
  async send(phone: string, text: string) {
    const res = await fetch(this.url, { method: "POST", body: JSON.stringify({ phone, text }) });
    if (!res.ok) throw new Error(`SMS provider answered ${res.status}`);
  }
}

// ---- for contrast: a service that builds its own tools ----
export class WeldedOrdersService extends OrdersService {
  constructor() {
    super(new MemoryPots({ jollof: 10 }), new HttpSms(process.env.SMS_URL ?? "http://127.0.0.1:9/sms"));
  }
}

// ---- the composition root: the only code that calls `new` on a real implementation ----
export type Config = { smsUrl: string; pots: Record<string, number> };

export function compose(config: Config, overrides: { sms?: Sms } = {}) {
  const pots = new MemoryPots(config.pots); // one pot, shared by everything that needs it
  const sms = overrides.sms ?? new HttpSms(config.smsUrl);
  const orders = new OrdersService(pots, sms);
  return { orders, pots };
}
```

`OrdersService` never says `new`. It doesn't know whether its SMS sender talks to a real provider or writes into a list. `WeldedOrdersService` is the "Option A" from the everyday picture, kept for the last test.

**Done when** you can say which two things `OrdersService` is handed, and which line of `WeldedOrdersService` makes it untestable.

## Step 2: the composition root
<!-- bite: 2b3ac576-a9c4-4276-ac7f-4ed5990d5b7e -->

`compose` at the bottom of the file is the only code that calls `new` on a real implementation. It builds one pot and one SMS sender, and hands them to the service. A test can pass `overrides` to swap just the SMS sender:

![The config, with the SMS address and the starting pots, goes into compose(config), the only place that calls new. It builds one shared MemoryPots and the real HttpSms, and hands both to OrdersService(pots, sms). In a test, a fake sms replaces HttpSms through overrides.sms](../../images/bl-object-graph.svg)

**Done when** you can say why two orders built from one `compose()` share the same pot.

## Step 3: test with fakes
<!-- bite: 5c8f2e61-0d97-4b3a-a6e4-91b7d3f05c28 -->

`api/wiring.test.ts` checks four things:

1. Handed a fake pot of 3 jollof and a fake SMS sender, an order for 2 is placed and the text "Mama Put: 2 jollof is on its way" is written down, not sent.
2. A sold-out order sends no text.
3. Built by `compose` with a fake SMS sender and 3 egusi, two orders of 2 share the one pot: the first is placed, the second is sold out.
4. `WeldedOrdersService` can't place an order without the real provider: the test expects it to fail.

<details><summary>What you should see</summary>

```text
  # 0803 ← Mama Put: 2 jollof is on its way
  # placed, then sold out: egusi; egusi left: 1
ℹ tests 4
ℹ pass 4
ℹ fail 0
```

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py dependency-injection-1/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node; the last test tries to reach a port where nothing listens, and expects that to fail.

**Done when** all four tests pass.

## How frameworks do the wiring
<!-- bite: 7f21c4a8-3e5d-4b06-9a17-d8e0b62c9f45 -->

The idea is the same everywhere; who calls `new` differs:

![A table of three approaches. By hand, a composition root: plain Node, Go or Rust build everything in main, at startup, every line visible. A container, by reflection: Spring, NestJS, tsyringe, at runtime from types and decorators. Compile-time DI: Dagger, Wire for Go, Koin, at build time, so a missing piece fails to compile](../../images/bl-wiring-ways.svg)

**Wiring by hand is underrated.** For a small or medium service, one `compose()` like Step 2's is explicit, easy to search, and has no surprises about what starts first. Reach for a container when the graph is big enough that writing it by hand gets tedious, or when your framework assumes one, as NestJS and Spring do.

## Check your understanding
<!-- bite: 70efe03d-2523-4d1d-aa22-36c1e90216b9 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7a2d5f09" -->
   What's the difference between dependency injection and a DI container?

   - [ ] they're two names for the same thing
   - [x] DI is the rule (be handed your tools); a container is an optional library that does the handing for you
   - [ ] a container is the rule; DI is the library
   - [ ] DI needs a container to work

   <details><summary>Answer</summary>

   You can do DI with plain constructors and a `compose()` function, as Step 2 does. A container automates it when the graph gets big.

   </details>

2. <!-- q: exact id="c39e1b74" answer="1" accept="one" -->
   `compose({ smsUrl: "…", pots: { amala: 5 } }, { sms: fakeSms })` builds the app. Three customers each order 2 plates of amala. How many plates are left after all three orders have run?

   <details><summary>Answer</summary>

   1. All three orders share the one `MemoryPots` that `compose` built. The first two take 4 plates, leaving 1, so the third (2 > 1) is sold out and takes nothing.

   </details>

3. <!-- q: mcq id="e58c0a3f" -->
   Which is the best reason to write an `Sms` interface for Mama Put's SMS sender?

   - [ ] every class should have an interface
   - [x] there are two implementations: the real provider and the fake in tests
   - [ ] interfaces make code run faster
   - [ ] the container needs one to build the class

   <details><summary>Answer</summary>

   An interface earns its place when there's really more than one implementation. Here there are two: `HttpSms` and the test's fake.

   </details>

4. <!-- q: gap id="16b4d8e2" answers="constructor" -->
   With ___ injection, an object can never exist without its dependencies, because it can't be built until they're passed in.

   <details><summary>Answer</summary>

   Constructor injection. With field injection, the object exists first and its fields are filled in afterwards.

   </details>

5. <!-- q: open id="9df03a6c" -->
   A class's constructor takes nine dependencies. A teammate switches to field injection "to make the constructor cleaner". What did that actually change?

   <details><summary>Answer</summary>

   Nothing about the design: the class still needs nine things. It only hid the warning. The long constructor was telling you the class does too much and should be split. Field injection also lets the object exist half-built, and makes it impossible to build in a plain test with `new`.

   </details>

## Your turn
<!-- bite: 3a9e6f12-c58d-4b70-8e21-f0d4a7b9c635 -->

On your own, without the lab: Mama Put adds a payment step. Give `OrdersService` a third dependency, `Payments`, with one function `charge(phone: string, naira: number): Promise<boolean>`. The menu price is ₦1,500 a plate. Refuse the order with "payment failed" if the charge returns `false`, and only take plates and send the text after a successful charge. Add it to `compose`, with an override, and write a test with a fake that always says `false`.

<details><summary>What you should see</summary>

`constructor(pots, sms, payments)`, and in `place`, after the sold-out check: `const ok = await this.payments.charge(phone, total)` where `total` is the sum of `plates * 1500`. If `!ok`, return "payment failed" before taking anything. With 2 plates the fake is asked for ₦3,000, the result is "payment failed", the pot is unchanged and no text is sent. `compose` takes `overrides.payments` the same way it takes `overrides.sms`.

</details>

**Done when** the new test passes, and the four old ones still do with a fake that always says `true`.

## Before moving on
<!-- bite: 424d99de-3ef6-4cc0-8d56-38725e2cc0b5 -->

You can hand a service its tools, build the real ones in one composition root, and test with fakes.

But handing out one shared object has a trap. When that object is used by many requests at once, anything one request writes on it, another can read. [[backend/04-structuring-a-backend/08-dependency-injection-2/index|Dependency Injection 2]] reproduces that bug on purpose, fixes it two ways, and goes through the other ways DI goes wrong.

## Related
<!-- bite: 1fa72ea1-e5ed-4ced-89c3-2ee74b393dc4 -->

- [[backend/04-structuring-a-backend/07-dependency-injection-1/in-other-languages|Dependency injection in other languages]]: Python, Go, Java, Rust, C, C++ and C#, and what each does about the scope bug.
- [[concepts/02-design-patterns/01-creational-patterns/index|Creational patterns]]: why a singleton makes testing hard.
- [[backend/frameworks/nestjs/index|NestJS]]: a container in practice.

## About this lesson
<!-- bite: 1eadd21b-104c-49b3-a8d2-e8995ff8bbe0 -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet". It's new; the old note's verified lab is part 2's.
- **Level:** intermediate. Backend section 04, part 1 of 2 on dependency injection.
- **Checked (once run):** the lab asserts a fake pot and fake SMS give "placed" and the text "0803 ← Mama Put: 2 jollof is on its way"; a sold-out order sends nothing; two orders of 2 through one `compose()` share a pot of 3 (placed, then sold out); and the service that builds its own `HttpSms` fails without a provider.
- **History:** split on 2026-12-01 from the August 2026 lesson "Dependency Injection & Wiring", which kept its id here; its sections 1 to 5 became this part, and its failure modes and worked example became part 2.
