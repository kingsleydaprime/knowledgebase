---
id: 7cdbea3c-1b22-4f91-a7dd-97eb7a3744d9
---

# REST Resources 2: Errors a Client Can Act On

**A good API error tells the client, in one shape every time, what went wrong and whether to fix the request, wait, or give up.**

## What an API error is
<!-- bite: 73bf151a-62e7-4cdb-9ea8-2dcc09d31996 -->

When a request fails, the client gets two things: the status code, which a program reads first, and a body, which says the details. Most APIs invent their own body: `{"error": "bad"}` here, `{"message": ..., "code": 12}` there. Then every client writes a different error handler for every endpoint.

RFC 9457 fixes the body. It's called **problem details**: a JSON object with `type`, `title` and `status`, sent with the content type `application/problem+json`. One shape for the whole API means one error handler in the phone app.

This lesson gives every failure in `api/` that shape, picks the right status for each, and makes sure a bug never crashes the server or shows its secrets.

## Before you start
<!-- bite: 27279335-c843-4ea1-ade7-4bd1a6baaf49 -->

You should have finished [[backend/03-api-engineering/01-rest-resources-1/index|REST Resources 1]]: you have `api/orders.ts`, and you watched a bad body crash it.

After this lesson you will be able to:

1. Choose between 400, 422, 404, 409 and 500 for a failed request.
2. Send any failure as `application/problem+json`.
3. Validate a body and report every bad field at once.
4. Turn an unexpected bug into a plain 500 while the details go to your logs.

## Where we stopped
<!-- bite: 0e40a4df-2f0f-48f6-af61-6aecdcb8c405 -->

`api/orders.ts` creates, reads and patches orders. But `{dish: jollof` stops the whole server, and an order for −3 plates of nothing is stored without complaint. Today we add `api/problem.ts`, a small error toolkit, and use it in `orders.ts`.

## Think of it like this
<!-- bite: 8eff2580-bf2f-43b9-8348-dc67e57e1538 -->

You hand the cashier a form with the plates box empty. A bad cashier says "No." and looks away. A good one says "You've left the plates box empty, and that dish name isn't on our menu", pointing at both boxes, so you fix them in one go.

And if the kitchen catches fire, the good cashier says "Sorry, we can't serve right now", not "the gas valve in cabinet 3 is broken and the key is under the mat".

**Where the picture stops working.** The client is usually a program, not a person. It can't read "you've left the box empty"; it needs a fixed code (`type`) to switch on and a field name to highlight. The words are for the developer reading the logs and for a message the app can show.

## Terms used in API errors
<!-- bite: fc274c41-e1d3-4647-a053-74f9daab8638 -->

1. **Problem details**: This is the standard error body from RFC 9457, with the fields `type`, `title`, `status` and optionally `detail` and `instance`.
2. **`type`**: This is a URL that names the kind of problem, such as `https://mamaput.example/problems/invalid-order`. Client code switches on it, so it never changes.
3. **`title`**: This is a short summary of that kind of problem, the same every time it happens.
4. **`detail`**: This is an explanation of this one occurrence, such as which JSON character was wrong.
5. **Extension member**: This is any extra field you add to a problem, such as `errors`, the list of bad fields.
6. **Validation**: This is checking that a body has the right fields with sensible values before you use it.
7. **Error boundary**: This is one place that catches every error nobody else caught, so it can answer 500 and log the cause.

## The shape of a problem
<!-- bite: 0d7fbe75-c915-4d1f-b184-ab0c56fe826c -->

![A problem+json error response, line by line: status, content type, type, title, status and the field errors](../../images/ba-problem-anatomy.svg)

`type` is the part your client's code relies on, so treat it like part of the API: once published, never rename it. `title` can be shown to a person. `errors` isn't in the RFC; the RFC allows extra fields, and a list of bad fields is the extra one almost every API needs.

## Which status code
<!-- bite: 8cf15bca-c948-4800-93ad-40f36f3ffdc6 -->

The server checks a request in an order, and the first check that fails picks the status:

![Which error status: check the JSON (400), the fields (422), that it exists (404), that it can happen now (409); a bug is 500](../../images/ba-which-status.svg)

## What each error status means
<!-- bite: ed401bcf-e1a6-483f-ba50-ba77d4eb6673 -->

1. **400 Bad Request**: the body can't even be read (broken JSON). The client sent garbage.
2. **422 Unprocessable Content**: the JSON is fine but the order is wrong (no dish, 0 plates). The client should fix those fields.
3. **404 Not Found**: there is no order 99.
4. **409 Conflict**: the order exists, but its state forbids this (paying a cancelled order).
5. **500 Internal Server Error**: our code failed. The client did nothing wrong, and may try again later.

## Two more, and the rule of thumb
<!-- bite: d58feed4-c4e4-43c7-b712-5c7e84f415de -->

Two more you'll meet in [[backend/07-auth/index|Auth]]: **401** means "we don't know who you are" (no login, or an expired one), and **403** means "we know who you are, and you're not allowed".

The rule of thumb: 4xx means "change your request", 5xx means "it's us". Clients and retry libraries act on exactly that split.

## Step 1: the error toolkit
<!-- bite: 2d24b31c-da0d-4b6a-94cb-d0bcf8960b66 -->

In `api/`, create `problem.ts`:

```ts
import type http from "node:http";

// RFC 9457: one error shape for the whole API, so a client writes one error handler.
export type FieldError = { field: string; message: string };
export type Problem = { type: string; title: string; status: number; detail?: string; errors?: FieldError[] };

const BASE = "https://mamaput.example/problems/";

export const problems = {
  badJson: (detail: string): Problem => ({ type: BASE + "bad-json", title: "The body is not valid JSON", status: 400, detail }),
  invalid: (errors: FieldError[]): Problem => ({ type: BASE + "invalid-order", title: "The order is not valid", status: 422, errors }),
  notFound: (detail: string): Problem => ({ type: BASE + "not-found", title: "Not found", status: 404, detail }),
  conflict: (detail: string): Problem => ({ type: BASE + "wrong-state", title: "The order can't do that now", status: 409, detail }),
  internal: (): Problem => ({ type: BASE + "internal", title: "Something went wrong on our side", status: 500 }),
};

export function sendProblem(res: http.ServerResponse, p: Problem): void {
  res.writeHead(p.status, { "Content-Type": "application/problem+json" }).end(JSON.stringify(p));
}

export async function readJson(req: http.IncomingMessage): Promise<{ ok: true; value: unknown } | { ok: false; problem: Problem }> {
  let text = "";
  for await (const chunk of req) text += chunk;
  try {
    return { ok: true, value: JSON.parse(text) };
  } catch (e) {
    return { ok: false, problem: problems.badJson((e as Error).message) };
  }
}

// Collect every mistake, not just the first, so the form can mark all the bad fields at once.
export function validateOrder(body: unknown): FieldError[] {
  const b = (typeof body === "object" && body !== null ? body : {}) as Record<string, unknown>;
  const errors: FieldError[] = [];
  if (typeof b.dish !== "string" || b.dish.trim() === "") errors.push({ field: "dish", message: "must be a dish name" });
  if (!Number.isInteger(b.plates) || (b.plates as number) < 1 || (b.plates as number) > 20)
    errors.push({ field: "plates", message: "must be a whole number from 1 to 20" });
  return errors;
}

// The last line of defence: a bug becomes a plain 500, and the details stay in your logs.
export function safe(handler: http.RequestListener): http.RequestListener {
  return async (req, res) => {
    try {
      await handler(req, res);
    } catch (e) {
      console.error("unhandled error", req.method, req.url, e);
      if (!res.headersSent) sendProblem(res, problems.internal());
    }
  };
}
```

## Step 1: what each piece does
<!-- bite: 03c96743-2317-48e2-8596-31b02d5e808e -->

1. **`problems`** is the full list of things that can go wrong, in one place. A new kind of failure means a new line here, so the list doubles as documentation.
2. **`readJson`** turns broken JSON into a 400 problem instead of a thrown error. It returns a result the caller must check, so forgetting is hard.
3. **`validateOrder`** checks every field and returns all the mistakes. Stopping at the first one makes a user fix the form, resubmit, and find the next error, one round trip per mistake.
4. **`safe`** wraps the whole handler. Any error that escapes becomes a 500 with no details, and the real error, stack and all, goes to `console.error`, which is your log.

## Step 2: use it in orders.ts
<!-- bite: 8e297394-bf03-48e5-b44d-1b97e23a66b2 -->

In `orders.ts`, import the toolkit, wrap the handler in `safe(...)`, and replace the two `JSON.parse(await readBody(req))` lines. The `POST` branch becomes:

```ts
if (req.method === "POST") {
  const body = await readJson(req);
  if (!body.ok) return sendProblem(res, body.problem);
  const errors = validateOrder(body.value);
  if (errors.length) return sendProblem(res, problems.invalid(errors));
  const { dish, plates } = body.value as { dish: string; plates: number };
  // ...create the order as before
}
```

Then make the item's 404 a `problems.notFound(...)`. In the `PATCH` branch, refuse to pay a cancelled order with `problems.conflict("order 7 is cancelled")`, and refuse any status that isn't `pending`, `paid` or `cancelled` with a 422.

**Done when** `orders.ts` never calls `JSON.parse` directly and every non-2xx answer goes through `sendProblem`.

## Step 3: predict, then run it
<!-- bite: d75c6e91-0854-4993-a689-cdbfe3e5759c -->

With the new `orders.ts` running, predict the status and `type` of each, then run them:

```bash
curl -i -X POST localhost:8080/orders -d '{dish: jollof'
curl -i -X POST localhost:8080/orders -d '{"dish":"","plates":0}'
curl -i localhost:8080/orders/99
```

<details><summary>What you should see</summary>

1. `400`, `type` ending `bad-json`, and the server is still running.
2. `422`, `type` ending `invalid-order`, and `errors` listing **both** `dish` and `plates`.
3. `404`, `type` ending `not-found`.

All three with `Content-Type: application/problem+json`.

</details>

Now create an order, cancel it with `PATCH`, then try to pay it. You should get 409.

**Done when** all four match, and the bad JSON no longer stops the server.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py rest-resources-2/typescript` runs the tests and checks this page still shows the same code. The test also throws an error containing a fake password and checks it never reaches the client.

## What the client sees, and what you log
<!-- bite: 950e16c3-d69d-4cdc-b705-efecc8af8055 -->

The 500 says only "Something went wrong on our side". Everything useful (the stack trace, the SQL, the value that broke it) is in your log, keyed by method and URL. Never put those in the response: a stack trace tells an attacker your file layout and library versions, and an error message can contain a password from a connection string.

A later improvement: give each request an id, put it in the log line and in the problem as `instance`, so a customer can quote "request a1b2" and you find their exact error. [[backend/08-cross-cutting/04-error-handling/index|Error Handling]] goes further: stable error codes, errors from other services, and why expected failures aren't exceptions.

## Check your understanding
<!-- bite: 941b9820-ac8c-4f21-9c0c-f0d4999efb3c -->

Try each one before you open the answer.

1. <!-- q: mcq id="7c2e5b19" -->
   A client sends `{"dish": "suya", "plates": "two"}`. The JSON parses fine. Which status fits best?

   - [ ] 400 Bad Request
   - [x] 422 Unprocessable Content
   - [ ] 404 Not Found
   - [ ] 500 Internal Server Error

   <details><summary>Answer</summary>

   422. The JSON is valid, so it isn't 400; the problem is that `plates` isn't a whole number from 1 to 20. Saying which field is wrong lets the client fix it.

   </details>

2. <!-- q: mcq id="e19a0f47" -->
   Order 31 was cancelled. A client sends `PATCH /orders/31` with `{"status":"paid"}`. Which status fits best?

   - [ ] 404 Not Found
   - [ ] 422 Unprocessable Content
   - [x] 409 Conflict
   - [ ] 200 OK

   <details><summary>Answer</summary>

   409. Order 31 exists and the body is valid; it's the order's current state that forbids the change.

   </details>

3. <!-- q: exact id="3b8d6a52" answer="2" -->
   `validateOrder` is given `{"dish": "", "plates": 25}`. How many field errors does it return?

   <details><summary>Answer</summary>

   2: `dish` is empty, and 25 plates is over the limit of 20. It collects every mistake, not just the first.

   </details>

4. <!-- q: gap id="c6f40e88" answers="application/problem+json" -->
   An RFC 9457 error response is sent with the content type ___.

   <details><summary>Answer</summary>

   `application/problem+json`.

   </details>

5. <!-- q: open id="9a5d27c3" -->
   A teammate's 500 handler returns `{"error": err.message, "stack": err.stack}` "so the frontend team can debug faster". Give two reasons not to, and say what to do instead.

   <details><summary>Answer</summary>

   The stack shows file paths, library names and versions an attacker can look up; and error messages can carry secrets or customer data (a connection string, another user's email). Instead, return a plain 500 problem, log the full error on the server, and put a request id in both so the frontend team can find the log line.

   </details>

## Before moving on
<!-- bite: ee7507de-aa33-4431-85e3-5f10d17371e9 -->

Every response now has a fixed shape. That's a promise to every client, and promises are hard to change. Mama Put now wants prices in kobo and orders with several dishes, and the phone app already shipped expecting the old shape. In [[backend/03-api-engineering/03-versioning/index|Versioning]] we change the API without breaking the phones already in people's pockets.

## Related
<!-- bite: d487b460-3457-4b88-88e2-60b9ce8ad739 -->

- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]]: error codes, dependency errors and logging in depth.
- [[backend/07-auth/index|Auth]]: where 401 and 403 come from.
- [[cybersecurity/14-api-security/index|API security]]: what leaked error details give an attacker.

## About this lesson
<!-- bite: 32f379e1-d674-4d22-b2d6-6d4f1e12628c -->

- **Level:** beginner to intermediate. Part 2 of 2 on REST resources, in backend section 03.
- **Checked:** the lab sends broken JSON (400 problem), an invalid order (422 with the field list), a good order (201), and a handler that throws an error containing a fake password (500, and the password not in the response); the pictures come from `scripts/diagrams/backend_api.py`. The body shape follows RFC 9457 (Problem Details for HTTP APIs), which replaced RFC 7807 in 2023; 422 is named "Unprocessable Content" in RFC 9110.
