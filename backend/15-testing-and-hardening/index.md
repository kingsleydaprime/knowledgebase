# 15. Testing and Hardening

**This section is about proving the backend works before customers find out: tests against the real database, load tests that find where it breaks and how, and deliberately doing every strange thing real users do, to accounts, inputs, payments and the network.**

## Lessons

Each lesson from 02 tests the Mama Put server built across the course, with a TypeScript lab against a throwaway PostgreSQL where a lesson needs one, so every duplicate account, lost payment and slow page in a lesson is measured. The lessons are written first and run later: each says so at the end until its lab has been run.

### Habits

1. [[backend/15-testing-and-hardening/01-backend-best-practices/index|01 — Backend Best Practices — Errors, Validation, Logging, Rate Limits, Idempotency]]: errors, validation, logging, rate limits and idempotency, in one payments endpoint.

### Testing a backend

2. [[backend/15-testing-and-hardening/02-testing-a-backend/index|02 — Testing a Backend 1: The Real Database, Not a Fake]]: a fake repository passing a test PostgreSQL fails (`sum()` as a string), a duplicate email only the real index refuses, and 200 tests isolated by truncation or rollback.
4. [[backend/15-testing-and-hardening/04-testing-a-backend-2/index|04 — Testing a Backend 2: Time, Auth and Flaky Tests]]: an injected clock testing a reset link to the second, a UTC "today" wrong for an hour each Lagos night, and the 401/403 matrix catching a leak.

### Load testing

3. [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|03 — Load Testing 1: Smoke, Average Load and How to Measure]]: a load generator written by hand, smoke and average-load tests, and 4 closed-model users reporting 80 ms where an open-model crowd sees seconds.
5. [[backend/15-testing-and-hardening/05-load-testing-2/index|05 — Load Testing 2: Stress, Spikes and the Breakpoint]]: stress steps showing the cliff at capacity, a breakpoint ramp, and a spike that queueing takes seconds to recover from and shedding recovers from at once.
6. [[backend/15-testing-and-hardening/06-load-testing-3/index|06 — Load Testing 3: Soaks, Token Pools and WebSockets]]: a token pool against logging in each time, a 60-second soak showing a leak a 10-second test can't, and 500 WebSockets receiving one broadcast.

### Breaking it on purpose

7. [[backend/15-testing-and-hardening/07-breaking-it-accounts-1/index|07 — Breaking It: Accounts 1, Signups, Guesses and Reset Links]]: 10 simultaneous signups making 10 accounts until a unique index decides, a lockout after 5 guesses that hides which emails exist, and reset links that are capped, hashed, replaced and short-lived.
8. [[backend/15-testing-and-hardening/08-breaking-it-accounts-2/index|08 — Breaking It: Accounts 2, Sessions That Should End]]: signed-out pages, `no-store` against the back button, a signed token still working after logout where a stored session stops, and sessions ended by a new password or deletion.
9. [[backend/15-testing-and-hardening/09-breaking-it-input/index|09 — Breaking It: Input, Forms, Files and Links]]: eleven strange inputs against a trusting and a careful API: empty forms, huge text, an HTML "photo", a 20 MB upload, a `javascript:` link, a bad id and an empty list.
10. [[backend/15-testing-and-hardening/10-breaking-it-money-and-flaky-networks/index|10 — Breaking It: Money and Flaky Networks]]: a double tap charging twice until an idempotency key, a refresh mid-payment, a dropped connection that must not abandon a charge, and slow headers cut off.
11. [[backend/15-testing-and-hardening/11-breaking-it-operations/index|11 — Breaking It: Operations, Emails, Errors, Private Data and Backups]]: receipts surviving a mail outage, errors answered with only an id, an allowlist keeping the password hash out, and a backup restored and checked.

The four checks that belong to the browser (a small phone, keyboard only, images off, other browsers) are taught in the frontend subject's [[frontend/07-practices/05-the-four-ui-checks-1|The Four UI Checks 1]].

## By the end you'll be able to

By the end of this section you will be able to:

- apply the backend best practices for errors, validation, logging, rate limits and idempotency;
- test against a real database, and control time, auth and flaky tests;
- run smoke, load, stress, spike and soak tests and find the breakpoint;
- break the backend on purpose through accounts, sessions, input, money, flaky networks and operations.

## Related
- [[concepts/01-best-practices/index|Best Practices]] — the domain-neutral versions: clean code, PR structure, testing, documentation
- [[concepts/01-best-practices/03-testing-fundamentals/index|Testing Fundamentals]] — the pyramid and TDD, which note 02 above assumes rather than repeats
- [[backend/interview/index|Backend interview prep]]

## About this section

- **Level:** intermediate.
- **Checked:** 10 of the 11 lessons' labs have not been run yet; each says so at the end.
