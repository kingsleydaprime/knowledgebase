# 03. API Engineering

**This section is about designing the requests your backend accepts so they can change without breaking clients, be read in pages, be limited, and be safely sent twice.**

The contract between your backend and everything that calls it. Design decisions here are the hardest to reverse: you can refactor internals freely, but a published API shape is load-bearing for every client you don't control. Section 02 showed how requests travel; this one is about what they should look like.

## Lessons

1. [[backend/03-api-engineering/01-apis-and-rest|01 — APIs and REST]]: resources, methods, status codes, and which parts of REST actually pay off.
2. **Versioning** (not written yet): URL vs header versioning, and retiring an old version without stranding clients.
3. **Pagination** (not written yet): cursor over offset, because offset breaks when rows are inserted and gets slower with depth.
4. [[backend/03-api-engineering/04-rate-limiting|04 — Rate Limiting]]: the four algorithms, what to key on, and why in-process limiting silently doesn't work.
5. [[backend/03-api-engineering/05-idempotency-and-retries|05 — Idempotency and Retries]]: a timeout doesn't tell you whether it happened; idempotency keys, backoff with jitter, circuit breakers.

Authentication and authorization have their own section, [[backend/07-auth/index|07. Auth]].

## Still to write

These are planned in the backend roadmap thread in `BUILD-PLAN.md`, and the lessons above will be brought to the course standard:

- **Errors and status codes**: a consistent error envelope (RFC 9457 `application/problem+json`), 400 vs 422, 401 vs 403. Taught for now in [[backend/08-cross-cutting/03-error-handling|Error Handling]].
- **Contracts and documentation**: OpenAPI generated from code rather than maintained beside it.

Meanwhile, the material exists in interview form: [[concepts/interview/01-apis-auth-and-practices|APIs, Auth and Practices]] covers REST semantics, idempotency, and safe and idempotent methods with worked answers. GraphQL, gRPC and webhooks are compared in [[backend/02-networking-and-protocols/08-rest-graphql-and-grpc-1/index|REST, GraphQL and gRPC 1]] and [[backend/02-networking-and-protocols/09-rest-graphql-and-grpc-2/index|2]].

## Related

- [[cybersecurity/14-api-security/index|API security]]: the attacking-and-defending side of what you're building here.
- [[backend/index|Backend course]] · [[networking/11-http-evolution/index|HTTP evolution]]: what your API rides on.
- [[backend/frameworks/spring-boot/03-api-design-and-documentation|API design and docs (Java)]]
