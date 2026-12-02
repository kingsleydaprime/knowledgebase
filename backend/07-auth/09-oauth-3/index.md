---
id: e47542e5-e44c-490b-b238-17273d91d5e5
---

# OAuth 3: Account Linking

**Account linking is deciding that a password login and a provider login are the same person and joining them into one account; it's done by the provider's permanent id first and a verified email second, with the database refusing duplicates, and it has to work in both directions without opening a way to take someone's account.**

## What account linking is
<!-- bite: 14c8a250-6d4c-49a7-b95d-97dbc9a3216b -->

Ada signed up for Mama Put with her email and a password last month. Today she taps "Continue with Google", and Google says her email is `ada@mail.ng`. One account, or two?

Almost always one: she'd be confused to find her order history missing. Joining them is **account linking**. The danger is that the obvious way, "find a user with this email and let them in", hands Ada's account to anyone who can get a provider to *say* her email. This lesson builds the careful way and breaks the obvious one four times.

## Before you start
<!-- bite: bc9c3b20-7e9f-452c-b068-67eec41dabd2 -->

You should have finished [[backend/07-auth/08-oauth-2/index|OAuth 2]]. You'll also use the password change from [[backend/07-auth/02-authentication-2/index|Authentication 2]] and the token `iat` from [[backend/07-auth/03-authentication-3/index|Authentication 3]].

After this lesson you will be able to:

1. Link sign-ins by the provider's id first and a verified email second.
2. Explain why an unverified email, or an `OR` lookup, leads to taking over accounts.
3. Store sign-ins so a user can have many and the database refuses duplicates.
4. Let a provider-only user set a password, and end old tokens when a password changes.

## Where we stopped
<!-- bite: 67aad96f-95ee-491a-9eeb-957e7234a1ff -->

`api/oauth.ts` returns who the provider says logged in. Mama Put still has to turn that into one of its own customers. Today we add `api/linking.ts`.

## Think of it like this
<!-- bite: e54ce86c-3e73-40b7-976a-419bf2167f46 -->

Mama Put's club has a members' book by name. Ada joined with a secret word. Today she turns up with a letter from the Naija ID office saying "this is Ada, ada@mail.ng".

The lazy doorman finds "ada@mail.ng" in the book and lets her in. But some offices write whatever email you tell them, without checking. Tunde gets one of those offices to write "ada@mail.ng" on a letter for him, and walks into Ada's account.

The careful doorman first looks for this letter's own member number in his book. If it's new, he only matches by email when the office promises it checked the email. If it didn't, he says: "Use your secret word first, then show me the letter, and I'll join them."

**Where the picture stops working.** A doorman could ask a few questions. The server has only what the provider's token says, so it must trust exactly what the provider promises, and nothing more.

## Terms used in this lesson
<!-- bite: d1d77a2b-6c70-44ba-965b-bd3456f2d97b -->

1. **Account linking**: This is joining several ways of signing in to one user account.
2. **Subject id (`sub`)**: This is the provider's permanent id for a person. It never changes and is never reused for someone else.
3. **Verified email**: This is an email the provider says it has proved belongs to the person, as `email_verified: true` in the ID token.
4. **Fail closed**: This means treating a missing or strange value as "no".
5. **Provider-only account**: This is an account created by a provider sign-in, with no password.

## Step 1: two ways to sign in
<!-- bite: 141ad38f-fb34-424a-a64a-8af40b5f7445 -->

Create `api/linking.ts`:

```ts
export type User = { id: number; email: string; passwordHash: string | null; passwordChangedAt: Date | null };
export type Profile = { provider: string; sub: string; email: string; email_verified?: boolean };

// users, plus one row per linked sign-in: accounts(user_id, provider, provider_account_id),
// with UNIQUE (provider, provider_account_id). The Map's key plays that unique index.
export class Db {
  users: User[] = [];
  accounts = new Map<string, number>();
  addUser(email: string, passwordHash: string | null = null): User {
    const u = { id: this.users.length + 1, email: email.toLowerCase(), passwordHash, passwordChangedAt: null };
    this.users.push(u);
    return u;
  }
  link(userId: number, provider: string, sub: string) {
    const key = `${provider}:${sub}`;
    if (this.accounts.has(key)) throw new Error(`duplicate key: ${key} is already linked`);
    this.accounts.set(key, userId);
  }
  byAccount = (provider: string, sub: string) => this.users.find((u) => u.id === this.accounts.get(`${provider}:${sub}`));
  byEmail = (email: string) => this.users.find((u) => u.email === email.toLowerCase());
}

// The trusting way: one OR lookup, and an email counts unless the provider says false.
export function signInTrusting(db: Db, p: Profile): User | string {
  if (p.email_verified === false) return "email not verified";
  const matches = db.users.filter((u) => u.email === p.email.toLowerCase() || db.accounts.get(`${p.provider}:${p.sub}`) === u.id);
  if (matches.length) return matches[matches.length - 1];   // with two rows, a database returns whichever it likes
  const u = db.addUser(p.email);
  db.link(u.id, p.provider, p.sub);
  return u;
}

// The careful way: the provider's id first, then a verified email, then a new user.
export function signIn(db: Db, p: Profile): User | string {
  const known = db.byAccount(p.provider, p.sub);
  if (known) return known;
  const existing = db.byEmail(p.email);
  if (existing && p.email_verified !== true) return "this email has an account: sign in to it, then connect this provider";
  const u = existing ?? db.addUser(p.email);
  db.link(u.id, p.provider, p.sub);
  return u;
}

// Forgot password. The trusting way skips accounts with no password and still says the link was sent.
export function forgotTrusting(db: Db, email: string) {
  const u = db.byEmail(email);
  return { message: "if that address has an account, we've sent a link", sentTo: u?.passwordHash ? u.email : null };
}
// The careful way: a provider-only account gets a "set a password" link; the provider already proved the mailbox.
export function forgot(db: Db, email: string) {
  const u = db.byEmail(email);
  return { message: "if that address has an account, we've sent a link", sentTo: u?.email ?? null,
           kind: u ? (u.passwordHash ? "reset" : "set") : null };
}

// Setting a password asks for the current one only when there is one.
export function setPassword(u: User, current: string | undefined, newHash: string, now: Date, check: (pw: string, h: string) => boolean) {
  if (u.passwordHash && (current === undefined || !check(current, u.passwordHash))) return "current password is wrong";
  u.passwordHash = newHash;
  u.passwordChangedAt = now;
  return "changed";
}

// A token issued before the last password change is refused. `iat` is whole seconds; the stored time has milliseconds.
export const tokenOkMs = (u: User, iat: number) => !u.passwordChangedAt || iat * 1000 >= u.passwordChangedAt.getTime();
export const tokenOk = (u: User, iat: number) => !u.passwordChangedAt || iat >= Math.floor(u.passwordChangedAt.getTime() / 1000);
```

**Done when** `api/linking.ts` exists.

## Two tables, not two columns
<!-- bite: 46c44753-6f5d-489e-9987-0d22c5890efb -->

The first design most apps ship puts `oauth_provider` and `oauth_id` on the users table. It works for exactly one provider. Add a second, and there's nowhere to put it: the new sign-in goes unrecorded, the user is only ever found by email, and the day their provider email changes they're lost.

The shape that lasts is a separate `accounts` table, one row per linked sign-in, many per user, with `UNIQUE (provider, provider_account_id)`. Auth.js (NextAuth) uses this shape. Adding it before launch is a schema change; adding it after is a data migration over live accounts, so decide early even if you ship with one provider.

![Two tables: users holds id, email and password hash; accounts holds one row per linked sign-in with user_id, provider and provider_account_id, unique on the pair; Ada's user row has two account rows, google g-1 and github gh-9](../../images/bau-accounts-table.svg)

## Step 2: an email nobody checked
<!-- bite: 7af88e67-9771-4688-893e-b353495463d4 -->

Ada has a password account. Tunde uses a small provider, SmallID, that lets anyone type any email and doesn't send `email_verified` at all. He signs in to Mama Put with SmallID claiming `ada@mail.ng`. Predict both answers.

<details><summary>What you should see</summary>

Trusting: he's signed in as Ada. Its check was `=== false`, and a missing value is `undefined`, not `false`, so it went through. Careful: refused, with "sign in to it, then connect this provider". `!== true` fails closed: only an explicit `true` counts.

If a provider never promises a verified email, you can't link by email with it at all. Linking then only happens when someone already signed in presses "connect SmallID". Even a verified email deserves care: Apple's private relay addresses are verified but aren't the person's real mailbox, so they'll never match an existing account.

</details>

**Done when** the careful version refused Tunde.

## Step 3: one lookup, two people
<!-- bite: a356f8a2-be30-42d0-815a-ce06551f1c36 -->

Ada has linked Google (`g-1`). Bola has a password account, `bola@mail.ng`. Ada changes her Google email to `bola@mail.ng` (an address she once shared with Bola), then signs in with Google.

<details><summary>What you should see</summary>

The trusting `OR` lookup finds **two** rows: Ada by her Google id, Bola by email. A database gives no order without `ORDER BY`, so it returns whichever it likes; here it's Bola, and Ada is now in Bola's account. The careful version looks up the Google id first, finds Ada, and stops: the email is never consulted.

The `sub` is permanent and belongs to one person. An email changes, and can move between people. So the order is fixed: provider id, then verified email, then a new user, as three separate lookups.

</details>

![The lookup order: first find the account by provider and sub; if found, done; otherwise, if the email is verified and a user has it, link to that user; otherwise create a new user. An OR query skips the order and can match two users](../../images/bau-link-order.svg)

**Done when** the careful version returned Ada.

## Step 4: the index
<!-- bite: 400389a9-c089-4af3-be9c-389e37f2d408 -->

Link Google `g-1` to user 1, then try to link it to user 2 as well. Then sign in with GitHub using a verified `ADA@mail.ng`.

<details><summary>What you should see</summary>

The second link is refused by the unique index. "Only one user per provider id" is a rule the database keeps, not just the code, so two simultaneous first sign-ins can't both create a row. GitHub with a verified email links to Ada, and she now has two account rows. Null values are distinct in a Postgres unique index, so the rule doesn't get in the way of anything else.

</details>

**Done when** the duplicate link threw.

## Step 5: the direction nobody tests
<!-- bite: ac8d15ce-1dcb-4e60-a7a7-139f0518fbe2 -->

Chidi signed up with Google and has no password. He loses access to his Google account, and asks Mama Put's "forgot password" for a link.

<details><summary>What you should see</summary>

Trusting: "if that address has an account, we've sent a link", and nothing is sent, because it only sends to accounts with a password. Chidi waits forever, and every answer said things were fine. Careful: a "set a password" link to his mailbox. That weakens nothing: Google already proved he owns the mailbox, and the link goes to the same mailbox.

Then `setPassword` lets Chidi set one with no current password, because he has none to prove; once he has one, changing it needs it.

There's one more fix: telling Chidi at the login form "this account uses Google". That admits the email is registered, a small enumeration leak, so make it a written decision. But first check signup: if it already says "email already in use", the leak is there anyway, and hiding it only at login buys nothing. The two must agree.

</details>

**Done when** the careful version sent Chidi a "set" link.

## Step 6: a password change ends older tokens
<!-- bite: 9119654b-2a07-4ca6-bab8-6598a8fe2e15 -->

Two ways of signing in means two things to revoke. When Ada changes her password, every token issued before it must stop working. The cheap way is a `passwordChangedAt` on the user, compared with each token's `iat`. Ada changes her password at 12:00:00.400, and gets a fresh token issued at 12:00:00. A thief has one from 11:59. Compare both ways.

<details><summary>What you should see</summary>

In milliseconds: both refused, including Ada's fresh token, so changing her password logs her out. `iat` is whole seconds (12:00:00.000), which is earlier than 12:00:00.400. In seconds, with the stored time floored: the fresh token passes, the stolen one doesn't.

Two more things make it work: the change endpoint must return fresh tokens, since it just ended the caller's own; and do the check where the user row is already loaded, so it costs a column, not a query.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py oauth-3/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** only the seconds comparison kept Ada's fresh token.

## The checklist
<!-- bite: c0672d87-f466-498a-abdb-3d9f1ac20ee2 -->

Before shipping a second way to sign in:

1. Does linking work in both directions, or only the one you tested?
2. What proves the provider verified the email, and does a missing claim fail closed?
3. Can a lookup match two rows? Does a unique index stop duplicates?
4. What happens when two first sign-ins for one new person arrive at once?
5. When a password changes, what still holds a working session or token?
6. If someone loses one way in, is there a way back, and does the screen say so?
7. Do login, signup and reset agree on whether they admit an email is registered?

## Your turn
<!-- bite: b58ae51d-71bc-4624-92de-07b80782b843 -->

On your own, without the lab: Mama Put adds "disconnect Google" to the account page. Write the rules for when it's allowed, and what it must do.

<details><summary>What you should see</summary>

Refuse if it's the user's last way in: no password and no other linked provider would lock them out, so ask them to set a password first. Require a recent sign-in (within, say, 10 minutes) or the current password, so a borrowed phone left logged in can't do it. Delete that one `accounts` row. End sessions and tokens created through Google, or all of them if you can't tell them apart. Email the user that Google was disconnected, so they hear about it if it wasn't them.

</details>

**Done when** your rules can't leave a user with no way in.

## Check your understanding
<!-- bite: e57b5796-d778-424f-8f5b-ae3a5abcd8bb -->

Try each one before you open the answer.

1. <!-- q: mcq id="a8d4f2c1" -->
   An ID token has no `email_verified` claim. The code checks `if (email_verified === false) refuse`. What happens?

   - [ ] it's refused
   - [x] it's accepted, because a missing claim is `undefined`, not `false`
   - [ ] the code throws an error
   - [ ] the provider is asked again

   <details><summary>Answer</summary>

   `undefined === false` is false, so the refusal is skipped. Write `!== true`, so only an explicit `true` counts.

   </details>

2. <!-- q: mcq id="3c7e19b5" -->
   In what order should a provider sign-in look up the user?

   - [ ] email, then provider id
   - [x] provider id, then a verified email, then create a new user
   - [ ] one query matching either
   - [ ] email only

   <details><summary>Answer</summary>

   The provider id is permanent and belongs to one person; an email can change hands. An `OR` query has no order and can match two people.

   </details>

3. <!-- q: exact id="6b02e8f4" answer="1764590400" -->
   A password was changed at 1764590400.750 seconds since 1970 (stored with milliseconds). Floored to whole seconds, what is the earliest `iat` a token can have and still be accepted?

   <details><summary>Answer</summary>

   1764590400. The stored time floors to 1764590400, and a token is accepted when its `iat` is at least that, so the token handed back in the same second passes.

   </details>

4. <!-- q: mcq id="e5a3c907" -->
   A Google-only customer uses "forgot password". What should happen?

   - [ ] nothing, because the account has no password to reset
   - [ ] an error saying "use Google"
   - [x] a "set a password" link is sent to the account's email
   - [ ] the account is deleted

   <details><summary>Answer</summary>

   Google already proved the mailbox, and the link goes to that same mailbox, so setting a password this way is as safe as resetting one.

   </details>

5. <!-- q: open id="0d9f6b28" -->
   Explain why the users table shouldn't hold `oauth_provider` and `oauth_id` columns, and what to use instead.

   <details><summary>Answer</summary>

   Two columns hold one provider. When a user adds a second, there's nowhere to record it, so they're found only by email from then on, and a change of email at the provider loses them. Use an `accounts` table with one row per linked sign-in (`user_id`, `provider`, `provider_account_id`) and a unique index on the provider and its id, so a user can have many and none can be linked twice. Do it before launch, because afterwards it's a migration of live accounts.

   </details>

## Before moving on
<!-- bite: 3029bf6e-44b6-4a76-bdc8-f1b655c5f2c7 -->

Section 07 is done: customers, partners and staff can prove who they are, by password, session, token, key or provider, and the policy decides what each may do. Next, [[backend/08-cross-cutting/index|08. Cross-Cutting Concerns]] handles what every route needs. When you reach [[backend/15-testing-and-hardening/07-breaking-it-accounts-1/index|Breaking It: Accounts]], you'll try to break all of this on purpose.

## Related
<!-- bite: bae04537-d5fb-4163-8a8c-8f6ee6558ae2 -->

- [[backend/07-auth/07-oauth-1/index|OAuth 1]]: where the ID token and its `email_verified` come from.
- [[backend/15-testing-and-hardening/08-breaking-it-accounts-2/index|Breaking It: Accounts 2]]: testing that a password change ends sessions.
- [[cybersecurity/04-web-security/02-secure-authentication|Secure authentication]]: enumeration and account takeover from the attacker's side.

## About this lesson
<!-- bite: e4cbf931-4f2a-4629-b045-4f5f3ffeeaa9 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** advanced. Backend section 07, the last of three lessons on OAuth.
- **Checked (once run):** the lab asserts: with no `email_verified`, the trusting sign-in returns Ada's user and the careful one refuses; with Ada's Google email changed to Bola's, the trusting `OR` returns user 2 and the careful lookup user 1; linking `google:g-1` twice throws, and a verified GitHub sign-in links to Ada; the trusting forgot-password sends nothing to a Google-only user and the careful one sends a "set" link; a password can be set with no current one, then needs it; a token issued at 12:00:00 is refused when compared in milliseconds against a change at 12:00:00.400, accepted when floored to seconds, and an 11:59 token is refused both ways.
- **History:** written on 2026-12-01 from section 7, "Account Linking", of the August 2026 note "OAuth Provider Integrations", from the NextVibe auth work.
