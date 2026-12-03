# Build Plan

## Open threads — the one list to check first (started 2026-11-26)

Everything decided but not finished, so nothing gets forgotten between chats. Tick an item when it's done; add new threads here, not in a chat.

**In progress now**

- [x] **AI: Water Jugs and Tower of Hanoi lesson** in section 02 (lesson 02-12, 2026-11-26). Checkpoint 1 and Mocks 2 and 4 ask these puzzles; now a lesson teaches them.
- [x] **Mechatronics picture pass** (2026-11-26): every equation in lessons 10–13 and 18–22 now has its picture ([[COURSE-STANDARD#Diagrams|the picture rule]]), 31 new figures in all, each asserted by `mechatronics_models.py` or `mechatronics_robotics.py`.

- [x] **Computer graphics: vectors and curves from the "add source" conversation** (2026-11-26). Every concept in his study conversation on vectors and Bézier curves is now in the subject: new Vectors 1–3 (notes 11–13), and the one curves note split into Curves 1–5 (15–19), with the conversation's step-by-step Bézier explanation as Curves 1–2 and the other curve families (NURBS, Catmull–Rom, Hermite, Lagrange) in Curves 5. 29 new pictures from `scripts/diagrams/cg_vectors_curves.py`, each asserting its numbers. Notes after 10 renumbered (transformations 14, visible surfaces 20, Part 2 now 21–29, exam notes 32–34) and links updated vault-wide. The source PDF `add source.pdf` was moved into `sources/` (2026-12-01).
- [x] **Computer graphics: both Bresenham derivations written out in full** (2026-11-29, raised the same day: "I hope I can actually do these by studying the subject"). Lessons 05 (gentle) and 06 (steep) now derive $p_k$ in the same six steps as the SSG 511 mark scheme (set up, two distances, difference, clear the fraction, update, start value), every line of algebra shown, each with a "check it with numbers" bite (the long formula with $c$ or $c'$ gives the same $p_0$ and $p_1$ as the short one). Lesson 06 adds the two cases side by side and "Writing it in the exam" with the marks per step. `scripts/diagrams/cg_bresenham_derivation.py` checks every line with exact fractions on 800 random lines plus the lesson lines, and draws 3 new pictures (the update for each case, and why $b = y_0 - m x_0$).
- [x] **Split the other long computer-graphics lessons** (2026-12-01): 09 Circles and Polygon Filling → 09 Circle Drawing + 10 Polygon Filling; Clipping → 11 Clipping 1 (region codes, Cohen–Sutherland, midpoint subdivision) + 12 Clipping 2 (Cyrus–Beck, Liang–Barsky, 3D frustum, curves); Transformations → 16 Transformations 1 (2D) + 17 Transformations 2 (3D, feature matching). Lesson and bite ids kept with the part holding the content; 7 new quiz questions so each part has its own quiz. Later lessons renumbered (Chaikin 18, Curves 19–23, VSD 24, Part 2 25–33, exercises and exam notes 34–38), links retargeted by content vault-wide (papers' Revise links point to the right part), and stale plain-text note numbers fixed (checkpoints now after 08, 17 and 24).
- [x] **CG in strict building order** (2026-12-01, his request: "I don't learn how to do a curve without learning a circle"). Lesson text unchanged; only order and hand-offs. Part 1: vectors 11–13 and 2D transforms 14 now come before clipping 15–16 (Clipping 2 uses the dot product and line formula), and Clipping 2 hands off to 3D transforms 17. Part 2: meshes moved to 26, right after the rendering overview; transform pipeline → animation are 27–33. Every Part 2 lesson got a "Before moving on" Next line. Checkpoint scopes unchanged (still after 08, 17, 24). Links renumbered vault-wide, 0 broken. Not done (offered): a running software-renderer project through the lessons, and new lessons for gaps (triangle edge functions as a hand-worked lesson, Sutherland–Hodgman, window-to-viewport, quaternions, shadow mapping).
- [ ] **CG maths lessons: 3–5 worked examples and up to 10 maths quiz questions each** (raised 2026-12-02, his words: "Let's not have only one math example ohh… At least 3-5 examples… I need to be solid!!"). Every CG lesson with maths gets 3–5 full worked examples (fresh numbers, different cases: steep, negative, backwards, edge cases), each with its own asserted picture, and a quiz of up to 10 questions that make you calculate. Pictures for the extra examples live in `scripts/diagrams/cg_more_examples.py`. **Pilot done 2026-12-02: lesson 03 DDA** (examples 3–5: steep (2,1)→(5,8), falling (1,5)→(6,2), right-to-left (8,6)→(2,2); quiz 5 → 10, all maths; new pitfall on dropping the minus sign). **Lesson 04 done 2026-12-02** (DDA drift): a four-step recipe (exact, stored, stored − exact with its sign, × steps) and drift examples 2–5: rounded up 2/3→0.67 on (0,0)→(600,400) ends 2 high; falling −5/9→−0.56 on (0,1000)→(900,500) ends 4 low; steep 3/7→0.43 on (0,0)→(1500,3500) ends 5 right; how many decimals 4/7 needs across HD (4). 4 asserted pictures, quiz 5 → 10, pitfall on drift direction. **Next:** lesson by lesson 05–24 (Part 1 first, it's the exam), then Part 2's maths lessons (27–29, 32–33); then write the rule into COURSE-STANDARD (it currently says "one or two" worked examples) and ask whether it goes vault-wide.
- [ ] **CG next steps, on hold** (2026-12-01; his priority is passing exams, and Part 1 already covers SSG 511). Parts renamed "Classical" and "Modern" (done). Waiting: Part 2 to the course standard (pilot on 28 Rasterisation), the scheme gaps (triangle fill by hand, window-to-viewport, Sutherland–Hodgman, quaternions, shadow/normal mapping, Möller–Trumbore, neural rendering), the running software-renderer project, and a Part 2 checkpoint after the conversion.
- [ ] **Every subject in strict building order** (raised 2026-12-01, his request after the CG reorder: "that's what I need for my subjects… in ML and every other subject"). Rule written in COURSE-STANDARD (course index section). Per subject: check each lesson's `Before you start` only uses earlier lessons, reorder/renumber where it doesn't, add a **Next:** hand-off with the reason to every lesson missing one. `python3 scripts/lesson-order.py . <subject>` flags both (prereq links to later lessons, missing **Next:**; it misses unbolded "Next," hand-offs, so read those by eye). Order to pick: subjects with exams first (ML, AI, mechatronics), then the rest. **CG done. ML done (2026-12-01):** Model Evaluation moved before Classical ML (sections 05↔06: pruning needs over-fitting, linear regression needs MSE, classifiers 2 needs the confusion matrix; tuning's tree-depth/KNN-k examples are fine because scikit-learn 2 already used both); NLP & Embeddings moved first in section 10 (text must become numbers before RNNs/transformers); Serving before Monitoring in MLOps; scikit-learn 2 now hands off to section 02 Python instead of skipping it; 38 Next hand-offs added; question bank sections swapped to match; 0 broken links. Left as is: the maths section 07 stays just before deep learning (classic models only touch it lightly); moving it into `mathematics/` is the separate home-subject thread. **AI done (2026-12-01):** order and hand-offs were already sound (every lesson ends "Next, … because …"). Changes: the history, asked for "starting from Alan Turing", now has two lessons: 01-05 History of AI 1 (Turing machine 1936 → Turing test 1950 → Dartmouth → first search programs and the perceptron → ALPAC, *Perceptrons*, Lighthill → first winter) and 01-06 History of AI 2 (expert systems → second winter → backprop → learning from data → Deep Blue by minimax/alpha-beta → deep learning → AlphaGo, transformer, ChatGPT, with "each era fixed the last one's wall"). Old 01-04 is now Foundations of AI (six fields, the pre-computer thinkers, pros and cons; same id). Foundation lessons 05–08 → 07–10. Nim moved to 04-03, right after Minimax 1 (it only needs Minimax 1; Minimax 2 then asks "what about chess?" and alpha-beta fixes the cost). 3 new pictures in `scripts/diagrams/artificial_intelligence.py`. **Mechatronics done (2026-12-01):** the index order and every Next hand-off were already ground-up; only the file numbers lagged (uncertainty was 15, block diagrams 16, performance evaluation 25). Files renumbered to the reading order (14 moved), links and in-text "lesson N" references remapped, reading guide corrected (robotics builds on lessons 8 and 10, not standalone). Diagram scripts re-run: same pictures, all asserts pass. **Control theory done (2026-12-01):** stability (Routh) moved before steady-state error and PID (now 15–16 stability, 17–18 SSE, 19–20 PID): SSE needs a stable loop for the final value theorem and cited "Routh, lesson 19" ahead; PID tuning drives the gain to instability. New seams: time response → "raise the gain and it won't settle" → stability → "stable, but settles where? the 18.18 m/s puzzle" → SSE → PID → "raising K_p made it oscillate" → root locus. Index parts regrouped; Modelling 5's prereq no longer points ahead; Nonlinear Systems now points to Modelling 5 for linearisation (was Block Diagrams 1, which doesn't teach it). In-text lesson numbers remapped (zero-padding kept). Next: pick the next subject (exam subjects first).
- [ ] **Vault-wide rule, decided 2026-12-01: a topic lives in its home subject; other subjects link to it** (raised 2026-11-30). His reasoning: a lecturer teaching an applied course expects you to know the maths already and breezes past it, so the applied subject should not reteach it either. Calculus is maths, not ML; vectors are maths, not CG. Long topics are split in maths (Vectors 1, 2…; Integration 1, 2, 3…). Instead of duplicating foundational maths inside every applied subject, pure math basics (e.g. `computer-graphics/` lessons `11`–`13` on vectors, `lerp`, dot and cross products) should live in `mathematics/` (like `mathematics/04-linear-algebra/02-vectors/`) and be linked from the domain subject, while the domain subject only keeps what is specific to itself (e.g. homogeneous $w$, colour/ray `lerp`, lighting/reflection, triangle normals). Even though `COURSE-STANDARD.md` generally avoids sending readers to another lesson for prerequisites, linking out to `mathematics/` for shared math foundations should be allowed. Applies to `computer-graphics/`, `machine-learning/`, `robotics/`, and other applied subjects when ready. **First step: a survey** listing every topic taught in two subjects (ML `07-linear-algebra-calculus-and-optimisation/` vs `mathematics/04-linear-algebra/` and `06-calculus/`; CG `11`–`13` vs `mathematics/04-linear-algebra/02-vectors/`; probability in ML and AI) and naming the home of each; then write the rule into COURSE-STANDARD and move one subject at a time. **Survey done 2026-12-01** (homes: generic vectors, line formula, dot/cross → maths; $w$, colour lerp, rays, lighting, culling, camera → CG; ML 07 vectors/matrices/derivatives/gradients/chain rule → maths 04 and 06, ML keeps features-as-vectors, model size, NN as matmul, backprop, gradient descent; ML 04 distributions/expectation/Bayes → maths 05, ML keeps LLM output, loss, spam → Naive Bayes; AI has no duplicates). **CG pilot done 2026-12-01:** CG 11–13 became maths `04-linear-algebra/02-vectors/` Vectors 1–3 (bite and quiz ids moved with them), the old maths vectors lesson became Vectors 4 (rewritten plain, 4 new asserted pictures), and CG keeps three short lessons, Vectors in Graphics 1–3 ($w$; strokes, colour lerp, rays, barycentric blending; Lambert, reflection, culling, winding order, camera) that link out. Pictures: new `scripts/diagrams/maths_vectors.py` writes `mathematics/images/`. **Next, in order:** (1) he reviews the pilot; (2) write the rule into COURSE-STANDARD; (3) ML 07 linear algebra and calculus; (4) ML 04 probability; (5) within maths, `03-geometry-trigonometry/07-analytic-geometry-3d/01-lines-and-planes` section 3 reteaches the dot and cross products, so link to Vectors 3 instead; (6) maths 04 lessons 01, 03–06 are still the old long format.
- [x] **CG: name rasterisation where it starts** (2026-12-01, his point: "even Bresenham's algorithm is rasterisation"). Lesson 03 now says turning a shape into pixels is called rasterisation; lesson 24 opens by pointing back to the lines, circles and polygons already rasterised and teaches only what's new for triangles.
- [ ] **Questions after each step, not only at the end** (raised 2026-12-01). After each worked step in a hand-worked method, a short quiz with 3 fresh-number questions, then the next step. Applies to methods worked by hand (LVQ, Bresenham, Chaikin, K-means, Bayes…), not purely conceptual bites. **Pilot done 2026-12-01: ML 05/04 LVQ** now follows one running example (x = (4, 3), three prototypes) through distances → winner → update → predict, each followed by `## Check your understanding: <step>` (12 new questions, 2 new asserted pictures `lvq-distances.svg` and `lvq-predict.svg`, plus an exam-style two-points-in-turn question at the end). **No app change needed:** EruditeMe already makes any `Check your understanding: <subtitle>` heading an interactive quiz wherever it sits, and warns below 3 questions. **Next:** he studies the pilot; if it feels right, write the rule into COURSE-STANDARD and roll it out lesson by lesson.
- [x] **CG: Chaikin from his own notes** (raised 2026-12-01; closed 2026-12-01: the notes are lost, so lesson 18 stays as the standard quarter/three-quarter version). His lecturer taught Chaikin's algorithm before Bézier; `computer-graphics/18-chaikins-algorithm.md` exists (standard quarter/three-quarter version) but his notes weren't found in the vault. Waiting on where the notes are, then match the lesson to how the lecturer taught it.

**Projects per subject: one or several** (survey 2026-11-29, his request; rule in COURSE-STANDARD §8; he confirms before each subject is converted). Lesson counts in brackets.

*One project drives the subject* (the subject is one coherent thing you build or do):
- Each backend framework (Axum 41, net/http 29, Express 29, and the stubs): **1**, the Mama Put API, kept on purpose so frameworks compare.
- Each frontend framework (Three.js, GSAP, Framer Motion, Sanity, React): **1** each (e.g. Three.js: a 3D product viewer).
- Each language (Python, Rust, Go, C, C++, C#, Java, Swift, Kotlin, Dart): **1** each, a real tool written in it (a CLI, a small server).
- Cybersecurity (83): **1**, the engagement against a target you own (Juice Shop → VPS); a defensive lab is optional.
- Research (9): **1** study, written up as a paper.
- Compilers (12), programming-language theory (8), theory of computation (9): **1** each (a compiler; an interpreter; an automata simulator).
- OS (12), computer architecture (13), how computers work (34): **1** each (a tiny kernel; a CPU in a simulator; trace one program from keypress to pixels). Shares ground with build-your-own.
- Databases (14), git (17), networking (16), data engineering (10), mobile (14), desktop, game development (8), GPU and parallel computing (8), systems engineering (8), software engineering (4), using AI (8), astronomy (10, an observing log), information theory (8, a compressor): **1** each.
- Engineering design and prototyping (36, SSG 532): **1** prototype taken from idea to test.

*Several projects make sense* (the subject spans different kinds of work):
- **Machine learning (80): 4** — tabular forecast (Mama Put, built), photo classifier, text classifier, game agent.
- **Artificial intelligence (48): 3** — a route planner (search), a game player (minimax), a scheduler (constraint satisfaction), with logic as an optional fourth.
- **DevOps (80): 3** — ship one app (containers, CI/CD), run it on infrastructure as code, then observe and operate it (monitoring, on-call, incidents).
- **DSA (68): 3** — your own collections library, a route finder (graphs), and an autocomplete or search tool (tries, heaps, hashing).
- **Web3 (54): 3** — token and wallet, a smart-contract app, an indexer or explorer.
- **Mathematics (74): 3–4** small tools, one per area (a plotter, a statistics report, a numerical solver), alongside the worked problems that carry most of it.
- **Control theory (58): 3** — cruise control, DC motor speed with PID, an inverted pendulum; simulated first.
- **Systems simulation (38): 3** — a bank queue, an inventory system, a road junction.
- **Architecture (30): 3** system designs of growing size (a URL shortener, an ordering platform, a chat system).
- **Computer graphics (33, SSG 511): 2** — a 2D raster library from scratch (lines, circles, fill, clipping), then a 3D renderer.
- **Mechatronics (25): 2** — model and simulate one system (motor or mass–spring), then a robot arm's kinematics and control.
- **Robotics (14): 2** — a mobile robot in simulation, a robot arm.
- **AI engineering (19): 2–3** — a RAG assistant, an agent with tools, an eval harness around both.
- **Engineering economics (38): 2** — appraise a small business plan, a replace-or-keep decision.
- **Planning and scheduling (35): 2** — schedule a building project (CPM/PERT), schedule a factory floor.
- **Operations research (14): 2** — a product-mix linear program, a transport or assignment problem.
- **Data analysis (9), data science (7): 2** each — one analysis report, one model-backed study.
- **Digital signal processing (10), hardware (10), continuum mechanics (14): 1–2** each (an audio filter; circuit builds; a stress simulation).
- **Frontend core: 2** (a content site, an app); **backend core** and **concepts** have none of their own: they point at the framework and language projects.
- **Build your own: 24**, one per guide (see its own thread).

**Backend roadmap: every concept in core backend and every framework** (raised 2026-11-29, his notes in the gitignored `backendsomething.md`; decided 2026-11-29: core sections follow his roadmap stages, the 4 UI-only checks go to frontend, stage 12's five systems are built as Mama Put features, first batch = core section 02)

Stage 1 (languages, DSA, memory, concurrency, design patterns) is covered by other subjects. From stage 2 on, every concept gets a lesson in core `backend/` (at backend depth, linking the deep lesson where another subject has one), and every framework's Mama Put API builds it. Lessons over ~1,500 words are split into numbered parts. Every lesson needs its quiz, pictures (`scripts/diagrams/backend_*.py`) and "Done when".

- [x] **Sections renumbered into roadmap order** (2026-11-29), links updated vault-wide: 01 Foundations, 02 Networking & Protocols (new), 03 API Engineering (was 02 API design, plus rate limiting and idempotency moved in from cross-cutting), 04 Structuring (was 03), 05 Database Internals (was 04), 07 Auth (was 05), 08 Cross-cutting (was 06), 15 Testing & Hardening (was 07 Practices). 06, 09–14 and 16 are new and still to write.
- [x] **Core 02 Networking & Protocols** (2026-11-29, 14 lessons): TCP/IP 1–2, HTTP Internals 1–2, TLS 1–2, DNS, REST, GraphQL and gRPC 1–2, Real-time 1–5 (the four ways and SSE by hand, the WebSocket handshake by hand, frames, keeping connections alive, scaling across servers). The learner builds a `wire/` folder with only Node built-ins; 12 TypeScript labs, all run and passing; 20 pictures from `scripts/diagrams/backend_networking.py`, each asserting its numbers; every lesson has a quiz. Not done: `in-other-languages.md` companions (Go, Python, Rust and so on) for these lessons.
- [ ] **Core 02 companions**: an `in-other-languages.md` beside each of the 12 lessons with labs (Go, Python, Rust, Java, C#, and C where it makes sense), same shape as the section 04 companions: the idiomatic way, what the language changes, one verified example.
- [x] **Core 03 API Engineering**: 9 lessons, each with a TypeScript lab building an `api/` folder. Auth stays its own section 07; OpenAPI/contracts left for later. **Done (2026-11-29):** 01 REST Resources 1 (rewritten from the old "APIs" lesson, which only repeated core 02's style comparison), 02 REST Resources 2 (problem+json, 400/422/404/409/500, `safe()` boundary), 03 Versioning (URL versions, one order two views, `Deprecation`/`Sunset`/`Link`, counting v1 callers); 7 pictures from `scripts/diagrams/backend_api.py` (asserts the kobo/naira price, the `Deprecation` timestamp and the 211 days to sunset); quizzes; links to the three moved lessons fixed vault-wide; labs 01–03 pass and `--drift-only` passes again. **To check by hand:** lesson 01 Step 3 says a bad JSON body stops the whole server (Node 15+ ends the process on an uncaught promise error, so curl prints `Empty reply from server`); run it once and fix the lesson if Node does anything else. **Done (2026-11-29, later):** 04 Pagination 1 (sort with a tie-breaker, `OFFSET`/`LIMIT`, offset pages repeating order 8 and skipping order 7, rows read 20/2,000/20,000, total counts, when page numbers are fine) and 05 Pagination 2 (row-comparison keyset query and its index, opaque base64url cursor, `Link: rel="next"`, what cursors can't do, choosing); labs pass (4 and 5 tests); 4 more pictures in `backend_api.py`; `LIMIT` and `OFFSET` added to the glossary. **Done (2026-11-29, last):** 07 Rate Limiting 2 (token bucket with no timer, 429 + `Retry-After` + `RateLimit-*`, 4 servers letting 40 through vs 10 with one shared bucket, read-then-write letting 20 of 20 through a 5-token bucket vs 5 atomically, the Redis Lua script) and 09 Idempotency and Retries 2 (key store with replay/409/422/failed-work/expiry, full-jitter retrying client honouring `Retry-After`, lost answer retried makes one order, the Postgres transaction); labs pass (5 and 7 tests); 9 more pictures in `backend_api.py`; `IETF` and `NTP` in the glossary. All 9 lessons now exist. 06 Rate Limiting 1 (fixed window, sliding log and sliding counter run on the same requests: 200/100/101 at the boundary; keys; `clientIp` reading `X-Forwarded-For` from the right) and 08 Idempotency and Retries 1 (three outcomes, set-don't-add, key protocol, what to retry, 27× amplification, a circuit breaker lab) rewritten to the standard (2026-11-29); 7 more pictures. **Section done: all 9 lessons, 9 labs.** Not done: `in-other-languages.md` companions, as for core 02.
- [x] **Core 05 Database Internals**: 13 lessons planned (2026-11-29, listed in the section index; B-trees and LSM trees split into two parts), each with a TypeScript lab growing a `store/` folder against a real PostgreSQL (`labs/shared/with-postgres.sh` beside each lesson, `pg` 8.23.1), linking `databases/` for depth: 01–02 Indexes, 03–04 B-Trees and LSM Trees, 05–06 Query Plans, 07–08 Transactions, 09–10 Isolation Levels, 11 ORMs and N+1, 12 The Connection Pool, 13 Migrations on a Live Table. "Databases in the Backend" stays until 07, 11 and 13 replace it, then goes (fix links to it). **Done (2026-11-29):** 01 Indexes 1 (Seq Scan of 1,149 pages vs 7 with an index on phone, inside the B-tree with leaf boundaries and table pages read from `pageinspect`, ~600 entries a page so levels grow slowly, the primary key's 3-page lookup) and 02 Indexes 2 (the kitchen query three ways, column order, PostgreSQL 18 skip scan vs a 20,000-value leading column, `lower(email)` and expression indexes, 186,376 vs 502,392 bytes of WAL for 1,000 inserts, `idx_scan = 0`); labs pass (3 and 9 tests); 8 pictures from `scripts/diagrams/backend_db.py`; `LSM` in the glossary. The lab corrected one claim while writing: a customer with 5 orders still gets a `Sort` on `(phone, created_at)`; only one with 2,000 gets the backward index scan. **Done (2026-11-29, later):** 03 B-Trees and LSM Trees 1 (a write in four steps, page splits, `bigint` vs UUIDv7 vs UUIDv4 primary keys measured: 276/388/about 530 pages, leaves 90/90/about 65% full, 11/13/about 460 pages dirtied by 1,000 inserts; choosing an id; a random `order_id` index about 80% full) and 04 B-Trees and LSM Trees 2 (an `LsmStore` built by hand: 40 runs from 40,000 writes, reads checking 1, 10 and 40 runs, tombstones, compaction to 9,999 entries, a range check that skips everything with ordered keys and nothing with random ones; choosing between the designs); labs pass (3 and 7 tests; lab 03 repeated 6 times, since UUIDv4 numbers vary); 9 more pictures in `backend_db.py`. **Done (2026-11-29, last):** 05 Query Plans 1 (reading a plan bottom up, cost = 1,149 + 1,000 + 250 = 2,399, startup cost, the daily report's Nested Loop at about 2,685 becoming a Hash Join at about 21.6 with an index), 06 Query Plans 2 (`EXPLAIN ANALYZE`, `worstGuess`; 33,266 refunds with stale statistics: a guess of 1, 33,266 loops, about 100,000 pages, then a Hash Join at 969 after `ANALYZE`), 07 Transactions 1 (a half-finished order without a transaction, `withTransaction`, `pool.query("BEGIN")` landing on two connections), 08 Transactions 2 (the last plate sold twice, atomic `UPDATE`, `FOR UPDATE`, version column, each race stepped on two connections), 09 Isolation Levels 1 (the report at Read Committed giving 10,000,000 / 41, Repeatable Read giving 40, no dirty reads, `40001` on update), 10 Isolation Levels 2 (Ada and Bayo both going home at Repeatable Read, Serializable refusing one, `withRetry`, `FOR UPDATE` without Serializable), 11 ORMs and N+1 (501 vs 2 vs 1 queries, about 860 ms vs 8 ms with 1 ms per round trip), 12 The Connection Pool (4 waves and a 300 ms wait, a leak ending in `timeout exceeded`, 3 pools = 30 of `max_connections` 100), 13 Migrations on a Live Table (instant vs rewriting `ALTER`s by filenode, the lock queue blocking a 1 ms read, `lock_timeout` giving up in 300 ms, `CREATE INDEX CONCURRENTLY` outside a transaction, a 101-batch backfill). All 13 labs pass against PostgreSQL 18.6 (the racy ones run 3 to 6 times in a row); 36 pictures in all from `backend_db.py`; 7 SQL terms (`ALTER`, `ANALYZE`, `BEGIN`, `EXPLAIN`, `INSERT`, `UPDATE`, `WHERE`) and `JPA` added to the glossary. "Databases in the Backend" removed and its id retired; its links now point to lessons 11, 12, 13 or the section index. **Section done: 13 lessons, 13 labs.** Not done: `in-other-languages.md` companions, as for core 02 and 03.
- [x] **Core 06 Data Modelling** (new): normalisation, denormalisation, partitioning, sharding, read replicas. 10 lessons planned (2026-11-29, listed in the section index), each with a TypeScript lab growing `store/model/` against a real PostgreSQL (`labs/shared/with-postgres.sh`, `pg` 8.23.1): 01–02 Normalisation, 03–04 Denormalisation, 05–06 Partitioning, 07–08 Read Replicas (the lab needs a second cluster made with `pg_basebackup`), 09–10 Sharding. Pictures in `scripts/diagrams/backend_model.py` (`bm-`). **Done (2026-11-29):** 01 Normalisation 1 (a wide table of 10,000 orders: one address with 2 answers after a 1-row update, abacha refused with `23502`, deleting 2025's 8,759 orders leaving 249 of 2,000 customers; split into customers, dishes and orders: 1-row update, 156 pages vs 111, the join) and 02 Normalisation 2 (`LIKE '%rice%'` counting 500 vs 250, one row per dish, `breaks` testing A → B with `GROUP BY … HAVING`, 2NF and the price paid vs the menu price: December's takings ₦3,605,400 vs ₦3,791,400, 372 jollof plates × ₦500; 3NF and Yaba's two fees, an areas table); labs pass (7 and 6 tests); 11 pictures; `LIKE` and `BCNF` in the glossary. **Done (2026-11-29, later):** 03 Denormalisation 1 (the customers page at 420 pages counted vs 22 from `order_count`/`spent_kobo`, `drifted` finding Ada at 25 vs 24 after an un-updated refund, a trigger keeping both copies right, about 1.8 times the WAL for 1,000 inserts, the hot row stepped on two connections), 04 Denormalisation 2 (`daily_sales` reading 4 pages vs 834, 65 → 66 only after `REFRESH`, a reader waiting on a plain refresh and not on `CONCURRENTLY`, `55000` without a unique index), 05 Partitioning 1 (12 monthly partitions, March's 179 refunds at 84 pages vs 960, pruning with parameters, all 12 for `phone` or `date_trunc`, `23514` with no partition, a default partition), 06 Partitioning 2 (`0A000` for a key without `created_at`, `DELETE` of 8,927 rows at about 502 KB of WAL leaving 960 pages vs about 12 KB for `dropMonth`, `id` alone reading 11 partitions and 26 pages vs 3, a duplicate id across months, the default-partition `23514` trap), 07 Read Replicas 1 (a real streaming replica from `pg_basebackup -R` in `labs/shared/with-replica.sh`, lag of 200 bytes for 1 order and 165,920 for 1,000 with replay paused, the read-your-own-write 404, `25006` on the replica), 08 Read Replicas 2 (`Router` routing by each user's last-write LSN: Ada 6 from the primary and Bayo 5 from the replica, 1 vs 100 after catch-up; failover with the replica cut off losing a confirmed order, then split brain), 09 Sharding 1 (4 databases by `crc32(phone) % 4`: 500 customers each, one-shard lookups, fan-out of 1,250 jollof each, `latest(20)` merged, an office account putting 42% of orders on shard 1), 10 Sharding 2 (`% 4` → `% 5` moving 1,602 of 2,000 vs 378 with 64 buckets and 12 reassigned, `moveBucket` across 5 databases, identity ids clashing 400 → 100, `uuidv7()` 20,000 unique). All 10 labs pass against PostgreSQL 18.6 (the lock and replica labs run 4 times each); 36 pictures in `backend_model.py`, with shard and bucket counts recomputed by Python's `zlib.crc32`; `DDL`, `LSN`, `PL` and `REFRESH` added to the glossary. **Section done: 10 lessons, 10 labs.** Not done: `in-other-languages.md` companions, as for core 02, 03 and 05.
- [x] **Core 09 Caching** (new): Redis, cache-aside, write-through (and write-behind), invalidation, distributed caching. 8 lessons (planned and written 2026-11-29), each with a TypeScript lab growing `cache/` against a throwaway PostgreSQL and one or more Redis-compatible servers (`labs/shared/with-stores.sh`, `NODES=n`; the machine's `redis-server` is Valkey 9.0.7; `redis` client 6.3.1, `pg` 8.23.1), linking `architecture/02-building-blocks/02-caching` for the theory. **Done (2026-11-29):** 01 Redis 1 (expiry, 100 read-add-write views counting 1 vs `INCR` 100, a hash at 72 bytes, 2 MB full: `noeviction` keeping about 5,700 of 20,000 and refusing the rest with `OOM`, `allkeys-lru` keeping about 7,300), 02 Cache-Aside 1 (the menu at about 52 ms vs about 1 ms, 1 query in 200, 3 queries in 2.5 s with a 1 s TTL, a stale sold-out dish, Redis down served from the database), 03 Cache-Aside 2 (a 100-query stampede cut to 1 by a `SET NX PX` lock, 1,000 missing-order lookups cut to 1 by caching `none`, jitter spreading 1,000 expiries over about 13 seconds), 04 Write-Through and Write-Behind (100 vs 0 read queries for delete-on-write vs write-through, a failed dual write, 10,000 views in 10 flushes, 700 views lost to `FLUSHALL`), 05 Invalidation 1 (the delete-on-write race stepped with a `between` hook: stale for 3,600 s; fixed by a 1 s TTL, a second delete after 200 ms, and a Lua `FILL_IF_NEWER` version check), 06 Invalidation 2 (10 area pages: tags deleting exactly 10, a namespace version leaving 10 orphans, `SCAN` taking about 970 calls among 100,000 keys), 07 Distributed Caching 1 (three `ApiServer`s: local-only 200 of 300 stale, shared Redis 0 stale but 3,000 GETs, two levels 3 GETs, pub/sub 0 stale, a missed message stale until the 500 ms local TTL), 08 Distributed Caching 2 (four real Valkey nodes: modulo vs a 200-point ring, removing a node 6,672 vs 3,400 misses, adding one 7,546 vs 2,487, a dead node 3,422 misses and no errors, a hot key 3,000 on `cache-1` vs 1,000 each for three copies). All 8 labs pass (the timing ones run 4 times each); 24 pictures in `scripts/diagrams/backend_cache.py` (`bc-`), lesson 08's spreads recomputed with Python's `zlib.crc32`; `INCR`, `SCAN` and `SET` added to the glossary; `backend/index.md` gains section 09 and loses 06 and 09 from "Coming next". **Section done: 8 lessons, 8 labs.** Not done: `in-other-languages.md` companions, as for core 02, 03, 05 and 06.
- [x] **Core 10 Messaging & Async** (new; all 9 lessons written by 2026-11-30, checked 2026-12-01: only the live runs are left, and they're tracked in `labs/README.md`): queues and background workers, RabbitMQ, Kafka, Azure Service Bus, dead-letter queues. 9 lessons planned (2026-11-29, listed in the section index), each with a TypeScript lab growing `jobs/`: 01–02 Queues and Workers (PostgreSQL only, `labs/shared/with-postgres.sh`, `pg` 8.23.1), 03–04 RabbitMQ, 05–06 Kafka, 07 Azure Service Bus, 08–09 Dead-Letter Queues. Pictures in `scripts/diagrams/backend_messaging.py` (`bq-`). **Brokers (decided 2026-11-29):** RabbitMQ and Kafka run in podman (`rabbitmq:4` and `apache/kafka-native`, about 300 MB together; the laptop had about 1.8 GB of RAM free), started and removed by each lab's `labs/shared/` script. The Service Bus lab is written against the emulator but not run (it needs a SQL Server container wanting about 2 GB of RAM): log it in `labs/README.md` under "Live runs still to do". **Done (2026-11-29):** 01 Queues and Workers 1 (50 orders at about 1,130 ms texting inside the request vs about 260 ms adding a job in the same transaction, the provider down failing an order that was saved, a sold-out order rolling back its job, 4 naive workers sending 397 texts for 100 jobs, `UPDATE … FOR UPDATE SKIP LOCKED` sending exactly 100 at 25 a worker, 1 worker about 2,300 ms vs 4 about 610 ms, `FOR UPDATE` alone waiting 300 ms for the lock then taking job 2) and 02 Queues and Workers 2 (a job stuck `running` for ever, a 300 ms lease handing it to another worker as attempt 2, a 600 ms job texting twice without a heartbeat and once with one, retries after about 106, 207 and 410 ms, `failed` after exactly 5 attempts, `stop()` at 250 ms leaving 3 done, 17 queued and none running, `SIGTERM`); labs pass (8 and 7 tests, each run 4 or more times); 11 pictures; `SKIP` and `LOCKED` in the glossary. The lab corrected one claim while writing: a `FOR UPDATE` claim without `SKIP LOCKED` doesn't come back empty once the lock is released; PostgreSQL moves it on to the next row. Images pulled (`rabbitmq:4-alpine` 178 MB, `apache/kafka-native:4.1.1` 144 MB). From 03 on, lessons are written first and run later (the new rule in COURSE-STANDARD §8 item 5): each gets a "Not run yet" line and a row in `labs/README.md`. The Service Bus emulator and SQL Server (about 2 GB) are not pulled: ask before pulling. **Written, not run (2026-11-29 to 2026-11-30):** 03 RabbitMQ 1, 04 RabbitMQ 2, 05 Kafka 1, 06 Kafka 2, 07 Azure Service Bus, 08 Dead-Letter Queues 1, 09 Dead-Letter Queues 2, each with a lab, a "Not run yet" line and a row in `labs/README.md` (all 7 pass the drift check); 21 more pictures (`bq-`, 32 in all, every number asserted in the script); quiz ids and lesson/bite ids assigned; `DLT` and `DLX` in the glossary; section and backend indexes list all 9. **Next:** run the 6 RabbitMQ/Kafka labs one at a time when the laptop is idle, correct the lessons and pictures from the real output, and clear their rows; the Service Bus lab waits until pulling the emulator and SQL Server (about 2 GB) is agreed. Then section 11, System Design.
- [ ] **Core 11 System Design** (new): horizontal scaling, load balancing, service discovery, CQRS, event-driven architecture. Links `architecture/`. **Written, not run (2026-11-30):** 9 lessons, each with a TypeScript lab growing `scale/`: 01–02 Horizontal Scaling (processes sharing a port with `reusePort`; cart and rate limit in memory against Redis), 03–04 Load Balancing (a balancer written by hand: round robin against least connections, health checks, GET retries, draining), 05 Service Discovery (a Redis sorted-set registry with heartbeats and a TTL), 06–07 CQRS (a read model in the same transaction; a projector from an events table, following `pg_snapshot_xmin` instead of ids so late commits aren't lost), 08–09 Event-Driven Architecture (calls against events with a `deliveries` table; idempotent subscribers, sequence numbers, upcasting). Labs use local PostgreSQL/Redis or nothing (no containers); all 9 pass the drift check and are listed in `labs/README.md`. 22 pictures in `scripts/diagrams/backend_design.py` (`bs-`), numbers worked out from each lab's settings and asserted. **Next:** run the 9 labs.
- [ ] **Core 12 Microservices**: service boundaries (move 04/05 modular monolith here or link it), saga, outbox, distributed transactions (2PC and why to avoid it), API gateways. **Written, not run (2026-11-30):** 8 lessons with TypeScript labs growing `services/`, one PostgreSQL database per service in one throwaway cluster (`dbs.ts`): 01–02 Service Boundaries (asking against a copy of prices; call depth, degrading, availability; links 04/05 rather than moving it), 03–04 The Outbox (dual write vs outbox; `SKIP LOCKED`, advisory-lock leader, `LISTEN`/`NOTIFY`, cleanup), 05 Distributed Transactions (`PREPARE TRANSACTION`; its lab's `with-postgres.sh` sets `max_prepared_transactions`), 06–07 Sagas (orchestrator with compensations; saga log, idempotent steps, recovery), 08 API Gateways (HMAC token, identity header, rate limit, aggregation). All 8 pass the drift check and are in `labs/README.md`; 16 pictures in `scripts/diagrams/backend_services.py` (`bm-`). **Next:** run the 8 labs.
- [ ] **Core 13 Cloud & Infrastructure** (new): Docker, Kubernetes, Terraform, CI/CD, one cloud provider, all from the backend's side. Links `devops/`. **Written, not run (2026-11-30):** 8 lessons: 01–02 Containers (podman: naive vs multi-stage image, `.dockerignore`, layer cache; env config, PID 1 ignoring `SIGTERM`, `--init`, shell entrypoints), 03–04 Kubernetes (kind cluster via `with-kind.sh` with its own kubeconfig: Deployment, Service, self-healing, scaling; probes, rolling update under load, liveness restart, OOMKilled), 05 Infrastructure as Code (Terraform `docker` provider against podman's socket: plan, no-op, drift, replacement), 06–07 CI/CD (GitHub Actions + `ci.sh` run on copies against PostgreSQL; expand and contract across four releases), 08 A Cloud Provider (AWS mapping and costs, no lab). 7 labs pass the drift check and are in `labs/README.md`; kind, kubectl and Terraform aren't installed, and labs 01–02 pull node images: ask before installing or pulling. 11 pictures in `scripts/diagrams/backend_cloud.py` (`bk-`). **Next:** run labs 06–07 (local PostgreSQL only), then the container labs once the images are agreed.
- [ ] **Core 14 Production Engineering** (new): observability, distributed tracing, chaos testing, SLOs and SLIs, performance profiling. **Written, not run (2026-11-30):** 6 lessons with Node-only labs growing `ops/` (no installs): 01–02 Observability (structured logs, request ids, redaction; counters, histograms, `/metrics`, percentiles vs mean, cardinality), 03 Distributed Tracing (hand-written spans and `traceparent`, slowest own-time step, broken propagation, head sampling; points to OpenTelemetry), 04 SLOs and SLIs (30 days of per-minute counts with three incidents; budget, burn rates, multi-window alerts, checked by a separate Python simulation), 05 Chaos Testing (a chaos proxy; timeout, retries with jitter, circuit breaker), 06 Profiling (`--cpu-prof` profile parsed by code, event loop delay, leak via live heap with `--expose-gc`). All 6 pass the drift check and the strip-only syntax check, and are in `labs/README.md`; 9 pictures in `scripts/diagrams/backend_ops.py` (`bo-`). **Next:** run the 6 labs (cheap: Node only).
- [ ] **Core 15 Testing & Hardening**: convert testing and best practices; Load Testing 1–N (smoke, average load, stress, spike, soak, breakpoint; plus load-testing WebSockets, auth token pools, reading percentiles); his scenarios as "break it on purpose" lessons, grouped: accounts (duplicate signup, wrong password many times, many reset links, expired reset link, protected pages signed out, back button after logout, access revoked after logout or deletion), input (empty forms, very long text, wrong file type, too-large file, missing or invalid URLs, empty states), money and flaky networks (double-click pay/submit, refresh mid-transaction, slow connection, disconnect halfway), and operations (signup/payment/reset emails, errors recorded correctly, no private data in the browser console, backup restored in an isolated staging environment). **Written, not run (2026-11-30):** 11 lessons. 01 Best Practices unchanged. 02 and 03 rewritten in place as folders (`labs/make_lesson_folder.py` rewrote 25 files' links; ids kept, old section ids reused where content moved, "Seen in the wild" kept): 02 Testing a Backend 1 (fake vs PostgreSQL: `sum()` as a string; isolation by truncate vs rollback), 03 Load Testing 1 (hand-written open/closed load generator, smoke, average, coordinated omission, k6). New: 04 Testing a Backend 2 (injected clock, Lagos-midnight bug, 401/403 BOLA, flaky causes), 05 Load Testing 2 (stress, breakpoint, spike with load shedding), 06 Load Testing 3 (token pool, soak leak, 500 WebSockets with `ws` 8.18.3), 07–08 Breaking It: Accounts (signup race, lockout without enumeration, reset links; signed vs stored sessions, no-store, revocation), 09 Input (11 strange inputs, trusting vs careful), 10 Money and Flaky Networks (idempotency keys, refresh, disconnect, slow headers), 11 Operations (email outbox, error ids, allowlist, backup restore drill). All 10 labs pass drift and strip-only syntax checks and are in `labs/README.md`; 15 pictures in `scripts/diagrams/backend_testing.py` (`bt-`). The 4 UI checks stay with the frontend item below. **Next:** run the labs (all local; only 06 needs the `ws` install).
- [ ] **Frontend: the 4 UI checks** (small phone, keyboard only, images turned off, across browsers) taught in the frontend subject; core 15 links them.
- [x] **Core 16 Build Real Systems** (done 2026-12-01): URL shortener, payment processing, notification platform, distributed job scheduler, real-time messaging (live chat over PostgreSQL `LISTEN`/`NOTIFY`, not Redis). All 5 lessons written with labs (not run, drift-checked, in labs/README "Labs not run yet"); 11 `br-` pictures drawn by `scripts/diagrams/backend_systems.py`; section and backend index updated; ids assigned. The frameworks build each one as a Mama Put feature later.
- [x] **Core: convert the existing old-style lessons** in 01, 04, 07 (everyday picture, numbered terms, pictures, quiz) and split the long ones (Request Lifecycle ~7,900 words, By Layer vs by Feature ~6,700, Runtime and Concurrency Models ~6,700, Best Practices ~4,300). **08 done (2026-12-01):** 5 notes became 8 lessons with Node-only labs growing `api/` (Validation and DTOs 1–2, Configuration and Secrets, Error Handling, Security Headers and CORS 1–2, File Uploads 1–2), not run, drift-checked, listed in labs/README; 12 `bx-` pictures from `scripts/diagrams/backend_crosscutting.py`; old ids kept in each part 1, links moved vault-wide. **07 done (2026-12-01):** 3 notes became 9 lessons with Node-only labs growing `api/` (Authentication 1–4: passwords, sessions, signed tokens, API keys; Authorization 1–2: roles and ownership, policies in one place; OAuth 1–3: the flow with PKCE against a fake provider, real providers' quirks, account linking), not run, drift- and strip-only-syntax-checked, listed in labs/README; 18 `bau-` pictures from `scripts/diagrams/backend_auth.py` (`ba-` was already section 03's); old ids kept in 01, 05 and 07, links moved vault-wide; `ABAC` added to the glossary. **01 done (2026-12-01):** 4 notes became 9 lessons with Node-only labs growing `server/` (What a Backend Is; HTTP Servers; The Request Lifecycle 1–3: nine stages and the onion, an honest boundary, order matters; Runtime and Concurrency Models 1–4: three models and Little's law, the event loop measured, Node's hidden queues, the limits really in charge), switched to Mama Put's data, not run, drift- and strip-only-syntax-checked, listed in labs/README (the two old verified labs were split into the new ones, so their rows moved to "Labs not run yet"); 30 `bf-` pictures from `scripts/diagrams/backend_foundations.py`, including a simulated p99 signature (p50 2 ms, p99 184 ms); old ids kept in 01, 02, 03 and 06, links moved vault-wide (the two "event loop" links go to part 2); `BFF` and `HTMX` added to the glossary; two corrections in the old runtime note (the thread queue grows by 50 a second, not 100; about 4.5% of requests hit a block, not 1%); LANGUAGE-COVERAGE.md refreshed. **04 done (2026-12-01):** 5 notes became 12 lessons, each with a Node-only TypeScript lab growing `api/` and switched to Mama Put (Layers 1–2; Organising by Layer vs by Feature 1–4: the idea with a hand-made boundary checker, then Express and React, NestJS and Django, Flask and the compiled languages; Dependency Injection 1–2; Hexagonal and Clean Architecture 1–2; Modular Monolith to Services 1–2). The verified labs moved with their code and still match it word for word: ESLint (part 2), Django (part 3), Flask and the compiled-language companion (part 4), the hexagonal checkout (Hexagonal 2) and the event bus (Modular Monolith 2); the scope-bug lab was renamed to Mama Put (Ada, Bola) and so is "not run" again. New labs, not run, in labs/README: Layers 1–2, Organising 1, DI 1–2, Hexagonal 1 (pure pricing in kobo), Modular Monolith 1 (strangler-fig router; its counts 99/258/508 of 1,000 asserted in the picture script). 46 `bl-` pictures from `scripts/diagrams/backend_structuring.py`. Old ids kept in 01, 03, 07, 09 and 11; the five "Key insight" bites retired; `IoC` added to the glossary; section and backend indexes rewritten; LANGUAGE-COVERAGE.md regenerated. **Still long:** `python3 scripts/long-bites.py backend/04-structuring-a-backend` reports 57 long bites, mostly single lab files shown whole (splitting them means splitting the lab files) and the quizzes. Core 02 companions can start now.
- [ ] **Express next**: all 29 lessons run 3,000–8,000 words, so split each into parts (about 80–90 lessons), then add the missing Mama Put steps so the project covers every core concept: WebSockets in depth (lesson 20 is SSE plus a mention), load testing scenarios, his scenarios as tests, TLS and DNS at deploy, `EXPLAIN` and isolation levels on orders, partitioning and read replicas, cache strategies, RabbitMQ/Kafka/Service Bus with dead-letter queues, horizontal scaling behind a load balancer, CQRS, saga and outbox, API gateway, Kubernetes and Terraform, tracing, chaos, SLOs, profiling, and the five stage-12 features.
- [ ] **Then the other frameworks** (Axum, net/http, then the stubs) to the same list.

**Tool subjects split out, and practical subjects brought to standard** (raised 2026-11-29, his request; ML mocks first, then these, one at a time when he picks)

- [ ] **Game development to the standard.** 8 lessons now, mostly theory (game loop, graphics, physics, AI, multiplayer, production), with project ideas only in `projects.md`. Rebuild to COURSE-STANDARD §8: one game built step by step through the core lessons (e.g. a 2D platformer: loop, input, physics and "feel", enemies, sound, menus, a shipped itch.io build), "Done when" each lesson, and the engine-independent theory kept.
- [ ] **Unreal Engine, Unity and Godot as subjects of their own**, in a subject group like `backend/frameworks/` (e.g. `game-development/engines/` with `subject_group: true`). Each teaches the whole game-development course the way that engine does it (Unreal in C++ and Blueprints, Unity in C#, Godot in GDScript) and builds the same game, so engines compare the way frameworks do, plus engine-specific projects where they fit (e.g. a 3D scene in Unreal). Fold the current `engines/godot.md`, `unity.md`, `unreal.md` overviews into their index pages; `from-scratch.md` stays with the core subject. **Scaffolded 2026-12-01, visible on EruditeMe (his call):** `godot.md`, `unity.md`, `unreal.md` moved to `game-development/engines/<engine>/index.md` (links moved vault-wide), `engines/index.md` got `subject_group: true`, and each index now opens with a "coming soon" blurb, the shared 2D platformer project and a 10-lesson plan (Unreal adds a small 3D scene). **Next:** write the lessons, one engine at a time.
- [ ] **Git made practical.** 17 lessons explain git well but the learner mostly reads. Rebuild so the learner works in a practice repository the whole way: every lesson has Step N commands run in it, the output they should see, "Your repo so far" and "Done when" (e.g. "`git log --oneline --graph` shows the merge"). Scenario repos that set up a situation (a conflict, a botched rebase, a lost commit) are made by a script in `git/data/` so anyone can download and break them. The `projects.md` ladder (disaster drill, bisect, hooks, PR workflow on yourself) becomes the project lessons.
- [ ] **Database engines as subjects of their own**: PostgreSQL, MySQL, MongoDB, Cassandra, and others worth it (Redis, SQLite; consider DynamoDB, Neo4j, Elasticsearch). Same model as the backend frameworks (Axum, net/http): each teaches every concept of the databases subject (modelling, queries, indexes, transactions, concurrency, replication, backups, operating it) from that engine's side, and builds one shared project so engines compare (e.g. the Mama Put data layer: menu, orders, payments, analytics). The core `databases/` subject stays the engine-independent theory (it's SQL-only today, so it also needs a NoSQL-models lesson: document, wide-column, key-value, graph). Fold `mysql-reference.md` and `nosql-reference.md` into the new subjects. **Scaffolded 2026-12-01, visible on EruditeMe:** `databases/engines/` (`subject_group: true`) with PostgreSQL, MySQL, SQLite, MongoDB, Cassandra and Redis, each an index with a "coming soon" blurb, the Mama Put data-layer project and a 10-lesson plan in that engine's terms; `databases/index.md` points to it. **Next:** the lessons (PostgreSQL first, since the backend lessons use it), the NoSQL-models lesson in core `databases/`, and folding the two reference pages in.
- [ ] **Databases: fix the order, then the standard** (raised 2026-11-29). `00-your-first-sql.md` comes before `01-what-a-database-is.md`, so a learner types SQL before being told what a database is. The rule is that each lesson leads to the next and the learner is assumed to know nothing: start with what a database is (and why not just a spreadsheet or files), then the relational model, then the first queries. Renumber, fix links vault-wide, and check every lesson's "Before you start" only needs earlier lessons.
- [x] **WebSockets in backend and every framework**: folded into the backend roadmap thread below (core 02 Real-time 1–5, then every framework).
- [x] **Backend core to the standard**: folded into the backend roadmap thread below.

**Machine learning to the hands-on standard** (started 2026-11-29, his request: "the ML course isn't up to the standard I want")

- [x] **Section 01 rebuilt (8 lessons), with the Mama Put ML project begun.** Types of Learning 1–4 (his SSG 535 wording kept; unsupervised, semi-supervised, self-supervised and reinforcement each now as deep as supervised, with worked examples), Setting Up Your Workspace (new: Python, venv, pip, VS Code/Jupyter on all three systems, every term defined), The ML Toolkit (makes and explores the dataset), scikit-learn 1–2 (fit/predict worked by hand, fair test, baseline, scaler by hand, pipelines). 19 pictures from `scripts/diagrams/ml_foundations.py`, each asserting its numbers. Labs beside lessons 08–11 (renumbered 2026-11-29, see below); the dataset is downloadable from `machine-learning/data/`.
- [x] **Foundations split by job, models vs algorithms explained, and the sections reordered** (2026-11-29, his report: "I see models and I see algorithms and there's no place that explains the differences", and What Is a Model showed after Your First Model on EruditeMe). Cause: the subject index linked section 00 in a sentence, not a list item, and EruditeMe only reads list items, so 00's lessons landed at the end (after the mocks) and What Is a Model was picked up from 01's Related bullet. Now: section 01 starts with What Is AI, What Is a Model (rewritten to the standard) and a new 03 Models and Algorithms (least squares by hand, three algorithms on the same six days, one name for both, parameters vs hyperparameters); the old 01–08 became 04–11. Then, his order: 01 Foundations of ML, 02 Python and Data Tools, 03 Working with Data, 04 Probability and Statistics (just before classical ML, which uses Bayes), 05 Classical ML, 06 Model Evaluation, 07 Linear Algebra, Calculus and Optimisation (just before deep learning), 08 Deep Learning, 09 Computer Vision, 10 Sequence Models & NLP, 11 Other Architectures, 12 Building & Fine-Tuning, 13 MLOps. No section 00 any more. Maths kept in ML (not moved to `mathematics/`), linked to the deeper versions there. Links updated vault-wide, image paths fixed for the new folder depths, in-text "section NN" references renumbered, the question bank's sections reordered (its old 00 split into 02, 04 and 07), Mock 1 regenerated. Related bullets in ML section indexes that link inside the subject became plain lines. 4 new pictures in `ml_foundations.py`. Order checked with an emulation of EruditeMe's `lessonsOf`: 81 lessons in section order, then the papers, nothing unlinked or misplaced.
- [ ] **SSG 535 scheme of work for his classmates** (raised 2026-11-29, for another day: "so they know what to read"). Most of the course is section 01 (Foundations of ML) and section 05 (Classical ML). A week-by-week reading list in the order the course is taught, pointing at the lessons, the question bank and the mocks. Could be an EruditeMe **course** (a list of links across subjects, so it can also pull in probability from 04 and metrics from 06). He wrote "SSG 532": check which code is right.
- [x] **Rewrite What Is AI, Actually (01/01) to the standard** (done 2026-12-02): opens "We hear AI and ML a lot… so what is AI?", then AI, ML and deep learning one beat each with spam as the running example, 3 new pictures (`ai-same-job`, `ai-rules-vs-learning`, `ai-deep-layers`). All of section 01 (lessons 02–11) reconnected the same way: each opens from the last lesson's question, each new term gets a "but what is that?" beat, stale references fixed (lesson 08 steps renumbered 1–10; lesson 11's "Lesson 05-01" KNN link), and lesson 04 got `ml-child-learns.svg`. Class-note wording untouched. Still long: the bites that show a whole lab file (lessons 09–11). "The kid version" renamed "Think of it like this" vault-wide the same day.
- [ ] **Runs still to do** (no scikit-learn here; the network was too slow to install it): `python3 labs/run.py setting-up-your-workspace the-ml-toolkit scikit-learn-1 scikit-learn-2`. Numbers in the lessons were computed in plain Python (least squares, group means, a plain KNN): first_model 67.2 / +25.3 / −15.6 / +21.0 / 77; compare_models 13.8 / 8.0 / 8.0; scaled_knn about 9.8 / 8.3 / 30.1 (KNN ties may move the last digit). If anything differs, fix the lesson, not the lab. Also check the `df.head()` layout and the `load_breast_cancer` outputs in lesson 06.
- [ ] **Sections 02–10 to the same shape**, one section per session: **02 done (2026-12-03):** 4 old notes became 8 folder lessons (Python for Data; NumPy 1–2; pandas 1–3; Visualisation 1–2), each a Mama Put step with a Python lab (`first_week.py` … `eda.py`), written not run (listed in labs/README "Labs not run yet"), drift-checked; 21 `dt-` pictures from `scripts/diagrams/ml_data_tools.py`, which asserts every quoted number against the real CSV; old ids kept in parts 1 (pandas 1 keeps the old pandas id, Visualisation 1 the old visualisation id); links moved vault-wide; `BI` and `NaN` added to the glossary. Teaching moments built in: groupby sorts weekdays A to Z, and temperature correlates 0.25 with plates only because rain drives both (confounder). Also fixed: section 01 labs 10–11 pointed at `06-the-ml-toolkit` for `make_data.py` (now `09-`). "Where we stopped", Step N, "Your project so far", "Done when", everyday picture, jargon defined as a numbered list, a picture per idea, code for every model, and the theory kept (hand calculations, exam-style questions; ML is SSG 535 with exams). **Several projects, not one** (decided 2026-11-29; he picks the final list):
  - *Mama Put sales forecast* (tabular, built in 01): 02 cleaning, date features, time splits and the growth trend; 03 classic models on it (regression, "sell out?" classification, customer clustering, PCA); 04 metrics and time-series cross-validation; 05 the same forecast as a PyTorch network; 09 SHAP; 10 served with FastAPI, MLflow and drift monitoring, called by the framework subjects' Mama Put API.
  - *Proposed second project, photos* (06): e.g. "is this plantain ripe?", a small image classifier with transfer learning.
  - *Proposed third project, text* (07): e.g. an SMS scam detector for Nigerian English and Pidgin messages, using `SelfTrainingClassifier` from Types of Learning 3.
  - *Proposed fourth project, an agent* (08): e.g. an Ayo (Oware) player trained with Q-learning; plus a recommender.
  Each new dataset goes in `machine-learning/data/` with its generator or source.
- [ ] **ML papers** (started 2026-11-29; `question-bank.md` done 2026-11-29: replaced `ssg-535-question-bank.md`, keeping all 8 of its questions (2 practice, 6 exam) in their sections, plus 26 new ones across sections 00–10, asserted by `bank()`; Mock 1 is now built from it; order agreed 2026-11-29: mocks and bank now, checkpoints later as sections are converted; section numbers changed in the 2026-11-29 reorder). Done: `mock-exam-4.md` (ID3 tree, five regression metrics with MAPE, log loss on two models, single tree vs random forest, a SOM step, weighted-criteria laptop choice and marginal analysis, kinds of learning, RL, recommenders), asserted by `mock4()`, so all four mocks are done; `mock-exam-3.md` (Bayesian network inference, pattern-recognition steps, nearest mean, Cohen's kappa, Gaussian vs Parzen vs KNN, SVM margin and a polynomial kernel by hand, LVQ updates, PCA variance shares, ILP grandparent rule, logistic regression), asserted by `mock3()`; `mock-exam-2.md` (new questions: Gini tree, multinomial naive Bayes with add-one, KNN Euclidean/Manhattan and scaling flipping the vote, three-class confusion matrix with macro averages and ROC points, K-means by hand with silhouette and elbow, overfitting table and 5-fold CV), asserted by `mock2()` in `ml_papers.py`; `mock-exam-1.md`, the real 2025/26 SSG 535 paper (6 questions, any 4, 2 hours, 15 marks each since only Q1 shows marks), **built from the bank by `scripts/diagrams/ml_papers.py`**, which asserts every number and draws the Q1 tree (edit the bank, rerun the script). To do: Checkpoint 1 after section 04 (21 lessons), Checkpoint 2 after 05 (45), Checkpoint 3 after 08 (60) (the sections ending nearest 25/50/75% of 81 lessons, after the 2026-11-29 reorder); Mocks 2–4 in the same format, new questions on decision trees, metrics, confusion matrices, KNN/kernels, clustering/ILP, overfitting, plus naive Bayes, Bayesian networks, PCA and pattern recognition which the real paper skipped; a `question-bank.md` beyond SSG 535 (decide whether it replaces or links `ssg-535-question-bank.md`). He may supply more SSG 535 papers.
- [ ] **Deepen the PCA and kernel-machine lessons** (03/19 and 03/16; found 2026-11-29 writing Mock 3). Neither works anything by hand: PCA needs a 2D covariance → eigenvalues → explained variance → projection example, and kernels a polynomial-kernel check ($K = (x \cdot y)^2 = \phi(x) \cdot \phi(y)$) and an RBF value. Mock 3 gives those formulas in the question until then; once the lessons teach them, drop the formulas from the questions.
- [ ] **Deepen the section 08 reinforcement learning lesson** (Q-learning worked by hand on the same street, the update equation with a picture).
- [ ] **ML testing layers:** question bank (done 2026-11-29), checkpoints at ~25/50/75%, 3–5 mocks in the SSG 535 exam format (Mock 1 = latest real paper). Do after the sections they cover are converted, or now for the classic-ML part, which is already exam material.
- [ ] **Move `~/.cache/mama-put-build` (155 GB, mostly Rust build output) into `workspace/`?** Ask first; probably clean the Rust `target/` folders instead of moving them.

**Build Your Own on EruditeMe** (raised 2026-11-29: "I don't see my build your own shit anywhere in eruditeme")

- [x] **Listed as it is (option a), 2026-12-01:** removed from `NOT_SUBJECTS` and EruditeMe's `NON_SUBJECT_FOLDERS`, 27 lessons got ids, and the CPU guide's four tracks got a numbered list (the table links weren't read as lessons). Still to do: bump EruditeMe's content submodule; consider option (b) below, since the guides have no quizzes and 80 bites run long; and decide whether the slug `build-your-own-shit` is fine in public URLs.
- [ ] Option (b), was: It's hidden on purpose in two places: `NOT_SUBJECTS` in `scripts/lesson-ids.py` and `NON_SUBJECT_FOLDERS` in EruditeMe's `src/content/constants.ts`. The 24 guides (1,500–2,500 words each, about 40,000 in all, `17-your-own-cpu/` has 4 parts) are build guides, not lessons: no quizzes, no "What … is" intro bite, and sections far longer than a screen. Choose: (a) list it now as it is (remove from both lists, run `lesson-ids.py --assign`, bump the content submodule), or (b) convert it to the lesson standard first (split each guide into numbered parts with Step N / Done when / quizzes, like research), then list it. Note: it fits the "several projects per subject" rule well, since each guide already is a project.

**Testing layers** (question bank, 1-hour checkpoints, 3–5 mocks; format in [[COURSE-STANDARD#Testing a whole subject: question bank, checkpoints and mock exams|the standard]])

- [x] AI pilot: question bank, Checkpoints 1–3, Mock Exams 1–4 (2026-11-26).
- [ ] AI question bank: add new questions to every section (from the lessons and adapted open-course exercises), not only the SSG 503 past-paper ones.
- [ ] Roll the three layers out to the other subjects, starting with those that have real exams (mechatronics, machine learning, computer graphics).
  - [x] **Computer graphics** (finished 2026-11-29). All three layers: `mock-exam-1.md` (the real SSG 511 2025/26 paper), `mock-exam-2.md` and `mock-exam-3.md` (new, same format: compulsory 35-mark Q1 + any three 10-mark questions); `checkpoint-1.md` (lessons 01–08, 52 marks), `checkpoint-2.md` (01–14, 58) and `checkpoint-3.md` (01–20, 53), linked in the index after lessons 08, 14 and 20, with app-marked `grid` and `points` questions for the pixel and transform work; `question-bank.md` (`kind: reference`) with Assignment A/B and the supplementary questions solved, plus new questions per topic and Part 2. Every number and answer picture asserted by `scripts/diagrams/cg_papers.py`. Left out of the bank, because their figures aren't in the source: B-2, B-4(iii), B-5, B-6(a). `32-ssg-511-question-bank.md` kept as the unsolved attempt-first list (coverage table renumbered, now points to the solved pages). Still open: Part 2 (lessons 21–29) has no checkpoint of its own; add one if he wants it.

**The picture rule across the vault**

- [ ] Sweep every subject for equation blocks with no picture, and lessons with no pictures at all; a script that lists them would make this trackable.
- [ ] Older mechatronics bites still marked LONG by `python3 scripts/long-bites.py mechatronics` (for example lesson 12's What an analogy is and the two RLC circuits, lesson 11's What changes, and what does not): split them.

**Projects as learning material**

- [ ] Turn private project notes into EruditeMe guided builds (like Mama Put), every one under a made-up name: employer, internship and client work rebuilt from general knowledge, and his own products (MyPaddie, Arete, strictenv, json-healer, fall detection) renamed too (decided 2026-11-25; own products renamed decided 2026-11-26). Raw project notes stay out of this public repo.
- [x] **Private gate for his raw project notes on EruditeMe** (started 2026-11-26). Notes from the private `knowledgebase-private` repo show only to him, behind a secret key (no database yet), on phone too. Built in EruditeMe at `/private` (2026-11-26): server fetches the private repo via the GitHub API (read-only fine-grained token), key checked server-side, signed httpOnly cookie, no-store everywhere, `.next/static` scanned clean. He has set it up and it's live (2026-11-26).
- [ ] **Interviews on EruditeMe, public and private** (started 2026-11-26). Format agreed and written in COURSE-STANDARD ("Interviews"), checked by `python3 scripts/check-interviews.py <folder>`. Decisions: private attempts get points and streak; screens 25, full loops 50; "correct" in practice = 70% of the checklist ticked. EruditeMe built the app side (uncommitted, waiting for his test).
  - [x] Backend pilot: `backend/interview/` converted (11 questions). He still needs to commit and push it, then tell the EruditeMe session so it can test against it.
  - [x] `projects/kingsley-iheme/interview/`: new bank, 19 questions over 3 pages (the site he built for his dad, on his portfolio). Commit in the private repo.
  - [ ] New banks for the other projects with none: mypaddie, usghcc, kolade-royal, skeleton-based-fall-detection, then the thin ones (cedhul, knowledgebase-site, unifootball).
  - [ ] Convert the 12 existing project banks to the new format: arete, nextvibe, strictenv, json-healer, gees-arise, iot-bridge-pcb, record-id-generator-java, direct-debit-sandbox-java, sorepoint, my-applicant, socioboom, munakalati. Give each page a uuid `id`.
  - [ ] Convert the other 19 public banks (frontend, databases, devops, architecture, dsa, os, networking, cybersecurity, ai-engineering, machine-learning, java, python, concepts, game-development, hardware, web3, mobile, data-engineering, data-analysis), give each `interview/index.md` `kind: reference`, and link every bank page from its subject's `index.md` (EruditeMe only lists pages the subject index links).
  - [ ] Mock interviews: a 30-minute screen and a full loop for backend first, then the other engineering subjects; one hand-written deep-dive mock across his projects.
  - [ ] Update `INTERVIEW.md` (the root index) for the new format.

**Research and writing on EruditeMe**

- [ ] **Put `research/` on EruditeMe** (started 2026-11-26). Done: taken off `NOT_SUBJECTS`; lessons 01–09 have ids and show on the app; 10–15 are stubs, hidden with `lesson: false` until written; index rewritten to the standard; lessons 01–09 rewritten to the standard and made hands-on (COURSE-STANDARD §8): a running study, "How accurate are free weather apps for Lagos?", with Step sections, "Your project so far" and "Done when" in every lesson. To do: write 10–15 (ending with the finished paper and sharing it) and unhide them.
  - EruditeMe side: `"research"` removed from `NON_SUBJECT_FOLDERS` in `src/content/constants.ts` (done by the EruditeMe agent, 2026-11-26; tsc and lint pass). Still to do: commit it, and bump the content submodule after the vault commit.
- [ ] **Add report writing.** The course covers papers, but not reports as such: lab reports, technical reports, SIWES/internship reports, project and final-year reports. Add lessons (or a sister subject) for them.
- [ ] Once those are on the app, give the subject its testing layers like any other (question bank, checkpoints, a mock).

**Vault-wide fixes**

- [x] **Maths written as plain text** (2026-11-26). `scripts/plain-maths.py` lists maths typed as plain text (`P_b`, `n^2`, `x_d`, `` `f_c` ``, and chat-style `\(x\)`), skipping code, links, image alt text and names like `PWR_FLAG`. All 320 cases in 69 files fixed (mechatronics, planning-and-scheduling, engineering-economics, systems-simulation, DSA, computer graphics and odd ones elsewhere), plus `\(…\)` maths in 7 mathematics lessons and two leftover chat widgets (`genui{…}`) in `mathematics/intro.md` and `04-approximation-and-standard-form.md`. Every new maths span checked with KaTeX. The rule and the script are in COURSE-STANDARD (near "Define symbols before equations", and the review checklist). Not done: Unicode maths like `O(n²)` and `q₀` (about 2,600 in 231 files; most in mechatronics 09–16, the rest mainly DSA `O(n²)`) displays as real sub/superscripts, so it was left; `python3 scripts/plain-maths.py --unicode` lists it if you want it converted too.

**EruditeMe ideas**

- [x] **Fixed in EruditeMe 2026-12-01:** `lessonsOf` skips links under a `Related` / `See also` heading (test + fixture in `subjects.test.ts`). Emulated on the vault: cybersecurity, devops, dsa, mathematics and web3 change order back to their indexes (devops gains 16 lessons that were missing, web3 8). Also fixed web3's index, whose first two reading-order items put bold text before the link, so Foundations wasn't read at all.
- [x] Was: **EruditeMe reads "Related" bullets in section indexes as reading-list items** (found 2026-11-29 fixing ML). `lessonsOf` in `src/content/subjects.ts` takes every list-item link in a section index, so a Related link to another section's lesson or index puts it in the wrong place (or pulls a whole section in early). Fix in EruditeMe: skip links under a `## Related` heading (tell the EruditeMe session). Until then, 6 other subjects show it, 25 misplaced lessons or sections: cybersecurity 7, devops 7, web3 5, dsa 4, frontend 1, mathematics 1. A vault-side fix is the same as ML's (Related bullets inside the subject become plain lines); worth a `scripts/` check that emulates `lessonsOf` so it can't come back.
- [ ] Let a learner photograph a hand drawing and get it marked against the "What to check" list.

**New subjects**

- [ ] **English writing**: writing and understanding English well, including punctuation, concord (subject–verb agreement), tenses, sentence structure, paragraphs, clarity, and reading for meaning. Make it hands-on (COURSE-STANDARD §8): the learner writes and corrects real passages every lesson, with "Done when" checks, and finishes with a polished piece of their own. It also supports the research subject's writing lessons and report writing.

**New subjects (after launch)**

- [ ] **Drawing**: fits the vault well; construction steps drawn by scripts, practice by sketch questions with answer pictures and checklists.
- [ ] **Music**: needs sound and notation on EruditeMe first (an audio player, and a notation renderer such as abcjs), so it's platform work as well as writing.

## Current priority — teaching quality, not more coverage (2026-09-05)

The historical phases below track topics written. They do **not** establish that those topics teach well enough for independent study. This pass changes the priority from adding subjects to improving the path from explanation to implementation.

**Standard:** [[COURSE-STANDARD|From reading to independent work]], inspired by the visual, motivation-first lessons in `foundations/dsa/02-data-structures/`. Preserve that clarity while adding explicit prerequisites, worked traces, complete setup, independent practice, and feedback. Keep reference files and interview banks in their existing formats.

### First batch

- [x] Establish one shared teaching standard; align the root README and [[learning/COURSE-TEMPLATE|personal course template]] with it.
- [x] Revise [[languages/06-python/06-iterators-generators-and-comprehensions|Python iterators and generators]] — suspended-state trace, runnable pipeline, independent lazy-processing task, checks and hints.
- [x] Revise [[databases/03-storage-and-page-layout|storage and page layout]] — exact byte offsets, runnable page model, independent compaction, and capacity/stable-slot checks.
- [x] Connect both pilots to their course indexes and existing practice material.
- [ ] Study the pilots closed-book and record where the explanation, setup, or exercise still requires guessing. Editorial completion is not learner validation.

### The SWE courses — converting the lessons they link to, core first (2026-10-01)

**Restructured 2026-10-01:** SWE 101 is now the first of three short courses ([[learning/swe-101/index|101]] → [[learning/swe-102/index|102]] → [[learning/swe-103/index|103]]); the old 30-week scheme is archived. Core lessons are converted one course ahead of study. Progress is generated, not hand-kept: [[learning/swe-101/06-lesson-quality|lesson quality]] (`python3 learning/swe-101/scripts/audit-standard.py`). The standard now also requires a **Everyday picture** in every lesson.

- [x] **Software design block, weeks 1–4 — 13 lessons.** Every runnable example executed with Node 26 (`node --test`), or with Django 6.1 / Flask 3.1 / import-linter / ESLint 9 for layer-vs-feature. Fixed on the way: SOLID linked "strategy" to creational patterns; the structural-patterns lesson had no composition-over-inheritance section although week 2.7 pointed to it; behavioural patterns had no State pattern although week 3.3 listed it; layer-vs-feature called Django by-layer (its apps are feature folders); the roles note linked "mobile" to a NestJS backend note.
- [x] **Testing fundamentals** (SWE 101 week 2) — converted 2026-10-01: test doubles and flaky-test sections added (neither existed), lab [`concepts/01-best-practices/03-testing-fundamentals/labs/javascript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/concepts/01-best-practices/03-testing-fundamentals/labs/javascript).
- [x] **SWE 101 core complete (14/14), 2026-10-01.** The last four — backend best practices (added rate limiting and idempotency, which week 6 promised and the lesson lacked), observability, input validation (Python examples replaced with TypeScript, SSRF added), security headers (CORS reflection and "CORS is not access control") — each with a lab.
- [x] **Layer vs feature: Go, Java, Rust, C and C++ added (2026-10-01)**, each with a lab proving the compiler or build system refuses a cross-feature import. The lesson is now ~9,600 words; consider splitting the language sections into a companion lesson.
- [ ] **SWE 102 core — 11 lessons**, the AI-engineering track, before SWE 102 starts.
- [ ] SWE 103 core, then optional lessons.
- [ ] Log closed-book study problems in the [[learning/swe-101/06-lesson-quality|review log]] and adjust the format before converting further.
- [x] **Gaps filled (2026-10-01):** [[concepts/01-best-practices/06-coupling-and-cohesion/index|coupling and cohesion]] (week 2.2 now points to it) and [[architecture/03-architectural-patterns/05-transactional-outbox/index|transactional outbox]] (linked from week 8.3, sagas, and behavioural patterns). Both written to the standard with labs.
- [x] **`labs/` set up:** every verified example now lives in `labs/<name>/` with a `lab.json`; `python3 labs/run.py` runs them all and fails if a lesson no longer shows the code that runs (`--drift-only` for a fast offline check).

### Companion lessons in other languages (2026-10-01)

Every lesson whose code is in one language gets a companion in TypeScript/JavaScript, Python, Go, Java, Rust, C, C++ and C# — C and C++ only where the idea exists there. Convention: [[COURSE-STANDARD#Companion lessons in other languages|the course standard]]. Progress: [[LANGUAGE-COVERAGE|language coverage]] (`python3 labs/language_coverage.py`). Every language's example runs in a lab; C# runs in the .NET SDK container.

- [x] **Pilot: dependency injection** — seven labs, each showing what the language does about the scope bug (silent, `-race`, `ValidateScopes`, rustc E0524).
- [x] Layer vs feature split: the compiled languages, plus C#, moved to their own companion.
- [ ] Feedback on the pilot's format before the rest of SWE 101 core.
- [ ] SWE 101 core, then SWE 102, SWE 103, then everything else — 351 lessons to go.

### Flagged while building How Computers Work (2026-09-09)

- [x] **`mathematics/` is too thin for the courses that depend on it.** *(closed 2026-09-10: number bases, the foundations sequence and all of calculus written; logarithms added. Remaining gaps are unstarted topics, listed in the maths index.)* Originally: Concretely: `core/01-numbers/01-number-bases/` covers binary, decimal and hexadecimal but there is **no note on signed representations** — two's complement lives only in [[computer-architecture/02-data-representation|computer-architecture/data representation]], which is a Part IX course being used as a Part I prerequisite. Also thin: no dedicated logarithms note (only inside `06-exponents`), and the calculus tree jumps from limits to multivariable with gaps.
- [x] **No note anywhere on linkers and executable formats.** *(closed 2026-09-10: written as `compilers/09-linking-and-loading`, with a lab that inspects real ELF object files.)* Originally: Static vs dynamic linking, relocation, ELF layout and the dynamic loader are covered only in passing across `compilers/08-code-generation` and `languages/04-c/01-why-c-and-the-compilation-model`. Flagged in [[how-computers-work/07-the-bridge|the bridge]] as the weakest link in the source-to-CPU chain.

### Plain-language pass (2026-11-14)

Prompted by reading the computer graphics course for the first time: it opened with jargon ("rasterisation, shading, ray tracing"), word counts and a note on why the domain was chosen, instead of saying what computer graphics *is*. The SSG 511 notes ("drawing pictures on a computer screen with the help of programming") are the model for tone. The rule is now in [[COURSE-STANDARD|the course standard]] under "A course index opens with what the subject is".

- [x] **All 41 course indexes rewritten** to open with a plain sentence saying what the subject is, then everyday examples, what you'll be able to do, and where to start. Word counts, build history and "not covered yet" moved to an "About this course" section at the end.
- [x] **Courses renumbered into reading order:** computer graphics (beginner half first), DSA, frontend sections, devops sections, and concepts (best practices before design patterns). Links updated vault-wide each time.
- [x] **Beginner lessons added:** [[databases/00-your-first-sql|Your First SQL Queries]] and [[frontend/01-foundations/00-your-first-web-page|Your First Web Page]], both with every example run and checked.
- [x] **`§` explained on hover** through the abbreviations plugin, and listed in the [[glossary]].
- [ ] **Rewrite each course's first lesson the same way.** Many still open with terminology before the plain explanation, so the jargon reappears one click after the index. Start with the courses a beginner meets first: programming fundamentals, DSA, databases, networking, git. Then work outward.
- [ ] **Continuum mechanics has two `01` files.** `01-intro.md` is a gentler introduction that nothing linked to; the index now offers it as an optional first step. Merge it into `01-what-continuum-mechanics-is.md` or delete it.
- [ ] **Operations research: six SciPy scripts never run.** Checked by hand only. The list is in [[operations-research/index|the course index]]'s About section.
- [ ] **No JavaScript or TypeScript language course,** although the frontend runs on them. Your First Web Page covers the basics; a full course would sit in `languages/`.
- [ ] **Broken link in `projects/nextvibe/learning/10-shell.md`:** it points to `devops/01-linux/03-grep-and-friends`, which has never existed.

### Next batches — proposed, not completed

1. **Processes/threads and virtual memory:** explicit C/Linux prerequisites, parent/child and address-translation traces, bounded local labs, expected observations, and safety boundaries. Retain advanced operational material without making it the entry point.
2. **Finish one pilot course at a time:** revise Python or databases in prerequisite order, attaching existing exercises to the appropriate lessons and a cumulative artifact to the course index. Do not rewrite every domain simultaneously.
3. **Apply the standard across other domains:** sample each course first; adapt runnable labs to proofs, designs, or hardware experiments as appropriate. Audit course progression as well as individual notes.
4. **Review the DSA exemplars too:** keep their teaching strengths, but verify language-specific claims and add independent implementation where self-assessment currently stops at recall.

**Batch acceptance:** preserve paths and useful depth; verify new links; execute runnable examples and check exercise contracts; label anything untested; then obtain feedback from an actual study attempt before extending the approach. No word-count target and no vault-wide claim of completion.

---

The working queue for the vault, agreed 2026-08-14. Ordered, sized, and honest about what each batch costs. Tick things off as they land.

**Current state:** 1,086 notes, ~1,247,000 words (Phase 5k, 2026-08-24). This plan adds roughly **110 notes** on the core path, plus **~48** if the CS-theory gaps are folded in.

> **The standing caveat:** almost everything below will be marked `[reference]` — written from sources, not from having built the thing. That's the vault's convention and it should stay visible. [[PRIMETECHIE|Reading is not a rank.]] The `build-your-own-shit/` phase exists specifically to convert some of it into the other kind.

---

## Phase 0 — done

- [x] `languages/02-go/` — README + 13 notes, ~14,400 words
- [x] Spring Boot moved to `backend/frameworks/spring-boot/`; the `languages/` vs `backend/frameworks/` rule stated
- [x] `languages/03-rust/` — README + 18 notes, ~22,000 words
- [x] `languages/04-c/` — README + 13 notes, ~19,000 words
- [x] `languages/05-cpp/` — README + 15 notes, ~24,000 words
- [x] `backend/frameworks/` — go (6), rust (6), c (4), cpp (5) + READMEs, ~31,000 words
- [x] `foundations/os/` — 12 notes, ~17,000 words
- [x] `foundations/compilers/` — 11 notes, ~16,500 words
- [x] `build-your-own-shit/` batch 1 — http-server, git, shell + README, ~6,800 words
- [x] `build-your-own-shit/` batch 2 — redis, language, database, ~6,300 words
- [x] `build-your-own-shit/` batch 3 — os, container, ~4,400 words. **All 8 guides written; Phase 2 complete**
- [x] `engineering/` created (umbrella) + `01-continuum-mechanics/` — 13 notes, ~19,600 words

---

## Phase 1 — the systems languages

The order is deliberate: Rust first (already queued), then C, then C++. C before C++ because C++ is only comprehensible as a reaction to C, and both before `build-your-own-shit/`, because every build guide there assumes you can read a systems language.

### 1.1 `languages/03-rust/` — ✅ **DONE** — README + 18 notes, ~22,000 words

Ownership and borrowing · lifetimes · traits and generics · `Result`/`Option` and the `?` operator · pattern matching · smart pointers (`Box`/`Rc`/`Arc`/`RefCell`) · interior mutability · `unsafe` and what it actually permits · async/await and the runtime split · cargo, crates, workspaces · macros · testing · error-handling crates (`thiserror`/`anyhow`) · performance and zero-cost abstractions

### 1.2 `languages/04-c/` — ✅ **DONE** — README + 13 notes, ~19,000 words

**Explicitly requested: headers.** The translation unit model is the thing nobody explains properly.

Compilation model (preprocess → compile → assemble → link) · **headers, include guards, and why `.h`/`.c` split the way they do** · the preprocessor and macros · types, integer promotion, and `size_t` · pointers and pointer arithmetic · arrays vs pointers (the decay rule) · manual memory: `malloc`/`free`, the heap, and every way to get it wrong · structs, unions, bitfields, padding · strings as `char*` and why that's a security story · the standard library · **undefined behaviour** as its own note · build systems: `make`, `CMake` · debugging: `gdb`, `valgrind`, sanitizers

### 1.3 `languages/05-cpp/` — ✅ **DONE** — README + 15 notes, ~24,000 words

RAII (the central idea) · classes, constructors, the rule of 0/3/5 · references vs pointers · templates and generic programming · the STL: containers, iterators, algorithms · smart pointers and ownership · move semantics and rvalue references · operator overloading · inheritance, virtual dispatch, and the vtable · exceptions and exception safety · `constexpr` and compile-time computation · modern C++ (11→23): what actually changed practice · **modules**, and why headers are still everywhere · concurrency: `std::thread`, `atomic`, the memory model · build and tooling: CMake, package managers

### 1.4 `backend/frameworks/` — ✅ **DONE** — 21 notes + 4 rewritten READMEs, ~31,000 words

Following the [[languages/index|rule]]: frameworks live here, languages live there.

- `go/` (~6) — `net/http` in depth, Chi, Gin, middleware as composition, testing handlers, the stdlib-is-enough argument
- `rust/` (~6) — Axum, `tower` layers, extractors, Actix Web, state and `Arc<AppState>`, async pitfalls
- `c/` (~4) — libmicrohttpd, Kore, Ulfius, civetweb; when a C web server is a real answer and when it's a bad idea
- `cpp/` (~5) — Drogon, Crow, Pistache, oat++, Boost.Beast

---

## Phase 2 — `build-your-own-shit/`

**The point of this folder:** language-agnostic build guides. Each file is _"here is everything you'll meet building this, and the order to build it in"_ — not a tutorial in one language. Where a step needs a library, suggest options **per language**.

### The shape every file follows

1. **What you're actually building** — and what you're deliberately not
2. **What you need to know before starting** — with links into the vault, and honest notes on what's missing
3. **The build order** — numbered milestones, each independently testable, each producing something that _runs_
4. **Per-language toolkit** — for each milestone, what the stdlib gives you and what a library would, across C/C++/Rust/Go/Python/JS
5. **The parts that will actually bite you** — the hard bits, stated in advance
6. **How to know it works** — test strategy and reference implementations to compare against
7. **Where to stop** — the difference between a learning artefact and a real one

### The files — ~8 guides, longer than normal notes (~2,500 words each)

- [x] **`01-http-server.md`** ✅ — the one to write first, since it's the most tractable. Milestones: raw socket accept loop → request-line parser → header parser → response writer → routing → static files → keep-alive → concurrency → chunked encoding. _Requested example: "build the parser first, then a route."_
- [x] **`02-your-own-git.md`** ✅ — content-addressable store → blob/tree/commit objects → refs → index/staging → commit → log → branch → checkout → diff → merge. Pairs with [[git/01-how-git-works|How Git Actually Works]], which is already written
- [x] **`03-your-own-redis.md`** ✅ — RESP protocol parser → in-memory store → GET/SET → event loop → expiry → more data types → persistence (RDB/AOF) → replication
- [x] **`04-your-own-language.md`** ✅ — lexer → parser/AST → tree-walking interpreter → environments and scope → functions and closures → then either a bytecode VM or a compiler. **Blocked on the compilers gap below**
- [x] **`05-your-own-os.md`** ✅ — bootloader → protected/long mode → VGA or serial output → interrupts → memory management → paging → processes → scheduler → syscalls → filesystem. The longest and hardest; **blocked on the OS gap below**
- [x] **`06-your-own-database.md`** ✅ — pager → B-tree or LSM → record format → a SQL subset parser → query execution → transactions and a WAL
- [x] **`07-your-own-shell.md`** ✅ — the best small one. Read-eval loop → tokenising → `fork`/`exec` → redirection → pipes → job control → builtins
- [x] **`08-your-own-container.md`** ✅ — namespaces → cgroups → chroot/pivot_root → a layered filesystem. Ties [[devops/03-docker/index|Docker]] to what the kernel actually does

Once this folder exists, [[project-ideas|project-ideas.md]]'s "build your own shit" tier should link into it rather than duplicating it.

---

## Phase 3 — `engineering/`

Chosen structure: one umbrella with numbered tracks, room to grow.

- [x] **`engineering/01-continuum-mechanics/`** — ✅ **DONE** — 13 notes, ~19,600 words
- [x] **`engineering/02-control-theory/`** — ✅ **DONE** — 13 notes, ~21,000 words · **Rebuilt 2026-11-24** to the course standard: 58 lessons, from the author's Benha *Control Engineering* chapters, the phase-plane lecture, the MIT Lyapunov chapter and the Lewis optimal-control sheets
- [x] **`robotics/`** — ✅ **DONE** — 14 notes, ~22,000 words. Built against the 9-note plan its README proposed, with kinematics expanded to five notes as this plan called for (transforms, forward, inverse, Jacobians, dynamics). Note 09 is the robotics-specific control note; theory stays in `engineering/02`

> `robotics/index.md` carried the rule that control-theory notes _"should only be written after something has actually been made to move."_ **Honoured, not deleted** — it survives in both new tracks' honest notes, sharpened rather than softened: the robotics README now says outright that its "what actually goes wrong" sections are written from other people's experience, and `project-ideas.md` states the debt explicitly. **Phase 3 is complete.**

---

## The CS-curriculum gaps

Found 2026-08-14 by grep-testing a standard undergraduate syllabus against the vault. **Absent entirely** (0 hits): complexity theory (P vs NP), automata and formal languages, compilers, computer architecture, discrete mathematics, programming-language theory, computer graphics, information theory. **All but the last three are now closed.** **Thin:** operating systems (one note), databases (references only, no course), numerical methods.

The bias is coherent — everything practitioners use, little of what's proved in a lecture hall — but **two of these gaps block Phase 2**, so they're not optional:

- [x] **`foundations/compilers/`** — ✅ **DONE** — 11 notes, ~16,500 words
- [x] **`foundations/os/` buildout** — ✅ **DONE** — 12 notes, ~17,000 words. `fundamentals.md` kept (13 inbound links); numbered course built around it

Worth doing, not blocking:

- [x] **`foundations/theory-of-computation/`** — ✅ **DONE** — 8 notes, ~11,600 words
- [x] **`foundations/computer-architecture/`** — ✅ **DONE** — 12 notes, ~17,400 words (plan said ~10; data representation and performance-method earned their own)
- [x] **`foundations/discrete-math/`** — ✅ **DONE** — 8 notes, ~11,300 words. Recurrences and the Master Theorem folded into `05-induction-and-recursion` rather than a separate note
- [x] **`databases/` → a course** — ✅ **DONE** — 12 notes, ~17,900 words, plus a README. **Additive**: all four reference files kept (≈40 inbound links) and positioned as the syntax layer; the course is the _internals_ layer they lacked — pages, B-trees, LSM, the query pipeline, MVCC, WAL, replication, operations

~~Deferred, honestly: computer graphics, information theory, PL theory.~~ **Un-deferred 2026-08-16** — and a re-audit of every README's stated-gaps section found two _more_ load-bearing than any of the three:

## Phase 4 — the gaps the vault itself flagged

Ordered by dependency. Chosen 2026-08-16 after grepping every README for its own "known gaps" section.

- [x] **`foundations/numerical-methods/`** — ✅ **DONE** — 10 notes, ~14,500 words. **Was the biggest structural hole.** `engineering/index` says "not yet written; FEM and CFD both need it"; continuum mechanics lists quadrature/linear solvers/stability as genuine gaps; control theory needs discretisation; ML optimisation leans on conditioning. Floating point → root finding → linear systems → eigenvalues → interpolation → quadrature → ODEs → PDEs → optimisation
- [x] **`foundations/information-theory/`** — ✅ **DONE** — 7 notes, ~10,600 words. **Connective tissue, not a new silo.** Cross-entropy and KL divergence are used throughout `machine-learning/` and never explained; key entropy is referenced in discrete-math 06; Shannon capacity belongs under networking; ECC under number theory
- [x] **`foundations/gpu-and-parallel-computing/`** — ✅ **DONE** — 7 notes, ~10,800 words. Closes the gap flagged in `computer-architecture/index` ("a genuine gap given the ML material in this vault"). **`machine-learning/` is 98 notes with nothing explaining the hardware underneath.** SIMT/warps → coalescing → occupancy → the CUDA model → why matmul maps well → tensor cores → transfer cost
- [x] **`foundations/computer-graphics/`** — ✅ **DONE** — 9 notes, ~13,000 words. Needed numerical methods and GPU first. The transform pipeline (reuses `robotics/04`), rasterisation, shading, ray tracing, shaders
- [x] **`foundations/programming-language-theory/`** — ✅ **DONE** — 7 notes, ~10,200 words. Lambda calculus, formal type systems, operational semantics, Curry–Howard (already name-dropped in `discrete-math/02`). Stands on the compilers course

---

## Phase 5 — the gaps two source courses found

Added 2026-08-22. Both from freeCodeCamp transcripts in `sources/`, gap-analysed against the vault before anything was written — **most of what the IT-fundamentals course covers (IP addressing, subnetting, TCP/IP, DNS, firewalls, NAT, Linux, VPC/security groups, CI/CD) was already here and was deliberately not duplicated.** Three folders survived the filter.

- [x] **`foundations/programming-fundamentals/`** — ✅ **DONE** — README + 12 notes, ~13,700 words. **The vault had no way in.** 900+ notes assumed you could already read code; `using-ai/` was written as the on-ramp for non-programmers into _AI_, and there was no equivalent into _programming_. Language-agnostic: what a program is → translation → tooling → syntax → variables/types → control flow → collections → functions → recursion/the call stack → errors/debugging → planning → what to build next
- [x] **`devops/00-the-physical-layer/`** — ✅ **DONE** — README + 4 notes, ~5,100 words. The gap was exactly one layer wide: `hardware/` covers boards, `devops/08-cloud` opens with "someone else's computers" and never mentions the computers. Servers → virtualisation/hypervisors → data centres → the leaf-spine network. **`hot aisle` had 0 hits vault-wide**
- [x] **`devops/12-sre-and-platform-engineering/`** — ✅ **DONE** — README + 4 notes, ~5,400 words. `devops/` had eleven sections of _tools_ and two paragraphs of _disciplines_. **`toil` had 0 hits**; IDPs appeared once; DevSecOps had no note. The evolution spine (waterfall → agile → DevOps → SRE → platform → DevSecOps, each fixing the last one's bottleneck) → SRE practices → platform engineering → DevSecOps. Deliberately does **not** restate SLO/error-budget material already in `10-observability/`

**Total so far: 3 READMEs + 20 notes, ~27,400 words.**

### Phase 5b — the follow-on gaps (2026-08-22)

Found in the same session, from a third source (`sources/100 CS concepts explained.md` — **mostly redundant**; 95% of it was already covered at greater depth) and from a direct audit of `languages/` and `backend/frameworks/`.

- [x] **`foundations/programming-fundamentals/` notes 13–14** — ✅ **DONE** — ~2,200 words. **Closes the gap this course's own README declared.** The original call — "OOP belongs in `languages/`" — was wrong: OOP is language-_flavoured_, not language-specific, and omitting it stopped the course one concept short of where every real codebase starts. Objects and classes; programming paradigms (with expression-vs-statement, which was absent vault-wide outside `compilers/`)
- [x] **`languages/06-python/`** — ✅ **DONE** — README + 14 notes, ~12,600 words. **`languages/index` had listed "Python at depth" as a track that would slot in if notes got written.** They hadn't been — despite the entire `machine-learning/` domain being written in Python and `devops/` assuming it for automation. **The vault taught Python-the-tool everywhere and Python-the-language nowhere.** Deliberately excludes the web frameworks (below) and the numeric stack (`machine-learning/02-python-and-data-tools/`), per the `languages/` rule
- [x] **`backend/frameworks/`** — ✅ **DONE** — rewritten README + 3 notes, ~2,650 words. Was scaffold-only. Took the **folder shape** its own index predicted it would, since FastAPI, Django and Flask are genuinely co-equal subjects
- [x] **`devops/01-linux/12-bash-scripting`** — extended with repo-wide scripting technique (`fold`, assertion-guarded rewrites, verification passes). **Not a new note** — the heredoc and `python3 -` material was already there, so this extends rather than restates
- [x] **`.obsidian/app.json`** — `userIgnoreFilters` for `quartz/` and `sources/`. **487 stray `.md` files in `quartz/node_modules/`** were polluting the graph and search. Not committed — `.obsidian/` is gitignored

**Phase 5 total: 5 READMEs + 39 notes, ~47,000 words**, plus ~1,200 words extending `12-bash-scripting`.

### Phase 5c — the curiosity batch (2026-08-23)

Prompted by a single message naming six directions at once, plus "is the Python course complete" and "borrow from roadmap.sh". **All six became maps, none became an active course** — logged in [[learning/catalogue|the parking lot]], per [[learning/04-one-active-course|the one-active-course rule]].

- [x] **Python roadmap audit** — ✅ notes 15–17 (~2,700 words): files & I/O, regular expressions, asyncio in depth. **All three were named as gaps by the course's own honest note before [roadmap.sh](https://roadmap.sh/python) confirmed them.** README now carries a full three-way roadmap mapping: covered here / covered elsewhere in the vault / deliberately skipped
- [x] **`foundations/systems-engineering/`** — ✅ README + 8 notes, ~8,200 words. **Zero prior hits for INCOSE, MBSE, SysML, requirements engineering or trade studies** — in a vault kept by a systems engineering student. Cuts both ways: it connects the degree to the software, and imports FMEA/fault trees/ICDs/traceability, which software genuinely underuses. **No roadmap.sh roadmap exists** for this; the standards are the syllabus
- [x] **`game-development/`** — ✅ README + 8 notes, ~7,600 words, cross-referenced against [roadmap.sh game-developer](https://roadmap.sh/game-developer). **Deliberately thin** — the roadmap's maths, graphics, physics-integration, spatial-structure and ML topics were already written under `computer-graphics/`, `robotics/`, `numerical-methods/`, `dsa/` and `machine-learning/`. The folder points at them rather than restating
- [x] **`foundations/software-engineering/04`** — ✅ ~1,300 words. The field cut by constraint rather than product area, with **embedded at depth** (the stated interest) and an honest account of which switches are hard
- [x] **`desktop/`** — ✅ README + 1 note + frameworks index + 5 scaffolds, ~2,750 words. Copies the `backend/frameworks/` convention exactly, as requested. No roadmap.sh coverage exists
- [x] **`devops/00-the-physical-layer/05`** — ✅ ~1,100 words. The infrastructure career path on top of the physical-layer notes: the roles, **hands-on-metal vs infrastructure-as-software**, where certs actually help
- [x] **Parking lot + thinking-patterns** — six interests dated and captured; the recurrence of the bundled-asks pattern recorded with evidence

**Deferred, deliberately:** finance / tax / entrepreneurship (deferred by him in the same message — and it isn't a tech domain, so it needs its own shape rather than a course folder) and manufacturing as a business (under-specified; a business question, not a learning one).

**Phase 5c total: 31 files (4 READMEs + 27 notes/scaffolds), ~26,500 words.**

### Phase 5d — exercises (2026-08-23)

**The gap nine separate domain READMEs named independently**, and the only one that genuinely required generation rather than reading. Two courses closed; seven still open.

- [x] **`foundations/programming-fundamentals/` 15–16** — ✅ ~3,550 words. Sixteen exercises, language-agnostic, ~8–12 hours. **The course's own honest note said "this is a reading course with no problems in it" — that no longer applies to it**
- [x] **`languages/06-python/` 18–19** — ✅ ~3,500 words. Eighteen exercises that _reproduce_ the gotchas. **Every figure in the solutions was measured on Python 3.14**, not estimated — including one exercise that had to be rewritten because 3.14's constant folding defeated the original demonstration

**Measured while writing, and worth recording:** 4 threads on CPU-bound work ran **2× slower than serial** (5.76 s vs 2.81 s) — stronger than note 12's "no speedup" claim; catastrophic backtracking hit **23 s at n=28**, doubling per character; a generator vs list of 5M items differed by **211,287×** in `getsizeof`.

**Still open — the same gap, in seven other domains:** discrete-math, theory-of-computation, computer-architecture, numerical-methods, GPU/parallel, PL-theory, computer-graphics, information-theory, databases. Each names "exercises" in its own `What's missing` line.

**Phase 5d total: 4 notes, ~7,050 words.**

### Phase 5e — the remaining nine domains (2026-08-23)

**Every domain that named `exercises` in its own `What's missing` line now has them.** Nine pairs, built from each README's own "what would close the gap" list rather than invented.

| Domain                                    | Notes | Shape                                                    |
| ----------------------------------------- | ----- | -------------------------------------------------------- |
| `foundations/computer-architecture`       | 13–14 | Measured: cache sizes from timing, matmul, false sharing |
| `foundations/numerical-methods`           | 11–12 | Measured: the U-curve, cancellation, Hilbert, Runge      |
| `foundations/discrete-math`               | 09–10 | Proofs on paper; RSA and counterexamples verified        |
| `foundations/theory-of-computation`       | 09–10 | Three proofs from scratch + regex engine + SAT solver    |
| `foundations/information-theory`          | 08–09 | Measured: entropy vs gzip, Huffman on skewed sources     |
| `databases`                               | 13–14 | Measured: 9,327× index speedup, N+1, MVCC, WAL           |
| `foundations/gpu-and-parallel-computing`  | 08–09 | **Honest no-GPU path**; figures marked as borrowed       |
| `foundations/computer-graphics`           | 10–11 | Shadertoy + a CPU ray tracer                             |
| `foundations/programming-language-theory` | 08–09 | Implementations: Algorithm W, progress/preservation      |

**Measured while writing, and it changed the material:**

- **The sorted-array branch-prediction result does not reproduce at `-O2`** — 4.0× at `-O0`, ~nothing at `-O2`, because GCC emits branchless code. The exercise now asks you to find the instruction that explains it, which teaches more than the original
- **Matrix multiply: 6.5× at N=1024, only 2.4× at N=512** — the effect appears when the working set exceeds L3, so benchmarking on small inputs misleads
- **gzip beat the order-0 entropy "floor" by ~2×** on a real file, which forced the correct statement: entropy is the floor _for a given source model_
- **A SQLite index gave 9,327×** on 200 lookups over 500k rows
- **`foundations/information-theory/index` claimed Huffman loses "~7× at $p=0.9$" — measured, that's 2.1×; 7.1× is $p=0.98$.** Corrected in place

**Phase 5e total: 18 notes, ~21,900 words.**

### Phase 5f — the public-resource pass (2026-08-23)

**Reframed by him mid-session:** the vault is published, so it serves readers on paths that aren't his. That changes what "missing" means — a stub that's a fine personal placeholder is a dead end for a stranger.

- [x] **Interview banks, where the reference material was deepest and the bank thinnest** — ✅ 4 notes + a new bank, ~5,000 words. **Java (parked) had 3 interview notes; frontend (his actual target) had 1.** Now: `frontend/interview` 1→**3** (the JS/TS language round; state/data/a11y/RSC), `concepts/interview` 1→**2** (patterns, code review, testing theatre, when duplication beats abstraction), and a new **`languages/06-python/interview`**
- [x] **`ai-automation/`** — ✅ README + 6 notes, ~5,500 words. **The only genuinely empty domain in the vault** — a 219-word stub carrying a 6-note plan since July. The plan was good; these are that plan, written

**Deliberately not done:** interview banks for `game-development`, `desktop`, `systems-engineering` and the CS-theory spine. [[INTERVIEW|INTERVIEW.md]]'s own stated principle is that **"an interview bank for a subject you haven't practised would be memorisation, not preparation"** — that reasoning still holds, and silently violating it to make a table look complete would be the wrong kind of completeness.

**Phase 5f total: 12 files, ~12,200 words.**

### Phase 5g — depth on request (2026-08-23)

**Two asks: make game development a real track rather than a map, and add astronomy for someone else.** The first exposed a dependency the vault didn't have.

- [x] **`game-development/` → a full track** — ✅ engines/ (4), interview/ (2), a project-ideas tier, README rewritten. **Honest audit first: it had no projects, no interview bank, no per-engine structure — it was a map, and I'd said so.** Now ~12,550 words
- [x] **`languages/07-csharp/`** — ✅ README + 13 notes, ~9,600 words. **C# was absent from the vault entirely**, so the game track pointed at nothing for Unity, and `languages/` had a Java-shaped hole where a reader would compare. Value/reference types, nullable refs, records, LINQ, reified generics, async, GC and `Span<T>`, pattern matching, DI, tiered JIT/AOT
- [x] **`astronomy/`** — ✅ README + 10 notes, ~9,300 words. Written for a reader with no physics and no other domain in this vault. **Note 09 handles astrology honestly** — the two-millennia shared history (Ptolemy and Kepler practised both), what a natal chart actually contains, the Carlson and Dean–Kelly studies, and **the six psychological mechanisms that explain why it feels precise anyway.** Those mechanisms — Barnum, confirmation bias, subjective validation, cold reading — are useful well beyond astrology

**A note on note 09's framing**, since it's the one editorial judgement here worth recording: the vault is rigorous everywhere else, so presenting astrology as a working predictive system would have been dishonest, and refusing to cover it would have been useless to the person who asked. **The treatment is accurate about the evidence, generous about the culture and history, and clear about where the line sits.**

**Phase 5g total: 32 new files, ~25,800 words** (plus a rewritten game-development README and a project-ideas tier).

### Phase 5h — the two dependencies (2026-08-23)

Both asked for directly, and both were things the vault had already flagged against itself.

- [x] **`backend/frameworks/aspnet-core/`** — ✅ README + 4 notes, ~3,500 words. **Named in `languages/07-csharp/index`'s own "what's missing"**, and the frameworks map listed seven languages with C# conspicuously absent right after the language course landed. **Flat notes by concern**, per the folder's own folder-vs-flat test: ASP.NET Core is _the_ choice, and Minimal APIs vs MVC are two styles within it. Also updated the cross-stack concept table to seven columns
- [x] **`build-your-own-shit/` 10–12** — ✅ ~2,900 words. Chosen against the folder's stated criterion rather than to pad the list:
  - **Neural network** — **`machine-learning/` is ~98 notes, the largest domain in the vault, and had no build guide.** The most conspicuous absence
  - **Memory allocator** — best effort-to-insight after the container guide; makes `foundations/os/05` and `languages/04-c` concrete
  - **Physics engine** — completes the game-dev track, and it's the rare project where a wrong integrator is _visually_ wrong

**Considered and rejected, recorded so it isn't re-litigated:** a text editor (overlaps the shell guide's raw-terminal material), a BitTorrent client (protocol plumbing over insight per hour), a browser engine (too large to finish, which violates the folder's own rule 7 about stopping).

**Phase 5h total: 8 files, ~6,400 words.**

### Phase 5i — the backend depth pass (2026-08-23)

Asked to "fill in the scaffolds — go, rust, c, cpp". **They weren't scaffolds.** The audit is the finding.

- [x] **Corrected a stale index** — ✅ `go/`, `rust/`, `c/` and `cpp/` were labelled `scaffold` in two places while containing **21 notes and ~28,000 words**, written back in Phase 1.4. **The table was never updated, and I edited it twice (for `python/` and `csharp/`) without noticing.** An index that lies about its own contents is worse than one that's incomplete
- [x] **`backend/08-cross-cutting/`** — ✅ README + 7 notes, ~5,400 words. **This was the actual scaffold** — a README that mapped elsewhere, including a row reading _"file uploads — not covered anywhere yet — a genuine gap."_ Validation & DTOs · config & secrets · error handling · rate limiting · idempotency & retries · security headers & CORS · file uploads. **Caching, observability and background jobs deliberately still point elsewhere** rather than being duplicated
- [x] **`backend/frameworks/cross-language-recipes`** — ✅ ~1,500 words. The stated ask: _"a full backend in all the languages — rate limiting, headers, auth."_ Middleware, rate limiting, JWT verification (**with algorithm pinning**), CORS, **graceful shutdown**, structured logging, and a what-you-get-free matrix — **side by side in Node, Go, Rust, Python, C# and Java**

**Phase 5i total: 9 files, ~7,400 words**, plus three corrected indexes.

### Phase 5j — the frontend restructure (2026-08-23)

**`frontend/` is now a course + `frameworks/`, mirroring `backend/`.** Both moves were already prescribed by the vault: `concepts/index` said _"02-frontend arguably belongs in frontend/. Not moved yet"_, and `frontend/index` said _"distil the recurring material and leave the war stories in projects/, cross-linked — the same split backend uses."_

- [x] **Structure** — ✅ `concepts/02-frontend/` moved in (3 notes → sections 02, 04, 07); `03-gsap`/`04-framer-motion`/`05-threejs`/`01-react`/`02-next` moved under `frameworks/`. **~57 inbound links repointed across 39 files**
- [x] **Course sections `01`–`07`** — ✅ 7 new notes, ~7,000 words: what a frontend is · the browser and the DOM · **hydration and the server boundary** · components and composition · **data fetching and server state** · CSS architecture · **accessibility** · performance
- [x] **`frameworks/react`, `next`, `css`** — ✅ the React model, error boundaries, and **`css/` with Tailwind and Sass** — which appeared nowhere in the vault except one socioboom note
- [x] **`projects/` material left in place, deliberately** — ~44,000 words of React/Next taught against real code. Moving it would strip the project logs of material that reads as a whole, against the [[learning/index|dev-workflow]] principle that both copies are meant to exist. **Indexed from `frameworks/react/` and `frameworks/next/` instead** — the problem was findability, not location

**Two bugs I made and caught, worth recording:** a blunt string replacement rewrote `projects/socioboom/learning/frontend/02-nextjs-app-router` into a `frameworks/` path (it matched inside a _project_ path — replacements should have been anchored to `[[`); and sibling short-form links like `[[02-state-management]]` silently began resolving to a **project note** rather than the moved course note. **The link checker reported "all resolve" for the second one** — a link can resolve and still be wrong, which is the limitation of checking existence rather than intent.

- [x] **Testing** — ✅ 2 notes, ~2,200 words. `@testing-library` appeared **nowhere** in the vault outside my own "what's missing" line, and Playwright had no note despite being a stated learning goal. `03-testing-a-frontend` (query priority, waiting properly, **MSW over module mocks**) and `04-end-to-end-with-playwright` — written to explain **why** the structure is what it is, not to list APIs

**Backend testing was already covered** and did not need adding: [[backend/15-testing-and-hardening/02-testing-a-backend/index|testing a backend]] (1,600 words — Testcontainers, test-data isolation, time, per-layer, auth, flakiness), [[concepts/01-best-practices/03-testing-fundamentals/index|testing fundamentals]] for the pyramid and TDD, plus per-language notes in Go, Rust, Java, Python and C#.

**Phase 5j total: 18 files, ~11,600 words**

### Phase 5k — React guide, and two renames (2026-08-24)

- [x] **`build-your-own-shit/13-your-own-react`** — ✅ ~1,300 words. `createElement` → render → a work loop → **fibers** → the render/commit split → reconciliation and keys → function components → **`useState` via an array and a cursor**. **The payoff is step 8:** put a hook inside an `if` and watch state attach to the wrong slot — the hook rules stop being style and become the only thing keeping that array aligned. Optional step 10 rebuilds it with signals, which makes the React-vs-Solid comparison in `frontend/frameworks/index` something you've felt
- [x] **`build-your-own-x/` → `build-your-own-shit/`** — ✅ his call, taken with the trade named: the folder is a **public Quartz URL** (`kingsleydaprime.github.io/knowledgebase/build-your-own-shit/`) on a site the hire track plans to link from a CV. **107 paths and 7 display names across 41 files.** Checked first that the string never appears as a substring of anything else and isn't in any config
- [x] **"Software Engineering — Orientation" → "Introduction to Software Engineering"** — ✅ the domain README title, the root README entry, and **SWE 101's week 1** in the scheme of work. _"Orientation"_ described the note's role in the vault; _"Introduction to Software Engineering"_ describes what it teaches, which is the right name for the **first topic of the course**

**Phase 5k total: 1 new guide + 2 renames across 45 files.**

---

### Phase 6 — the web3 track (2026-08-31)

**His observation, and it was correct:** the vault had **nothing** on blockchain — no smart contracts, no Solidity, no crypto, no NFTs, no chain development in any language. A grep for `web3|blockchain|solidity|smart contract|ethereum|bitcoin` across every note returned six incidental mentions, all of them analogies in `dsa/`, `theory-of-computation/` and `architecture/`.

- [x] **`web3/`** — ✅ **71 files.** An 8-section numbered course, `frameworks/` for five languages, and an `interview/` bank. Built to the `cybersecurity/` shape: `01-foundations` (the double-spend problem as an _ordering_ problem, UTXO vs accounts, consensus read through _what does an attack cost_) → `02-ethereum-and-the-evm` (the four data locations, and the storage-cost ratio that drives everything downstream) → `03-smart-contracts-with-solidity` (10 notes) → `04-smart-contract-security` (8 notes, **and its README says to read it in parallel with 03, not after**) → `05-beyond-ethereum` (the trilemma, rollups, zk, Solana, Bitcoin, bridges) → `06-building-dapps` (**the note that saves the most rework is 04: you cannot query a blockchain**) → `07-the-application-layer` → `08-the-honest-assessment`
- [x] **`build-your-own-shit/14`, `15`, `16`** — ✅ his call to make it three guides rather than one. **14 blockchain** (the payoff is watching two of your own nodes fork and reconverge), **15 smart contract VM** (the deepest — gas, reverts and `DELEGATECALL` become mechanisms you built), **16 token and wallet** (the most applied, and the best first one: an ERC-20 on a testnet in MetaMask, and an HD wallet whose addresses match MetaMask's for the same seed)
- [x] **Integration** — ✅ root README structure tree, `INTERVIEW.md` (fifteen → sixteen banks), `build-your-own-shit/index` (thirteen → sixteen), and two Quartz symlinks
- [x] **A dangling symlink, found in passing** — ✅ `quartz/content/build-your-own-x` still pointed at the pre-5k name and had been broken since the rename, so **the folder was absent from the published site**. Repointed to `build-your-own-shit`

**Section 08 is the part that makes this track worth having.** Every other web3 resource explains how things work; that section asks whether they should be used — the four-question test that kills most blockchain proposals, **where the money actually went** (access control and bridges, not the reentrancy the field talks about), regulation as the constraint that has shaped the field more than any technical limit, and energy after the Merge. The course README says to read it _early_, right after foundations, rather than last.

**The standing caveat applies in full:** this is `[reference]`. Nothing here has been deployed, audited, or exploited by its author. The three build guides exist to start closing that, and guide 16 is the cheapest — a free testnet, one evening, and a contract that exists.

**Phase 6 total: 74 new files, plus 4 indexes updated and 2 symlinks fixed.**

---

### Phase 7 — the reps pass (2026-08-31)

**His call, and the right one:** the vault had ~1M words of map and one 216-line file of territory. _"I want my courses to make me really good"_ — which is a reps problem, not a notes problem.

- [x] **A `projects.md` in every course domain** — ✅ **15 files.** Eight written from scratch for domains that had **nothing** (`backend`, `frontend`, `databases`, `architecture`, `web3`, `git`, `languages`, `engineering`); seven migrated out of the central file and expanded (`devops`, `ai-ml`, `cybersecurity`, `hardware`, `robotics`, `game-development`, `foundations`)
- [x] **A _done when_ on every project** — ✅ the convention borrowed from `build-your-own-shit`'s "works when". **A project without a finish line gets abandoned or gold-plated**, and the old list had neither
- [x] **`project-ideas.md` rewritten as an index** — ✅ 216 → 94 lines. A one-per-domain table naming _the one to do first_, the "if you only do five", and the two sections that are career-target rather than domain-scoped (Java/systems, build-your-own)
- [x] **Linked from every domain README** — ✅ 14 of 15; `foundations/` has no README to link from (see below)

---

## Queued — the gap audit (2026-08-31)

**Found by auditing coverage rather than by asking what's missing.** In priority order.

### Missing domains

- [ ] **`mobile/`** — **the biggest structural hole.** No Swift, Kotlin, Dart, iOS, Android, Flutter or React Native anywhere; every grep hit is incidental. `frontend/`, `backend/`, `desktop/` and `game-development/` all exist — mobile is the missing sibling, and it's the platform most people actually use. Needs `languages/08-swift`, `09-kotlin`, `10-dart` plus `mobile/` with `frameworks/{ios,android,flutter,react-native}` and `interview/`. **Note: Android is Kotlin, not Java** — Google went Kotlin-first in 2019
- [ ] **Data engineering** — Kafka, Spark, Airflow, dbt, warehouses, streaming, CDC. `databases/` is OLTP internals only. The missing bridge between `databases/` and `machine-learning/`
- [ ] **DSP / signal processing** — Fourier, filters, sampling, modulation. The missing link between `hardware/`'s RF material and `foundations/information-theory/`; would also serve `robotics/`
- [ ] XR, quantum computing, search/IR, product & design — real but narrower

### Note gaps inside `cybersecurity/`

**34,822 words total — smaller than the web3 track, for a much bigger subject.** `shellcode`, `kerberos`, `pivoting`, `mimikatz` and `fuzzing` return **zero** files.

- [ ] **Binary exploitation** — currently one bullet and one heading. No shellcode, ROP, heap, ASLR/canary bypass. **This is what OSCP and most CTFs test**
- [ ] **Active Directory / Windows attack paths** — currently **one table row** (Kerberoasting). No Kerberos, pass-the-hash depth, lateral movement, BloodHound. **AD is what the large majority of real corporate pentests are**
- [ ] **`10-protecting-yourself/`** — personal security for a non-technical reader, in the shape `using-ai/` was written for. Password managers, passkeys, SIM-swap, device encryption, backups, a personal threat model, what to do in the first hour after a breach. **The one thing in the vault you could send to family** — and 90% of real compromise is what it would cover
- [ ] **Malware analysis & reverse engineering** — 2 passing mentions
- [ ] **API security** — no dedicated coverage
- [ ] Thicken `09-cloud-security` (**758 words, thinnest folder in the vault**), `08-governance-risk-and-compliance` (1,225), `01-fundamentals` (1,540)

### Structural

- [ ] **`foundations/` has no README** — the vault's largest section (~312,000 words, 16 sub-courses) has no entry point. Every other domain has one. **Found while linking `projects.md` files in Phase 7**
- [ ] **Practice exercises** exist in 12 domains, absent in 10 (backend, frontend, architecture, git, web3, engineering, robotics, hardware, game-dev, concepts). Lower priority than the above — `projects.md` now covers the reps gap for those

**Phase 7 total: 15 new files, 1 rewritten index, 14 READMEs updated.**

---

### Phase 8 — protecting-yourself, then mobile (2026-08-31)

**Both from his ask, in his order.**

- [x] **`cybersecurity/10-protecting-yourself/`** — ✅ **9 files, ~8,600 words.** The odd one out in that domain and deliberately so: sections 01–09 are written for someone defending an organisation, this one for **the reader themselves and the people who ring them.** Written in the [[using-ai/index|using-ai]] shape — no code, no jargon, honest about what's oversold. Your actual threat model (**you are almost certainly not being targeted**) → passwords, where **reuse not strength is the problem** → why SMS 2FA is the weak kind → the phishing tells that still work now AI has killed the old two → devices, and **an honest VPN answer** → backups, and **why sync is not backup** → your privacy footprint as an attacker's research budget → **an ordered checklist for when it's already happened**
- [x] **`mobile/`** — ✅ **23 files, ~18,000 words.** The gap Phase 6's audit named first. A 14-note **platform-agnostic** course (that's the point — it holds whichever stack you pick), `frameworks/{ios,android,flutter,react-native}`, `interview/`, `projects.md`
- [x] **`languages/08-swift/`, `09-kotlin/`, `10-dart/`** — ✅ **29 files, ~19,600 words.** Kotlin is deliberately the shortest of the three because [[languages/01-java/index|the Java course]] already covers the JVM underneath it; Dart is shortest overall because it holds few surprises for anyone who knows Java or TypeScript
- [x] **A correction carried into the build** — ✅ he said the mobile languages were "swift, dart, java, js". **Android is Kotlin, not Java** — Google went Kotlin-first in 2019 — so the track is Swift/Kotlin/Dart, with TypeScript already covered by [[frontend/frameworks/react/index|React]]
- [x] **Integration** — ✅ `languages/index` (the stale _"Kotlin would slot in if notes get written"_ line is now redundant and removed), root README tree, `INTERVIEW.md` (sixteen → seventeen), `project-ideas.md`, the Quartz landing page (six → **seven columns**), and a `mobile` symlink

**The load-bearing note in the mobile track is 03, the lifecycle.** Everything else — view models, saved-state handles, offline-first databases, resumable navigation — is a response to _the OS can destroy your process at any moment with no reliable warning._ Its testing section is the part most developers never do, and the interview bank says plainly that the process-death questions are what separate people who've shipped from people who've followed tutorials.

**And the honest labelling holds:** both tracks are `[reference]`. Nothing in `mobile/` has been shipped to a store by its author, and `mobile/projects.md` says so in its first line. The cheapest fix is its first rung — _survive process death_ — which is an afternoon.

**Phase 8 total: 61 new files, ~46,200 words, plus 6 indexes updated and 1 symlink added.**

---

### Phase 9 — the two offensive gaps (2026-08-31)

**From the queue, in priority order.** These were the two things I'd flagged as standing between him and getting stuck on his third HackTheBox box.

- [x] **`cybersecurity/11-binary-exploitation/`** — ✅ **7 notes.** Built as its own numbered section (parallel to `06-attacks-and-threats`, `07-security-operations`) rather than crammed into `02-ethical-hacking`, because it's a whole discipline. The load-bearing framing: **an exploit is a chain of primitives, and modern defences shifted the era from injecting code to reusing the target's own** — so the notes are ordered as base case → each mitigation → its bypass. `checksec` as a recipe is the recurring practical anchor
- [x] **`cybersecurity/12-active-directory/`** — ✅ **6 notes.** The bigger of the two in real-world terms: **internal pentesting IS AD pentesting**, and it's the CTF-learner's blind spot. Framing: **graph traversal with stolen credentials, not vulnerability exploitation.** Kerberos gets its own note early because nearly every named attack abuses "every ticket is encrypted with an account's hash"; BloodHound is named as the single highest-leverage skill; the defence note is the mirror of the attack notes
- [x] **Both assume the authorization from [[cybersecurity/02-ethical-hacking/01-rules-of-engagement-and-legal|note 01]]** — stated in every README and most notes. Dual-use material framed for lab, CTF (ROP Emporium, pwn.college, GOAD, HackTheBox), and authorised engagements, which is exactly the context [[cybersecurity/02-ethical-hacking/index|ethical-hacking]] already establishes
- [x] **Integration** — ✅ `cybersecurity/index` (two new sections), root README tree, and `cybersecurity/projects.md` — **whose stale "expect to learn these elsewhere until those notes exist" caveat is now three real reps** pointing at GOAD, ROP Emporium and pwn.college
- [x] **A self-inflicted cleanup** — ✅ `ln -s` into the `quartz/content/cybersecurity` dir-symlink created two recursive symlinks inside the real folders; removed. (cybersecurity is a _directory_ symlink, so its subdirs are auto-exposed to Quartz — no per-section symlink needed)

**Phase 9 total: 15 new files, ~12,900 words, plus 3 indexes updated.**

### Phase 10 — data engineering (2026-08-31)

**From the queue.** Built as its own top-level domain (not folded into `databases/` or `machine-learning/`), because it's a distinct discipline and a distinct career track — **the plumbing between the systems that run a business and the systems that analyse it.**

- [x] **`data-engineering/`** — ✅ **10 notes + README + projects + interview.** The gap the audit named: `databases/` is single-DB internals, `architecture/04` has the log/partitioning _theory_, `ai-ml/10-mlops` touches serving — but the discipline that _assembles_ pipelines had no home
- [x] **Framing decisions that shaped it:** the **operational/analytical split** as the root of everything (note 01), **ELT over ETL** as the change that defines the modern field, **idempotency** as the load-bearing operational discipline (note 08), and — deliberately, against the tooling hype — **"most data fits on one machine, measure before you distribute"** (note 06) and **"the modern data stack is frequently over-engineered"** (note 10). The vault's house style is honest assessment, and this field needed it more than most
- [x] **Cross-linked** into `databases/` (the layer below), `machine-learning/` (the layer above — MLOps is largely data engineering), `architecture/04-distributed-systems` (the log, partitioning), and the four indexes (root README tree, INTERVIEW 17→18, project-ideas, Quartz Infrastructure column + symlink)

**Phase 10 total: 14 new files, ~9,700 words, plus 6 indexes updated and 1 symlink.**

### Phase 11 — digital signal processing (2026-09-01)

**From the queue.** Placed under `foundations/` (not `hardware/` or its own top-level domain), because it's foundational maths-and-engineering alongside numerical-methods and information-theory, and it bridges three existing areas.

- [x] **`foundations/digital-signal-processing/`** — ✅ **9 notes + README + projects.** The gap the audit named: `hardware/` had RF, `information-theory/` had entropy and channels, `numerical-methods/` had interpolation — but sampling, Fourier, convolution, filters and modulation had no home
- [x] **Framing that shaped it:** the two load-bearing ideas are **the frequency domain** (any signal is a sum of sinusoids) and **convolution** (which _is_ multiplication in that domain) — the notes are ordered so 01–05 build to those, and 06–09 apply them. The **convolution theorem** (note 05) is the hinge, and it's deliberately connected to CNNs — _a conv layer is DSP convolution with learned kernels_ — which makes this folder upstream of computer vision, not just radio
- [x] **No interview bank** — correct and deliberate: it's `[reference]` tier, and INTERVIEW.md's stated principle is that reference tracks with no reps don't get banks (matching numerical-methods, information-theory et al.)
- [x] **The reps are unusually fun and cheap** — NumPy on a laptop, then a **~$30 RTL-SDR dongle** that decodes real aircraft (ADS-B). Legal because it's receive-only; the projects file says so
- [x] **Cross-linked** into `information-theory` (applied sibling), `hardware/06-radio-frequency` (the analog side of modulation), `ai-ml/computer-vision` (convolution), plus foundations/index (theory spine + reference list), foundations/projects, and the root README tree. **No Quartz symlink needed** — `foundations/` is a directory symlink, so the new folder is auto-exposed
- [x] **No INTERVIEW.md change** (no bank), and the theory spine is now nine reference courses

**Phase 11 total: 11 new files, ~11,000 words, plus 5 indexes/neighbours updated.**

### Phase 12 — malware analysis & reverse engineering (2026-09-01)

**From the queue.** Built as `cybersecurity/13-...`, the **defensive twin of [[cybersecurity/11-binary-exploitation/index|binary exploitation]]** — understanding programs rather than breaking them — completing the offensive-technical trio (11 exploitation, 12 AD, 13 RE/malware).

- [x] **`cybersecurity/13-malware-and-reverse-engineering/`** — ✅ **6 notes + README.** RE (static vs dynamic, formats, the legal line) → static analysis (**the cheap tells — hash/strings/imports — before reading code**) → dynamic analysis (**the safe lab, unpacking in memory**) → how malware works (one lifecycle, recurring techniques) → evasion (**why signature detection is losing, and defence moved to behaviour**) → the workflow (triage-to-deep-dive, IOCs, YARA)
- [x] **Framing:** deliberately _defensive and research_ — malware analysis to build detection, CTF `rev`, vulnerability research, interoperability. The dual-use line is stated in every note; **isolation is framed as a safety requirement** (you run live hostile code), and the practice ladder starts at zero-infection-risk crackmes/CTF before live samples. No "how to write malware" content — the focus is understanding, analysing, detecting
- [x] **No new interview folder** — consistent with 11 and 12; cybersecurity has one bank at `interview/`
- [x] **Integration** — cybersecurity/index (new section), root README tree, `cybersecurity/projects.md` (two reps: a crackme, then a lab-isolated sample + YARA rule). No Quartz symlink (cybersecurity is a directory symlink)

**Phase 12 total: 7 new files, ~9,700 words, plus 3 indexes updated.**

### Phase 13 — API security (2026-09-01)

**From the queue.** Built as `cybersecurity/14-...`, positioned as _"web security minus the browser"_ and structured around the **OWASP API Security Top 10 (2023)** as its backbone.

- [x] **`cybersecurity/14-api-security/`** — ✅ **6 notes + README.** What makes APIs different (**authorization dominates, not injection** — 3 of OWASP's top 5) → authentication (API keys, **the JWT pitfalls checklist**, OAuth, token storage) → **BOLA/IDOR** and the authZ family (BFLA, mass assignment, excessive exposure) → input validation, injection on an API surface, and **SSRF** (Capital One) → rate limiting and **business-flow abuse a rate limit can't catch** → the lifecycle (shadow/zombie APIs, misconfiguration, unsafe consumption, gateways, testing)
- [x] **Deliberately non-duplicative** — it overlaps [[cybersecurity/04-web-security/index|web-security]] and [[backend/07-auth/index|backend/auth]], so it covers only what's _API-specific_ and cross-links the general treatment for injection, OAuth and TLS. Positioned as the attacking-and-defending twin of [[backend/03-api-engineering/index|API design]]
- [x] **Integration** — cybersecurity/index (new section), root README tree, `cybersecurity/projects.md` (a BOLA/BFLA rep on crAPI), and cross-links added _into_ web-security, backend/api-design and backend/auth (so the building-side notes point at the security-side). No Quartz symlink (cybersecurity is a directory symlink)

**Phase 13 total: 7 new files, ~9,500 words, plus 6 files updated (3 indexes + 3 cross-links).**

### Phase 14 — thicken cloud security (2026-09-01)

**From the queue — the last substantive gap.** `09-cloud-security` was the vault's thinnest folder (one 637-word note for a whole domain).

- [x] **`cybersecurity/09-cloud-security/` — 1 note → 5.** The old single note was genuinely good but undersold the topic, so I split-and-deepened rather than rewrote: shared responsibility model → **identity-is-the-perimeter** (IAM depth, least privilege, and the _privilege-escalation paths_ over-permissioning enables — the same "permissions that reach permissions" idea as API BOLA) → **the attack surface** ranked (public buckets #1, then the metadata-service-via-SSRF path, tied explicitly to Capital One and my new API-security SSRF note) → **container/k8s** (the three layers, every default insecure) → **cloud-native defence** (shift-left, CSPM/CIEM/CNAPP, CloudTrail→SIEM, DevSecOps)
- [x] **Migration handled cleanly** — old note removed, its content preserved and expanded across the five, and the **2 external inbound links** (from `devops/12-sre.../04-devsecops` and `devops/00-physical.../02-virtualisation`) repointed to the new note 01
- [x] **Cross-linked** the new SSRF/metadata material to [[cybersecurity/14-api-security/04-input-validation-and-injection|API security's SSRF note]] — the two now reinforce each other on the Capital One attack path
- [x] **Integration** — 09 README rewritten, root README tree updated. No Quartz symlink (cybersecurity is a directory symlink)

**Phase 14 total: 4 new notes + 1 rewritten README (net +4 files, ~4,800 net new words), 2 inbound links repointed.**

### Phase 15 — thicken GRC and fundamentals (2026-09-01)

**From the queue — the last items.** Both folders were coherent and well-written but brief; the right fix was **adding the missing foundational concepts, not padding the good notes.**

- [x] **`01-fundamentals/` 3 notes → 5 + README.** The three existing notes (what cybersecurity is, CIA triad, attacker types) are good and untouched. Added the two concepts they _reference as important but never teach_: **`04-security-principles`** (the durable Saltzer-Schroeder principles — defence in depth, least privilege, fail-safe, zero trust, minimise-surface, no-obscurity — framed as a _reasoning tool_ you derive rules from) and **`05-threat-modeling`** (Shostack's four questions, STRIDE, trust boundaries — the bridge from the attacker taxonomy to a plan). Plus a README the folder lacked
- [x] **`08-GRC/` 2 notes → 4.** The folder was heavy on **R** (risk) and **C** (compliance), light on **G** (governance). Added **`03-governance-and-the-human-layer`** (running security as a _program_ — policy→standard→procedure hierarchy, the CISO/roles, and the human layer: awareness and a _blameless reporting culture_) and **`04-third-party-and-supply-chain-risk`** (the dominant modern breach vector — SolarWinds, Log4Shell, Target; SBOMs, vendor vetting — entirely absent before, and increasingly _the_ risk)
- [x] **Cross-linked** into the newer sections (security-principles ↔ cloud IAM/AD tiering/API BOLA; supply-chain ↔ cloud container supply chain and shift-left scanning; human-layer ↔ social engineering and protecting-yourself), so the fundamentals and GRC now tie the whole cybersecurity track together rather than sitting apart
- [x] **Integration** — both folder READMEs, the main cybersecurity README's Fundamentals list, and the root README tree. No Quartz symlink (cybersecurity is a directory symlink)

**Phase 15 total: 5 new files (4 notes + 1 README), ~6,500 words, plus 3 READMEs updated.**

**Also (Sep 2026): refreshed the root README's narrative intro** — it had drifted while the structure tree below it was kept current. Updated the built-out domains list, the build-your-own-shit count (13→16, +blockchain/VM/token guides), the cybersecurity one-liner (now 14 sections), and added start-here entries for mobile, data-engineering, web3 and DSP; noted that every domain now ships a `projects.md`.

### Phase 16 — data analysis (2026-09-01)

**His probe — "no more content gaps? data analysis?" — and he was right.** An honest audit found a genuine hole: the vault had [[data-engineering/index|data engineering]] (build the warehouse) and [[data-science/index|data science]] (models/inference), but the **enormous middle — the analyst discipline, the most common data job** — was missing. The data-scientist track even _distinguished_ the analyst without covering it. This also swept up the **time-series** gap (nothing on trend/seasonality/forecasting anywhere).

- [x] **`data-analysis/`** — ✅ **12 files (8 notes + README + projects + 2-file interview bank).** The analyst role vs engineer vs scientist → **SQL for analysis** (window functions & CTEs — the primary skill) → metrics & KPIs (vanity vs actionable, **Goodhart**) → exploratory & **diagnostic** analysis (_why did it change?_ as a method) → product analytics (funnels, cohorts, retention, **LTV:CAC**) → **time series** (decomposition, seasonality, forecasting — fills that gap too) → dashboards & **the semantic layer** → **communicating** (the deliverable is a decision)
- [x] **Positioned as the third data domain** so the stack reads engineering → analysis → science. Borrows the rigorous stats (A/B testing, causal inference) from the data-scientist track rather than duplicating; consumes the data-engineering warehouse. Heavily cross-linked to both
- [x] **Integration** — root README (tree + start-here), INTERVIEW (18→19), project-ideas, the Quartz **ML & Data** landing-page column + symlink

**Phase 16 total: 12 new files, ~13,000 words, plus 5 indexes updated.**

### Queued (not yet done)

- [x] **Distilled `sources/Developer habits.md`** — ✅ → [[concepts/01-best-practices/02-habits-that-make-change-easier|concepts/01-best-practices/07]], the 7 habits under one through-line (_make the next change easier_), cross-linked to clean-code, SOLID, type-driven design and the anti-corruption-layer pattern
- [x] **Practice-exercise files where they genuinely fit** — ✅ added drill+solution files to **DSP** (`10`/`11` — the one foundations theory course that lacked them, now consistent with all its siblings) and **data-analysis** (`09`/`10` — SQL is inherently drillable). **Deliberately NOT added to the applied build-domains** (backend, frontend, architecture, devops, mobile, etc.) — those use `projects.md` as their rep mechanism by design, and drill files there would be forced padding

## Queue after Phase 8

**Closed:** `mobile/` ✅ · `cybersecurity/10-protecting-yourself/` ✅

**Still open, in priority order:**

- [x] **Binary exploitation** — ✅ `cybersecurity/11-binary-exploitation/`, **7 notes, ~6,900 words.** Process memory → stack overflows and `ret2win` → shellcode → the mitigations (checksec as a recipe) → ret2libc/ROP → format strings and the heap → pwntools/pwndbg/practice
- [x] **Active Directory** — ✅ `cybersecurity/12-active-directory/`, **6 notes, ~6,000 words.** What AD is (the graph model) → Kerberos → enumeration/BloodHound → credential attacks → lateral movement/escalation → defending. Its projects entry points at GOAD
- [x] **`foundations/` README** — ✅ **written 2026-08-31.** The vault's largest section (15 courses, ~371 notes, ~312k words) had no entry point while every sub-course had one. Also fixed **a wikilink broken by a line wrap** in `devops/01-linux/12-bash-scripting`, found by scanning for unclosed `[[` — a check the earlier link validator structurally could not catch, since its regex required a closing `]]`
- [x] **Data engineering** — ✅ `data-engineering/`, **14 files (10 notes + README + projects + a 2-file interview bank), ~9,700 words + banks.** The operational/analytical split → warehouses/lakes/lakehouses → batch/streaming → ingestion & CDC → Kafka → Spark (and when not to) → dbt → orchestration/idempotency → dimensional modelling → data quality. Cross-linked from `databases/` and `machine-learning/` READMEs
- [x] **DSP / signal processing** — ✅ `foundations/digital-signal-processing/`, **11 files (9 notes + README + projects), ~11,000 words.** Signals & LTI → sampling/Nyquist → the frequency domain → FFT → convolution → filters → spectral analysis → modulation & SDR → practice. Cross-linked to hardware/RF, information-theory, and — the non-obvious one — computer-vision (a CNN's convolution _is_ DSP convolution)
- [x] **Malware analysis & reverse engineering** — ✅ `cybersecurity/13-malware-and-reverse-engineering/`, **7 files (6 notes + README), ~9,700 words.** RE and the legal line → static (the cheap tells) → dynamic (safe lab, unpack in memory) → how malware works → evasion → the workflow (IOCs, YARA). The defensive twin of 11, completing the offensive-technical trio (11/12/13)
- [x] **API security** — ✅ `cybersecurity/14-api-security/`, **7 files (6 notes + README), ~9,500 words.** Built around the OWASP API Security Top 10: what makes APIs different (authZ dominates) → authentication (JWT pitfalls) → BOLA/BFLA/mass-assignment → injection & SSRF → rate limiting & business-flow abuse → the lifecycle (shadow APIs, gateways, testing). Cross-linked to web-security, backend/api-design and backend/auth
- [x] **Thicken `09-cloud-security`** — ✅ **expanded from 1 note (758 words) to 5 notes (~5,600 words).** Shared responsibility → identity-is-the-perimeter (IAM + escalation paths) → the attack surface (public storage, exposed secrets, metadata/SSRF = Capital One) → container/k8s security → cloud-native defence (CSPM/CIEM/CNAPP, shift-left, CloudTrail→SIEM). Old single note's content preserved and redistributed; 2 external inbound links repointed
- [x] **Thicken `08-GRC` and `01-fundamentals`** — ✅ both expanded by _adding the missing foundational concepts_ rather than padding the (good) existing notes. **Fundamentals 3→5 + README:** added `04-security-principles` (defence in depth, least privilege, fail-safe, zero trust — a reasoning tool) and `05-threat-modeling` (the four questions, STRIDE, trust boundaries) — both were repeatedly _mentioned as important but never taught_. **GRC 2→4:** added `03-governance-and-the-human-layer` (the underweighted 'G' — policy hierarchy, the security program, and security awareness/blameless culture) and `04-third-party-and-supply-chain-risk` (SolarWinds/Log4Shell/Target, SBOMs — the dominant modern vector, absent before)
- [ ] Practice exercises for domains still lacking them (lower priority — `projects.md` files now cover the reps gap)
- [ ] Practice exercises for the 10 domains without them (lower priority — `projects.md` now covers the reps gap)

- [x] **A table of contents for the scheme of work** — ✅ his observation, and the justification turned out to be structural rather than cosmetic: the file summarised **153 topics with a 12-row block table** and nothing in between, so "where is X taught / when do I hit it" meant scrolling 624 lines. **And the file's own header says "week number = notebook section number" and "index on pages 1–4"** — so the notebook needs an index the source document never produced. \*\*Generated by \*\* between HTML markers, so it is regenerated rather than hand-maintained and cannot drift from the weeks below it., plus 39 files repointed and 3 indexes rewritten.

**Still open:** — a course (`01`–`07`) plus `frontend/frameworks/{react,next,css}`, mirroring `backend/`. **The bigger half of that is a _move_, not new writing**: ~44,000 words of React/Next material currently sit in `projects/`, indexed only by `frontend/index`. That's a findability problem, and it's the next batch. Combined 5d+5e: **22 notes, ~29,000 words**, and **no domain README now names exercises as missing.** The standing caveat applies harder than usual to the last one — three of its four notes are organisational disciplines, and a solo project has no dev/ops wall, no ticket queue and no on-call rotation to validate them against.

---

### Phase 17 — six more build guides (2026-09-11)

**His question, and it was the right one to ask:** *from this knowledgebase and from the build-your-own-x repo, are there projects I haven't added yet?* Two audits answered it. **Eleven vault domains had zero links into `build-your-own-shit/`** — `networking/`, `architecture/`, `computer-graphics/`, `information-theory/`, `data-engineering/`, `gpu-and-parallel-computing/`, `digital-signal-processing/`, `dsa/`, `mobile/`, `robotics/` and `desktop/` — against `web3/`, which links out from eleven files. And the [build-your-own-x](https://github.com/codecrafters-io/build-your-own-x) README has 31 categories, eight of them unanswered here after removing the three already declined.

- [x] **`build-your-own-shit/` 19–24** — ✅ ~10,100 words, Sep 2026. Chosen by intersecting two lists: **eleven vault domains had no link into the build folder at all**, and the [build-your-own-x](https://github.com/codecrafters-io/build-your-own-x) README has categories this folder never answered. **19 TCP/IP stack** — the only one that closes a hole *inside* the folder: guide 01 starts at `accept()`, and this builds what it was standing on, ending with 01 running on top of it. **20 Raft key-value store** — `project-ideas` had called this the best distributed-systems project there is since the file was written, and `architecture/` had no guide. **21 compressor** — the best ratio of ending to effort here: a weekend, and `gunzip` reads your output. **22 ray tracer** — the shortest path to something worth looking at, and `computer-graphics/` was eleven notes of pure theory. **23 debugger** — sits on top of more of the vault than any other guide, and `gdb` is an oracle at every milestone. **24 LLM** — guide 10 stopped at a multilayer perceptron, leaving the largest domain in the vault ending two decades early
- [x] **Wiring, which was the point** — ✅ `networking/`, `architecture/04-distributed-systems/`, `information-theory/` and `computer-graphics/` gained a **Build it** section or a Related entry pointing at their first guide; plus the four matching topic notes, `cybersecurity/11-binary-exploitation`, `compilers/09-linking-and-loading`, `ai-engineering/projects`, `architecture/projects`, `project-ideas` and `HOME`. **Declined explicitly in the index** rather than silently: bots, augmented reality, voxel engines, template engines, command-line tools, and a CHIP-8 emulator (guide 17 already covers it)

**The filter matters as much as the additions.** byox's bots, augmented reality, voxel engines, template engines and command-line tools were declined on the folder's own stated criterion — *build a toy version of something you rely on* — and that reasoning is now written into the index rather than left implicit. A CHIP-8 emulator was declined separately: guide 17's Python emulator already covers it.

**Still unwritten and defensible:** a DNS server, an append-only log in the shape of Kafka, a search engine (inverted index, TF-IDF, BM25), a reverse proxy and load balancer, a module bundler, and an actual game — the physics guide built the hard half and stopped.

---

## Suggested order

Each line is roughly one working session.

| #      | Batch                                                                           | Notes |
| ------ | ------------------------------------------------------------------------------- | ----- |
| ~~1~~  | ~~`languages/03-rust/`~~ ✅                                                     | 18    |
| ~~2~~  | ~~`languages/04-c/`~~ ✅                                                        | 13    |
| ~~3~~  | ~~`languages/05-cpp/`~~ ✅                                                      | 15    |
| ~~4~~  | ~~`backend/frameworks/`~~ ✅                                                    | 21    |
| ~~5~~  | ~~`foundations/os/`~~ ✅                                                        | 12    |
| ~~6~~  | ~~`foundations/compilers/`~~ ✅                                                 | 11    |
| ~~7~~  | ~~`build-your-own-shit/` — 01, 02, 07~~ ✅                                      | 3     |
| ~~8~~  | ~~`build-your-own-shit/` — 03, 04, 06~~ ✅                                      | 3     |
| ~~9~~  | ~~`build-your-own-shit/` — 05, 08~~ ✅                                          | 2     |
| ~~10~~ | ~~`engineering/01-continuum-mechanics/`~~ ✅                                    | 13    |
| ~~11~~ | ~~`engineering/02-control-theory/`~~ ✅                                         | 13    |
| ~~12~~ | ~~`robotics/` buildout~~ ✅                                                     | 14    |
| ~~13~~ | ~~_optional_ — theory of computation, computer architecture, discrete math~~ ✅ | 28    |

Batches 5 and 6 are inserted before `build-your-own-shit/` because the OS and compilers guides are blocked without them. Everything else follows the order requested.

**PHASES 0–4 COMPLETE (2026-08-16); Phase 5 added and completed 2026-08-22.** Phase 4 was added from a re-audit of every README's own stated-gaps section — the three long-deferred subjects, plus numerical methods and GPU/parallel computing, which turned out to be more load-bearing than any of them. **All five were built in dependency order in one session: 40 notes, ~59,000 words.**

**Phase 5 (2026-08-22) added three more**, found by gap-analysing two source courses rather than a syllabus — see above. **Nothing is queued.** The remaining gaps each README names are now _within_ domains rather than whole missing subjects — and **the vault-wide debt is reps, not notes.** Fourteen domains are `[reference]`; every one names its own remedy, and [[project-ideas|project-ideas]] carries the consolidated list.

**The standing debt is reps, not notes.** `engineering/`, `robotics/` and all three CS-theory domains are `[reference]`: read and assembled, never validated by building. Each one's README names what would close its own gap, and [[project-ideas|project-ideas]] carries the list.

---

## Related

- [[project-ideas|Project Ideas]] — the tiered build list this plan's Phase 2 goes deep on
- [[PRIMETECHIE|The Primetechie Path]] — the ranks these are meant to serve
- [[HOME|the home page]] — the current map
