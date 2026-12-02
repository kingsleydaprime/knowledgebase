---
id: d1d6ee1b-8acd-46ae-b3e0-5d5a6a354de2
---

# Validation and DTOs 2: DTOs, Mass Assignment and Leaks

**A DTO (data transfer object) is the shape of data on the wire, kept separate from the shape in your database; one shape for what a client may send and another for what it's shown stops a request setting fields it shouldn't, and stops a response leaking fields nobody meant to send.**

## What a DTO is
<!-- bite: d6e4ed69-8739-4a23-88de-fb99cadb2838 -->

Mama Put's customers table has a name and an email, which a customer may change. It also has a password hash, a role, a wallet balance and notes the support staff write. A customer must never set those, and never see the last two.

The quickest code uses one shape for everything: copy the request body onto the database row, save it, send the row back. That one shape is the bug. A **DTO** is a separate type for each direction of the wire: `UpdateProfile` for what comes in, `CustomerView` for what goes out. The database row stays inside.

## Before you start
<!-- bite: fee7bfa5-3ccf-415b-8a78-d34a64a8c045 -->

You should have finished [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs 1]]: you have `api/parse.ts`, and you know why a parser names the fields it copies.

After this lesson you will be able to:

1. Explain mass assignment and show it happening.
2. Keep input and output shapes separate from the database row.
3. Map a row to a view that can't leak a column added later.
4. Say what separate shapes let you change without breaking clients.

## Where we stopped
<!-- bite: c17921b0-bc75-48d5-addb-bd62ab75be42 -->

`api/parse.ts` turns order bodies into `NewOrder`. Customers can now edit their profile with `PATCH /me`. Today we add `api/dto.ts`: the trusting way to do it, and the careful way, side by side.

## Think of it like this
<!-- bite: 42defaa9-5da4-4d29-88fa-dcc3262baba3 -->

At Mama Put, a customer fills in a form to change their phone number. A lazy clerk photocopies the whole form into the customer's file. One customer writes, in the margin, "Also: I'm now the manager, and my account has ₦999,999." The lazy clerk copies that too.

A careful clerk copies only the boxes on the form, by name, into the file. And when a customer asks to see their file, the careful clerk writes out a summary card (name, email, member since) instead of handing over the whole folder, with the staff's notes inside.

**Where the picture stops working.** A clerk might notice the strange note in the margin. Code doesn't notice anything; it copies whatever the rule says to copy, which is why the rule has to name the fields.

## Terms used in this lesson
<!-- bite: 014e6971-fb7e-4b29-94a4-0bcffb7af541 -->

1. **DTO (data transfer object)**: This is a type for data crossing the wire, in or out, separate from the type the database stores.
2. **Entity, or row**: This is the database's shape for something, with every column, including private ones.
3. **Mass assignment**: This is copying a request's fields onto a row without naming them, so a client can set any column, such as `role`.
4. **View**: This is the output DTO, the shape a client is shown.
5. **Allowlist**: This is a list of what's allowed, with everything else refused. A denylist lists what's refused, and misses whatever you forgot.

## What a DTO is for
<!-- bite: 89fe1cae-accd-49f9-94c6-483881b59946 -->

Keeping the wire's shapes apart from the database's buys three things:

1. **Nothing gets in that you didn't name.** The input DTO lists the fields a client may set; `role` isn't one of them.
2. **Nothing gets out that you didn't name.** The view lists what a client sees; `passwordHash` isn't in it, and neither is a column someone adds next year.
3. **Each side can change alone.** Rename `createdAt` to `joinedAt` in the database, and only the mapping changes; clients still see `memberSince`.

## Two directions, three shapes
<!-- bite: 22f8eb5b-6574-4995-a98b-1f4c4869592c -->

The two directions differ anyway: what you send to create something has no `id`, while what you get back does. One type for both ends up with every field optional and no guarantees.

![Three shapes for a customer: UpdateProfile (name, email) comes in and is applied to the CustomerRow (eight columns, including passwordHash, role, walletKobo and internalNotes); toView maps the row to CustomerView (id, name, email, memberSince), which goes out](../../images/bx-dto.svg)

## Step 1: both ways
<!-- bite: cb732f2e-7760-47fe-ad4d-22e2a36974dc -->

Create `api/dto.ts`:

```ts
export type FieldError = { field: string; message: string };
export type Result<T> = { ok: true; value: T } | { ok: false; errors: FieldError[] };

// What the database stores about a customer: some of it no client should ever set, and some no client should see.
export type CustomerRow = {
  id: number; name: string; email: string; passwordHash: string;
  role: "customer" | "admin"; walletKobo: number; internalNotes: string; createdAt: Date;
};

// The two shapes on the wire: what a customer may send to change their profile, and what any client is shown.
export type UpdateProfile = { name?: string; email?: string };
export type CustomerView = { id: number; name: string; email: string; memberSince: string };

// The trusting way, in one line each: copy the body onto the row, and send the row back.
export const updateTrusting = (row: CustomerRow, body: Record<string, unknown>) => ({ ...row, ...body }) as CustomerRow;
export const showTrusting = (row: CustomerRow) => JSON.stringify(row);

// The careful way: parse the body into UpdateProfile, apply only its fields, and map the row to a view.
export function parseUpdate(input: unknown): Result<UpdateProfile> {
  const b = (typeof input === "object" && input !== null && !Array.isArray(input) ? input : {}) as Record<string, unknown>;
  const errors: FieldError[] = [];
  const out: UpdateProfile = {};
  for (const [k, v] of Object.entries(b)) {
    if (k === "name" && typeof v === "string" && v.trim().length >= 1 && v.length <= 80) out.name = v.trim();
    else if (k === "email" && typeof v === "string" && /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v)) out.email = v.toLowerCase();
    else if (k === "name" || k === "email") errors.push({ field: k, message: k === "name" ? "must be 1 to 80 characters" : "must be an email address" });
    else errors.push({ field: k, message: "can't be changed here" });
  }
  return errors.length ? { ok: false, errors } : { ok: true, value: out };
}

export const applyUpdate = (row: CustomerRow, u: UpdateProfile): CustomerRow => ({ ...row, ...u });

export const toView = (row: CustomerRow): CustomerView =>
  ({ id: row.id, name: row.name, email: row.email, memberSince: row.createdAt.toISOString().slice(0, 10) });
```

The trusting functions are each one line, which is exactly why they turn up in real code. The careful ones are longer only because they name things.

**Done when** `api/dto.ts` exists.

## Step 2: mass assignment
<!-- bite: 0aba54bf-1a6e-4dec-a733-5eeba702dc03 -->

Ada is a customer with ₦5,000 in her wallet. Send `{ "name": "Ada O.", "role": "admin", "walletKobo": 99999900 }` to the trusting update, then to `parseUpdate`.

<details><summary>What you should see</summary>

Trusting: Ada is now an admin with 99,999,900 kobo, ₦999,999. Careful: refused, "role can't be changed here" and "walletKobo can't be changed here", and nothing is applied. A real profile change, `" Ada O. "` and `Ada@Example.NG`, is applied as `Ada O.` and `ada@example.ng`, and her role stays `customer`.

This has happened to real companies: in 2012 a user gained commit rights to the Rails project on GitHub this way. Some frameworks bind a body straight onto a model by default, so check yours. Refusing the unknown fields, rather than quietly dropping them, also tells you someone tried.

</details>

![The same body sent two ways: the trusting update makes Ada an admin with ₦999,999; parseUpdate refuses role and walletKobo and changes nothing](../../images/bx-mass-assignment.svg)

**Done when** the trusting update made Ada an admin and the careful one didn't.

## Step 3: what a response shows
<!-- bite: 37a1a0bc-b82f-45ba-a31c-f41b522ce30e -->

Send Ada's row back the trusting way, then through `toView`.

<details><summary>What you should see</summary>

The trusting response has all 8 columns, including the Argon2 password hash and "asked for a refund twice in November". The view has 4: `id`, `name`, `email`, `memberSince`. Leaked hashes can be cracked offline at leisure, and staff notes were never meant for the customer to read. Neither shows up in testing, because the app only displays the fields it knows about; the rest is still in the response, for anyone who opens the network tab.

</details>

**Done when** the view showed exactly 4 fields.

## Step 4: a column added next year
<!-- bite: d13be4d3-cd8d-49d4-82eb-606d0eff20f9 -->

A migration adds `bvn` (the customer's bank verification number) to the customers table. Send the new row both ways.

<details><summary>What you should see</summary>

The trusting response now includes the BVN, for every customer, on every profile request, and nobody changed a line of API code. The view doesn't, because it names its fields: a new column stays private until someone decides to show it. This is the allowlist idea again. A denylist ("send everything except `passwordHash`") would have leaked the BVN.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py validation-and-dtos-2/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** the BVN stayed out of the view.

## Your turn
<!-- bite: 6d6bd8a2-1623-40d2-8bae-2b077be924a7 -->

On your own, without the lab: Mama Put staff use `PATCH /admin/customers/:id`, where an admin may change a customer's role and add internal notes, but not the wallet (that only moves through payments). Design the DTOs for this endpoint: what comes in, what goes out, and how they differ from the customer's own.

<details><summary>What you should see</summary>

A separate input DTO, `AdminUpdateCustomer = { role?: "customer" | "admin"; internalNotes?: string }`, parsed by its own function, so the customer's `parseUpdate` never learns about `role`. `walletKobo` is still refused: no DTO includes it, because money only moves through the ledger. The output can be a bigger view, `AdminCustomerView`, which adds `role`, `walletKobo` and `internalNotes` but still not `passwordHash`, because no screen needs it. The endpoint checks the caller is an admin before parsing anything. One shape per audience and direction is more types, but each one says exactly who can see and set what.

</details>

**Done when** your design has no DTO that includes the wallet or the password hash.

## Check your understanding
<!-- bite: 518b61c1-860f-45cb-ace2-f77124b0a622 -->

Try each one before you open the answer.

1. <!-- q: mcq id="67b83367" -->
   What is mass assignment?

   - [ ] sending many requests at once
   - [x] copying a request's fields onto a database row without naming them, so a client can set columns like `role`
   - [ ] updating many rows in one query
   - [ ] validating many fields at once

   <details><summary>Answer</summary>

   The client sends a field you didn't expect, and the copy takes it, because it copies everything.

   </details>

2. <!-- q: exact id="4f343993" answer="2" -->
   A customers row has `id`, `name`, `email`, `phone`, `passwordHash`, `role` and `createdAt`. The response sends every column except `passwordHash` and `role`. A migration adds `bvn` and `dateOfBirth`. How many private columns does the response now leak?

   <details><summary>Answer</summary>

   2: `bvn` and `dateOfBirth`. A denylist only hides what it lists, so new columns go out by default.

   </details>

3. <!-- q: mcq id="0a2ade2b" -->
   Why have separate DTOs for creating an order and showing one?

   - [x] creating has no `id`, status or timestamps, which showing does, so one type would make them all optional
   - [ ] the database needs two tables
   - [ ] JSON can't hold both
   - [ ] it makes requests faster

   <details><summary>Answer</summary>

   With one type, nothing is guaranteed: the client might send an `id`, and code reading an order can't rely on one being there.

   </details>

4. <!-- q: mcq id="ec0a03cf" -->
   A request to `PATCH /me` includes `"role": "admin"`. What's the best response?

   - [ ] apply it if the user is logged in
   - [ ] drop it silently and apply the rest
   - [x] refuse the request, naming `role` as a field that can't be changed here
   - [ ] return 500

   <details><summary>Answer</summary>

   Refusing changes nothing and tells you someone tried. Dropping it also keeps you safe, but hides the attempt.

   </details>

5. <!-- q: open id="33826d9d" -->
   A teammate says "We don't need DTOs; the front end only displays name and email anyway." Explain why that's not a defence, and name one thing an attacker could do with the full row.

   <details><summary>Answer</summary>

   What the front end displays has nothing to do with what the API sends: the whole JSON response reaches the phone or browser, and anyone can read it in the network tab or with curl. With the full row they'd have the password hash to crack offline, the staff's private notes, and any column added later, such as a BVN. And without an input DTO the same attitude lets them set `role` or `walletKobo`. The API has to decide what crosses the wire, whatever the front end does with it.

   </details>

## Before moving on
<!-- bite: 04807025-b4c5-4e33-948a-3757cd2b7ee7 -->

Requests are parsed and responses are shaped. But the API itself reads settings: the database address, the payment provider's secret key. [[backend/08-cross-cutting/03-configuration-and-secrets/index|Configuration and Secrets]] parses those the same way, once, when the server starts.

## Related
<!-- bite: cb41e092-ce8f-4c29-836a-05d3f4f21b57 -->

- [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs 1]]: the parser this lesson builds on.
- [[backend/15-testing-and-hardening/11-breaking-it-operations/index|Breaking It: Operations]]: testing that the password hash never reaches a response.
- [[cybersecurity/04-web-security/index|Web security]]: mass assignment among the other ways in.

## About this lesson
<!-- bite: b5a4e9a5-b974-4df4-991c-ef0d73a959ca -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 08, part 2 of 2 on validation and DTOs.
- **Checked (once run):** the lab asserts: the trusting update makes Ada an admin with 99,999,900 kobo; `parseUpdate` refuses `role` and `walletKobo`, and applies a real change while her role stays `customer`; the trusting response has the password hash and `toView` has exactly `id`, `name`, `email`, `memberSince`; after adding `bvn` to the row, the trusting response includes it and the view doesn't. The 2012 GitHub incident is history, not part of the lab.
- **History:** written on 2026-12-01 from the "What a DTO is for" part of the August 2026 note "Validation and DTOs".
