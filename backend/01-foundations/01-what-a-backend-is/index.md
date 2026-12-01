---
id: e965caed-7370-490a-bd40-5bef10ba71a9
---

# What a Backend Is

**A backend is the part of an app that runs on a server, out of sight, and does the real work: it remembers things, checks the rules and answers the app's requests.**

## What a backend is
<!-- bite: f6e4e2f2-a0cb-4774-9b78-d2c8720aa0b8 -->

When Ada opens the Mama Put app and taps "order 2 plates of jollof", the screen she taps is the **frontend**. The thing that takes that order, checks there's jollof left, works out what she owes, charges her and tells the kitchen, is the **backend**. She never sees it. She only sees what it answers.

Every lesson in this subject is about that hidden part. This first one says what it's responsible for, the one rule everything else follows from, and why backend work is hard. Then we write the first file of Mama Put's backend: a checkout that can't be cheated.

## Before you start
<!-- bite: a9f34237-6090-42f6-968d-df02a576bee9 -->

You should be able to read a little TypeScript: a function, an `if`, a `for` loop. That's all.

After this lesson you will be able to:

1. Name the four things every backend is responsible for.
2. Explain "never trust the client", and show a request that cheats a backend that trusts it.
3. Name four places the line between frontend and backend can sit, and say what doesn't move.
4. Name the three things that make backend work hard.

## The kid version first
<!-- bite: 146ec660-d3a0-4eb8-be46-bcd639f8c7bf -->

A restaurant has a **dining room** and a **kitchen**.

The dining room is what customers see and touch: the menus, the tables, the plates. The kitchen is where the food actually gets made, where the ingredients are stored, and where the rules live ("we're out of fish", "no breakfast at 9pm").

You could redecorate the dining room completely and the kitchen wouldn't change. You could replace the kitchen's cookers and diners wouldn't notice.

**The backend is the kitchen.** A diner can ask for anything. The kitchen decides what's actually true and what actually happens.

**Where the analogy stops working.** A diner can't walk into the kitchen. On the internet, anyone can skip the dining room and send orders straight to your kitchen, with whatever they like written on them. That's why the next sections matter.

## Terms used in this lesson
<!-- bite: efd966ce-6450-4f63-8fbc-66ec46421b84 -->

1. **Frontend**: This is the part of an app the person sees and touches: the web page or the phone app.
2. **Backend**: This is the part that runs on a server and does the real work: storing data, checking rules, answering requests.
3. **Client**: This is whatever sends requests to the backend. Usually the frontend, but it can be any program at all, including `curl` typed in a terminal.
4. **Request**: This is one message from a client asking the backend to do something, such as "place this order".
5. **State**: This is everything the backend has to remember after a request ends: orders, customers, the menu, payments.
6. **Invariant**: This is a rule that must always be true, whoever asks and however they ask. "Plates is at least 1" is an invariant.

## The four jobs of a backend
<!-- bite: 8574cfa3-9ebb-4188-8c00-bee162daddb7 -->

Take away the frameworks and every backend does four things. Mama Put's does all four:

1. **Remember things.** Ada's order must still be there after the request ends and after the server restarts. That's state, kept in a database. → [[backend/05-database-internals/index|05. Database Internals]]
2. **Enforce the rules.** No order of 0 plates. No paying for a dish that's sold out. No withdrawing more than your balance. These invariants hold whoever asks.
3. **Decide who may do what.** Ada may see her own orders, not Bola's. → [[backend/07-auth/index|07. Auth]]
4. **Talk to other systems.** The payment provider, the email that says "your food is on the way", the SMS to the rider.

Everything else you'll meet, routing, middleware, serialisation, ORMs, is machinery in service of those four.

## Seeing the four jobs
<!-- bite: 8c88045a-4368-4bc2-890d-f4a9554e3bf7 -->

Here are the four jobs on Mama Put's backend, with the systems it talks to.

![The Mama Put app (the dining room) sends requests to the backend (the kitchen), which remembers orders, enforces rules such as no plates less than 1, decides who may see what, and talks to the database, the payment provider and email or SMS](../../images/bf-kitchen.svg)

Now, three of those four jobs are about saying no. And who are we saying no to? To whatever sends the requests. That leads to the one rule.

## The rule that everything else follows from
<!-- bite: 245d36e9-fb85-41c1-b982-24b5ed3fc727 -->

> **Never trust the client.**

Not because users are wicked; most aren't. It's because **you don't control the client.** A web page can be changed in the browser's developer tools. A phone app can be taken apart. And anyone can skip the app completely and send a request with `curl`. A check that exists only in the frontend doesn't exist.

## What the rule changes
<!-- bite: 2589cba6-45cc-4f8c-ba16-cdad099f5d4e -->

This one rule produces most of a backend's design:

1. Check every input **on the server**. Checks in the frontend are for the person's convenience, not for safety.
2. Decide permissions on the server, for the record being asked about. Hiding a button isn't a permission check.
3. Work out prices, totals and discounts on the server. Never accept an amount the client calculated.
4. Keep secrets on the server, because anything shipped to a client is public.

Remember this one: **the client says what it wants; the backend decides what's true.** Let's see what happens when a backend forgets it.

## Step 1: two checkouts
<!-- bite: 41912f67-c7bb-400c-8209-ea32cec78c2e -->

Create a folder called `server/` for this section. In it, create `checkout.ts`:

```ts
// The menu lives on the server, in naira per plate. The app may show the same prices, but these are the ones that count.
export const MENU = new Map([["jollof", 1500], ["egusi", 2000], ["puff-puff", 300]]);

export type Line = { dish: string; plates: number };

// The first way, for comparison: charge whatever total the app sent.
export function checkoutTrusting(body: { lines: Line[]; total: number }) {
  return { charged: body.total };
}

// The careful way: read only the dishes and plates, check every line, and work the total out from the server's menu.
// Any total the app sent is ignored, because anyone can send any total.
export function checkout(body: unknown): { charged: number } | { errors: string[] } {
  const lines = (body as { lines?: unknown })?.lines;
  if (!Array.isArray(lines) || lines.length === 0) return { errors: ["lines must be a list with at least one dish"] };
  const errors: string[] = [];
  let charged = 0;
  for (const [i, line] of lines.entries()) {
    const { dish, plates } = (line ?? {}) as Partial<Line>;
    const price = typeof dish === "string" ? MENU.get(dish) : undefined;
    if (price === undefined) errors.push(`line ${i + 1}: no dish called ${String(dish)}`);
    if (typeof plates !== "number" || !Number.isInteger(plates) || plates < 1 || plates > 20) {
      errors.push(`line ${i + 1}: plates must be a whole number from 1 to 20`);
    }
    if (price !== undefined && typeof plates === "number") charged += price * plates;
  }
  return errors.length > 0 ? { errors } : { charged };
}
```

There are two checkouts here on purpose. `checkoutTrusting` charges whatever `total` the app sent, which is fine as long as the app is honest. `checkout` never reads `total` at all.

**Done when** `server/checkout.ts` exists.

## Step 2: cheat the trusting one
<!-- bite: 79d84b99-27ff-4f5b-8e11-f271ce4d646b -->

The Mama Put app adds up 2 plates of jollof correctly and sends `total: 3000`. Both checkouts charge ₦3,000. Now someone skips the app and sends the same order with `curl`, but with `total: 1`. Predict what each checkout charges.

<details><summary>What you should see</summary>

`checkoutTrusting` charges ₦1. `checkout` charges ₦3,000, because it looked the price up in its own menu and never read the total. The app was never involved, so nothing the app checks could have stopped it.

</details>

![Someone sends 2 plates of jollof with total 1: the server that trusts the total charges 1 naira; the server that ignores the total and uses its menu charges 2 times 1,500, which is 3,000 naira](../../images/bf-never-trust.svg)

**Done when** the test showed ₦1 against ₦3,000.

## Step 3: other ways to cheat
<!-- bite: 9031fa97-97e6-4ab6-aa05-37062a777450 -->

Ignoring the total isn't enough by itself. Look at the plates check in `checkout`. What would happen without it if someone ordered 1 jollof and −5 egusi?

<details><summary>What you should see</summary>

The total would be 1,500 + (−5 × 2,000) = −₦8,500: a refund for ordering food. The check refuses it, along with 1.5 plates, `"2"` written as text, and a dish that isn't on the menu, and it lists every bad line at once so an honest app can fix them all in one go.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py what-a-backend-is/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** all four tests pass.

## Where the line between frontend and backend sits
<!-- bite: 56ccf3da-7ebb-4ea7-bd1f-7d13962f4d68 -->

The checkout lives on the server whatever the app looks like. But how much the server sends back has changed a lot over the years, and you'll hear four names:

1. **Server-rendered**: the server sends finished HTML pages. The original way, and back in fashion (Next.js server components, Rails with Hotwire, HTMX).
2. **API plus a single-page app**: the server sends data as JSON, and code in the browser builds the page. → [[backend/03-api-engineering/index|03. API Engineering]]
3. **Backend for frontend (BFF)**: a thin server for each kind of client (one for the phone app, one for the website), shaping data for it, in front of shared services.
4. **Serverless**: the same jobs, but the provider starts a copy of your function for each request. It changes how you run things, not what the backend must do.

## Seeing the four shapes
<!-- bite: c64cf746-32f2-4a2f-bbc1-5cbb3af9b426 -->

Here are the four shapes side by side. In each, the backend is the box the arrows come from.

![Four arrangements: a server sending HTML to a browser; an API sending JSON to a browser app; shared services behind a phone BFF and a web BFF; and serverless functions started per request](../../images/bf-shapes.svg)

**The four jobs don't move.** Whichever shape you pick, something still remembers, enforces the rules, decides who may, and talks to other systems. That's why this subject teaches the jobs, and the [[backend/frameworks/index|framework subjects]] teach the syntax.

## What makes backend work hard
<!-- bite: 598806aa-9f24-48ab-b641-1b56e1a97eab -->

Not the syntax. Three things:

1. **Many at once.** Ada and Bola both order the last plate of jollof in the same second. Only one can have it. That's a correctness problem, not a speed problem. → [[backend/05-database-internals/index|transactions and isolation]]
2. **Things fail.** Networks time out, databases restart, the process dies halfway through. A request that "failed" may actually have succeeded, so Ada may get charged twice if her app tries again. → [[backend/03-api-engineering/index|idempotency]]
3. **Change over time.** The database, the API and the code all have to change while people are using them, without downtime and without breaking the app on someone's old phone.

A backend for one person on a laptop is easy. All the difficulty comes from *many*, *unreliable* and *over time*.

## Key insight
<!-- bite: d84768ff-24f2-4c74-a96e-bd9668e9f153 -->

The backend is **where claims become facts.** The app can say anything: total ₦1, plates −5, "I'm Bola". The backend decides what's true, writes it down so it lasts, and keeps it right when a thousand people ask at once and part of the system is down. Every practice in this subject exists to protect that one job.

## Check your understanding
<!-- bite: 0043e6ce-ed8b-47da-9f1b-cbea69ced834 -->

Try each one before you open the answer.

1. <!-- q: mcq id="25ad8a0f" -->
   The Mama Put app greys out the "order" button when plates is 0. Why must the backend still check plates?

   - [ ] the button might fail to grey out on slow phones
   - [x] anyone can send the request without the app, with any number they like
   - [ ] the database can't store 0
   - [ ] checking twice makes it faster

   <details><summary>Answer</summary>

   You don't control the client. A request sent with `curl` never meets the button.

   </details>

2. <!-- q: exact id="fcc2fc37" answer="4100" accept="₦4100|₦4,100|4,100" -->
   A server's menu says jollof is ₦1,500 a plate and puff-puff ₦300. A request arrives for 2 jollof and 3 puff-puff with `total: 500`. The server ignores the total and works it out. How many naira does it charge?

   <details><summary>Answer</summary>

   2 × 1,500 + 3 × 300 = 3,000 + 900 = 4,100.

   </details>

3. <!-- q: gap id="2e491552" answers="remember|persist|store;rules;may;systems" -->
   Every backend does four jobs: ___ things, enforce the ___, decide who ___ do what, and talk to other ___.

   <details><summary>Answer</summary>

   Remember (persist) things, enforce the rules, decide who may do what, talk to other systems.

   </details>

4. <!-- q: mcq id="3d531b3c" -->
   A team moves from a server that sends HTML to serverless functions that send JSON. Which of the backend's four jobs go away?

   - [ ] remembering things
   - [ ] deciding who may do what
   - [ ] talking to other systems
   - [x] none of them

   <details><summary>Answer</summary>

   None. The shape changes how the backend runs, not what it's responsible for.

   </details>

5. <!-- q: open id="42bbcc79" -->
   Bola says: "We check the plates in the app, and our app is the only thing that talks to our API, so a server check is a waste." Explain what's wrong with that, using an example.

   <details><summary>Answer</summary>

   The API's address is visible in the app's network traffic, so anyone can call it directly with `curl` or a script, and the app's checks never run. For example, a request with plates −5 on one line would turn into a refund if the server didn't check. "Only our app talks to our API" describes what usually happens, not what can happen.

   </details>

## Your turn
<!-- bite: bf1647ec-85ff-4815-a869-d5f8682253b6 -->

On your own, without the lab: Mama Put adds a discount code, `JOLLOF10`, which takes 10% off jollof only. The app sends `{ lines, code: "JOLLOF10", discount: 150 }`. Change `checkout` so the discount is right whatever the app sends.

<details><summary>What you should see</summary>

The server ignores `discount`, just as it ignores `total`. It keeps its own table of codes (`JOLLOF10` → 10% off jollof), checks the code exists, and works out 10% of the jollof lines itself. An unknown code is an error, not zero. Rounding is the server's decision too, written down once (for example, round down to the naira).

</details>

**Done when** a request with `discount: 99999` gets the same price as one with no `discount` at all.

## Before moving on
<!-- bite: 81505e3f-c4a9-4d39-82ef-e0e0e4ebf421 -->

You can name the backend's four jobs, show a trusting checkout being cheated and fix it, and name the three things that make backend work hard.

So far our checkout is a function. Nobody can reach it from outside yet. [[backend/01-foundations/02-http-servers/index|HTTP Servers]] puts it behind a real web server: how a request arrives as bytes, finds the right code, and gets an answer.

## Related
<!-- bite: 151914f7-31cf-4629-826f-d04bedc75e3f -->

- [[backend/01-foundations/02-http-servers/index|HTTP Servers]]: how requests arrive.
- [[backend/01-foundations/03-the-request-lifecycle-1/index|The Request Lifecycle 1]]: what happens to one.
- [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|Runtime and Concurrency Models 1]]: how many happen at once.
- [[networking/index|Networking]]: the layer underneath all of it.

## About this lesson
<!-- bite: bcbf7e76-9362-4037-8138-9b7c9961814e -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** beginner. Backend section 01, the first lesson in the subject.
- **Checked (once run):** the lab asserts that an honest request is charged the same both ways; a request with `total: 1` is charged ₦1 by the trusting checkout and ₦3,000 by the careful one; −5 plates is refused; and every bad line is reported at once.
- **History:** rewritten to the course standard on 2026-12-01 from the August 2026 orientation note, with the checkout lab added.
