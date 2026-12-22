---
id: 9029e885-622c-471f-ad45-6cf73a992cd6
---

# Authentication 1: Passwords, Sessions and Tokens

**Authentication is finding out who is making a request.**

## Before you start
<!-- bite: acf80e41-e2cb-4b46-89cf-9b3d9b487eea -->

You should have migrations 001 to 006 and `migrate.sh` from [[backend/frameworks/drogon/03-designing-the-api-properly/023-indexes-and-query-plans-2|023 — Indexes and Query Plans 2]], and the documented API from [[backend/frameworks/drogon/03-designing-the-api-properly/027-api-docs-2|027 — API Docs with OpenAPI 2]].

After this lesson you will be able to:

1. Store passwords so that a stolen database gives nobody's password away.
2. Hash a password in Drogon without making other customers wait.
3. Choose between sessions and tokens for a given app.
4. Create the tables for users, refresh tokens and order owners.

## What authentication is
<!-- bite: cc744b7d-143f-4db4-a8c8-1e9559a04808 -->

Everybody in Mama's kitchen sends the same key, `demo-staff-key`. If Tunde leaves, you must change it for everyone. If the jollof is deleted, the log can't say who did it. And customers have no accounts at all, so nobody knows whose order number 7 is.

You already know the better way, because every app does it. You type your email and password once, and after that the app knows it's you.

There are two problems inside that. First, we have to check a password **without keeping it**. Then every later request has to prove who it's from, without sending the password again.

This lesson solves the first, and makes the choices and the tables for the second. Logging in comes in the next two lessons. *What* each person may do is another question, called authorization, and it comes after that.

## Think of it like this
<!-- bite: 6b502944-21bd-4ec7-a9dd-31d269e63424 -->

The first time you come to Mama Put as a regular, Mama writes you in her book. The next time, she checks the book and knows you.

She won't check the book for every plate, abeg. So she gives you a **wristband** that's good for a short time. You show it, and you get your food. When it runs out, you hand in a **card** she gave you, and get a fresh wristband and a new card. Each card works once.

The wristband is an access token. The card is a refresh token.

**Where the picture stops working:** Mama would notice a stranger wearing your wristband. A server can't. Whoever holds the token *is* you, as far as it knows. That's why the wristband must run out quickly.

## Terms used in this lesson
<!-- bite: 8141c474-c519-422d-9e63-a4daf196bb6e -->

1. **Authentication**: This is finding out who you are. People shorten it to authn.
2. **Authorization**: This is deciding what you may do, once we know who you are. People shorten it to authz.
3. **Password hash**: This is a scrambled form of a password. You can check a password against it, but you can't turn it back.
4. **Salt**: This is random text mixed into each hash, so two equal passwords get different hashes.
5. **argon2id**: This is a hash made for passwords. It's slow and uses a lot of memory, on purpose.
6. **Session**: This is a record the **server** keeps that says "this browser belongs to Ada".
7. **Token**: This is a piece of text the **client** keeps and sends with each request.

## Step 1: never store the password
<!-- bite: 3fdb7d84-2b2f-4080-9ee2-dc2848d1370b -->

One day somebody may copy your database. A lost backup is enough. When that happens, nobody's password should be in it, because people use the same one everywhere. Ada's Mama Put password may also open her email.

So we store a hash. But which one? SHA-256 is a good hash for files, because it's fast. For passwords, fast is bad. The thief takes a list of common passwords, hashes each one, and compares. The faster your hash, the faster they get through the list.

**argon2id** makes each guess cost real time and $64$ MB of memory. You pay that once per login. The thief pays it for every guess.

The salt stops another trick. Without it, two customers with the same password would have the same hash, and one guess would open both accounts.

## Step 1: hash with libsodium
<!-- bite: 406f11d0-6176-4b61-b9e5-cc1c3ef79504 -->

libsodium is a well-known C library that has argon2id. Install `libsodium-dev` (Debian, Ubuntu) or `libsodium-devel` (Fedora), and add it to `CMakeLists.txt`:

```cmake
find_package(PkgConfig REQUIRED)
pkg_check_modules(SODIUM REQUIRED IMPORTED_TARGET libsodium)
target_link_libraries(mama-put-api PRIVATE PkgConfig::SODIUM)
```

Then two functions in `src/auth/PasswordHasher.cpp`, with `#include <sodium.h>`:

```cpp
std::string hashPassword(const std::string &password)
{
    std::array<char, crypto_pwhash_STRBYTES> out;
    if (crypto_pwhash_str(out.data(), password.data(), password.size(),
                          crypto_pwhash_OPSLIMIT_INTERACTIVE,
                          crypto_pwhash_MEMLIMIT_INTERACTIVE) != 0)
        throw std::runtime_error("not enough memory to hash a password");
    return out.data();
}

bool passwordMatches(const std::string &hash, const std::string &password)
{
    return crypto_pwhash_str_verify(hash.c_str(), password.data(), password.size()) == 0;
}
```

libsodium must be started once. Put `if (sodium_init() < 0) return 1;` at the top of `main`.

## Step 1: read a hash
<!-- bite: 75f8c6ee-0903-49a4-b80b-6d11cc74aad5 -->

Here's `jollof-is-life`, hashed twice:

```text
$argon2id$v=19$m=65536,t=2,p=1$KaZnPeDBs7mY3f/hmqGnTQ$ARFSdTnnZhqyoly7/TaCOJQ8emkr/XRYIGmoYBcIHHs
$argon2id$v=19$m=65536,t=2,p=1$CDfk7jPrRcDFUclC8oRR/g$bIbOHMDDHi5DPoSnauJdzbZgunlw3wY6krWOF0joiyY
```

The `$` signs divide it into parts:

1. **`argon2id`** and **`v=19`** say which hash it is.
2. **`m=65536,t=2,p=1`** is the cost: $65536$ KB of memory ($64$ MB), $2$ passes, $1$ lane.
3. **`KaZn...`** is the salt. It's different each time, so the two lines are different.
4. **`ARFS...`** is the hash itself.

The salt isn't a secret. `passwordMatches` reads it, and the cost, out of the text. So you can raise the cost one day, and the old hashes will still work.

## Seeing a password stored
<!-- bite: 5507dceb-c584-4f64-b27b-160266032279 -->

![At sign-up the password and a random salt go into argon2id and only the hash is stored, and at login the typed password is hashed with the same salt and compared](../../../images/drogon5-password.svg)

The password itself is never written down, on either side.

## Step 2: don't hash on a request thread
<!-- bite: 9def2f32-1ff8-4b5d-a447-360c3ea96132 -->

There's a trap here that's special to Drogon. A Drogon thread serves many customers at once, because it never stands still. While Postgres works on Ada's query, the thread serves Bayo.

Hashing isn't like that. Nobody else is doing the work. The thread itself is busy for about $90$ ms, and everyone on that thread waits, even people who only want the menu. A few logins together, and the whole API feels slow.

![On a request thread one login makes the menu requests behind it wait 90 ms, and with separate hashing threads they are answered at once](../../../images/drogon5-hash-threads.svg)

So we give hashing its own four threads. The coroutine goes to sleep, one of the four does the work, and the coroutine wakes up again on the thread it came from.

## Step 2: the hasher
<!-- bite: 01ec8372-fb9e-4d97-855b-64e3d16d1ca1 -->

Drogon has a function for this. `queueInLoopCoro` takes the loop that does the work, the work itself, and the loop to come back to:

```cpp
class PasswordHasher
{
public:
    PasswordHasher() { workers_.start(); }

    drogon::Task<std::string> hash(std::string password)  // a copy: the caller's text may go
    {
        std::string result;
        co_await drogon::queueInLoopCoro(
            nextWorker(), [&] { result = hashPassword(password); },
            trantor::EventLoop::getEventLoopOfCurrentThread());
        co_return result;
    }
    drogon::Task<bool> verify(std::string hash, std::string password);

private:
    trantor::EventLoop *nextWorker() { return workers_.getLoop(next_++ % 4); }

    trantor::EventLoopThreadPool workers_{4, "hashing"};
    std::atomic<size_t> next_{0};
};
```

`verify` is the same, with a `bool` and `passwordMatches`. Don't leave out the last argument, or the rest of your handler runs on a hashing thread.

## Worked example 1: what a guess costs
<!-- bite: 1e849ef4-3fcb-49d2-b433-049d6ba76c7a -->

**What we know.** A thief has the hash of one account and a list of $1{,}000{,}000$ common passwords. One argon2id guess takes $90$ ms on one processor core. One SHA-256 guess takes about $1$ microsecond.

**Unknown.** The time to try the whole list $= ?$

$$
\begin{aligned}
\text{time} &= \text{guesses} \times \text{time for one} \\
\text{argon2id} &= 1{,}000{,}000 \times 0.09 = 90{,}000 \text{ s} = \mathbf{25} \text{ hours} \\
\text{SHA-256} &= 1{,}000{,}000 \times 0.000001 = \mathbf{1} \text{ s}
\end{aligned}
$$

![Trying a million passwords on one account takes 1 second with SHA-256 and 25 hours with argon2id](../../../images/drogon5-guess-cost.svg)

**In words.** And because of the salt, those $25$ hours open one account at most. For the next account the thief starts again.

## Worked example 2: a rush of logins
<!-- bite: d626178e-84d4-40f4-8381-96b71adfdb3a -->

**What we know.** $40$ people log in at the same moment. There are $4$ hashing threads, each on its own core, and one check takes $90$ ms.

**Unknown.** The time until the last person is checked $= ?$

$$
\begin{aligned}
\text{rounds} &= \frac{\text{logins}}{\text{threads}} = \frac{40}{4} = 10 \\
\text{last one} &= 10 \times 90 = \mathbf{900} \text{ ms}
\end{aligned}
$$

![40 logins on 4 threads take 10 rounds of 90 ms, so the last finishes at 900 ms](../../../images/drogon5-rush.svg)

**In words.** The last person waits almost a second, which is fine for a login. Someone reading the menu doesn't wait at all.

## Worked example 3: the memory
<!-- bite: 1e2324b9-aeea-4a3a-a1eb-387b14bfa68d -->

**What we know.** One check uses $64$ MB. The same $40$ people log in together.

**Unknown.** The memory used, with $4$ threads and with a thread for each login $= ?$

$$
\begin{aligned}
\text{4 threads} &= 4 \times 64 = \mathbf{256} \text{ MB} \\
\text{40 threads} &= 40 \times 64 = \mathbf{2560} \text{ MB}
\end{aligned}
$$

![With 4 hashing threads the rush uses 256 MB, and with a thread for each login it uses 2560 MB](../../../images/drogon5-memory.svg)

**In words.** So the $4$ is also a limit. On a small server with $1$ GB, forty at once would stop the program, and anybody could cause that just by sending logins.

## Step 3: a session or a token?
<!-- bite: 3339f3a4-1229-4b28-af50-e40af0e60454 -->

Ada has logged in. How does her next request prove it's her?

| | Session | Token |
|---|---|---|
| Who keeps the record | the server | the client |
| What the client sends | a random ID, usually in a cookie | the token, in a header |
| How it's checked | look it up every time | check a signature, no lookup |
| Ending it early | easy: delete the record | hard: it's good until it expires |
| Fits best | websites | phone apps, and several services |

If you're building only a website, take sessions. They're simpler, and Drogon has them built in (`enableSession`).

Mama Put has a phone app, and later we'll split it into more than one service. So we'll use **tokens**, and repair their weak point.

The **access token** goes with every request, but it lasts only $15$ minutes. The **refresh token** gets you a new one. We keep a record of refresh tokens, so those we *can* cancel. The short one is quick to check, and the long one can be stopped.

## Step 4: the users table
<!-- bite: ffc7b1a4-cdda-4c74-ad19-6645d9ef076d -->

`db/migrations/007_create_users.sql`:

```sql
CREATE TABLE users (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email text NOT NULL,
    name text NOT NULL CHECK (length(name) BETWEEN 1 AND 80),
    password_hash text NOT NULL,
    role text NOT NULL DEFAULT 'customer' CHECK (role IN ('customer', 'staff', 'admin')),
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX users_email_idx ON users (lower(email));
```

1. **`lower(email)`** in the index means `Ada@example.com` and `ada@example.com` can't be two accounts.
2. **`role`** starts as `customer`. Nobody becomes staff by signing up.
3. **`password_hash`** has a name that says what it is, so nobody puts a password there by mistake.

## Step 4: refresh tokens, and an owner for each order
<!-- bite: 4972db4c-185a-4ba2-87d3-0e35817cd4f2 -->

`008_create_refresh_tokens.sql`:

```sql
CREATE TABLE refresh_tokens (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id bigint NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    token_hash text NOT NULL UNIQUE,  -- the token itself is never stored
    expires_at timestamptz NOT NULL,
    used_at timestamptz,
    revoked_at timestamptz
);
CREATE INDEX refresh_tokens_user_idx ON refresh_tokens (user_id);
```

`009_orders_belong_to_customers.sql`:

```sql
ALTER TABLE orders ADD COLUMN customer_id bigint REFERENCES users (id);
```

`010_orders_customer_index.sql`, built without stopping orders:

```sql
-- migrate: no-transaction
CREATE INDEX CONCURRENTLY orders_customer_idx ON orders (customer_id);
```

The old orders have no owner, so `customer_id` may be empty.

**Done when** `bash db/migrate.sh` prints four `applied` lines, and a second run applies nothing.

## Common mistakes
<!-- bite: 1e9ea04c-22d0-4f39-a561-22b18304cea6 -->

1. **Using a fast hash for passwords.** MD5, SHA-1 and SHA-256 are all too fast, with a salt or without.
2. **Hashing on a request thread.** It works when you test alone, and slows everybody down on a busy evening.
3. **Encrypting passwords.** What's encrypted can be decrypted, and the thief who took the database may have taken the key too.
4. **Comparing two hashes with `==`.** Each one has its own salt, so they never match. Use `passwordMatches`.
5. **Writing the body of a login to the log.** Then the password is stored after all, in a file nobody protects.

## Check your understanding
<!-- bite: 5a519ddc-f52c-4995-8497-5fbbc2581fa1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b2e8f8f6" -->
   A library wants to store its members' passwords. Which is the right choice?

   - [ ] SHA-256, because it's fast
   - [ ] SHA-256 with a salt
   - [x] argon2id
   - [ ] Encryption, with the key on another server

   <details><summary>Answer</summary>

   Each guess must be expensive, and argon2id is made for that. A salt doesn't slow SHA-256 down. Encryption can be undone by whoever gets the key.

   </details>

2. <!-- q: mcq id="c18604fe" -->
   Two members choose the same password. Their argon2id hashes are different. Why?

   - [ ] The hash contains the time
   - [ ] argon2id makes small mistakes
   - [x] Each hash has its own random salt
   - [ ] The email is mixed in

   <details><summary>Answer</summary>

   The salt is random and stored inside the hash text, so checking still works for both.

   </details>

3. <!-- q: mcq id="0ce2d0ef" -->
   A Drogon handler does a heavy calculation of $200$ ms on its own thread. Who waits?

   - [ ] Only the customer who asked for it
   - [x] Every request on that thread
   - [ ] Only requests to the same route
   - [ ] Nobody, because Drogon uses coroutines

   <details><summary>Answer</summary>

   A coroutine lets go of the thread only when it waits for something else. A calculation doesn't wait. It uses the thread.

   </details>

4. <!-- q: gap id="d8a7992b" answers="salt" -->
   Random text that is mixed into each password hash is called a ___.

   <details><summary>Answer</summary>

   Salt. It stops one guess from opening every account with the same password.

   </details>

5. <!-- q: open id="c33d9fe5" -->
   A bank's website must be able to log a customer out **immediately** when they report a stolen laptop. Sessions or tokens? Say why.

   <details><summary>Answer</summary>

   Sessions. The server keeps the record, so deleting it ends the login at once. A signed token would stay good until it expires. It's also a website, and browsers send the session's cookie by themselves.

   </details>

## Check your understanding: worked problems
<!-- bite: a928cdc7-8931-4557-aaad-b47b2072dbb1 -->

1. <!-- q: exact id="56305bf4" answer="5" -->
   One password guess takes $60$ ms. A thief tries a list of $300{,}000$ passwords on one core. How many hours does it take?

   <details><summary>Answer</summary>

   $300{,}000 \times 0.06 = 18{,}000$ s, and $18{,}000 \div 3600 = \mathbf{5}$ hours.

   </details>

2. <!-- q: exact id="3a5f4f39" answer="600" -->
   A school's server has $2$ hashing threads, and one check takes $100$ ms. $12$ teachers log in together. After how many ms is the last one checked?

   <details><summary>Answer</summary>

   $12 \div 2 = 6$ rounds, and $6 \times 100 = \mathbf{600}$ ms.

   </details>

3. <!-- q: exact id="c9f0c2ed" answer="8" -->
   A server can spare $400$ MB for hashing, and one check uses $46$ MB. How many hashing threads can it have at most?

   <details><summary>Answer</summary>

   $400 \div 46 = 8.7$, and you can't have part of a thread: $\mathbf{8}$. They use $8 \times 46 = 368$ MB.

   </details>

4. <!-- q: exact id="8fd1eab1" answer="32" -->
   A hash begins `$argon2id$v=19$m=32768,t=3,p=1$`. The `m` is in KB, and $1$ MB is $1024$ KB. How many MB does one check use?

   <details><summary>Answer</summary>

   $32768 \div 1024 = \mathbf{32}$ MB.

   </details>

## Practice
<!-- bite: 58eab48d-3154-41e1-972b-8e8b89d996f7 -->

1. **Look at two hashes.** Write a small program that hashes one password twice, prints both, and checks each. Find the salt in each line.
2. **Time it.** Measure `hashPassword` with `std::chrono::steady_clock`, and `drogon::utils::getSha256` in a loop of $100{,}000$. Do worked example 1 again with your own numbers.
3. **Feel the trap.** Add a temporary route that calls `hashPassword` directly, and another that uses `co_await hasher.hash(...)`. Send twenty requests at once to each, and time `GET /v2/menu` while they run. Then delete both routes.

**Done when** both hashes pass, a wrong password fails, and you can say how long the menu took in each case.

## Your project so far
<!-- bite: 25306dc1-fb04-40e3-9df3-414ee9b1b27a -->

```text
mama-put-api/
├── CMakeLists.txt                               ← links libsodium
├── db/migrations/
│   ├── 007_create_users.sql                     ← NEW
│   ├── 008_create_refresh_tokens.sql            ← NEW
│   ├── 009_orders_belong_to_customers.sql       ← NEW
│   └── 010_orders_customer_index.sql            ← NEW
└── src/
    ├── main.cpp                                 ← sodium_init
    └── auth/
        └── PasswordHasher.h, .cpp               ← NEW: four hashing threads
```

Only the changed files are shown. The API still has $32$ operations.

## Before moving on
<!-- bite: 3c521ae9-136b-4c27-9d8f-c1b788c17a42 -->

You can check a password without keeping it, and there's a table waiting for users. But a wristband that Mama didn't make shouldn't work. How do you give someone a token that they can read, and can't change?

**Next:** [[backend/frameworks/drogon/04-who-can-do-what/029-authentication-2|029 — Authentication 2: Access and Refresh Tokens]].

## Related
<!-- bite: 27d2ce8f-a053-43f6-bcb9-3b54d7db49bc -->

- [[backend/07-auth/01-authentication-1/index|Authentication 1]] in the core — the idea in any framework
- [[backend/frameworks/express/04-who-can-do-what/025-authentication-1|The same step in Express]]
- [[backend/frameworks/drogon/02-the-core-backend/014-data-with-postgres-2|014 — Data with PostgreSQL 2]] — why a Drogon thread mustn't wait

## About this lesson
<!-- bite: cb027752-b46b-4277-ac4b-cb9c8bc42436 -->

- **Not run yet in Drogon:** written on 2026-12-22 from the Drogon 1.9.14 source (`queueInLoopCoro` in `utils/coroutine.h`). The hashes and the 90 ms are real: libsodium's `crypto_pwhash_str` with the same settings, on a laptop. Still to check: the hasher compiles against Trantor's `EventLoopThreadPool`, the menu stays quick during a rush, and migrations 007 to 010 apply. The numbers are asserted in `scripts/diagrams/drogon_batch5.py`.
- **Level:** Intermediate. Lesson 028 of [[backend/frameworks/drogon/index|Drogon]], part 1 of 3 on authentication. Covers argon2id with libsodium on its own threads, sessions against tokens, and the tables.
