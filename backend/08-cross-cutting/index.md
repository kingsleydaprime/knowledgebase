# 08. Cross-Cutting Concerns

**This section is about the things every feature needs and no feature owns: checking what comes in, shaping what goes out, reading settings safely, handling errors in one place, the headers that make browsers protect your customers, and accepting files.**

Each of these is needed by every route, so each is solved once, in one place, and every route uses it. When the same check is pasted into twenty handlers, one of the twenty will be different, and that one is the bug.

## Lessons

Each lesson adds a file to `api/`, the Mama Put orders API from [[backend/03-api-engineering/index|03. API Engineering]], with only Node's built-in modules, and a TypeScript lab that checks it. The lessons are written first and run later: each says so at the end until its lab has been run.

### Validation and DTOs

1. [[backend/08-cross-cutting/01-validation-and-dtos-1/index|01 — Validation and DTOs 1: Parse, Don't Validate]]: a parser that turns a body into a typed order or every reason it can't, the `" Jollof "` that a validator passes and prices at `NaN`, and what to do with fields you didn't ask for.
2. [[backend/08-cross-cutting/02-validation-and-dtos-2/index|02 — Validation and DTOs 2: DTOs, Mass Assignment and Leaks]]: a customer making herself an admin with ₦999,999 through a trusting update, a response leaking the password hash, and a new column that only the view keeps private.

### Settings and errors

3. [[backend/08-cross-cutting/03-configuration-and-secrets/index|03 — Configuration and Secrets: Settings Read Once, Keys Never Shown]]: a typed config that refuses to start instead of failing at the first payment, a log line with the passwords hidden, what to do when a key leaks, and flags past their removal date.
4. [[backend/08-cross-cutting/04-error-handling/index|04 — Error Handling: One Way Out for Every Failure]]: one handler for every route, stable error codes, a database that doesn't answer turned into a 503 in 300 ms, and a bug whose details reach the log but not the client, joined by a trace id.

### The browser's protections

5. [[backend/08-cross-cutting/05-security-headers-and-cors-1/index|05 — Security Headers and CORS 1: Headers and a Content Security Policy]]: the five headers every page needs, and three scripts under three policies showing why only a nonce stops an injected one.
6. [[backend/08-cross-cutting/06-security-headers-and-cors-2/index|06 — Security Headers and CORS 2: CORS and CSRF]]: a preflight allowed and refused, a forged order that runs despite CORS, reflecting `Origin` leaking a wallet, and `SameSite` cookies with a CSRF token.

### File uploads

7. [[backend/08-cross-cutting/07-file-uploads-1/index|07 — File Uploads 1: What the File Really Is]]: file signatures, four bad files an extension check lets in, a 64-byte image that needs 10 GB to open, and keys the server chooses.
8. [[backend/08-cross-cutting/08-file-uploads-2/index|08 — File Uploads 2: Signed URLs, Checking After, Serving Safely]]: uploads straight to storage with a signed URL that can't be altered, checking the stored file, and serving files so nothing in them runs.

Rate limiting and idempotency are needed by every feature too; they're taught in [[backend/03-api-engineering/index|03. API Engineering]]: [[backend/03-api-engineering/06-rate-limiting-1/index|Rate Limiting 1]] and [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries 1]].

## By the end you'll be able to

Parse every request at the edge and keep private fields in and out of the right places, start a server only with settings that are right, send every error out one way without leaking, set the headers and CORS rules a browser needs to protect customers, and accept files without trusting their names. Your `api/` folder will have `parse.ts`, `dto.ts`, `config.ts`, `errors.ts`, `headers.ts`, `cors.ts`, `csrf.ts`, `uploads.ts` and `signed.ts`, each with its tests.

## Covered elsewhere, on purpose

Some cross-cutting things have a better home, and this section links to them instead of repeating them:

1. **Caching**: [[backend/09-caching/index|09. Caching]].
2. **Logging and observability**: [[backend/14-production-engineering/01-observability-1/index|Observability 1]].
3. **Background jobs**: [[backend/10-messaging-and-async/index|10. Messaging and Async]].
4. **Authentication and authorization**: [[backend/07-auth/index|07. Auth]].
5. **Secret stores**: [[devops/06-secret-management/index|Secret management]].

## Related

- [[backend/frameworks/cross-language-recipes|Cross-language recipes]]: these ideas side by side in six stacks.
- [[cybersecurity/04-web-security/index|Web security]]: the attacks behind each defence.
- [[backend/index|Backend course]]

## About this section

- **Level:** intermediate.
- **Checked:** not run yet; each lesson says so at the end until its lab has been run.
