---
id: 85303c8a-7ab1-4c00-8226-8a034be52ec6
---

# Authentication 3: req.user and the Routes

**`req.user` is the logged-in customer or staff member, put on the request by one middleware after it checks the access token, so every handler after it can read who's calling with no extra work.**

## Before you start
<!-- bite: 809fb9f9-731b-42d3-8717-663bdb5e1f53 -->

You should have `tokens.ts`, `refresh-tokens.ts` and `auth.service.ts` from [[backend/frameworks/express/04-who-can-do-what/026-authentication-2|Authentication 2]].

After this lesson you will be able to:

1. Put the logged-in user on `req.user`, properly typed with declaration merging.
2. Require a login on the routes that need one, with the right 401 answers.
3. Wire the auth routes in, and attack your own login to check it holds.

## What req.user is
<!-- bite: 1e505519-f520-481d-b4e4-26b51e6eb46b -->

The auth service can sign people up and log them in. So how does every route find out who's calling, and how do we make TypeScript know `req.user` exists?

This is part 3 of 3. We write that middleware, type it, add the auth routes, and then try every attack from parts 1 and 2 with `curl`.

## Where we stopped
<!-- bite: f5550bf4-ed42-480c-8b9e-928f8b7188e9 -->

Part 2 built the auth service: sign-up, login, refresh with rotation, logout. Nothing reads the `Authorization` header yet, and no route calls the service.

## Step 1: `req.user`, typed
<!-- bite: 62ffeb59-6838-46d4-8d44-7d91e2951787 -->

The middleware reads the token and puts the user on the request:

```ts
// src/auth/authenticate.ts
import type { Request, Response, NextFunction } from "express";
import type { AccessTokens } from "./tokens.ts";
import { AppError } from "../shared/errors.ts";

export function createAuthenticate(accessTokens: AccessTokens) {
  return async function authenticate(req: Request, res: Response, next: NextFunction) {
    const header = req.get("Authorization");
    if (!header) return next();

    const [scheme, token] = header.split(" ");
    if (scheme !== "Bearer" || !token) {
      throw new AppError("unauthenticated", "bad-authorization-header", "Send the header as: Authorization: Bearer <token>");
    }
    try {
      req.user = await accessTokens.verify(token);
    } catch {
      throw new AppError("unauthenticated", "invalid-token", "Your login has expired or is not valid. Please refresh or log in again.");
    }
    next();
  };
}

export function requireUser(req: Request, res: Response, next: NextFunction) {
  if (!req.user) throw new AppError("unauthenticated", "login-required", "Please log in first.");
  next();
}
```

Two pieces with two jobs. `authenticate` runs on every request: no header means "anonymous, carry on"; a bad header or token means 401. `requireUser` goes on the routes that need a login.

But TypeScript will refuse `req.user = ...`, because Express's `Request` type has no `user` field. This is where the trick from your old note comes in. We **add a field to Express's own type**:

```ts
// src/types/express.d.ts
import type { AuthUser } from "../auth/auth.types.ts";

declare global {
  namespace Express {
    interface Request {
      user?: AuthUser;
    }
  }
}

export {};
```

Express's types put `Request` in a global namespace called `Express`, and TypeScript lets you **reopen** an interface and add to it. Now, everywhere in the app, `req.user` is `AuthUser | undefined`. It's optional (the `?`) because on routes without `requireUser`, there may be nobody logged in, and TypeScript makes you check.

This file is only types, so Node never runs it; `tsconfig.json` includes everything under `src/`, so TypeScript and your editor see it. (Your old note had `role` and `serverRole` from another project, the same trick with a different user shape.)

One more detail for 401s. The HTTP rules say a 401 should tell the client how to authenticate. In the error handler, for the `unauthenticated` kind:

```ts
if (err.kind === "unauthenticated") res.set("WWW-Authenticate", 'Bearer realm="mama-put"');
```

## Seeing req.user
<!-- bite: 5a2ecc14-f8b4-4f25-9264-cade79527436 -->

The path one request takes through the two middleware.

![req.user: authenticate runs on every request, leaves req.user undefined with no header, sets it to the id and role for a valid JWT, or answers 401 invalid-token; requireUser on routes that need a login answers 401 login-required with WWW-Authenticate when req.user is missing; then the handler reads req.user.id](../../../images/ex-req-user.svg)

## Step 2: the routes, and wiring
<!-- bite: 613907f7-b63e-4865-9ae5-659f4c378c11 -->

`src/auth/auth.routes.ts`:

```ts
export function createAuthRouter(deps: { authService: AuthService; users: UsersRepository }) {
  const { authService, users } = deps;
  const router = express.Router();

  router.post("/signup", async (req, res) => {
    const input = validate(SignupSchema, req.body, "body");
    res.status(201).json({ data: await authService.signup(input) });
  });

  router.post("/login", async (req, res) => {
    const input = validate(LoginSchema, req.body, "body");
    res.json({ data: await authService.login(input) });
  });

  router.post("/refresh", async (req, res) => {
    const { refreshToken } = validate(RefreshSchema, req.body, "body");
    res.json({ data: await authService.refresh(refreshToken) });
  });

  router.post("/logout", async (req, res) => {
    const { refreshToken } = validate(RefreshSchema, req.body, "body");
    await authService.logout(refreshToken);
    res.sendStatus(204);
  });

  router.get("/me", requireUser, async (req, res) => {
    const user = await users.findById(req.user!.id);
    res.json({ data: { id: user!.id, email: user!.email, name: user!.name, role: user!.role } });
  });

  return router;
}
```

`/me` never sends `passwordHash`. The users repository returns it (login needs it), but nothing that faces the outside world ever includes it.

In `createApiRouter`, mount it and run `authenticate` for everything:

```ts
api.use(deps.authenticate);
api.use("/auth", createAuthRouter(deps));
api.use("/menu", createMenuRouter({ ...deps, version: versions.menu }));
api.use("/orders", createOrdersRouter(deps));
```

And orders now belong to whoever places them:

```ts
router.post("/", requireUser, async (req, res) => {
  const input = validate(PlaceOrderSchema, req.body, "body");
  const order = await ordersService.place(req.user!.id, input.dishId, input.quantity);
  res.status(201).location(`${req.baseUrl}/${order.id}`).json({ data: order });
});
```

(`place` gains a `customerId` parameter, the orders repository stores it in `customer_id`, and `Order` gets `customerId`.)

In `server.ts`, the new pieces:

```ts
const jwtSecret = process.env.JWT_SECRET;
if (!jwtSecret || jwtSecret.length < 32) throw new Error("JWT_SECRET must be set, at least 32 characters");

const accessTokens = createAccessTokens(jwtSecret);
const users = createPgUsersRepository(pool);
const refreshTokens = createPgRefreshTokensRepository(pool);
const authService = createAuthService({
  users, refreshTokens, accessTokens,
  hasher: argon2Hasher,
  dummyHash: await argon2Hasher.hash("not-a-real-password"),
});
const authenticate = createAuthenticate(accessTokens);
```

## Trying it
<!-- bite: cccd4bb1-25d1-4058-b1a0-3aaa5aeb0e10 -->

```bash
npm run migrate

# Sign up
curl -s -X POST http://localhost:3000/v2/auth/signup -H "Content-Type: application/json" \
  -d '{"email":"ada@example.com","name":"Ada","password":"jollof-is-life"}'
# {"data":{"accessToken":"eyJhbGciOi...","refreshToken":"q3Zt...","expiresIn":900}}

TOKEN=eyJhbGciOi...     # paste your access token

curl -s http://localhost:3000/v2/auth/me -H "Authorization: Bearer $TOKEN"
# {"data":{"id":"1","email":"ada@example.com","name":"Ada","role":"customer"}}

# Order, logged in
curl -s -X POST http://localhost:3000/v2/orders -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" -d '{"dishId":"1","quantity":2}'

# Order, not logged in: 401 login-required, with a WWW-Authenticate header
curl -si -X POST http://localhost:3000/v2/orders -H "Content-Type: application/json" \
  -d '{"dishId":"1","quantity":2}' | head -5
```

Then try the attacks:

1. Change one character in the middle of `$TOKEN` and call `/me`. Predict the answer: 401 `invalid-token`.
2. Log in with a wrong password, then with an email that doesn't exist. Same answer both times.
3. Call `/auth/refresh` with your refresh token. It works and gives you a new pair. Call it again with the **old** refresh token. Predict: 401 `refresh-token-reused`, and now the *new* refresh token is dead too.

## The TypeScript in this lesson
<!-- bite: 8bea6061-f8c8-44be-a1b5-3368f7735e7f -->

1. **`const [scheme, token] = header.split(" ")`**: **Array destructuring**: the first piece goes into `scheme`, the second into `token`. `"Bearer abc".split(" ")` gives `["Bearer", "abc"]`.
2. **`declare global { namespace Express { interface Request { user?: AuthUser } } }`**: `declare` says "this describes something that exists elsewhere; there's no code here". `global` means "the world-wide scope, not this file". `interface Request` reopens Express's existing type and adds a field. Interfaces, unlike `type`s, can be reopened like this, which is called **declaration merging**.
3. **`export {}`**: A file with no imports or exports is treated as an old-style script, and `declare global` only works in a module. This empty export makes the file a module. It looks odd; it's needed.
4. **`req.user!.id`**: The `!` after a value is a **non-null assertion**: "I promise this isn't `undefined`". Here it's true, because `requireUser` ran first and would have thrown. TypeScript can't see that across middleware, so we tell it. Use `!` only where you can point at the reason it's safe.
5. **`await` at the top of `server.ts`**: Making the dummy hash needs `await`, and top-level await (from Data with PostgreSQL 2) lets `server.ts` wait for it before starting.

## Your project so far
<!-- bite: fa5454e3-aa14-424a-b9c6-28301e1c994b -->

```text
mama-put-api/
├── .env                          ← now also JWT_SECRET
├── .env.example  ·  .gitignore  ·  package.json (argon2, jose)  ·  tsconfig.json
├── migrations/
│   ├── 001 … 007
│   ├── 008_create_users.sql            ← NEW: users, roles, unique lower(email)
│   ├── 009_create_refresh_tokens.sql   ← NEW: hashed, expiring, single-use refresh tokens
│   └── 010_orders_belong_to_customers.sql ← NEW: orders.customer_id
├── openapi/      v1.json · v2.json (regenerate: auth routes and bearer security added)
└── src/
    ├── server.ts                 ← builds tokens, hasher, dummy hash, auth service, authenticate
    ├── app.ts  ·  api.ts         ← api.ts runs authenticate, mounts /auth
    ├── types/
    │   └── express.d.ts          ← NEW: req.user, typed (declaration merging)
    ├── auth/
    │   ├── auth.types.ts         ← NEW: Role, AuthUser
    │   ├── auth.schemas.ts       ← NEW: Signup, Login, Refresh
    │   ├── auth.repositories.ts  ← NEW: UsersRepository, RefreshTokensRepository types
    │   ├── users.pg-repository.ts           ← NEW (maps 23505 to email-taken)
    │   ├── refresh-tokens.pg-repository.ts  ← NEW (markUsed is the atomic check)
    │   ├── password.ts           ← NEW: argon2id hasher
    │   ├── tokens.ts             ← NEW: sign and verify access tokens
    │   ├── refresh-tokens.ts     ← NEW: random tokens and their SHA-256 hashes
    │   ├── auth.service.ts       ← NEW: signup, login, refresh (rotation and reuse detection), logout
    │   ├── authenticate.ts       ← NEW: authenticate and requireUser
    │   └── auth.routes.ts        ← NEW: /signup, /login, /refresh, /logout, /me
    ├── docs/  db/  menu/          (unchanged; docs gain the auth routes)
    ├── orders/                   ← POST requires a user; orders record customerId
    └── shared/                   ← error-handler adds WWW-Authenticate on 401s
```

## Common mistakes
<!-- bite: 4aca8d24-6539-461f-8294-e7e3d0f3aeea -->

1. **Sending `passwordHash` in a response.** Choose the fields that go out, every time.

## Check your understanding
<!-- bite: 11d2e6fe-1eba-4f92-b7b2-4907ccf5cc36 -->

Try each one before you open the answer.

1. <!-- q: open id="2abb5009" -->
   Why is `req.user` optional (`user?:`) in the type?

   <details><summary>Answer</summary>

   Because on routes without `requireUser`, nobody may be logged in. The `?` makes TypeScript force us to handle that case, or to use `!` where `requireUser` guarantees it.

   </details>

2. <!-- q: mcq id="73a94302" -->
   A request to `POST /v2/orders` has no `Authorization` header. What does it get?

   - [x] 401 login-required, with a WWW-Authenticate header
   - [ ] 401 invalid-token
   - [ ] 403 Forbidden
   - [ ] 201, as an anonymous order

   <details><summary>Answer</summary>

   `authenticate` lets it through with no user; `requireUser` then refuses it.

   </details>

3. <!-- q: mcq id="2119b8a2" -->
   A request has `Authorization: Bearer` with a token that expired five minutes ago. Which middleware answers, and with what?

   - [x] authenticate, with 401 invalid-token
   - [ ] requireUser, with 401 login-required
   - [ ] The error handler, with 500
   - [ ] Nothing; expired tokens are ignored

   <details><summary>Answer</summary>

   `authenticate` checks every token that's sent; an expired one fails `jwtVerify`.

   </details>

4. <!-- q: gap id="089c5ab4" answers="merging" -->
   Adding a field to Express's own `Request` type from our file, with `declare global { namespace Express { interface Request { user?: AuthUser } } }`, is called declaration ___.

   <details><summary>Answer</summary>

   Declaration merging: interfaces can be reopened and added to.

   </details>

5. <!-- q: open id="290b80d5" -->
   A handler writes `req.user!.id`. When is the `!` honest, and when is it a bug waiting to happen?

   <details><summary>Answer</summary>

   It's honest when `requireUser` runs before the handler, so `req.user` really can't be missing. On a route without `requireUser` it's a lie TypeScript can't catch, and the handler crashes for anyone not logged in.

   </details>

## Practice
<!-- bite: 9567c54e-1e31-4f71-a42f-0d3a3e7d2de9 -->

1. Add `PATCH /auth/me` to change your name, and `POST /auth/change-password`, which needs the current password, and revokes all refresh tokens afterwards (so other phones are logged out).
2. Replace `kitchenOnly`'s shared key with a check that `req.user.role` is `"staff"` or `"admin"`. Make yourself staff with `UPDATE users SET role = 'staff' WHERE email = '...'` in `psql`. (Authorization 1 turns this into a proper system; this is the first step.)
3. Update the OpenAPI document: add a `bearerAuth` security scheme (`type: http`, `scheme: bearer`, `bearerFormat: JWT`), the auth routes, and `security` on `POST /orders`.

**Done when** signup, login, `/me`, refresh, reuse detection and logout all behave as in "Trying it"; the staff key is gone; and the Swagger page's "Authorize" button lets you paste a token and place an order from the browser.

## Before moving on
<!-- bite: 27566879-b73d-42f2-9af9-4adbbc0fcf97 -->

Mama Put API now knows who's calling. Passwords are hashed, access tokens are short and signed, refresh tokens rotate and catch thieves, and `req.user` is typed everywhere.

But knowing *who* someone is doesn't say what they *may do*. Right now, Ada is logged in, so she can call `GET /orders/7`, which is Bayo's order, with his phone number on it soon. And after practice 2, any staff member can delete the whole menu, including the cook who only started yesterday. That's authorization.

**Next:** [[backend/frameworks/express/04-who-can-do-what/028-authorization-1|Authorization]]. A policy written once, role and ownership checks, and the difference between 401, 403 and 404.

## Related
<!-- bite: 858dcc99-ddab-4d0a-80bd-13ae384f30e2 -->

- [[backend/frameworks/express/04-who-can-do-what/026-authentication-2|Previous: Authentication 2]]
- [[backend/07-auth/01-authentication-1/index|Authentication Flows]] — the idea in any framework
- [[backend/07-auth/07-oauth-1/index|OAuth Provider Integrations]] — "Log in with Google", built on the same pieces
- [[cybersecurity/index|Cybersecurity]] — why these attacks work

## About this lesson
<!-- bite: 90bf0bdc-4e76-4155-b49c-e6719e96d506 -->

**Level:** Intermediate → Advanced. Lesson 27, part 3 of 3 on authentication, in [[backend/frameworks/express/index|Express]]. Covers the `authenticate` and `requireUser` middleware, typing `req.user` with declaration merging, the auth routes, `WWW-Authenticate` on 401s, and attacking your own login. Split from the single "Authentication" lesson on 2026-12-09.
