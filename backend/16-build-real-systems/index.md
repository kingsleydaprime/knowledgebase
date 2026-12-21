# 16. Build Real Systems

**This section is about putting the whole course to work: five systems designed from the requirements up, each one a Mama Put feature, each using ideas from several earlier sections together, and each with a working core you build and measure.**

## Lessons

Every lesson follows the same shape: what the system must do, how much it must handle, its API and data model, a picture of the design, a lab that builds the core and measures the property that matters most, the ways it fails, and where each part of the course comes in. The designs are language-neutral; the labs are TypeScript, against a throwaway PostgreSQL where needed. The framework subjects build each one again as a Mama Put feature. The lessons are written first and run later: each says so at the end until its lab has been run.

1. [[backend/16-build-real-systems/01-a-url-shortener/index|01 — A URL Shortener: Short Links for the Menu]]: short links for Mama Put's menu: codes from a sequence that never collide, redirects served from a cache sized by how skewed clicks are, and clicks counted in memory and written once a second.
2. [[backend/16-build-real-systems/02-payment-processing/index|02 — Payment Processing: A Ledger That Always Balances]]: a payment state machine that only moves forward, provider webhooks verified and applied once even when they arrive twice or out of order, a double-entry ledger that adds up to zero, and reconciling with the provider's report.
3. [[backend/16-build-real-systems/03-a-notification-platform/index|03 — A Notification Platform: The Right Message, Once, at the Right Time]]: order texts, emails and push, with preferences, quiet hours in Lagos time, deduplication, a daily promo cap, and failing over to a second SMS provider.
4. [[backend/16-build-real-systems/04-a-distributed-job-scheduler/index|04 — A Distributed Job Scheduler: Once per Slot, However Many Copies]]: timed jobs that run once per slot across three copies, through a row lock and a unique index; one catch-up run after an outage; and leases that stop a slow or dead run overlapping the next.
5. [[backend/16-build-real-systems/05-a-real-time-messaging-system/index|05 — A Real-Time Messaging System: Live Order Chat Across Servers]]: live order chat across two servers with PostgreSQL's `LISTEN`/`NOTIFY` between them, one order for every phone from per-chat sequence numbers, resends stored once, and a reconnecting phone getting what it missed.

## By the end you'll be able to

By the end of this section you will be able to:

- design a system from its requirements, load, API and data model;
- build and measure the core of a URL shortener, a payment ledger, a notification platform, a job scheduler and a real-time chat;
- say which earlier section each part of a design comes from.

## Go deeper elsewhere

- [[architecture/05-case-studies/01-designing-real-systems|Designing Real Systems]] in the Architecture subject: more case studies, and how to run a design discussion.
- [[architecture/system-design-reference|System design reference]]: numbers and patterns to reach for.

## Related
- [[backend/index|Backend course]]

## About this section

- **Level:** intermediate.
- **Checked:** not run yet; each lesson says so at the end until its lab has been run.
