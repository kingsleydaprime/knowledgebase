# Labs

This folder holds the **tools**; the labs themselves live beside their lessons. Every worked example marked "verified" in a lesson is real files, with tests, so it can be re-run whenever Node, Python or a library changes, and so a lesson can't quietly drift away from code that works.

## Running them

From the vault root:

```bash
python3 labs/run.py                    # every lab
python3 labs/run.py layers-controllers-services-repositories/typescript solid-principles/javascript   # just these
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
| [[backend/10-messaging-and-async/03-rabbitmq-1/index\|RabbitMQ 1]] | `python3 labs/run.py rabbitmq-1/typescript` | RabbitMQ 4 in podman (`rabbitmq:4-alpine`, pulled) |
| [[backend/10-messaging-and-async/04-rabbitmq-2/index\|RabbitMQ 2]] | `python3 labs/run.py rabbitmq-2/typescript` | RabbitMQ 4 in podman (pulled); restarts the container |
| [[backend/10-messaging-and-async/05-kafka-1/index\|Kafka 1]] | `python3 labs/run.py kafka-1/typescript` | Kafka in podman (`apache/kafka-native:4.1.1`, pulled) |
| [[backend/10-messaging-and-async/06-kafka-2/index\|Kafka 2]] | `python3 labs/run.py kafka-2/typescript` | Kafka in podman (pulled); about 30 s for the dead-member step |
| [[backend/10-messaging-and-async/07-azure-service-bus/index\|Azure Service Bus]] | `python3 labs/run.py azure-service-bus/typescript` | the Service Bus emulator and SQL Server (about 2 GB of RAM, not pulled: ask first) |
| [[backend/10-messaging-and-async/08-dead-letter-queues-1/index\|Dead-Letter Queues 1]] | `python3 labs/run.py dead-letter-queues-1/typescript` | RabbitMQ 4 in podman (pulled) |
| [[backend/10-messaging-and-async/09-dead-letter-queues-2/index\|Dead-Letter Queues 2]] | `python3 labs/run.py dead-letter-queues-2/typescript` | Kafka in podman (pulled) |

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

Each lesson that has labs is a folder: `index.md` is the lesson, `in-other-languages.md` its companion, and `labs/<language>/` the code. The runner names a lab by the lesson folder (without its number) and the language — `python3 labs/run.py dependency-injection-and-wiring/go`.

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
| `the-request-lifecycle` | [[backend/01-foundations/03-the-request-lifecycle/index\|the request lifecycle]] | typescript |
| `runtime-and-concurrency-models` | [[backend/01-foundations/04-runtime-and-concurrency-models/index\|runtime and concurrency models]] | typescript (timing tests with wide margins; starts child processes) |
| `local-and-open-models` | [[ai-engineering/16-local-and-open-models/index\|local and open models]] | python |
| `transactional-outbox` | [[architecture/03-architectural-patterns/05-transactional-outbox/index\|transactional outbox]] · [[architecture/03-architectural-patterns/05-transactional-outbox/in-other-languages\|in other languages]] | javascript, python, go, java, rust, csharp (each on a real SQLite database) |
| `layers-controllers-services-repositories` | [[backend/04-structuring-a-backend/01-layers-controllers-services-repositories/index\|layers controllers services repositories]] · [[backend/04-structuring-a-backend/01-layers-controllers-services-repositories/in-other-languages\|in other languages]] | typescript, python, go, java, rust, c, cpp, csharp |
| `organising-by-layer-vs-by-feature` | [[backend/04-structuring-a-backend/02-organising-by-layer-vs-by-feature/index\|organising by layer vs by feature]] · [[backend/04-structuring-a-backend/02-organising-by-layer-vs-by-feature/in-compiled-languages\|in compiled languages]] | go, java, rust, c, cpp, csharp, eslint, flask, django-by-feature, django-by-layer |
| `dependency-injection-and-wiring` | [[backend/04-structuring-a-backend/03-dependency-injection-and-wiring/index\|dependency injection and wiring]] · [[backend/04-structuring-a-backend/03-dependency-injection-and-wiring/in-other-languages\|in other languages]] | typescript, python, go, java, rust, c, cpp, csharp |
| `hexagonal-and-clean-architecture` | [[backend/04-structuring-a-backend/04-hexagonal-and-clean-architecture/index\|hexagonal and clean architecture]] · [[backend/04-structuring-a-backend/04-hexagonal-and-clean-architecture/in-other-languages\|in other languages]] | typescript, python, go, java, rust, c, cpp, csharp |
| `modular-monolith-to-services` | [[backend/04-structuring-a-backend/05-modular-monolith-to-services/index\|modular monolith to services]] · [[backend/04-structuring-a-backend/05-modular-monolith-to-services/in-other-languages\|in other languages]] | typescript, python, go, java, rust, c, cpp, csharp |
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
