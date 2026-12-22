---
id: 57132194-6002-4194-ac4d-4a742970afab
---

# Authentication 2: Access and Refresh Tokens

**An access token is a short-lived, signed piece of text the phone sends with every request; a refresh token is a long-lived, single-use secret it sends only to get a new access token.**

## Before you start
<!-- bite: 61f1dc0f-9574-404a-8b96-8176138c98b4 -->

You should have the password hasher and the `users` and `refresh_tokens` tables from [[backend/frameworks/express/04-who-can-do-what/025-authentication-1|Authentication 1]].

After this lesson you will be able to:

1. Sign and check access tokens with a pinned algorithm, issuer and audience.
2. Make refresh tokens that are random, stored only as hashes, and single-use.
3. Build sign-up, log-in, refresh and log-out, with rotation and reuse detection.

## What access and refresh tokens are
<!-- bite: 05daa462-ff14-41b7-8b09-adab2bc9d5c3 -->

In part 1 we chose tokens and built the tables. So how does a server sign a token nobody can forge, and how does the phone stay logged in for days with a token that lasts only 15 minutes? Together they keep someone logged in for weeks while any one stolen access token is useful for only 15 minutes.

This is part 2 of 3. We sign and check access tokens, make refresh tokens, and write the auth service that hands out both.

## Where we stopped
<!-- bite: 6415177b-10c6-4509-bd8a-cc8f9a70dd61 -->

Part 1 left us with hashed passwords and empty tables. Nothing can issue a token yet, and `X-Staff-Key` is still the only lock.

## Terms used in this lesson
<!-- bite: 3825f69a-2579-49fc-aaf1-c7802f988c87 -->

1. **JWT**: This stands for **JSON Web Token**. It's a token that carries information (like "user 42, role customer, expires at 3pm") plus a signature, so the server can check it wasn't changed without looking anything up.
2. **Access token**: This is a short-lived token (ours lasts 15 minutes) sent with every request.
3. **Refresh token**: This is a long-lived, single-use token used only to get a new access token, so the customer doesn't have to log in every 15 minutes.

## Step 1: signing and checking access tokens
<!-- bite: 8b2a6905-5d55-4dd5-b443-80a2e7b6e5f1 -->

`src/auth/auth.types.ts`:

```ts
export type Role = "customer" | "staff" | "admin";
export type AuthUser = { id: string; role: Role };
```

`src/auth/tokens.ts`:

```ts
import { SignJWT, jwtVerify } from "jose";
import { z } from "zod";
import type { AuthUser } from "./auth.types.ts";

const ISSUER = "mama-put-api";
const AUDIENCE = "mama-put-app";

const ClaimsSchema = z.object({
  sub: z.string().regex(/^\d+$/),
  role: z.enum(["customer", "staff", "admin"]),
});

export function createAccessTokens(secret: string) {
  const key = new TextEncoder().encode(secret);

  return {
    sign(user: AuthUser) {
      return new SignJWT({ role: user.role })
        .setProtectedHeader({ alg: "HS256" })
        .setSubject(user.id)
        .setIssuer(ISSUER)
        .setAudience(AUDIENCE)
        .setIssuedAt()
        .setExpirationTime("15m")
        .sign(key);
    },

    async verify(token: string): Promise<AuthUser> {
      const { payload } = await jwtVerify(token, key, {
        issuer: ISSUER,
        audience: AUDIENCE,
        algorithms: ["HS256"],
      });
      const claims = ClaimsSchema.parse(payload);
      return { id: claims.sub, role: claims.role };
    },
  };
}

export type AccessTokens = ReturnType<typeof createAccessTokens>;
```

A JWT is three pieces of base64url joined by dots: a **header** (`{"alg":"HS256"}`), a **payload** (`{"sub":"42","role":"customer","exp":...}`) and a **signature**. The signature is made from the first two plus our secret key. Change one letter of the payload (`"role":"admin"`) and the signature no longer matches, so `jwtVerify` refuses it.

Paste a token into a JWT decoder website and you'll see the payload in plain text. **A JWT is signed, not encrypted.** Never put anything secret in it. A user id and a role are fine.

Each option in `jwtVerify` closes a real hole:

1. **`algorithms: ["HS256"]`**: only accept the one algorithm we use. Some old libraries accepted a token that said `"alg": "none"` and skipped the check entirely.
2. **`issuer` and `audience`**: only accept tokens *we* made *for this app*. When there's a second service with its own tokens, this stops one service's tokens working at another.
3. **Expiry**: `jwtVerify` checks `exp` automatically. A token from yesterday is refused.

And then we still run the payload through zod. The signature proves *we* made it; zod proves it has the shape our code expects.

The secret goes in `.env`. Make a long random one:

```bash
node -e "console.log(require('node:crypto').randomBytes(32).toString('base64url'))"
```

```text
JWT_SECRET=<paste it here>
```

Anyone with this secret can make tokens for any user, including admins. Treat it like the database password.

## Step 2: refresh tokens
<!-- bite: cb94e90b-17b2-4a25-96a0-e458917eb5a6 -->

A refresh token doesn't need to carry information, it just needs to be impossible to guess. So it's 32 random bytes, and we keep only its hash:

```ts
// src/auth/refresh-tokens.ts
import { randomBytes, createHash } from "node:crypto";

export function newRefreshToken() {
  return randomBytes(32).toString("base64url");
}

export function hashToken(token: string) {
  return createHash("sha256").update(token).digest("hex");
}
```

Wait, didn't Step 1 say "never use a fast hash"? For **passwords**, yes, because people choose guessable passwords and an attacker can try millions. A refresh token is 32 *random* bytes: there are more possible tokens than atoms in the planet, so guessing is hopeless however fast the hash. A fast hash is right here, and it lets us look the token up by its hash in one indexed query.

The repository, in `src/auth/refresh-tokens.pg-repository.ts`, has four methods: `create(userId, tokenHash, expiresAt)`, `findByHash(tokenHash)`, `revokeAllForUser(userId)`, and the important one:

```ts
async markUsed(id: string): Promise<boolean> {
  const result = await pool.query(
    "UPDATE refresh_tokens SET used_at = now() WHERE id = $1 AND used_at IS NULL",
    [id],
  );
  return result.rowCount === 1;
},
```

Recognise it? It's the last-plate trick from [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]. If two requests try to use the same refresh token at the same moment, only one `UPDATE` matches `used_at IS NULL`. The other gets `false`.

## Step 3: the auth service
<!-- bite: 6b23be6e-6819-4673-84ac-23d85706777f -->

`src/auth/auth.schemas.ts`:

```ts
import { z } from "zod";

const Email = z.string().trim().toLowerCase().max(254).pipe(z.email());
const Password = z.string().min(10, "Use at least 10 characters").max(128);

export const SignupSchema = z.object({
  email: Email,
  name: z.string().trim().min(1).max(80),
  password: Password,
});

export const LoginSchema = z.object({ email: Email, password: z.string().max(128) });
export const RefreshSchema = z.object({ refreshToken: z.string().min(20).max(200) });
```

Notice the password has a **maximum**, 128. argon2 is deliberately slow, so a 10-megabyte "password" would tie up the server. Length rules: at least 10, at most 128, and no silly "must contain a symbol" rules. Length beats complexity.

`src/auth/auth.service.ts`:

```ts
import { AppError, conflict } from "../shared/errors.ts";
import type { PasswordHasher } from "./password.ts";
import type { AccessTokens } from "./tokens.ts";
import type { UsersRepository, RefreshTokensRepository } from "./auth.repositories.ts";
import { newRefreshToken, hashToken } from "./refresh-tokens.ts";

const REFRESH_TOKEN_DAYS = 30;
const DAY_MS = 24 * 60 * 60 * 1000;

const wrongLogin = () =>
  new AppError("unauthenticated", "wrong-email-or-password", "The email or password is wrong.");
const badRefresh = (code: string) =>
  new AppError("unauthenticated", code, "Please log in again.");

export function createAuthService(deps: {
  users: UsersRepository;
  refreshTokens: RefreshTokensRepository;
  accessTokens: AccessTokens;
  hasher: PasswordHasher;
  dummyHash: string;
}) {
  const { users, refreshTokens, accessTokens, hasher, dummyHash } = deps;

  async function issueTokens(user: { id: string; role: "customer" | "staff" | "admin" }) {
    const refreshToken = newRefreshToken();
    await refreshTokens.create(user.id, hashToken(refreshToken), new Date(Date.now() + REFRESH_TOKEN_DAYS * DAY_MS));
    return {
      accessToken: await accessTokens.sign({ id: user.id, role: user.role }),
      refreshToken,
      expiresIn: 15 * 60,
    };
  }

  return {
    async signup(input: { email: string; name: string; password: string }) {
      if (await users.findByEmail(input.email)) {
        throw conflict("email-taken", "An account with this email already exists. Try logging in.");
      }
      const user = await users.create({
        email: input.email,
        name: input.name,
        passwordHash: await hasher.hash(input.password),
      });
      return issueTokens(user);
    },

    async login(input: { email: string; password: string }) {
      const user = await users.findByEmail(input.email);
      const passwordOk = await hasher.verify(user?.passwordHash ?? dummyHash, input.password);
      if (!user || !passwordOk) throw wrongLogin();
      return issueTokens(user);
    },

    async refresh(refreshToken: string) {
      const record = await refreshTokens.findByHash(hashToken(refreshToken));
      if (!record || record.revokedAt || record.expiresAt.getTime() < Date.now()) {
        throw badRefresh("invalid-refresh-token");
      }
      if (!(await refreshTokens.markUsed(record.id))) {
        await refreshTokens.revokeAllForUser(record.userId);
        throw badRefresh("refresh-token-reused");
      }
      const user = await users.findById(record.userId);
      if (!user) throw badRefresh("invalid-refresh-token");
      return issueTokens(user);
    },

    async logout(refreshToken: string) {
      const record = await refreshTokens.findByHash(hashToken(refreshToken));
      if (record) await refreshTokens.revokeAllForUser(record.userId);
    },
  };
}
```

Four careful decisions are hiding in there. Each one is a real attack being stopped.

**1. Login never says which part was wrong.** "No account with that email" tells an attacker which emails are customers. So both cases give the same answer: "The email or password is wrong."

**2. Login takes the same time either way.** If the email doesn't exist and we answered straight away, it would reply in 2 ms; a real account with a wrong password takes about 50 ms, because argon2 runs. An attacker can *time* the answer and learn which emails exist anyway. So when there's no user, we still run `verify` against a **dummy hash**, made once at startup. Both paths take the same time.

**3. Refresh tokens are single-use, and they rotate.** Every refresh gives back a *new* refresh token and marks the old one used. So a stolen refresh token stops working the moment the real app uses it.

**4. Reuse means theft.** If a refresh token that's *already been used* comes back, two people have it: the real app and a thief. We can't tell which is which, so we revoke **every** refresh token that user has. Both get logged out; the real customer logs in again with their password, and the thief can't. This is called **refresh token rotation with reuse detection**.

And signup checks for an existing email for a friendly message, but there's still a tiny race (two signups with the same email at the same moment). The unique index catches it: map Postgres error `23505` ("unique violation") to the same `email-taken` conflict in `users.create`, just like we mapped `23503` in Data with PostgreSQL 3.

## Seeing the two tokens
<!-- bite: e5678b6a-5d9e-4192-a9af-0f02d03055b5 -->

Here is the life of both tokens, including what happens when a thief replays an old refresh token.

![Access and refresh tokens: login gives a 15-minute signed access token (expiresIn 900) and a 30-day refresh token stored as a SHA-256 hash; every request sends the access token; refreshing marks the old refresh token used and gives a new pair; an old refresh token used again revokes every refresh token for that user with 401 refresh-token-reused](../../../images/ex-token-refresh.svg)

## The TypeScript in this lesson
<!-- bite: dcb04938-eb94-4b93-8c1c-1416e18d348a -->

1. **`import { SignJWT, jwtVerify } from "jose"`**: **Named imports**: take these two specific things from the package. A package can export many things; braces pick the ones you need.
2. **`new SignJWT({...}).setSubject(...).setIssuer(...)...sign(key)`**: A **builder**: each method sets one thing and returns the same builder, so you can chain them, and the last call (`sign`) produces the result. It reads like a sentence.
3. **`new TextEncoder().encode(secret)`**: Turns text into raw bytes (a `Uint8Array`), which is what signing keys are made of.
4. **`Promise<AuthUser>`** on `verify`: the function is `async`, so it returns a promise; once awaited, it's an `AuthUser`.

## The TypeScript in this lesson, continued
<!-- bite: 6ff334d9-ef17-4661-86bb-8fa3df24f440 -->

The rest of the TypeScript this lesson used.

5. **`user?.passwordHash ?? dummyHash`**: Read it in two parts. `user?.passwordHash`: if `user` is `null`, stop and give `undefined` instead of crashing. Then `?? dummyHash`: if that's `undefined`, use the dummy. Together: "the user's hash if there is a user, otherwise the dummy".
6. **`if (!(await refreshTokens.markUsed(record.id)))`**: The brackets matter. `await` first, to get the true or false, then `!` to flip it. Without the inner brackets, `!` would apply to the promise itself, which is always "something", so `!promise` is always false.
7. **`24 * 60 * 60 * 1000`**: Milliseconds in a day, written so you can read it: hours, minutes, seconds, milliseconds.

## Your project so far
<!-- bite: 51378603-d533-42b6-99d6-b18ce4afcf99 -->

```text
mama-put-api/
├── .env                          ← now also JWT_SECRET
└── src/
    └── auth/
        ├── auth.types.ts         ← NEW: Role, AuthUser
        ├── auth.schemas.ts       ← NEW: Signup, Login, Refresh
        ├── auth.repositories.ts  ← NEW: UsersRepository, RefreshTokensRepository types
        ├── users.pg-repository.ts           ← NEW (maps 23505 to email-taken)
        ├── refresh-tokens.pg-repository.ts  ← NEW (markUsed is the atomic check)
        ├── password.ts
        ├── tokens.ts             ← NEW: sign and verify access tokens
        ├── refresh-tokens.ts     ← NEW: random tokens and their SHA-256 hashes
        └── auth.service.ts       ← NEW: signup, login, refresh (rotation and reuse detection), logout
```

Only `auth/` changed. No route calls the service yet; part 3 adds the routes.

## Common mistakes
<!-- bite: 5a951b23-c6f9-47a3-81f1-330e4f661bad -->

1. **"No account with that email."** It tells attackers who your customers are. One message for both cases, and the same timing.
2. **Secrets in JWTs.** They're readable by anyone. Ids and roles only.
3. **Accepting any algorithm, issuer or audience.** Pin all three in `jwtVerify`.
4. **Long-lived access tokens.** A stolen 30-day token is a 30-day problem. Keep access short and refresh with rotation.
5. **Refresh tokens stored in plain text.** Store their hashes.
6. **A weak or committed `JWT_SECRET`.** Anyone with it can become admin. Long, random, in `.env`, never in git.

## Check your understanding
<!-- bite: 13941020-bc51-4a72-9ec0-ab022c6f1fe3 -->

Try each one before you open the answer.

1. <!-- q: open id="a4b52c75" -->
   Why does Mama Put use argon2 for passwords but plain SHA-256 for refresh tokens?

   <details><summary>Answer</summary>

   Passwords are chosen by people and often guessable, so each guess must be slow and expensive. Refresh tokens are 32 random bytes, impossible to guess however fast the hash, so a fast hash is fine and lets us look them up quickly.

   </details>

2. <!-- q: open id="f1dcb300" -->
   A thief copies Ada's refresh token. Ada's app refreshes first. What happens when the thief tries to use it?

   <details><summary>Answer</summary>

   Ada's refresh marked that token used and gave her a new one. The thief's attempt finds a used token, so it's treated as theft: every refresh token for Ada is revoked and the thief gets 401 `refresh-token-reused`. Ada logs in again with her password; the thief can't.

   </details>

3. <!-- q: mcq id="dc320925" -->
   Someone decodes their access token, changes `"role":"customer"` to `"role":"admin"`, and sends it. What happens?

   - [x] 401 invalid-token: the signature no longer matches
   - [ ] They become an admin until the token expires
   - [ ] 400, because the role isn't in the schema
   - [ ] It works until the next refresh

   <details><summary>Answer</summary>

   The signature no longer matches the changed payload, so `jwtVerify` throws. Without the secret, nobody can sign the changed token.

   </details>

4. <!-- q: open id="3eb31319" -->
   Why does login run `verify` against a dummy hash when there's no user with that email?

   <details><summary>Answer</summary>

   So "no such email" and "wrong password" take the same time. Otherwise an attacker could time the answers and learn which emails have accounts.

   </details>

5. <!-- q: exact id="a1967726" answer="900" -->
   An access token lasts 15 minutes. What number does the login response give as `expiresIn`, in seconds?

   <details><summary>Answer</summary>

   15 × 60 = 900.

   </details>

## Practice
<!-- bite: b4928c54-775a-48c9-ab6f-760ceff40fe8 -->

1. In a scratch file, sign an access token for user 1 with `tokens.ts`, then split it at the dots and base64url-decode the middle part.
2. Change one character of the token and `verify` it.

**Done when** the decoded middle shows the user id and role in plain JSON (which is why secrets never go in a JWT), and the changed token is rejected.

## Before moving on
<!-- bite: c0e519b0-4521-4ebc-86bd-75bf52c716d2 -->

We can sign up, log in, refresh with rotation, catch a stolen refresh token, and log out, all inside the auth service.

But no route calls it, and no request carries a user yet. `POST /orders` still has no idea who's ordering.

**Next:** [[backend/frameworks/express/04-who-can-do-what/027-authentication-3|Authentication 3: req.user and the Routes]]. A middleware that puts the user on every request, typed, and the routes that tie it all together.

## Related
<!-- bite: 7ea94488-624d-4090-8405-1d39d7c2fd9a -->

- [[backend/07-auth/03-authentication-3/index|Authentication 3]] in the core: signed tokens in any framework
- [[backend/frameworks/express/04-who-can-do-what/025-authentication-1|Previous: Authentication 1]]

## About this lesson
<!-- bite: 21ba4240-5f94-4cf1-836e-bdddc55a1064 -->

**Level:** Intermediate → Advanced. Lesson 26, part 2 of 3 on authentication, in [[backend/frameworks/express/index|Express]]. Covers signing and verifying JWTs with jose (pinned algorithm, issuer and audience), random refresh tokens stored as hashes, rotation with reuse detection, and login with a dummy hash. Split from the single "Authentication" lesson on 2026-12-09.

