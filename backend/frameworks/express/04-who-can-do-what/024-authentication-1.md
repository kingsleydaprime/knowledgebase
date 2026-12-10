---
id: 73b7dfa1-7c7c-45ed-aeb2-c50d1c436dea
---

# Authentication 1: Passwords, Sessions and Tokens

Our API's only lock is one shared key, `jollof123`, that every cook knows and that never expires. So how does a backend find out *who* is calling, and keep passwords safe even if the database is stolen?

## Before you start
<!-- bite: b53e0406-f01b-49ed-95b7-d6caed5b8e68 -->

You should have the documented v1 and v2 API from [[backend/frameworks/express/03-designing-the-api-properly/023-api-docs-2|API Docs with OpenAPI 2]], on Postgres.

After this lesson you will be able to:

1. Store passwords safely, so even a stolen database doesn't give away anyone's password.
2. Explain sessions and tokens, and choose between them for a given client.
3. Create the users and refresh-token tables that the rest of authentication needs.

## What authentication is
<!-- bite: 7bdbdac9-3d5b-47a4-8c3b-9a9e37b8de00 -->

**Authentication is how your backend finds out *who* is making a request: the customer proves who they are once, by logging in, and from then on every request carries proof that it comes from them.** Every app you've ever logged into does this. You type your email and password once, and after that the app just *knows* it's you, on every screen, for days, until you log out or it asks you to log in again.

This is part 1 of 3. Here we store passwords properly, choose between sessions and tokens, and create the tables. Part 2 signs and refreshes tokens; part 3 puts the logged-in user on every request.

## Where we stopped
<!-- bite: 29589ed5-dc6c-4fbc-be58-83c499cccdc6 -->

API Docs with OpenAPI 2 ended by looking at our only "security": `X-Staff-Key: jollof123`.

1. It's **one shared secret**. Every cook knows it. When a cook leaves, every other cook needs a new key.
2. It **never expires**. Anyone who sees it once, in a log or over a shoulder, has it forever.
3. **Customers have no accounts.** Anyone can place an order, and nothing records whose order it is.

From this lesson, every order belongs to a customer, and the API knows which customer is calling. (Who is *allowed* to do what, like "only staff can change the menu" and "you can only see your own orders", is the next lesson, authorization. Here we first need to know who's who.)

## Think of it like this
<!-- bite: 01e37774-e7b9-44b7-bb0d-3af5ec9e5ac1 -->

When you first join Mama Put's regulars, you show your face and give your name (signing up). She writes you in her book. Next time, you show your face again and she checks the book (logging in).

But showing your face for every single plate would be slow. So once she recognises you, she gives you a **wristband** for the day. Every time you order, you just show the wristband. It's only good until evening (it **expires**), so if you lose it, nobody can use it for long.

At the end of the day, you can trade your wristband for a fresh one without showing your face again, as long as you also hand in a special **token card** she gave you. Each card can only be traded once.

The wristband is an **access token**. The card is a **refresh token**.

**Where the picture stops working.** Mama can see if someone else is wearing your wristband. A server can't: whoever holds a valid token *is* you, as far as the server knows. That's why tokens expire quickly and must be kept secret.

## Terms used in authentication
<!-- bite: 9dd93f3e-424b-4193-b613-aeafef28342a -->

1. **Authentication**: This is also written **authn**. It's proving who you are. Logging in is authentication.
2. **Authorization**: This is also written **authz**. It's deciding what you're allowed to do, once we know who you are. That's Authorization 1 and 2.
3. **Credential**: This is the thing you prove yourself with. Here, an email and a password.
4. **Password hash**: This is a scrambled version of a password, made by a one-way function. You can check a password against it, but you can't turn it back into the password. We store hashes, **never** passwords.
5. **Session**: This is a record the *server* keeps saying "this browser belongs to Ada", with a random session ID that the browser sends back, usually in a cookie.
6. **Token**: This is a piece of text the *client* keeps and sends with every request, usually in the `Authorization: Bearer <token>` header.

## Step 1: never store passwords
<!-- bite: 51269502-769a-454b-91cd-2573dc99067e -->

Here's the rule everything else rests on: **if your database is stolen, nobody's password should come with it.** People reuse passwords. If Ada's Mama Put password is also her email password, a leak from us empties her bank account.

So we store a **hash**. And not just any hash: a *slow* one designed for passwords. Fast hashes like SHA-256 are built to run billions of times a second, which is exactly what an attacker guessing passwords wants. Password hashes like **argon2** are deliberately slow and memory-hungry, so each guess costs real time and real memory, and they add a random **salt** to each hash, so two people with the same password get different hashes.

```bash
npm install argon2 jose
```

`src/auth/password.ts`:

```ts
import argon2 from "argon2";

export type PasswordHasher = {
  hash(password: string): Promise<string>;
  verify(hash: string, password: string): Promise<boolean>;
};

export const argon2Hasher: PasswordHasher = {
  hash: (password) => argon2.hash(password, { type: argon2.argon2id }),
  verify: (hash, password) => argon2.verify(hash, password),
};
```

Try it in a scratch file:

```ts
import { argon2Hasher } from "./src/auth/password.ts";

const hash = await argon2Hasher.hash("jollof-is-life");
console.log(hash);
// $argon2id$v=19$m=65536,t=3,p=4$<random salt>$<hash>

console.log(await argon2Hasher.verify(hash, "jollof-is-life"));  // true
console.log(await argon2Hasher.verify(hash, "jollof-is-lyf"));   // false
```

Run the first line twice. Predict: are the two hashes the same? They're different every time, because the salt is random. Yet `verify` works for both, because the salt and the settings are stored *inside* the hash text (`m=65536,t=3,p=4` means 64 MB of memory, 3 passes, 4 lanes). That's also why a hasher is a dependency: in tests we can pass a fast fake.

## Seeing a password stored
<!-- bite: fc326f25-6645-45a8-b60e-241efec8bd6c -->

Sign-up and login side by side. The password goes in on both sides; it is never stored.

![Storing passwords: at sign-up argon2id mixes the password with a random salt into a slow one-way hash that is stored in users.password_hash; at login argon2.verify checks the typed password against that hash and gives true or false](../../../images/ex-password-hash.svg)

## Step 2: sessions or tokens?
<!-- bite: 5e8dd4af-7783-40b9-a0ee-3bc99a2f9643 -->

Once Ada has logged in, how does the next request prove it's her? Two main ways:

**Sessions.** The server creates a record ("session `a8f3...` belongs to user 42"), stores it (in Postgres or Redis), and gives the browser the random ID in a cookie. Every request sends the cookie, and the server looks the session up.

1. Easy to end: delete the record and that login is over, immediately.
2. Needs a lookup on every request.
3. Fits websites best, because browsers send cookies automatically.

**Tokens (JWTs).** The server signs a small message ("user 42, customer, expires 15:00") and gives it to the client. Every request sends it in a header. The server checks the signature, with no lookup.

1. No lookup per request, and any service with the key can check it, which matters when we add a second service in Splitting Out a Microservice 1.
2. Fits phone apps and other programs best.
3. Hard to end early: a signed token stays valid until it expires, even if you change your mind.

Mama Put's main client is a **phone app**, and we'll soon have more than one service. So we use tokens, and we fix their weakness by making them **short-lived**: an access token lasts 15 minutes. To avoid logging in every 15 minutes, the app also gets a **refresh token** that we *do* store, so we can cancel it. That pair (short JWT plus stored, cancellable refresh token) gives most of the benefits of both.

(If you were building a website only, sessions with an `httpOnly` cookie are often the simpler, better choice. The `express-session` package does them. Neither choice is wrong. Choose for your clients.)

## Step 3: the tables
<!-- bite: 43e445cd-4969-408a-acba-63336b946204 -->

`migrations/008_create_users.sql`:

```sql
CREATE TABLE users (
  id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  email         text NOT NULL,
  name          text NOT NULL CHECK (length(name) BETWEEN 1 AND 80),
  password_hash text NOT NULL,
  role          text NOT NULL DEFAULT 'customer' CHECK (role IN ('customer', 'staff', 'admin')),
  created_at    timestamptz(3) NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX users_email_idx ON users (lower(email));
```

The unique index is on `lower(email)`, so `Ada@Example.com` and `ada@example.com` can't be two accounts.

`migrations/009_create_refresh_tokens.sql`:

```sql
CREATE TABLE refresh_tokens (
  id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id     bigint NOT NULL REFERENCES users (id) ON DELETE CASCADE,
  token_hash  text NOT NULL UNIQUE,
  expires_at  timestamptz NOT NULL,
  used_at     timestamptz,
  revoked_at  timestamptz,
  created_at  timestamptz NOT NULL DEFAULT now()
);
```

`migrations/010_orders_belong_to_customers.sql`:

```sql
ALTER TABLE orders ADD COLUMN customer_id bigint REFERENCES users (id);
CREATE INDEX orders_customer_id_idx ON orders (customer_id);
```

`customer_id` can be empty because the orders placed before this lesson have no customer. Every new order will have one.

Notice `refresh_tokens` stores a **hash** of the token too, not the token. If the table leaks, the tokens in it are useless.

## Your project so far
<!-- bite: 891f6a82-f0fd-4511-88f8-5f6143608703 -->

```text
mama-put-api/
├── package.json                  ← argon2 and jose added
├── migrations/
│   ├── 001 … 007
│   ├── 008_create_users.sql            ← NEW: users, roles, unique lower(email)
│   ├── 009_create_refresh_tokens.sql   ← NEW: hashed, expiring, single-use refresh tokens
│   └── 010_orders_belong_to_customers.sql ← NEW: orders.customer_id
└── src/
    └── auth/
        └── password.ts           ← NEW: argon2id hasher
```

Only the new files are shown. Nothing uses them yet; part 2 builds the tokens and the auth service.

## Common mistakes
<!-- bite: 3b53598a-a245-4cfa-b4d9-978f94e6d535 -->

1. **Storing passwords, or fast hashes of them.** Use argon2id (or bcrypt). Never MD5, SHA-1 or plain SHA-256 for passwords.
2. **No maximum password length.** A huge password makes argon2 eat your CPU. Cap it.

## Check your understanding
<!-- bite: b78a6039-c95c-48ee-9598-0bcb3cd5acbe -->

Try each one before you open the answer.

1. <!-- q: mcq id="2c7e17e4" -->
   Which of these should store Mama Put's customers' passwords?

   - [x] argon2id
   - [ ] SHA-256
   - [ ] MD5
   - [ ] The password itself, encrypted with a key in .env

   <details><summary>Answer</summary>

   Password hashes must be slow, so each guess costs an attacker real time. argon2id is built for that; MD5, SHA-1 and SHA-256 are built to be fast.

   </details>

2. <!-- q: mcq id="f6aeaf35" -->
   You hash the same password twice with argon2id. Are the two hashes the same?

   - [x] No; each has a different random salt, and verify works for both
   - [ ] Yes; the same password always gives the same hash
   - [ ] No, and only the first one can be verified
   - [ ] Yes, unless the server restarted

   <details><summary>Answer</summary>

   The salt is random each time, so the hashes differ. `verify` still works for both, because the salt and settings are stored inside the hash string.

   </details>

3. <!-- q: open id="de3d1c45" -->
   Mama Put's main client is a phone app, and a second service is coming later. Why does that point to tokens rather than sessions?

   <details><summary>Answer</summary>

   Phone apps don't send cookies the way browsers do, and a signed token can be checked by any service holding the key, without a shared session store. Tokens fit both.

   </details>

4. <!-- q: gap id="63d9844a" answers="15|fifteen" -->
   The weakness of a signed token is that it stays valid until it expires, so Mama Put keeps access tokens short-lived: they last ___ minutes.

   <details><summary>Answer</summary>

   15 minutes. A refresh token, which *is* stored and can be cancelled, gets a new one.

   </details>

5. <!-- q: open id="835fe2f3" -->
   Why does the users table use a unique index on `lower(email)` instead of on `email`?

   <details><summary>Answer</summary>

   So `Ada@Example.com` and `ada@example.com` can't become two accounts. Emails are compared without caring about capitals.

   </details>

## Practice
<!-- bite: 1b50a073-6316-496f-a756-c0cb3a7865db -->

1. In a scratch file, hash `"jollof-is-life"` with `argon2Hasher` five times and time it with `performance.now()`.
2. Then time five SHA-256 hashes of the same text (`createHash("sha256")` from `node:crypto`).

**Done when** you can say roughly how many times slower argon2id is than SHA-256 on your laptop, and why that difference protects passwords.

## Before moving on
<!-- bite: 3d76130e-248b-4566-a782-dd2f6e1e6077 -->

Passwords are hashed with argon2id, we've chosen short-lived tokens plus refresh tokens, and the tables are in place.

But nobody can log in yet. There's no token, nothing signs one, and nothing checks one.

**Next:** [[backend/frameworks/express/04-who-can-do-what/025-authentication-2|Authentication 2: Access and Refresh Tokens]]. Signing and checking JWTs, refresh tokens that rotate and catch thieves, and the auth service behind sign-up and login.

## Related
<!-- bite: 1a92ae3c-8333-4252-a22b-7d32d1ac3420 -->

- [[backend/07-auth/01-authentication-1/index|Authentication Flows]]: the idea in any framework
- [[backend/frameworks/express/03-designing-the-api-properly/023-api-docs-2|Previous: API Docs with OpenAPI 2]]

## About this lesson
<!-- bite: cdd36b7b-0a88-463b-a7e7-9dd64dd6b405 -->

**Level:** Intermediate. Lesson 24, part 1 of 3 on authentication, in [[backend/frameworks/express/index|Express]]. Covers password hashing with argon2id, sessions versus tokens, and the users and refresh-token tables. Split from the single "Authentication" lesson on 2026-12-09.

