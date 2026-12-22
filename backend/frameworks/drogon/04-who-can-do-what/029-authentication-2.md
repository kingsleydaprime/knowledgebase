---
id: 8f959dbd-f1d4-41f0-9bef-fc137d4bbbb9
---

# Authentication 2: Access and Refresh Tokens

**An access token is a short-lived, signed text that proves who you are, and a refresh token is a secret that gets you a new one.**

## Before you start
<!-- bite: 84861123-b2bf-4156-8a63-1754e1b314f5 -->

You should have `PasswordHasher` and migrations 007 to 010 from [[backend/frameworks/drogon/04-who-can-do-what/028-authentication-1|028 — Authentication 1]].

After this lesson you will be able to:

1. Make an access token, and refuse one that was changed, is old or came from somebody else.
2. Make refresh tokens that work once, and are stored only as hashes.
3. Notice when a refresh token was stolen.
4. Write sign-up, login, refresh and logout as one service.

## What the two tokens do
<!-- bite: b9cc23ff-4dff-441d-acfb-967b19c939fa -->

A token that says "I'm user 42" is useless if anyone can write one. So how does the server know that it wrote this one itself?

It **signs** it. The server mixes the text with a secret and adds the result at the end. To check a token, it does the same sum again and compares. If somebody changed one letter, the results are different. No database is needed.

The price is that you can't take a signed token back. So it lives for $15$ minutes, and a second token does the long work. The refresh token means nothing by itself. It's only a long random secret, and our database remembers it.

## Think of it like this
<!-- bite: d0cbdcb7-3a87-41e2-8a8b-8073bf49bdd0 -->

Mama's wristband has "Ada, customer, until 3 o'clock" on it, and her stamp. Anybody can read it. If you scratch out "customer" and write "staff", the stamp is broken, and everyone can see it.

The card is different. It says nothing. It has a number, and Mama has a list of the numbers she gave out. You swap it for a new wristband and a new card, and she crosses the old number off. If that crossed-off number ever comes back, two people had the same card. One of them is a thief.

**Where the picture stops working:** a stamp can be copied by a good artist. A signature made with a long random secret can't, unless the secret gets out.

## Terms used in this lesson
<!-- bite: 9761eb88-3580-45f9-a925-90d0d122ac30 -->

1. **JWT**: This stands for JSON Web Token. It's a common way to write a signed token.
2. **Claim**: This is one fact inside a token, such as who it's about or when it ends.
3. **HS256**: This is the way we sign. It mixes the text and one secret with SHA-256.
4. **Rotation**: This is getting a new refresh token every time you use one.
5. **Reuse detection**: This is noticing that a used refresh token came back.
6. **Revoke**: This is cancelling a token before its time is over.

## Step 1: the library and the secret
<!-- bite: 69f8cc83-ebad-4b10-aa46-9af462128daa -->

Don't write the signing yourself. jwt-cpp does it, and it can use the same JSON library as Drogon. In `CMakeLists.txt`:

```cmake
include(FetchContent)
FetchContent_Declare(jwt-cpp
    GIT_REPOSITORY https://github.com/Thalhammer/jwt-cpp.git
    GIT_TAG v0.7.1)
FetchContent_MakeAvailable(jwt-cpp)
target_link_libraries(mama-put-api PRIVATE jwt-cpp::jwt-cpp)
```

Then make a secret, and put it in `.env`:

```bash
echo "JWT_SECRET=$(openssl rand -hex 32)" >> .env
```

That's $32$ random bytes, written as $64$ characters. Anyone who has it can make a token for any user, even an admin. So treat it like the database password: never in Git, and a different one on each server. In `.env.example`, write only the name.

## Step 1: sign a token
<!-- bite: 303ede89-f81a-467a-9108-4a7eac661d73 -->

`src/auth/AccessTokens.h` has `struct CurrentUser { int64_t id; std::string role; };` and a class that keeps the secret. In the `.cpp`:

```cpp
#include <jwt-cpp/traits/open-source-parsers-jsoncpp/defaults.h>

AccessTokens::AccessTokens(std::string secret) : secret_(std::move(secret))
{
    if (secret_.size() < 32) throw std::runtime_error("JWT_SECRET is too short");
}

std::string AccessTokens::sign(const CurrentUser &user) const
{
    const auto now = std::chrono::system_clock::now();
    return jwt::create()
        .set_issuer("mama-put-api")
        .set_audience("mama-put-app")
        .set_subject(std::to_string(user.id))
        .set_payload_claim("role", jwt::claim(user.role))
        .set_issued_at(now)
        .set_expires_at(now + std::chrono::minutes(15))
        .sign(jwt::algorithm::hs256{secret_});
}
```

The check in the constructor runs when the program starts. A missing secret should stop you today, not on the first login.

## Step 1: what's inside
<!-- bite: 43ab6db4-3fc4-4243-a9ad-5c0179d8dc91 -->

A JWT is three pieces with dots between them:

![A token has three pieces: a header with the algorithm, a payload with the claims, and a signature made from the first two and the secret](../../../images/drogon5-jwt.svg)

The payload of Ada's token, once decoded:

```json
{"iss":"mama-put-api","aud":"mama-put-app","sub":"42","role":"customer",
 "iat":1798811400,"exp":1798812300}
```

`iss` is who made it, `aud` is who it's for, and `sub` is who it's about. `iat` and `exp` are when it was made and when it ends, in seconds since 1970. Take one from the other and you get $900$ seconds, which is $15$ minutes.

You need no secret to **read** this. A JWT is signed, not hidden. An ID and a role are fine, a phone number isn't.

## Step 1: check a token
<!-- bite: 5e641ff4-5712-4423-824b-be22cc91e6ec -->

```cpp
CurrentUser AccessTokens::verify(const std::string &token) const
{
    const auto decoded = jwt::decode(token);
    jwt::verify()
        .allow_algorithm(jwt::algorithm::hs256{secret_})
        .with_issuer("mama-put-api")
        .with_audience("mama-put-app")
        .verify(decoded);
    if (!decoded.has_expires_at()) throw std::runtime_error("the token never expires");
    return {std::stoll(decoded.get_subject()),
            decoded.get_payload_claim("role").as_string()};
}
```

Anything wrong is thrown as an exception, so if this function returns, the token is good. The next lesson turns those exceptions into a 401.

`jwt::decode` only takes the text apart. It checks **nothing**. Never use a value from `decoded` before `verify` has run.

## Step 1: what each check stops
<!-- bite: f25ebc6c-14d4-4e49-ac8f-b9bc139a0a3d -->

1. **`allow_algorithm`** accepts only HS256. The token itself says which algorithm it uses, and an attacker writes that part. There were libraries that believed a token saying `"alg":"none"`, and skipped the signature.
2. **The signature** stops a changed role or ID.
3. **`with_issuer` and `with_audience`** stop a real token that was made for something else, once there are more services.
4. **The expiry** is checked by `verify`, but only if the token has one. That's why we ask `has_expires_at()` too.

There's a check that's missing: is this user still staff? The token says what was true when it was signed. For up to $15$ minutes, it can be out of date. That's the price of not asking the database.

## Step 2: make a refresh token
<!-- bite: 0aab0ef5-f618-4373-947c-7aee9777e4e5 -->

This one doesn't need to say anything. It only has to be impossible to guess. In `src/auth/RefreshTokens.cpp`:

```cpp
std::string newRefreshToken()
{
    return drogon::utils::secureRandomString(43);
}

std::string hashOf(const std::string &token)
{
    return drogon::utils::getSha256(token);
}
```

SHA-256? We just said it's too fast. For **passwords** it is, because people choose passwords that are on a list. Nobody has a list of $43$ random characters. So a fast hash is safe here, and it has an advantage: the same token always gives the same hash, so we can find its row with an index.

The class `RefreshTokens` stores one with `add(userId, hash)`, good for $30$ days, and looks for one with `find(hash)`:

```sql
SELECT id, user_id, revoked_at IS NULL AND expires_at > now() AS live
FROM refresh_tokens WHERE token_hash = $1
```

## Step 2: swap the old one for a new one
<!-- bite: 89ba014c-47e9-4c1f-91f4-60bdde7d2c1b -->

Using a token means two things: mark the old one used, and add the new one. If two requests bring the same token at the same moment, only one may win. You've met this before. It's the last plate, so it gets a guarded `UPDATE`, with the insert in the same statement:

```cpp
drogon::Task<bool> RefreshTokens::rotate(int64_t oldId, std::string newHash)
{
    const auto rows = co_await shared::db()->execSqlCoro(
        "WITH used AS (UPDATE refresh_tokens SET used_at = now() "
        "  WHERE id = $1 AND used_at IS NULL AND revoked_at IS NULL RETURNING user_id) "
        "INSERT INTO refresh_tokens (user_id, token_hash, expires_at) "
        "SELECT user_id, $2, now() + interval '30 days' FROM used RETURNING id",
        oldId, newHash);
    co_return !rows.empty();
}
```

`used` holds the row that was just marked. If the token was already used, `used` is empty, so nothing is inserted, and we get `false`.

`revokeAll(userId)` sets `revoked_at = now()` on every token of that user which has none. `revoke(hash)` does it for one.

## Step 3: users, and signing up
<!-- bite: 517bad24-06f9-4f21-9c4d-19820a378826 -->

`src/auth/UsersStore.cpp` finds users with `findByEmail` (using `WHERE lower(email) = lower($1)`) and `findById`. `add` does the interesting part:

```cpp
drogon::Task<std::optional<User>> UsersStore::add(NewUser input, std::string hash)
{
    const auto rows = co_await shared::db()->execSqlCoro(
        "INSERT INTO users (email, name, password_hash) VALUES ($1, $2, $3) "
        "ON CONFLICT DO NOTHING RETURNING " + kColumns, input.email, input.name, hash);
    if (rows.empty()) co_return std::nullopt;  // that email has an account
    co_return userFrom(rows[0]);
}
```

We don't ask "is this email free?" first, because someone else could take it between the question and the insert. The unique index decides, and `ON CONFLICT DO NOTHING` gives us no row instead of an error.

```cpp
drogon::Task<Tokens> AuthService::signUp(NewUser input)
{
    const auto user = co_await users_.add(input, co_await hasher_.hash(input.password));
    if (!user) throw shared::conflict("email-taken", "That email already has an account.");
    co_return co_await start({user->id, user->role});
}
```

## Step 3: logging in
<!-- bite: 9f5e84e2-9fa0-4d42-82d4-88d5ca0b82c2 -->

`start` gives out the pair, and `logIn` decides who gets one:

```cpp
drogon::Task<Tokens> AuthService::start(CurrentUser user)
{
    const std::string refresh = newRefreshToken();
    co_await refreshTokens_.add(user.id, hashOf(refresh));
    co_return Tokens{accessTokens_.sign(user), refresh};
}

drogon::Task<Tokens> AuthService::logIn(std::string email, std::string password)
{
    const auto user = co_await users_.findByEmail(email);
    const bool matches =
        co_await hasher_.verify(user ? user->passwordHash : dummyHash_, password);
    if (!user || !matches)
        throw unauthenticated("wrong-email-or-password", "The email or password is wrong.");
    co_return co_await start({user->id, user->role});
}
```

1. **One message for both mistakes.** "No such email" would tell a stranger who your customers are.
2. **The same time for both.** With no user, we could answer in $2$ ms. A wrong password takes $90$ ms. A stranger with a stopwatch would see the difference, so we check a `dummyHash_` anyway. The constructor makes it once, with `hashPassword("nobody")`.

`unauthenticated(code, message)` is a new helper in `Errors.h`, beside `conflict`.

## Step 3: refresh and log out
<!-- bite: 4cea50ec-8513-4a58-b866-e144efb9699f -->

```cpp
drogon::Task<Tokens> AuthService::refresh(std::string token)
{
    const auto old = co_await refreshTokens_.find(hashOf(token));
    if (!old || !old->live)
        throw unauthenticated("invalid-refresh-token", "Please log in again.");
    const std::string next = newRefreshToken();
    if (!co_await refreshTokens_.rotate(old->id, hashOf(next)))
    {
        co_await refreshTokens_.revokeAll(old->userId);
        throw unauthenticated("refresh-token-reused", "Please log in again.");
    }
    const auto user = co_await users_.findById(old->userId);
    if (!user) throw unauthenticated("invalid-refresh-token", "Please log in again.");
    co_return Tokens{accessTokens_.sign({user->id, user->role}), next};
}
```

If a **used** token comes back, two people have it. We can't tell which one is Ada, so we revoke everything she has. She logs in with her password. The thief doesn't know it.

It also reads the user again. So a new role arrives with the next refresh.

`logOut(token)` calls `revoke`, which ends this phone's login and leaves her others alone.

## Worked example 1: how long is a stolen token good for?
<!-- bite: 2e002387-e335-4412-9093-165034d98f1d -->

**What we know.** Ada's access token was made at $14{:}50$ and lasts $15$ minutes. A thief copies it at $14{:}58$.

**Unknown.** The minutes the thief can use it $= ?$

$$
\begin{aligned}
\text{ends} &= 14{:}50 + 15 \text{ min} = 15{:}05 \\
\text{left} &= 15{:}05 - 14{:}58 = \mathbf{7} \text{ minutes}
\end{aligned}
$$

![A token made at 14:50 ends at 15:05, so a thief who copies it at 14:58 has 7 minutes](../../../images/drogon5-stolen-access.svg)

**In words.** If it lasted $30$ days, the thief would have almost all of them. Changing her password wouldn't help either, because nobody looks anything up.

## Worked example 2: can you guess a refresh token?
<!-- bite: 2a491ddb-9329-458a-be45-001320b9882a -->

**What we know.** `secureRandomString` picks each character from $64$, and $64 = 2^6$. We ask for $43$ characters.

**Unknown.** The number of possible tokens $= ?$

$$
\begin{aligned}
\text{tokens} &= 64^{43} \\
&= (2^6)^{43} \\
&= 2^{6 \times 43} = \mathbf{2^{258}}
\end{aligned}
$$

![Each of 43 characters gives 6 bits, 258 bits in all](../../../images/drogon5-bits.svg)

**In words.** That's a $46$ with $76$ more digits after it. A password of ten small letters has $26^{10}$, about $141$ million million, and people don't even choose those at random.

## Worked example 3: the thief and the card
<!-- bite: 60c82550-e94e-4760-922e-d2274b85b611 -->

**What we know.** Ada's phone has refresh token R1, and a thief has a copy.

**Unknown.** Who is still logged in at the end $= ?$

| Step | Ada refreshes first | The thief refreshes first |
|---|---|---|
| 1 | Ada sends R1, gets R2 | the thief sends R1, gets R2 |
| 2 | the thief sends R1: **used** | Ada's phone sends R1: **used** |
| 3 | all her tokens are revoked | all her tokens are revoked |
| 4 | R2 is dead, Ada logs in again | the thief's R2 is dead, Ada logs in again |

![Whoever sends the used token second sets off the alarm, every token is revoked, and only Ada can log in again](../../../images/drogon5-reuse.svg)

**In words.** Both ways end the same: only the person with the password gets back in. Sometimes there's no thief. The network drops, the phone never gets R2, and tries R1 again. Then Ada has to log in once more, and that's the price of being careful.

## Common mistakes
<!-- bite: ed00008a-d356-480d-a63d-905124f524ab -->

1. **Trusting `decode`.** It reads a token that anybody could have written. Only `verify` checks it.
2. **Storing refresh tokens as they are.** Then a stolen backup is a pile of open accounts.
3. **Putting private things in a JWT.** Everyone who holds it can read it.
4. **Marking the old token and adding the new one in two steps.** If the program stops in between, Ada has no token at all. And if a reuse is found at that moment, the new token can escape the `revokeAll`.
5. **Two refreshes from one phone.** If the app opens three screens and each one refreshes, the second looks like a thief. The app must refresh once, and let the others wait.

## Check your understanding
<!-- bite: 4ce9f7fd-9175-4028-80da-caca20dffbca -->

Try each one before you open the answer.

1. <!-- q: mcq id="262b6751" -->
   Someone changes `"role":"reader"` to `"role":"editor"` in their own JWT and sends it. What happens?

   - [ ] They're an editor until it expires
   - [x] The check fails, because the signature no longer fits the text
   - [ ] The server asks the database which one is right
   - [ ] Nothing, because a JWT can't be read or changed

   <details><summary>Answer</summary>

   The signature was made from the old text and a secret they don't have. Reading and changing the text is easy. Signing it again isn't.

   </details>

2. <!-- q: mcq id="09b866a4" -->
   Which of these is safe to put in a JWT?

   - [ ] A home address
   - [ ] A password hash
   - [x] A user's ID
   - [ ] A card number

   <details><summary>Answer</summary>

   Anyone holding the token can read all of it. An ID tells them almost nothing.

   </details>

3. <!-- q: mcq id="d8614985" -->
   Why may a random refresh token be stored with a fast hash, when a password may not?

   - [ ] Refresh tokens are less important
   - [x] Nobody can guess a long random text, however fast the guesses are
   - [ ] Refresh tokens already have a salt
   - [ ] They expire before anyone can try

   <details><summary>Answer</summary>

   A slow hash protects something that's guessable. A password is. $43$ random characters aren't.

   </details>

4. <!-- q: gap id="316fc56d" answers="rotation" -->
   Giving out a new refresh token each time the old one is used is called ___.

   <details><summary>Answer</summary>

   Rotation. It makes reuse visible: an old token that comes back means two people had it.

   </details>

5. <!-- q: open id="9d35ca22" -->
   A hospital's app answers "unknown user" in $3$ ms and "wrong password" in $110$ ms. The developer changes both messages to "login failed". Is the problem solved?

   <details><summary>Answer</summary>

   No. A stranger can still measure the time: a slow answer means the person has an account at this hospital. When there's no user, check the password against a dummy hash, so both answers take about as long.

   </details>

## Check your understanding: worked problems
<!-- bite: 1aeef089-920d-4ddb-a273-f13dd8fe4851 -->

1. <!-- q: exact id="3dcba815" answer="1200" -->
   A token has `"iat":1800000000` and `"exp":1800001200`. For how many seconds is it good?

   <details><summary>Answer</summary>

   $1800001200 - 1800000000 = \mathbf{1200}$ seconds, which is $20$ minutes.

   </details>

2. <!-- q: exact id="579bfbd4" answer="18" -->
   An access token is made at $09{:}40$ and lasts $30$ minutes. It's stolen at $09{:}52$. For how many minutes can the thief use it?

   <details><summary>Answer</summary>

   It ends at $10{:}10$, and from $09{:}52$ to $10{:}10$ is $\mathbf{18}$ minutes.

   </details>

3. <!-- q: exact id="87e4d217" answer="128" -->
   A code has $32$ characters, each picked at random from $16$. Since $16 = 2^4$, there are $2^n$ possible codes. What is $n$?

   <details><summary>Answer</summary>

   $16^{32} = (2^4)^{32} = 2^{4 \times 32}$, so $n = \mathbf{128}$.

   </details>

4. <!-- q: exact id="0d6bc4bb" answer="24" -->
   A music app's access token lasts $20$ minutes. The app gets a new one each time it runs out. How many tokens does it use in $8$ hours of playing?

   <details><summary>Answer</summary>

   $8 \times 60 = 480$ minutes, and $480 \div 20 = \mathbf{24}$.

   </details>

## Practice
<!-- bite: ab4ecccf-d082-4320-a0d7-9baabad02efc -->

1. **Finish the stores.** Write `add`, `find`, `revoke`, `revokeAll`, `findByEmail`, `findById` and `logOut`. Take the token and password parameters by value, because these are coroutines.
2. **Test the tokens.** In a test, sign a token for user $7$ and verify it. Then change one letter in the middle, use another secret, and set the expiry to a minute ago. All three must throw.
3. **Read one without the secret.** Run `echo "$TOKEN" | cut -d. -f2 | tr '_-' '/+' | base64 -d`. A complaint about the end of the text is fine.

**Done when** the good token passes, the three bad ones throw, and you've read the role with no secret.

Your new files, all in `src/auth/`: `AccessTokens`, `RefreshTokens`, `UsersStore` and `AuthService`, each a `.h` and a `.cpp`. `CMakeLists.txt` gets jwt-cpp, and `.env` gets `JWT_SECRET`. No route uses them yet, so the API still has $32$ operations.

## Before moving on
<!-- bite: dc1f0f26-6c51-48fd-924d-cbfccae0babe -->

The service can sign Ada up, log her in, and catch a thief. But nobody can reach it, because it has no routes. And an order still doesn't know who placed it. How does a handler find out who's calling?

**Next:** [[backend/frameworks/drogon/04-who-can-do-what/030-authentication-3|030 — Authentication 3: The Current User and the Routes]].

## Related
<!-- bite: ed524e59-daa9-4dab-90d4-d0f93f348445 -->

- [[backend/07-auth/03-authentication-3/index|Authentication 3]] in the core — signed tokens in any framework
- [[backend/frameworks/express/04-who-can-do-what/026-authentication-2|The same step in Express]]
- [[backend/frameworks/drogon/02-the-core-backend/015-data-with-postgres-3|015 — Data with PostgreSQL 3]] — the guarded `UPDATE` that makes a token work once

## About this lesson
<!-- bite: 5e6aeef1-ef9e-447d-8f96-acc6220d496e -->

- **Not run yet:** written on 2026-12-22. `secureRandomString` (64 characters to pick from) and `getSha256` were read in the Drogon 1.9.14 source. In jwt-cpp 0.7.1, only the header for JsonCpp was read. The calls that sign and check, the CMake target and the rule that a token without an expiry passes `verify` are from memory, so check them at the first build. Also to check: two refreshes with one token at the same moment give one pair and one 401. The numbers are asserted in `scripts/diagrams/drogon_batch5.py`.
- **Level:** Intermediate. Lesson 029 of [[backend/frameworks/drogon/index|Drogon]], part 2 of 3 on authentication. Covers signed access tokens with jwt-cpp, refresh tokens with rotation and reuse detection, and the auth service.
