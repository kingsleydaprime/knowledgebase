---
id: f5c94ba7-1700-4ec7-8c0e-b7a928ee6017
---

# Breaking It: Accounts 1, Signups, Guesses and Reset Links

**Accounts break in ways one careful tester never sees: two signups for one email at the same moment, a script guessing passwords, a dozen reset links requested in a row, a link clicked a day late; each needs a rule the database or the code enforces, and a test that does the strange thing on purpose.**

## What breaking it on purpose means
<!-- bite: 76bb83f8-1979-470d-9e53-0028e3f724d9 -->

The last six lessons tested Mama Put the way its developers think about it. Customers don't. They double-tap "Sign up" on a slow connection, forget their password five times in a row, request a reset link, don't see it, request four more, and click the first one tomorrow. Attackers do the same things deliberately, faster.

The lessons from here to the end of the section take one feature at a time and do the strange thing on purpose, measuring what happens, then fixing it. This one is accounts: **signups at the same moment**, **password guessing**, **many reset links**, and **expired** ones.

## Before you start
<!-- bite: 4b4fc81c-9f84-4cb1-b3a4-f511a7a68588 -->

You should have finished [[backend/15-testing-and-hardening/06-load-testing-3/index|Load Testing 3]], and know passwords and sessions from [[backend/07-auth/01-authentication-1/index|Authentication Flows]].

After this lesson you will be able to:

1. Show why "check, then insert" makes duplicate accounts, and let a unique index decide instead.
2. Limit password guessing with a lockout that doesn't reveal which emails exist.
3. Issue reset links that are rate-limited, single-use, short-lived, and stored only as hashes.
4. Test each of these with an injected clock and concurrent requests.

## Where we stopped
<!-- bite: ff156a05-170a-447a-ac2e-024809284a6d -->

`rules.ts` in Testing a Backend 2 had reset links in memory. Today `accounts.sql` gives customers and reset links real tables, and `accounts.ts` has signup (the first version and the fix), login with a lockout, and reset links, each taking the time as an argument.

## Think of it like this
<!-- bite: 67fb9090-7ef7-4a40-947e-784d9a8fd01c -->

Two of Ada's friends, trying to help, both fill in a loyalty card for her at the same moment at two different counters. Each counter checks the book, sees no card for Ada, and writes one. Now Ada has two cards, and her points are split.

Someone tries to use Bola's card by guessing her PIN, again and again. After five wrong tries, the card is frozen for a quarter of an hour, even if the sixth guess is right, and the counter says the same thing whether the card exists or not.

Dayo loses his PIN and asks for a new one five times. He gets three; the counter stops after that. Only the newest one works, it only works for half an hour, and only once.

**Where the picture stops working.** At a counter you can see two people writing at once. In a database the two "writes" are milliseconds apart, so the only reliable referee is the database itself.

## Terms used in this lesson
<!-- bite: e745dcca-2cd5-4273-b9a6-d43da98e4de4 -->

1. **Race condition**: This is a bug where the result depends on which of two simultaneous operations happens first.
2. **Check-then-act**: This is reading something and acting on what you read, which another request can change in between.
3. **Account lockout**: This is refusing logins for an account for a while after too many wrong passwords.
4. **Account enumeration**: This is finding out which emails have accounts, from different answers or timings.
5. **Reset token**: This is the secret in a reset link. Stored hashed, it can't be used by someone who reads the database.

## Step 1: tables
<!-- bite: 73037982-8499-4ed9-a404-15bf2113c185 -->

Create `accounts.sql`:

```sql
CREATE TABLE customers (
  id            bigserial PRIMARY KEY,
  email         text NOT NULL,
  password_hash text NOT NULL,
  failed_logins int NOT NULL DEFAULT 0,
  locked_until  timestamptz
);
-- One account per email, whatever its case: Ada@MamaPut.example and ada@mamaput.example are the same person.
CREATE UNIQUE INDEX customers_email ON customers (lower(email));

-- Reset links are stored as a hash of the token, so a leaked database can't be used to reset anyone.
CREATE TABLE reset_links (
  token_hash  text PRIMARY KEY,
  customer_id bigint NOT NULL REFERENCES customers,
  created_at  timestamptz NOT NULL,
  used_at     timestamptz
);
```

**Done when** `accounts.sql` exists.

## Step 2: the account code
<!-- bite: 44648ba9-7364-4e02-8524-06fdc6af8b23 -->

Create `accounts.ts`:

```ts
import { createHash, randomBytes, scryptSync, timingSafeEqual } from "node:crypto";
import type pg from "pg";

const hashPassword = (pw: string, salt = randomBytes(16)) =>
  `${salt.toString("hex")}:${scryptSync(pw, salt, 32).toString("hex")}`;
const checkPassword = (pw: string, stored: string) => {
  const [salt, hash] = stored.split(":");
  return timingSafeEqual(scryptSync(pw, Buffer.from(salt, "hex"), 32), Buffer.from(hash, "hex"));
};
const DUMMY = hashPassword("not-a-real-password");   // checked when the email is unknown, so timing gives nothing away
const sha = (s: string) => createHash("sha256").update(s).digest("hex");

// ---- Signing up

// The first version: check, then insert. Two requests for one email at the same moment both see "free".
// `gapMs` stands in for the time between the two queries on a busy server.
export async function signUpCheckThenInsert(db: pg.Pool, email: string, pw: string, gapMs = 50) {
  const { rows } = await db.query("SELECT 1 FROM customers WHERE lower(email) = lower($1)", [email]);
  if (rows.length) return "already registered";
  await new Promise((z) => setTimeout(z, gapMs));
  await db.query("INSERT INTO customers (email, password_hash) VALUES ($1, $2)", [email, hashPassword(pw)]);
  return "created";
}
// The fix: let the unique index decide, in one statement.
export async function signUp(db: pg.Pool, email: string, pw: string) {
  const r = await db.query(`INSERT INTO customers (email, password_hash) VALUES ($1, $2)
                            ON CONFLICT (lower(email)) DO NOTHING`, [email, hashPassword(pw)]);
  return r.rowCount === 1 ? "created" : "already registered";
}

// ---- Logging in

const MAX_FAILURES = 5, LOCK_MINUTES = 15;
const LOGIN_FAILED = "wrong email or password";          // the same words whatever was wrong

// After 5 wrong passwords in a row, the account is locked for 15 minutes, even to the right password.
// An unknown email gets the same answer and the same amount of hashing as a wrong password.
export async function logIn(db: pg.Pool, email: string, pw: string, now: Date) {
  const { rows: [c] } = await db.query("SELECT * FROM customers WHERE lower(email) = lower($1)", [email]);
  if (!c) { checkPassword(pw, DUMMY); return { ok: false, message: LOGIN_FAILED }; }
  if (c.locked_until && c.locked_until > now) return { ok: false, message: "too many attempts, try again later" };
  if (checkPassword(pw, c.password_hash)) {
    await db.query("UPDATE customers SET failed_logins = 0, locked_until = NULL WHERE id = $1", [c.id]);
    return { ok: true, message: "welcome" };
  }
  await db.query(`UPDATE customers SET failed_logins = failed_logins + 1,
                    locked_until = CASE WHEN failed_logins + 1 >= $2 THEN $3::timestamptz + interval '${LOCK_MINUTES} minutes' END
                  WHERE id = $1`, [c.id, MAX_FAILURES, now]);
  return { ok: false, message: LOGIN_FAILED };
}

// ---- Reset links

const LINK_MINUTES = 30, LINKS_PER_HOUR = 3;

// Issue a link: at most 3 an hour per account; a new link makes older unused ones stop working; only the
// token's hash is stored. Returns the token to email, or null (and the caller still says "if that email is
// registered, we've sent a link", whether or not it is).
export async function requestReset(db: pg.Pool, email: string, now: Date) {
  const { rows: [c] } = await db.query("SELECT id FROM customers WHERE lower(email) = lower($1)", [email]);
  if (!c) return null;
  const { rows: [{ n }] } = await db.query(
    "SELECT count(*)::int AS n FROM reset_links WHERE customer_id = $1 AND created_at > $2::timestamptz - interval '1 hour'", [c.id, now]);
  if (n >= LINKS_PER_HOUR) return null;
  await db.query("UPDATE reset_links SET used_at = $2 WHERE customer_id = $1 AND used_at IS NULL", [c.id, now]);
  const token = randomBytes(24).toString("base64url");
  await db.query("INSERT INTO reset_links VALUES ($1, $2, $3)", [sha(token), c.id, now]);
  return token;
}

// Use a link to set a new password: only if it exists, is unused and is under 30 minutes old. Marking it used
// and checking it happen in one UPDATE, so two clicks at once can't both succeed.
export async function resetPassword(db: pg.Pool, token: string, newPw: string, now: Date) {
  const { rows } = await db.query(`
    UPDATE reset_links SET used_at = $2
     WHERE token_hash = $1 AND used_at IS NULL AND created_at > $2::timestamptz - interval '${LINK_MINUTES} minutes'
    RETURNING customer_id`, [sha(token), now]);
  if (!rows.length) return "link expired or already used";
  await db.query("UPDATE customers SET password_hash = $2, failed_logins = 0, locked_until = NULL WHERE id = $1",
                 [rows[0].customer_id, hashPassword(newPw)]);
  return "password changed";
}
```

1. **`signUpCheckThenInsert`** reads, waits (as a busy server does between queries), then inserts.
2. **`signUp`** inserts with `ON CONFLICT (lower(email)) DO NOTHING`, so the unique index chooses the winner, and `rowCount` says who won.
3. **`logIn`** counts failures in the row, locks for 15 minutes after 5, and does a dummy hash for unknown emails so they take as long as wrong passwords.
4. **`requestReset`** and **`resetPassword`** hash tokens, cap links at 3 an hour, cancel older links, and mark a link used in the same `UPDATE` that checks it.

**Done when** `accounts.ts` exists.

## Step 3: ten signups at once
<!-- bite: c231061d-4b7f-40d8-8540-42e48d2c0920 -->

Drop the unique index, as the first version of Mama Put had none, and send 10 signups for `ada@mamaput.example` at the same moment with check-then-insert. Then restore the index and send 10 with `signUp`, half of them as `Ada@MamaPut.example`.

<details><summary>What you should see</summary>

Check-then-insert: several accounts, probably 10, because every request checked before any had inserted. With the index: exactly 1 account, one "created" and nine "already registered", whatever the letter case. A unique index is the only check that can't be raced; code-level checks are for friendly messages, not for correctness. If you also need the check in code, keep the index anyway.

</details>

![Ten signups at once: with check-then-insert all ten see no account and all ten insert; with a unique index the database lets exactly one insert succeed](../../images/bt-signup-race.svg)

**Done when** the fixed version made exactly one account.

## Step 4: guessing a password
<!-- bite: 7f1bcd72-82fe-42e7-b2f1-6b820dc1e8c5 -->

Sign Bola up, send 20 wrong passwords, then the right one, then the right one 16 minutes later. Then compare the answers for an unknown email and a wrong password.

<details><summary>What you should see</summary>

5 guesses checked, 15 refused with "too many attempts"; the right password refused while locked, accepted 16 minutes later. An unknown email and a wrong password both get "wrong email or password", after the same amount of hashing, so an attacker can't use the login form to find out who has an account. A per-account lockout also lets an attacker lock a customer out on purpose, so add a per-IP rate limit at the gateway ([[backend/12-microservices/08-api-gateways/index|API Gateways]]) and consider a captcha after a few failures instead of a hard lock.

</details>

**Done when** only 5 guesses were checked.

## Step 5: reset links
<!-- bite: 15d9b184-faeb-429a-a7f0-3add264ddecd -->

With a fixed clock, request 5 reset links for Dayo in the same minute. Use the first; use the third after 31 minutes; request a fresh one an hour later, use it, and use it again. Look at what's stored.

<details><summary>What you should see</summary>

3 links issued from 5 requests. The first no longer works (a newer link was issued), the third has expired after 30 minutes, the fresh one works once and then says "expired or already used". The table holds only hashes, so a leaked backup can't reset anyone's password. And the answer to "send me a link" should always be the same, "if that email is registered, we've sent a link", for the same reason as Step 4.

</details>

![Five reset requests in one minute: three links issued, each new one cancelling the last; the newest expires after 30 minutes; a fresh link works once](../../images/bt-reset-links.svg)

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py breaking-it-accounts-1/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

**Done when** a link worked exactly once.

## Step 6: your turn
<!-- bite: 2003e4b6-5e3e-4fac-b6d4-2b85a97f3ca5 -->

On your own, without the lab: Mama Put adds "change your email". Write the tests that break it on purpose: at least four strange things a customer or attacker could do, and what should happen in each.

<details><summary>What you should see</summary>

Changing to an email another account already has, in a different case: refused by the same unique index, without saying whose it is. Two change requests at once to two different addresses: one wins, by a transaction or the index, never a half state. Changing without re-entering the password, from a stolen session: require the password or a fresh login. Never confirming the new address: the old one stays active until a link sent to the new address is clicked, and a "your email is being changed" notice goes to the old one, so a hijack is noticed. Reset links issued before the change: cancelled, since they were sent to the old address.

</details>

**Done when** each strange case has an expected result.

## Check your understanding
<!-- bite: f1eebac8-def7-4942-8c03-54eb46fb3941 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d29fdd46" -->
   Why can "check if the email exists, then insert" create two accounts for one email?

   - [ ] the check is case-sensitive
   - [x] two requests can both run the check before either inserts, so both see the email as free
   - [ ] PostgreSQL doesn't support unique emails
   - [ ] the insert is slow

   <details><summary>Answer</summary>

   It's a race between the check and the act. Only a constraint in the database decides atomically.

   </details>

2. <!-- q: exact id="02d4d75b" answer="5" -->
   With this lesson's lockout, an attacker sends 50 wrong passwords for one account within a minute. How many are actually checked against the password?

   <details><summary>Answer</summary>

   5. The fifth failure locks the account for 15 minutes, and the other 45 are refused without checking.

   </details>

3. <!-- q: mcq id="cec6606f" -->
   Why does the login answer "wrong email or password" for both an unknown email and a wrong password?

   - [ ] it's shorter
   - [x] so the form can't be used to find out which emails have accounts
   - [ ] to save a database query
   - [ ] the law requires it

   <details><summary>Answer</summary>

   Different answers, or different timings, let anyone test a list of emails. The dummy hash keeps the timing the same too.

   </details>

4. <!-- q: mcq id="2a0f841d" -->
   Why store a hash of each reset token instead of the token?

   - [ ] tokens are too long
   - [x] anyone who reads the table, from a leak or a backup, could otherwise use the links to take over accounts
   - [ ] hashes are faster to look up
   - [ ] tokens expire

   <details><summary>Answer</summary>

   A reset token is as good as a password for 30 minutes. Treat it like one.

   </details>

5. <!-- q: open id="77064b98" -->
   A customer complains: "I clicked the reset link in my email and it said it had expired, but I'd only just asked for it." Give two causes this lesson's rules could produce, and how you'd change the rules or the messages without weakening them.

   <details><summary>Answer</summary>

   They asked more than once, and clicked an older email; each new link cancels the last, so the earlier one is dead. Or their email arrived late, or they opened it after more than 30 minutes, perhaps clicking from a different device later. Also possible: an email scanner at their company "clicked" the link first, using it up. Changes: say in the email "this link replaces any earlier ones" and put the time it was sent; on the expired page, say why ("this link has been replaced by a newer one" or "this link was older than 30 minutes") and offer a new one in one click; make the link page ask the customer to press a button before using the token, so scanners that only fetch the page don't consume it. Keep single use, the 30 minutes and the hourly cap.

   </details>

## Before moving on
<!-- bite: e173b3d3-7b22-4b64-af3b-657e0e5372f0 -->

Once logged in, a customer has a session. [[backend/15-testing-and-hardening/08-breaking-it-accounts-2/index|Breaking It: Accounts 2]] tests what that session can still do when it shouldn't: pages opened while signed out, the back button after logout, and access that must end when someone logs out or deletes their account.

## Related
<!-- bite: f636712b-9339-4bcd-a9aa-0cf556b6db55 -->

- [[backend/07-auth/01-authentication-1/index|Authentication Flows]]: passwords, sessions and tokens.
- [[backend/15-testing-and-hardening/04-testing-a-backend-2/index|Testing a Backend 2]]: injecting the clock.
- [[backend/11-system-design/02-horizontal-scaling-2/index|Horizontal Scaling 2]]: rate limits shared between copies.

## About this lesson
<!-- bite: 9ab6a0ab-c429-412f-8281-3cdc647c04e8 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 1 of 2 on breaking accounts, backend section 15.
- **Checked (once run):** the lab runs against a throwaway PostgreSQL with `pg` 8.23.1 and asserts: 10 simultaneous check-then-insert signups without the index make more than one account, and 10 `signUp`s with the index (half in a different case) make exactly one, with one "created"; 20 wrong passwords give 5 "wrong email or password" and the right password is refused while locked and accepted 16 minutes later; an unknown email and a wrong password get the same message; of 5 reset requests in one minute 3 are issued, the first stops working, the newest expires after 31 minutes, a fresh one works once and not twice, no stored hash equals a token, and the new password logs in. Step 6 is the learner's own and isn't in the lab.
