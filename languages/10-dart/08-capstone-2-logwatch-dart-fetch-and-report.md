---
id: 57b9df8b-daca-4f94-9f35-0377aa9d0e30
---

# Capstone 2: Logwatch-Dart — Fetching and Reporting

**Logwatch-dart's back half: stub-fed fetching with `Future.wait`, an isolate sum over a copy boundary, and an atomic temp-and-rename report — all fragments over modelled counts.**

## Before you start
<!-- bite: 71e7b671-3b16-468b-b031-62547aeb5acd -->

You should have [[languages/10-dart/07-capstone-1-logwatch-dart-parse-and-aggregate|07 — Capstone 1]] complete: the $7$ valid entries, the $2650$-byte aggregate and the five ranked paths, on paper from the model. You should also be able to trace the sequential and `Future.wait` units and the isolate copy from [[languages/10-dart/04-async-and-isolates|04 — Async and Isolates]], and route a failure through `on`, `catch` and `finally` from [[languages/10-dart/05-testing-and-errors|05 — Testing and Error Handling]].

After this lesson you will be able to:

1. State the sequential and `Future.wait` modelled-unit traces for three stub-fed names, and say why the units are not durations.
2. Trace the isolate copy boundary over the fixture's byte counts: $2$ messages, $0$ shared references, one modelled sum.
3. Order the atomic report's steps — temp in the same folder, flush, one rename — and name the $2$ states a reader can ever see.
4. Say what an unobserved `Future.wait` sibling means when the first error arrives, as a stated rule.

Every programme here is written-not-run and every count is modelled in Python beside the rule it illustrates; the Dart spellings are fragments, and no network of any kind is claimed or needed.

## What fetching and reporting are
<!-- bite: d503c362-f259-4d45-a550-b7f202c48172 -->

Capstone 1 ended with the numbers on paper and nowhere for them to go: no summaries fetched, no report written, and a CPU-heavy sum still sitting on the one thread that draws the screen. But what does a programme do with a finished aggregate? It asks who those hosts belong to, it adds the bytes up somewhere the asking does not freeze it, and it puts the ranking in a file a reader can trust. This lesson builds that back half: a local stub fetch, an isolate sum, and an atomic write — in that order, because the report is only worth writing once the numbers it carries have been fetched and summed.

## Think of it like this
<!-- bite: af0d3c55-889e-45ff-bb7b-6034a2a18937 -->

Think of three errands to three counters in one office. Run them one at a time and you queue at each counter in turn; hand all three slips in at once and each counter works while you wait by the door, so you are done when the slowest counter finishes, not when all three waits are added together. And the finished list of errands goes on the noticeboard by sliding the new sheet over the old one in one motion — nobody ever reads half a sheet.

**Where the analogy stops working.** Counters in an office really do work in parallel time, and the modelled units below are invented counts for a trace, not durations anyone measured: the claim is the shape — sum against maximum — labelled modelled, with no millisecond promised. The noticeboard sheet also really is one motion; the file shape below is three modelled steps whose rename is the one atomic step, and its Dart spellings are fragments no machine ran here.

## Where we stopped
<!-- bite: ad48a94d-7d15-4a22-9803-d05e0b9eda52 -->

Logwatch-dart so far, by the gathering capstone 1 stated: $8$ fixture lines in, $7$ record entries counted, $2650$ bytes ranked with `/menu` at $2000$ first, $1$ garbled line refused. Nothing has been fetched and no report file exists — and none was built by a programme here: the parse and aggregate are fragments over a Python model, and this lesson keeps that exact status. The fetch below is fed by local stubs only, in the spirit of [[languages/10-dart/05-testing-and-errors|lesson 05]]'s fake repository: names go in, `User(name)` strings come back, and no network call of any kind is spelled, let alone run. The isolate sum copies the fixture's byte counts across a message boundary, and the report write is a temp-and-rename fragment whose steps are counted in the model.

## Terms used in this lesson
<!-- bite: e512ef95-a523-4166-852d-d79a0813d579 -->

1. **Stub-fed fetch**: A fetch whose answers come from a local stand-in instead of a service. The stub here takes a name and returns its `User(name)` string, so the concurrency shape can be traced with no network present at all.
2. **Modelled unit**: An invented count used only to trace a schedule's shape — sequential awaits add their units, `Future.wait` takes their maximum. A unit is not a millisecond, and no duration is claimed from any unit in this lesson.
3. **Isolate copy boundary**: The rule that what crosses between isolates is a copy. The worker mutates its own copy freely; the sender's list is unchanged, and the model holds $0$ shared references.
4. **Atomic report**: A report written so a reader sees the old file or the new one, never half of either: write a temp file in the same folder, flush it, then rename it over the destination in one step.

## Terms used in this lesson: the failure shape
<!-- bite: 32a86370-4eec-4976-81f5-bb81300ec9f5 -->

5. **Fail-fast wait**: What `Future.wait` does on the first error, as [[languages/10-dart/04-async-and-isolates|lesson 04]] stated it: the awaiting code sees that error while the other operations are still running, unobserved. The sibling is not cancelled by the seeing; it is simply no longer being watched.
6. **Temp-and-rename**: The two-move write behind every atomic report here: the temp file is written beside its destination — same folder, because a rename across folders is not the one-step move the shape needs — and only the rename replaces the reader's file.

## Step 1: the stub fetch, sequential and waited
<!-- bite: 70e72a37-5c5f-4a11-a5f4-ef3dc8aebce8 -->

The fetch shapes as labelled fragments, composing [[languages/10-dart/04-async-and-isolates|lesson 04]]'s fetch snippet and [[languages/10-dart/05-testing-and-errors|lesson 05]]'s fake with a local stub — written not run, and the second shape is the one the capstone keeps:

```dart
// Fragment — written not run; should return User(Ada), User(Bola), User(Kemi).
Future<String> fetchStub(String name) async => 'User($name)';

Future<void> sequential() async {
  final ada = await fetchStub('Ada');
  final bola = await fetchStub('Bola');
  final kemi = await fetchStub('Kemi');
  print([ada, bola, kemi]);
}

Future<void> waited() async {
  final users = await Future.wait([
    fetchStub('Ada'),
    fetchStub('Bola'),
    fetchStub('Kemi'),
  ]);
  print(users);
}
```

## Step 1: the units, traced modelled
<!-- bite: 72975a99-ef7b-413a-8695-228c502e2bd3 -->

Give the three stubs modelled units — `Ada` at $3$, `Bola` at $2$, `Kemi` at $4$, invented counts for the trace and not durations — and trace both shapes one operation per line:

1. **Sequential.** Start `Ada`: $3$ units complete. Start `Bola`: $2$ more makes $5$. Start `Kemi`: $4$ more makes $9$. The sequential shape models $9$ units.
2. **Waited.** Start all three together. `Bola` finishes at its $2$, `Ada` at its $3$, `Kemi` at its $4$. The wait is done when the slowest is done: the maximum, $4$ units — $5$ units less than the sequential trace.

**Done when** your prediction matches the model: sequential $3 + 2 + 4 = 9$ modelled units, `Future.wait` $\max(3, 2, 4) = 4$ modelled units, and the three stub results $3$ in number either way. [[languages/10-dart/04-async-and-isolates|Lesson 04]]'s carried pair traces the same shape at smaller size — $3 + 2 = 5$ sequential against $\max(3, 2) = 3$ waited — and no machine here timed either shape.

## Seeing the fetch and isolate flow
<!-- bite: da0db528-40e5-4a17-a332-f17c8a76d77d -->

The back half of the capstone in one modelled flow, units and copy counts on the nodes:

![Modelled async fetch and isolate flow: three stub fed names take modelled units 3 and 2 and 4, sequential awaits sum to 9 modelled units while Future wait takes the maximum 4 units, the atomic report renames one temp file over the destination, and the isolate boundary passes exactly 2 copied messages with 0 shared references and a modelled sum of 2650, with spawn costs labelled reference and no timing claimed](images/dt-capstone-fetch-isolate.svg)

Read it as the lesson's order: fetch first, because the report carries fetched names; isolate second, because the sum is the CPU work the fetch must not freeze; atomic write last, because nothing is worth publishing until both are done. Every number on a node is a model count, labelled modelled.

## Step 2: the isolate sum over the fixture bytes
<!-- bite: 5c15a6ec-b620-45df-b3d4-56203019cc91 -->

The isolate shape from [[languages/10-dart/04-async-and-isolates|lesson 04]], over capstone 1's byte counts — the seven numbers $1000$, $500$, $100$, $50$, $1000$, $0$, $0$ — as a fragment leaning on `Isolate.run`'s stated copy rule:

```dart
// Fragment — written not run; should return 2650 and leave byteCounts unchanged.
Future<int> sumInIsolate(List<int> byteCounts) async {
  return Isolate.run(() {
    var total = 0;
    for (final n in byteCounts) {
      total = total + n;
    }
    return total;
  });
}
```

## Step 2: the copy, read
<!-- bite: 7ad37f8d-f2da-4f93-9f3f-320f5a882e74 -->

**Done when** the trace says what the model asserts: the worker receives a copy of the $7$ counts, its sum runs $1000 + 500 = 1500$, $1500 + 100 = 1600$, $1600 + 50 = 1650$, $1650 + 1000 = 2650$, then two zeros change nothing — $2650$ in all. If the worker appends a $999$ to its copy, its list holds $8$ numbers while the sender's still holds $7$, and the modelled shared-reference count between the two sides is $0$ across exactly $2$ messages: one request carrying the copy out, one reply carrying the total back. Spawn and copy costs are labelled reference shapes in [[languages/10-dart/04-async-and-isolates|lesson 04]] and stay so here: no timing is claimed, modelled or otherwise, for starting an isolate.

## Step 3: the atomic report
<!-- bite: d62a3d7a-1051-4464-b892-c6f1083dd9d4 -->

The report write as a labelled fragment over `dart:io` spellings — written not run, checked and recorded on the learner's machine, with the flush and close spellings left as your filling-in where the fragment marks them:

```dart
// Fragment — written not run; should leave the new report whole at path.
Future<void> writeAtomic(String path, String text) async {
  final tmp = File('$path.tmp');       // same folder as the destination
  await tmp.writeAsString(text);
  // flush and close the temp here, on your machine's spellings
  await tmp.rename(path);              // the one replacing step
}
```

## Step 3: the three steps, counted
<!-- bite: efa830e0-268a-44a4-8185-06f86660fda3 -->

**Done when** you can recite the modelled steps and their counts: write the temp file in the same folder ($1$ step), flush it ($1$ step), rename it over the destination ($1$ step) — $3$ steps, $1$ rename, $0$ temp files left behind. A reader opening the destination during the write sees one of $2$ states: the old report whole, or the new report whole. The half-written state exists only inside the temp file, under a name no reader opens. Where the fragment's flush spelling differs on your SDK, that spelling is your filling-in; the contract fixes the step count and the reader's $2$ states, not the line that earns the flush.

## Worked example 1: the fetch units, both shapes
<!-- bite: 2834f90d-fea4-4b96-a37a-b4551e9d22d3 -->

Trace the three stub units $3$, $2$, $4$ through both shapes, one operation per line:

1. **Sequential.** $3 + 2 = 5$, then $5 + 4 = 9$ modelled units before the third result exists.
2. **Waited.** All three start together; finishes land at $2$, then $3$, then $4$; the wait completes at the maximum, $\max(3, 2, 4) = 4$.
3. **The difference.** $9 - 4 = 5$ modelled units separate the shapes, and the results are the same $3$ strings in the same order either way.

**Answer:** $9$ sequential, $4$ waited, $3$ results both ways — modelled units tracing a stated shape, with no duration claimed for any of them.

## Worked example 2: the isolate boundary, element by element
<!-- bite: a13b7262-647a-4fa3-88e3-c2d56420856e -->

Send the fixture's byte counts $[1000, 500, 100, 50, 1000, 0, 0]$ across the boundary and read both sides:

1. **Request.** A copy of the $7$ counts crosses as $1$ message. The sender's list and the worker's copy now hold equal numbers and no shared reference.
2. **Worker mutation.** The worker appends $999$ to its copy: its list holds $8$ numbers; the sender's still holds $7$, unchanged.
3. **Reply.** The summed copy crosses back as the $2$nd message: $2650$, the capstone 1 total, earned on the worker's thread.
4. **The count.** $2$ messages, $0$ shared references — the copy rule, modelled, with spawn cost a labelled reference shape and no timing asserted.

**Answer:** sum $2650$ returned, sender's list untouched at $7$ numbers, $2$ messages and $0$ shared references between the sides.

## Worked example 3: the atomic write, step by step
<!-- bite: 6d38cb85-7ff2-4acb-b888-a47e4132810c -->

Write the ranked report — `/menu 2000` and its four fellow lines, $5$ lines in all — over an existing report file:

1. **Temp.** The $5$ lines are written to the temp file beside the destination. The destination still holds the old report, whole.
2. **Flush.** The temp is flushed, so the bytes the rename is about to publish are the bytes just written.
3. **Rename.** One rename replaces the destination. Temp files remaining: $0$. Reader states during the whole write: old whole, then new whole — $2$ states, never a torn third.

**Answer:** $3$ modelled steps, $1$ rename, $0$ temp files left, $2$ reader states — the shape capstone 3's test spec will pin as fragments.

## The Dart in this lesson
<!-- bite: 83d67fd0-01f2-4902-8b20-1fba7c313bf6 -->

1. **Fetch waits by maximum, sequences by sum**: three stub units trace $3 + 2 + 4 = 9$ sequential against $\max(3, 2, 4) = 4$ waited, modelled units only — and a fail-fast wait leaves its siblings running unobserved, as stated rule.
2. **Isolates copy, never share**: the fixture's $7$ byte counts cross as a copy, return as $2650$ over $2$ messages with $0$ shared references, and spawn cost stays a labelled reference shape.
3. **Reports replace atomically**: temp in the same folder, flush, $1$ rename — $3$ modelled steps after which a reader has only ever seen $2$ whole states of the file.

## Common pitfalls and traps
<!-- bite: 7bc3a0d3-e2f4-42e3-9ff9-6f067b15e0e5 -->

1. **Reading modelled units as milliseconds.** The units trace a shape — sum against maximum — and nothing else. Any sentence of the form "the wait took $4$ units, so it took $4$ of anything real" has left the model behind; on a real machine the shape is checked, the numbers are not promised.
2. **Assuming a shared list across the isolate boundary.** There is no shared list: the worker's mutation is invisible to the sender by construction, and code written as if the sender's list changed underneath it is modelling the wrong mechanism.
3. **Writing the report straight over the destination.** Opening the destination for writing destroys the old report before the new bytes exist, so a crash mid-write leaves the torn file the temp-and-rename shape exists to prevent.
4. **Forgetting the sibling after a fail-fast error.** When `Future.wait` surfaces its first error, the other futures keep running unobserved. Code that assumes they stopped — or that their results will quietly arrive — has mistaken the stated rule for a cancellation guarantee.

## Check your understanding
<!-- bite: a758b96b-aa75-4e03-a5e9-aaa531671a83 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8d19c475" -->
   Three stub fetches model $3$, $2$ and $4$ units. `Future.wait` completes at which modelled total?

   - [ ] $9$ units — the three waits added together
   - [x] $4$ units — the maximum, when the slowest stub finishes
   - [ ] $2$ units — when the fastest stub finishes

   <details><summary>Answer</summary>

   $4$ units. The waited shape starts all three together and is done at the slowest finish, $\max(3, 2, 4) = 4$ — a modelled unit trace, claiming no duration.

   </details>

2. <!-- q: exact id="4ef3593d" answer="2" -->
   The isolate sum sends one request and receives one reply. How many messages cross the boundary in the model?

   <details><summary>Answer</summary>

   $2$ messages — the copied byte counts out, the copied total $2650$ back, with $0$ shared references between the sides.

   </details>

3. <!-- q: gap id="6f32ed87" answers="rename" -->
   The atomic report's replacing step is the temp file's ___ over the destination.

   <details><summary>Answer</summary>

   Rename. Writing and flushing prepare the temp in the same folder; the single rename is the step after which readers see the new whole file.

   </details>

4. <!-- q: open id="858bbd7b" -->
   A `Future.wait` surfaces an error from its first stub while the other two are still running. What is true of those two, as a stated rule?

   <details><summary>Answer</summary>

   Model answer: they keep running, unobserved. The awaiting code sees the first error at once — fail-fast — and nothing in that seeing cancels or collects the siblings; any later result or error from them arrives with no watcher unless the code arranged one.

   </details>

5. <!-- q: mcq id="04a3fe66" -->
   Why must the temp file live in the same folder as the destination?

   - [ ] So the filename sorts beside it in a listing
   - [x] So the rename is the one-step replace the atomic shape needs, rather than a cross-folder copy
   - [ ] So the flush step can be skipped

   <details><summary>Answer</summary>

   Same folder. The modelled claim is a single replacing rename after the flush; a temp elsewhere turns that step into a copy-and-replace tango, and the $2$-reader-states guarantee with it.

   </details>

6. <!-- q: exact id="c5a76850" answer="2650" -->
   The worker sums the copied counts $1000$, $500$, $100$, $50$, $1000$, $0$, $0$. What total should the reply carry, in the model?

   <details><summary>Answer</summary>

   $2650$ — $1000 + 500 = 1500$, $1500 + 100 = 1600$, $1600 + 50 = 1650$, $1650 + 1000 = 2650$, the two zeros changing nothing.

   </details>

## Check your understanding: worked problems
<!-- bite: 3d4368f9-900b-4944-ba03-6253f76d27b8 -->

1. <!-- q: exact id="e7e0e6ec" answer="8" -->
   Three fresh stubs model $5$, $1$ and $2$ units, awaited one at a time. Their sequential total is `___` modelled units? Type the number.

   <details><summary>Answer</summary>

   $8$ — $5 + 1 = 6$, then $6 + 2 = 8$ modelled units, summed because each await waits for the last.

   </details>

2. <!-- q: exact id="5d8a3dfe" answer="5" -->
   The same three stubs model $5$, $1$ and $2$ units under `Future.wait`. Their waited total is `___` modelled units? Type the number.

   <details><summary>Answer</summary>

   $5$ — $\max(5, 1, 2) = 5$, the slowest stub's unit count, with the other two finished and collected by then.

   </details>

3. <!-- q: gap id="9b95c2c4" answers="0" -->
   After the atomic write's $1$ rename completes, the modelled count of temp files left behind is `___`.

   <details><summary>Answer</summary>

   $0$ — the temp became the destination in the rename; a leftover temp means the write stopped between the flush and the rename, which the cleanup path owns.

   </details>

4. <!-- q: open id="41d61eaa" -->
   The worker copy of $[1000, 500, 100, 50, 1000, 0, 0]$ has $999$ appended to it. Predict each side's list length afterwards, and the shared-reference count between them.

   <details><summary>Answer</summary>

   Model answer: the worker's copy holds $8$ numbers and the sender's list still holds $7$, because the boundary copied rather than shared — $0$ shared references, so the append is invisible across the boundary by construction.

   </details>

## Practice — independent task
<!-- bite: fe6c1a36-3792-461a-b08c-cc8dfd1d0b0d -->

1. Re-trace the fetch shapes with stub units of your own choosing — three positive counts — predicting the sequential sum and the waited maximum before checking either against the modelled rule.
2. Write the three atomic steps for the ranked report on your own machine: temp beside the destination, flush on your SDK's spellings, one rename — deciding yourself where cleanup of a stranded temp belongs, since the contract fixes $0$ left behind but not the line that guarantees it.

**Done when** both traces match the modelled rule — sequential as the sum, waited as the maximum, neither spoken of as a duration — and the atomic steps stand as your own fragment with $3$ steps, $1$ rename and $0$ temp files left in the model.

## Tradeoffs, limits and extensions
<!-- bite: d724f73a-bb6e-4098-a955-9ccadf261ca8 -->

The waited fetch trades the sequential shape's simplicity for the maximum-shaped trace: on the model it saves $9 - 4 = 5$ invented units, and on a real machine it saves whatever the slowest stub owes — a claim this lesson states as shape only, since no Dart toolchain timed anything here. The isolate sum trades a copy for a thread: $7$ numbers cross and $1$ total returns, and whether that trade pays is a spawn-cost question labelled reference since [[languages/10-dart/04-async-and-isolates|lesson 04]], never a number this capstone asserts. The atomic write trades a temp file and a flush for the reader's $2$ whole states. Extensions deferred on the record: a real service behind the stub, back-pressure on a waited fan-out, and durability of the rename itself past a power cut — each a later contract, none needed to prove this assembly.

## Before moving on
<!-- bite: 27fcad9d-bf18-492b-8519-9767e18f8f80 -->

Logwatch-dart fetches, sums and publishes: $3$ stub results, a $2650$ isolate reply over a copy boundary, and a ranked report replaced atomically in $3$ modelled steps. What the programme still lacks is proof of its own claims — and a price for the string shapes it builds the report with.

**Next:** [[languages/10-dart/09-capstone-3-logwatch-dart-testing-and-pricing|09 — Capstone 3: Testing and Pricing]]. The test-group spec pins every number so far as fragments with modelled expectations, and the pricing pass counts concatenation against `StringBuffer` without measuring either.

## Related
<!-- bite: d23921ee-75fd-41b0-95f2-3282841e59e8 -->
- [[languages/10-dart/04-async-and-isolates|async and isolates]] — the units, the copy boundary and the fail-fast rule
- [[languages/10-dart/05-testing-and-errors|testing and errors]] — the fake behind the stub and the routing of its failures
- [[languages/10-dart/07-capstone-1-logwatch-dart-parse-and-aggregate|capstone 1]] — the aggregate this lesson fetches for and publishes

## About this lesson
<!-- bite: 5e00a344-6bbd-4cd9-aa3a-5ffdc72b4a9e -->

- **Not run yet:** no Dart or Flutter toolchain exists on the authoring machine (one bounded recheck: `which dart flutter` found nothing; `/opt/flutter/bin/dart`, `~/flutter/bin/dart`, `~/.pub-cache/bin/dart` and `/usr/lib/dart/bin/dart` do not exist; nothing was installed or downloaded), so every programme above is what it should print or return when compiled, modelled in `scripts/diagrams/dart_course.py` (stub units $3$, $2$, $4$ tracing sequential $9$ against waited $\max = 4$, a difference of $5$; [[languages/10-dart/04-async-and-isolates|lesson 04]]'s carried pair $3 + 2 = 5$ against $\max = 3$; isolate byte counts $7$ numbers summing to $2650$, worker copy $8$ after the append, $2$ messages, $0$ shared references; atomic steps $3$, renames $1$, temp files left $0$, reader states $2$) — asserted there before drawing, not observed Dart behaviour, and the picture is labelled modelled, not measured. The units are invented trace counts, never durations; spawn and copy costs stay labelled reference shapes with no timing claimed; the stub fetch is local-only with no network spelled or run; and the `dart:io` flush spellings are fragments whose exact form is the learner's filling-in. A LIVE-style queue entry for this subject puts the first real `Future.wait` run over these stubs and the first isolate spawn among this lesson's risks on the first real compile-and-run.
- **Level:** Advanced. Capstone 2 of 3 in [[languages/10-dart/index|Dart]]: fetch, isolate and atomic report gathered from the named-snippet thread. `[reference]` — read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence, and Flutter depth stays in the mobile track.
- **Sources:** the Dart subject's [[languages/10-dart/01-installing-and-setting-up-dart|lesson 01]]–[[languages/10-dart/06-tooling-and-codegen|lesson 06]] and subject page (reference, Aug 2026).
