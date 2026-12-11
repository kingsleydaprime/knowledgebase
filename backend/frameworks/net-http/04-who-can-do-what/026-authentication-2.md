---
id: f0d51d97-2992-45fc-b1c9-01c15159ae1a
---

# Authentication 2: Access and Refresh Tokens

Part 1 stored passwords so a stolen database gives nothing away, and chose tokens over sessions. But a token nobody signs carefully — or a login that tells attackers which emails exist — is its own hole. So how do you sign access tokens, rotate refresh tokens, and catch a thief who reuses one?

## Before you start
<!-- bite: 6a220aaa-7e2e-4351-8bd6-d4d29a41ab7b -->

You should have:

1. Finished [[backend/frameworks/net-http/04-who-can-do-what/025-authentication-1|Authentication 1: Passwords, Sessions and Tokens]], so passwords are hashed with argon2id and the `users` and `refresh_tokens` tables exist.
2. Read [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]]' clock-as-a-dependency, if injecting `now` is new.

After this lesson you will be able to:

1. Sign and verify JWTs with golang-jwt, with the algorithm, issuer, audience and expiry all pinned.
2. Issue single-use refresh tokens, stored as hashes, and rotate them on every refresh.
3. Catch refresh-token reuse as theft, and revoke every token the user has.
4. Keep login from leaking which emails exist — in its message and in its timing.

## What signing a token is
<!-- bite: f621c1fa-2ce6-4450-8331-d44f8a345cbc -->

**Signing a token is the server stamping a small message ("user 42, customer, expires at 3pm") with a secret it never shares, so any later copy can be checked for tampering without the server keeping a record.** Anyone can read the message; nobody without the secret can change it and keep the stamp matching. This is part 2 of 3: part 1 hashed the passwords, this part issues and rotates the tokens, and part 3 puts the checked identity in the context.

## Where we stopped
<!-- bite: df26a01c-9f18-4a8a-9478-c553a4fef569 -->

Authentication 1 ended with tables full of promise and no way in: users can be stored, but sign-up, login and refresh do not exist yet, and no token has ever been signed. Everything a client will hold starts here.

## Step 5: signing and checking access tokens
<!-- bite: 2e16bc79-ff7c-4f39-baf6-93abe2dbda11 -->

A JWT is three pieces of base64url joined by dots:

```text
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9 . eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiI0MiIs... . 8xQm3k...
          header                                    payload (the claims)                  signature
```

The **header** says which algorithm signed it (`{"alg":"HS256"}`). The **payload** holds the claims (`{"sub":"42","role":"customer","exp":1795...}`). The **signature** is made from the first two plus our secret key. Change one letter of the payload, like `"role":"admin"`, and the signature no longer matches.

Paste a token into any JWT decoder website and you'll see the payload in plain text. **A JWT is signed, not encrypted.** Never put anything secret in it. A user ID and a role are fine.

## Seeing a JWT's three parts
<!-- bite: 1c7ffcb8-7d9b-4da8-b0e4-4dc239be2e50 -->

Header, payload, signature — and what changing the payload does.

![A JWT is three base64url pieces joined by dots: a header (alg: HS256), a payload of claims (sub, role, exp) anyone can read — signed, not encrypted, so no secrets belong in it — and a signature made from the first two pieces plus our secret; changing "role":"customer" to "staff" in the payload breaks the signature, and verification answers 401 invalid-token](../../../images/nh-jwt-parts.svg)

`internal/auth/tokens.go`:

```go
package auth

import (
	"errors"
	"strconv"
	"time"

	"github.com/golang-jwt/jwt/v5"
)

const (
	issuer         = "mama-put-api"
	audience       = "mama-put-app"
	AccessTokenTTL = 15 * time.Minute
)

type claims struct {
	Role Role `json:"role"`
	jwt.RegisteredClaims
}

type Tokens struct {
	key []byte
	now func() time.Time
}

func NewTokens(secret string, now func() time.Time) (*Tokens, error) {
	if len(secret) < 32 {
		return nil, errors.New("JWT_SECRET must be at least 32 characters")
	}
	return &Tokens{key: []byte(secret), now: now}, nil
}

func (t *Tokens) Sign(id Identity) (string, error) {
	now := t.now()
	c := claims{
		Role: id.Role,
		RegisteredClaims: jwt.RegisteredClaims{
			Subject:   strconv.FormatInt(id.UserID, 10),
			Issuer:    issuer,
			Audience:  jwt.ClaimStrings{audience},
			IssuedAt:  jwt.NewNumericDate(now),
			ExpiresAt: jwt.NewNumericDate(now.Add(AccessTokenTTL)),
		},
	}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, c).SignedString(t.key)
}

func (t *Tokens) Verify(token string) (Identity, error) {
	var c claims
	_, err := jwt.ParseWithClaims(token, &c,
		func(*jwt.Token) (any, error) { return t.key, nil },
		jwt.WithValidMethods([]string{jwt.SigningMethodHS256.Alg()}),
		jwt.WithIssuer(issuer),
		jwt.WithAudience(audience),
		jwt.WithExpirationRequired(),
		jwt.WithTimeFunc(t.now),
		jwt.WithLeeway(30*time.Second),
	)
	if err != nil {
		return Identity{}, err
	}

	userID, err := strconv.ParseInt(c.Subject, 10, 64)
	if err != nil || userID <= 0 || !c.Role.Valid() {
		return Identity{}, errors.New("token claims are not in the expected shape")
	}
	return Identity{UserID: userID, Role: c.Role}, nil
}
```

`claims` **embeds** `jwt.RegisteredClaims`, the standard ones (`sub`, `iss`, `aud`, `exp`, `iat`), and adds our own `role`. Embedding puts the standard fields at the top level of the JSON, next to `role`, which is where the JWT rules want them.

Every option passed to `ParseWithClaims` closes a real hole:

1. **`WithValidMethods`**: Only accept the one algorithm we sign with. A token's header *says* which algorithm to check it with, and the attacker writes the header. Old libraries in several languages accepted `"alg": "none"` and skipped the check, or let a token signed with a public key be checked as if the key were an HS256 secret. Pinning the method makes the header's claim irrelevant.
2. **`WithIssuer` and `WithAudience`**: Only accept tokens *we* made *for this app*. When [[backend/frameworks/net-http/07-more-than-one-service/061-splitting-out-a-microservice-1|Splitting Out a Microservice 1]] adds a second service with its own tokens, this stops one service's tokens working at another.
3. **`WithExpirationRequired`**: golang-jwt checks `exp` when it's there, but a token **without** an `exp` would otherwise be accepted for ever. This makes it required.
4. **`WithTimeFunc(t.now)`**: The library uses our clock, not `time.Now`, so tests can check "a token from 16 minutes ago is refused" without waiting 16 minutes. The [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] clock again.
5. **`WithLeeway(30*time.Second)`**: Servers' clocks are never exactly the same. Thirty seconds of slack stops a token being refused because one machine's clock is a little ahead.

And then we still check the claims ourselves: the subject must be a positive number, the role must be one we know. The signature proves *we* made the token; our check proves it has the shape our code expects. Belt and braces.

The `func(*jwt.Token) (any, error)` is the **key function**. golang-jwt asks it for the key to check this token with. We have one key, so it always returns it. When you rotate keys one day, it'll look at the token's `kid` header to pick which one.

## Step 6: refresh tokens, and the auth service
<!-- bite: 019872e1-2b9a-4216-a43a-6d724cec4fe7 -->

A refresh token doesn't need to carry information. It just needs to be impossible to guess. So it's 32 random bytes, and we keep only its hash. `internal/auth/refresh.go`:

```go
package auth

import (
	"crypto/rand"
	"crypto/sha256"
	"encoding/base64"
	"encoding/hex"
	"time"
)

const RefreshTokenTTL = 30 * 24 * time.Hour

type RefreshToken struct {
	ID        int64
	UserID    int64
	ExpiresAt time.Time
	UsedAt    *time.Time
	RevokedAt *time.Time
}

func newRefreshToken() string {
	b := make([]byte, 32)
	rand.Read(b)
	return base64.RawURLEncoding.EncodeToString(b)
}

func hashToken(token string) string {
	sum := sha256.Sum256([]byte(token))
	return hex.EncodeToString(sum[:])
}
```

Wait, didn't step 1 say "never use a fast hash"? For **passwords**, yes, because people choose guessable passwords and an attacker can try millions. A refresh token is 32 *random* bytes: there are more possible tokens than atoms in the planet, so guessing is hopeless however fast the hash. A fast hash is right here, and it lets us find a token by its hash in one indexed lookup.

The service needs two stores. Declared where they're used, the [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] way, in `internal/auth/service.go`:

```go
package auth

import (
	"context"
	"errors"
	"fmt"
	"strings"
	"time"
)

type Users interface {
	Create(ctx context.Context, email, name, passwordHash string) (User, error)
	FindByEmail(ctx context.Context, email string) (User, error)
	Find(ctx context.Context, id int64) (User, error)
}

type RefreshTokens interface {
	Create(ctx context.Context, userID int64, tokenHash string, expiresAt time.Time) error
	FindByHash(ctx context.Context, tokenHash string) (RefreshToken, error)
	MarkUsed(ctx context.Context, id int64) (bool, error)
	Revoke(ctx context.Context, id int64) error
	RevokeAllForUser(ctx context.Context, userID int64) error
}

type Hasher interface {
	Hash(password string) (string, error)
	Verify(hash, password string) (bool, error)
}

// Session is what logging in gives the client.
type Session struct {
	AccessToken  string
	RefreshToken string
	ExpiresIn    time.Duration
}

type Service struct {
	users     Users
	refresh   RefreshTokens
	tokens    *Tokens
	hasher    Hasher
	dummyHash string
	now       func() time.Time
}

func NewService(users Users, refresh RefreshTokens, tokens *Tokens, hasher Hasher, now func() time.Time) (*Service, error) {
	dummy, err := hasher.Hash("not-a-real-password")
	if err != nil {
		return nil, fmt.Errorf("make dummy hash: %w", err)
	}
	return &Service{users: users, refresh: refresh, tokens: tokens, hasher: hasher, dummyHash: dummy, now: now}, nil
}

func normalEmail(email string) string {
	return strings.ToLower(strings.TrimSpace(email))
}

func (s *Service) issue(ctx context.Context, u User) (Session, error) {
	access, err := s.tokens.Sign(Identity{UserID: u.ID, Role: u.Role})
	if err != nil {
		return Session{}, fmt.Errorf("sign access token: %w", err)
	}
	refresh := newRefreshToken()
	if err := s.refresh.Create(ctx, u.ID, hashToken(refresh), s.now().Add(RefreshTokenTTL)); err != nil {
		return Session{}, err
	}
	return Session{AccessToken: access, RefreshToken: refresh, ExpiresIn: AccessTokenTTL}, nil
}

func (s *Service) Signup(ctx context.Context, in NewUser) (Session, error) {
	hash, err := s.hasher.Hash(in.Password)
	if err != nil {
		return Session{}, err
	}
	u, err := s.users.Create(ctx, normalEmail(in.Email), strings.TrimSpace(in.Name), hash)
	if err != nil {
		return Session{}, err // ErrEmailTaken comes from the store
	}
	return s.issue(ctx, u)
}

func (s *Service) Login(ctx context.Context, in Login) (Session, error) {
	u, err := s.users.FindByEmail(ctx, normalEmail(in.Email))
	if err != nil && !errors.Is(err, ErrUserNotFound) {
		return Session{}, err
	}
	found := err == nil

	hash := s.dummyHash
	if found {
		hash = u.PasswordHash
	}
	ok, err := s.hasher.Verify(hash, in.Password)
	if err != nil {
		return Session{}, err
	}
	if !found || !ok {
		return Session{}, ErrWrongLogin
	}
	return s.issue(ctx, u)
}

func (s *Service) Refresh(ctx context.Context, token string) (Session, error) {
	rt, err := s.refresh.FindByHash(ctx, hashToken(token))
	if errors.Is(err, errTokenNotFound) {
		return Session{}, ErrBadRefresh
	}
	if err != nil {
		return Session{}, err
	}
	if rt.RevokedAt != nil || s.now().After(rt.ExpiresAt) {
		return Session{}, ErrBadRefresh
	}

	first, err := s.refresh.MarkUsed(ctx, rt.ID)
	if err != nil {
		return Session{}, err
	}
	if !first {
		if err := s.refresh.RevokeAllForUser(ctx, rt.UserID); err != nil {
			return Session{}, err
		}
		return Session{}, ErrRefreshReused
	}

	u, err := s.users.Find(ctx, rt.UserID)
	if errors.Is(err, ErrUserNotFound) {
		return Session{}, ErrBadRefresh
	}
	if err != nil {
		return Session{}, err
	}
	return s.issue(ctx, u)
}

func (s *Service) Logout(ctx context.Context, token string) error {
	rt, err := s.refresh.FindByHash(ctx, hashToken(token))
	if errors.Is(err, errTokenNotFound) {
		return nil // already logged out, or never logged in: either way, done
	}
	if err != nil {
		return err
	}
	return s.refresh.Revoke(ctx, rt.ID)
}

func (s *Service) Me(ctx context.Context, id Identity) (User, error) {
	return s.users.Find(ctx, id.UserID)
}
```

Four careful decisions are hiding in there. Each one is a real attack being stopped.

**1. Login never says which part was wrong.** "No account with that email" tells an attacker which emails are customers, and then which ones to try passwords on. So both cases give the same answer: "The email or password is wrong."

**2. Login takes the same time either way.** If the email doesn't exist and we answered straight away, the reply would take 1 ms; a real account with a wrong password takes about 30 ms, because argon2 runs. An attacker can *time* the answers and learn which emails exist anyway. So when there's no user, we still run `Verify` against a **dummy hash**, made once when the service is built. Both paths do the same work.

**3. Refresh tokens are single-use, and they rotate.** Every refresh gives back a *new* refresh token and marks the old one used. So a stolen refresh token stops working the moment the real app uses it.

**4. Reuse means theft.** If a refresh token that has *already been used* comes back, two parties have it: the real app and a thief. We can't tell which is which, so we revoke **every** refresh token that user has. Both are logged out; the real customer logs in again with their password, and the thief can't. This is called **refresh token rotation with reuse detection**.

## Seeing refresh rotation
<!-- bite: 895594ac-d6c2-4d8d-9ef9-ac8d279502a9 -->

The rotation, and the theft it catches.

![Login issues a 15-minute (900 second) access token plus a 30-day refresh token, storing only the refresh token's hash; each refresh marks the old token used in one UPDATE and issues a new pair; if a used token is presented again, both the app and a thief must hold it, so every refresh token for that user is revoked and the answer is 401 refresh-token-reused](../../../images/nh-refresh-rotation.svg)

And `MarkUsed` is where that "first or not" is decided, safely. In `internal/auth/postgres.go`:

```go
func (s *PostgresRefreshTokens) MarkUsed(ctx context.Context, id int64) (bool, error) {
	tag, err := s.pool.Exec(ctx,
		"UPDATE refresh_tokens SET used_at = now() WHERE id = $1 AND used_at IS NULL", id)
	if err != nil {
		return false, fmt.Errorf("mark refresh token used: %w", err)
	}
	return tag.RowsAffected() == 1, nil
}
```

Recognise it? It's the last-plate trick from [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]: the check is inside the `UPDATE`. If two requests use the same refresh token at the same moment, Postgres lets one `UPDATE` match `used_at IS NULL`; the other finds it already set and changes no rows. Checking `rt.UsedAt` in Go first, then updating, would leave a gap for both to slip through.

The rest of `postgres.go` is ordinary pgx, like [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]'s stores. The one new idea is in `Users.Create`:

```go
package auth

import (
	"context"
	"errors"
	"fmt"
	"time"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgconn"
	"github.com/jackc/pgx/v5/pgxpool"
)

const uniqueViolation = "23505"

type PostgresUsers struct{ pool *pgxpool.Pool }

func NewPostgresUsers(pool *pgxpool.Pool) *PostgresUsers { return &PostgresUsers{pool: pool} }

const userColumns = "id, email, name, password_hash, role, created_at"

func scanUser(row pgx.Row) (User, error) {
	var u User
	err := row.Scan(&u.ID, &u.Email, &u.Name, &u.PasswordHash, (*string)(&u.Role), &u.CreatedAt)
	if errors.Is(err, pgx.ErrNoRows) {
		return User{}, ErrUserNotFound
	}
	return u, err
}

func (s *PostgresUsers) Create(ctx context.Context, email, name, passwordHash string) (User, error) {
	u, err := scanUser(s.pool.QueryRow(ctx,
		"INSERT INTO users (email, name, password_hash) VALUES ($1, $2, $3) RETURNING "+userColumns,
		email, name, passwordHash))

	var pgErr *pgconn.PgError
	if errors.As(err, &pgErr) && pgErr.Code == uniqueViolation {
		return User{}, ErrEmailTaken
	}
	return u, err
}

func (s *PostgresUsers) FindByEmail(ctx context.Context, email string) (User, error) {
	return scanUser(s.pool.QueryRow(ctx,
		"SELECT "+userColumns+" FROM users WHERE lower(email) = lower($1)", email))
}

func (s *PostgresUsers) Find(ctx context.Context, id int64) (User, error) {
	return scanUser(s.pool.QueryRow(ctx, "SELECT "+userColumns+" FROM users WHERE id = $1", id))
}

type PostgresRefreshTokens struct{ pool *pgxpool.Pool }

func NewPostgresRefreshTokens(pool *pgxpool.Pool) *PostgresRefreshTokens {
	return &PostgresRefreshTokens{pool: pool}
}

func (s *PostgresRefreshTokens) Create(ctx context.Context, userID int64, tokenHash string, expiresAt time.Time) error {
	_, err := s.pool.Exec(ctx,
		"INSERT INTO refresh_tokens (user_id, token_hash, expires_at) VALUES ($1, $2, $3)",
		userID, tokenHash, expiresAt)
	if err != nil {
		return fmt.Errorf("save refresh token: %w", err)
	}
	return nil
}

func (s *PostgresRefreshTokens) FindByHash(ctx context.Context, tokenHash string) (RefreshToken, error) {
	var rt RefreshToken
	err := s.pool.QueryRow(ctx,
		"SELECT id, user_id, expires_at, used_at, revoked_at FROM refresh_tokens WHERE token_hash = $1",
		tokenHash).Scan(&rt.ID, &rt.UserID, &rt.ExpiresAt, &rt.UsedAt, &rt.RevokedAt)
	if errors.Is(err, pgx.ErrNoRows) {
		return RefreshToken{}, errTokenNotFound
	}
	return rt, err
}

func (s *PostgresRefreshTokens) Revoke(ctx context.Context, id int64) error {
	_, err := s.pool.Exec(ctx,
		"UPDATE refresh_tokens SET revoked_at = now() WHERE id = $1 AND revoked_at IS NULL", id)
	return err
}

func (s *PostgresRefreshTokens) RevokeAllForUser(ctx context.Context, userID int64) error {
	_, err := s.pool.Exec(ctx,
		"UPDATE refresh_tokens SET revoked_at = now() WHERE user_id = $1 AND revoked_at IS NULL", userID)
	return err
}
```

**Why no "is this email taken?" check before the insert?** Because it can't be trusted. Two sign-ups with the same email at the same moment would both find it free, then both insert. The unique index is the only thing that really knows. So we just insert, and when Postgres refuses with error code `23505` (unique violation), we turn that into our own `ErrEmailTaken`. `pgconn.PgError` is pgx's type for an error that came from Postgres itself, with its code, the table and the constraint.

`UsedAt *time.Time` scans a `NULL` as `nil`. A pointer is Go's usual way to say "this column can be empty".

## The Go in this lesson
<!-- bite: 8285327c-14dd-4aa8-a2c0-5139410ac1aa -->

1. **`sha256.Sum256(b)`** and **`sum[:]`**: `Sum256` returns a fixed-size **array**, `[32]byte`, not a slice. `sum[:]` makes a slice that views the whole array, which is what `hex.EncodeToString` wants.
2. **Embedding `jwt.RegisteredClaims` in `claims`**: A field with a type but no name. Its fields and methods become `claims`'s own, so `claims` satisfies `jwt.Claims` without writing any methods, and the JSON fields appear at the top level.
3. **Functional options**: `jwt.WithIssuer(...)`, `jwt.WithLeeway(...)` are functions that return an option, passed as extra arguments. It's the common Go way to give a function many optional settings without a huge struct.
4. **`errors.As(err, &pgErr)`** with **`*pgconn.PgError`**: Finds an error of a particular type anywhere in the wrapped chain and puts it in `pgErr`, so you can read its `Code`. `errors.Is` asks "is it this exact error?"; `errors.As` asks "is it this *kind* of error, and if so, give it to me".
5. **`tag.RowsAffected()`**: `Exec` returns a **command tag**, Postgres's summary of what happened (`UPDATE 1`). `RowsAffected` is the number in it.

## Check your understanding
<!-- bite: e3ba47f9-9f33-4df1-9355-32c06ad21b3f -->

Try each one before you open the answer.

1. <!-- q: mcq id="1854c25f-ab81-4fb8-aff1-344f3a68aec8" -->
   An attacker hand-crafts a token whose header says `"alg": "none"` and no signature. What stops it?

   - [x] `WithValidMethods` pins HS256, so the header's claim about the algorithm is ignored
   - [ ] The payload is encrypted, so the attacker cannot read it
   - [ ] golang-jwt refuses any token it did not sign itself
   - [ ] The expiry check, because the forged token has none

   <details><summary>Answer</summary>

   Pinning the method. A token's header *says* which algorithm to check it with, and the attacker writes the header — old libraries accepted `"none"` and skipped the check. With only HS256 valid, an unsigned or differently-signed token fails before its claims are trusted.

   </details>

2. <!-- q: open id="00516d1c-0866-438b-b993-28d99febd368" -->
   A token arrives with no `exp` claim at all, correctly signed with our key (white-box: assume the key leaked into a test fixture). What does `WithExpirationRequired` change?

   <details><summary>Answer</summary>

   Without it, golang-jwt only checks `exp` when it's there — so this token would be accepted forever. With it, a missing expiry is itself a verification failure. Tokens that never expire are liabilities: they cannot be ended early, only waited out, and a token with no expiry never runs out.

   </details>

3. <!-- q: open id="2c2d6c78-24e0-43ef-afd6-b54c396696ff" -->
   Someone pastes a Mama Put access token into a JWT decoder site and reads the payload in plain text. Is anything leaked that shouldn't be?

   <details><summary>Answer</summary>

   No — and that's the lesson: a JWT is **signed, not encrypted**. Anyone holding the token can read `sub`, `role` and `exp`. So user IDs and roles are fine in a token, and anything secret (passwords, hashes, other people's data) must never go in. The signature stops tampering; it hides nothing.

   </details>

4. <!-- q: open id="4e80505e-bbcc-4672-a036-ca7b43722ef9" -->
   Ada's app refreshes and gets a new pair. A minute later, the *old* refresh token is presented. What happens, to Ada as well as to whoever presented it?

   <details><summary>Answer</summary>

   The old token is found already used — it was rotated. Two parties holding one single-use token means one is a thief, and we can't tell which. So every refresh token Ada has is revoked and the answer is 401 `refresh-token-reused`. Ada logs in again with her password; the thief cannot. Both lose the session, which is the point.

   </details>

5. <!-- q: open id="80bf889d-0767-4b4f-a002-b25c55c060f8" -->
   Why not check "is this email taken?" with a `SELECT` before inserting the new user?

   <details><summary>Answer</summary>

   Because two sign-ups with the same email in the same moment would both find it free, then both insert. The check and the insert aren't one atomic step. Instead: insert straight away, let the unique index on `lower(email)` decide, and map Postgres's `23505` unique violation to `ErrEmailTaken` with `errors.As` on `*pgconn.PgError`.

   </details>

## Before moving on
<!-- bite: 1c5e3699-f696-4db9-b69b-4bd0b2ec0019 -->

The auth service now issues sessions properly: passwords verified against argon2 hashes (or a dummy, so timing leaks nothing), access tokens signed with every JWT option pinned, and refresh tokens that are random, hashed, single-use and rotating — with reuse treated as theft.

**Next:** [[backend/frameworks/net-http/04-who-can-do-what/027-authentication-3|Authentication 3: The Current User and the Routes]]. Checking the token on every request, leaving the identity in the context, and requiring a login where one is needed — while v1 keeps working untouched.

## Related
<!-- bite: 4469cc0e-6869-4b47-9696-6a5befd753fb -->

- [[backend/frameworks/net-http/04-who-can-do-what/025-authentication-1|Previous: Authentication 1: Passwords, Sessions and Tokens]]
- [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] — the last-plate guarded UPDATE that `MarkUsed` reuses
- [[backend/frameworks/express/04-who-can-do-what/025-authentication-2|The same lesson in Express]] — access and refresh tokens with jose

## About this lesson
<!-- bite: f62843b1-e176-4d0c-a994-0a61b7780b82 -->
<!-- bite: d837d085-27fa-4b7a-8e8c-a41ca2fe465e -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, pictures, quiz) without running the code again.
- **Level:** Intermediate to Advanced. Lesson 26, part 2 of 3 on authentication, in [[backend/frameworks/net-http/index|net/http]]. Covers signing and verifying JWTs with every option pinned (algorithm, issuer, audience, required expiry, our clock, leeway), refresh tokens as random hashed values, a service that never reveals whether an email exists, rotation with reuse detection, an atomic `MarkUsed`, and mapping `23505` to email-taken. Written for Go 1.24 or later, golang-jwt v5 and pgx v5.
- **History:** split from the old lesson *Authentication* on 2026-12-10 without re-checking; brought to the standard on 2026-12-11.
