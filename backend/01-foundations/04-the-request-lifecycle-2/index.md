---
id: bb4d31fd-078b-4b5f-8f63-100cf815b29a
---

# The Request Lifecycle 2: An Honest Boundary

**A backend's boundary is the line where untrusted requests become trusted data and trusted data becomes a response, and keeping it honest means four things: parse the input, check ownership in the query, list the fields that may leave, and turn errors into status codes in one place.**

## What an honest boundary is
<!-- bite: 0b022a55-f9ae-4dd3-b434-0d7867bea994 -->

Remember the funnel from [[backend/01-foundations/03-the-request-lifecycle-1/index|The Request Lifecycle 1]]? Stages 1 to 5 remove doubt on the way in, and stages 7 to 9 shape what goes out. This lesson takes the four stages where Mama Put's bad week actually went wrong: validation (5), authorisation (4), serialisation (7) and error mapping (8). For each one, there's a weak way that works in every demo, and a strong way that holds up when someone is trying to break it.

## Before you start
<!-- bite: 61f1c688-551c-47ec-ab0b-9f719156dbcf -->

You should have finished [[backend/01-foundations/03-the-request-lifecycle-1/index|The Request Lifecycle 1]]: you have `server/onion.ts` and can name the nine stages.

After this lesson you will be able to:

1. Write a parser that turns untrusted JSON into a typed value, refusing unknown fields and listing every problem at once.
2. Put ownership into the query, and say when to answer 404 rather than 403.
3. Write response shapes that list the fields allowed to leave.
4. Map errors to status codes in one table, and keep a 500's detail out of the response.

## Think of it like this
<!-- bite: 4d59660a-a981-4ca2-96e6-764024465356 -->

At the post office counter, the clerk doesn't just glance at your parcel form and pass it on. She copies the details onto the official label, in the official boxes, and anything that doesn't fit a box isn't copied. After that, everyone in the building works from the label, never from your scribbled form.

When someone asks to collect a parcel, she doesn't look it up by number alone; she looks it up by number *and* the name on the ID card. And when something goes wrong in the back, she doesn't hand you the warehouse's internal report. She says "sorry, problem on our side, quote this reference".

**Where the analogy stops working.** A clerk can use judgement about a scribble. Code can't. If the parser lets one unexpected field through, it goes all the way to the database, so the list of allowed fields has to be exact.

## Terms used in this lesson
<!-- bite: ee981f87-87b3-4b35-be64-6c2d8a12574d -->

1. **Allowlist**: This is a list of the things that are allowed, where everything not on it is refused. Its opposite, a blocklist, lists what's refused and lets everything else through.
2. **Mass assignment**: This is copying every field from a request body into a record, so a caller can set fields they should never control, such as `status: "paid"`.
3. **IDOR (insecure direct object reference)**: The letters stand for those words. It's a bug where changing an id in a request returns someone else's data, because the code checked who you are but not whether the record is yours.
4. **DTO (data transfer object)**: The letters stand for those words. It's a type describing exactly what crosses the boundary: the fields a request may contain, or a response may show.
5. **Branded type**: This is a TypeScript type with an invisible tag, such as `Plates`, so that only the function that adds the tag can make one. It lets the compiler check that a value went through the parser.

## Stage 5: parse, don't validate
<!-- bite: 4ce3bfba-b1f5-4e75-b2a0-38577e190737 -->

The weak version checks one thing and passes the whole body along:

```ts
if (body.plates > 0) placeOrder(body); // body may still contain status: "paid", and plates may be "2" or 1.5
```

That `if` checks plates and nothing else. The body still carries whatever else the caller put in it, and `"2" > 0` is `true` in JavaScript, so a string slips through too.

The strong version **parses**: it turns the untrusted input into a type that can't hold anything wrong, and everything after it takes that type. `placeOrder(input: CreateOrder)` can't be called with a raw body, so "did anyone check this?" is answered by the compiler.

## Seeing the parser
<!-- bite: ebcd0ea5-22f5-4651-9c67-0e65752be7df -->

Here is what the parser does with one bad body, and with a good one.

![Untrusted JSON with dish jollof, plates as the string 2, and status paid goes into parseCreateOrder; if all is good it becomes a CreateOrder that placeOrder trusts, and if anything is wrong it becomes a 422 listing unknown field status and plates must be a whole number](../../images/bf-parse.svg)

The parser also **refuses unknown fields**, an allowlist, so a body containing `status` or `customerId` never reaches the order. And it reports **every problem at once**, not the first: an app fixing one 422 at a time makes five round trips.

## Stage 4b: authorisation belongs in the query
<!-- bite: 186d7dbd-3296-4fb3-84cc-3d002d9544b1 -->

Authentication says Ada is customer `c7`. The route `GET /orders/:id` is allowed for customers. Neither fact says whether order `o2` is Ada's. A repository that fetches by id alone hands `o2` to anyone who asks; that's the IDOR from Mama Put's bad week.

The fix puts ownership into the query itself, so it can't be forgotten in one handler out of forty. In SQL it's `WHERE id = $1 AND customer_id = $2`; in the lab, `findOwned(id, customerId)`.

![Ada, customer c7, asks for order o2, which is Bola's: findById returns Bola's egusi with a fraud score of 0.81; findOwned with o2 and c7 finds no row and answers 404, the same as for o99](../../images/bf-idor.svg)

## 404, not 403
<!-- bite: ea0e65e8-e616-4862-95cb-4f0ef0bdca5c -->

And when Ada asks for Bola's order, the answer is **404, exactly like an order that doesn't exist**. A 403 would tell her "this id exists, you just can't see it", and an attacker could walk through ids learning which exist. 403 is right when the caller already knows the thing exists and is refused an action on it, such as a customer calling an admin-only route. [[backend/07-auth/05-authorization-1/index|Authorization 1]] goes deeper.

## Stage 7: serialise through an allowlist
<!-- bite: abc804e6-8e92-4b28-b279-f71ded1e0023 -->

**Serialisation is where data leaks.** Mama Put's user record has `passwordHash`; each order has `internalNotes` with a fraud score. `return user` sends them all, and every field anyone adds to the record later.

The fix is a response shape that lists what may leave: `toUserResponse(user)` returns `id`, `name` and `email`, and nothing else. Adding a field to the record later doesn't add it to the response, which is the whole point.

![What GET /me sends: return user sends the id, name, email and the password hash; return toUserResponse(user) sends only the id, name and email](../../images/bf-dto.svg)

## Stage 8: map errors in one place
<!-- bite: ef1a290b-a809-4ce7-9841-4062522f928e -->

Services should throw errors in their own words, `OutOfStockError`, `NotFoundError`, and know nothing about HTTP. One function, `toHttp`, is the only code that knows status codes:

![Nine kinds of error, from ValidationError to anything else, all go into toHttp, which turns them into 422, 400, 401, 404, 405, 409, 413, 429 and 500](../../images/bf-error-table.svg)

The last row is the important one. Anything not on the list is a bug, and its detail (here a database host and user, `ECONNREFUSED db.internal:5432 as mamaput_admin`) goes to the log with the request's id, **never to the client**. A stack trace in a response tells an attacker your file layout, library versions and internal hostnames. The client gets `{"error": "internal error", "requestId": "…"}` to quote to support, and you find the whole story in the logs with one search.

## Step 1: the boundary file
<!-- bite: 7f477e3e-f9f3-408c-8999-5d2a2416d5d7 -->

Create `server/boundary.ts`. It has the errors and `toHttp`, the parser, the response shapes, and a small in-memory store with both ways of finding an order:

```ts
// The honest boundary: errors in the code's own words with one table that turns them into status codes, a parser
// that turns untrusted JSON into a typed order or lists everything wrong with it, ownership checked in the query, and
// response shapes that list the fields allowed to leave.

// ---------- Errors. Only toHttp knows about status codes. ----------

export class AppError extends Error {}
export class NotFoundError extends AppError {}
export class OutOfStockError extends AppError {}
export class UnauthorizedError extends AppError {}
export class BadRequestError extends AppError {}
export class PayloadTooLargeError extends AppError {}
export class TooManyRequestsError extends AppError {}
export class ValidationError extends AppError {
  issues: string[];
  constructor(issues: string[]) {
    super(issues.join("; "));
    this.issues = issues;
  }
}
export class MethodNotAllowedError extends AppError {
  allow: string[];
  constructor(allow: string[]) {
    super(`allowed: ${allow.join(", ")}`);
    this.allow = allow;
  }
}

export type HttpError = { status: number; body: Record<string, unknown>; headers?: Record<string, string> };

// Stage 8 in one place. Anything not on the list is a bug: 500, a plain message, and the request id to quote.
export function toHttp(err: unknown, requestId: string): HttpError {
  if (err instanceof ValidationError) return { status: 422, body: { error: "invalid input", issues: err.issues } };
  if (err instanceof BadRequestError) return { status: 400, body: { error: err.message } };
  if (err instanceof UnauthorizedError) return { status: 401, body: { error: "unauthorized" }, headers: { "www-authenticate": "Bearer" } };
  if (err instanceof NotFoundError) return { status: 404, body: { error: "not found" } };
  if (err instanceof MethodNotAllowedError) return { status: 405, body: { error: "method not allowed" }, headers: { allow: err.allow.join(", ") } };
  if (err instanceof OutOfStockError) return { status: 409, body: { error: "out of stock" } };
  if (err instanceof PayloadTooLargeError) return { status: 413, body: { error: "body too large" } };
  if (err instanceof TooManyRequestsError) return { status: 429, body: { error: "too many requests" }, headers: { "retry-after": "1" } };
  return { status: 500, body: { error: "internal error", requestId } };
}

// ---------- Stage 5: parse, don't validate. ----------

export type Plates = number & { readonly __brand: "Plates" }; // only parseCreateOrder makes one
export type CreateOrder = { dish: string; plates: Plates };

// Turns untrusted JSON into a CreateOrder, or says everything that's wrong with it at once.
export function parseCreateOrder(input: unknown): CreateOrder {
  if (typeof input !== "object" || input === null || Array.isArray(input)) throw new ValidationError(["body must be a JSON object"]);
  const fields = input as Record<string, unknown>;
  const issues: string[] = [];
  for (const key of Object.keys(fields)) {
    if (key !== "dish" && key !== "plates") issues.push(`unknown field: ${key}`); // an allowlist: no mass assignment
  }
  const { dish, plates } = fields;
  if (typeof dish !== "string" || !/^[a-z-]{1,30}$/.test(dish)) issues.push("dish must be a name like jollof");
  if (typeof plates !== "number" || !Number.isInteger(plates) || plates < 1 || plates > 100) issues.push("plates must be a whole number from 1 to 100");
  if (issues.length > 0) throw new ValidationError(issues);
  return { dish: dish as string, plates: plates as Plates };
}

// ---------- The records, and stage 7's response shapes. ----------

export type User = { id: string; name: string; email: string; passwordHash: string }; // the hash must never leave
export type Order = { id: string; customerId: string; dish: string; plates: number; status: "placed"; internalNotes: string };

export function toUserResponse(user: User) {
  return { id: user.id, name: user.name, email: user.email }; // an allowlist of fields, never `return user`
}

export function toOrderResponse(order: Order) {
  return { id: order.id, dish: order.dish, plates: order.plates, status: order.status };
}

export function seedStore() {
  const users = new Map<string, User>([
    ["token-ada", { id: "c7", name: "Ada", email: "ada@example.test", passwordHash: "$scrypt$16384$c2FsdA$aGFzaA" }],
    ["token-bola", { id: "c8", name: "Bola", email: "bola@example.test", passwordHash: "$scrypt$16384$c2FsdDI$aGFzaDI" }],
  ]);
  const orders = new Map<string, Order>([
    ["o1", { id: "o1", customerId: "c7", dish: "jollof", plates: 1, status: "placed", internalNotes: "fraud score 0.12" }],
    ["o2", { id: "o2", customerId: "c8", dish: "egusi", plates: 2, status: "placed", internalNotes: "fraud score 0.81" }],
  ]);
  const stock = new Map([["jollof", 3], ["egusi", 10]]); // plates left
  return {
    users,
    orders,
    stock,
    // The IDOR-shaped query: any order, whoever asks.
    findById: (id: string) => orders.get(id),
    // Ownership in the query itself: only an order this customer owns. Someone else's looks exactly like a missing one.
    findOwned: (id: string, customerId: string) => {
      const order = orders.get(id);
      return order?.customerId === customerId ? order : undefined;
    },
  };
}
```

**Done when** `server/boundary.ts` exists.

## Step 2: try to slip things past the parser
<!-- bite: 09277f28-6de1-4b83-9ec6-f1861039543c -->

Predict what `parseCreateOrder` says about each of these:

1. `{ dish: "jollof", plates: 2, status: "paid", customerId: "c8" }`
2. `{ dish: "jollof", plates: "2" }`

<details><summary>What you should see</summary>

1. Refused: `unknown field: status`, `unknown field: customerId`. Both at once.
2. Refused: `plates must be a whole number from 1 to 100`. The string `"2"` isn't a number, which is why the check is `typeof plates === "number"` and `Number.isInteger`, not `> 0`.

</details>

**Done when** the parse test passes.

## Step 3: Ada asks for Bola's order
<!-- bite: 89ebc148-24fc-40ea-94a8-dd57fbf4338b -->

Call `findById("o2")` and `findOwned("o2", "c7")`, then `findOwned("o99", "c7")`. Predict all three.

<details><summary>What you should see</summary>

`findById` returns Bola's order, fraud score and all. `findOwned` returns `undefined` for both Bola's order and an order that doesn't exist, so the handler can't tell them apart, and neither can Ada.

</details>

**Done when** the ownership test passes.

## Step 4: what leaves, and what a bug looks like
<!-- bite: 04e645eb-c2c8-47f2-bf39-ee888532a575 -->

The last two tests print `GET /me`'s body and what a database failure turns into. Predict both.

<details><summary>What you should see</summary>

`{"id":"c7","name":"Ada","email":"ada@example.test"}`: no hash. And the database failure becomes `500 {"error":"internal error","requestId":"req-42"}`: no host, no user, no stack trace.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py the-request-lifecycle-2/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** all four tests pass.

## Common pitfalls
<!-- bite: 10824418-1a18-4aee-b354-897dc5099927 -->

1. **Returning the record.** `return user` or `res.json(order)` sends every field the record has now, and every field added later. Always go through a response shape.
2. **Checking authorisation at the route only.** "Customers may read orders" isn't "this customer may read this order". Put ownership in the query.
3. **Validating without parsing.** An `if` that checks one field, followed by passing the raw body on, leaves every other field unchecked.
4. **Detail in a 500.** Stack traces, SQL and hostnames belong in the log, tagged with the request's id.

## Check your understanding
<!-- bite: 94f600b0-fc52-4dbc-b86d-cdfe9aca3192 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4cdba96f" -->
   A handler does `Object.assign(order, req.body)` to update an order's address. What's the risk?

   - [ ] it's slow for large bodies
   - [x] the caller can also set fields like `status` or `total`
   - [ ] it loses the old address
   - [ ] nothing, if the address is validated

   <details><summary>Answer</summary>

   That's mass assignment: every field in the body is copied. Parse the body into a type with only `address` in it.

   </details>

2. <!-- q: mcq id="b2222b0e" -->
   A rider (customer `r3`) asks for `GET /deliveries/d91`. Delivery d91 exists and belongs to another rider. Which answer gives away the least?

   - [ ] 403 Forbidden
   - [x] 404 Not Found, the same as for a delivery that doesn't exist
   - [ ] 200 with an empty body
   - [ ] 401 Unauthorized

   <details><summary>Answer</summary>

   404, identical to a missing delivery, so the rider can't learn which ids exist.

   </details>

3. <!-- q: gap id="98e5abd0" answers="422;409;500" -->
   In a `toHttp` table: a body with `plates: 0` gives ___, an order for 5 plates when 2 are left gives ___, and a database that refuses the connection gives ___.

   <details><summary>Answer</summary>

   422 (invalid input), 409 (out of stock: a conflict with the current state), 500 (a bug or outage, with only the request id in the body).

   </details>

4. <!-- q: exact id="1be62f94" answer="2" -->
   A parser allows only `dish` and `plates`, and reports every problem at once. It gets `{"dish": "egusi", "plates": 3, "price": 1, "paid": true}`. How many problems does it report?

   <details><summary>Answer</summary>

   2: `unknown field: price` and `unknown field: paid`. The dish and plates are fine.

   </details>

5. <!-- q: open id="bdfa9970" -->
   A teammate says: "Our 500 responses include the stack trace, which helps the mobile developers debug. It's not a security issue because it's only our own app calling." Answer them.

   <details><summary>Answer</summary>

   Anyone can call the API, not only the app (never trust the client), so the stack trace goes to whoever triggers the error, including someone probing on purpose. It reveals file paths, library versions, internal hostnames and sometimes SQL or data. The mobile developers can get the same detail safely: the response carries the request id, and the full error is in the logs under that id.

   </details>

## Your turn
<!-- bite: 70e42ad8-f7dc-4c71-91e1-d7fada7d7d5e -->

On your own, without the lab: write `parseUpdateOrder` for `PATCH /orders/:id`, where a customer may change only `plates` (1 to 100) and an optional `note` (at most 200 characters). Then write `toOrderResponseForKitchen(order)`, a second response shape the kitchen staff see, which includes the note but still not the fraud score.

<details><summary>What you should see</summary>

The parser's allowlist is `plates` and `note`, both optional, but a body with neither is refused ("nothing to change"); `note` must be a string of at most 200 characters, and `status`, `dish` or `customerId` are unknown fields. The kitchen's shape lists `id`, `dish`, `plates`, `status` and `note`. Two shapes for one record is normal: each audience gets its own list.

</details>

**Done when** a body of `{ "status": "paid" }` is refused, and neither response shape contains `internalNotes`.

## Before moving on
<!-- bite: 3cf1499b-ea28-43b3-b6e5-adae974131ca -->

You can parse input into a type, keep ownership in the query, answer 404 for someone else's record, list the fields that may leave, and keep a 500's detail in the log.

Each stage is now honest on its own. But Mama Put's other two bad-week problems, the browser that can't place orders and the metrics server falling over, come from the **order** of the stages, and from how they're measured. [[backend/01-foundations/05-the-request-lifecycle-3/index|The Request Lifecycle 3]] puts it all on a real server and puts the stages in the wrong order on purpose.

## Related
<!-- bite: aaf69273-5a78-4475-b259-cb22d8e23d89 -->

- [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs 1]]: parsing with a schema library, in depth.
- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]]: one error shape for the whole API.
- [[backend/07-auth/05-authorization-1/index|Authorization 1]]: roles, ownership, and 401 against 403 against 404.
- [[cybersecurity/14-api-security/03-authorization-and-bola|Authorization and BOLA]]: IDOR from the attacker's side.

## About this lesson
<!-- bite: d085099c-459d-4ead-976a-1d22ae8ef0d7 -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet". Its code is the earlier, run lab's, with the shop's products changed to Mama Put's dishes and plates.
- **Level:** intermediate. Backend section 01, part 2 of 3 on the request lifecycle.
- **Checked (once run):** the lab asserts the parser's output and its issues for unknown fields, a bad dish with 1.5 plates, plates as a string, and an array; `findById("o2")` returns Bola's order while `findOwned` returns nothing for Bola's and for a missing one; `GET /me`'s shape has no hash and the order's has no notes; and `toHttp` gives 422, 401 with `WWW-Authenticate`, 404, 409, and a bare 500 with the request id.
- **History:** split on 2026-12-01 from sections 4 to 6 of the August 2026 lesson "The Request Lifecycle".
