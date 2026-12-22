---
id: 11920c92-e4ef-4ebe-b15a-123c0c97659f
---

# Authentication 1: Passwords, Sessions and Tokens

**Authentication is how your backend finds out *who* is making a request: the customer proves who they are once, by logging in, and from then on every request carries proof that it comes from them.**

## Before you start
<!-- bite: 9cd1860e-9cec-4bee-8d75-e5c5be17ca78 -->

You should have the versioned, documented API from [[backend/frameworks/aspnet-core/03-designing-the-api-properly/026-api-docs-2|026 — API Docs with OpenAPI 2]], with the pin at $32$, $38$ files and migrations $001$–$005$.

After this lesson you will be able to:

1. Store passwords as slow argon2id hashes, so a stolen database does not give away anyone's password, and say why argon2id and not ASP.NET Core Identity's built-in hasher.
2. Choose between sessions and tokens for this API, and say which ASP.NET pieces will carry the choice.
3. Create the users, refresh-token and order-owner tables the rest of authentication needs.

## What authentication is
<!-- bite: c747ac1c-1f48-4d9d-9d52-c02929e6db26 -->

Our API's only lock is one shared key, `jollof123`, that every cook knows and that never expires. So how does a backend find out *who* is calling, and keep passwords safe even if the database is stolen? Every app you have logged into does this. You type your email and password once, and after that the app just knows it is you, on every screen, for days, until you log out or it asks you to log in again.

This is part $1$ of $3$. Here we store passwords properly, choose between sessions and tokens, and create the tables. Part $2$ signs and refreshes tokens, and part $3$ puts the logged-in user on every request.

## Where we stopped
<!-- bite: a606786c-5bec-426d-9a5b-46d7d30300cb -->

The only "security" in the app is the staff guard from [[backend/frameworks/aspnet-core/02-the-core-backend/005-middleware|005 — Middleware]], widened in Versioning 2 to a list of prefixes. It has three problems:

1. It is **one shared secret**. When a cook leaves, every other cook needs a new key.
2. It **never expires**. Anyone who sees it once, in a log or over a shoulder, has it forever.
3. **Customers have no accounts.** The guard covers every write under `/orders`, so placing an order needs the staff key, and nothing records whose order it is.

From this arc on, every order belongs to a customer, and the API knows which customer is calling. Deciding what each person is *allowed* to do is authorization, and it comes after this. First we need to know who is who.

## Think of it like this
<!-- bite: 48a57585-12a2-400a-bd45-f2208c2b076a -->

When you first join Mama Put's regulars, you show your face and give your name. That is signing up. She writes you in her book. Next time you show your face again and she checks the book. That is logging in.

Showing your face for every plate would be slow, so once she knows you she gives you a **wristband** for the day. You show the wristband to order. It is only good until evening, so if you lose it nobody can use it for long. At the end of the day you can swap it for a fresh one without showing your face, as long as you hand in a **token card** she gave you. Each card can be swapped only once.

The wristband is an **access token**. The card is a **refresh token**.

**Where the picture stops working.** Mama can see that someone else is wearing your wristband. A server cannot: whoever holds a valid token *is* you, as far as it knows. That is why tokens expire quickly and must be kept secret.

## Terms used in authentication
<!-- bite: 0ede1072-f01c-429c-9eed-c53bc32bc04c -->

1. **Authentication**: This is also written **authn**. It is proving who you are. Logging in is authentication.
2. **Authorization**: This is also written **authz**. It is deciding what you are allowed to do, once we know who you are.
3. **Credential**: This is the thing you prove yourself with. Here, an email and a password.
4. **Password hash**: This is a scrambled version of a password made by a one-way function. You can check a password against it, but you cannot turn it back into the password. We store hashes, never passwords.
5. **Salt**: This is a random value mixed into each hash, so two people with the same password get different hashes.
6. **Session**: This is a record the *server* keeps, saying "this browser belongs to Ada", with a random ID the browser sends back in a cookie.
7. **Token**: This is a piece of text the *client* keeps and sends with every request, usually in the header `Authorization: Bearer <token>`.

## Step 1: never store passwords
<!-- bite: 283b7365-b256-4748-9870-18cc628f129f -->

Here is the rule everything rests on: **if the database is stolen, nobody's password comes with it.** People reuse passwords. If Ada's Mama Put password is also her email password, a leak from us empties her bank account.

So we store a **hash**, and a *slow* one made for passwords. Fast hashes like SHA-256 run billions of times a second, which is exactly what an attacker guessing passwords wants. **Argon2id** is slow on purpose and needs a lot of memory for each guess, so every guess costs real time and real memory. It also adds a random salt.

ASP.NET gives three honest choices. This subject picks the first, and says why:

1. **Argon2id through a small library, behind our own interface (chosen).** `Isopoh.Cryptography.Argon2` writes the standard argon2id text, `$argon2id$v=19$m=65536,t=3,p=4$<salt>$<hash>`, the same shape the Express, FastAPI, Flask and Spring Boot subjects store. One file in our code knows the library's name.
2. **ASP.NET Core Identity's `PasswordHasher<TUser>` (built in, not chosen).** It needs no extra package and is respectable: PBKDF2 with many rounds, salted. It loses on two counts here. PBKDF2 needs almost no memory, so an attacker with graphics cards can run many guesses side by side, which argon2id's memory cost blocks. And its stored text is Identity's own binary format, which no sibling subject can read.
3. **Konscious.Security.Cryptography (not chosen).** Also argon2id, but it hands back raw bytes. We would have to write the standard text ourselves, and hand-written encoding is a place for bugs to hide.

Add the package (the version is recorded, not pinned, like every package in this subject):

```bash
dotnet add package Isopoh.Cryptography.Argon2
```

## Step 1, continued: the hasher
<!-- bite: 3dcf2259-1b16-4598-8592-3f9a135421bb -->

Services will depend on an interface, so a test can hand them a fast fake and production can retune the settings in one file. `Features/Auth/Passwords.cs`:

```csharp
using Isopoh.Cryptography.Argon2;

namespace MamaPutApi.Features.Auth;

public enum PasswordCheck { Wrong, Right, RightButOld }

public interface IPasswords
{
    string Hash(string password);
    PasswordCheck Check(string password, string stored);
}

public sealed class Argon2Passwords : IPasswords
{
    // Starting settings, named as settings. The stored text carries them,
    // so step 1's check can assert them. The library's spelling is a LIVE check.
    private const int MemoryKib = 65536;   // 64 MiB per hash
    private const int Passes = 3;
    private const int Lanes = 4;

    public string Hash(string password) => Argon2.Hash(
        password, timeCost: Passes, memoryCost: MemoryKib, parallelism: Lanes,
        type: Argon2Type.HybridAddressing, hashLength: 32);

    public PasswordCheck Check(string password, string stored)
    {
        if (!Argon2.Verify(stored, password)) return PasswordCheck.Wrong;
        return stored.Contains($"m={MemoryKib},t={Passes},p={Lanes}$")
            ? PasswordCheck.Right
            : PasswordCheck.RightButOld;
    }
}
```

Register it once in `Program.cs`. It holds no state, so one for the whole app is right:

```csharp
builder.Services.AddSingleton<IPasswords, Argon2Passwords>();
```

`HybridAddressing` is the library's name for argon2**id**. The `RightButOld` answer is the upgrade path: when the settings rise, old hashes still check, and part $2$'s login hashes the password again at the new settings, so nobody needs a password reset.

## Seeing a password stored
<!-- bite: a4d3d6a3-9504-44be-ae5b-a6244a020bda -->

Hash the same password twice. Predict: are the two stored texts the same?

```csharp
var a = passwords.Hash("jollof-is-life");
var b = passwords.Hash("jollof-is-life");
// a: $argon2id$v=19$m=65536,t=3,p=4$<salt 1>$<hash 1>
// b: $argon2id$v=19$m=65536,t=3,p=4$<salt 2>$<hash 2>
passwords.Check("jollof-is-life", a);   // Right
passwords.Check("jollof-is-lyf", a);    // Wrong
```

They differ every time, because the salt is random. `Check` still works for both, because the salt and settings travel inside the stored text.

![Storing a password with argon2id: at sign-up the password and a random salt go through a slow, memory-hungry hash and only the self-describing text is kept in users.password_hash; at log-in the typed password is checked against that text, answering Right, Wrong, or RightButOld when the settings in the text are older than today's.](../../../images/aspnet6-password-hash.svg)

## Worked example 1: what a hash costs
<!-- bite: 5d84c126-c4e1-4c60-a162-3a49025d014f -->

**Formula.** Memory held by logins happening at the same moment:

$$\text{memory} = \text{logins at once} \times \text{memory per hash}$$

**Knowns.** Memory per hash $m = 65536$ KiB. Logins at once $= 8$. **Unknown:** memory $= ?$

First turn KiB into MiB, dividing by $1024$:

$$65536 \div 1024 = 64 \text{ MiB per hash}$$

$$\begin{aligned}
\text{memory} &= 8 \times 64 \\
&= \mathbf{512} \text{ MiB}
\end{aligned}$$

Half a gigabyte for eight logins in the same instant. That is the cost we pay on purpose: an attacker guessing a billion passwords pays the same $64$ MiB for every guess. It is also why a login can tie up a server, and why Security 1 limits how often anyone may try.

## Step 2: sessions or tokens?
<!-- bite: f5beb1c0-c557-45b0-b863-d1629b71878e -->

Once Ada has logged in, how does the next request prove it is her? Two main ways.

**Sessions.** The server stores a record, "session `a8f3...` belongs to user $42$", and gives the browser the random ID in a cookie. Every request sends the cookie and the server looks the record up.

1. Easy to end: delete the record and that login is over at once.
2. Needs a lookup on every request.
3. Fits websites best, because browsers send cookies by themselves.

**Tokens (JWTs).** The server signs a small message, "user $42$, customer, expires 15:00", and gives it to the client. Every request sends it in a header. The server checks the signature, with no lookup.

1. No lookup, and any service holding the key can check it, which matters when a second service arrives in Splitting Out a Microservice 1.
2. Fits phone apps and other programs best.
3. Hard to end early: a signed token stays good until it expires.

Mama Put's main client is a **phone app**, and more services are coming. So we use tokens and fix their weakness by keeping them **short**: an access token lasts $15$ minutes. So the phone does not log in every $15$ minutes, it also gets a **refresh token** that we *do* store, so we can cancel it. A short JWT (JSON Web Token) plus a stored, cancellable refresh token gives most of the good of both.

For a website only, a session in an `httpOnly` cookie is often simpler and better. Neither is wrong. Choose for your clients.

## Step 2, continued: which ASP.NET pieces?
<!-- bite: 65536df2-9eb5-4f23-a377-05e4087e96bb -->

ASP.NET has more than one way to carry this, so the choice is made out loud:

1. **The built-in authentication middleware with the JWT bearer handler (chosen).** `AddAuthentication().AddJwtBearer(...)` checks the `Authorization` header on every request and puts the user on `HttpContext.User`. Minimal API handlers can take the user as a parameter, so who is calling shows up in the handler's signature. Part $3$ wires it, and its refusals will speak our problem shape.
2. **ASP.NET Core Identity with `MapIdentityApi` (not chosen).** One line gives `/register`, `/login` and `/refresh` routes. But its tokens are not JWTs: they are sealed with the app's own data-protection keys, so a second service cannot check them without sharing those keys. Its route names and bodies are fixed by the framework, and it stores users through EF Core, which this subject built and registered nowhere.
3. **A hand-written middleware (not chosen).** We would be rewriting what the framework already does well, with more ways to get it wrong.

So we take the framework's checking and write our own sign-up, login and refresh. That keeps our tables, our problem shape, and refresh tokens that catch thieves (part $2$).

## Step 3: the tables
<!-- bite: 1115611f-7e5a-463e-b432-22af945dd29c -->

Migrations continue the subject's numbering ($001$–$005$ have run). `migrations/006_create_users.sql`:

```sql
CREATE TABLE users (
    id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email         text NOT NULL,
    name          text NOT NULL CHECK (length(name) BETWEEN 1 AND 80),
    password_hash text NOT NULL,
    role          text NOT NULL DEFAULT 'customer'
                  CHECK (role IN ('customer', 'staff', 'admin')),
    created_at    timestamptz NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX users_email_idx ON users (lower(email));
```

The unique index is on `lower(email)`, so `Ada@Example.com` and `ada@example.com` cannot be two accounts.

`migrations/007_create_refresh_tokens.sql`:

```sql
CREATE TABLE refresh_tokens (
    id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id    bigint NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    token_hash text NOT NULL UNIQUE,
    expires_at timestamptz NOT NULL,
    used_at    timestamptz,
    revoked_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now()
);
```

This table stores a **hash** of each token, not the token. If it leaks, the tokens in it are useless.

## Step 3, continued: orders get an owner
<!-- bite: c8f8740d-43b8-492a-a521-593c343b7cdd -->

`migrations/008_orders_belong_to_customers.sql`:

```sql
ALTER TABLE orders ADD COLUMN customer_id bigint REFERENCES users (id);
CREATE INDEX orders_customer_id_idx ON orders (customer_id);
```

`customer_id` may be empty, because orders placed before today have no customer. Every new order will have one once part $3$ wires it.

The C# shapes the repositories will speak, in `Features/Auth/User.cs`:

```csharp
namespace MamaPutApi.Features.Auth;

public enum Role { Customer, Staff, Admin }

public static class Roles
{
    public static string Wire(this Role role) => role.ToString().ToLowerInvariant();

    public static Role Parse(string wire) => wire switch
    {
        "customer" => Role.Customer,
        "staff" => Role.Staff,
        "admin" => Role.Admin,
        _ => throw new InvalidOperationException($"Unknown role: {wire}"),
    };
}

public sealed record User(long Id, string Email, string Name, string PasswordHash, Role Role);
```

`User` carries the password hash because login needs it. Nothing that faces the outside ever includes it.

Run the migrations the way you always do: `dotnet run -- --migrate`.

**Done when** `\d users` in `psql` shows the table and the `users_email_idx` index, and inserting `Ada@Example.com` after `ada@example.com` fails with a unique violation.

## Worked example 2: the counts
<!-- bite: 837b92ae-b2e4-438c-90af-aa7a16656ea8 -->

**Formula.** Files after $=$ files before $+$ new files. Migrations the same way.

**Knowns.** Files before $= 38$. New: three migrations, `Passwords.cs`, `User.cs`, so $5$. Migrations before $= 5$, new $= 3$. **Unknown:** files $= ?$, migrations $= ?$

$$\begin{aligned}
\text{files} &= 38 + 5 = \mathbf{43} \\
\text{migrations} &= 5 + 3 = \mathbf{8}
\end{aligned}$$

The pin stays at $32$: tables and a hasher are not routes. The routes come in part $3$.

## The C# in this lesson
<!-- bite: bbca6ad2-64ea-4b34-9149-ba0dd6873881 -->

1. **`interface IPasswords` with a singleton `Argon2Passwords`**: Services ask the interface. The one class that names the library is the only place to change when settings rise.
2. **`enum PasswordCheck { Wrong, Right, RightButOld }`**: Three answers instead of `true`/`false`, so "right, but hash it again" cannot be forgotten.
3. **`$"m={MemoryKib},t={Passes},p={Lanes}$"`**: An interpolated string. The trailing `$` is a literal character, the separator before the salt.
4. **`public static string Wire(this Role role)`**: An extension method. It reads `role.Wire()`, as if `Role` had the method itself.
5. **`wire switch { ... }`**: A switch expression. The `_` arm catches everything else, so an unknown role fails loudly instead of being guessed.

## Your project so far
<!-- bite: abaf209d-ab2f-476e-89c0-bb4f35da03a9 -->

```text
mama-put-api/
└── (changed files only this lesson; the full tree stands in 019)
    ├── <project>.csproj                     ← + Isopoh.Cryptography.Argon2 (version recorded, not pinned)
    ├── Program.cs                           ← AddSingleton<IPasswords, Argon2Passwords>()
    ├── migrations/
    │   ├── 006_create_users.sql             ← NEW: users, roles, unique lower(email)
    │   ├── 007_create_refresh_tokens.sql    ← NEW: hashed, expiring, single-use refresh tokens
    │   └── 008_orders_belong_to_customers.sql ← NEW: orders.customer_id
    └── Features/
        └── Auth/
            ├── Passwords.cs                 ← NEW: IPasswords, Argon2Passwords, PasswordCheck
            └── User.cs                      ← NEW: Role, Roles.Wire/Parse, User
```

Files $38 + 5 = 43$, migrations $5 + 3 = 8$, pin still $32$. Nothing uses the new files yet.

## Common pitfalls
<!-- bite: aa207591-d1e0-49bb-88f1-6b5fd73e310e -->

1. **Storing passwords, or fast hashes of them.** Never MD5, SHA-1 or plain SHA-256 for passwords. Use a slow password hash.
2. **No longest password.** A huge password makes hashing eat CPU. Part $2$'s inputs cap it at $128$ characters.
3. **Copying library defaults as facts.** The settings are ours, named in one file, and the stored text shows them. Check the text your first run produces.
4. **Hashing at the call site.** A `new Argon2Passwords()` inside a service method is a second, hidden policy that tests cannot replace. Ask for `IPasswords`.
5. **A unique index on `email` instead of `lower(email)`.** Then capital letters make a second account.

## Check your understanding
<!-- bite: 6b1c4d4e-9231-40f8-9d61-62cd53aea5aa -->

Try each one before you open the answer.

1. <!-- q: mcq id="a61c0e21" -->
   Which way should Mama Put's ASP.NET API store customers' passwords?

   - [x] As argon2id hashes, through one class behind an `IPasswords` interface
   - [ ] As SHA-256 hashes from `SHA256.HashData`
   - [ ] As the passwords themselves, encrypted with a key in settings
   - [ ] As MD5 hashes with a salt

   <details><summary>Answer</summary>

   Password hashes must be slow and memory-hungry, so every guess costs an attacker real time and memory. SHA-256 and MD5 are fast. Encryption can be undone by anyone who gets the key.

   </details>

2. <!-- q: mcq id="b72d1f32" -->
   You hash `jollof-is-life` twice with argon2id. What do you get?

   - [x] Two different texts, and both check as right
   - [ ] The same text both times
   - [ ] Two different texts, and only the first checks as right
   - [ ] The same text, unless the app restarted in between

   <details><summary>Answer</summary>

   Each hash gets a new random salt, so the texts differ. Both check as right because the salt and settings are stored inside the text.

   </details>

3. <!-- q: open id="c83e2043" -->
   ASP.NET Core Identity's `PasswordHasher<TUser>` is built in. Give two reasons this subject did not choose it.

   <details><summary>Answer</summary>

   PBKDF2 needs almost no memory, so attackers can run many guesses side by side on graphics cards; argon2id's memory cost blocks that. And its stored text is Identity's own format, which the sibling subjects' argon2id text does not match.

   </details>

4. <!-- q: gap id="d94f3154" answers="15|fifteen" -->
   A signed token stays good until it expires, so Mama Put's access tokens last ___ minutes.

   <details><summary>Answer</summary>

   $15$ minutes. A refresh token, which is stored and can be cancelled, gets a new one.

   </details>

5. <!-- q: open id="e05a4265" -->
   Why does this subject not use `MapIdentityApi` for its login routes?

   <details><summary>Answer</summary>

   Its tokens are sealed with the app's own data-protection keys, so a second service cannot check them without sharing those keys. Its route names and bodies are fixed by the framework, and it stores users through EF Core, which this subject registered nowhere.

   </details>

## Check your understanding: worked problems
<!-- bite: 04c3844d-1961-459b-8711-8a0d07b7bd94 -->

1. <!-- q: exact id="f16b5376" answer="1024" -->
   A server uses argon2id at $m = 65536$ KiB. Sixteen customers log in at the same instant. How many MiB of memory do the hashes hold together?

   <details><summary>Answer</summary>

   $65536 \div 1024 = 64$ MiB per hash, and $16 \times 64 = 1024$ MiB, which is $1$ GiB.

   </details>

2. <!-- q: exact id="071c6487" answer="20" -->
   On one laptop core, one argon2id hash takes $50$ ms. How many password guesses can an attacker make per second on that core?

   <details><summary>Answer</summary>

   $1000 \div 50 = 20$ guesses per second. A fast hash on the same core manages millions.

   </details>

3. <!-- q: exact id="182d7598" answer="12" -->
   A project has $9$ files and $2$ migrations. A lesson adds $2$ migrations and $1$ C# file. Migration files count as files. How many files does it have now?

   <details><summary>Answer</summary>

   $9 + 2 + 1 = 12$. The migrations count rises to $4$ as well.

   </details>

4. <!-- q: mcq id="293e86a9" -->
   The `users` table has `CREATE UNIQUE INDEX ... ON users (lower(email))` and holds `ada@example.com`. What happens when someone signs up as `ADA@example.com`?

   - [x] The insert fails with a unique violation
   - [ ] A second account is created
   - [ ] The first account's email is replaced
   - [ ] The insert succeeds and the email is stored in lower case

   <details><summary>Answer</summary>

   Both emails become `ada@example.com` under `lower(...)`, so the index refuses the second row.

   </details>

## Practice
<!-- bite: ffc34d7e-e727-4d04-9427-f8ef98c6fc52 -->

1. Write a test that hashes `"jollof-is-life"` twice with `Argon2Passwords` and asserts: both texts start with `$argon2id$v=19$m=65536,t=3,p=4$`, both check as `Right`, a mistyped password checks as `Wrong`, and the two texts differ.
2. Make a second hasher with `Passes = 4`, hash with the first and check with the second. Assert `RightButOld`.
3. Time five hashes and five `SHA256.HashData` calls on the same text with `Stopwatch`.

**Done when** your test passes, and you can say roughly how many times slower argon2id is than SHA-256 on your machine, and how many logins one core can serve per second.

## Before moving on
<!-- bite: c8bce14a-bb3e-4db7-a415-13152f3d8d7a -->

Passwords will be stored as argon2id hashes behind one interface. We chose short-lived tokens plus refresh tokens for a phone app, checked by ASP.NET's own JWT bearer handler, and the tables are in place.

But nobody can log in yet. Nothing makes a token, and nothing checks one.

**Next:** [[backend/frameworks/aspnet-core/04-who-can-do-what/028-authentication-2|028 — Authentication 2: Access and Refresh Tokens]]. Signing JWTs, refresh tokens that rotate and catch thieves, and the auth service behind sign-up and login.

## Related
<!-- bite: f362da14-58e5-4427-bd82-23fa8932aba8 -->

- [[backend/frameworks/express/04-who-can-do-what/025-authentication-1|Authentication 1 in Express]]: the same tables and argon2id, through `argon2` for Node
- [[backend/frameworks/spring-boot/04-who-can-do-what/027-authentication-1|Authentication 1 in Spring Boot]]: a delegating argon2 encoder and the no-starter decision
- [[backend/07-auth/01-authentication-1/index|Authentication Flows]]: the idea in any framework

## About this lesson
<!-- bite: 3432ad13-560b-45d0-a5a4-622bb67d7d2d -->

- **Not run yet (app code):** no .NET SDK exists on the authoring machine, so the `Isopoh.Cryptography.Argon2` call and its parameter names, the stored-text spelling, `RightButOld`, and the migrations' run are what they should do, modelled in `scripts/diagrams/aspnet_batch6.py` (64 MiB per hash, $8 \times 64 = 512$ MiB, files $38 + 5 = 43$, migrations $5 + 3 = 8$, pin $32$ held), asserted there before drawing, not observed. LIVE entry $174$ queues the library's spelling, the stored text and the unique-index refusal.
- **Level:** Intermediate. Lesson $027$ of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: part $1$ of $3$ on authentication — argon2id hashing, sessions versus tokens, the ASP.NET pieces chosen, and the users, refresh-token and order-owner tables.
- **Sources:** this stub's topic list (argon2id password hashing, sessions versus tokens, the tables), the Express and Spring Boot Authentication 1 lessons read for this batch, and lessons $005$, $010$ and $012$–$024$ here for the guard, the error kinds and the migrations. Divergences stated in the open: Isopoh over Identity's PBKDF2 hasher and Konscious, the framework's JWT bearer handler chosen where Spring Boot avoided its starter, and `MapIdentityApi` named and not chosen.
