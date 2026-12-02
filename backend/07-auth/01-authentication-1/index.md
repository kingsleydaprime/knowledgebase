---
id: 21cbf801-af77-4491-8275-164b9c8c0cdc
---

# Authentication 1: Storing Passwords

**Authentication is proving who you are; for most apps that starts with a password, and the server's job is to check a password without ever keeping it, so a stolen database gives an attacker hashes that take years to guess, not passwords they can use tonight.**

## What authentication is
<!-- bite: f9f98af2-3610-4102-9eb9-6f99b04d5e5f -->

Mama Put's orders API knows what was ordered, but not who ordered it. Before it can show Ada her orders, and only hers, it has to know the request really comes from Ada. **Authentication** answers "who are you?". **Authorization**, later in this section, answers "now that I know who you are, what may you do?". They fail in different ways, so we build them separately.

The oldest proof is a password: something only Ada knows. This lesson is about the part people get wrong for years without noticing: what the server stores, so it can check Ada's password tomorrow.

## Before you start
<!-- bite: 26000435-f1c6-439f-a376-7054b777e467 -->

You should have finished [[backend/08-cross-cutting/02-validation-and-dtos-2/index|Validation and DTOs 2]], where a response leaked the password hash. This lesson is why a leaked hash still shouldn't hurt.

After this lesson you will be able to:

1. Explain why a server stores a hash of a password, never the password.
2. Show why a fast hash with no salt fails when the database leaks.
3. Store and check passwords with a salted, slow hash.
4. Make a login that gives nothing away about which emails exist.

## Where we stopped
<!-- bite: daeab391-a6df-4f9e-abf7-0576f7593fca -->

`api/` parses requests, shapes responses and handles errors in one place. Nobody logs in yet. Today we add `api/passwords.ts`: the fast way to store a password and the careful way, side by side.

## Think of it like this
<!-- bite: a7b185d2-70b8-4fe1-a9cc-4bd5f4aae79e -->

Ada has a secret word for the Mama Put members' club. The doorman can't write the word down, because if his notebook is stolen, the thief knows every word.

So he writes down what the word looks like after going through a grinder: "jollof123" goes in, a long jumble comes out, and nobody can turn the jumble back into the word. When Ada comes back, he grinds what she says and compares jumbles.

A thief with the notebook can still try words: grind "password", compare, grind "jollof123", compare. So the careful doorman does two things. He adds a pinch of something different for every member before grinding, so the same word makes a different jumble for Ada and for Bola. And he uses a grinder that takes a whole second per word, so trying a million words takes a million seconds.

**Where the picture stops working.** A real grinder can't be reversed by accident. A hash can't be reversed either, but it can be guessed, very fast, by a computer that never gets tired. The slowness is the whole defence.

## Terms used in this lesson
<!-- bite: 38c8c003-f55c-4bc0-a3b5-67dbda01003a -->

1. **Authentication**: This is checking who someone is, for example by a password.
2. **Hash**: This is a fixed-length jumble made from any input. The same input always gives the same hash, and you can't work backwards from the hash to the input.
3. **Salt**: This is a random value, different for every user, mixed into the password before hashing and stored beside the hash. It isn't secret.
4. **Slow hash (key derivation function)**: This is a hash built to take a long time and a lot of memory, such as scrypt, Argon2 or bcrypt, so each guess is expensive.
5. **Cracking**: This is finding a password from its hash by hashing guesses until one matches.
6. **Enumeration**: This is finding out which emails have accounts, by noticing that the app answers differently for them.

## Why not just store the password
<!-- bite: 3b411f78-f0bb-4073-ac02-483639bfd089 -->

If the customers table has a `password` column holding `jollof123`, then anyone who sees the table (a stolen backup, a support engineer, an SQL injection, a log line) can log in as Ada. And because people reuse passwords, they can probably log in to her email and her bank too.

So the server stores a **hash**. At signup it hashes the password and keeps only the hash. At login it hashes what was typed and compares. The real password exists only for the moment of the request.

But a hash can be guessed. Whether the guessing takes an hour or a hundred years depends on two choices: a salt, and a slow hash. Let's see each one fail first.

## Step 1: two ways to store a password
<!-- bite: 7e334d5e-7b07-4478-be91-85a046168a84 -->

Create `api/passwords.ts`:

```ts
import { createHash, randomBytes, scryptSync, timingSafeEqual } from "node:crypto";

// The first way: one fast hash, no salt. The same password always gives the same hash.
export const hashFast = (pw: string) => createHash("sha256").update(pw).digest("hex");

// The careful way: scrypt, slow on purpose, with 16 random bytes of salt stored beside the hash.
// N is scrypt's cost. Doubling it doubles the work for us at login, and for anyone guessing.
const N = 16384, KEYLEN = 32;

export function hashPassword(pw: string, salt = randomBytes(16), n = N): string {
  return `scrypt$${n}$${salt.toString("hex")}$${scryptSync(pw, salt, KEYLEN, { N: n }).toString("hex")}`;
}

export function checkPassword(pw: string, stored: string): boolean {
  const [scheme, n, saltHex, hashHex] = stored.split("$");
  if (scheme !== "scrypt") return false;
  const want = Buffer.from(hashHex, "hex");
  const got = scryptSync(pw, Buffer.from(saltHex, "hex"), want.length, { N: Number(n) });
  return timingSafeEqual(got, want);   // takes the same time however many bytes match
}

// A hash made with older, cheaper settings gets redone the next time its owner logs in.
export const needsRehash = (stored: string) => Number(stored.split("$")[1]) < N;

// Login answers the same words, after the same work, whether the email is unknown or the password is wrong.
const DUMMY = hashPassword("no-such-customer");
export function logIn(users: Map<string, string>, email: string, pw: string) {
  const stored = users.get(email.trim().toLowerCase());
  const matches = checkPassword(pw, stored ?? DUMMY);
  return stored !== undefined && matches ? "welcome" : "wrong email or password";
}
```

Everything here is in Node's own `node:crypto`. scrypt is built in, which is why we use it; Argon2id is the usual first choice when you can install a package, and works the same way.

**Done when** `api/passwords.ts` exists.

## What the stored string holds
<!-- bite: 128ae816-3fa4-4e84-9eb4-70ebf961b92a -->

The careful hash is one string with four parts joined by `$`: the method, the cost, the salt and the hash. Keeping the method and cost in the string means you can raise the cost later and still check old hashes, because each one says how it was made.

![A stored password hash split into its four parts: the scheme scrypt, the cost 16384, 16 bytes of salt in hex, and 32 bytes of hash in hex, with a note that only the hash part depends on the password](../../images/bau-stored-hash.svg)

## Step 2: the same password twice
<!-- bite: 2b0e0063-972b-4f98-85cd-329c4cc40a51 -->

Ada and Bola both chose `jollof123`. Hash it for each of them the fast way, then the careful way. Before you look: will the fast hashes match? Will the careful ones?

<details><summary>What you should see</summary>

The fast hashes are identical. The careful ones are different, because each has its own random salt, yet `checkPassword("jollof123", …)` is true for both, and `jollof124` is refused.

Identical hashes give the game away: in a leaked table, everyone with the same hash has the same password, so cracking one cracks them all.

</details>

![Ada and Bola both use jollof123: the fast hash gives them the same string, so one lookup cracks both; with a salt each gets a different string and each must be guessed separately](../../images/bau-salt.svg)

**Done when** the two careful hashes differed and both checked.

## Step 3: a list of common passwords
<!-- bite: 62b75376-1dc0-4305-89b1-a9ce5026d8ec -->

Attackers don't guess at random. They hash lists of passwords real people use, millions of them, once, and keep a table from hash to password. The test builds a tiny one, eight common passwords, and looks up Ada's and Bola's fast hashes.

<details><summary>What you should see</summary>

Both are cracked with one lookup each: `ada=jollof123, bola=jollof123`. A precomputed table only works because the fast hash has no salt. With a salt, a table made in advance is useless, because it would need one entry per password per possible salt.

</details>

**Done when** you can say why the salt makes a precomputed table useless.

## Step 4: how fast a guess is
<!-- bite: 6fb0b2a2-c06d-4b39-b776-f6067d815bb3 -->

A salt stops the shortcut, but an attacker can still guess one user at a time. Now speed matters. The test times SHA-256 and scrypt on one core.

<details><summary>What you should see</summary>

Roughly a million SHA-256 guesses a second on one core, against a few dozen scrypt guesses a second: thousands of times fewer. A graphics card multiplies SHA-256 by thousands again, but scrypt asks for 16 MiB of memory per guess, which is what graphics cards are short of.

For Ada at login, one scrypt check costs a few tens of milliseconds, which she won't notice. For someone trying a billion guesses, it's the difference between an afternoon and centuries.

</details>

**Done when** the test printed both speeds.

## Step 5: a login that gives nothing away
<!-- bite: 28656504-7be9-44c4-8b0d-62d7905096d9 -->

Call `logIn` with the right password, a wrong one, and an email nobody has.

<details><summary>What you should see</summary>

`welcome`, then the same words twice: `wrong email or password`. And the unknown email took about as long as the wrong password, because `logIn` checks against a dummy hash when there's no user. Without it, an unknown email would answer in under a millisecond and a real one in tens: a stopwatch would tell an attacker which emails are customers, the start of [[backend/15-testing-and-hardening/07-breaking-it-accounts-1/index|enumeration]].

The last test makes a hash with the old cost of 1024. It still checks, and `needsRehash` says to redo it, which you do at login, the one moment you have the real password.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py authentication-1/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** both wrong answers used the same words.

## Your turn
<!-- bite: e05f35bc-a53c-4542-909f-bc526754edd4 -->

On your own, without the lab: Mama Put's old system stored `md5(password)` for 40,000 customers. You can't turn those back into passwords. Plan how to move everyone to scrypt without asking anyone to reset their password.

<details><summary>What you should see</summary>

Two good ways. **At next login:** when someone logs in against an MD5 row and it matches, hash the password they just typed with scrypt and replace the row. Customers who never return keep weak hashes, so after a set time, delete those and make them reset. **All at once, wrapped:** store `scrypt(md5(password))` for every row today, marked as wrapped; at login, compute `md5` of what was typed, then check it with scrypt. Nobody's hash stays weak for even a day, which matters if the old table might already be stolen. Either way the format string's scheme tells the check which way to go.

</details>

**Done when** your plan leaves no MD5 hash in the table, for anyone, after a date you chose.

## Check your understanding
<!-- bite: 603ce16d-0b59-4c16-b3fe-f313443ff736 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a71c03e2" -->
   Why does a server store a hash of each password instead of the password?

   - [ ] hashes are shorter, so the table is smaller
   - [x] so that someone who reads the table can't use what they read to log in
   - [ ] so the server can email users their password when they forget it
   - [ ] because databases can't store special characters

   <details><summary>Answer</summary>

   A hash can be checked against what's typed but can't be turned back into the password, so a leaked table isn't a list of logins. (And no server should be able to email you your password.)

   </details>

2. <!-- q: mcq id="5e9d2b40" -->
   Two users in a leaked table have the same password hash. What does that tell an attacker, and which defence was missing?

   - [x] they have the same password; there was no salt
   - [ ] they're the same person; there was no unique index
   - [ ] nothing; hashes often collide
   - [ ] the hash is slow; nothing was missing

   <details><summary>Answer</summary>

   With no salt, the same password always gives the same hash, so cracking one cracks every user who shares it.

   </details>

3. <!-- q: exact id="c4f81a96" answer="100" -->
   An attacker can make 1,000 scrypt guesses a second, and tries a list of 10,000,000 common passwords against each user's salted hash. How many days does it take to try the whole list against 864 users? (A day is 86,400 seconds.)

   <details><summary>Answer</summary>

   100 days. Each user takes 10,000,000 ÷ 1,000 = 10,000 seconds, and the salt means every user needs their own run: 10,000 × 864 = 8,640,000 seconds, and 8,640,000 ÷ 86,400 = 100. Without the salt, one run of 10,000 seconds would have covered all 864 at once.

   </details>

4. <!-- q: gap id="7b2e9c15" answers="salt;slow|slow hash" -->
   To store passwords safely, mix in a random ___ for each user, and use a ___ hash such as scrypt or Argon2, so each guess is expensive.

   <details><summary>Answer</summary>

   A salt makes each user's hash different, so they must be cracked one by one. A slow hash makes each guess cost real time and memory.

   </details>

5. <!-- q: open id="e0d63f58" -->
   A login answers "no account with that email" for unknown emails and "wrong password" for wrong passwords. Explain what an attacker learns, and how to answer instead.

   <details><summary>Answer</summary>

   They learn which emails are customers, which is private in itself (a customer of a clinic, say) and tells them which accounts are worth attacking with leaked passwords from other sites. Answer the same words for both, "wrong email or password", and do the same work for both, by checking against a dummy hash when the email is unknown, so the response time doesn't give it away either.

   </details>

## Before moving on
<!-- bite: 18054c93-c2c1-4536-868f-609c4745451f -->

Ada's password is now checked without being kept. But she shouldn't send it with every request: she logs in once, and the server needs a way to recognise her next request. [[backend/07-auth/02-authentication-2/index|Authentication 2]] gives her a session.

## Related
<!-- bite: 3af38fd5-b716-4ad4-9683-e3fc7c17aceb -->

- [[cybersecurity/04-web-security/02-secure-authentication|Secure authentication]]: password rules, multi-factor login and the attacks on login pages.
- [[backend/15-testing-and-hardening/07-breaking-it-accounts-1/index|Breaking It: Accounts 1]]: locking out password guessing, and reset links.
- [[backend/07-auth/index|07. Auth]]: the whole section.

## Seen in the wild
<!-- bite: 02778dc6-188a-4b57-98cb-b82c0362604e -->

- nextvibe: auth built out on NestJS.
- arete: the same problem, different constraints.
- [[concepts/interview/01-apis-auth-and-practices|Interview: Q3–Q4]]: sessions vs JWT, OAuth and PKCE.

## About this lesson
<!-- bite: a4f99555-b023-4efa-8b19-86aa00c59cbd -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 07, the first of four lessons on authentication.
- **Checked (once run):** the lab asserts: the fast hashes for two users with `jollof123` are equal, and an eight-word table cracks both; the two scrypt hashes differ and both check, and `jollof124` fails; scrypt is more than 100 times slower per guess than SHA-256 (the speeds printed depend on the machine); an unknown email and a wrong password get the same words; an N=1024 hash checks and is flagged for rehashing. The 16 MiB figure is scrypt's memory at N=16384 with its default block size 8 (128 × 16384 × 8 bytes), not measured.
- **History:** written on 2026-12-01. The old note "Authentication Flows" (August 2026) kept its id here; its sessions, tokens and API keys parts moved to the next three lessons.
