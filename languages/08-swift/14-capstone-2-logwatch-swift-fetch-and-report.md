---
id: f080d2d3-d5fd-41a9-b807-4c835c5a4b1c
---

# Capstone 2: Logwatch — Fetching and Reporting

**Logwatch's second half fetches three summaries concurrently through an actor-isolated fetcher backed by a local stub — never a network — collects the results by name so completion order cannot leak into the report, and writes its report by writing a neighbour file and replacing the destination in one step — so a reader never sees half a report.**

## Before you start
<!-- bite: c5f04a98-e113-4e81-80f1-f5e9bbcf3c38 -->

You should have [[languages/08-swift/13-capstone-1-logwatch-swift-parse-and-aggregate|13 — Capstone 1]]: the parse and aggregate fragments composed, seven valid entries totalling $5465$ bytes over the eight-line fixture, one line refused as nil, `/menu` ranked first at $4652$.

After this lesson you will be able to:

1. Run three stub fetches concurrently behind an actor-isolated fetcher and state the modelled units against sequential fetching.
2. Collect task-group results into a dictionary by name, and explain why arrival order must never reach the report.
3. Trace the actor's modelled hop steps for serial calls, one inside at a time.
4. Build the five-line report and write it atomically — temp file beside the destination, then one replace step — naming each crash moment.

Fetching here is a shape with a stand-in: the fetcher answers from a local stub dictionary, so no network call is made or claimed anywhere in this lesson. The capstone stays at the spine's depth, as every lesson of this subject did.

## What fetching and reporting are
<!-- bite: 7338fb54-f982-4ae8-9429-877836531ab0 -->

Remember the gatekeeper's tally book from capstone 1: seven entries counted, paths ranked, `/menu` leading at $4652$ bytes. But a tally of the log file alone misses half the programme — the summaries of neighbouring services that the report carries beside its own counts. Fetching those summaries means waiting on work outside the parse, and waiting three times over is where async earns its place: started together, the three waits overlap; started one after another, every wait is paid in full. Reporting is the other half: the built text must reach its file without a crash ever leaving an empty or half-written report behind. This lesson teaches both halves as shapes — the concurrent fetch through an actor-isolated fetcher with a local stub, and the atomic write through a same-folder temp file and a replace.

## Think of it like this
<!-- bite: 72c6b774-5d31-4417-aa94-1b14ff1b3fe2 -->

Think of three errands sent out at once instead of one after another. Three runners leave the gate together; the fastest — the salad errand, a short walk — is back long before the others, but the notice pinned to the board lists the errands in the order the tally book already decided, not the order the runners returned. And think of the day's notice itself: it is drafted on scrap paper first, and only when the drafting is finished does the gatekeeper pin the scrap over yesterday's notice in one motion. Nobody ever reads half a notice, because the pinning is one act.

**Where the analogy stops working.** Runners are people; fetches are tasks that suspend at an `await` and resume later, as [[languages/08-swift/10-concurrency-and-actors|lesson 10]] traced — the "returning early" is a saved state, not a person drinking water. And Swift task groups make no promise about arrival order at all, which is why the board here is a dictionary keyed by name: the ranked order is reimposed by the collector, never inherited from the runners. The pinning motion is likewise a filesystem replace: one step within the same folder, a copy-and-delete across folders, which is why the temp file must live beside its destination.

## Where we stopped
<!-- bite: 3e3c011e-eec7-4dd6-8be7-5311890ba296 -->

Logwatch-swift parses and aggregates on paper; its ranked paths exist only as fragments a learner fills in, and nothing has been fetched from anywhere. The actor shape from [[languages/08-swift/10-concurrency-and-actors|lesson 10]] — one inside at a time, the $8$-step modelled hop trace — is the gathering source for the fetch half, and capstone 1's ranked lines are the source for the report half. This lesson adds the fetcher and the atomic write as labelled fragments: three concurrent stub fetches collected by name, five report lines in ranked order, one temp-and-replace landing. No cumulative folder is pretended into existence; the fragments compose named snippets, exactly as the spine was threaded.

## Terms used in this lesson
<!-- bite: 4700c7a8-45e9-4f1f-8be1-8bd4877c5545 -->

1. **Actor-isolated fetcher**: An `actor` owning the summary cache, so outside calls hop in one at a time. Its stored dictionary is touched only from inside, the [[languages/08-swift/10-concurrency-and-actors|lesson 10]] guarantee spent on logwatch's summaries.
2. **Local stub**: A stand-in fetcher answering fixed payloads from a dictionary in the programme itself — here three payloads, and `nil` for any other name. A stub answers; it never calls anything outside the process, and this lesson claims no network behaviour for it.
3. **Bounded fetch**: A fixed, named set of concurrent operations — here exactly three fetches, started together and gathered by one task group. The bound is the count: no loop spawns work without limit, and the gather knows when it is done.

## Terms used in this lesson: the waiting rules
<!-- bite: 9f89c704-19c4-465b-aacf-81ea840a18b7 -->

4. **Task group**: Structured concurrency's fan-out: child tasks added to a group scope, results collected as they finish, the scope unable to exit until every child is done. Arrival order is completion order, which is why this capstone collects by name instead of trusting it.
5. **Atomic replace**: Writing the new contents to a temp file in the same folder as the destination, then replacing the destination with it in a single step. Readers see the old file or the new one, never part of either.
6. **Temp file**: A scratch file on the same filesystem as its destination, written in full before the replace. Same-folder is the load-bearing word: a move across filesystems is copy-then-delete, which is two steps and not atomic.

## Step 1: the actor and its stub
<!-- bite: 5e708164-f353-4e54-a5c6-73bbcefd66d0 -->

Put the fetcher in its fragments — the actor from [[languages/08-swift/10-concurrency-and-actors|lesson 10]]'s shape, the stub as a local dictionary the fetcher consults. Both are labelled fragments, written not run:

```swift
// Fragment — written not run; payloads should match the modelled stub.
actor SummaryFetcher {
    private var cache: [String: String] = [:]

    func summary(for name: String) -> String? {
        cache[name]                       // modelled read inside the actor
    }

    func store(_ value: String, for name: String) {
        cache[name] = value               // modelled write inside the actor
    }
}

let stubPayloads: [String: String] = [
    "menu": "menu: 3 requests, 4652 bytes",
    "beans": "beans: 1 request, 612 bytes",
    "salad": "salad: 1 request, 0 bytes",
]
```

## Step 1: the seam, stated
<!-- bite: fadd4039-3dc6-4f3a-b236-52ed99641d63 -->

**Done when** the actor and the stub stand as fragments, the stub should answer its three payloads verbatim and no value for an unknown name — modelled calls count $3$ for the three named fetches — and you can narrate the modelled hop trace for two serial calls: fetch, enter the fetcher actor, read the cache, leave with the payload; fetch, enter, write the cache, leave — $8$ modelled steps, never two inside at once. A real fetcher would sit behind the same actor shape carrying a reused session; that spelling is deliberately absent and no network type is named, run or claimed. The actor's spellings beyond this trace are [[languages/08-swift/10-concurrency-and-actors|lesson 10]]'s stated rules, labelled reference where the trace ends.

## Step 1 continued: three waits, overlapped
<!-- bite: 94d14984-d816-4a56-ac10-62e74ff374e6 -->

Fetch concurrently in a task group, start all three children, then collect — the batch-3 shape re-spent on logwatch's three names:

```swift
// Fragment — written not run; collection is by name, order reimposed after.
let names = ["menu", "beans", "salad"]
let summaries: [String: String] = await withTaskGroup(
    of: (String, String?).self
) { group in
    for name in names {
        group.addTask {
            (name, stubPayloads[name])   // local stub concept only
        }
    }
    var byName: [String: String] = [:]
    for await (name, payload) in group {
        if let payload { byName[name] = payload }
    }
    return byName
}
```

## Step 1 continued: collected by name
<!-- bite: 98d25ff7-1d7f-4caf-963c-deeab2b34de0 -->

**Done when** the three fetches are started before any result is awaited, the dictionary should hold the menu payload under `menu`, beans under `beans` and salad under `salad` — however they finished — and you can state the modelled units: with modelled durations menu $2$, salad $1$, beans $3$, sequential fetching pays $2 + 1 + 3 = 6$ units, concurrent fetching pays $\max(2, 1, 3) = 3$, and the modelled completion order is salad, menu, beans against a request order of menu, beans, salad. The durations are model units, and completion order is a trace choice here, not a scheduling claim about any real run: Swift task groups promise no arrival order, which is precisely why the dictionary, keyed by name, carries the results to a report that emits them in ranked order.

## Seeing the fetch and the report
<!-- bite: 2751afc0-fb11-4f49-8d9b-411f5b306f41 -->

The modelled fetch flow and the atomic landing, with their counts on the nodes:

![Fetching through the actor isolated fetcher and landing the report atomically, traced as a labelled model: a local stub answers three payloads with unknown refused as nil, the actor admits one call at a time through eight modelled hop steps for two serial calls, six modelled units sequential become a concurrent maximum of three, results are collected by name so ranked order emits the report, the report is 55 characters of 50 text plus 5 newlines, and a temp file beside its destination replaces it in one step](images/sw-capstone-fetch-report.svg)

Read it top to bottom: stub answers, actor admits one at a time, waits overlap, the dictionary reimposes order, the text is built, the replace lands it. The picture is labelled modelled on its nodes — no fetch was started by a runtime and no file was replaced on this machine.

## Step 2: building the report lines
<!-- bite: b336dace-5308-451a-ad94-2b8e83477b00 -->

Build the report from capstone 1's ranking — five lines in ranked order, one newline ending each:

```swift
// Fragment — written not run; should build the 55-character report.
let reportLines = ranked.map { "\($0.path) \($0.value.bytes)" }
let report = reportLines.joined(separator: "\n") + "\n"
```

**Done when** the report should measure $55$ characters — the five lines `/menu 4652`, `/beans 612`, `/missing 153`, `/orders 48` and `/salad 0` holding $10$, $10$, $12$, $10$ and $8$ characters of text, $50$ in all, plus $5$ newlines, Worked example 2 below. What building it costs in modelled string creations against concatenation is capstone 3's pricing pass; here the joined shape is used because it states the text in one line, and its count is quoted there, not assumed.

## Step 2 continued: writing it atomically
<!-- bite: 8875e1a9-6c36-4bf5-a521-4c846e5ae7cc -->

Write the report by temp-and-replace, the two steps the model asserts in order. The Foundation spellings are labelled fragments at lesson depth — the filling-in of the exact replace call is yours on a toolchain:

```swift
// Fragment — written not run; Foundation spellings composed, not compiled.
let tempURL = reportURL.appendingPathExtension("tmp")
try report.write(to: tempURL, atomically: false, encoding: .utf8)
try FileManager.default.replaceItem(
    at: reportURL, withItemAt: tempURL,
    backupItemName: nil, options: [], resultingItemURL: nil)
```

## Step 2 continued: the atomic moments
<!-- bite: 0111cd6c-c312-4250-90d8-5facfe5a118b -->

**Done when** the temp path sits beside the destination (same folder, by construction), the write completes before the replace is attempted, and you can name the three modelled moments: crash during the temp write leaves the old report untouched; crash after the write but before the replace still leaves the old report standing; the replace step itself lands the new report whole and the temp path is gone. The stray `.tmp` a crash can leave behind is overwritten by the next run's write to the same path — or cleaned by your own cleanup in Practice. No file moved on this machine; the moments are the model's asserted order.

## Worked example 1: overlapped waits, collected by name
<!-- bite: 62f2a736-3cdd-47d0-be8f-2db7c92c3b5e -->

The three stub fetches under the model, with modelled durations menu $2$, beans $3$, salad $1$:

1. **Sequential.** Menu, then beans, then salad, each waited on before the next starts: $2 + 3 = 5$, then $5 + 1 = 6$ units in all.
2. **Concurrent.** All three started, then one gather: the waits overlap, so the modelled cost is $\max(2, 3, 1) = 3$ units.
3. **Completion against emission.** In the trace the salad fetch finishes first, then menu, then beans — completion order salad, menu, beans. The dictionary nevertheless holds each payload under its name, and the report emits the ranked subsequence menu, beans, salad. The stub counts $3$ calls for the three named fetches, and an unknown name answers `nil`.

**Answer:** $6$ units sequential against $3$ concurrent, results keyed by name and emitted in ranked order — asserted in the model. Durations are model units, and completion order is a trace choice here, not a scheduling claim about any real run.

## Worked example 2: the report's length
<!-- bite: de352d38-995c-4e26-af60-6f86f6568317 -->

The five ranked lines, measured character by character:

1. `/menu 4652` is $10$ characters: $5$ for the path, $1$ for the space, $4$ for the digits.
2. `/beans 612` is $10$; `/missing 153` is $12$ — $8$ for the path, $1$ space, $3$ digits; `/orders 48` is $10$; `/salad 0` is $8$.
3. Line text sums $10 + 10 = 20$, $20 + 12 = 32$, $32 + 10 = 42$, $42 + 8 = 50$. One newline per line adds $5$: $50 + 5 = 55$.

**Answer:** $55$ characters in the finished report — $50$ of text and $5$ newlines, asserted in the model. Capstone 3 prices how many strings are created building it both ways; the text itself is identical either way.

## Worked example 3: the atomic moments
<!-- bite: a3605bbb-1a0a-476d-8cd6-bf6e71b6e107 -->

Walk the write at its three crash points, with yesterday's report standing at the destination:

1. **During the temp write.** The half-written temp exists; the destination still holds yesterday's report, whole.
2. **After the write, before the replace.** The temp is complete but unmoved; the destination is still yesterday's.
3. **The replace itself.** One step swaps the destination. After it, the new report stands whole and the temp path is gone.

**Answer:** at no modelled moment does the destination hold part of a report — the old file or the new one, never a mixture. Writing directly to the destination instead would truncate it first and fail the middle moment entirely: a crash then leaves the destination empty.

## The Swift in this lesson
<!-- bite: 9c615129-dc89-4caa-9cf9-828c71ad8476 -->

1. **Fetches overlap by starting before awaiting**: three child tasks start in one group, one collection gathers — $6$ modelled units sequential against $\max(2, 3, 1) = 3$ concurrent, with the actor admitting calls one at a time through $8$ modelled hop steps for two serial calls.
2. **The dictionary is the seam**: results keyed by name, emission in ranked order, so a task group's completion order — salad, menu, beans in the trace — never reaches the report. The stub is the other seam: three payloads and a `nil` for anything else, no network type anywhere.
3. **Reports land atomically**: the ranked lines join into one $55$-character string, a same-folder temp file receives it whole, and one replace step swaps it in — old report or new report, never half of either.

## Common pitfalls and traps
<!-- bite: b6562357-eeb8-4294-a760-ac19de372e3e -->

1. **Sequential awaits dressed as concurrency.** Awaiting each fetch before starting the next pays $6$ modelled units and gains nothing — [[languages/08-swift/10-concurrency-and-actors|lesson 10]]'s first trap, here with numbers: start all three children, then await the gather.
2. **Trusting task-group arrival order.** Results arrive as children finish — salad, menu, beans in the trace — so iterating the group straight into report lines makes the report's order a scheduling accident. Collect by name, emit in ranked order.
3. **Reaching for a network client inside the capstone.** The stub is the point: a reused session would sit behind the fetcher shape in a real programme, but this capstone stays at the spine's depth, so no session is constructed, no request run, and no socket behaviour claimed — the stub's three payloads are the whole surface, modelled.
4. **Temp file in the wrong folder.** A system temporary path may sit on another volume, where the "replace" becomes copy-then-delete and the atomic moment dissolves. The temp path here is the destination's own path extended — beside it, by construction.

## Check your understanding
<!-- bite: ddd2ece2-e1c8-46df-bcbc-210ceb0fdd2b -->

Try each one before you open the answer.

1. <!-- q: exact id="e29f5676" answer="3" -->
   Three fetches cost $2$, $3$ and $1$ modelled units and are started together, then gathered. The concurrent modelled cost is `___` units? Type the number.

   <details><summary>Answer</summary>

   $3$ — $\max(2, 3, 1) = 3$, against $2 + 3 + 1 = 6$ sequential, counting one addition at a time: $2 + 3 = 5$, then $5 + 1 = 6$.

   </details>

2. <!-- q: mcq id="5f9f97dd" -->
   The salad fetch finishes first in the trace. Which payload does the report emit first among the three stubbed names?

   - [ ] The salad payload, because it finished first
   - [x] The menu payload, because results are collected by name and emitted in ranked order
   - [ ] Whichever fetch the scheduler completes next

   <details><summary>Answer</summary>

   The menu payload. Completion order was salad, menu, beans; the dictionary holds each payload under its name, and ranked order — menu $4652$, beans $612$, salad $0$ — decides emission.

   </details>

3. <!-- q: gap id="5a1500ba" answers="3" -->
   The stub answers menu, beans and salad once each, and `nil` for any other name. After those three named fetches, the modelled stub calls read `___`.

   <details><summary>Answer</summary>

   $3$ — one counted call per named fetch, the modelled surface of the stub seam, with the unknown name refused as `nil` rather than answered.

   </details>

4. <!-- q: open id="c3ef5fc3" -->
   A crash strikes while the temp file is being written. State exactly what stands at the destination afterwards, and why.

   <details><summary>Answer</summary>

   Model answer: yesterday's report stands whole at the destination. The temp file beside it may be half-written, but nothing has been replaced; the destination is touched only by the single replace step, which has not run. Writing directly to the destination would have truncated it first, leaving it empty.

   </details>

5. <!-- q: mcq id="0b2a185f" -->
   Why must the temp file live in the same folder as the destination?

   - [ ] So the filename stays short
   - [x] A replace within one filesystem is a single step; across filesystems it degrades to copy-then-delete, two steps with a torn moment between them
   - [ ] Because the destination folder holds the only writable permissions

   <details><summary>Answer</summary>

   Same-folder is what makes the swap one step. The model's step order — write temp, then replace — only guarantees old-or-new when the swap itself is one step, which a cross-volume copy is not.

   </details>

6. <!-- q: exact id="a18de8c8" answer="55" -->
   The report's five lines hold $50$ characters of text between them, one newline per line. The finished report's length is `___`? Type the number.

   <details><summary>Answer</summary>

   $55$ — $50 + 5 = 55$, five newlines added one per line.

   </details>

## Check your understanding: worked problems
<!-- bite: 38705b23-1acb-41bb-bf90-30a02577965f -->

1. <!-- q: exact id="e67c9dde" answer="10" -->
   Four fetches cost $2$, $3$, $1$ and $4$ modelled units and are awaited one at a time, each started only after the previous finished. The sequential modelled cost is `___` units? Type the number.

   <details><summary>Answer</summary>

   $10$ — $2 + 3 = 5$, $5 + 1 = 6$, $6 + 4 = 10$. Started together and gathered, the same four would cost $\max(2, 3, 1, 4) = 4$.

   </details>

2. <!-- q: gap id="5de65354" answers="salad" -->
   Fetches are requested in the order menu, beans, salad with modelled durations $2$, $3$, $1$. The trace completes them salad, menu, beans — and the ranked emission order of the three names is menu, beans, then the `___` payload.

   <details><summary>Answer</summary>

   The salad payload. Result emission is ranked order — menu at $4652$ bytes, beans at $612$, salad at $0$ — regardless of the completion trace salad, menu, beans.

   </details>

3. <!-- q: exact id="be1fc2d7" answer="96" -->
   Path `/orders` has one hit serving $48$ bytes. One extra hit of $48$ bytes arrives. Its modelled byte total becomes `___`? Type the number.

   <details><summary>Answer</summary>

   $96$ — $48 + 48 = 96$: the existing hit plus the new one, added once each.

   </details>

4. <!-- q: open id="ad3c7aec" -->
   `/beans` gains a second hit of $612$ bytes, so its line becomes `/beans 1224` ($11$ characters in place of $10$). Predict the finished report's new length and whether the ranking's second place changes.

   <details><summary>Answer</summary>

   Model answer: line text rises by $1$ character to $51$, so the report becomes $51 + 5 = 56$ characters. `/beans` at $1224$ bytes still trails `/menu` at $4652$, so second place is unchanged — the length moved, the order did not.

   </details>

## Practice — independent task
<!-- bite: d92f0838-451e-49b5-9024-f518a99a91c4 -->

1. Add the stray-temp cleanup: at the start of the atomic write, remove a leftover `.tmp` beside the destination if one stands, then predict — crash-by-crash as in Worked example 3 — why the destination's old-or-new guarantee survives your addition.
2. Predict, from [[languages/08-swift/10-concurrency-and-actors|lesson 10]]'s rules, what the gather surfaces if the beans child is cancelled before it answers: which modelled units the programme has paid, and why the dictionary simply never gains a `beans` key rather than gaining a wrong one.

**Done when** the fetcher and the report stand as your fragments, the three fetches start together behind the actor shape with the stub answering $3$ payloads and `nil` for unknowns, the report measures $55$ characters, and the atomic write's three crash moments each name exactly what stands at the destination.

## Gathering, stated plainly
<!-- bite: 7f978d93-99e1-40fe-8ec6-5f619cdb0254 -->

The gathering, continued and still stated plainly: the actor hop shape from [[languages/08-swift/10-concurrency-and-actors|lesson 10]], the task-group fan-out from [[languages/08-swift/10-concurrency-and-actors|lesson 10]]'s modelled traces re-spent at three names, the collect-by-name dictionary from the concurrency ordering honesty, the ranked lines from capstone 1, and the temp-and-replace write as a new Foundation fragment at lesson depth — labelled, not smuggled in as spine repertoire. As in capstone 1 there is no project tree here: these are fragments composing named snippets, and the folder they become is the one your own filling-in creates on your machine.

## Tradeoffs, limits and extensions
<!-- bite: 33402649-9397-45db-8dba-985080b63a82 -->

Bounded here means a fixed three: the bound is the named set, and a production version facing a thousand summaries would bound concurrency itself — admitting a fixed number of fetches at once — rather than starting a thousand child tasks. That extension is named, not modelled, because the modelled units ($6$ sequential against $\max(2, 3, 1) = 3$) only price the fixed set. The atomic write guarantees, in the model, that no crash in the process leaves a torn destination; power-loss durability would further need directory-level flushing, a filesystem rule stated as reference and not claimed here. The actor seam costs one hop per call and buys serialised cache access without locks the caller writes — the isolation exchange, carried into production shape — and the stub costs realism deliberately: it is the labelled stand-in a real fetcher would replace behind the same shape.

## Before moving on
<!-- bite: 02d188ad-8b85-4391-83b4-9583af625312 -->

Logwatch fetches and reports: three summaries gathered by name in ranked order, a $55$-character report landed atomically. What remains unproven is the programme itself — nothing has pinned the parser against its fixture in test-shaped fragments, and the report's building cost has been used but never priced in this capstone's own counts.

**Next:** [[languages/08-swift/15-capstone-3-logwatch-swift-testing-and-pricing|15 — Capstone 3: Testing and Pricing]]. The test-target spec and the pricing pass close the capstone: XCTest fragments over the parse totals and the status switch, and the report's modelled creation counts set against the joined shape's — the two proofs the spine's lessons each half-made, made here in one place.

## Related
<!-- bite: d576b684-00bf-48f5-80df-dedccbe10082 -->
- [[languages/08-swift/10-concurrency-and-actors|concurrency and actors]] — the hop trace and the group gather
- [[languages/08-swift/13-capstone-1-logwatch-swift-parse-and-aggregate|capstone 1: parse and aggregate]] — the ranking this report emits
- [[languages/08-swift/11-testing-and-tooling|testing and tooling]] — the test-target shape capstone 3 spends
- [[languages/08-swift/12-interop-and-performance|interop and performance]] — the profiling discipline behind the pricing

## About this lesson
<!-- bite: c2fd2b23-006a-4270-bebf-8310e1f49fa9 -->

- **Not run yet:** no Swift compiler exists on the authoring machine (one bounded recheck: `which swift swiftc` found nothing; `/usr/bin/swift*`, `/opt/swift*/usr/bin/swiftc` and `~/.swiftly/bin/swift` do not exist; nothing was installed or downloaded), so every programme above is what it should do when compiled, modelled in `scripts/diagrams/swift_course.py` (fetch units sequential $2 + 3 + 1 = 6$ against concurrent $\max(2, 3, 1) = 3$; stub calls $3$ for the named fetches with an unknown name answering `nil`; modelled completion order salad, menu, beans against ranked emission menu, beans, salad; actor hop trace $8$ steps for two serial calls; report line lengths $10$, $10$, $12$, $10$, $8$ summing $50$ with $5$ newlines for $55$ characters; atomic step order write temp beside destination, then one replace) — asserted there before drawing, not observed Swift behaviour, and the picture is labelled modelled, not measured. The actor, task-group, joined-report and Foundation replace spellings are written-not-run compositions of spine shapes from [[languages/08-swift/07-closures-and-collections|lesson 07]] and [[languages/08-swift/10-concurrency-and-actors|lesson 10]] plus capstone 1, labelled as such on the page: no child task was started by a runtime, no payload returned by a fetcher, and no file replaced. Actor scheduling beyond the modelled trace and task-group arrival order are stated rules at the originals' depth — modelled here, observed nowhere — and no network type is run or claimed: the local stub is the whole fetch surface. A LIVE-style queue entry for this subject puts the hop trace, the collect-by-name order and the atomic moments first among this lesson's risks on the first real compile-and-run.
- **Level:** Advanced. Capstone 2 of 3 in [[languages/08-swift/index|Swift]]: bounded concurrent fetch and atomic reporting gathered from the named-snippet thread. `[reference]` — from the pre-conversion notes (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Swift subject's pre-conversion lessons 07, 10 and 12 and capstone 1 of this subject (reference, Aug 2026).
