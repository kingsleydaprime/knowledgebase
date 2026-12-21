# API Security

**Web security with the browser's entire safety net removed and the data served raw to untrusted machine clients.** APIs are how modern software actually talks — phone apps, SPAs, microservices, third-party integrations — and OWASP maintains a **separate API Security Top 10** because the threat profile is genuinely different from web apps.

> **The one idea:** an API must enforce, on every stateless request, everything a browser used to enforce for free — and its defining weakness isn't injection but **authorization**: the API knows *who* you are and forgets to check *what you're allowed to touch*. Three of OWASP's top five API risks are that one failure.

These lessons cover what is *specific to APIs*. Injection and OAuth are taught in [[cybersecurity/04-web-security/index|web security]] and [[backend/07-auth/index|backend auth]]; here you see how they change when the client is a machine and the browser is gone. It is the attacking-and-defending counterpart to [[backend/03-api-engineering/index|API design]].

## What you'll be able to do

By the end of this section you will be able to:

- say which browser protections an API loses, and why every check must run on the server;
- choose and secure API authentication: keys, JWTs, OAuth and OIDC, mTLS;
- find and fix broken object-level authorization (BOLA/IDOR), function-level authorization and mass assignment;
- validate API input against a schema, and spot SSRF;
- rate-limit an API, and find shadow and zombie APIs across its lifecycle.

## Lessons

Built around the **OWASP API Security Top 10 (2023)**. Read 01 for the map, then 03 is the heart of it.

1. [[cybersecurity/14-api-security/01-what-makes-api-security-different|01 — What Makes API Security Different]] — the protections APIs *lose*, why machine clients change the threat model, and **why authorization dominates**. The OWASP API Top 10 as a map
2. [[cybersecurity/14-api-security/02-authentication-for-apis|02 — Authentication for APIs]] — API keys, JWT (**and its recurring pitfalls**), OAuth/OIDC, mTLS, and the token-storage problem
3. [[cybersecurity/14-api-security/03-authorization-and-bola|03 — Authorization and BOLA]] — **the #1 API vulnerability (BOLA/IDOR)**, plus BFLA, mass assignment and excessive data exposure: one mistake wearing four hats
4. [[cybersecurity/14-api-security/04-input-validation-and-injection|04 — Input Validation and Injection]] — schema validation, the injection classes on an API surface, and **SSRF — the API era's signature vulnerability** (Capital One)
5. [[cybersecurity/14-api-security/05-rate-limiting-and-abuse|05 — Rate Limiting and Abuse]] — machine-scale abuse, resource consumption, and **business-flow abuse that uses the API exactly as designed** (which a rate limit alone can't catch)
6. [[cybersecurity/14-api-security/06-the-api-security-lifecycle|06 — The API Security Lifecycle]] — **shadow/zombie APIs**, misconfiguration, consuming third-party APIs safely, gateways, and testing (why BOLA needs manual testing)

## If you only take three things

1. **Authorization is the #1 problem** — scope every query to the user and check ownership on every object, because no framework does it for you ([[cybersecurity/14-api-security/03-authorization-and-bola|03]]).
2. **The client is untrusted** — a mobile app or SPA runs on the attacker's device, so every check must be re-done server-side ([[cybersecurity/14-api-security/01-what-makes-api-security-different|01]]).
3. **When a user supplies a URL, assume SSRF** — it can reach your cloud metadata and internal services ([[cybersecurity/14-api-security/04-input-validation-and-injection|04]]).

## Practice

- **PortSwigger Web Security Academy** — has dedicated **API testing**, **access control (IDOR/BOLA)**, and **SSRF** labs. Free, and the best place to build this → [[cybersecurity/projects|cybersecurity projects]]
- **crAPI** (OWASP's deliberately-vulnerable API) and **VAmPI** — purpose-built API-security practice targets
- **Burp Suite** (+ the Autorize extension) and **Postman** — the workhorse tools for testing your own APIs → [[cybersecurity/02-ethical-hacking/08-common-tools|tools]]

## Related
- [[cybersecurity/index|cybersecurity curriculum map]] · [[cybersecurity/04-web-security/index|web security]] — the parent discipline
- [[backend/03-api-engineering/index|API design]] · [[backend/07-auth/index|backend/auth]] — the building side
- [[cybersecurity/02-ethical-hacking/index|ethical hacking]] — API testing as modern web pentesting
- [[cybersecurity/09-cloud-security/index|cloud security]] — the SSRF-to-metadata path

## About this section

- **Level:** intermediate to advanced. Read [[cybersecurity/04-web-security/index|web security]] first.
- **Sources:** the OWASP API Security Top 10 (2023) and reference material.
