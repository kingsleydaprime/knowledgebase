---
id: e1794138-e55b-4c6e-893e-ff664e0b1906
---

# Validation and DTOs 1: Parse, Don't Validate

**Parsing means turning the untyped data a request brings in into a typed value your code can trust, or refusing it with a list of everything wrong; a parser checks once, at the edge, and nothing after it can receive data that skipped the checks.**

## What parsing is
<!-- bite: 1265013d-3967-43c8-bdd4-d86e44d437ab -->

Everything that reaches your backend from outside is just text: a JSON body, a query string, a header, a message off a queue. Your code would like an order, with a dish and a number of plates. Something has to stand between the two.

[[backend/03-api-engineering/02-rest-resources-2/index|REST Resources 2]] put a **validator** there: `validateOrder(body)` answers "is this ok?" and returns the bad fields. But after it says yes, you still hold the same untyped `body`, so the code after it has to trust that nobody forgot to call it, and that it checked everything that matters.

A **parser** answers a different question: "turn this into an order, or tell me why you can't." What comes out is a `NewOrder`, a type the rest of the code asks for, so there's no way to reach the kitchen without going through the checks.

## Before you start
<!-- bite: c1544685-79b3-476d-b9f2-4522b0758f97 -->

You should have finished [[backend/03-api-engineering/02-rest-resources-2/index|REST Resources 2]]: you have `api/problem.ts`, with `validateOrder` and the `422` problem it sends.

After this lesson you will be able to:

1. Say what a parser returns that a validator doesn't.
2. Write a parser that reports every mistake at once.
3. Decide which checks belong at the edge and which belong in the service.
4. Choose, on purpose, what to do with fields you didn't ask for.

## Where we stopped
<!-- bite: a448280a-209a-48db-ba75-fd2ad725d83f -->

`api/orders.ts` calls `validateOrder` and sends a 422 when it finds bad fields. Today we add `api/parse.ts`, with `parseOrder`, and show a bug the validator lets through.

## Think of it like this
<!-- bite: 6c19f9c8-5609-4df0-ac7c-8d2cc902f685 -->

At Mama Put's counter, a cashier who validates looks at your handwritten order, says "looks fine", and passes your paper to the kitchen. The cook squints at " Jollof " with a smudge and a capital letter, can't find it on the price list, and charges you nothing.

A cashier who parses reads your paper and writes a fresh ticket in the kitchen's own words: "JOLLOF × 2". The kitchen only ever accepts tickets, never customers' papers. If the cashier can't write a ticket, you get your paper back with every problem circled.

**Where the picture stops working.** A cashier can write a ticket from a messy order by asking you questions. A parser can't ask; it either makes a clean value from what it got or refuses, so you must decide in advance what it may tidy up (spaces, capital letters) and what it must refuse.

## Terms used in this lesson
<!-- bite: 5e64881f-aab5-4e7d-997b-dae435554192 -->

1. **Validator**: This is a check that answers yes or no and leaves the data as it was.
2. **Parser**: This is a check that turns untyped data into a value of a known type, or fails with the reasons.
3. **Boundary**: This is the edge of your code, where data from outside comes in: a request handler, a queue consumer.
4. **Unknown field**: This is a field the client sent that isn't part of the shape you asked for.
5. **Result**: This is a value that is either a success with the parsed data or a failure with its errors, so the caller has to look at which one it got.

## Parse, don't validate
<!-- bite: 2531facc-acf0-4f78-b923-379617942a64 -->

The difference is what you hold afterwards:

```text
validate:  unknown → yes or no          you still hold unknown
parse:     unknown → NewOrder or errors  you hold a NewOrder, or you hold the reasons
```

A validator throws information away. It found out that `dish` is a real dish, then dropped the answer, so the next function has the raw text again. A parser keeps what it learned in the type. **The test: after your check, can the code after it still be handed bad data?** If yes, you validated. If the type makes it impossible, you parsed.

## The boundary is the only place
<!-- bite: ea8f97a0-db26-44ec-b059-46e4a1537f54 -->

Parse once, at the edge, and pass the typed value inward:

![The boundary: a request body of unknown type goes into parseOrder; out comes either a NewOrder, which the service and the database code accept, or a 422 listing every bad field](../../images/bx-boundary.svg)

Type annotations alone don't do this, in any language. `const o: NewOrder = JSON.parse(text)` is a promise the compiler believes and nobody checked. Python's type hints are gone at runtime, C#'s nullable warnings are only warnings, and Go's `json.Unmarshal` fills missing fields with zero values without complaint. Something has to look at the actual data, once.

## Step 1: the parser
<!-- bite: 655ad6a1-7362-4743-b7b7-9e82d61afbc8 -->

Create `api/parse.ts`:

```ts
export type FieldError = { field: string; message: string };
export type Result<T> = { ok: true; value: T } | { ok: false; errors: FieldError[] };

export const PRICES_KOBO = { jollof: 150_000, egusi: 200_000, suya: 120_000, "pounded yam": 250_000, dodo: 50_000 };
export type Dish = keyof typeof PRICES_KOBO;
export type NewOrder = { dish: Dish; plates: number; deliverAt?: Date; note?: string };
const FIELDS = ["dish", "plates", "deliverAt", "note"];

// Turn whatever arrived into a NewOrder, or into a list of everything wrong with it. Code after this point
// takes a NewOrder, so it can't be handed anything that skipped these checks.
export function parseOrder(input: unknown, now: Date, unknownFields: "reject" | "ignore" = "reject"): Result<NewOrder> {
  if (typeof input !== "object" || input === null || Array.isArray(input))
    return { ok: false, errors: [{ field: "", message: "must be a JSON object" }] };
  const b = input as Record<string, unknown>;
  const errors: FieldError[] = [];
  const bad = (field: string, message: string) => errors.push({ field, message });

  const dish = typeof b.dish === "string" ? b.dish.trim().toLowerCase() : "";   // " Jollof " is jollof
  if (!Object.hasOwn(PRICES_KOBO, dish)) bad("dish", `must be one of: ${Object.keys(PRICES_KOBO).join(", ")}`);
  const plates = b.plates;
  if (typeof plates !== "number" || !Number.isInteger(plates) || plates < 1 || plates > 20)
    bad("plates", "must be a whole number from 1 to 20");
  let deliverAt: Date | undefined;
  if (b.deliverAt !== undefined) {
    deliverAt = new Date(typeof b.deliverAt === "string" ? b.deliverAt : NaN);
    if (Number.isNaN(deliverAt.getTime())) bad("deliverAt", "must be a date and time, like 2026-12-01T13:00:00+01:00");
    else if (deliverAt <= now) bad("deliverAt", "must be in the future");
  }
  if (b.note !== undefined && (typeof b.note !== "string" || b.note.length > 200)) bad("note", "must be text of at most 200 characters");
  if (unknownFields === "reject") for (const k of Object.keys(b)) if (!FIELDS.includes(k)) bad(k, "is not a field of an order");

  if (errors.length) return { ok: false, errors };
  const order: NewOrder = { dish: dish as Dish, plates: plates as number };   // only the fields we name are copied
  if (deliverAt) order.deliverAt = deliverAt;
  if (typeof b.note === "string") order.note = b.note;
  return { ok: true, value: order };
}

export const totalKobo = (o: NewOrder) => PRICES_KOBO[o.dish] * o.plates;
```

1. **`Result`** makes the caller check `ok` before it can touch `value`.
2. **Tidying** happens here, once: spaces and capital letters are removed from the dish, and a time with an offset becomes a `Date`.
3. **`Object.hasOwn`**, not `in`: `"toString" in PRICES_KOBO` is true, because every object has it.
4. **The new object** names its fields one by one, so nothing else the client sent can ride along.

**Done when** `api/parse.ts` exists.

## Step 2: every mistake at once
<!-- bite: 92df31dc-9fe8-4e94-bf7f-b5fdd9951c16 -->

At 12:00 Lagos time, parse an order with an empty dish, 0 plates, delivery at 09:00 this morning, and an extra field `tip`.

<details><summary>What you should see</summary>

Four errors, in order: `dish` must be one of the five dishes, `plates` must be a whole number from 1 to 20, `deliverAt` must be in the future, and `tip` is not a field of an order. A phone app can mark all four boxes at once. A parser that stops at the first error makes the customer submit four times to find four problems.

When you send these back, send them as REST Resources 2's `422` problem, and never put the customer's own text into the message unescaped: an error message that repeats `<script>…` back is cross-site scripting in an error handler.

</details>

**Done when** you got four errors from one call.

## Step 3: the bug a validator lets through
<!-- bite: c7a0b0d7-cb01-4a00-a61d-d77d415b6008 -->

Send `{ "dish": " Jollof ", "plates": 2 }` through REST Resources 2's validator and work out the price from the body, as a service trusting it would. Then parse it and use `totalKobo`.

<details><summary>What you should see</summary>

The validator says yes: the dish is a non-empty string, and 2 is a whole number. But the price list has no `" Jollof "`, so the total from the validated body is `NaN`, and an order for nothing gets stored. The parser tidied the dish to `jollof`, so the total is 300,000 kobo, ₦3,000. Nothing after the parser can see the untidy version, because it never leaves `parseOrder`.

</details>

![The same body, " Jollof " and 2 plates: validated, the service looks up " Jollof " and gets NaN; parsed, it looks up jollof and gets 300,000 kobo](../../images/bx-validate-parse.svg)

**Done when** you've seen `NaN` from the validated body and 300,000 from the parsed one.

## What to check, and where
<!-- bite: a00f0d46-a9dd-44f5-ab2d-2299ffc13224 -->

Three kinds of check, in two places:

1. **Shape**: required fields, types (`plates` is a number, not `"2"`). At the boundary.
2. **Range and format**: lengths, limits, dates, one of a list. At the boundary.
3. **Rules that need the database**: "this dish is in stock", "this customer has no unpaid order". In the service, because the boundary shouldn't be making queries, and those answers can change between the check and the write.

"Delivery is in the future" only needs the clock, so it stays at the boundary. Pass the clock in, as `now`, so a test can choose the time.

## Step 4: fields you didn't ask for
<!-- bite: e199da0c-5a1d-4cf1-a18d-703909cc6572 -->

Parse `{ "dish": "suya", "plates": 1, "isPaid": true }` once with `"reject"` and once with `"ignore"`.

<details><summary>What you should see</summary>

`reject`: refused, "isPaid is not a field of an order". `ignore`: accepted as `{"dish":"suya","plates":1}`, with `isPaid` dropped. Either way, it's never copied into the order. Rejecting catches client bugs, such as a typo like `plate`, at once, but breaks old servers when a newer client adds a field. Ignoring is forgiving and hides those typos. Choose on purpose: public APIs usually ignore, internal ones usually reject.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py validation-and-dtos-1/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** `isPaid` was refused once and dropped once.

## Your turn
<!-- bite: c87793e2-b521-47d3-9304-0a7e4b26377e -->

On your own, without the lab: `PATCH /orders/7` takes `{ "status": "cancelled" }`. Write `parseStatusChange(input, current)`. A pending order may become paid or cancelled; a paid order may become delivered; nothing else may change. Which of these checks go in the parser, and which in the service?

<details><summary>What you should see</summary>

The parser checks the shape: an object with exactly one field, `status`, whose value is one of `pending`, `paid`, `cancelled`, `delivered`, and returns `{ status: Status }`. Whether the change is allowed depends on the order's current status, which comes from the database, so the service checks it: it loads order 7, looks up `current → next` in a table of allowed moves, and answers 409 Conflict if it isn't there. Passing `current` into the parser would mean loading the order before parsing, so a request with a broken body would cost a query.

</details>

**Done when** your parser knows nothing about the current status.

## Check your understanding
<!-- bite: 721cdeff-d21a-45a5-8502-4f8d086eecf5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ecf600cb" -->
   What does a parser give back that a validator doesn't?

   - [ ] a faster check
   - [x] a value of a known type, built from the input, or the reasons it couldn't be built
   - [ ] an HTTP status code
   - [ ] a list of errors

   <details><summary>Answer</summary>

   Both can list errors. Only the parser hands back a typed value, which the rest of the code can require.

   </details>

2. <!-- q: exact id="841af22c" answer="3" -->
   A parser receives `{ "dish": "jollof", "plates": 25, "note": 7, "colour": "red" }` and rejects unknown fields. How many errors does it report?

   <details><summary>Answer</summary>

   3: `plates` is over 20, `note` isn't text, and `colour` isn't a field. `dish` is fine.

   </details>

3. <!-- q: mcq id="a19c123e" -->
   Where should "there are enough plates of egusi left today" be checked?

   - [ ] in the parser, with the other checks
   - [x] in the service, because it needs the database and can change between requests
   - [ ] in the phone app
   - [ ] nowhere; let the kitchen sort it out

   <details><summary>Answer</summary>

   The parser checks what the request says. Stock is the state of the world, so the service checks it, close to the write.

   </details>

4. <!-- q: mcq id="ad9b2a47" -->
   Why does the lab use `Object.hasOwn(PRICES_KOBO, dish)` instead of `dish in PRICES_KOBO`?

   - [ ] it's faster
   - [ ] `in` doesn't work on strings
   - [x] `in` also finds keys every object inherits, so `"toString"` would pass as a dish
   - [ ] `hasOwn` ignores capital letters

   <details><summary>Answer</summary>

   `in` looks through the prototype too. Checking only the object's own keys is what makes the allowlist exact.

   </details>

5. <!-- q: open id="c7a3a04b" -->
   A teammate writes `const order = req.body as NewOrder;` and says "TypeScript checks it". Explain what goes wrong, with an example request.

   <details><summary>Answer</summary>

   `as` only tells the compiler to believe it; nothing looks at the data at runtime. A request with `{ "dish": "toString", "plates": "2" }` becomes a "`NewOrder`" whose dish isn't on the menu and whose plates is text, so `PRICES_KOBO[dish] * plates` gives `NaN`, or a function where a number should be, and the order is stored anyway. The fix is to call `parseOrder(req.body, now)` and use `value` only when `ok` is true.

   </details>

## Before moving on
<!-- bite: 55ebb555-6f01-4743-938d-410a2149e585 -->

The parser stops bad data coming in. The next lesson stops the opposite: the database's own fields, like a customer's role or password hash, being set by a request or leaking out in a response. [[backend/08-cross-cutting/02-validation-and-dtos-2/index|Validation and DTOs 2]] separates what's on the wire from what's in the database.

## Related
<!-- bite: 106415f4-80db-4269-80b8-2ffa21b7787c -->

- [[backend/03-api-engineering/02-rest-resources-2/index|REST Resources 2]]: the 422 problem these errors go into.
- [[backend/15-testing-and-hardening/09-breaking-it-input/index|Breaking It: Input]]: eleven strange inputs thrown at a trusting and a careful API.
- [[cybersecurity/04-web-security/01-input-validation-and-output-encoding/index|Input validation and output encoding]]: the security view.
- [[backend/frameworks/cross-language-recipes|Cross-language recipes]]: parsing a body in six stacks.

## About this lesson
<!-- bite: 0bbf9973-2c24-4f65-994e-e9c2d818a07d -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 08, part 1 of 2 on validation and DTOs.
- **Checked (once run):** the lab asserts: a good order parses, with 13:00 Lagos stored as 12:00 UTC; an empty dish, 0 plates, a past time and a `tip` give four errors in that order; `" Jollof "` passes the validator and prices as `NaN`, and parses to 300,000 kobo; `isPaid` is refused with `"reject"` and dropped with `"ignore"`; `null`, an array, text and a number are each "must be a JSON object", and `plates: "2"` and `dish: "toString"` are refused.
- **History:** rewritten to the course standard on 2026-12-01 from the August 2026 note "Validation and DTOs", which this lesson and part 2 replace.
