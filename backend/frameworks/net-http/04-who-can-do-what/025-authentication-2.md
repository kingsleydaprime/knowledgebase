---
id: f0d51d97-2992-45fc-b1c9-01c15159ae1a
---

# Authentication 2: Access and Refresh Tokens

**This lesson carries on from [[backend/frameworks/net-http/04-who-can-do-what/024-authentication-1|Authentication 1: Passwords, Sessions and Tokens]].**

## Step 5: signing and checking access tokens
<!-- bite: 2e16bc79-ff7c-4f39-baf6-93abe2dbda11 -->

A JWT is three pieces of base64url joined by dots:

```text
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9 . eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiI0MiIs... . 8xQm3k...
          header                                    payload (the claims)                  signature
```

The **header** says which algorithm signed it (`{"alg":"HS256"}`). The **payload** holds the claims (`{"sub":"42","role":"customer","exp":1795...}`). The **signature** is made from the first two plus our secret key. Change one letter of the payload, like `"role":"admin"`, and the signature no longer matches.

Paste a token into any JWT decoder website and you'll see the payload in plain text. **A JWT is signed, not encrypted.** Never put anything secret in it. A user ID and a role are fine.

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
2. **`WithIssuer` and `WithAudience`**: Only accept tokens *we* made *for this app*. When lesson 25 adds a second service with its own tokens, this stops one service's tokens working at another.
3. **`WithExpirationRequired`**: golang-jwt checks `exp` when it's there, but a token **without** an `exp` would otherwise be accepted for ever. This makes it required.
4. **`WithTimeFunc(t.now)`**: The library uses our clock, not `time.Now`, so tests can check "a token from 16 minutes ago is refused" without waiting 16 minutes. The lesson 5 clock again.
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

The service needs two stores. Declared where they're used, the lesson 5 way, in `internal/auth/service.go`:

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

Recognise it? It's the last-plate trick from [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|lesson 8]]: the check is inside the `UPDATE`. If two requests use the same refresh token at the same moment, Postgres lets one `UPDATE` match `used_at IS NULL`; the other finds it already set and changes no rows. Checking `rt.UsedAt` in Go first, then updating, would leave a gap for both to slip through.

The rest of `postgres.go` is ordinary pgx, like lesson 8's stores. The one new idea is in `Users.Create`:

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

**Next:** [[backend/frameworks/net-http/04-who-can-do-what/026-authentication-3|Authentication 3: The Current User and the Routes]].

## About this lesson
<!-- bite: f62843b1-e176-4d0c-a994-0a61b7780b82 -->

Part 2 of 3 of the old lesson *Authentication*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/net-http/04-who-can-do-what/026-authentication-3|Authentication 3: The Current User and the Routes]] until it is brought to the standard.
