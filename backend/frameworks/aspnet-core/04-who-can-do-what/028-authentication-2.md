---
id: 12d4f6b3-9510-4497-bbd8-dd408f39b578
---

# Authentication 2: Access and Refresh Tokens

**An access token is a short-lived signed text the phone sends with every request; a refresh token is a long-lived, single-use secret it sends only to get a new access token.**

## Before you start
<!-- bite: 08b3a159-71ac-47e7-8677-0801e4ddd87e -->

You should have the argon2id hasher and the `users`, `refresh_tokens` and `orders.customer_id` migrations from [[backend/frameworks/aspnet-core/04-who-can-do-what/027-authentication-1|027 — Authentication 1]], with $43$ files, migrations $001$–$008$ and the pin at $32$.

After this lesson you will be able to:

1. Sign access tokens, and write down the rules that check them: one algorithm, our issuer, our audience, a small clock allowance.
2. Make refresh tokens that are random, stored only as hashes, and single-use.
3. Build the auth service behind sign-up, login, refresh and logout, with rotation and reuse detection.

## What access and refresh tokens are
<!-- bite: aa45dee6-9ab3-4150-a157-9dba80ff622e -->

How does Ada stay logged in for weeks, when a stolen token should be useful to a thief for only minutes? Two tokens with two jobs. The access token goes with every request and dies after $15$ minutes. The refresh token stays on the phone, goes only to `/auth/refresh`, lasts $30$ days, and works once.

This is part $2$ of $3$. We sign access tokens, make refresh tokens, and write the service that hands out both.

## Where we stopped
<!-- bite: d0a2fa4f-d494-486e-a09b-8e6ae3080f7a -->

Part $1$ left hashed passwords and empty tables. Nothing can make a token yet, and the staff key is still the only lock.

## Terms used in this lesson
<!-- bite: 62ae6763-339e-4c34-9f4e-1b38ef579b90 -->

1. **JWT**: This stands for **JSON Web Token**. It is a token carrying claims, like "user $42$, role customer, expires 15:00", plus a signature, so the server can check nobody changed it without looking anything up.
2. **Claim**: This is one fact inside a JWT. `sub` (subject) is the user's id, `exp` is when it expires, `iss` is who made it, and `aud` is who it is for.
3. **Signing key**: This is the secret the signature is made with. Whoever has it can make tokens for anyone.
4. **Clock skew**: This is how far apart two computers' clocks may be. The checker allows a little, so a token is not refused because one clock runs a few seconds fast.
5. **Rotation**: This is giving a new refresh token every time one is used, and retiring the old one.

## Step 1: signing access tokens
<!-- bite: 3094d989-13cc-4725-81a4-7eafac3d1ebb -->

ASP.NET's JWT pieces come in one package. It brings the bearer handler that part $3$ wires, and the token handler we sign with here:

```bash
dotnet add package Microsoft.AspNetCore.Authentication.JwtBearer
```

The signing secret is configuration, never code. Make a long random one and export it, as you did with the connection string in Data with PostgreSQL 1:

```bash
export Jwt__Secret="$(openssl rand -base64 48)"
```

`Features/Auth/AccessTokens.cs`, first the settings and their check:

```csharp
using System.ComponentModel.DataAnnotations;
using System.Security.Claims;
using System.Text;
using Microsoft.IdentityModel.JsonWebTokens;
using Microsoft.IdentityModel.Tokens;

namespace MamaPutApi.Features.Auth;

public sealed class JwtSettings
{
    [Required]
    public string Secret { get; set; } = "";
    public string Issuer { get; set; } = "mama-put-api";
    public string Audience { get; set; } = "mama-put-app";
    public TimeSpan Lifetime { get; set; } = TimeSpan.FromMinutes(15);
}
```

And in `Program.cs`:

```csharp
builder.Services.AddOptions<JwtSettings>()
    .Bind(builder.Configuration.GetSection("Jwt"))
    .ValidateDataAnnotations()
    .Validate(s => Encoding.UTF8.GetByteCount(s.Secret) >= 32,
              "Jwt__Secret must be at least 32 bytes.")
    .ValidateOnStart();
builder.Services.AddSingleton<AccessTokens>();
```

`ValidateOnStart` refuses to start the app with a short or missing secret. It runs when the host *starts*, not when it is built. That matters because build-time document generation from API Docs 2 builds the host and never starts it, so the build keeps working with no secret set.

## Step 1, continued: the signer and its rules
<!-- bite: 2138d316-08fe-4165-88ce-759400744da5 -->

The rest of `AccessTokens.cs`. One class owns both the signing and the rules that check, so they can never disagree:

```csharp
public sealed class AccessTokens(IOptions<JwtSettings> options, TimeProvider clock)
{
    private readonly JwtSettings _s = options.Value;
    private readonly JsonWebTokenHandler _handler = new();

    private SymmetricSecurityKey Key => new(Encoding.UTF8.GetBytes(_s.Secret));

    public string Sign(User user)
    {
        var now = clock.GetUtcNow().UtcDateTime;
        return _handler.CreateToken(new SecurityTokenDescriptor
        {
            Issuer = _s.Issuer,
            Audience = _s.Audience,
            Subject = new ClaimsIdentity([
                new Claim("sub", user.Id.ToString()),
                new Claim("role", user.Role.Wire()),
            ]),
            IssuedAt = now,
            NotBefore = now,
            Expires = now + _s.Lifetime,
            SigningCredentials = new SigningCredentials(Key, SecurityAlgorithms.HmacSha256),
        });
    }

    public int LifetimeSeconds => (int)_s.Lifetime.TotalSeconds;

    public TokenValidationParameters Rules => new()
    {
        ValidIssuer = _s.Issuer,
        ValidAudience = _s.Audience,
        IssuerSigningKey = Key,
        ValidAlgorithms = [SecurityAlgorithms.HmacSha256],
        ClockSkew = TimeSpan.FromSeconds(30),
        NameClaimType = "sub",
        RoleClaimType = "role",
    };
}
```

(`using Microsoft.Extensions.Options;` joins the usings at the top.) A JWT is three base64url pieces joined by dots: a header (`{"alg":"HS256"}`), a payload (`{"sub":"42","role":"customer","exp":...}`) and a signature made from the first two and our key. Change one letter of the payload and the signature no longer matches.

Paste a token into a JWT decoder and you will read the payload in plain text. **A JWT is signed, not encrypted.** Never put a secret in it. An id and a role are fine.

## Step 1, continued: what each rule closes
<!-- bite: 9f0ae1ea-266e-4a94-98f3-7e475512e8d0 -->

Every line in `Rules` closes a real hole:

1. **`ValidAlgorithms = [HS256]`**: only our one algorithm. Old libraries accepted a token whose header said `"alg": "none"` and skipped the check.
2. **`ValidIssuer` and `ValidAudience`**: only tokens *we* made *for this app*. When a second service makes its own tokens, they will not work here.
3. **`ClockSkew = 30 seconds`**: **this one is an ASP.NET trap.** The default allowance is $5$ minutes, so a "15-minute" token is really accepted for $20$. Worked example $1$ counts it. We set $30$ seconds on purpose.
4. **`NameClaimType` and `RoleClaimType`**: tell ASP.NET which claims hold the user and the role, so `User.IsInRole("staff")` works in Authorization 1.

HS256 (HMAC with SHA-256, one shared secret) is right *at this stage*: one service both makes and checks tokens. When a second service only needs to check them, it should not hold a key that can also make them. That is the day to move to a public and private key pair, and Splitting Out a Microservice names it.

## Worked example 1: how long a token really lives
<!-- bite: 4a01f246-01be-489a-931d-f914c535048a -->

**Formula.** The checker accepts a token until

$$\text{accepted life} = \text{lifetime} + \text{clock skew}$$

**Knowns.** Lifetime $= 15$ minutes. Skew is the default $5$ minutes, or our $30$ seconds $= 0.5$ minutes. **Unknown:** accepted life $= ?$ for each.

$$\begin{aligned}
\text{default:}\quad &15 + 5 = \mathbf{20} \text{ minutes} \\
\text{ours:}\quad &15 + 0.5 = \mathbf{15.5} \text{ minutes}
\end{aligned}$$

With the default, a stolen token works a third longer than we promised: $5 \div 15 = \tfrac{1}{3}$. Thirty seconds still covers clocks a little out of step.

## Step 2: refresh tokens
<!-- bite: 6153aab9-93ab-4dd4-9090-ac4890c232d5 -->

A refresh token carries no information. It only needs to be impossible to guess. So it is $32$ random bytes, and we keep only its hash. `Features/Auth/RefreshTokens.cs`:

```csharp
using System.Security.Cryptography;
using System.Text;
using Microsoft.AspNetCore.WebUtilities;

namespace MamaPutApi.Features.Auth;

public static class RefreshTokens
{
    public static readonly TimeSpan Lifetime = TimeSpan.FromDays(30);

    public static string New() =>
        WebEncoders.Base64UrlEncode(RandomNumberGenerator.GetBytes(32));

    public static string Hash(string token) =>
        Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(token)));
}
```

Wait, did part $1$ not say "never a fast hash"? For **passwords**, yes, because people choose guessable ones. A refresh token is $32$ *random* bytes. There are $2^{256}$ of them, so guessing is hopeless however fast the hash. A fast hash is right here, and it lets us find the token by its hash in one indexed lookup.

`RandomNumberGenerator`, not `Random`. `Random` is predictable: see enough of its output and you can work out the rest.

## Step 2, continued: using a token only once
<!-- bite: 14ec255e-bb2a-474d-b5f4-34644d997b60 -->

The refresh-token repository, `Features/Auth/RefreshTokensRepository.cs`, has four methods: `CreateAsync(userId, tokenHash, expiresAt)`, `FindByHashAsync(tokenHash)`, `RevokeAllForUserAsync(userId)`, and the important one:

```csharp
public async Task<bool> MarkUsedAsync(long id)
{
    await using var conn = new NpgsqlConnection(_connectionString);
    var changed = await conn.ExecuteAsync(
        "UPDATE refresh_tokens SET used_at = now() WHERE id = @id AND used_at IS NULL",
        new { id });
    return changed == 1;
}
```

Recognise it? It is the last-plate trick from [[backend/frameworks/aspnet-core/02-the-core-backend/014-data-with-postgres-3|014 — Data with PostgreSQL 3]]. If two requests use the same refresh token at the same moment, only one `UPDATE` finds `used_at IS NULL`. The other changes $0$ rows and gets `false`.

The record it reads, beside it:

```csharp
public sealed record StoredRefreshToken(
    long Id, long UserId, DateTimeOffset ExpiresAt, DateTimeOffset? UsedAt, DateTimeOffset? RevokedAt);
```

`Features/Auth/UsersRepository.cs` has `FindByEmailAsync`, `FindByIdAsync`, `UpdatePasswordHashAsync` and `CreateAsync`. Its `CreateAsync` turns a unique violation into our conflict:

```csharp
catch (PostgresException e) when (e.SqlState == PostgresErrorCodes.UniqueViolation)
{
    throw new AppError(AppErrorKind.Conflict, "email-taken",
        "An account with this email already exists. Try logging in.");
}
```

Every query that reads `users` selects with `lower(email) = lower(@email)`, the same expression the unique index holds.

## Seeing the two tokens
<!-- bite: 5f3251ff-a8e2-47f9-848e-0164ea6dd910 -->

Here is the life of both tokens, including a thief replaying an old refresh token.

![Access and refresh tokens in ASP.NET: login gives a 15-minute signed access token, accepted for 15.5 minutes with the 30-second skew, and a 30-day refresh token stored only as a SHA-256 hash; refreshing marks the old token used and gives a new pair; an already-used refresh token coming back revokes every refresh token the user has and answers 401 refresh-token-reused.](../../../images/aspnet6-token-refresh.svg)

## Step 3: the inputs
<!-- bite: c0c27123-f15a-44f9-9bce-785d3eecac80 -->

`Features/Auth/AuthInputs.cs`, with the same attributes the menu's inputs use:

```csharp
using System.ComponentModel.DataAnnotations;

namespace MamaPutApi.Features.Auth;

public sealed record SignupInput(
    [property: Required, EmailAddress, StringLength(254)] string Email,
    [property: Required, StringLength(80, MinimumLength = 1)] string Name,
    [property: Required, StringLength(128, MinimumLength = 10)] string Password);

public sealed record LoginInput(
    [property: Required, StringLength(254)] string Email,
    [property: Required, StringLength(128)] string Password);

public sealed record RefreshInput(
    [property: Required, StringLength(200, MinimumLength = 20)] string RefreshToken);

public sealed record TokenPair(string AccessToken, string RefreshToken, int ExpiresIn);
```

The password has a **most**, $128$. Argon2id is slow on purpose, so a $10$-megabyte "password" would tie up the server. At least $10$, at most $128$, and no "must contain a symbol" rules. Length beats complexity.

## Step 3, continued: the auth service
<!-- bite: 775ff2b4-8be6-49a8-94e4-3cad368b7773 -->

`Features/Auth/AuthService.cs`:

```csharp
public sealed class AuthService(
    UsersRepository users, RefreshTokensRepository refreshTokens,
    AccessTokens accessTokens, IPasswords passwords, DummyHash dummy, TimeProvider clock)
{
    private static AppError WrongLogin() => new(AppErrorKind.Unauthenticated,
        "wrong-email-or-password", "The email or password is wrong.");
    private static AppError BadRefresh(string code) => new(AppErrorKind.Unauthenticated,
        code, "Please log in again.");

    private async Task<TokenPair> IssueAsync(User user)
    {
        var refresh = RefreshTokens.New();
        await refreshTokens.CreateAsync(user.Id, RefreshTokens.Hash(refresh),
            clock.GetUtcNow() + RefreshTokens.Lifetime);
        return new TokenPair(accessTokens.Sign(user), refresh, accessTokens.LifetimeSeconds);
    }

    public async Task<TokenPair> SignupAsync(SignupInput input)
    {
        var email = input.Email.Trim().ToLowerInvariant();
        var user = await users.CreateAsync(email, input.Name.Trim(), passwords.Hash(input.Password));
        return await IssueAsync(user);
    }

    public async Task<TokenPair> LoginAsync(LoginInput input)
    {
        var user = await users.FindByEmailAsync(input.Email.Trim());
        var check = passwords.Check(input.Password, user?.PasswordHash ?? dummy.Value);
        if (user is null || check == PasswordCheck.Wrong) throw WrongLogin();
        if (check == PasswordCheck.RightButOld)
            await users.UpdatePasswordHashAsync(user.Id, passwords.Hash(input.Password));
        return await IssueAsync(user);
    }
```

## Step 3, continued: refresh and logout
<!-- bite: 5274c07c-0ee3-40d5-a5e8-dd22c7f75b61 -->

The rest of the service:

```csharp
    public async Task<TokenPair> RefreshAsync(string token)
    {
        var record = await refreshTokens.FindByHashAsync(RefreshTokens.Hash(token));
        if (record is null || record.RevokedAt is not null || record.ExpiresAt <= clock.GetUtcNow())
            throw BadRefresh("invalid-refresh-token");
        if (!await refreshTokens.MarkUsedAsync(record.Id))
        {
            await refreshTokens.RevokeAllForUserAsync(record.UserId);
            throw BadRefresh("refresh-token-reused");
        }
        var user = await users.FindByIdAsync(record.UserId)
            ?? throw BadRefresh("invalid-refresh-token");
        return await IssueAsync(user);
    }

    public async Task LogoutAsync(string token)
    {
        var record = await refreshTokens.FindByHashAsync(RefreshTokens.Hash(token));
        if (record is not null) await refreshTokens.RevokeAllForUserAsync(record.UserId);
    }
}

public sealed class DummyHash(IPasswords passwords)
{
    private readonly Lazy<string> _value = new(() => passwords.Hash("not-a-real-password"));
    public string Value => _value.Value;
}
```

Register them in `Program.cs`: the two repositories and `AuthService` scoped like the others, `DummyHash` as a singleton so it is made once.

## Step 3, continued: four decisions
<!-- bite: 058486ff-c210-449d-b6c6-74b486f612bf -->

Four careful choices hide in that service. Each one stops a real attack.

1. **Login never says which part was wrong.** "No account with that email" tells an attacker who is a customer. Both cases answer "The email or password is wrong."
2. **Login takes the same time either way.** If there is no such email and we answered at once, it would take about $2$ ms, against about $50$ ms for a real account with a wrong password. Timing the answer would tell an attacker which emails exist. So with no user we still check against the **dummy hash**, made once, the first time it is needed.
3. **Refresh tokens are single-use, and they rotate.** Every refresh gives a *new* refresh token and marks the old one used. A stolen one stops working the moment the real app uses it.
4. **Reuse means theft.** If a used refresh token comes back, two people have it: the real app and a thief. We cannot tell which is which, so we revoke **every** refresh token the user has. Both are logged out. The customer logs in again with their password, and the thief cannot. This is **refresh token rotation with reuse detection**.

Sign-up needs no "is this email taken?" check before the insert: the unique index answers, even for two sign-ups racing at the same moment, and `CreateAsync` turns its refusal into `409 email-taken`.

## Worked example 2: how hard a refresh token is to guess
<!-- bite: 96efae6a-3942-486c-b918-fa393441f39a -->

**Formula.** Base64url writes $6$ bits per character, so with no padding

$$\text{characters} = \left\lceil \frac{8 \times \text{bytes}}{6} \right\rceil$$

**Knowns.** Bytes $= 32$. **Unknown:** characters $= ?$, and how many tokens are possible.

$$\begin{aligned}
\text{characters} &= \left\lceil \frac{8 \times 32}{6} \right\rceil = \left\lceil \frac{256}{6} \right\rceil \\
&= \lceil 42.67 \rceil = \mathbf{43}
\end{aligned}$$

$256$ random bits means $2^{256}$ possible tokens. That is why `RefreshInput` takes $20$ to $200$ characters: our $43$ sits well inside, and anything far outside is refused before it reaches the database.

## The C# in this lesson
<!-- bite: fadb724a-7541-44a3-bea6-82ce56692137 -->

1. **`AddOptions<JwtSettings>().Bind(...).ValidateOnStart()`**: Reads the `Jwt` section (from `Jwt__Secret` and friends) into a class, and refuses to start if a rule fails.
2. **`class AccessTokens(IOptions<JwtSettings> options, TimeProvider clock)`**: A primary constructor. Both arrive by injection, and `clock` lets a test sign at any time.
3. **`new SecurityTokenDescriptor { ... }`**: Object initialiser syntax, setting properties by name. `CreateToken` turns it into the signed text.
4. **`catch (PostgresException e) when (e.SqlState == ...)`**: An exception filter. Only a unique violation is caught; any other database error keeps going up to the handler.
5. **`user?.PasswordHash ?? dummy.Value`**: If `user` is `null`, `?.` gives `null` instead of crashing, and `??` swaps in the dummy.
6. **`new Lazy<string>(() => ...)`**: Runs the function the first time `.Value` is read, then keeps the answer.

## Your project so far
<!-- bite: 5fc384fe-b570-4f34-a6ff-4d4480f77baf -->

```text
mama-put-api/
└── (changed files only this lesson; the full tree stands in 019)
    ├── <project>.csproj              ← + Microsoft.AspNetCore.Authentication.JwtBearer (version recorded)
    ├── Program.cs                    ← JwtSettings options with ValidateOnStart; auth registrations
    └── Features/
        └── Auth/
            ├── AccessTokens.cs       ← NEW: JwtSettings, Sign, LifetimeSeconds, Rules
            ├── RefreshTokens.cs      ← NEW: New (32 random bytes), Hash (SHA-256)
            ├── RefreshTokensRepository.cs ← NEW: create, find by hash, MarkUsedAsync, revoke all
            ├── UsersRepository.cs    ← NEW: find, create with 23505 → email-taken, update hash
            ├── AuthInputs.cs         ← NEW: SignupInput, LoginInput, RefreshInput, TokenPair
            └── AuthService.cs        ← NEW: signup, login, refresh, logout; DummyHash
```

Files $43 + 6 = 49$, migrations still $8$, pin still $32$. The service exists, but no route calls it yet.

## Common pitfalls
<!-- bite: 204aac99-364b-47ef-bf9c-e098b8564f4d -->

1. **Leaving `ClockSkew` at its default.** Your $15$-minute token lives $20$.
2. **Putting secrets in the JWT payload.** Anyone can read it. Signed is not encrypted.
3. **A short or committed signing key.** Anyone with it can make an admin token. Keep it in the environment, at least $32$ bytes, and rotate it if it leaks.
4. **Storing refresh tokens as they are.** Store the hash. A leaked table then gives nothing away.
5. **`Random` for tokens.** Use `RandomNumberGenerator`. `Random` can be predicted.
6. **Different answers for "no such email" and "wrong password".** Same words, same time.
7. **Throwing on a bad secret in `Program.cs` directly.** It breaks build-time document generation. `ValidateOnStart` waits until the host starts.

## Check your understanding
<!-- bite: e6003fd8-ac40-4114-a609-84e33d03b171 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3a4b7c01" -->
   You decode an access token in a JWT decoder and read `"role":"customer"`. What does that tell you?

   - [x] JWTs are signed, not encrypted, so anyone can read the payload
   - [ ] The signing key has leaked
   - [ ] The token was made without a signature
   - [ ] The decoder broke the encryption

   <details><summary>Answer</summary>

   The payload is only base64url, which anyone can decode. The signature stops it being *changed*, not *read*. Put nothing secret in it.

   </details>

2. <!-- q: open id="4b5c8d12" -->
   Why is a fast SHA-256 hash right for refresh tokens when part $1$ refused it for passwords?

   <details><summary>Answer</summary>

   People choose guessable passwords, so the hash must make each guess expensive. A refresh token is $32$ random bytes, $2^{256}$ possibilities, so guessing is hopeless however fast the hash, and a fast hash lets us look it up by index.

   </details>

3. <!-- q: open id="5c6d9e23" -->
   A refresh token that was already used comes back. What does the service do, and why?

   <details><summary>Answer</summary>

   It revokes every refresh token that user has and answers `401 refresh-token-reused`. Two parties hold the token, the app and a thief, and we cannot tell which. Logging both out means the real customer logs in again with the password, which the thief does not have.

   </details>

4. <!-- q: open id="6d7eaf34" -->
   Why does login check the password against a dummy hash when no user has that email?

   <details><summary>Answer</summary>

   So both paths take about the same time. Answering at once for an unknown email would let an attacker learn which emails have accounts by timing the replies.

   </details>

5. <!-- q: gap id="7e8fb045" answers="ValidateOnStart|ValidateOnStart()" -->
   The options call that refuses to start the app with a short `Jwt__Secret`, while still letting build-time document generation work, is ___.

   <details><summary>Answer</summary>

   `ValidateOnStart()`. It runs when the host starts, and document generation only builds the host.

   </details>

## Check your understanding: worked problems
<!-- bite: e6253059-6335-41dd-8ad8-ed23b832896a -->

1. <!-- q: exact id="8f90c156" answer="20" -->
   An access token's lifetime is $15$ minutes, and `ClockSkew` is left at the default of $5$ minutes. For how many minutes is the token accepted?

   <details><summary>Answer</summary>

   $15 + 5 = 20$ minutes.

   </details>

2. <!-- q: exact id="90a1d267" answer="22" -->
   A token generator uses $16$ random bytes and writes them in base64url with no padding. How many characters long is each token?

   <details><summary>Answer</summary>

   $\lceil 8 \times 16 \div 6 \rceil = \lceil 128 \div 6 \rceil = \lceil 21.33 \rceil = 22$ characters.

   </details>

3. <!-- q: exact id="a1b2e378" answer="96" -->
   A phone app refreshes its $15$-minute access token whenever it expires, all day. How many refreshes is that in $24$ hours?

   <details><summary>Answer</summary>

   $24 \times 60 = 1440$ minutes, and $1440 \div 15 = 96$ refreshes. Each one rotates the refresh token.

   </details>

4. <!-- q: exact id="b2c3f489" answer="0" -->
   Two requests send the same unused refresh token at the same instant. Both run `UPDATE refresh_tokens SET used_at = now() WHERE id = 7 AND used_at IS NULL`. The first changes $1$ row. How many rows does the second change?

   <details><summary>Answer</summary>

   $0$. After the first commits, `used_at` is set, so the second finds no row matching `used_at IS NULL`. Its `false` means reuse, and every token for that user is revoked.

   </details>

## Practice
<!-- bite: e500c260-77c1-449d-8132-119639c09469 -->

Write tests for `AccessTokens` with a fake `TimeProvider`:

1. Sign a token for user $42$, then check it with `new JsonWebTokenHandler().ValidateTokenAsync(token, tokens.Rules)`. Assert it is valid and the `sub` claim is `"42"`.
2. Move the fake clock forward $15$ minutes and $31$ seconds and check again. Assert it is not valid. At $15$ minutes and $29$ seconds, assert it still is.
3. Change one character in the middle of the token and assert it is not valid.

**Done when** all three tests pass, and the second fails if you delete the `ClockSkew` line.

## Before moving on
<!-- bite: 3b7a1c34-ad38-4b32-95a4-cdf5b7c537ba -->

The service can sign up, log in, refresh with rotation and reuse detection, and log out. Every token rule is written in one place, `AccessTokens.Rules`.

But no route calls the service, nothing reads the `Authorization` header, and placing an order still needs the staff key.

**Next:** [[backend/frameworks/aspnet-core/04-who-can-do-what/029-authentication-3|029 — Authentication 3: The Current User and the Routes]]. The JWT bearer handler, the current user as a handler parameter, the auth routes, and attacking your own login.

## Related
<!-- bite: 18781288-c023-4372-a0d6-4dcd0ea50f67 -->

- [[backend/frameworks/express/04-who-can-do-what/026-authentication-2|Authentication 2 in Express]]: the same service over `jose` and zod
- [[backend/frameworks/spring-boot/04-who-can-do-what/028-authentication-2|Authentication 2 in Spring Boot]]: Spring's JOSE support and the same rotation
- [[backend/frameworks/aspnet-core/02-the-core-backend/014-data-with-postgres-3|014 — Data with PostgreSQL 3]]: the conditional `UPDATE` that makes a token single-use

## About this lesson
<!-- bite: ed0bf3c7-2944-4531-b66f-2105681d7dc3 -->

- **Not run yet (app code):** no .NET SDK exists on the authoring machine, so `JsonWebTokenHandler.CreateToken`, the validation rules, the default $5$-minute skew, the options validation timing against build-time document generation, `WebEncoders.Base64UrlEncode`, the `PostgresException` filter and every service answer are what they should do, modelled in `scripts/diagrams/aspnet_batch6.py` ($15 + 5 = 20$ and $15 + 0.5 = 15.5$ minutes, $\lceil 256 \div 6 \rceil = 43$ characters, $96$ refreshes a day, files $43 + 6 = 49$, pin $32$ held), asserted there before drawing, not observed. LIVE entry $174$ queues them.
- **Level:** Intermediate. Lesson $028$ of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: part $2$ of $3$ on authentication — signed access tokens and their rules, single-use hashed refresh tokens, and the auth service with rotation and reuse detection.
- **Sources:** this stub's topic list (signed JWTs, refresh tokens with rotation and reuse detection, the auth service), the Express and Spring Boot Authentication 2 lessons read for this batch, and lessons $012$–$014$ and $024$–$026$ here for configuration, the last-plate `UPDATE`, `TimeProvider` and build-time generation. Divergences stated in the open: `JsonWebTokenHandler` from the JwtBearer package where Express used `jose`, the $5$-minute default skew cut to $30$ seconds, and options validation on start where Express threw at boot.
