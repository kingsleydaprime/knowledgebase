# Labs

This folder holds the **tools**; the labs themselves live beside their lessons. Every worked example marked "verified" in a lesson is real files, with tests, so it can be re-run whenever Node, Python or a library changes, and so a lesson can't quietly drift away from code that works.

## Running them

From the vault root:

```bash
python3 labs/run.py                    # every lab
python3 labs/run.py layers-1/typescript solid-principles/javascript   # just these
python3 labs/run.py --drift-only       # only check lessons still match the lab files (fast, offline)
```

A lab **fails** if any of its commands exits non-zero, **or** if a file it lists under `embedded` no longer appears word for word in its lesson. If you edit a code block in a lesson, edit the lab file too (or the other way round), then run the lab.

## Requirements

- **Node 23.6 or later** for the JavaScript and TypeScript labs. They use the built-in test runner (`node --test`) and run `.ts` files directly by stripping types, so they can't use TypeScript features that generate code: parameter properties (`constructor(private x: T)`) and enums. `transactional-outbox` uses `node:sqlite`, built in since Node 22.5. Checked with Node 26.
- **npm** for `layer-vs-feature-eslint`. The first run does `npm ci`; `node_modules/` is git-ignored.
- **Go, a JDK, Rust (cargo), GCC and CMake** for the five compiled-language layer-vs-feature labs. Checked with Go 1.26, Java 21, Rust 1.96, GCC 16 and CMake 4.3.
- **Java labs with libraries** (Jackson, jmustache, the schema generator) don't use Maven or Gradle: their `check.sh` downloads the jars once from Maven Central into `~/.cache/knowledgebase-labs/jars`, so the first run needs a network connection.
- **PostgreSQL 16 or later** (`initdb`, `pg_ctl`) for the database labs: `labs/shared/with-postgres.sh` beside each lesson starts a throwaway cluster in a temporary folder, on a socket and a random port of 127.0.0.1, and deletes it afterwards. Checked with PostgreSQL 18.6.
- **Podman** (or Docker) for C# labs: they run inside the official .NET SDK image, so .NET doesn't need installing. The first run downloads the image, about 1 GB.
- **uv** for the Python labs. Each command declares its own packages (`uv run --no-project --with django ...`), so there is no virtualenv to manage. The first run needs a network connection to fetch them.

## Adding a lab

1. Turn the lesson into a folder if it isn't one (`<lesson>.md` → `<lesson>/index.md`, fixing links to it), then put the code and its tests in `<lesson>/labs/<language>/`.
2. Add a `lab.json`:

```json
{
  "lesson": "path/to/the-lesson.md",
  "run": [["node", "--test"]],
  "embedded": ["the-file-shown-in-the-lesson.ts"]
}
```

`setup` (optional) runs once when `node_modules/` is missing. List under `embedded` only files the lesson shows **in full**; fragments and helper files stay out.

3. In the lesson, next to the "Run it" step, add: **Lab:** these files are in `labs/<language>/` beside this lesson. From the vault root, `python3 labs/run.py <lesson>/<language>` runs them and checks this page still shows the same code.
4. Run `python3 labs/run.py <name>`.

## Labs not run yet

Lessons are written first and run later ([[COURSE-STANDARD#8. Hands-on by default: the learner does the thing|course standard §8, item 5]]). Each lab below was written but hasn't been run, and its lesson has a "**Not run yet**" line under "About this lesson". To clear one: run it, fix whatever the run shows to be wrong in the lab, the lesson and its pictures, put the real outputs in, then delete the lesson's "Not run yet" line and its row here.

| Lesson | Command, from the vault root | Needs |
|---|---|---|
| [[backend/01-foundations/01-what-a-backend-is/index\|What a Backend Is]] | `python3 labs/run.py what-a-backend-is/typescript` | nothing |
| [[backend/01-foundations/02-http-servers/index\|HTTP Servers]] | `python3 labs/run.py http-servers/typescript` | nothing |
| [[backend/01-foundations/03-the-request-lifecycle-1/index\|The Request Lifecycle 1]] | `python3 labs/run.py the-request-lifecycle-1/typescript` | nothing |
| [[backend/01-foundations/04-the-request-lifecycle-2/index\|The Request Lifecycle 2]] | `python3 labs/run.py the-request-lifecycle-2/typescript` | nothing |
| [[backend/01-foundations/05-the-request-lifecycle-3/index\|The Request Lifecycle 3]] | `python3 labs/run.py the-request-lifecycle-3/typescript` | nothing |
| [[backend/01-foundations/06-runtime-and-concurrency-models-1/index\|Runtime and Concurrency Models 1]] | `python3 labs/run.py runtime-and-concurrency-models-1/typescript` | nothing |
| [[backend/01-foundations/07-runtime-and-concurrency-models-2/index\|Runtime and Concurrency Models 2]] | `python3 labs/run.py runtime-and-concurrency-models-2/typescript` | nothing; timing tests with wide margins, starts a child process |
| [[backend/01-foundations/08-runtime-and-concurrency-models-3/index\|Runtime and Concurrency Models 3]] | `python3 labs/run.py runtime-and-concurrency-models-3/typescript` | nothing; timing tests, starts child processes |
| [[backend/01-foundations/09-runtime-and-concurrency-models-4/index\|Runtime and Concurrency Models 4]] | `python3 labs/run.py runtime-and-concurrency-models-4/typescript` | nothing; timing tests with wide margins |
| [[backend/08-cross-cutting/01-validation-and-dtos-1/index\|Validation and DTOs 1]] | `python3 labs/run.py validation-and-dtos-1/typescript` | nothing |
| [[backend/08-cross-cutting/02-validation-and-dtos-2/index\|Validation and DTOs 2]] | `python3 labs/run.py validation-and-dtos-2/typescript` | nothing |
| [[backend/08-cross-cutting/03-configuration-and-secrets/index\|Configuration and Secrets]] | `python3 labs/run.py configuration-and-secrets/typescript` | nothing |
| [[backend/08-cross-cutting/04-error-handling/index\|Error Handling]] | `python3 labs/run.py error-handling/typescript` | nothing |
| [[backend/08-cross-cutting/05-security-headers-and-cors-1/index\|Security Headers and CORS 1]] | `python3 labs/run.py security-headers-and-cors-1/typescript` | nothing |
| [[backend/08-cross-cutting/06-security-headers-and-cors-2/index\|Security Headers and CORS 2]] | `python3 labs/run.py security-headers-and-cors-2/typescript` | nothing |
| [[backend/08-cross-cutting/07-file-uploads-1/index\|File Uploads 1]] | `python3 labs/run.py file-uploads-1/typescript` | nothing |
| [[backend/08-cross-cutting/08-file-uploads-2/index\|File Uploads 2]] | `python3 labs/run.py file-uploads-2/typescript` | nothing |
| [[backend/07-auth/01-authentication-1/index\|Authentication 1]] | `python3 labs/run.py authentication-1/typescript` | nothing |
| [[backend/07-auth/02-authentication-2/index\|Authentication 2]] | `python3 labs/run.py authentication-2/typescript` | nothing |
| [[backend/07-auth/03-authentication-3/index\|Authentication 3]] | `python3 labs/run.py authentication-3/typescript` | nothing |
| [[backend/07-auth/04-authentication-4/index\|Authentication 4]] | `python3 labs/run.py authentication-4/typescript` | nothing |
| [[backend/07-auth/05-authorization-1/index\|Authorization 1]] | `python3 labs/run.py authorization-1/typescript` | nothing |
| [[backend/07-auth/06-authorization-2/index\|Authorization 2]] | `python3 labs/run.py authorization-2/typescript` | nothing |
| [[backend/07-auth/07-oauth-1/index\|OAuth 1]] | `python3 labs/run.py oauth-1/typescript` | nothing |
| [[backend/07-auth/08-oauth-2/index\|OAuth 2]] | `python3 labs/run.py oauth-2/typescript` | nothing |
| [[backend/07-auth/09-oauth-3/index\|OAuth 3]] | `python3 labs/run.py oauth-3/typescript` | nothing |
| [[backend/04-structuring-a-backend/01-layers-1/index\|Layers 1]] | `python3 labs/run.py layers-1/typescript` | nothing |
| [[backend/04-structuring-a-backend/02-layers-2/index\|Layers 2]] | `python3 labs/run.py layers-2/typescript` | nothing |
| [[backend/04-structuring-a-backend/03-organising-by-layer-vs-by-feature-1/index\|Organising by Layer vs by Feature 1]] | `python3 labs/run.py organising-by-layer-vs-by-feature-1/typescript` | nothing |
| [[backend/04-structuring-a-backend/07-dependency-injection-1/index\|Dependency Injection 1]] | `python3 labs/run.py dependency-injection-1/typescript` | nothing; the last test expects a refused connection |
| [[backend/04-structuring-a-backend/08-dependency-injection-2/index\|Dependency Injection 2]] | `python3 labs/run.py dependency-injection-2/typescript` | nothing |
| [[backend/04-structuring-a-backend/09-hexagonal-and-clean-architecture-1/index\|Hexagonal and Clean Architecture 1]] | `python3 labs/run.py hexagonal-and-clean-architecture-1/typescript` | nothing |
| [[backend/04-structuring-a-backend/11-modular-monolith-to-services-1/index\|Modular Monolith to Services 1]] | `python3 labs/run.py modular-monolith-to-services-1/typescript` | nothing |
| [[backend/10-messaging-and-async/03-rabbitmq-1/index\|RabbitMQ 1]] | `python3 labs/run.py rabbitmq-1/typescript` | RabbitMQ 4 in podman (`rabbitmq:4-alpine`, pulled) |
| [[backend/10-messaging-and-async/04-rabbitmq-2/index\|RabbitMQ 2]] | `python3 labs/run.py rabbitmq-2/typescript` | RabbitMQ 4 in podman (pulled); restarts the container |
| [[backend/10-messaging-and-async/05-kafka-1/index\|Kafka 1]] | `python3 labs/run.py kafka-1/typescript` | Kafka in podman (`apache/kafka-native:4.1.1`, pulled) |
| [[backend/10-messaging-and-async/06-kafka-2/index\|Kafka 2]] | `python3 labs/run.py kafka-2/typescript` | Kafka in podman (pulled); about 30 s for the dead-member step |
| [[backend/10-messaging-and-async/07-azure-service-bus/index\|Azure Service Bus]] | `python3 labs/run.py azure-service-bus/typescript` | the Service Bus emulator and SQL Server (about 2 GB of RAM, not pulled: ask first) |
| [[backend/10-messaging-and-async/08-dead-letter-queues-1/index\|Dead-Letter Queues 1]] | `python3 labs/run.py dead-letter-queues-1/typescript` | RabbitMQ 4 in podman (pulled) |
| [[backend/10-messaging-and-async/09-dead-letter-queues-2/index\|Dead-Letter Queues 2]] | `python3 labs/run.py dead-letter-queues-2/typescript` | Kafka in podman (pulled) |
| [[backend/11-system-design/01-horizontal-scaling-1/index\|Horizontal Scaling 1]] | `python3 labs/run.py horizontal-scaling-1/typescript` | nothing; at least 4 cores |
| [[backend/11-system-design/02-horizontal-scaling-2/index\|Horizontal Scaling 2]] | `python3 labs/run.py horizontal-scaling-2/typescript` | a local PostgreSQL and redis-server (as section 09) |
| [[backend/11-system-design/03-load-balancing-1/index\|Load Balancing 1]] | `python3 labs/run.py load-balancing-1/typescript` | nothing |
| [[backend/11-system-design/04-load-balancing-2/index\|Load Balancing 2]] | `python3 labs/run.py load-balancing-2/typescript` | nothing |
| [[backend/11-system-design/05-service-discovery/index\|Service Discovery]] | `python3 labs/run.py service-discovery/typescript` | a local PostgreSQL and redis-server (as section 09) |
| [[backend/11-system-design/06-cqrs-1/index\|CQRS 1]] | `python3 labs/run.py cqrs-1/typescript` | a local PostgreSQL |
| [[backend/11-system-design/07-cqrs-2/index\|CQRS 2]] | `python3 labs/run.py cqrs-2/typescript` | a local PostgreSQL |
| [[backend/11-system-design/08-event-driven-architecture-1/index\|Event-Driven Architecture 1]] | `python3 labs/run.py event-driven-architecture-1/typescript` | a local PostgreSQL |
| [[backend/11-system-design/09-event-driven-architecture-2/index\|Event-Driven Architecture 2]] | `python3 labs/run.py event-driven-architecture-2/typescript` | a local PostgreSQL |
| [[backend/12-microservices/01-service-boundaries-1/index\|Service Boundaries 1]] | `python3 labs/run.py service-boundaries-1/typescript` | a local PostgreSQL |
| [[backend/12-microservices/02-service-boundaries-2/index\|Service Boundaries 2]] | `python3 labs/run.py service-boundaries-2/typescript` | nothing |
| [[backend/12-microservices/03-the-outbox-1/index\|The Outbox 1]] | `python3 labs/run.py the-outbox-1/typescript` | a local PostgreSQL |
| [[backend/12-microservices/04-the-outbox-2/index\|The Outbox 2]] | `python3 labs/run.py the-outbox-2/typescript` | a local PostgreSQL |
| [[backend/12-microservices/05-distributed-transactions/index\|Distributed Transactions]] | `python3 labs/run.py distributed-transactions/typescript` | a local PostgreSQL (the lab turns on prepared transactions) |
| [[backend/12-microservices/06-sagas-1/index\|Sagas 1]] | `python3 labs/run.py sagas-1/typescript` | a local PostgreSQL |
| [[backend/12-microservices/07-sagas-2/index\|Sagas 2]] | `python3 labs/run.py sagas-2/typescript` | a local PostgreSQL |
| [[backend/12-microservices/08-api-gateways/index\|API Gateways]] | `python3 labs/run.py api-gateways/typescript` | nothing |
| [[backend/13-cloud-and-infrastructure/01-containers-1/index\|Containers 1]] | `python3 labs/run.py containers-1/typescript` | podman; pulls node:24 (about 1.1 GB) and node:24-alpine: ask first |
| [[backend/13-cloud-and-infrastructure/02-containers-2/index\|Containers 2]] | `python3 labs/run.py containers-2/typescript` | podman; node:24-alpine |
| [[backend/13-cloud-and-infrastructure/03-kubernetes-1/index\|Kubernetes 1]] | `python3 labs/run.py kubernetes-1/typescript` | kind and kubectl (not installed); kindest/node image, about 1 GB; about 1.5 GB of free memory |
| [[backend/13-cloud-and-infrastructure/04-kubernetes-2/index\|Kubernetes 2]] | `python3 labs/run.py kubernetes-2/typescript` | kind and kubectl (not installed); as above |
| [[backend/13-cloud-and-infrastructure/05-infrastructure-as-code/index\|Infrastructure as Code]] | `python3 labs/run.py infrastructure-as-code/typescript` | Terraform (not installed); podman socket (`systemctl --user start podman.socket`) |
| [[backend/13-cloud-and-infrastructure/06-ci-cd-1/index\|CI/CD 1]] | `python3 labs/run.py ci-cd-1/typescript` | a local PostgreSQL |
| [[backend/13-cloud-and-infrastructure/07-ci-cd-2/index\|CI/CD 2]] | `python3 labs/run.py ci-cd-2/typescript` | a local PostgreSQL |
| [[backend/14-production-engineering/01-observability-1/index\|Observability 1]] | `python3 labs/run.py observability-1/typescript` | nothing |
| [[backend/14-production-engineering/02-observability-2/index\|Observability 2]] | `python3 labs/run.py observability-2/typescript` | nothing |
| [[backend/14-production-engineering/03-distributed-tracing/index\|Distributed Tracing]] | `python3 labs/run.py distributed-tracing/typescript` | nothing |
| [[backend/14-production-engineering/04-slos-and-slis/index\|SLOs and SLIs]] | `python3 labs/run.py slos-and-slis/typescript` | nothing |
| [[backend/14-production-engineering/05-chaos-testing/index\|Chaos Testing]] | `python3 labs/run.py chaos-testing/typescript` | nothing |
| [[backend/14-production-engineering/06-profiling/index\|Profiling]] | `python3 labs/run.py profiling/typescript` | nothing |
| [[backend/15-testing-and-hardening/02-testing-a-backend/index\|Testing a Backend 1]] | `python3 labs/run.py testing-a-backend/typescript` | a local PostgreSQL |
| [[backend/15-testing-and-hardening/03-load-and-performance-testing/index\|Load Testing 1]] | `python3 labs/run.py load-and-performance-testing/typescript` | nothing; about 40 seconds |
| [[backend/15-testing-and-hardening/04-testing-a-backend-2/index\|Testing a Backend 2]] | `python3 labs/run.py testing-a-backend-2/typescript` | nothing |
| [[backend/15-testing-and-hardening/05-load-testing-2/index\|Load Testing 2]] | `python3 labs/run.py load-testing-2/typescript` | nothing; about a minute |
| [[backend/15-testing-and-hardening/06-load-testing-3/index\|Load Testing 3]] | `python3 labs/run.py load-testing-3/typescript` | the `ws` package; about two minutes |
| [[backend/15-testing-and-hardening/07-breaking-it-accounts-1/index\|Breaking It]] | `python3 labs/run.py breaking-it-accounts-1/typescript` | a local PostgreSQL |
| [[backend/15-testing-and-hardening/08-breaking-it-accounts-2/index\|Breaking It]] | `python3 labs/run.py breaking-it-accounts-2/typescript` | a local PostgreSQL |
| [[backend/15-testing-and-hardening/09-breaking-it-input/index\|Breaking It]] | `python3 labs/run.py breaking-it-input/typescript` | nothing |
| [[backend/15-testing-and-hardening/10-breaking-it-money-and-flaky-networks/index\|Breaking It]] | `python3 labs/run.py breaking-it-money-and-flaky-networks/typescript` | a local PostgreSQL |
| [[backend/15-testing-and-hardening/11-breaking-it-operations/index\|Breaking It]] | `python3 labs/run.py breaking-it-operations/typescript` | a local PostgreSQL and its client tools |
| [[backend/16-build-real-systems/01-a-url-shortener/index\|A URL Shortener]] | `python3 labs/run.py a-url-shortener/typescript` | a local PostgreSQL |
| [[backend/16-build-real-systems/02-payment-processing/index\|Payment Processing]] | `python3 labs/run.py payment-processing/typescript` | a local PostgreSQL |
| [[backend/16-build-real-systems/03-a-notification-platform/index\|A Notification Platform]] | `python3 labs/run.py a-notification-platform/typescript` | nothing |
| [[backend/16-build-real-systems/04-a-distributed-job-scheduler/index\|A Distributed Job Scheduler]] | `python3 labs/run.py a-distributed-job-scheduler/typescript` | a local PostgreSQL |
| [[backend/16-build-real-systems/05-a-real-time-messaging-system/index\|A Real-Time Messaging System]] | `python3 labs/run.py a-real-time-messaging-system/typescript` | a local PostgreSQL |
| [[backend/frameworks/express/02-the-core-backend/013a-do-you-need-an-orm\|Optional 013a (Express): Do You Need an ORM?]] | follow it by hand in your Mama Put project after 013; its Practice is an audit of your own `pg` repositories | nothing beyond the finished 013 project |
| [[backend/frameworks/express/02-the-core-backend/013b-prisma-1-the-menu-repository\|Optional 013b (Express): Prisma 1]] | follow the lesson's steps in your Mama Put project after 013, then remove its Not run yet line | Node 23.6+, the Docker PostgreSQL from lesson 001, network for npm (`prisma`, `@prisma/adapter-pg`) |
| [[backend/frameworks/express/02-the-core-backend/013c-prisma-2-orders-relations-and-raw-sql\|Optional 013c (Express): Prisma 2]] | follow the lesson's steps in your Mama Put project after 013b, then remove its Not run yet line | as 013b; the race and query-count checks want the dev query log on |
| [[backend/frameworks/express/02-the-core-backend/013d-drizzle-1-the-menu-repository\|Optional 013d (Express): Drizzle 1]] | follow the lesson's steps in your Mama Put project after 013, then remove its Not run yet line | Node 23.6+, the Docker PostgreSQL from lesson 001, network for npm (`drizzle-orm`, `drizzle-kit`) |
| [[backend/frameworks/express/02-the-core-backend/013e-drizzle-2-orders-joins-and-raw-sql\|Optional 013e (Express): Drizzle 2]] | follow the lesson's steps in your Mama Put project after 013d, then remove its Not run yet line | as 013d |
| [[backend/frameworks/net-http/02-the-core-backend/013a-do-you-need-an-orm\|Optional 013a (net/http): Do You Need an ORM?]] | follow it by hand in your Mama Put project after 013; its Practice is an audit of your own pgx stores | nothing beyond the finished 013 project |
| [[backend/frameworks/net-http/02-the-core-backend/013b-gorm-1-the-menu-store\|Optional 013b (net/http): GORM 1]] | follow the lesson's steps in your Mama Put project after 013, then remove its Not run yet line | Go 1.24+, the Docker PostgreSQL from lesson 011, network for Go modules (`gorm.io/gorm`, `gorm.io/driver/postgres`) |
| [[backend/frameworks/net-http/02-the-core-backend/013c-gorm-2-orders-preload-and-raw-sql\|Optional 013c (net/http): GORM 2]] | follow the lesson's steps in your Mama Put project after 013b, then remove its Not run yet line | as 013b; the counts want GORM's Info SQL logger on |
| [[backend/frameworks/net-http/02-the-core-backend/013d-sqlc-1-dish-queries\|Optional 013d (net/http): sqlc 1]] | follow the lesson's steps in your Mama Put project after 013, then remove its Not run yet line | Go 1.24+, the sqlc binary, the Docker PostgreSQL from lesson 011 |
| [[backend/frameworks/net-http/02-the-core-backend/013e-sqlc-2-orders-and-the-last-plate\|Optional 013e (net/http): sqlc 2]] | follow the lesson's steps in your Mama Put project after 013d, then remove its Not run yet line | as 013d |
| [[backend/frameworks/nestjs/02-the-core-backend/012-data-with-postgres-1\|Data with PostgreSQL 1 (NestJS)]] | follow the lesson's steps in your Mama Put project after 011, then remove its Not run yet line | Node (Nest starter, with ts-node), the Docker PostgreSQL (`postgres:17`), network for npm (`pg`, `@types/pg`) |
| [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2\|Data with PostgreSQL 2 (NestJS)]] | follow the lesson's steps in your Mama Put project after 012, then remove its Not run yet line | as 012 |
| [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3\|Data with PostgreSQL 3 (NestJS)]] | follow the lesson's steps in your Mama Put project after 013, then remove its Not run yet line | as 012; the race check wants the dev server running |
| [[backend/frameworks/nestjs/02-the-core-backend/014a-do-you-need-an-orm\|Optional 014a (NestJS): Do You Need an ORM?]] | follow it by hand in your Mama Put project after 014; its Practice is an audit of your own `pg` repositories | nothing beyond the finished 014 project |
| [[backend/frameworks/nestjs/02-the-core-backend/014b-prisma-1-the-menu-repository\|Optional 014b (NestJS): Prisma 1]] | follow the lesson's steps in your Mama Put project after 014, then remove its Not run yet line | Node (Nest starter), the Docker PostgreSQL from lesson 012, network for npm (`prisma`, `@prisma/adapter-pg`) |
| [[backend/frameworks/nestjs/02-the-core-backend/014c-prisma-2-orders-relations-and-raw-sql\|Optional 014c (NestJS): Prisma 2]] | follow the lesson's steps in your Mama Put project after 014b, then remove its Not run yet line | as 014b; the race and query-count checks want the dev query log on |
| [[backend/frameworks/nestjs/02-the-core-backend/014d-drizzle-1-the-menu-repository\|Optional 014d (NestJS): Drizzle 1]] | follow the lesson's steps in your Mama Put project after 014, then remove its Not run yet line | Node (Nest starter), the Docker PostgreSQL from lesson 012, network for npm (`drizzle-orm`, `drizzle-kit`) |
| [[backend/frameworks/nestjs/02-the-core-backend/014e-drizzle-2-orders-joins-and-raw-sql\|Optional 014e (NestJS): Drizzle 2]] | follow the lesson's steps in your Mama Put project after 014d, then remove its Not run yet line | as 014d |
| [[machine-learning/02-python-and-data-tools/01-python-for-data/index\|Python for Data]] | `python3 labs/run.py python-for-data` | nothing beyond Python |
| [[machine-learning/02-python-and-data-tools/02-numpy-1/index\|NumPy 1]] | `python3 labs/run.py numpy-1` | uv (installs NumPy); prints a timing, so its last line differs per machine |
| [[machine-learning/02-python-and-data-tools/03-numpy-2/index\|NumPy 2]] | `python3 labs/run.py numpy-2` | uv (installs NumPy) |
| [[machine-learning/02-python-and-data-tools/04-pandas-1/index\|pandas 1]] | `python3 labs/run.py pandas-1` | uv (installs pandas); pandas 3 prints `str` where the lesson shows `object` |
| [[machine-learning/02-python-and-data-tools/05-pandas-2/index\|pandas 2]] | `python3 labs/run.py pandas-2` | uv (installs pandas) |
| [[machine-learning/02-python-and-data-tools/06-pandas-3/index\|pandas 3]] | `python3 labs/run.py pandas-3` | uv (installs pandas); prints a timing |
| [[machine-learning/02-python-and-data-tools/07-visualisation-1/index\|Visualisation 1]] | `python3 labs/run.py visualisation-1` | uv (installs pandas, matplotlib); check the two saved PNGs by eye |
| [[machine-learning/02-python-and-data-tools/08-visualisation-2/index\|Visualisation 2]] | `python3 labs/run.py visualisation-2` | uv (installs pandas, seaborn); check plots/eda.png by eye |
| [[research/10-figures-tables-and-presenting-data\|Figures, Tables and Presenting Data]] | `python3 labs/run.py weather-figures` | uv (installs matplotlib); look at the two saved figures by eye |
| [[git/01-how-git-works\|How Git Actually Works]] | follow the Steps by hand in `~/git-practice`; outputs differ only in hashes and dates | git 2.35+ |
| [[git/02-configuration-and-setup\|Configuration and Setup]] | follow the Steps by hand in `~/git-practice`; outputs differ only in hashes and dates | git 2.35+ |
| [[git/03-the-three-trees\|The Three Trees — Working Directory, Index, HEAD]] | follow the Steps by hand in `~/git-practice`; outputs differ only in hashes and dates | git 2.35+ |
| [[git/04-branching\|Branching]] | follow the Steps by hand in `~/git-practice`; outputs differ only in hashes and dates | git 2.35+ |
| [[git/05-merging\|Merging]] | follow the Steps by hand in `~/git-practice` (uses `make-conflict.sh`); outputs differ only in hashes and dates | git 2.35+ |
| [[git/06-rebasing\|Rebasing]] | follow the Steps by hand in `~/git-practice` (uses `make-messy-branch.sh`); outputs differ only in hashes and dates | git 2.35+ |
| [[git/07-merge-vs-rebase\|Merge vs Rebase — When to Use Which]] | follow the Steps by hand in `~/git-practice`; outputs differ only in hashes and dates | git 2.35+ |
| [[git/08-remotes-and-collaboration\|Remotes and Collaboration]] | follow the Steps by hand in `~/git-practice`; outputs differ only in hashes and dates | git 2.35+ |
| [[git/09-investigating-history\|Investigating History]] | follow the Steps by hand in `~/git-practice` (uses `make-bisect.sh`); outputs differ only in hashes and dates | git 2.35+ |
| [[git/10-undoing-things\|Undoing Things]] | follow the Steps by hand in `~/git-practice` (uses `make-drill.sh`); outputs differ only in hashes and dates | git 2.35+ |
| [[git/11-tags-and-versioning\|Tags and Versioning]] | follow the Steps by hand in `~/git-practice`; outputs differ only in hashes and dates | git 2.35+ |
| [[git/12-conventions-and-hygiene\|Conventions and Hygiene]] | follow the Steps by hand in `~/git-practice`; outputs differ only in hashes and dates | git 2.35+ |
| [[git/13-branching-strategies\|Branching Strategies]] | follow the Steps by hand in `~/git-practice`; outputs differ only in hashes and dates | git 2.35+ |
| [[git/14-github-and-ci\|GitHub as a Platform, and Git in CI]] | follow the Steps by hand in `~/git-practice`; outputs differ only in hashes and dates | a GitHub account |
| [[git/15-the-github-cli\|The GitHub CLI (`gh`)]] | follow the Steps by hand in `~/git-practice`; outputs differ only in hashes and dates | GitHub account, `gh` |
| [[git/16-power-tools\|Power Tools]] | follow the Steps by hand in `~/git-practice`; outputs differ only in hashes and dates | GitHub account, `gh` |
| [[git/17-hooks-and-signing\|Hooks and Signing]] | follow the Steps by hand in `~/git-practice`; outputs differ only in hashes and dates | GitHub account, `gh`, an SSH key |
| [[game-development/libraries/canvas-threejs/18-shipping-rooftop-runner\|Rooftop Runner in the browser]] (lessons 01, 02, 18 and every "Done when" you play) | in `workspace/rooftop-runner/`: `npm create vite@latest` set-up as lesson 01, copy `src/`, `levels/`, `public/`, then `npm run dev`, then `npm run build && npm run preview` | build verified 2026-12-12 (run queue); still to do: play it in a browser; the itch.io upload needs an account |
| [[game-development/libraries/canvas-threejs/30-shipping-market-maze\|Market Maze in the browser]] (lessons 19, 26, 29, 30 and every "Done when" you play) | in `workspace/market-maze/`: `npm create vite@latest` set-up as lesson 19 with `three@0.170.0` and `@dimforge/rapier3d-compat@0.14.0`, copy `src/`, then `npm run dev`, then `npm run build && npm run preview`; check the whole `main.ts` in lesson 30 compiles | build verified 2026-12-12 (run queue); still to do: play it in a browser, ideally on a phone too; the itch.io upload needs an account |
| [[game-development/engines/godot/01-installing-and-setting-up-godot\|Godot: Installing and Setting Up (01)]] | in the Godot editor, project `workspace/rooftop-runner-godot/`: download Godot 4.3+ standard build, make the project (Compatibility renderer, 640×352), install export templates, F5 the empty scene | Godot 4.3+ standard build; export templates download |
| [[game-development/engines/godot/02-your-first-scene\|Godot: Your First Scene (02)]] | continue that project: Sky + Ada ColorRects at (38, 228), `ada.gd` prints in `_ready()`; F5, check Output | Godot editor (same project) |
| [[game-development/engines/godot/03-nodes-scenes-and-the-game-loop\|Godot: Nodes, Scenes and the Game Loop (03)]] | create `player.tscn` (CharacterBody2D + Body), `player.gd` walks right in `_physics_process`; instance in Main at (48, 242); F5/F6 | Godot editor |
| [[game-development/engines/godot/04-input-and-running\|Godot: Input and Running (04)]] | add CollisionShape2D 20×28, `move_left`/`move_right` actions, velocity + `move_and_slide()` script; F5, run with A/D and arrows | Godot editor |
| [[game-development/engines/godot/05-jumping-that-feels-good\|Godot: Jumping That Feels Good (05)]] | add `jump` action (Space), temporary TestFloor StaticBody2D, gravity/coyote/buffer/jump-cut script; F5: held jump ≈101.7px, tap lower, edge coyote and landing buffer both fire | Godot editor |
| [[game-development/engines/godot/06-the-level-as-a-tilemap\|Godot: The Level as a TileMap (06)]] | download `level1.txt` to project root, TileMapLayer + `main.gd` builds TileSet and places `#` tiles, delete TestFloor; F5: rooftops stand, pits fall through | Godot editor; network for the `level1.txt` download |
| [[game-development/engines/godot/07-the-camera\|Godot: The Camera (07)]] | Camera2D child of Player at (-320, -176), Enabled, limits 0/0/1280/352, smoothing speed 5; F5: view follows clamped at both ends | Godot editor |
| [[game-development/engines/godot/08-sprites-and-animation\|Godot: Sprites and Animation (08)]] | download `ada-sheet.svg`, replace Body with AnimatedSprite2D at (0, -2), code-built SpriteFrames (idle 2@2fps, run 6@12fps, jump, fall); F5: four animations + flip_h | Godot editor; network for sheet download |
| [[game-development/engines/godot/09-goats\|Godot: Goats (09)]] | goat.tscn (rays + HurtBox, signals), puff.tscn, player hurt/respawn/stomp_bounce, main.gd G/* placement; F5: patrol/chase/edge-stop/stomp/hurt/pit respawn, puffs count to 6 | Godot editor |
| [[game-development/engines/godot/10-sound-and-volume\|Godot: Sound and Volume (10)]] | Music/SFX buses (-12 dB Music), sound.gd tones + melody loop, 5 AudioStreamPlayers wired to signals; F5: loop under effects, four one-shots fire | Godot editor |
| [[game-development/engines/godot/11-menus-the-hud-and-saving\|Godot: Menus, the HUD and Saving (11)]] | pause action, UI CanvasLayer (Always) with HUD + Title/Pause/GameOver screens, flag Area2D, state machine + ConfigFile best save to user://; F5: full loop title→flag→game over→restart, Best persists across restarts | Godot editor |
| [[game-development/engines/godot/12-shipping-rooftop-runner\|Godot: Shipping Rooftop Runner (12)]] | Windows + Web export presets (Thread Support off), export both, test exe + `python3 -m http.server` web build, zip web contents, itch.io page draft→public | Godot editor + export templates; itch.io account for upload |
| [[game-development/engines/godot/13-into-3d\|Godot: Into 3D (13)]] | market.tscn: WorldEnvironment sky, DirectionalLight3D shadows, ground plane, spinning SpinBox, current Camera3D look_at; F6: scene runs alone | Godot editor |
| [[game-development/engines/godot/14-the-market-from-a-map\|Godot: The Market from a Map (14)]] | download `market.txt`, market.gd builds ground + 63 stall bodies/meshes/awnings, prints `Stalls: 63`, overhead camera; F6 | Godot editor; network for map download |
| [[game-development/engines/godot/15-a-third-person-character-and-camera\|Godot: A Third-Person Character and Camera (15)]] | move_forward/back actions, player3d.tscn (BodyPivot, capsule, Yaw/SpringArm/Camera), market_player.gd camera-relative controller, instanced at spawn, delete overview camera; F6: WASD around market, camera pulls in at stalls | Godot editor |
| [[game-development/engines/godot/16-crates-and-physics\|Godot: Crates and Physics (16)]] | crate.tscn RigidBody3D (bounce 0.25), six crates stacked at spawn in market.gd, player shove impulse after move_and_slide; F6: stack settles, walk-in shoves land | Godot editor |
| [[game-development/engines/godot/17-goats-that-find-their-way\|Godot: Goats That Find Their Way (17)]] | NavigationRegion3D + NavigationMesh (radius 0.4, Collision Meshes), synchronous bake in market.gd, goat3d selector (home/chase/wander) placed at goat_position; F6: wander/chase around corners/bump+home print | Godot editor |
| [[game-development/engines/godot/18-the-shopping-list-and-the-clock\|Godot: The Shopping List and the Clock (18)]] | item3d.tscn pickups placed from markers, exit pad, HUD labels, round state 120s/-10s, restart action R; F6: full win and loss paths, temporary 15s round to test loss then restore 120 | Godot editor |
| [[game-development/engines/godot/19-performance-and-shipping-market-maze\|Godot: Performance and Shipping Market Maze (19)]] | profiler baseline draw calls, MultiMesh stalls+awnings (2 draws), viewport 960×540, Web export to build/market-web (not build/web), serve+test, itch.io Market Maze page | Godot editor + export templates; itch.io account |
| [[game-development/engines/unity/01-installing-and-setting-up-unity\|Unity: Installing and Setting Up (01)]] | in Unity Hub, project `workspace/rooftop-runner-unity/`: install Unity Hub + Unity 6 LTS with Web + desktop modules, Universal 2D template, connect code editor, Play the empty scene at 640×352 | Unity Hub; Unity 6 LTS install (several GB) |
| [[game-development/engines/unity/02-your-first-scene\|Unity: Your First Scene (02)]] | continue that project: rename scene `Main`, camera Solid Color `57A6FF` Size 1.76 at (3.2, 1.76), Ada at (0.48, 1.10) + `HelloAda.cs` builds placeholder sprite and logs in `Start()`; Play, check Console | Unity editor (same project) |
| [[game-development/engines/unity/03-gameobjects-components-and-the-game-loop\|Unity: GameObjects, Components and the Game Loop (03)]] | `Player.prefab` (Body placeholder sprite in `Awake()`), `PlayerController.cs` walks right in `FixedUpdate`, Fixed Timestep set 0.016667; instance in Main at (0.48, 1.10); Play walks off right in ~3 s | Unity editor |
| [[game-development/engines/unity/04-input-and-running\|Unity: Input and Running (04)]] | prefab + BoxCollider2D 0.2×0.28 + Rigidbody2D (Gravity Scale 0, Freeze Z, Continuous), Input System `move_left`/`move_right` actions in code, `linearVelocity` run/stop script; Play with A/D and arrows | Unity editor; Input System package from lesson 01 template |
| [[game-development/engines/unity/05-jumping-that-feels-good\|Unity: Jumping That Feels Good (05)]] | `jump` action with performed/canceled callbacks, Ground layer + invisible TestFloor, gravity/coyote/buffer/jump-cut script; Play: held jump ≈1.017 units, tap lower, edge coyote and landing buffer both fire | Unity editor |
| [[game-development/engines/unity/06-the-level-as-a-tilemap\|Unity: The Level as a TileMap (06)]] | download `level1.txt` to `Assets/`, Grid (0.32) + Tilemap + TilemapCollider2D on Ground, `LevelBuilder.cs` builds the Grid tile and places `#` cells (y-flip), delete TestFloor; Play: rooftops stand, pits fall through | Unity editor; network for the `level1.txt` download |
| [[game-development/engines/unity/07-the-camera\|Unity: The Camera (07)]] | install Cinemachine 3, CinemachineBrain on Main Camera, `PlayerCam` Follow Player (dead zone 1.28×0.64, damping 0.6), `LevelBounds` PolygonCollider2D + Confiner2D (Bounds layer matrix unticked); Play: view follows clamped at both ends | Unity editor; Package Manager (Cinemachine) |
| [[game-development/engines/unity/08-sprites-and-animation\|Unity: Sprites and Animation (08)]] | `rsvg-convert` ada-sheet.svg → 192×128 PNG, import Multiple PPU 100 Point, slice 6×4, build 4 clips + `AdaAnimator` (AbsSpeedX/VelY/Grounded), Animator on Body, delete placeholder code; Play: four animations + flipX | Unity editor; `rsvg-convert` (librsvg) for the PNG |
| [[game-development/engines/unity/09-goats\|Unity: Goats (09)]] | Goat prefab (raycast sensors, HurtBox trigger + events, stomp rule), Puff prefab, Player tag + hurt/stomp-bounce events, LevelBuilder G/* placement, GameManager handlers; Play: patrol/chase/edge-stop/stomp/hurt/pit respawn, puffs count to 6 | Unity editor |
| [[game-development/engines/unity/10-sound-and-volume\|Unity: Sound and Volume (10)]] | `GameAudio` mixer (Music −12 dB, SFX), `SoundBank.cs` generated tone/melody clips, 5 AudioSources wired in GameManager; Play: loop under effects, four one-shots fire | Unity editor |
| [[game-development/engines/unity/11-menus-the-hud-and-saving\|Unity: Menus, the HUD and Saving (11)]] | Canvas UI (TMP HUD + Title/Pause/GameOver screens), Flag trigger placed from `F`, GameManager state machine (timeScale pause, static autoStart restart) + JSON save to persistentDataPath; Play: full loop title→flag→game over→restart, Best persists across restarts; `Main` in Build Settings | Unity editor |
| [[game-development/engines/unity/12-shipping-rooftop-runner\|Unity: Shipping Rooftop Runner (12)]] | Player Settings 640×352, Build Profiles Windows + Web (`Main` only), build both, test exe + `python3 -m http.server` web build, zip web contents, itch.io page draft→public (1280×704) | Unity editor + platform modules; itch.io account for upload |
| [[game-development/engines/unity/13-into-3d\|Unity: Into 3D (13)]] | create URP Renderer asset + assign in Graphics, new `Market` scene in Build Settings, Default-Skybox, sun (−48°, −35°, soft shadows), Ground plane 24×20 + SpinBox with URP Lit materials, `Market.cs` LookAt + spin in `Update`; Play open scene: cube spins alone | Unity editor |
| [[game-development/engines/unity/14-the-market-from-a-map\|Unity: The Market from a Map (14)]] | download `market.txt`, Stall prefab (Body cube+collider, Awning collider-less), 6 shared materials, `Market.cs` ground cube + 63 prefab stalls, logs `Stalls: 63`, overhead camera; spawn/exit/goat/items/floor points parsed | Unity editor; network for map download |
| [[game-development/engines/unity/15-a-third-person-character-and-camera\|Unity: A Third-Person Character and Camera (15)]] | MarketPlayer prefab (CharacterController, BodyPivot capsule+face, Yaw/PlayerCam Cinemachine: Follow offset (0,1.9,−6.5), Hard Lock, Camera Collision), `MarketPlayer.cs` camera-relative WASD (body turns 2× rig rate), instanced at spawn, overview camera lines removed; Play: WASD around market, camera pulls in at stalls | Unity editor (Cinemachine from 07) |
| [[game-development/engines/unity/16-crates-and-physics\|Unity: Crates and Physics (16)]] | Crate prefab (Rigidbody mass 1, `CratePhysic` bounce 0.25), six crates at spawn offsets in `Market.cs`, shove impulse 2.5 in `OnControllerColliderHit`; Play: stack settles, walk-in shoves land | Unity editor |
| [[game-development/engines/unity/17-goats-that-find-their-way\|Unity: Goats That Find Their Way (17)]] | install AI Navigation, NavMeshSurface (Humanoid, colliders) + `BuildNavMesh()` after stalls and before goat, Goat3D prefab (NavMeshAgent, home 3 s / chase 10 m / wander FloorPoints, repath 0.5 s) placed at GoatPosition, Bumped prints; Play: wander/chase around corners/bump+home | Unity editor; Package Manager (AI Navigation) |
| [[game-development/engines/unity/18-the-shopping-list-and-the-clock\|Unity: The Shopping List and the Clock (18)]] | Item3D prefab (sphere trigger, Collected event, shared materials), code-built ExitPad, Canvas HUD labels, `Market.cs` Shopping/Won/Lost + 120 s clock −10 s bump, R reloads scene; Play: full win and loss paths, temporary 15 s round to test loss then restore 120 | Unity editor |
| [[game-development/engines/unity/19-performance-and-shipping-market-maze\|Unity: Performance and Shipping Market Maze (19)]] | Profiler/Frame Debugger baseline draw calls, StallA/AwningA GPU-instancing on + single shared materials (colliders untouched), player window 960×540, `Market Web` profile → `build/market-web` (Main excluded), serve+test, zip contents, itch.io Market Maze page (1280×720) | Unity editor + platform modules; itch.io account |
| [[game-development/libraries/raylib/02-your-first-window\|raylib: Your First Window (02)]] | in the project folder from lesson 01: write `main.c`, `make && ./rooftop-runner`; sky, rooftop strip and Ada's box, close button exits | a C compiler and raylib 5.0+ (lesson 01); a display |
| [[game-development/libraries/raylib/03-the-game-loop-1\|raylib: The Game Loop 1 (03)]] | same project: `x += SPEED * dt` with `GetFrameTime()`; crosses in ~3 s at a 60 cap and at a 30 cap; `x += 3.0f` crawl seen on purpose at both caps | same project |
| [[game-development/libraries/raylib/04-the-game-loop-2\|raylib: The Game Loop 2 (04)]] | write `loop.h`/`loop.c`, compile and run `test_loop` (frames 10/10/10/50 ms give 0/1/0/3 steps, 13.33 ms left); drive `update` from `loop_advance`, add `loop.c` to the Makefile | a C compiler (`gcc`/`clang`); no display for the test |
| [[game-development/libraries/raylib/05-input-and-actions\|raylib: Input and Actions (05)]] | write `input.h`/`input.c`, compile and run `test_input` (links raylib, opens no window); poll once per frame in `main.c`, arrows/A/D steer, Space prints `jump!` once per press, alt-tab mid-hold does not stick | raylib (lesson 01); a display for the game |
| [[game-development/libraries/raylib/06-running-and-gravity\|raylib: Running and Gravity (06)]] | write `player.h`/`player.c`, compile and run `test_player` (prints `jump height: 101.7 px`); run-up, braking and one jump per press on the flat strip | same as 05 |
| [[game-development/libraries/raylib/07-the-level-as-a-grid\|raylib: The Level as a Grid (07)]] | download `levels/level1.txt`, write `level.h`/`level.c`, compile and run `test_level` (the ragged-row refusal prints its line on purpose); game draws the left half of level 1 with puff-puff | network (level download); a C compiler; a display for the game |
| [[game-development/libraries/raylib/08-collisions-1\|raylib: Collisions 1 (08)]] | write `collide.h`/`collide.c`, compile and run `test_collide`; puff-puff collected by touch (Ada still on her flat floor line) | a C compiler; no display for the test |
| [[game-development/libraries/raylib/09-collisions-2\|raylib: Collisions 2 (09)]] | extend `collide.c` with `body_move_x`/`body_move_y`, rework `player.c` onto the tiles, compile and run `test_collide` + `test_player` (wall push to 140, landing at 36, jump still 101.7 px); Ada stands on the rooftops, falls respawn her at `P` | a C compiler; a display for the game |
| [[game-development/libraries/raylib/10-jumping-that-feels-good\|raylib: Jumping That Feels Good (10)]] | final `player.c` (coyote time, buffer, jump cut), compile and run `test_player` (prints held 101.7 px, tapped 57.6 px); feel all three rules by hand | a C compiler; a display for the game |
| [[game-development/libraries/raylib/11-the-camera\|raylib: The Camera (11)]] | write `camera.h`/`camera.c`, compile and run `test_camera`; world drawn through `BeginMode2D`, HUD in screen coordinates; whole level scrolls, clamped at both ends | a C compiler; a display for the game |
| [[game-development/libraries/raylib/12-sprites-and-animation\|raylib: Sprites and Animation (12)]] | download `ada-sheet.svg`, convert to `ada-sheet.png` (192 × 128), write `anim.h`/`anim.c`, compile and run `test_anim`; Ada animates and faces both ways | network (sheet download); an SVG converter (rsvg-convert, ImageMagick or Inkscape); a display for the game |
| [[game-development/libraries/raylib/13-goats-1\|raylib: Goats 1 (13)]] | write `enemy.h`/`enemy.c` (patrol), compile and run `test_enemy` on the real level (prints `patrolled x 320.0 to 455.0, turned 9 times`); grey goat box patrols its roof | a C compiler; a display for the game |
| [[game-development/libraries/raylib/14-goats-2\|raylib: Goats 2 (14)]] | chase state in `enemy.c`, `combat.h`/`combat.c`, compile and run `test_enemy` (thresholds and the five touches); stomp bounce 44.4 px, hurts and falls cost lives | same project |
| [[game-development/libraries/raylib/15-sound-and-volume\|raylib: Sound and Volume (15)]] | write `mixer.h`/`mixer.c` and `tones.h`/`tones.c`, compile and run `test_mixer` + `test_tones`; generated beeps and the looping tune through `InitAudioDevice`, buses in dB | a C compiler; a display and speakers/headphones for the game |
| [[game-development/libraries/raylib/16-screens-menus-and-the-hud\|raylib: Screens, Menus and the HUD (16)]] | write `modes.h`/`modes.c`, compile and run `test_modes`; title/pause/won/over, Enter/Escape, flag pole drawn, clock in the HUD | same project |
| [[game-development/libraries/raylib/17-saving-progress\|raylib: Saving Progress (17)]] | write `save.h`/`save.c`, compile and run `test_save` (prints the five-line save); best time on the title survives restarts; hand-made v1 file upgrades | same project |
| [[game-development/libraries/raylib/18-performance\|raylib: Performance (18)]] | write `perf.h`/`perf.c`, compile and run `test_perf` (prints the 231-tiles line); F3 overlay, culled tile loop; one `-pg` profiling run with `gprof` | same project |
| [[game-development/libraries/raylib/19-shipping-rooftop-runner\|raylib: Shipping Rooftop Runner (19)]] | `make release` desktop folder and run it from inside `dist/`; Emscripten install + raylib web build, `make web`, serve `web-build/` and play the pre-release check, zip contents to itch.io (960 × 528, draft first) | same project; network and disk space for emsdk + raylib clone; an itch.io account for the upload |
| [[game-development/libraries/raylib/20-into-3d\|raylib: Into 3D (20)]] | new `market-maze-raylib/` project: copy `loop.h`/`loop.c` from Rooftop Runner, write `main.c` (Camera3D, turning box model), `make && ./market-maze` | a C compiler and raylib 5.0+ (lesson 01); a display |
| [[game-development/libraries/raylib/21-transforms-with-raymath\|raylib: Transforms with raymath (21)]] | write `space3d.h`/`space3d.c`, compile and run `test_space3d`; stall+sign demo with raymath `Vector3RotateByAxisAngle` | a C compiler; a display for the demo |
| [[game-development/libraries/raylib/22-the-market-as-a-grid\|raylib: The Market as a Grid (22)]] | copy `market.txt` beside the exe, write `market.h`/`market.c`, compile and run `test_market` (63 stalls, ragged refusal); market drawn from above | same project; a display for the game |
| [[game-development/libraries/raylib/23-models-materials-and-lights\|raylib: Models, Materials and Lights (23)]] | write `lighting.h`/`lighting.c`, compile and run `test_lighting`; lit stall/awning/floor models with the GLSL lighting shader (`LoadShaderFromMemory`), blob shadows | same project; a display |
| [[game-development/libraries/raylib/24-a-third-person-camera\|raylib: A Third-Person Camera (24)]] | write `follow3d.h`/`follow3d.c`, compile and run `test_follow3d`; Q/E swings the eased follow camera around Ada | same project; a display |
| [[game-development/libraries/raylib/25-moving-relative-to-the-camera\|raylib: Moving Relative to the Camera (25)]] | write `controller3d.h`/`controller3d.c`, compile and run `test_controller3d`; WASD camera-relative, Ada faces her walk (nose cube) | same project; a display |
| [[game-development/libraries/raylib/26-colliding-with-stalls\|raylib: Colliding with Stalls (26)]] | write `collide3d.h`/`collide3d.c`, compile and run `test_collide3d`; push-out after each walk step, wall sliding | same project; a display |
| [[game-development/libraries/raylib/27-crates-with-your-own-physics\|raylib: Crates with Your Own Physics (27)]] | write `crate.h`/`crate.c`, compile and run `test_crate` (bounce peak, ~2 m shove slide); three crates on the middle walkway, shove by walking into them | same project; a display |
| [[game-development/libraries/raylib/28-goats-that-find-their-way\|raylib: Goats That Find Their Way (28)]] | write `astar3d.h`/`astar3d.c`, compile and run `test_astar3d` (14 steps, 30 expanded); goat follows A* to Ada, re-planned 2×/s | same project; a display |
| [[game-development/libraries/raylib/29-the-shopping-list-and-the-clock\|raylib: The Shopping List and the Clock (29)]] | write `roundrules.h`/`roundrules.c`, compile and run `test_roundrules` (72.5 s, selector boundaries); full round: list, clock, bump −10 s/home, HUD, Enter restart | same project; a display |
| [[game-development/libraries/raylib/30-the-3d-frame-budget\|raylib: The 3D Frame Budget (30)]] | write `perf3d.h`/`perf3d.c`, compile and run `test_perf3d`; F3 worst-frame overlay, stalls+awnings instanced via `DrawMeshInstanced` (2 draws, was 126) | same project; a display |
| [[game-development/libraries/raylib/31-shipping-market-maze\|raylib: Shipping Market Maze (31)]] | shipping Makefile; `make release`, run `dist/market-maze` from inside `dist/`; `make web` (lesson 19 toolchain), serve `web-build/`, play the pre-release check, zip contents to itch.io (1280 × 720, draft first) | same project; network and disk for emsdk + raylib clone; an itch.io account |
| [[game-development/libraries/pygame/19-shipping-rooftop-runner\|Pygame: Shipping Rooftop Runner (19)]] | async main + resource_path, compare against the whole main.py listing; `pip install pygbag pyinstaller`, `pygbag --build --width 640 --height 352 .`, serve build/web and play the pre-release check, `pygbag --archive` → web.zip to itch.io (960×528, draft first); PyInstaller one-folder desktop build with --add-data levels + ada-sheet.svg | same project; builds re-run 2026-12-12, still to do: play the web build and upload (itch.io account) |
| [[game-development/libraries/pygame/27-shipping-market-maze\|Pygame: Shipping Market Maze (27)]] | assembled async `main.py` + resource_path; `pygbag --build --width 640 --height 480 .`, serve and win/lose a round in the build, `--archive` → web.zip to itch.io (draft first); PyInstaller one-folder with `--add-data "market.txt:."` | same project; builds re-run 2026-12-12, still to do: play the web build and upload (itch.io account) |

## Live runs still to do

Some labs have a `live.ts` that calls a local model through Ollama. The runner never calls them; their measured output goes into the lesson by hand. These lessons still say "not measured yet" — run each one when the laptop is otherwise idle (check `uptime` and `free -h` first; a busy browser and swap turned a 12-second call into 230 seconds), write your prediction down, then put the real output in the lesson.

| Lesson | Command, from the lab folder | Expected time on a quiet laptop |
|---|---|---|
| [[ai-engineering/05-prompt-engineering/index\|prompt engineering]] | `node live.ts` (24 calls: zero-shot and few-shot) | about 5 minutes |
| [[ai-engineering/12-evals/index\|evals]] | `node live.ts` (20 calls, plus both baselines) | about 4 minutes |
| [[ai-engineering/13-reliability-and-plumbing/index\|reliability and plumbing]] | `node live.ts` (3 calls: normal, 1-second timeout, unknown model) | about 1 minute |
| [[ai-engineering/14-cost-caching-and-latency/index\|cost, caching and latency]] | `node live.ts` (4 calls of about 500 prompt tokens: cold, same prefix, timestamp first, streamed) | about 2 minutes |
| [[ai-engineering/07-tools-and-mcp/index\|tools and MCP]] | `node live.ts` (4 questions, 2–3 calls each: lookups, a bad ID, the injected note, a declined refund) | about 8 minutes |
| [[ai-engineering/08-agents/index\|agents]] | `node live.ts` (3 questions, agent and workflow each) | about 8 minutes |
| [[ai-engineering/10-safety-and-production/index\|safety and production]] | `node live.ts` (the 8-case attack set, undefended and defended: 16 calls) | about 4 minutes |
| [[ai-engineering/06-rag-and-embeddings/index\|RAG and embeddings]] | `ollama pull nomic-embed-text`, then `node live.ts` (about 20 embeddings and 1 chat call) | about 3 minutes |
| [[ai-engineering/09-multimodal/index\|multimodal]] | `node live.ts your-receipt.jpg` (1 vision call on a photo of your own) | about 2 minutes |

## The labs

Each lesson that has labs is a folder: `index.md` is the lesson, `in-other-languages.md` its companion, and `labs/<language>/` the code. The runner names a lab by the lesson folder (without its number) and the language — `python3 labs/run.py dependency-injection-1/go`.

| Runner name | Lesson | Labs |
|---|---|---|
| `how-llms-work` | [[ai-engineering/02-how-llms-work/index\|how LLMs work]] · [[ai-engineering/02-how-llms-work/in-other-languages\|in other languages]] | typescript, python, go, java, rust, c, cpp, csharp |
| `calling-models` | [[ai-engineering/04-calling-models/index\|calling models]] · [[ai-engineering/04-calling-models/in-other-languages\|in other languages]] | typescript, python, go, java, rust, c, cpp, csharp |
| `prompt-engineering` | [[ai-engineering/05-prompt-engineering/index\|prompt engineering]] · [[ai-engineering/05-prompt-engineering/in-other-languages\|in other languages]] | typescript, python, go, java, rust, csharp (prompts in `shared/`) |
| `structured-output` | [[ai-engineering/11-structured-output/index\|structured output]] · [[ai-engineering/11-structured-output/in-other-languages\|in other languages]] | typescript, python, go, java, rust, csharp |
| `evals` | [[ai-engineering/12-evals/index\|evals]] · [[ai-engineering/12-evals/in-other-languages\|in other languages]] | typescript, python, go, java, rust, csharp (golden set in `shared/`) |
| `reliability-and-plumbing` | [[ai-engineering/13-reliability-and-plumbing/index\|reliability and plumbing]] · [[ai-engineering/13-reliability-and-plumbing/in-other-languages\|in other languages]] | typescript, python, go, java, rust, csharp (each imports its language's evals lab) |
| `cost-caching-and-latency` | [[ai-engineering/14-cost-caching-and-latency/index\|cost, caching and latency]] · [[ai-engineering/14-cost-caching-and-latency/in-other-languages\|in other languages]] | typescript, python, go, java, rust, csharp (each imports its language's evals lab) |
| `tools-and-mcp` | [[ai-engineering/07-tools-and-mcp/index\|tools and MCP]] · [[ai-engineering/07-tools-and-mcp/in-other-languages\|in other languages]] | typescript, python, go, java, rust, csharp (orders in `shared/`; every MCP server is checked by the official client via `shared/conformance.sh`) |
| `agents` | [[ai-engineering/08-agents/index\|agents]] · [[ai-engineering/08-agents/in-other-languages\|in other languages]] | typescript, python, go, java, rust, csharp (each imports its language's tools and evals labs) |
| `safety-and-production` | [[ai-engineering/10-safety-and-production/index\|safety and production]] · [[ai-engineering/10-safety-and-production/in-other-languages\|in other languages]] | typescript, python, go, java, rust, csharp (attack set in `shared/`; each imports its language's tools and evals labs) |
| `rag-and-embeddings` | [[ai-engineering/06-rag-and-embeddings/index\|RAG and embeddings]] · [[ai-engineering/06-rag-and-embeddings/in-other-languages\|in other languages]] | typescript, python, go, java, rust, csharp (help centre and questions in `shared/`) |
| `multimodal` | [[ai-engineering/09-multimodal/index\|multimodal]] · [[ai-engineering/09-multimodal/in-other-languages\|in other languages]] | typescript, python, go, java, rust, csharp (each imports its language's structured-output lab) |
| `resilience-patterns` | [[architecture/03-architectural-patterns/02-resilience-patterns/index\|resilience patterns]] · [[architecture/03-architectural-patterns/02-resilience-patterns/in-other-languages\|in other languages]] | typescript, python, go, java, rust, c, cpp, csharp |
| `how-to-approach-system-design` | [[architecture/01-system-design-fundamentals/01-how-to-approach-system-design/index\|how to approach system design]] · [[architecture/01-system-design-fundamentals/01-how-to-approach-system-design/in-other-languages\|in other languages]] | typescript, python, go, java, rust, csharp |
| `scalability-and-performance` | [[architecture/01-system-design-fundamentals/02-scalability-and-performance/index\|scalability and performance]] · [[architecture/01-system-design-fundamentals/02-scalability-and-performance/in-other-languages\|in other languages]] | typescript, python, go, java, rust, csharp |
| `load-balancing-and-proxies` | [[architecture/02-building-blocks/01-load-balancing-and-proxies/index\|load balancing and proxies]] · [[architecture/02-building-blocks/01-load-balancing-and-proxies/in-other-languages\|in other languages]] | typescript, python, go, java, rust, csharp |
| `caching` | [[architecture/02-building-blocks/02-caching/index\|caching]] · [[architecture/02-building-blocks/02-caching/in-other-languages\|in other languages]] | typescript, python, go, java, rust, csharp |
| `messaging-and-async` | [[architecture/02-building-blocks/04-messaging-and-async/index\|messaging and async]] · [[architecture/02-building-blocks/04-messaging-and-async/in-other-languages\|in other languages]] | typescript, python, go, java, rust, csharp |
| `communication` | [[architecture/02-building-blocks/05-communication/index\|communication]] · [[architecture/02-building-blocks/05-communication/in-other-languages\|in other languages]] | typescript, python, go, java, rust, csharp; grpc (a real `@grpc/grpc-js` server and client, `npm ci` on first run) |
| `monolith-microservices-serverless` | [[architecture/03-architectural-patterns/01-monolith-microservices-serverless/index\|monolith, microservices, serverless]] · [[architecture/03-architectural-patterns/01-monolith-microservices-serverless/in-other-languages\|in other languages]] | typescript, python, go, java, rust, csharp |
| `b-trees-and-indexes` | [[databases/04-b-trees-and-indexes/index\|B-trees and indexes]] · [[databases/04-b-trees-and-indexes/in-other-languages\|in other languages]] | python, typescript, go, java, rust, csharp (each needs PostgreSQL 16+ installed; a throwaway cluster per run) |
| `join-algorithms-and-the-optimiser` | [[databases/07-join-algorithms-and-the-optimiser/index\|join algorithms and the optimiser]] · [[databases/07-join-algorithms-and-the-optimiser/in-other-languages\|in other languages]] | python, typescript, go, java, rust, csharp (each needs PostgreSQL 16+ installed; a throwaway cluster per run) |
| `transactions-and-acid` | [[databases/08-transactions-and-acid/index\|transactions and ACID]] · [[databases/08-transactions-and-acid/in-other-languages\|in other languages]] | python, typescript, go, java, rust, csharp (live sessions on a throwaway PostgreSQL 16+) |
| `mvcc-and-concurrency-control` | [[databases/09-mvcc-and-concurrency-control/index\|MVCC and concurrency control]] · [[databases/09-mvcc-and-concurrency-control/in-other-languages\|in other languages]] | python, typescript, go, java, rust, csharp (live sessions on a throwaway PostgreSQL 16+) |
| `dns-in-depth` | [[networking/10-dns-in-depth/index\|DNS in depth]] · [[networking/10-dns-in-depth/in-other-languages\|in other languages]] | typescript, python, go, java, rust, csharp |
| `http-evolution` | [[networking/11-http-evolution/index\|HTTP and its evolution]] · [[networking/11-http-evolution/in-other-languages\|in other languages]] | typescript, python, go, java, rust, csharp |
| `tls-and-transport-security` | [[networking/12-tls-and-transport-security/index\|TLS and transport security]] · [[networking/12-tls-and-transport-security/in-other-languages\|in other languages]] | typescript, python, go, java, rust, csharp (each needs `openssl` 3.4+ on `PATH`; the shared certificates come from the lesson's `labs/shared/make-certs.sh`) |
| `local-and-open-models` | [[ai-engineering/16-local-and-open-models/index\|local and open models]] | python |
| `transactional-outbox` | [[architecture/03-architectural-patterns/05-transactional-outbox/index\|transactional outbox]] · [[architecture/03-architectural-patterns/05-transactional-outbox/in-other-languages\|in other languages]] | javascript, python, go, java, rust, csharp (each on a real SQLite database) |
| `layers-1` | [[backend/04-structuring-a-backend/01-layers-1/in-other-languages\|layers in other languages]] | python, go, java, rust, c, cpp, csharp |
| `organising-by-layer-vs-by-feature-2` | [[backend/04-structuring-a-backend/04-organising-by-layer-vs-by-feature-2/index\|organising by layer vs by feature 2]] | eslint |
| `organising-by-layer-vs-by-feature-3` | [[backend/04-structuring-a-backend/05-organising-by-layer-vs-by-feature-3/index\|organising by layer vs by feature 3]] | django-by-feature, django-by-layer |
| `organising-by-layer-vs-by-feature-4` | [[backend/04-structuring-a-backend/06-organising-by-layer-vs-by-feature-4/index\|organising by layer vs by feature 4]] · [[backend/04-structuring-a-backend/06-organising-by-layer-vs-by-feature-4/in-compiled-languages\|in compiled languages]] | flask, go, java, rust, c, cpp, csharp |
| `dependency-injection-1` | [[backend/04-structuring-a-backend/07-dependency-injection-1/in-other-languages\|dependency injection in other languages]] | python, go, java, rust, c, cpp, csharp |
| `hexagonal-and-clean-architecture-1` | [[backend/04-structuring-a-backend/09-hexagonal-and-clean-architecture-1/in-other-languages\|hexagonal architecture in other languages]] | python, go, java, rust, c, cpp, csharp |
| `hexagonal-and-clean-architecture-2` | [[backend/04-structuring-a-backend/10-hexagonal-and-clean-architecture-2/index\|hexagonal and clean architecture 2]] | typescript |
| `modular-monolith-to-services-1` | [[backend/04-structuring-a-backend/11-modular-monolith-to-services-1/in-other-languages\|the modular monolith in other languages]] | python, go, java, rust, c, cpp, csharp |
| `modular-monolith-to-services-2` | [[backend/04-structuring-a-backend/12-modular-monolith-to-services-2/index\|modular monolith to services 2]] | typescript |
| `backend-best-practices` | [[backend/15-testing-and-hardening/01-backend-best-practices/index\|backend best practices]] · [[backend/15-testing-and-hardening/01-backend-best-practices/in-other-languages\|in other languages]] | javascript, python, go, java, rust, c, cpp, csharp |
| `creational-patterns` | [[concepts/02-design-patterns/01-creational-patterns/index\|creational patterns]] | typescript |
| `structural-patterns` | [[concepts/02-design-patterns/02-structural-patterns/index\|structural patterns]] · [[concepts/02-design-patterns/02-structural-patterns/in-other-languages\|in other languages]] | typescript, python, go, java, rust, c, cpp, csharp |
| `behavioral-patterns` | [[concepts/02-design-patterns/03-behavioral-patterns/index\|behavioral patterns]] · [[concepts/02-design-patterns/03-behavioral-patterns/in-other-languages\|in other languages]] | typescript, python, go, java, rust, c, cpp, csharp |
| `clean-code` | [[concepts/01-best-practices/01-clean-code/index\|clean code]] | javascript |
| `testing-fundamentals` | [[concepts/01-best-practices/03-testing-fundamentals/index\|testing fundamentals]] · [[concepts/01-best-practices/03-testing-fundamentals/in-other-languages\|in other languages]] | javascript, python, go, java, rust, c, cpp, csharp |
| `solid-principles` | [[concepts/01-best-practices/07-solid-principles/index\|solid principles]] · [[concepts/01-best-practices/07-solid-principles/in-other-languages\|in other languages]] | javascript, python, go, java, rust, c, cpp, csharp |
| `coupling-and-cohesion` | [[concepts/01-best-practices/06-coupling-and-cohesion/index\|coupling and cohesion]] · [[concepts/01-best-practices/06-coupling-and-cohesion/in-other-languages\|in other languages]] | javascript, python, go, java, rust, c, cpp, csharp |
| `input-validation-and-output-encoding` | [[cybersecurity/04-web-security/01-input-validation-and-output-encoding/index\|input validation and output encoding]] | javascript |
| `security-headers-and-same-origin-policy` | [[cybersecurity/04-web-security/04-security-headers-and-same-origin-policy/index\|security headers and same origin policy]] · [[cybersecurity/04-web-security/04-security-headers-and-same-origin-policy/in-other-languages\|in other languages]] | javascript, python, go, java, rust, csharp |
| `observability-fundamentals` | [[devops/07-observability/01-observability-fundamentals/index\|observability fundamentals]] · [[devops/07-observability/01-observability-fundamentals/in-other-languages\|in other languages]] | javascript, python, go, java, rust, c, cpp, csharp |
| `tcp-ip-1` | [[backend/02-networking-and-protocols/01-tcp-ip-1/index\|TCP/IP 1: Addresses, Ports and the Handshake]] | typescript |
| `tcp-ip-2` | [[backend/02-networking-and-protocols/02-tcp-ip-2/index\|TCP/IP 2: Byte Streams, Timeouts and Connection Limits]] | typescript |
| `http-internals-1` | [[backend/02-networking-and-protocols/03-http-internals-1/index\|HTTP Internals 1: The Message on the Wire]] | typescript |
| `http-internals-2` | [[backend/02-networking-and-protocols/04-http-internals-2/index\|HTTP Internals 2: Keep-Alive, Chunked Bodies, HTTP/2 and HTTP/3]] | typescript |
| `tls-2` | [[backend/02-networking-and-protocols/06-tls-2/index\|TLS 2: Certificates in Your Own Backend]] | typescript |
| `rest-graphql-and-grpc-1` | [[backend/02-networking-and-protocols/08-rest-graphql-and-grpc-1/index\|REST, GraphQL and gRPC 1: One Menu, Three Shapes]] | typescript |
| `rest-graphql-and-grpc-2` | [[backend/02-networking-and-protocols/09-rest-graphql-and-grpc-2/index\|REST, GraphQL and gRPC 2: What Each One Costs, and Choosing]] | typescript |
| `real-time-1` | [[backend/02-networking-and-protocols/10-real-time-1/index\|Real-time 1: Polling, Long Polling, Server-Sent Events and WebSockets]] | typescript |
| `real-time-2` | [[backend/02-networking-and-protocols/11-real-time-2/index\|Real-time 2: The WebSocket Handshake by Hand]] | typescript |
| `real-time-3` | [[backend/02-networking-and-protocols/12-real-time-3/index\|Real-time 3: Reading and Writing WebSocket Frames]] | typescript |
| `real-time-4` | [[backend/02-networking-and-protocols/13-real-time-4/index\|Real-time 4: Keeping Connections Alive]] | typescript |
| `real-time-5` | [[backend/02-networking-and-protocols/14-real-time-5/index\|Real-time 5: Scaling WebSockets Across Servers]] | typescript |

Older labs written before this setup — the `dsa/04-patterns` labs, the databases and compilers labs — are still code blocks inside their lessons and are not run by this script yet.

**On the website**, lab folders are not published: Quartz lowercases paths and renames any file named after its folder (`go/go.mod` becomes `go/index.mod`), which would break downloaded code. Instead, every lab path in a lesson links to that folder on GitHub, where filenames are exact and the code can be browsed or downloaded. Build output (`node_modules`, `target/`, caches) is excluded from git entirely. A per-lab "download as zip" link is a possible next step.
