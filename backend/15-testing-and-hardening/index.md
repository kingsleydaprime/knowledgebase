# 15. Testing and Hardening

How to check a backend works, holds up under load, and survives people doing strange things to it.

**Being rebuilt (2026-11-29):** this section will add load testing in different scenarios (smoke, average load, stress, spike, soak, breakpoint, WebSockets) and "break it on purpose" lessons for duplicate signups, expired reset links, double-clicked payments, dropped connections, oversized uploads, private data in logs, restoring a backup and more. Until then it has these three:

1. [[backend/15-testing-and-hardening/01-backend-best-practices/index|Backend Best Practices]] — **[Intermediate]** — layering, error handling, config, and the habits that hold up
2. [[backend/15-testing-and-hardening/02-testing-a-backend|Testing a Backend]] — **[Intermediate]** — real database vs fake, Testcontainers, test-data isolation, injecting the clock, the 401/403 cases everyone skips, and why suites go flaky
3. [[backend/15-testing-and-hardening/03-load-and-performance-testing|Load & Performance Testing]] — **[Intermediate]** — concurrency bugs, k6 vs Artillery, token pooling pattern, connection pools, and reading percentiles

## Related
- [[concepts/01-best-practices/index|Best Practices]] — the domain-neutral versions: clean code, PR structure, testing, documentation
- [[concepts/01-best-practices/03-testing-fundamentals/index|Testing Fundamentals]] — the pyramid and TDD, which note 02 above assumes rather than repeats
- [[backend/interview/index|Backend interview prep]]
