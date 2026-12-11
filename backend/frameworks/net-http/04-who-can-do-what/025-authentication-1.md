---
id: dfcbe950-5574-4e0c-a32e-aba3c1191404
---

# Authentication 1: Passwords, Sessions and Tokens

You type your email and password once, and after that the app just *knows* it's you on every screen — until it asks you to log in again. So how does the backend know who is calling, and how does it keep knowing on every request?

## Before you start
<!-- bite: 309e74cb-fd13-4e21-8682-8e0a36b58786 -->

You should have:

1. Finished [[backend/frameworks/net-http/03-designing-the-api-properly/023-api-docs-1|API Docs with OpenAPI 1]] and [[backend/frameworks/net-http/03-designing-the-api-properly/024-api-docs-2|API Docs with OpenAPI 2]], so v1 and v2 run side by side on Postgres, with docs.
2. Met `context.Context` values in [[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]], where the request ID and the logger ride in the context.

After this lesson you will be able to:

1. Store passwords safely with argon2id, so even a stolen database doesn't give away anyone's password.
2. Explain sessions and tokens, and choose between them.
3. Create the tables: users with a case-insensitive unique email, refresh tokens holding only hashes, and orders that belong to a customer.
4. Define the auth package's types and errors, with domain types carrying no `json` tags.

## What authentication is
<!-- bite: fcab569a-b4f4-4239-a8b8-d72064a3d8bc -->

**Authentication is how your backend finds out *who* is making a request: the customer proves who they are once, by logging in, and from then on every request carries proof that it comes from them.** Every app you've ever logged into does this. You type your email and password once, and after that the app just *knows* it's you, on every screen, for days, until you log out or it asks you to log in again.

This is part 1 of 3. Here passwords are stored properly, sessions are weighed against tokens, and the account tables are created. Part 2 signs and checks access tokens and builds the auth service with rotating refresh tokens. Part 3 puts the identity in the context and guards the routes.

## Where we stopped
<!-- bite: f0512c31-a84f-4f0b-8f92-c6c9674ef2a5 -->

[[backend/frameworks/net-http/03-designing-the-api-properly/024-api-docs-2|API Docs with OpenAPI 2]] ended by looking at our only lock: `X-Staff-Key: mama-secret`.

1. It's **one shared secret**. Every cook knows it. When a cook leaves, every other cook needs a new key.
2. It **never expires**. Anyone who sees it once, in a log or over a shoulder, has it for good.
3. **Customers have no accounts.** Anyone can place an order, and nothing records whose order it is.

From this lesson, every new order belongs to a customer, and the API knows which customer is calling. Who is *allowed* to do what ("only staff can change the menu", "you can only see your own orders") is the next lesson, authorization. First we need to know who's who.

## Think of it like this
<!-- bite: 83a0985a-48f1-45e7-84b3-6ee834af64c0 -->

When you first join Mama Put's regulars, you show your face and give your name (signing up). She writes you in her book. Next time, you show your face again and she checks the book (logging in).

But showing your face for every single plate would be slow. So once she recognises you, she gives you a **wristband** for the day. Every time you order, you just show the wristband. It's only good for a short while (it **expires**), so if you lose it, nobody can use it for long.

When it runs out, you can trade it for a fresh one without showing your face again, as long as you also hand in a special **card** she gave you. Each card can only be traded once, and you get a new card each time.

The wristband is an **access token**. The card is a **refresh token**.

**Where the picture stops working.** Mama can see if someone else is wearing your wristband. A server can't: whoever holds a valid token *is* you, as far as the server knows. That's why tokens expire quickly and must be kept secret.

## Terms used in this lesson
<!-- bite: 2219be0a-147f-40b2-b9a1-288f2f002ef6 -->

1. **Authentication**: This is also written **authn**. It's proving who you are. Logging in is authentication.
2. **Authorization**: This is also written **authz**. It's deciding what you're allowed to do, once we know who you are. That's [[backend/frameworks/net-http/04-who-can-do-what/028-authorization-1|Authorization 1]].
3. **Credential**: This is the thing you prove yourself with. Here, an email and a password.
4. **Password hash**: This is a scrambled version of a password, made by a one-way function. You can check a password against it, but you can't turn it back into the password. We store hashes, **never** passwords.
5. **Salt**: This is a random value mixed into each password before hashing, and stored next to the hash. It makes two people with the same password get different hashes.
6. **Session**: This is a record the *server* keeps saying "this browser belongs to Ada", with a random session ID that the browser sends back, usually in a cookie.
7. **Token**: This is a piece of text the *client* keeps and sends with every request, usually in the `Authorization: Bearer <token>` header.
8. **JWT**: This stands for **JSON Web Token**. It's a token that carries information (like "user 42, role customer, expires at 3pm") plus a signature, so the server can check it wasn't changed, without looking anything up.
9. **Claim**: This is one piece of information inside a JWT, like `sub` (who it's about) or `exp` (when it expires).
10. **Access token**: This is a short-lived token (ours lasts 15 minutes) sent with every request.
11. **Refresh token**: This is a long-lived, single-use token used only to get a new access token, so the customer doesn't have to log in every 15 minutes.
12. **Identity**: This is our name for "who is calling": a user ID and a role, worked out from the access token and kept in the request's context.

## What to install
<!-- bite: 11a3dc7a-cfa1-4609-bcc4-5cad1de0a76a -->

Two packages. `golang.org/x/crypto` is maintained by the Go team but kept outside the standard library; it has argon2. `golang-jwt` is the JWT library almost every Go project uses.

```bash
go get golang.org/x/crypto
go get github.com/golang-jwt/jwt/v5
```

And a long random secret for signing tokens. Any of these makes one:

```bash
openssl rand -base64 32
# or, with no openssl:
head -c 32 /dev/urandom | base64
```

Add it to `.env` (and a placeholder to `.env.example`):

```text
JWT_SECRET=<paste it here>
```

Anyone with this secret can make tokens for any user, including staff. Treat it like the database password: never in git, never in a log, different on every server.

## Step 1: never store passwords
<!-- bite: d7d50cd6-a194-43eb-a423-a0f212292db4 -->

Here's the rule everything else rests on: **if your database is stolen, nobody's password should come with it.** People reuse passwords. If Ada's Mama Put password is also her email password, a leak from us empties her bank account.

So we store a **hash**. And not just any hash: a *slow* one, made for passwords. Fast hashes like SHA-256 are built to run billions of times a second, which is exactly what an attacker guessing passwords wants. A password hash like **argon2id** is deliberately slow and memory-hungry, so each guess costs real time and real memory, and it mixes in a random salt, so a table of pre-computed hashes is useless.

Go's argon2 package gives us the raw function, `argon2.IDKey`, and nothing else: no salt, no storage format, no checking. We write those, once. `internal/auth/password.go`:

```go
package auth

import (
	"crypto/rand"
	"crypto/subtle"
	"encoding/base64"
	"errors"
	"fmt"
	"strings"

	"golang.org/x/crypto/argon2"
)

// Argon2 hashes passwords with argon2id. The settings are stored inside
// every hash, so they can be raised later without breaking old hashes.
type Argon2 struct {
	Memory  uint32 // in KiB
	Time    uint32 // passes over the memory
	Threads uint8
}

// DefaultArgon2 is OWASP's recommended minimum: 19 MiB, 2 passes, 1 thread.
var DefaultArgon2 = Argon2{Memory: 19 * 1024, Time: 2, Threads: 1}

const saltLen, keyLen = 16, 32

var errBadHash = errors.New("password hash is not in the expected format")

func (p Argon2) Hash(password string) (string, error) {
	salt := make([]byte, saltLen)
	rand.Read(salt) // never fails since Go 1.24; it crashes the program instead

	key := argon2.IDKey([]byte(password), salt, p.Time, p.Memory, p.Threads, keyLen)

	b64 := base64.RawStdEncoding
	return fmt.Sprintf("$argon2id$v=%d$m=%d,t=%d,p=%d$%s$%s",
		argon2.Version, p.Memory, p.Time, p.Threads,
		b64.EncodeToString(salt), b64.EncodeToString(key)), nil
}

func (Argon2) Verify(encoded, password string) (bool, error) {
	// "$argon2id$v=19$m=19456,t=2,p=1$<salt>$<key>" splits into 6 parts; the first is empty.
	parts := strings.Split(encoded, "$")
	if len(parts) != 6 || parts[1] != "argon2id" {
		return false, errBadHash
	}
	var version int
	if _, err := fmt.Sscanf(parts[2], "v=%d", &version); err != nil || version != argon2.Version {
		return false, errBadHash
	}
	var p Argon2
	if _, err := fmt.Sscanf(parts[3], "m=%d,t=%d,p=%d", &p.Memory, &p.Time, &p.Threads); err != nil {
		return false, errBadHash
	}
	b64 := base64.RawStdEncoding
	salt, err := b64.DecodeString(parts[4])
	if err != nil {
		return false, errBadHash
	}
	want, err := b64.DecodeString(parts[5])
	if err != nil {
		return false, errBadHash
	}

	got := argon2.IDKey([]byte(password), salt, p.Time, p.Memory, p.Threads, uint32(len(want)))
	return subtle.ConstantTimeCompare(got, want) == 1, nil
}
```

Read what `Hash` produces:

```text
$argon2id$v=19$m=19456,t=2,p=1$k3Jd0Vx8m1QZ2yYp4wHn9A$3q0Z...
```

That one line of text holds everything `Verify` needs: the algorithm, its version, the settings, the salt and the result. This is the standard way to write an argon2 hash (it's called the **PHC string format**), so other languages' libraries can check our hashes too, and if we ever raise the memory setting, old hashes still say what *they* were made with.

`Verify` takes the salt and settings out of the stored hash, hashes the password the customer just typed with exactly those, and compares the two results. Two details:

1. **`subtle.ConstantTimeCompare`**: An ordinary `==` on bytes stops at the first difference, so it answers slightly faster for a guess that's wrong early. That tiny timing difference can leak information. The constant-time compare always looks at every byte. You met it in [[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]] for the staff key.
2. **It returns an error separately from `false`.** "Wrong password" is a normal answer. "This stored hash is broken" is a bug we want in the logs. Two outcomes, so two return values.

**Why OWASP's 19 MiB, when argon2's own paper suggests 64 MiB?** Because the memory is used **per login, at the same time**. Twenty customers logging in at once at 64 MiB each is 1.3 GB, which is the whole of a small server. 19 MiB is the recommended floor that still makes guessing very expensive. A bigger server can raise it, and because the settings live inside each hash, raising them breaks nothing. ([[backend/frameworks/net-http/04-who-can-do-what/030-security-1|Security 1]] also rate-limits the login route, so nobody can make us hash all day.)

## Seeing what a login costs
<!-- bite: 2ebcdd09-f94e-4570-b7c1-0c75e5697002 -->

Why the settings are a floor, not a suggestion.

![Twenty customers logging in at once: at argon2's paper-suggested 64 MiB each they would use 1,280 MiB (about 1.3 GB), the whole of a small server; at OWASP's recommended 19 MiB floor they use 380 MiB — still slow and memory-hungry per guess, which is the point, but survivable for the server doing the checking](../../../images/nh-argon2-cost.svg)

Try it in a scratch test, `internal/auth/password_test.go`:

```go
package auth

import "testing"

func TestArgon2(t *testing.T) {
	h := DefaultArgon2
	hash, err := h.Hash("jollof-is-life")
	if err != nil {
		t.Fatal(err)
	}
	t.Log(hash)

	if ok, _ := h.Verify(hash, "jollof-is-life"); !ok {
		t.Error("the right password was refused")
	}
	if ok, _ := h.Verify(hash, "jollof-is-lyf"); ok {
		t.Error("a wrong password was accepted")
	}
}
```

```bash
go test -v -run TestArgon2 ./internal/auth/
```

Run it twice. Predict: is the logged hash the same both times? It's different every time, because the salt is random. Yet `Verify` works for both, because each hash carries its own salt.

## Step 2: sessions or tokens?
<!-- bite: 97b9c5de-8e4b-4eea-8a7a-9608a5cd49e8 -->

Once Ada has logged in, how does the next request prove it's her? Two main ways.

**Sessions.** The server creates a record ("session `a8f3...` belongs to user 42"), stores it (in Postgres or Redis), and gives the browser the random ID in a cookie. Every request sends the cookie, and the server looks the session up.

1. Easy to end: delete the record and that login is over, immediately.
2. Needs a lookup on every request.
3. Fits websites best, because browsers send cookies automatically.

**Tokens (JWTs).** The server signs a small message ("user 42, customer, expires 15:00") and gives it to the client. Every request sends it in a header. The server checks the signature, with no lookup.

1. No lookup per request, and any service with the key can check it, which matters when we add a second service in [[backend/frameworks/net-http/07-more-than-one-service/061-splitting-out-a-microservice-1|Splitting Out a Microservice 1]].
2. Fits phone apps and other programs best.
3. Hard to end early: a signed token stays valid until it expires, even if you change your mind.

Mama Put's main client is a **phone app**, and we'll soon have more than one service. So we use tokens, and we fix their weakness by making them **short-lived**: an access token lasts 15 minutes. To avoid logging in every 15 minutes, the app also gets a **refresh token**, which we *do* store, so we can cancel it. That pair (a short JWT plus a stored, cancellable refresh token) gives most of the benefits of both.

## Seeing sessions against tokens
<!-- bite: 0559e04b-4b92-4bcb-9c8b-5cec99242e6a -->

The two ways, side by side — and the pair Mama Put settles on.

![A session is a server record (session -> user 42) looked up on every request, easy to end by deleting it; a token is checked by signature with no lookup, so any service with the key can verify it, but it stays valid for its whole 15-minute (900 second) life — Mama Put pairs that short token with a stored, cancellable refresh token](../../../images/nh-session-token.svg)

If you were building a website only, sessions in an `HttpOnly` cookie are often the simpler, better choice. In Go, the `alexedwards/scs` package does them well, with Postgres or Redis behind it. Neither choice is wrong. Choose for your clients.

## Step 3: the tables
<!-- bite: 284e5baa-ce85-4f88-8e45-3845b8d95752 -->

`migrations/006_create_users.sql`:

```sql
CREATE TABLE users (
  id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  email         text NOT NULL,
  name          text NOT NULL CHECK (length(name) BETWEEN 1 AND 80),
  password_hash text NOT NULL,
  role          text NOT NULL DEFAULT 'customer' CHECK (role IN ('customer', 'staff', 'admin')),
  created_at    timestamptz NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX users_email_idx ON users (lower(email));
```

The unique index is on `lower(email)`, so `Ada@Example.com` and `ada@example.com` can't be two accounts.

`migrations/007_create_refresh_tokens.sql`:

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

CREATE INDEX refresh_tokens_user_id_idx ON refresh_tokens (user_id);
```

`migrations/008_orders_belong_to_customers.sql`:

```sql
ALTER TABLE orders ADD COLUMN customer_id bigint REFERENCES users (id);
CREATE INDEX orders_customer_id_idx ON orders (customer_id);
```

`customer_id` can be empty (`NULL`), because the orders placed before this lesson have no customer, and, as you'll see in step 8, v1 clients still place orders without logging in.

Notice `refresh_tokens` stores a **hash** of each token too, not the token. If the table leaks, the tokens in it are useless. The index on `user_id` is for "revoke every token this user has", which step 6 needs.

```bash
make migrate
```

## Step 4: the auth package's types
<!-- bite: 52e7a5fc-7c59-49ae-980d-112a8d22bffd -->

Everything about accounts lives in a new feature package, `internal/auth`. `internal/auth/auth.go`:

```go
// Package auth is accounts, passwords and tokens: who is calling.
package auth

import (
	"time"

	"mamaput/internal/apperr"
)

type Role string

const (
	RoleCustomer Role = "customer"
	RoleStaff    Role = "staff"
	RoleAdmin    Role = "admin"
)

func (r Role) Valid() bool {
	return r == RoleCustomer || r == RoleStaff || r == RoleAdmin
}

type User struct {
	ID           int64
	Email        string
	Name         string
	PasswordHash string
	Role         Role
	CreatedAt    time.Time
}

// Identity is who is calling, as proved by their access token.
type Identity struct {
	UserID int64
	Role   Role
}

type NewUser struct {
	Email    string `json:"email" validate:"required,email,max=254"`
	Name     string `json:"name" validate:"required,min=1,max=80"`
	Password string `json:"password" validate:"required,min=10,max=128"`
}

type Login struct {
	Email    string `json:"email" validate:"required,max=254"`
	Password string `json:"password" validate:"required,max=128"`
}

type RefreshRequest struct {
	RefreshToken string `json:"refreshToken" validate:"required,min=20,max=200"`
}

var (
	ErrUserNotFound  = apperr.New(apperr.NotFound, "user-not-found", "There's no such account.")
	ErrEmailTaken    = apperr.New(apperr.Conflict, "email-taken", "An account with this email already exists. Try logging in.")
	ErrWrongLogin    = apperr.New(apperr.Unauthenticated, "wrong-email-or-password", "The email or password is wrong.")
	ErrLoginRequired = apperr.New(apperr.Unauthenticated, "login-required", "Please log in first.")
	ErrInvalidToken  = apperr.New(apperr.Unauthenticated, "invalid-token", "Your login has expired or is not valid. Please refresh or log in again.")
	ErrBadRefresh    = apperr.New(apperr.Unauthenticated, "invalid-refresh-token", "Please log in again.")
	ErrRefreshReused = apperr.New(apperr.Unauthenticated, "refresh-token-reused", "Please log in again.")
	errTokenNotFound = apperr.New(apperr.NotFound, "refresh-token-not-found", "No such refresh token.")
)
```

Three things to see:

1. **`User` has `PasswordHash` and no `json` tags.** It's a domain type, the [[backend/frameworks/net-http/03-designing-the-api-properly/021-versioning-1|Versioning 1]] rule. Nothing ever encodes a `User` straight into a response, so the hash can't leak by accident.
2. **`NewUser`, `Login` and `RefreshRequest` *do* have tags.** They're what the client sends, read with [[backend/frameworks/net-http/02-the-core-backend/007-validation-1|Validation 1]]'s `httpx.Decode`. The auth routes are new in v2 and only exist in v2, so they have only one wire shape.
3. **The password has a maximum, 128, and no "must contain a symbol" rules.** Length beats complexity: `jollof-is-life-every-day` is far harder to guess than `P@ss1`. The maximum keeps requests small and predictable; nobody needs a 5,000-character password.

`Login` doesn't use the `email` check on purpose. If someone types a badly formed email at login, the honest answer is still "the email or password is wrong", not a validation error that teaches them our rules.

## The Go in this lesson
<!-- bite: 7e1e7ee8-efbe-4dbd-823d-95735a9746bf -->

1. **`golang.org/x/...`**: Packages maintained by the Go team outside the standard library. They're versioned like any module, which lets them change faster than the standard library can.
2. **`rand.Read(b)`** from `crypto/rand`: Fills a byte slice with secure random bytes. Since Go 1.24, it never returns an error; if the operating system can't give randomness, the program stops, because carrying on with weak randomness would be worse. Never use `math/rand` for anything secret.
3. **`fmt.Sscanf(s, "m=%d,t=%d,p=%d", &a, &b, &c)`**: The reverse of `Sprintf`: reads values out of text that follows a pattern, into the variables you point it at.
4. **`uint32`, `uint8`**: Unsigned (never negative) whole numbers of a fixed size. argon2's settings use them, so our struct does too. `uint32(len(want))` converts an `int` to one.

## Check your understanding
<!-- bite: 22ecfa56-b5f8-4c00-889e-98a626f4ebf1 -->

Try each one before you open the answer.

1. <!-- q: open id="aae8d45f-8877-4e91-b40f-2108d1456f98" -->
   Why argon2id for passwords, and not a fast hash like SHA-256 that the rest of hashing uses happily?

   <details><summary>Answer</summary>

   Because people choose guessable passwords, and a stolen database turns into an offline guessing contest. A fast hash lets an attacker try billions of guesses a second; argon2id is deliberately slow and memory-hungry, so each guess costs real time and real memory — and its random salt makes pre-computed tables useless.

   </details>

2. <!-- q: open id="a93ae4c9-4a1b-40d6-a9aa-aa989891373b" -->
   `Hash("jollof-is-life")` is called twice and gives two different strings. Why does `Verify` still accept the password against both?

   <details><summary>Answer</summary>

   Each hash carries its own random salt (and its settings) inside the PHC string: `$argon2id$v=19$m=19456,t=2,p=1$<salt>$<key>`. `Verify` reads the salt back out, hashes the typed password with exactly that salt and those settings, and compares. Different salt, different stored string, same check.

   </details>

3. <!-- q: mcq id="74a574ac-96f4-45c1-8cf2-4fac40c20af4" -->
   Mama Put's main client is a phone app, and more than one service is coming. Why tokens over server-side sessions here?

   - [x] Checking a token needs no lookup, so any service with the key can verify it; sessions fit browsers best
   - [ ] Because cookies cannot be sent by a phone app at all
   - [ ] Because a session record can never be deleted
   - [ ] Tokens are encrypted, so they hide their contents

   <details><summary>Answer</summary>

   A session is a server-side record the server must look up on every request — natural for a website, where browsers send cookies automatically. A signed token is verified by signature alone, which suits an app and several services. The token's weakness (hard to end early) is fixed by making it short-lived and pairing it with a stored refresh token.

   </details>

4. <!-- q: open id="64c73aa0-c854-4596-8083-56567bc11459" -->
   The `refresh_tokens` table stores a hash of each token, never the token itself. What does that buy, and what does it cost?

   <details><summary>Answer</summary>

   If the table leaks, the hashes in it are useless — there is no token to replay. It costs nothing measurable here: SHA-256 is fast, and the hash doubles as the lookup key for "find this token" in one indexed query. (Fast is safe for refresh tokens but not passwords: a token is 32 random bytes, unguessable however fast the hash.)

   </details>

5. <!-- q: open id="be67911d-e9f9-4a4b-b633-3e0031695fb8" -->
   Why does `User` have no `json` tags, while `NewUser` and `Login` do?

   <details><summary>Answer</summary>

   `User` is a domain type — it is never encoded into a response, because responses go through presenters and wire types. With no tags, its `PasswordHash` field cannot leak by accident if someone marshals a `User` directly. `NewUser` and `Login` *are* wire shapes (what the client sends), so they carry the tags and validation rules.

   </details>

## Before moving on
<!-- bite: 415b3a72-0058-4d44-87e8-bf5b9e6c984a -->

Passwords now have a proper home: hashed with argon2id into PHC strings, compared in constant time, stored beside nothing secret. The account tables exist, orders know their customer, and the auth package's types and errors are defined. Nothing yet proves who is calling, though.

**Next:** [[backend/frameworks/net-http/04-who-can-do-what/026-authentication-2|Authentication 2: Access and Refresh Tokens]]. Signing and checking JWTs with every option pinned, and an auth service whose refresh tokens rotate and catch thieves.

## Related
<!-- bite: 84e419c6-1eb6-40eb-b1e5-2f660ea4ab1a -->

- [[backend/frameworks/net-http/03-designing-the-api-properly/024-api-docs-2|Previous: API Docs with OpenAPI 2]]
- [[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]] — request IDs and loggers riding in the context, where the identity will ride next
- [[backend/frameworks/express/04-who-can-do-what/024-authentication-1|The same lesson in Express]] — argon2 and jose, and `req.user` by declaration merging

## About this lesson
<!-- bite: 8d0ee1d1-23d0-4309-b031-356d9ae79c51 -->
<!-- bite: 14658077-5188-42cb-9b2d-60ee32a7829e -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, pictures, quiz) without running the code again.
- **Level:** Intermediate. Lesson 25, part 1 of 3 on authentication, in [[backend/frameworks/net-http/index|net/http]]. Covers storing passwords with argon2id in the PHC string format, constant-time comparison, sessions versus tokens and why Mama Put pairs a short token with a stored refresh token, the users/refresh_tokens/orders tables, and the auth package's types. Written for Go 1.24 or later and PostgreSQL 17.
- **History:** split from the old lesson *Authentication* on 2026-12-10 without re-checking; brought to the standard on 2026-12-11.
