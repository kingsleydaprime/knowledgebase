---
id: 756bf300-f343-4823-b3d5-a0d1f3da04b1
kind: interview-bank
---

# Concepts Interview Questions: APIs, Auth and Practices

These questions come up in almost every backend or full-stack round: how you design an HTTP API, how you sign people in and decide what they may do, and how you work with a team. Interviewers listen for the reason behind each habit, not just the habit.

## APIs

### What makes an API RESTful
<!-- q: interview id="a6178ca8" level="beginner" hot="2" -->

What makes an API RESTful, and does it matter?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- REST means resources named by URLs, standard methods used with their standard meanings, stateless requests, and representations such as JSON.
- Most "REST" APIs are really remote procedure calls over HTTP with tidy URLs; full HATEOAS (links that drive the client) is rare and seldom worth it.
- The part that pays off is using HTTP correctly: the right methods, status codes, caching and retry rules, because browsers, CDNs, proxies and client libraries then behave sensibly without knowing your app.
- Status codes worth getting right: 201 Created with a `Location` header, 204 No Content, 400 for a malformed request against 422 for a well-formed but invalid one, 409 Conflict, and 429 Too Many Requests with `Retry-After`.

**Follow-up:** What's the difference between 401 and 403?

**Detail worth adding:** 401 Unauthorized really means *not authenticated*: we don't know who you are, so sign in. 403 Forbidden means we know who you are and you still may not do this. They're mixed up constantly, and the mix-up breaks clients, which react to a 401 by asking the user to sign in again.

**Revise:** [[backend/03-api-engineering/01-rest-resources-1/index|REST Resources 1]].

</details>

### Safe and idempotent methods
<!-- q: interview id="3649213f" level="intermediate" hot="2" -->

Which HTTP methods are safe and which are idempotent, and why does it matter in production?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Safe means no side effects: `GET`, `HEAD`, `OPTIONS`.
- Idempotent means calling it many times has the same effect as calling it once: `GET`, `HEAD`, `PUT`, `DELETE`.
- `POST` and `PATCH` are neither.
- This decides what clients, proxies and load balancers may retry on their own.
- Retries can't be avoided: a network failure *after* the server did the work looks exactly like one *before*, so the client must retry and the server must make retrying safe.

**Follow-up:** How do you make a `POST` safe to retry, for example a payment?

**Detail worth adding:** An idempotency key. The client sends a unique key with the request; the server stores key → result the first time and returns the stored result for any repeat with the same key. That's how Stripe's API works, and it's the practical form of "exactly-once is impossible, so use at-least-once delivery plus a receiver that ignores repeats".

**Revise:** [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries 1]].

</details>

### Error handling in an API
<!-- q: interview id="bcac5570" level="intermediate" hot="1" -->

What's your approach to error handling in an API?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Every endpoint returns errors in the same shape: a machine-readable code, a human message, and a request ID the user can quote to support; RFC 9457 (`application/problem+json`) is a fair standard to follow.
- Never leak internals: a stack trace in a response tells an attacker your framework and version.
- Use real status codes; returning 200 with `{"error": …}` fools every client library, retry rule and monitor.
- Log each error with its context (request ID, user, inputs), enough to reproduce it.
- Never catch an exception and ignore it; the bugs that cost most are the ones somebody swallowed.

**Follow-up:** A client sends a valid JSON body whose `quantity` is −3. Which status code, and what should the body say?

**Detail worth adding:** 422 (or 400 if you don't distinguish), with a body that names the field and the rule it broke, such as `quantity` must be at least 1, so the client can show it next to the right input. The whole point of a good error is that the caller can act on it without reading your logs.

**Revise:** [[backend/03-api-engineering/02-rest-resources-2/index|REST Resources 2]].

</details>

## Authentication and authorization

### Sessions or JWTs
<!-- q: interview id="69ec7992" level="intermediate" hot="2" -->

Sessions or JWTs: which would you use, and why?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The real trade-off is revoking access against looking something up on every request.
- With a server-side session the client holds an opaque ID and the state lives on the server, so logging someone out is instant (delete the row), at the cost of one lookup per request and storage every server can reach.
- A JWT carries its own signed state, so no lookup is needed, but you can't revoke it: a stolen token works until it expires, and "logout" doesn't really log anyone out.
- Most apps should use sessions; JWTs suit service-to-service calls and short-lived access tokens paired with a refresh token, which *can* be revoked.
- A JWT is signed, not encrypted: anyone can base64-decode it and read the payload, so keep secrets out of it.

**Follow-up:** What mistakes do people make when verifying a JWT, and where should the token live in a browser?

**Detail worth adding:** Trusting the token's own `alg` header lets an attacker send `alg: none`, or trick an RS256 verifier into checking an HMAC with the public key, so fix the algorithm on the server. In the browser, `localStorage` is readable by any XSS; an `httpOnly`, `SameSite` cookie is safer, though cookies then need CSRF protection.

**Revise:** [[backend/07-auth/02-authentication-2/index|Authentication 2: Sessions and Cookies]], [[backend/07-auth/03-authentication-3/index|Authentication 3: Signed Tokens]].

</details>

### OAuth with PKCE
<!-- q: interview id="506433b4" level="intermediate" hot="2" -->

Explain the OAuth authorization code flow with PKCE. What problem does PKCE solve?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The user is sent to the provider, signs in there, and is sent back with a short-lived authorization code.
- The app then swaps that code for tokens over a direct back-channel call, so the access token never passes through the browser's address bar or history.
- A mobile app or single-page app can't keep a secret, so someone who intercepts the redirect could swap the code themselves.
- PKCE fixes that: the app makes a random `code_verifier`, sends its hash (the `code_challenge`) at the start, and must show the original verifier when swapping the code, so a stolen code alone is useless.
- PKCE is now recommended for every client, and the old implicit flow, which put tokens straight in the URL, is deprecated.

**Follow-up:** What's the difference between OAuth and OpenID Connect?

**Detail worth adding:** OAuth is about *authorization*: letting an app act on a resource for you. OpenID Connect adds *authentication* on top, an `id_token` that says who the user is. "Sign in with Google" is OIDC; calling OAuth a login protocol is a common tell that someone has only used the button.

**Revise:** [[backend/07-auth/07-oauth-1/index|OAuth 1: Signing In With a Provider]], [[backend/07-auth/08-oauth-2/index|OAuth 2: Real Providers]].

</details>

### Authentication versus authorization
<!-- q: interview id="965bcdc4" level="intermediate" hot="1" -->

What's the difference between authentication and authorization, and how do you model authorization?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Authentication asks *who are you*; authorization asks *what may you do*; they fail differently, 401 against 403.
- RBAC maps roles to permissions: simple and common, but it turns into a pile of roles once rules depend on context.
- ABAC writes rules over attributes of the user, the resource and the moment: expressive, but harder to reason about and audit.
- ReBAC decides from relationships ("may edit if in the document's editors"), as in Google Zanzibar or OpenFGA, and fits anything with sharing and folders.
- Whatever the model, check on the server, at the data layer, on every request; hiding a button is UX, not security.

**Follow-up:** What is IDOR, and how do you stop it?

**Detail worth adding:** Insecure direct object reference: the API takes an ID from the user, say `/invoices/1042`, and returns it without checking that this user owns it, so changing the number shows someone else's invoice. Stop it by scoping every query to the user (`WHERE id = ? AND owner_id = ?`) or by a policy check that runs before any record is returned.

**Revise:** [[backend/07-auth/05-authorization-1/index|Authorization 1: Roles and Ownership]], [[backend/07-auth/06-authorization-2/index|Authorization 2: Policies in One Place]].

</details>

### Storing passwords
<!-- q: interview id="331aba3c" level="intermediate" hot="2" -->

How do you store passwords?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Use a slow, salted, memory-hard hash: Argon2id first, then scrypt or bcrypt.
- Never a fast hash like MD5 or SHA-256 (a GPU tries billions a second), never encryption (it can be reversed), never plain text.
- A salt, unique per user and stored beside the hash, defeats precomputed tables and stops two equal passwords having equal hashes.
- The work factor can be raised as hardware gets faster.
- Memory-hardness is what beats GPU and custom-chip cracking, which is why Argon2id is now preferred over bcrypt.

**Follow-up:** Beyond the hash, what else makes a login safer?

**Detail worth adding:** Compare hashes in constant time so timing doesn't leak anything; check new passwords against a breached-password list (Have I Been Pwned's k-anonymity API), which beats complexity rules that mostly produce `Password1!`; and give the same message, in the same time, whether the username exists or not, so the login form can't be used to find accounts.

**Revise:** [[backend/07-auth/01-authentication-1/index|Authentication 1: Storing Passwords]].

</details>

## Working practices

### Design patterns you actually use
<!-- q: interview id="0f3b15c0" level="intermediate" hot="1" -->

Which design patterns do you actually use, and which are overrated?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Strategy, to swap an algorithm, which today is often just a function passed in.
- Adapter, to wrap a third-party API so it doesn't leak through your code.
- Decorator, for layered behaviour; web middleware is exactly this.
- Factory and Builder for awkward construction, and Observer for events.
- Singleton is overrated: it's global mutable state with better PR, hides dependencies and makes tests hard; dependency injection gives you one instance without that coupling.

**Follow-up:** So should you choose patterns at the start of a design?

**Detail worth adding:** No. Patterns are names for shapes that already appear in code, not a shopping list. Notice you've written one, then name it so the team shares the word. Picking patterns up front is how you get an `AbstractSingletonProxyFactoryBean`. Visitor is a good example of a pattern that sealed types plus pattern matching have mostly replaced.

**Revise:** [[concepts/02-design-patterns/index|Design Patterns]].

</details>

### Your testing philosophy
<!-- q: interview id="0d9983de" level="intermediate" hot="2" -->

What's your testing philosophy?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Many fast unit tests, fewer integration tests, few end-to-end tests, because fast tests get run and a suite people skip is worth nothing.
- Test behaviour, not implementation: a test that breaks on every refactor checks *how* instead of *what*.
- Mock what you don't own, such as external APIs, but use the real thing for what you do own, such as your database in a container; too much mocking gives a green suite over a broken system.
- Coverage is a smoke detector, not a target: 60% on the code that moves money beats 95% spread evenly.
- Every bug fix comes with a test that fails before the fix.

**Follow-up:** What is property-based testing, and when is it worth it?

**Detail worth adding:** Instead of writing examples, you state a rule that must always hold (sorting twice equals sorting once; decode(encode(x)) == x) and the tool generates hundreds of inputs, then shrinks any failure to the smallest one. It's worth it wherever there's an invariant, because it finds the edge cases you didn't think of, which are exactly the ones you keep shipping.

**Revise:** [[concepts/01-best-practices/03-testing-fundamentals/index|Testing Fundamentals]].

</details>

### A good pull request
<!-- q: interview id="f85d7ffd" level="beginner" hot="1" -->

What makes a good pull request?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Small and about one thing: a 2,000-line PR gets rubber-stamped, a 200-line one gets read, and being read is the point.
- The description says *why*: the problem, the approach, and what you considered and rejected; the diff already shows *what*.
- Review your own diff before asking anyone else.
- Keep refactors in separate commits or PRs from behaviour changes, so the reviewer isn't hunting logic among formatting.

**Follow-up:** And when you're the reviewer, how do you behave?

**Detail worth adding:** Say which comments block merging and which are preferences. Ask instead of ordering: "what happens if this is null?" teaches, "add a null check" doesn't. And approve when the change makes main better, not when it's perfect, or every PR stalls.

**Revise:** [[concepts/01-best-practices/04-pr-structure|PR Structure]].

</details>
