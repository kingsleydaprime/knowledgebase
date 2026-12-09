# 🎯 Interview Prep — Index

**This page lists the vault's interview banks: questions you answer out loud, the way an interviewer would ask them, each with a checklist of what a strong answer covers.** Twenty subjects have one, 301 checklist questions in all. Each bank lives in its subject's `interview/` folder, and EruditeMe shows them as practice you can mark yourself.

## How a question works

1. **The question**, worded the way an interviewer asks it. Each one has a level (beginner, intermediate or advanced) and a "how often it comes up" mark; the most common are worth building your preparation around.
2. **You answer first**, out loud or typed, before you look at anything.
3. **The checklist** ("Strong answer covers") is 3 to 7 points the interviewer listens for. Tick the ones you said. Ticking at least 70% counts as a good answer.
4. **One follow-up**, the way a real interviewer pushes on your answer. Answer it too.
5. **"Detail worth adding"** answers the follow-up: what shows you understand it rather than having memorised it. **"Revise"** links the lesson to go back to.

The format and its rules are in [[COURSE-STANDARD#Interviews: interview banks and mock interviews|the standard]], and `python3 scripts/check-interviews.py <subject>` checks a bank. Mock interviews (a 30-minute screen and a full loop) use the same questions and are still to be written.

Theory subjects (`engineering/`, `robotics/`, and the CS-theory spine from `discrete-math` through `programming-language-theory`) have no bank on purpose: an interview bank for a subject you haven't practised would be memorisation, not preparation. Start those from [[project-ideas|project ideas]].

## The banks

| Subject | Focus | Questions |
|---|---|---|
| [[backend/interview/index\|Backend / Node]] | **built from a real interview**: p99 spikes, AZ vs deploy, retry storms, `Promise.all`, `Buffer` | 11 |
| [[networking/interview/index\|Networking]] | layering → TCP → TLS → debugging scenarios | 41 |
| [[languages/01-java/interview/index\|Java]] | **JVM, GC, memory model, concurrency**: the low-latency round | 31 |
| [[languages/06-python/interview/index\|Python]] | **the data model and the gotchas**: mutable defaults, the GIL, generators, EAFP | 8 |
| [[architecture/interview/index\|Architecture]] | the system design round + distributed systems depth | 20 |
| [[dsa/interview/index\|DSA]] | how to *run* a coding round + the pattern lookup (a guide and a question bank, not checklist questions) | — |
| [[databases/interview/index\|Databases]] | indexes, isolation levels, query plans, migrations | 10 |
| [[os/interview/index\|OS]] | processes, virtual memory, syscalls, scheduling | 10 |
| [[devops/interview/index\|DevOps]] | Linux, containers, CI/CD, observability, incidents | 10 |
| [[concepts/interview/index\|Concepts]] | APIs, auth, OAuth + **patterns, code review, testing theatre** | 17 |
| [[cybersecurity/interview/index\|Security]] | injection classes, crypto, SSRF, defence, IR | 10 |
| [[ai-engineering/interview/index\|AI engineering]] | RAG, agents, evals, prompt injection | 10 |
| [[machine-learning/interview/index\|Machine learning]] | bias and variance, evaluation metrics, leakage, A/B testing | 10 |
| [[game-development/interview/index\|Game Dev]] | vectors, fixed timestep, frame budget, collision phases, lag compensation, ECS | 8 |
| [[frontend/interview/index\|Frontend]] | React model + **the JS/TS language round** + state, data, a11y, RSC | 23 |
| [[hardware/interview/index\|Hardware]] | decoupling, I2C/SPI, interrupts, board bring-up + RF, MQTT, battery life | 25 |
| [[web3/interview/index\|Web3]] | the double-spend problem, storage vs memory, **the three reentrancy variants**, flash loans | 20 |
| [[mobile/interview/index\|Mobile]] | **process death vs rotation**, offline-first, the radio tail, permissions, no-rollback release | 16 |
| [[data-engineering/interview/index\|Data Engineering]] | operational vs analytical, ELT, **CDC**, **idempotency**, batch vs streaming, dimensional modelling | 11 |
| [[data-analysis/interview/index\|Data Analysis]] | the SQL screen (**window functions**, fan-out), the diagnostic case, metrics, communicating a decision | 10 |

**Project banks** sit in each project's own `interview/` folder under `projects/`. They are the strongest material, because every answer is anchored in code you wrote; they are moving to the private repo and to the new format (see BUILD-PLAN).

## How to use these

**Cover the answer. Say it out loud. Then compare.** Recognition feels like knowledge and isn't — the gap between "I could follow that" and "I could say that" is exactly what an interview measures.

Two failure modes these banks are written against:
1. **Reciting definitions.** Every question has a follow-up and a "detail worth adding" precisely because the definition alone is table stakes.
2. **Not committing.** "It depends" is only good when followed by "so I'd choose X because Y." An interviewer can't distinguish thoughtful hedging from not knowing.

## If you're preparing for a specific role

**Low-latency / systems (the current target in [[PRIMETECHIE|the Primetechie path]]):**
[[languages/01-java/interview/02-jvm-and-concurrency|Java: JVM & concurrency]] → [[os/interview/01-processes-memory-and-io|OS]] → [[networking/interview/02-tcp-and-transport|TCP]] → [[dsa/interview/01-the-coding-round|coding round]] → [[architecture/interview/02-distributed-systems-depth|dist-sys depth]]

**Backend / platform (Node):**
[[backend/interview/01-production-debugging|production debugging]] ⭐ → [[backend/interview/02-node-runtime-and-api|Node runtime]] → [[concepts/interview/01-apis-auth-and-practices|APIs & auth]] → [[databases/interview/01-sql-modelling-and-internals|databases]] → [[architecture/interview/01-system-design-round|system design]] → [[devops/interview/01-linux-containers-and-operations|Linux & containers]]

⭐ Start there — it's reconstructed from a real interview, so it's the only file here that isn't a guess at what gets asked.

**AI engineering:**
[[ai-engineering/interview/01-ai-engineering|AI engineering]] → [[machine-learning/interview/01-ml-and-stats-fundamentals|ML fundamentals]] → [[databases/interview/01-sql-modelling-and-internals|databases]] (vector search) → [[concepts/interview/01-apis-auth-and-practices|APIs]]

**Embedded / hardware:**
[[hardware/interview/01-electronics-and-embedded|Electronics & embedded]] → [[hardware/interview/02-rf-and-iot|RF & IoT]] → [[os/interview/01-processes-memory-and-io|OS]] (memory, interrupts) → [[networking/interview/02-tcp-and-transport|TCP]]
⭐ Lead with the IoT Bridge PCB — a board you designed beats any prepared answer.

## The five questions worth over-preparing

Across every bank, these carry the most weight per minute spent:

1. **"Walk me through a p99 latency investigation."** ([[languages/01-java/interview/02-jvm-and-concurrency#Good average, bad p99|Java: Good average, bad p99]]) — the answer is a method, and it spans GC, locks, and the transport layer.
2. **"The service is down — what do you check?"** ([[networking/interview/04-debugging-and-scenarios#"The service is down"|Networking: "The service is down"]]) — bisecting layers, the single most transferable skill in this vault.
3. **"Design X."** ([[architecture/interview/01-system-design-round|Architecture]]) — requirements *before* boxes, every time.
4. **"How would you evaluate this?"** ([[ai-engineering/interview/01-ai-engineering#Evaluating an LLM feature|AI: Evaluating an LLM feature]]) — separates engineers from demo-builders.
5. **"How do you safely migrate a huge table?"** ([[databases/interview/01-sql-modelling-and-internals#Adding a NOT NULL column to a huge table|Databases: Adding a NOT NULL column to a huge table]]) — expand/migrate/contract; the fastest way to spot someone who's shipped.

## Related
- [[HOME|Vault README]] · [[PRIMETECHIE|The Primetechie Path]] · [[project-ideas|Project Ideas]]
- **The strongest answers cite your own code.** projects/ is the raw material — have one crisp story per project.
