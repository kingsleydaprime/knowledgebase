---
id: c8612903-270a-45ce-87a7-df7e62f6b916
---

# Capstone 3: Logwatch-Dart — Testing and Pricing

**Logwatch-dart closed: a test-group spec over modelled verdicts, and a pricing pass — concatenation against `StringBuffer`, $5$ intermediates against $1$ buffer.**

## Before you start
<!-- bite: 6af5f140-b6d2-4ca6-9fc0-9c9f7679ce4f -->

You should have [[languages/10-dart/07-capstone-1-logwatch-dart-parse-and-aggregate|07 — Capstone 1]] and [[languages/10-dart/08-capstone-2-logwatch-dart-fetch-and-report|08 — Capstone 2]] complete: the fixture facts, the fetch units, the isolate sum and the atomic steps, all on paper from the model. You should also be able to trace `group` and `setUp` freshness and the cache count from [[languages/10-dart/05-testing-and-errors|05 — Testing and Error Handling]], and the `fakeAsync` virtual clock from the same lesson.

After this lesson you will be able to:

1. State the test-group spec's modelled expectations over the fixture: valid, refused, total, leader and cache counts.
2. Trace `setUp` freshness over $3$ tests: $3$ setups, api counts $1$, $1$, $1$ where an uncached shape would reach $6$.
3. Count the report built by concatenation ($5$ intermediates, lengths ending at $55$) against the `StringBuffer` shape ($1$ buffer, $5$ writes, $1$ `toString()`), and name the buffer-growth omission beside both.
4. Say what "extraction" means in this subject: modelled traces re-verified by re-running the diagram script, never a Dart run claimed without a binary.

Every test spelling below is a fragment with a modelled verdict, and every allocation count prices a defined trace — how many strings the trace creates — not measured bytes on any machine.

## What testing and pricing the capstone are
<!-- bite: 6f5864ca-1241-471f-84f2-7ffb44a50edf -->

Capstone 2 ended with a programme that fetches, sums and publishes, and with no proof of any of it: every number so far is a model count over fragments, and a model count is a claim nobody has checked. But what turns claims into a spec? Tests that state the expected counts before the code runs, each in a fresh world so one test's leftovers cannot flatter the next. And what does the finished programme cost to build its own report? A pricing pass that counts the strings each building shape creates, honestly labelled modelled — because the shapes are the lesson, and the bytes belong to a profiler on a real machine. This lesson closes the capstone with those two: the test spec, and the price.

## Think of it like this
<!-- bite: b240b897-a4ad-4aba-9d27-0847ce51a65c -->

Think of a recipe card pinned beside the stove, written before the cooking starts: seven good loaves expected, one burnt refused, the scale reading quoted to the gram. A fresh bowl for every attempt, so yesterday's flour dust cannot make today's loaf look heavier than it is. And the report of the day's ranking can be written two ways — copying the whole page out again for every new line, or writing line by line onto one open sheet and copying it once at the end.

**Where the analogy stops working.** A recipe card's numbers were weighed by somebody; these were asserted by a Python model over fragments no Dart machine ran, and the test spellings below are that card, not a kitchen that cooked. The copying-page picture counts pages, and the pricing counts below count strings a defined trace creates — real buffer growth inside the sheet is the named omission, never a weighed byte.

## Where we stopped
<!-- bite: f68ac0da-3fbb-44bf-8af5-e7198552ca26 -->

Logwatch-dart so far: $7$ valid entries and $1$ refused over the $8$-line fixture, $2650$ bytes with `/menu` at $2000$ first, $3$ stub results fetched by the waited shape, an isolate reply of $2650$ over a copy boundary, and an atomic report shape of $3$ steps leaving $0$ temp files. This lesson adds the proof layer and the price layer, both on paper exactly as the rest of the capstone was: test fragments whose expected counts are the model numbers already asserted, and a pricing trace over the $5$ ranked lines. Nothing was run on the authoring machine — no Dart, no test runner, no profiler — and the About section states what checking the fences here does and does not mean.

## Terms used in this lesson
<!-- bite: 8afa00a8-9541-4c97-b011-1d2d632fa93b -->

1. **Test-group spec**: The set of expectations this capstone pins before any run: named groups, a `setUp` that builds each test's world fresh, and modelled counts each test body must reproduce. The spec is fragments over the model, in [[languages/10-dart/05-testing-and-errors|lesson 05]]'s shapes.
2. **`setUp` freshness**: The rule that the world is rebuilt before every test, so a call count starts at $0$ again each time because the fake api object itself is new — not because anybody reset a counter by hand.
3. **Modelled verdict**: The pass or fail a fragment earns against the diagram script's model. $7$ valid against an expectation of $7$ is a modelled pass; no test runner produced it.
4. **Pricing pass**: Counting what a defined trace creates — strings, buffers, modelled units — as the price shape of a programme. A price here is an operation count over a stated trace, never a measured byte total.

## Terms used in this lesson: the pricing words
<!-- bite: caee103b-e8ff-4e06-be6e-a78e6f42c6b2 -->

5. **Intermediate string**: A string a trace creates on its way to the final one and then discards. Concatenation by repeated `+` creates one per step under this lesson's counting rule; the final string is not an intermediate.
6. **`StringBuffer` shape**: Building text by writing into one buffer object and converting it once with `toString()`. The shape here models $1$ buffer, $5$ writes and $1$ conversion for the $5$ ranked lines.
7. **Extraction**: In this lesson, and only this, the re-verification of the lesson's fences by re-running the diagram script's models — the modelled traces checked against the numbers printed here. No Dart was extracted, compiled or run to check them; without a binary no such run can happen, and the About section states that in full.

## Step 1: the fixture facts the spec pins
<!-- bite: 71d44cf0-0c0d-46f4-aa09-73bd97009e80 -->

The spec's expectations, each one a capstone 1 or 2 model count restated as something a test body must reproduce:

1. **Parse.** $7$ valid entries, $1$ refused, over the $8$-line fixture.
2. **Aggregate.** Total $2650$ bytes; `/menu` first at $2000$; hosts $2500$, $150$, $0$.
3. **Fetch.** $3$ stub results — `User(Ada)`, `User(Bola)`, `User(Kemi)` — by either shape, sequential $9$ modelled units against waited $\max = 4$.
4. **Isolate and atomic.** Reply $2650$ over $2$ messages with $0$ shared references; atomic steps $3$, renames $1$, temp files left $0$.

## Step 1: what the facts pin
<!-- bite: faf937db-cdc1-4d1f-95d9-baa1a5961ac1 -->

**Done when** you can point each fact at the lesson that earned it — parse and aggregate at capstone 1, fetch units and the copy boundary and the atomic steps at capstone 2 — and say the sentence this lesson adds: a fact becomes a spec expectation when a test body is written that must reproduce it in a fresh world. The counts themselves do not change; their status does, from traced model to pinned expectation awaiting a real runner.

## Step 1 continued: the test-group fragment
<!-- bite: d3990599-44d2-473b-bb09-eb760040fe3f -->

The spec as a labelled fragment in [[languages/10-dart/05-testing-and-errors|lesson 05]]'s `group` and `setUp` shapes, leaning on the fake repository from that lesson — written not run, with modelled verdicts stated under it:

```dart
// Fragment — written not run; expected counts are the model's verdicts.
void main() {
  group('LogwatchRepository', () {
    late FakeApi api;
    late Repo repo;
    setUp(() {
      api = FakeApi();          // a fresh fake before every test
      repo = Repo(api);
    });

    test('parses the fixture', () {
      expect(parseFixture().length, 7);        // 7 valid
      expect(countRefused(), 1);               // 1 refused
    });
```

## Step 1 continued: the aggregate and cache tests
<!-- bite: a8575fdd-4ad5-4e70-bc39-b542b2c501cb -->

The same fragment continued, inside the same `group` just opened — written not run, with the modelled verdicts stated under it:

```dart
    test('aggregates to the modelled total', () {
      expect(totalBytes(), 2650);              // hosts 2500, 150, 0
      expect(rankedPaths().first, '/menu');    // 2000 bytes, first
    });
    test('caches the second get', () {
      repo.get('1');
      repo.get('1');
      expect(api.callCount, 1);                // 2 gets, 1 api call
    });
  });
}
```

## Step 1 continued: the expectations, read
<!-- bite: 78c26c57-df31-44e2-81c7-40d8f6748877 -->

**Done when** the freshness trace matches the model over the spec's $3$ tests: `setUp` runs $3$ times, each test's fresh fake starts at $0$ calls, and the cache test's $2$ gets reach the api $1$ time — api counts $1$, $1$, $1$ across the three tests' worlds, $3$ calls in all where the same $3$ tests written without the cache would reach $2 \times 3 = 6$. The parse and aggregate tests carry capstone 1's model numbers as expectations ($7$, $1$, $2650$, `/menu` first); re-running the diagram script over the same fixture is the extraction that re-verifies those fences here, and no test runner has executed a line of the fragment.

## Seeing the allocation pairs
<!-- bite: defa3fb6-5f5b-4d0f-8cb7-98e3e3d9d674 -->

The pricing picture for the lesson, titled modelled not measured on its nodes:

![Modelled allocation pairs titled modelled not measured: building the five ranked report lines by string concatenation models 5 intermediate strings reaching 55 characters while a StringBuffer shape models 1 buffer with 5 writes and 1 toString reaching the same 55 characters, test freshness models 3 setups reaching one api call each, and buffer growth copies are named as omitted from every count](images/dt-capstone-allocation.svg)

Read the three nodes as the lesson's three honesty shapes: a trace count ($5$ intermediates), a shape count ($1$ buffer and its $5$ writes), and the named omission both sit beside. The test node's $3$ setups are the spec's freshness, drawn here because the pricing pass and the spec share one discipline: count what the defined trace does, name what it does not.

## Step 2: the report the concatenated way, counted
<!-- bite: 59610b59-3e3f-4a33-8d28-1d546047c5bc -->

Build the ranked report — the $5$ lines `/menu 2000`, `/beans 500`, `/orders 100`, `/missing 50`, `/salad 0`, each followed by a newline — the concatenated way, as a fragment:

```dart
// Fragment — written not run; counts below are the model's over the 5 lines.
var text = '';
for (final line in rankedLines) {
  text = text + line + '\n';
}
print(text);   // length 55 in the model
```

## Step 2 continued: the concatenated way, read
<!-- bite: 652f31e1-60f9-4677-b4a2-2e9ef7c3715d -->

**Done when** the cumulative lengths match the model one addition per line: `/menu 2000` plus its newline takes the text to $11$ characters, `+ /beans 500` and its newline to $22$, then $34$, then $46$, then $55$. Under the stated counting rule — strings the trace creates as values — that is $5$ concatenation steps creating $5$ intermediate strings, the last creation being the final $55$-character report itself. The discarded intermediates are the price shape: $4$ thrown away on the way, their character counts the trace above.

## Step 2 continued: the `StringBuffer` shape, and what the count omits
<!-- bite: 1fb60f0a-6e65-4a21-a473-9f034bde7f46 -->

The joined shape stands already from the fragment's other spelling — write into one buffer, convert once:

```dart
// Fragment — written not run; counts below are the model's over the 5 lines.
final buffer = StringBuffer();
for (final line in rankedLines) {
  buffer.write(line);
  buffer.write('\n');
}
print(buffer.toString());   // length 55 in the model
```

**Done when** you can state both halves of the honest sentence unprompted. The count: $1$ buffer created, $5$ line writes in the model's trace, $1$ `toString()` conversion, final length $55$ — $0$ intermediate strings against concatenation's $5$. The omission: a real `StringBuffer` grows its internal storage as content arrives, copying what it holds — real allocations and copies the model sets to zero by definition, named here rather than counted anywhere. The modelled pair asserts the shape — how many strings each defined trace creates — and a profiler on a real build remains the instrument that would price the real bytes. Extraction for this lesson means exactly this much: the traces above re-verified by re-running the script models, never by running the Dart.

## Worked example 1: freshness over three tests, counted
<!-- bite: 01e1b82e-49cf-4f5d-8e3d-f0f9b065575e -->

Run the spec's three test bodies against fresh worlds, one setup at a time:

1. **Test 1, parse.** `setUp` runs once: a new fake at $0$ calls. The body reads the fixture facts — $7$ valid, $1$ refused — no api calls made.
2. **Test 2, aggregate.** `setUp` runs again: another new fake at $0$, because freshness is a new object, not a reset counter. The body reads $2650$ and `/menu` first.
3. **Test 3, cache.** `setUp` runs a third time: a third new fake. Two gets reach the api once — its count stands at $1$ in its own world, $1$ in each of the other two worlds' counts where the cache was exercised the same way in the model trace.

**Answer:** $3$ setups, api counts $1$–$1$–$1$ in the modelled cache trace, $3$ calls in all against the uncached contrast of $6$ — asserted in the model, one fresh world per test.

## Worked example 2: concatenation, counted over five lines
<!-- bite: 0c1c0edd-1d3c-467e-8a60-7e14fba4d7d3 -->

Build the report by repeated concatenation, one line per step, showing the running length after each:

1. Start empty: length $0$, $0$ strings created.
2. Add `/menu 2000` and a newline: $10 + 1 = 11$ characters. $1$st intermediate.
3. Add `/beans 500` and a newline: $11 + 10 + 1 = 22$. $2$nd.
4. Add `/orders 100` and a newline: $22 + 11 + 1 = 34$. $3$rd.
5. Add `/missing 50` and a newline: $34 + 11 + 1 = 46$. $4$th.
6. Add `/salad 0` and a newline: $46 + 8 + 1 = 55$. $5$th — the final report.

**Answer:** $5$ concatenations, $5$ created strings at lengths $11$, $22$, $34$, $46$, $55$, final report $55$ characters — asserted in the model, one addition per line.

## Worked example 3: the `StringBuffer` shape, counted — and the honest count
<!-- bite: 9192f976-9794-454c-a5a8-61e7f9ff882b -->

Build the same $5$ lines into one buffer:

1. **Create.** $1$ buffer object. Strings created so far: $0$.
2. **Write.** Five line writes, each with its newline: the buffer's content grows $11$, $22$, $34$, $46$, $55$ characters in the model's trace — growth of content, counted as writes, $5$ in all.
3. **Convert.** One `toString()` creates the $1$ final string of $55$ characters. Intermediate strings created across the whole trace: $0$.
4. **The omission, stated.** Inside a real buffer, storing $55$ characters that arrive in $5$ writes takes internal growth and copying the model does not count — by naming it here, beside the $0$, rather than hiding it inside the $0$.

**Answer:** $1$ buffer, $5$ writes, $1$ conversion, $0$ intermediates, final length $55$ — against concatenation's $5$ intermediates to the same $55$, with buffer growth the named omission in both counts.

## The Dart in this lesson
<!-- bite: ee8e0975-3f7a-486d-b3c4-8bf34dde6a45 -->

1. **The spec pins the model**: $7$ valid and $1$ refused, $2650$ bytes with hosts $2500$, $150$, $0$, `/menu` first at $2000$, a cache trace of $2$ gets reaching $1$ api call, and $3$ setups giving each test a fresh world.
2. **Pricing counts trace shapes**: concatenation creates $5$ intermediate strings reaching $11$, $22$, $34$, $46$, $55$ characters; the `StringBuffer` shape creates $1$ buffer, takes $5$ writes and $1$ `toString()` to the same $55$ — with internal buffer growth named as omitted from every count.
3. **Extraction means re-running the models**: the fences above are re-verified by the diagram script's asserted traces, and no Dart extraction, test run or profiler run is claimed on this page.

## Common pitfalls and traps
<!-- bite: eb836e29-1c4e-4513-bd8e-90de1e8856e9 -->

1. **Resetting a shared fake instead of rebuilding it.** Freshness that comes from zeroing a counter on one shared object is one forgotten reset away from leaking state between tests. `setUp` building a new fake per test — [[languages/10-dart/05-testing-and-errors|lesson 05]]'s shape — makes the leak structurally impossible.
2. **Asserting a modelled verdict as a run result.** "The cache test passes with $1$ call" is true of the model and unwritten of any runner. Saying it as observed test output invents a run no machine made; the honest sentence names the modelled verdict.
3. **Quoting the buffer's $0$ intermediates as zero allocations.** The $0$ counts intermediate strings the trace creates as values. The buffer's own internal growth is real allocation beside that $0$, named as the omission — a profiler, not this count, prices it.
4. **Claiming coverage from modelled arms hit.** Tests whose expectations match the model have hit $0$ measured percent of anything. No coverage collector ran here, and no percentage appears in this lesson for exactly that reason.

## Check your understanding
<!-- bite: 138a16d0-d887-4eb1-b857-978d1fdba3be -->

Try each one before you open the answer.

1. <!-- q: mcq id="1687e9b9" -->
   The spec's `setUp` builds a new fake api and repository. What does the cache test's second `get` read its result from?

   - [ ] A shared fake whose counter was reset by hand
   - [x] Its own fresh repository's cache, in the world `setUp` just built
   - [ ] The first test's repository, carried over

   <details><summary>Answer</summary>

   Its own fresh repository. Freshness is a new api and a new repo before every test, so the $2$ gets reach that world's api $1$ time and no other test's leftovers can enter the count.

   </details>

2. <!-- q: exact id="5a693961" answer="3" -->
   The spec runs $3$ tests, each behind its own `setUp`. How many times does `setUp` run in the modelled trace?

   <details><summary>Answer</summary>

   $3$ times — once before each test body, $3$ fresh worlds in all, each starting its api count at $0$ because the fake object itself is new.

   </details>

3. <!-- q: gap id="ab1b25e0" answers="55" -->
   Concatenation builds the $5$ ranked lines to intermediate lengths $11$, $22$, $34$, $46$ and finally `___` characters.

   <details><summary>Answer</summary>

   $55$ — $46 + 8 + 1 = 55$ for `/salad 0` and its newline, the $5$th and final created string.

   </details>

4. <!-- q: open id="8cd94d4b" -->
   What does the `StringBuffer` shape's "$0$ intermediate strings" leave out, and why must the lesson name it beside the count?

   <details><summary>Answer</summary>

   Model answer: it leaves out the buffer's internal growth — the storage a real buffer allocates and copies as content arrives. Naming it beside the $0$ keeps the count honest as a trace shape: how many strings the defined trace creates as values, with the real bytes left to a profiler on a real build.

   </details>

5. <!-- q: mcq id="4a288415" -->
   What does "extraction" mean for this lesson's fences?

   - [ ] Dart source extracted from the fragments and compiled by a toolchain
   - [x] The modelled traces re-verified by re-running the diagram script's models
   - [ ] The test output extracted from a runner log

   <details><summary>Answer</summary>

   Re-running the script models. No Dart binary exists on the authoring machine, so the fences are checked against the asserted Python traces — and the About section states that no extraction run of the Dart itself is claimed.

   </details>

6. <!-- q: exact id="6808aa06" answer="2650" -->
   The aggregate test expects the modelled total over hosts serving $2500$, $150$ and $0$ bytes. What total should it assert?

   <details><summary>Answer</summary>

   $2650$ — $2500 + 150 = 2650$, then $2650 + 0 = 2650$, capstone 1's total restated as a pinned expectation.

   </details>

## Check your understanding: worked problems
<!-- bite: abf97de2-549a-4759-aecc-7e11df556466 -->

1. <!-- q: exact id="49fd1723" answer="1" -->
   In one fresh test world, the repository is asked for user `1` twice and caches the answer. How many times does its fake api get called in that world?

   <details><summary>Answer</summary>

   $1$ — the first get calls through and caches; the second is served from the cache, [[languages/10-dart/05-testing-and-errors|lesson 05]]'s trace restated in the spec.

   </details>

2. <!-- q: exact id="7de9fe96" answer="5" -->
   The report is built by concatenation over $5$ ranked lines, one `+` step per line. How many intermediate strings does the trace create, the final report included?

   <details><summary>Answer</summary>

   $5$ — one created string per line step, at lengths $11$, $22$, $34$, $46$ and the final $55$.

   </details>

3. <!-- q: gap id="ca433b98" answers="toString" -->
   The `StringBuffer` trace creates $1$ final string by calling `___` on the buffer once, after its $5$ writes.

   <details><summary>Answer</summary>

   `toString` — one conversion after the writes, $0$ intermediate strings before it, final length $55$ either way.

   </details>

4. <!-- q: open id="440d76d9" -->
   A fourth test is added to the spec's group, behind the same `setUp`. Predict, before running anything: the setup count, and the modelled api-call total across the four worlds if each world exercises the cache trace once.

   <details><summary>Answer</summary>

   Model answer: setups rise to $4$, one fresh world per test; each world's cache trace reaches its own api $1$ time, so the modelled total across the four worlds is $4$ calls — $1$ per world, never accumulated across worlds, which is exactly what freshness buys the spec.

   </details>

## Practice — independent task
<!-- bite: 9eb697eb-0f2a-42cb-935d-72ec81752550 -->

1. Add a fourth test to the spec on paper, behind the same `setUp`: predict its world's starting api count and the new setup total before checking either against the modelled rule.
2. Re-price the report with a sixth ranked line of your own: predict the concatenation trace's new final length and intermediate count, and the `StringBuffer` trace's new write count, stating the buffer-growth omission beside both predictions.

**Done when** both predictions match the modelled rule — setups counting tests one-for-one with api counts $1$ per exercised world, and the pricing traces growing by exactly your line's characters and $1$ step or write — with the omission named unprompted beside the buffer count.

## Gathering, stated plainly
<!-- bite: c4a8a55d-fa83-4ed8-8d90-87045aaee849 -->

The capstone's three lessons gathered by name, and this closing one states the full list once: the record entry and null refusal from [[languages/10-dart/02-types-and-null-safety|lesson 02]] and the maybe snippet, the materialised pipeline with `fold` and `groupBy` from [[languages/10-dart/03-classes-and-collections|lesson 03]], the fetch units, stream habit and isolate copy from [[languages/10-dart/04-async-and-isolates|lesson 04]], the sealed `Result`, the fake repository and the `group` and `setUp` shapes from [[languages/10-dart/05-testing-and-errors|lesson 05]], and the generated-member discipline whose absence the record entry respects from [[languages/10-dart/06-tooling-and-codegen|lesson 06]]. Capstone 1 added the CLF contract and the one-pass aggregate; capstone 2 added the stub fetch, the copy boundary and the atomic steps; this lesson added the spec and the price. Nothing arrived unnamed, no folder was ever claimed, and every mechanism above stands as a fragment over an asserted model — which is the honest shape of the whole build on this machine.

## Tradeoffs, limits and extensions
<!-- bite: b9e44fa9-3ee5-4282-8040-5abe31fc4aa0 -->

The spec trades a real runner's verdict for modelled ones: every expectation here is a number the diagram script asserts, and the first real `dart test` run remains the event that could falsify them — which is the queue the About section names. The pricing trades measurement for shape: concatenation's $5$ intermediates against the buffer's $1$ object, $5$ writes and $1$ conversion, with internal growth omitted by definition from both counts and real bytes left to a profiler. The `StringBuffer` shape itself trades a growing buffer's copies for the concatenation trace's discarded strings; which trade wins on bytes is a measurement this subject does not claim. Extensions deferred on the record: property-style tests over generated fixtures, a coverage run reported as measured, and a benchmark harness over the two report shapes — each a later contract with a real toolchain behind it.

## Before moving on
<!-- bite: c0cd15b4-d2f7-4d6f-8d97-5a348e3eb002 -->

Logwatch-dart is closed: parsed, aggregated, fetched, summed across a copy boundary, published atomically, pinned by a spec and priced as a trace. The build now has to be spoken, not just assembled — because an interviewer will ask for the numbers without the page open.

**Next:** [[languages/10-dart/interview/index|Interview Prep]] — the Dart interview bank, where these same counts are rehearsed as spoken answers. After the bank, the settling place for a build of your own, on a machine with a real toolchain, is [[languages/projects|Languages — Projects]].

## Related
<!-- bite: 049127a8-b385-4bd8-9821-9ca7824590b3 -->
- [[languages/10-dart/05-testing-and-errors|testing and errors]] — the `group`, `setUp`, cache and `fakeAsync` shapes spent here
- [[languages/10-dart/06-tooling-and-codegen|tooling and codegen]] — the coverage and analyzer honesty this spec inherits
- [[languages/10-dart/interview/index|interview bank]] — the spoken form of these counts
- [[languages/projects|the languages projects list]] — where the closing build would be named

## About this lesson
<!-- bite: d89d162f-6e1e-4f47-a1af-fef4f4ab56e3 -->

- **Not run yet:** no Dart or Flutter toolchain exists on the authoring machine (one bounded recheck: `which dart flutter` found nothing; `/opt/flutter/bin/dart`, `~/flutter/bin/dart`, `~/.pub-cache/bin/dart` and `/usr/lib/dart/bin/dart` do not exist; nothing was installed or downloaded), so every programme above is what it should do when compiled and run, modelled in `scripts/diagrams/dart_course.py` (fixture facts $7$ valid, $1$ refused, $2650$ bytes, `/menu` first at $2000$, hosts $2500$, $150$, $0$; fetch units $9$ sequential against $\max = 4$ waited; isolate $2$ messages, $0$ shared references, reply $2650$; atomic steps $3$, renames $1$, temp files left $0$; test freshness $3$ setups with api counts $1$, $1$, $1$ and the uncached contrast $6$; report concatenation $5$ creations at lengths $11$, $22$, $34$, $46$, $55$ against `StringBuffer` $1$ buffer, $5$ writes, $1$ `toString()`, final length $55$) — asserted there before drawing, not observed Dart behaviour, and the picture is titled modelled-not-measured. "Extraction" in this lesson means exactly one thing: the lesson fences' modelled traces re-verified by re-running those script models — no Dart extraction, compilation or test run happened or could happen without a binary, and no such run is claimed anywhere on this page. The test spellings are labelled fragments with modelled verdicts over the capstone contracts; no `dart test` executed them, no coverage collector measured a percentage, and no profiler priced a byte — internal buffer growth is the named omission beside the buffer's $0$ intermediates, and isolate scheduling and allocation behaviour beyond the modelled traces stay labelled reference. The subject's honest note stands unupgraded: `[reference]`, mobile depth owned by [[mobile/index|the mobile track]], performance modelled-not-measured, Dart-for-Flutter framing preserved. A LIVE-style queue entry for this subject puts the spec's expected counts, the $3$-setup freshness trace and the allocation pair (concatenation against `StringBuffer`) first among this lesson's risks on the first real compile-and-run.
- **Level:** Advanced. Capstone 3 of 3 in [[languages/10-dart/index|Dart]]: testing and pricing close the independent assembly. `[reference]` — read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Dart subject's [[languages/10-dart/05-testing-and-errors|lesson 05]] and [[languages/10-dart/06-tooling-and-codegen|lesson 06]] and capstones 1–2 of this subject (reference, Aug 2026).
