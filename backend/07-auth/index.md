# 07. Auth

**This section is about two different questions that get collapsed into one word: authentication, "who are you?", and authorization, "now that I know, what may you do?". They fail in different ways and answer with different status codes, so they're built separately.**

Authentication comes first: passwords stored so a leak doesn't hurt, sessions and signed tokens that recognise someone after login, and keys for programs. Then authorization: roles, ownership, and every rule in one policy. Last, signing in with someone else's login, OAuth, from the standard flow to real providers' quirks and joining two logins into one account.

## Lessons

Each lesson adds a file to `api/`, the Mama Put orders API from [[backend/03-api-engineering/index|03. API Engineering]], with only Node's built-in modules, and a TypeScript lab that checks it. The lessons are written first and run later: each says so at the end until its lab has been run.

### Authentication

1. [[backend/07-auth/01-authentication-1/index|01 — Authentication 1: Storing Passwords]]: two customers with the same password and the same fast hash, a list that cracks both, scrypt with a salt, and a login that answers the same for an unknown email.
2. [[backend/07-auth/02-authentication-2/index|02 — Authentication 2: Sessions and Cookies]]: a guessable id, a store that keeps only hashes, idle and absolute timeouts, ending every session on a password change, and the cookie's four flags.
3. [[backend/07-auth/03-authentication-3/index|03 — Authentication 3: Signed Tokens]]: a token built by hand and read with no key, the `alg: none` forgery, a token that outlives logout, and refresh tokens that catch a copy.
4. [[backend/07-auth/04-authentication-4/index|04 — Authentication 4: API Keys for Machine Callers]]: keys shown once and stored as hashes, 401 against 403 with scopes, rotation with a day's overlap, and revoking a leaked key.

### Authorization

5. [[backend/07-auth/05-authorization-1/index|05 — Authorization 1: Roles and Ownership]]: one customer reading all 50 orders by changing a number, the ownership check, and when to answer 401, 403 or 404.
6. [[backend/07-auth/06-authorization-2/index|06 — Authorization 2: Policies in One Place]]: rules that depend on time, status and amount, a permission table that exposes two wrong checks, and a guard that refuses routes nobody wrote a rule for.

### Signing in with a provider

7. [[backend/07-auth/07-oauth-1/index|07 — OAuth 1: Signing In With a Provider]]: the authorization code flow against a pretend provider, and `state`, PKCE, exact redirect addresses and the ID token's audience each stopping an attack.
8. [[backend/07-auth/08-oauth-2/index|08 — OAuth 2: Real Providers]]: one table for X, TikTok and Facebook, an error sent as 200, Facebook's token chain, refresh windows, app review, and nine questions to ask first.
9. [[backend/07-auth/09-oauth-3/index|09 — OAuth 3: Account Linking]]: an unverified email taking over an account, an `OR` lookup finding two people, the accounts table, a Google-only customer setting a password, and ending tokens on a password change.

## By the end you'll be able to

Store passwords so a leaked table is years of guessing, keep people logged in with sessions or short tokens and end them when you must, give programs scoped keys you can rotate, check ownership on every record and keep every rule in one tested policy, and add sign-in with real providers without opening a way into anyone's account. Your `api/` folder will have `passwords.ts`, `sessions.ts`, `tokens.ts`, `apikeys.ts`, `authz.ts`, `policy.ts`, `oauth.ts`, `providers.ts` and `linking.ts`, each with its tests.

## The three rules

1. **Authorise on the server, for this record, on every request.** Hiding a button is a convenience. The most common real authorization bug is accepting an id from the caller without checking it's theirs.
2. **Sessions or signed tokens is a lookup against revocation.** Sessions end the moment you delete them; signed tokens need no lookup and can't be ended before they expire. Use sessions for a website and its own API; use short tokens with refresh tokens between services.
3. **The server decides how a token is checked.** Pin the algorithm, check the audience and expiry, and remember a signed token is readable by anyone.

## Covered elsewhere, on purpose

1. **Breaking accounts on purpose** (lockout, reset links, sessions after logout): [[backend/15-testing-and-hardening/07-breaking-it-accounts-1/index|Breaking It: Accounts 1]] and [[backend/15-testing-and-hardening/08-breaking-it-accounts-2/index|2]].
2. **CSRF and `SameSite` cookies**: [[backend/08-cross-cutting/06-security-headers-and-cors-2/index|Security Headers and CORS 2]].
3. **Password rules, multi-factor login and attacks on login pages**: [[cybersecurity/04-web-security/02-secure-authentication|Secure authentication]].

## Related

- [[cybersecurity/14-api-security/02-authentication-for-apis|API authentication]]: tokens, JWT pitfalls, and the API-specific auth story.
- [[cybersecurity/14-api-security/03-authorization-and-bola|Authorization and BOLA]]: the attacker's side of section 05 and 06.
- [[concepts/interview/01-apis-auth-and-practices|Interview: auth questions]]: sessions vs JWT, OAuth and PKCE, password storage.
- [[backend/frameworks/cross-language-recipes|Cross-language recipes]]: token checks with the algorithm pinned, in six stacks.
- [[backend/index|Backend course]]

## About this section

- **Level:** intermediate to advanced.
- **Checked:** not run yet; each lesson says so at the end until its lab has been run.
