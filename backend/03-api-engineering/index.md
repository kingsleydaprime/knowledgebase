# 03. API Engineering

**This section is about designing the requests your backend accepts so they can change without breaking clients, be read in pages, be limited, and be safely sent twice.**

The contract between your backend and everything that calls it. Design decisions here are the hardest to reverse: you can refactor internals freely, but a published API shape is load-bearing for every client you don't control. Section 02 showed how requests travel; this one is about what they should look like.

## Lessons

Each lesson grows one folder, `api/`, into a small Mama Put orders API, with only Node's built-in modules.

### REST resources

1. [[backend/03-api-engineering/01-rest-resources-1/index|01 — REST Resources 1: Nouns, Methods and Status Codes]]: from a feature to resources and URLs, safe and idempotent methods, 201 with `Location` and 405 with `Allow`.
2. [[backend/03-api-engineering/02-rest-resources-2/index|02 — REST Resources 2: Errors a Client Can Act On]]: one error shape (`application/problem+json`), 400 vs 422 vs 404 vs 409, every bad field at once, and a 500 that keeps its secrets.

### Versioning

3. [[backend/03-api-engineering/03-versioning/index|03 — Versioning: Changing an API Without Breaking Its Clients]]: breaking vs safe changes, where the version goes, one order shown two ways, and retiring v1 with `Deprecation` and `Sunset`.

### Pagination

4. [[backend/03-api-engineering/04-pagination-1/index|04 — Pagination 1: Page Numbers, and How They Go Wrong]]: a fixed sort with a tie-breaker, `OFFSET` and `LIMIT`, how offset pages repeat and skip orders, and why deep pages get slow.
5. [[backend/03-api-engineering/05-pagination-2/index|05 — Pagination 2: Cursors That Hold Their Place]]: the "after this key" query and its index, opaque cursors, the `Link` header, and choosing between page numbers and cursors.

### Rate limiting

6. [[backend/03-api-engineering/06-rate-limiting-1/index|06 — Rate Limiting 1: Counting Requests, and Who They're From]]: fixed window, sliding log, sliding counter, token and leaky buckets on the same requests; what to key on; the real client address behind a load balancer; where limits belong.
7. [[backend/03-api-engineering/07-rate-limiting-2/index|07 — Rate Limiting 2: Building a Token Bucket That Holds Across Servers]]: a token bucket with no timer, 429 with `Retry-After` and `RateLimit-*`, why per-server limits multiply, and the read-then-write race fixed with one atomic step.

### Idempotency and retries

8. [[backend/03-api-engineering/08-idempotency-and-retries-1/index|08 — Idempotency and Retries 1: When You Can't Tell If It Happened]]: three outcomes, setting instead of adding, how idempotency keys work, what to retry, retries multiplying, and a circuit breaker.
9. [[backend/03-api-engineering/09-idempotency-and-retries-2/index|09 — Idempotency and Retries 2: Keys on the Server, Jitter on the Client]]: an idempotency-key store (replay, 409, 422, failed work), a retrying client with full jitter that honours `Retry-After`, and a lost answer that still makes one order.

Authentication and authorization have their own section, [[backend/07-auth/index|07. Auth]].

## By the end you'll be able to

By the end of this section you will be able to:

- design resources, URLs, methods and status codes, and return errors a client can act on;
- change an API without breaking its clients;
- paginate with page numbers or cursors, and know how each goes wrong;
- rate-limit with a token bucket that holds across servers;
- make retried requests safe with idempotency keys and jittered retries.

## Still to write

- **Contracts and documentation**: OpenAPI generated from code rather than maintained beside it.

Meanwhile, the material exists in interview form: [[concepts/interview/01-apis-auth-and-practices|APIs, Auth and Practices]] covers REST semantics, idempotency, and safe and idempotent methods with worked answers. GraphQL, gRPC and webhooks are compared in [[backend/02-networking-and-protocols/08-rest-graphql-and-grpc-1/index|REST, GraphQL and gRPC 1]] and [[backend/02-networking-and-protocols/09-rest-graphql-and-grpc-2/index|2]].

## Related

- [[cybersecurity/14-api-security/index|API security]]: the attacking-and-defending side of what you're building here.
- [[backend/index|Backend course]] · [[networking/11-http-evolution/index|HTTP evolution]]: what your API rides on.
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/025-api-design-and-documentation|API design and docs (Java)]]

## About this section

- **Level:** beginner to intermediate.
- **Checked:** the labs have been run; the numbers in the lessons are measured.
- **Not covered yet:** contracts and documentation (OpenAPI generated from code).
