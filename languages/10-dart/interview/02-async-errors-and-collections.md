---
id: 486dd6d5-ecfe-4efd-8136-802dbabbeb6c
kind: interview-bank
---

# Dart Interview Questions: Async, Errors and Collections

This round tests the two things Dart makes easy to get subtly wrong: what a schedule actually does while you wait, and what a lazy pipeline actually does while you think it ran. Every trace below is labelled modelled — the units are invented counts for a stated shape, the isolate boundary is a counted copy, and no Dart toolchain exists on the authoring machine to have observed any of it. Each question links back to the note in [[languages/10-dart/index|the Dart course]] that teaches it.

## Futures, modelled units

### Sequential versus parallel awaits
<!-- q: interview id="65b10041" level="intermediate" hot="2" -->

Two fetches model $3$ and $2$ units. Sequential awaits total what — and `Future.wait` total what? And what are those numbers not?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Sequential: $3 + 2 = 5$ modelled units — each await waits for its own fetch before the next starts.
- Waited: $\max(3, 2) = 3$ modelled units — all start together, and the wait ends at the slowest finish.
- The difference is $5 - 3 = 2$ modelled units, a shape difference: sum against maximum.
- The units are invented trace counts, not durations — no millisecond is claimed, and a real machine's timings are a measurement this answer does not make.

Fragment (written-not-run; the unit traces are the labelled model):

```dart
final user = await fetchUser();                 // modelled 3 units
final posts = await fetchPosts();               // modelled 2 units, after
final both = await Future.wait([fetchUser(), fetchPosts()]);
```

**Follow-up:** The capstone fetches three stubs at $3$, $2$ and $4$ units. Same question?

**Detail worth adding:** Same rule, fresh arithmetic: sequential $3 + 2 + 4 = 9$, waited $\max(3, 2, 4) = 4$, a $5$-unit modelled difference, results identical either way ([[languages/10-dart/08-capstone-2-logwatch-dart-fetch-and-report|capstone 2]]). Naming the units as invented is the honesty the whole round stands on: the shape is the claim, the schedule trace is the evidence, and neither is a timing ([[languages/10-dart/04-async-and-isolates|note 04]]).

**Revise:** [[languages/10-dart/04-async-and-isolates|Async and Isolates]].

</details>

### Fail-fast Future.wait
<!-- q: interview id="7d579bd8" level="intermediate" hot="1" -->

`Future.wait` surfaces its first error while a sibling future is still running. What is true of that sibling?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- It keeps running, unobserved: the awaiting code sees the first error at once, and nothing in that seeing cancels the sibling.
- The modelled state has $2$ parts at that moment — the error seen, and the other operation exactly as [[languages/10-dart/04-async-and-isolates|lesson 04]] put it: still running, unobserved.
- Any later result or error from the sibling arrives with no watcher, unless the code arranged one separately.
- Fail-fast is about the await's patience, not about cancellation: the two are different mechanisms and conflating them is the trap.

Fragment (written-not-run; the unobserved sibling is the stated rule):

```dart
try {
  await Future.wait([fetchA(), fetchB()]);   // first error surfaces here
} on HttpException catch (e) {
  // fetchB may still be running, unobserved
}
```

**Follow-up:** How do you collect the sibling's outcome if you actually need it?

**Detail worth adding:** By awaiting it separately — its own `try`, its own `on` clause — rather than inside the one waited call. The design point generalises: a wait that must report every outcome is a different shape from a wait that must proceed at the first failure, and choosing between them is choosing which errors get watched ([[languages/10-dart/04-async-and-isolates|note 04]]).

**Revise:** [[languages/10-dart/04-async-and-isolates|Async and Isolates]].

</details>

## Streams, counted

### Single-subscription streams
<!-- q: interview id="c92cace7" level="intermediate" hot="2" -->

You listen to a single-subscription stream twice. Walk through what the model says happens, step by step.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- First listen succeeds: the listener count goes to $1$, and the stream begins producing for that one listener.
- Second listen raises: modelled as a raise carrying the message "already listened to", because a single-subscription stream has exactly one listener slot.
- The modelled listener count after the refused attempt stands at $2$ attempts — the raise is the refusal made visible, not a silent ignore.
- A broadcast stream is the different shape: $2$ listens both succeed, each listener receiving the stream's events from its own subscription point.

Fragment (written-not-run; the raise is the modelled stated rule):

```dart
final events = countTo(3);   // single-subscription by default
events.listen(print);        // listener 1
events.listen(print);        // raises — already listened to
```

**Follow-up:** Your widget rebuilds and re-listens on the same stream object. What breaks, and what is the shape that doesn't?

**Detail worth adding:** The second listen raises, in the UI, at rebuild time — far from where the stream was created. The non-breaking shapes are a broadcast stream for genuinely shared events, or owning the subscription once and feeding listeners from it, with the cancel-before-relisten discipline [[languages/10-dart/04-async-and-isolates|lesson 04]] states ([[languages/10-dart/04-async-and-isolates|note 04]]).

**Revise:** [[languages/10-dart/04-async-and-isolates|Async and Isolates]].

</details>

### Broadcast streams and cancelling
<!-- q: interview id="79b091c9" level="intermediate" hot="1" -->

How does a broadcast stream differ in listening — and what does cancelling a subscription in `dispose` actually do in the model?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Broadcast allows many listeners: modelled listens at count $1$ then $2$ both succeed, where the single-subscription shape raised at the second.
- Each broadcast listener receives the emissions produced while it is subscribed — modelled here as the counted sequence $[1, 2, 3]$ from `countTo(3)` delivered to the receiving side.
- Cancelling is one deliberate act: the modelled dispose runs exactly $1$ cancel call, after which that subscription receives nothing further.
- An uncancelled subscription keeps its listener — and its work — alive past the widget that owned it, which is the leak the cancel exists to prevent.

Fragment (written-not-run; the cancel count $1$ is the model):

```dart
final sub = stream.listen(handler);
void dispose() => sub.cancel();   // modelled as exactly 1 cancel call
```

**Follow-up:** Why cancel in `dispose` rather than letting the widget's death clean up?

**Detail worth adding:** Because death of the owner is not the same event as end of the subscription: the stream does not know its listener's owner is gone, so the work — and whatever it captures — lives on until the stream itself ends or is cancelled. The modelled $1$ cancel is cheap precisely because it is explicit ([[languages/10-dart/04-async-and-isolates|note 04]]).

**Revise:** [[languages/10-dart/04-async-and-isolates|Async and Isolates]].

</details>

### Counted emissions
<!-- q: interview id="b885ef28" level="beginner" hot="1" -->

What does `countTo(4)` emit, and how is that different from a `Future` completing?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- It emits $4$ values, one per step: the modelled sequence $[1, 2, 3, 4]$, counted, with `countTo(0)` modelled as the empty sequence.
- A stream is a sequence over time — many values, each delivered as produced — where a `Future` completes once with one value.
- The counting discipline is the lesson's: yields are counted like list elements, so expectations about a stream are stated as emission lists, as the test shapes in [[languages/10-dart/05-testing-and-errors|note 05]] do.
- Cancelling mid-sequence stops delivery at the cancel point; the model counts emissions delivered, not emissions the generator could still make.

Fragment (written-not-run; the emission list is the modelled trace):

```dart
Stream<int> countTo(int n) async* {
  for (var i = 1; i <= n; i++) {
    yield i;
  }
}
// countTo(4) modelled emissions: [1, 2, 3, 4]
```

**Follow-up:** A listener cancels after $2$ of `countTo(4)`'s emissions. What did it receive?

**Detail worth adding:** The first $2$ — $[1, 2]$ — because delivery is per-emission and the cancel lands between steps in the model. That is the stream contract in one line: a `Future`'s single completion cannot be half-received, and a stream's sequence can, which is why subscription lifetime is a design decision and not a detail ([[languages/10-dart/04-async-and-isolates|note 04]]).

**Revise:** [[languages/10-dart/04-async-and-isolates|Async and Isolates]].

</details>

## Isolates and the copy boundary

### The isolate message boundary
<!-- q: interview id="beb50397" level="advanced" hot="2" -->

A list $[2500, 1400, 900]$ is summed in a worker isolate. Trace the boundary: what crosses, in which direction, and what the sender sees afterwards.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The request crosses as a copy: the worker holds its own list, and mutating it — appending a $999$ in the model — leaves the sender's $[2500, 1400, 900]$ untouched.
- The reply crosses as a copy: the total, modelled step by step as $2500 + 1400 = 3900$, then $3900 + 900 = 4800$.
- Exactly $2$ messages pass — the copied data out, the copied result back — with $0$ shared references between the sides at any point.
- There is no shared memory to race on: one thread per isolate is the reason no locks are needed inside the model.

Fragment (written-not-run; the copy counts and sum $4800$ are the model's):

```dart
// worker side, modelled: receives a copy, returns a copied total
int sumInWorker(List<int> xs) {
  var total = 0;
  for (final n in xs) { total = total + n; }
  return total;   // 4800 for [2500, 1400, 900]
}
```

**Follow-up:** The sender mutates its original list while the worker is summing. What does the worker sum?

**Detail worth adding:** Its copy, unchanged — the mutation is on the sender's side of a boundary with $0$ shared references, so it cannot reach the worker's list. That invisibility is the safety property and the surprise in one: code written as if the lists were shared is modelling the wrong mechanism, and on a real machine the copy is the only channel ([[languages/10-dart/04-async-and-isolates|note 04]]; the capstone traces the same boundary over $[1000, 500, 100, 50, 1000, 0, 0]$ to $2650$ at [[languages/10-dart/08-capstone-2-logwatch-dart-fetch-and-report|capstone 2]]).

**Revise:** [[languages/10-dart/04-async-and-isolates|Async and Isolates]].

</details>

### Isolate spawn costs
<!-- q: interview id="8ce4b06a" level="advanced" hot="1" -->

What does starting an isolate cost, and how do you answer that honestly in an interview without a measurement?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The honest shape: spawning an isolate has a real cost — a new execution context, a new event loop, copied messages — and the copy of large payloads is charged per message.
- In this course that cost is a labelled reference shape: "reference only, no timing claimed" is the modelled label, and no duration, modelled or measured, is asserted anywhere.
- The decision rule therefore runs on kind of work, not on a number: [[languages/10-dart/04-async-and-isolates|lesson 04]] lists $4$ shapes that belong in an isolate — large JSON parsing, image processing, cryptography, CPU-bound work over one frame.
- The unmeasured answer names the measurement that would settle it: spawn and copy timings on the target device, over payloads of the sizes the app actually sends.

Fragment (written-not-run; the work list is the stated rule, the timing is unclaimed):

```dart
// CPU-bound work goes here; spawn/copy costs are labelled reference shapes.
final total = await Isolate.run(() => heavySum(byteCounts));
```

**Follow-up:** A colleague says isolates are fast because the sum came back quickly on their phone. What is wrong with that evidence?

**Detail worth adding:** One quick return on one device prices nothing: payload size, device, and whether the work even exceeded a frame all sit inside that anecdote unmeasured. The course's discipline — shape claimed, timing labelled reference, measurement named as the settler — is the professional form of the same answer ([[languages/10-dart/04-async-and-isolates|note 04]]).

**Revise:** [[languages/10-dart/04-async-and-isolates|Async and Isolates]].

</details>

## Errors, routed

### Error versus Exception
<!-- q: interview id="e5ed0ebc" level="intermediate" hot="1" -->

Dart distinguishes `Error` from `Exception`. How does the routing actually work — and is the distinction a type rule or a convention?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- By convention, not by compiler rule: `Error` names programme faults — `StateError`, `ArgumentError`, `RangeError` are the lesson's $3$ examples.
- `Exception` names expected, recoverable failures: `FormatException` and `IOException` are the $2$ examples — bad data, missing files, refused connections.
- The modelled routing sends each thrown kind to its handler: a format throw to its `on` clause, an http throw to its own, anything else to the general catch.
- Because it is convention, the routing discipline is the programmer's: expected failures at boundaries get `Exception` shapes or sealed results, and faults are not caught-and-continued as if they were data.

Fragment (written-not-run; the routing paths are the model):

```dart
try {
  parse(payload);
} on FormatException {
  // expected failure: bad data at the boundary
} catch (e) {
  // anything else
}
```

**Follow-up:** A `RangeError` from your own indexing bug appears inside the format handler's `try`. What catches it?

**Detail worth adding:** The general catch — wrongly, if the code then treats it as bad input and carries on. That misrouting is exactly why the convention exists: catching a fault as though it were expected failure turns a bug into continuing corruption. [[languages/10-dart/05-testing-and-errors|Lesson 05]]'s sealed `Result` is the same discipline made structural for expected failures ([[languages/10-dart/05-testing-and-errors|note 05]]).

**Revise:** [[languages/10-dart/05-testing-and-errors|Testing and Error Handling]].

</details>

### Try, on, catch, finally — and rethrow
<!-- q: interview id="59e9a1a0" level="intermediate" hot="1" -->

Trace a `FormatException`, an `HttpException`, and an unknown throw through `try`/`on`/`catch`/`finally`. When does `finally` run, and what does `rethrow` preserve that `throw e` does not?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Routing is per-kind: the format throw lands in `on FormatException`, the http throw in `on HttpException`, anything else in the general catch — $3$ modelled paths, each taken once.
- `finally` runs exactly once per attempt on every path — success, caught failure, or general catch — which is why cleanup lives there and not in each handler.
- `rethrow` preserves the original stack trace; `throw e` starts a new trace at the rethrow site, discarding where the failure actually happened.
- An unawaited future's error, by contrast, is observed $0$ times until something handles it — the modelled count behind [[languages/10-dart/04-async-and-isolates|lesson 04]]'s unawaited-futures lint.

Fragment (written-not-run; the path counts are the model):

```dart
try {
  await fetch();
} on FormatException {
  // specific handling
} catch (e) {
  rethrow;   // original stack preserved
} finally {
  cleanup(); // exactly once per attempt
}
```

**Follow-up:** A handler logs the error and then does `throw e` "to be safe". What did the log just lose?

**Detail worth adding:** The provenance an on-call engineer needs: the trace now begins at the handler, and the frames that explain why the failure happened are gone. `rethrow` after logging keeps both the log line and the original evidence — the small word carrying the whole debugging story ([[languages/10-dart/05-testing-and-errors|note 05]]; [[languages/10-dart/04-async-and-isolates|note 04]]).

**Revise:** [[languages/10-dart/05-testing-and-errors|Testing and Error Handling]].

</details>

## Collections, lazily

### Lazy pipelines, fold and groupBy
<!-- q: interview id="5b480eac" level="intermediate" hot="1" -->

`users.map(...).where(...)` runs nothing until when — and how do `fold` and `groupBy` turn the same fixture into numbers?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Building the pipeline runs $0$ closures: `map` and `where` return lazy `Iterable`s, and forgetting `.toList()` is the classic Dart bug — an apparently empty walk, not a wrong total.
- Materialising runs each closure once per element — modelled $3$ calls over the $3$-user fixture — and a second iteration re-runs them, because no list was kept: $6$ calls in all.
- `fold` earns a single total in one walk; over the lesson's ages $36$, $17$, $24$ the modelled trace is $36 + 17 = 53$, then $53 + 24 = 77$.
- `groupBy` from `package:collection` groups in one pass: modelled over the fixture, Lagos holds $2$ names and Abuja $1$ — $2$ groups from $3$ users.

Fragment (written-not-run; the call counts are the labelled model):

```dart
final names = users.map((u) => u.name).where((n) => n.length > 2).toList();
final totalAge = users.fold<int>(0, (sum, u) => sum + u.age);  // 77 modelled
```

**Follow-up:** The pipeline is iterated twice for two different reports. What would you change, and what does it cost?

**Detail worth adding:** Materialise once with `.toList()` and iterate the list: the closures run $3$ times instead of $6$, paid for with one list's memory. That trade — memory for re-evaluation — is [[languages/10-dart/03-classes-and-collections|lesson 03]]'s whole laziness point, and the $6$-call second iteration is how you catch the unmaterialised version in review ([[languages/10-dart/03-classes-and-collections|note 03]]). List, Map and Set runtime costs beyond these modelled counts stay labelled reference shapes.

**Revise:** [[languages/10-dart/03-classes-and-collections|Classes and Collections]].

</details>
