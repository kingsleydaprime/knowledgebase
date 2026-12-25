---
id: f52bc22c-a134-4387-bd63-cb19ee8c5942
---

# When to Choose C++

**Choosing C++ for a backend means deciding whether an existing C++ process or C++-only libraries justify its build and safety costs.**

## Before you start
<!-- bite: d5f699d1-edb7-4604-ac42-29bddd9939a8 -->

You should already have:

1. [[backend/frameworks/drogon/02-the-core-backend/002-drogon|Lesson 002]]'s app answering `GET /` with 200, and the callback-versus-coroutine shape in your head.
2. The [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|lesson 001]] records in your notes: your compiler, CMake and Drogon package lines.

After this lesson you will be able to:

1. State the extending-versus-starting test in one sentence, and apply it to a service you are handed.
2. Say what C++ genuinely gives a backend, and what each item on that list costs.
3. Do the waiting-versus-computing arithmetic on a request, with the numbers labelled as chosen for the arithmetic.
4. Write Mama Put's decision paragraph — why this subject stays in C++ — in your own project notes.

## What choosing C++ is
<!-- bite: 3c50ef44-ea23-4b55-921b-3e18d6da805e -->

**C++'s remaining niche on the server is extending, not starting.** Everything in this lesson is the argument for that sentence. C++ on the server is defensible far more often than C — RAII and the standard containers remove the easy memory bugs while keeping the performance, and the index puts it exactly that way. But defensible is not the same as best: for a brand-new standalone service with no existing C++ and no C++-only libraries, the index's honest position is that Rust is the better choice, and Go wins on everything except raw performance and footprint.

So the question is never "is C++ fast enough?" It is: *what does C++ give this service that a memory-safe language does not, and is that worth the exposure?* A service that is already C++ answers instantly. A service choosing from scratch has to work for the answer — and most of the working is subtraction: waiting time, build time, and the safety discipline, each counted in the open.

## Think of it like this
<!-- bite: d7408600-9c34-407f-a683-a98548e59a8c -->

Think of extending a house versus framing a new one. Adding a room to a house that already stands is ordinary work — the walls, the wiring and the roof are there, and the new room joins them. Framing a whole new house from scratch is also ordinary work, but nobody sensible *starts* a new house by first quarrying their own timber when seasoned timber is sold by the load.

**Where the analogy stops working.** A house does not crash when a wall is mis-measured. A C++ service left to itself can read freed memory and keep answering as if nothing happened — the safety gap is real, it is not aesthetic, and no amount of "the team knows C++" closes it by itself. The extending case wins on everything except that gap; the rest of this lesson prices the gap honestly.

## Where we stopped
<!-- bite: 9af7c4f9-315c-4bc2-b137-1716971dac6c -->

Remember [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]]? `GET /` answered 200, and every other address knew nothing of us. Mama's kitchen is about to grow six menu routes ([[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]), and they will all be C++. Before they are, the decision underneath them gets written down once, in the open — because a subject that builds 99 lessons in a language owes its reader the argument for that language, not just the code.

## Terms used in this lesson
<!-- bite: 0a257d0c-3423-40e0-b104-457c9c5ad6b3 -->

1. **RAII**: This is short for **resource acquisition is initialization**: a resource — a lock, a transaction, a file — is owned by an object whose destructor releases it, so leaving a scope frees the resource even on an early return or an exception. It removes the leak-and-double-free class of bugs by construction, and it is why C++ is a different conversation from C.
2. **Memory-safe**: A language is memory-safe when the compiler or runtime rules out whole classes of memory mistakes — use-after-free, data races, out-of-bounds writes — before or while the program runs. C++ is **not** memory-safe: those mistakes remain reachable in ordinary modern C++, and nothing checks you.
3. **Reflection**: A language feature where the program can inspect its own types at runtime — field names, types, order — and act on what it finds. C++ has none usable yet, so every struct-to-JSON mapping in this subject is hand-written. That gap is felt on every endpoint, and the JSON lesson prices it.
4. **I/O-bound**: A workload whose time is mostly spent waiting — on the network, on a database — rather than computing. The waiting-versus-computing arithmetic below is why "it will be faster" is not yet a reason.
5. **Garbage collection (GC)**: Automatic reclamation of unused memory by a runtime. Go has it (with pauses reported as sub-millisecond — a claim about Go's collector, to re-check live before anyone leans on it); C++ and Rust have none, and pay for that with ownership discipline or proof instead.
6. **Build cost**: Everything a change pays before it can run: configure time, compile time, link time, the package a framework build needs. [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|Lesson 001]] made you record your toolchain; this lesson makes you count what building with it actually costs per change, on your machine, measured — never borrowed from a chart.

## The four scenarios
<!-- bite: 612efb80-29f1-4061-8a33-802b139fb1ca -->

The test, applied four ways. Each scenario is a service somebody could hand you tomorrow; the verdict reads straight off that position:

| Scenario | What already exists | Verdict |
|---|---|---|
| Add an admin API to a running game server | A whole C++ process, already built, already deployed | **C++** — adding HTTP to that process beats a second runtime, a second deployment and a serialisation boundary between them |
| A service that calls a C++-only vision or numerics library all day | The domain libraries are C++ | **C++** — the library is where the code is; wrapping it across a language boundary on every call is the worse design |
| A brand-new menu and orders API, nothing exists yet | No C++ anywhere | **Not C++** — Go for speed of shipping, Rust if no-GC latency is a hard requirement |
| A latency-critical service, an existing team that knows C++ deeply and not Rust | People, which are also an asset | **C++ defensible** — the safety gap is real, and so is the retraining cost of the alternative; the safeguards below are the price list |

Count the verdicts: $3$ of $4$ pass the extending test, and the one failure is the only scenario that *starts* from nothing. That is the whole pattern: **existing C++ (process, libraries, team) is a reason; a blank page is not.**

## Seeing the decision
<!-- bite: bb39b59b-3b8e-42a7-b43a-eb922b34664b -->

The four scenarios as one picture, grouped by what already exists — because the test is never about speed first.

![The extending-versus-starting test on four scenarios: a running C++ game server, a C++-only library called all day, and a latency-critical service with an existing C++ team pass the test, while a brand-new API with no C++ anywhere fails it: 3 of 4 scenarios pass](../../../images/drogon1-decision.svg)

## Step 1: apply the test to Mama Put
<!-- bite: 01d9b752-8c21-47f8-96b2-a8b349e60cf2 -->

Write the three facts about Mama Put that the test reads: it is a new food-ordering API, built from [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|lesson 001]] as a standalone service. Nothing in it already runs in C++. Nothing in its domain — menus, orders, payments — lives in a C++-only library.

So Mama Put itself fails the extending test, and saying so costs nothing, because this subject's reason for building in C++ was never "Mama Put needed C++". It is the same reason the subjects build the same API in Go, in Rust, in Java: one API, many frameworks, so the differences become visible and countable. Lesson 003's job is to make sure nobody leaves believing the blank-page case argues for C++. It does not. The safeguards in step 3 are what a team accepts *when* one of the three passing facts is theirs.

**Done when** your notes hold the three facts (new service, no existing C++ process, no C++-only domain library) and the verdict they produce, in one sentence.

## Step 2: do the waiting-versus-computing arithmetic
<!-- bite: 327b9ed6-c6d3-4f4d-aed8-c012b1ee6b84 -->

"If it will be faster" is the most common reason given for C++, and it is checkable arithmetic before it is a vibe. The numbers below are **chosen for the arithmetic, not measured anywhere** — pick your own split when you profile a real service; the shape of the calculation is what carries over.

A request's time splits into waiting (network, database) and computing (your code). Suppose, for the arithmetic, $100$ time units split as $95$ waiting and $5$ computing:

$$\begin{aligned}
\text{total} &= 95 + 5 &&\text{the split, chosen} \\
\text{computing halved} &= 5 \div 2 &&\text{divide the compute slice} \\
\text{computing halved} &= 2.5 &&\text{the new slice} \\
\text{new total} &= 100 - 2.5 &&\text{subtract only what halving saved} \\
\text{new total} &= 97.5 &&\text{waiting did not move} \\
\text{saved} &= 100 - 97.5 = 2.5 &&\text{the whole prize, in any language} \\
\end{aligned}$$

Halving the compute — the most a language choice could ever give you on this split, and usually much less — saves $2.5$ of $100$ units. Until a measurement says otherwise, a "faster" argument is an argument about $5$ units, not $100$. The data lessons will put a real database behind Mama Put, and that is where her time will actually go.

**Done when** you can redo the split with different chosen numbers — say $80$ waiting and $20$ computing — and state the saving in one line: $80 + 20 = 100$; $20 \div 2 = 10$; $100 - 10 = 90$; saved $10$.

## Seeing the waiting slice
<!-- bite: 4cb0c17b-fddc-4df7-9670-d2173b376388 -->

The step 2 arithmetic as a picture. The numbers are the chosen ones from the step — $95$ waiting, $5$ computing — drawn so the size of the prize is hard to miss.

![Illustrative arithmetic with numbers chosen for the step and measured nowhere: 100 time units split 95 waiting on I/O and 5 computing, halving the computing to 2.5 saves 2.5 units of the 100, so a language-speed claim touches only the computing slice until a measurement says otherwise](../../../images/drogon1-io-bound.svg)


## Step 3: price the safeguards (if you do choose it)
<!-- bite: 959bcdcc-a1c7-493b-a9ea-7ef1a6a75bb8 -->

When one of the three passing facts *is* yours — the process, the libraries, or the team — C++ is a rational choice with a price list attached. In order of value, from the earlier note this lesson re-derives:

1. **Modern C++ only** — RAII, `unique_ptr`, containers, no raw `new`/`delete`, enforced by the linter in your build, not by hope. → [[languages/05-cpp/15-modern-cpp-and-modules|the subset to write]]
2. **Sanitizers in test builds** — runtime checkers that turn the silent memory mistakes (use-after-free, races, undefined behaviour) into loud failures while testing. They are the closest thing C++ has to the guarantees other languages give by construction.
3. **Coroutines over callbacks** — the whole dangling-capture bug class from [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]] mostly disappears. → [[languages/05-cpp/14-concurrency|Concurrency]]
4. **A battle-tested HTTP layer** — Drogon or its peers, never a parser you wrote over the weekend. Untrusted input is where memory bugs become security bugs.
5. **Fuzz anything that parses untrusted input** — feed it garbage mechanically until it breaks, then fix zero.
6. **A reverse proxy in front** for TLS termination and malformed-request rejection, so the C++ process never meets raw internet bytes first. → [[backend/frameworks/drogon/02-the-core-backend/017-database-and-production|Database and Production]] takes the production shape up properly.

**Done when** your notes list all six, in order, with the one-line reason each belongs on the list.

## Step 4: write Mama Put's decision paragraph
<!-- bite: c423564f-622d-4150-b590-32f5d55c1541 -->

Create `mama-put-api/DECISION-cpp.md` in your project folder — the one file this lesson adds — and write the paragraph your own machine's facts support. Template, with the blanks yours to fill:

```text
Mama Put is a new standalone API: no existing C++ process, no C++-only
domain library. By the extending test, a new service like this one would
not choose C++ from a blank page. This subject builds it in C++ anyway,
the way the other framework subjects build the same API in their own
languages, so the cost stays visible: hand-written JSON mappings (no
reflection), build time I recorded in lesson 001, and the safeguards
above. Where C++ is right -- an existing C++ process, C++-only libraries,
or a team that already carries the discipline -- those three sentences
are the whole argument.
```

**Done when** the file exists in your project folder, reads as your own verdict rather than a copy of the template, and names all three costs this subject actually pays.

## Worked example 1: four scenarios, one test
<!-- bite: 2483562d-34c0-40a3-a2e4-93b926ed0cbb -->

Fresh hands, same test. For each scenario: does anything already exist in C++?

| Scenario | Existing C++ fact | Verdict |
|---|---|---|
| A simulator engine needs a results endpoint | the whole engine process | C++ — extend the process |
| A new CRUD service shipping next month | none; deadline is the fact | not C++ — Go ships fastest here |
| A photo service built on a C++ vision library | the library, called constantly | C++ — the library is the reason |
| A trading-adjacent feed handler, team fluent in C++, new to Rust | the team | C++ defensible, safeguards priced |

Verdict count: C++ or defensible $3$, not C++ $1$, and $3 + 1 = 4$. Notice the test never asked which language is fastest. It asked what exists. Speed entered only through the third row's team fact — as a cost of switching, which is the honest form of the argument.

## Worked example 2: the arithmetic with a different split
<!-- bite: 07e9d8ff-1a27-4522-980b-3a665fa6a326 -->

Same formula, fresh chosen numbers — a service where computing is a bigger slice, $80$ waiting and $20$ computing, total $100$:

$$\begin{aligned}
\text{total} &= 80 + 20 = 100 &&\text{add the slices} \\
\text{computing halved} &= 20 \div 2 = 10 &&\text{halve only the compute} \\
\text{new total} &= 100 - 10 = 90 &&\text{subtract the saving} \\
\text{saved} &= 100 - 90 = 10 &&\text{ten of a hundred} \\
\end{aligned}$$

Now the prize is $10$, four times the step 2 prize — because the compute slice quadrupled, $5 \rightarrow 20$, while the total stayed $100$. The lesson a profiler teaches: language arguments live and die on the size of the slice, and the slice is measured per service, never borrowed.

## Seeing the bigger slice
<!-- bite: eb1fe9f1-2fe7-481c-8b35-4b31883c1de4 -->

The second split as a picture: the compute slice quadrupled, $5 \rightarrow 20$, and the prize quadrupled with it, $2.5 \rightarrow 10$.

![Illustrative arithmetic with numbers chosen for worked example 2 and measured nowhere: 100 time units split 80 waiting and 20 computing, halving the computing to 10 saves 10 units, four times the step 2 prize because the compute slice quadrupled while the total stayed 100](../../../images/drogon1-io-bound-2.svg)


## Worked example 3: what the test refuses
<!-- bite: 8917c145-55d6-4a1e-b138-6aea8a59c910 -->

Three pitches for C++, judged by the test alone:

1. **"It will be fast enough to matter."** Refused until measured — step 2's arithmetic is the receipt it must produce: name the compute slice first.
2. **"The team knows C++."** Half-credit. Knowing the language is not knowing how to run a secure network service in it; the safeguards list is the difference, and it is a real skill with its own learning cost.
3. **"Our vendor SDK is C++."** Accepted — that is the library fact, the strongest one there is. Check first whether the SDK is a library you *call* (then the service around it can be anything) or a world you *live* in (then C++ is the honest host).

## Common pitfalls and traps
<!-- bite: aa367128-e04d-4a22-90d2-61c9314564e4 -->

1. **Choosing C++ because it is fast, with no measurement.** Step 2's arithmetic is the gate: name the compute slice, or the argument is about $5$ units dressed as $100$.
2. **Confusing "knows C++" with "runs C++ services safely".** Sanitizers, fuzzing, coroutine lifetimes and a reviewer who catches `[&x]` captures are a second skill, and it is the one the safeguards list prices.
3. **Letting the codebase drift into several dialects of C++.** C++ is several languages at once; without an enforced modern subset the codebase slowly contains all of them, and the safety story goes with it.
4. **Writing your own HTTP parser to "keep dependencies small".** Untrusted bytes are where memory bugs become breaches. A battle-tested layer (Drogon, Beast) is safeguard 4 for a reason.
5. **Claiming build and deployment costs from a chart.** Record your own in [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|lesson 001]]'s fashion; the commonly quoted container size (~100MB, dynamically linked libraries) is a starting observation about this stack, not a measurement of your build.
6. **Treating "defensible" as "default".** C++ beats C easily and loses the blank page to Rust and Go just as clearly. The test in step 1 is one sentence — run it before the framework comparison, not after.

## Check your understanding
<!-- bite: c6c6dd5e-118c-4013-983c-60b48dce8755 -->

Try each one before you open the answer.

1. <!-- q: mcq id="002e28f3" -->
   A team with no C++, no C++ libraries and no deadline pressure must build a new standalone API. The index's position is:

   - [ ] C++, because the performance settles it
   - [x] Not C++ from a blank page — Rust, or Go if shipping speed matters most
   - [ ] Whichever framework tops a benchmark chart

   <details><summary>Answer</summary>

   The second. The extending test finds nothing existing to extend, and the honest position is guarantees (Rust) or shipping speed (Go) from scratch.

   </details>

2. <!-- q: exact id="671615ad" answer="3" -->
   Of the four scenarios in the table, how many pass the extending test (C++ right, or C++ defensible)?

   <details><summary>Answer</summary>

   $3$ of $4$: the running process, the C++-only library, and the latency-critical team. Only the blank-page API fails.

   </details>

3. <!-- q: gap id="c83fb2e2" answers="extending" -->
   C++'s remaining niche on the server is ___, not starting.

   <details><summary>Answer</summary>

   Extending. An existing C++ process, library or team is the reason; a blank page is not.

   </details>

4. <!-- q: mcq id="fe1c3958" -->
   Which statement about C++ memory safety is the honest one?

   - [x] RAII and containers remove the easy classes, but use-after-free, invalidation and data races remain reachable and unchecked
   - [ ] Modern C++ is memory-safe if you avoid raw pointers
   - [ ] C++ is exactly as safe as C, no better

   <details><summary>Answer</summary>

   The first. Defensible far more often than C — and still not memory-safe. Both halves are the position.

   </details>

5. <!-- q: open id="1dabad40" -->
   A colleague says: "We chose C++ for the new API because Drogon is the fastest framework." Give the two-part reply this lesson teaches.

   <details><summary>Answer</summary>

   First, no benchmark is cited anywhere in this subject — framework choice here is argued by job-fit and completeness, and speed claims need a workload and a measurement. Second, even a real speed edge only touches the computing slice of each request (step 2), so the extending test — what already exists in C++ — is still the question that decides.

   </details>

6. <!-- q: exact id="cb676d63" answer="97.5" sigfigs="3" -->
   With the chosen split of $95$ waiting and $5$ computing (total $100$), halving the computing saves $2.5$. What is the new total?

   <details><summary>Answer</summary>

   $100 - 2.5 = 97.5$. The waiting slice did not move; only the halved compute slice changed.

   </details>

## Check your understanding: worked problems
<!-- bite: a2bf6112-7a5b-4a86-9382-ce89e1b4aed6 -->

1. <!-- q: exact id="a1d7c476" answer="85" -->
   Chosen split, fresh numbers: $70$ waiting, $30$ computing, total $100$. Computing is halved. What is the new total?

   <details><summary>Answer</summary>

   $30 \div 2 = 15$ is the new computing slice. The saving is $30 - 15 = 15$, so the new total is $100 - 15 = \mathbf{85}$ — checked the other way as $70 + 15 = 85$.

   </details>

2. <!-- q: open id="351b8256" -->
   A service must call a C++-only physics library on every request, and the team is fluent in Go but not C++. Apply the test in two sentences: verdict, and what you would check first.

   <details><summary>Answer</summary>

   The library fact passes the test for C++ — the code lives there. Check first whether the library is callable across a language boundary cheaply (a library you call) or whether the service must live inside its world (then C++ is the honest host), because that distinction decides between Go-with-a-boundary and C++.

   </details>

3. <!-- q: exact id="0e9866af" answer="1" -->
   Four scenarios from worked example 1: how many verdicts are "not C++"?

   <details><summary>Answer</summary>

   $1$: the new CRUD service shipping next month. The other three extend something that exists.

   </details>

4. <!-- q: mcq id="603d5003" -->
   Which safeguard most directly answers [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]]'s dangling-capture trap?

   - [ ] A reverse proxy in front
   - [x] Coroutines over callbacks — locals live in the coroutine frame across suspension
   - [ ] A bigger container image

   <details><summary>Answer</summary>

   Coroutines over callbacks. The trap was a lambda outliving its frame; the coroutine frame is allocated to outlive suspension, which removes that class by construction.

   </details>

## Practice — independent task
<!-- bite: d62b8081-95e2-465b-bf4f-26dfda7e3411 -->

Take two real services you know (your own projects count). For each, run step 1's three questions: Is there an existing C++ process? Are the domain libraries C++-only? Does a team already carry the C++ service discipline? Write one line per service ending in its verdict, and keep Mama Put's paragraph from step 4 beside them.

**Done when** both verdicts are written, each naming the existing fact (or its absence) that decided it, and neither verdict mentions a speed figure you did not measure yourself.

## Your project so far
<!-- bite: 042bfe0a-9751-49a8-a06b-977ddd4e190f -->

```text
mama-put-api/
├── CMakeLists.txt     ← unchanged from lesson 001
├── DECISION-cpp.md    ← step 4: why this subject builds in C++ anyway, costs named
└── src/
    └── main.cpp       ← lesson 002's program: GET / answering 200
```

No code changed in this lesson. The decision paragraph is the change — and [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]] now builds the menu routes on top of it, with eyes open.

## Tradeoffs, limits and extensions
<!-- bite: 308abe42-f6ea-4d76-9b87-9e3c3fc95f08 -->

The extending test is deliberately blunt: it prices starting fresh in C++ as a loss, and some teams will accept that loss for reasons the test does not see (a decade of C++ hiring pipeline is the usual one, and scenario 4's team fact is its shape). What the test refuses is only the unexamined version of the choice — speed asserted, slice unmeasured, safeguards unlisted. The subject's own position is stated in step 4's file because the reader deserves to see the argument made by the same standard the lesson teaches: costs named, numbers labelled, nothing borrowed from a chart.

## Before moving on
<!-- bite: a6774626-0b6e-4026-b14f-41b3ae8afd52 -->

You can run the extending test on any service handed to you, do the waiting-versus-computing arithmetic with labelled numbers, and list the six safeguards with their reasons: **existing C++ is a reason; a blank page is not; and "faster" is a claim about the computing slice until measured otherwise.**

**Next:** [[backend/frameworks/drogon/02-the-core-backend/004-routing|004 — Routing]]. The decision is written; now the menu gets its routes — six operations declared on one controller, counted and pinned.

## Related
<!-- bite: 2ef91c1f-c6ef-404d-a636-f86f9dadad95 -->

- [[backend/frameworks/drogon/02-the-core-backend/002-drogon|Drogon and the C++ Landscape]] — the options if the answer is yes
- [[backend/frameworks/c-sockets/02-the-core-backend/004-when-not-to-use-c|C: When Not to Use C]] — why C++ is the different conversation
- [[backend/frameworks/axum/index|Axum]] — the same niche, with guarantees
- [[backend/frameworks/drogon/index|Drogon]] — the subject index and its honest position

## About this lesson
<!-- bite: f68b5616-785e-4c6b-b54f-a98a4055852e -->

- **Not run against real Drogon yet:** nothing here executes. Scenario verdicts, counts and the waiting-versus-computing splits are modelled in `scripts/diagrams/drogon_batch1.py`, asserted before drawing; the splits are labelled illustrative wherever they appear, and no benchmark figure is asserted anywhere in the lesson. The one quantitative claim carried from the index — container images around 100MB for this dynamically linked stack — is flagged in pitfall 5 as an observation to re-measure, not relied on. LIVE entry 172 queues the measurements a live run could honestly add (your own build times from [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|lesson 001]]'s records among them).
- **Level:** Intermediate. Part of [[backend/frameworks/drogon/index|Drogon]]: the decision argued honestly against Rust and Go, and the cases where C++ is genuinely the right answer.
- **Sources:** the subject index's honest position (extending not starting; Rust for a new standalone service; Go winning except raw performance and footprint; the C++ costs list), this subject's earlier reference note on the decision (the four scenarios, the safeguards, the reflection gap), and [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]]'s coroutine lifetime trap.
