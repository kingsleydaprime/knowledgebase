---
id: 9f4368c9-65e9-4edd-ae43-2823c5368367
---

# Async and Isolates

**Async code waits for slow things without freezing the app, and an isolate runs heavy work truly in parallel in its own memory.**

## Before you start
<!-- bite: 76d00531-37d1-4898-8e11-254c009faa38 -->

You should already be able to trace the `User` class and the users collection from [[languages/10-dart/03-classes-and-collections|03 — Classes and Collections]], and predict what a lazy pipeline builds when it is materialised.

After this lesson you will be able to:

1. Predict sequential and `Future.wait` await order, and count their modelled units.
2. Trace an error thrown through an `await` chain to its `on`, `catch` and `finally` arms.
3. Count the emissions of a `countTo` stream, and say when a subscription must be cancelled.
4. State the no-shared-memory rule for isolates, and count the messages a request and its reply take.

Every unit count and emission count below is modelled in Python beside the rule it illustrates; the Dart snippets are written-not-run (see "About this lesson").

## What async and isolates are
<!-- bite: e79d2b8c-d460-4d98-8ec3-7cdfbe8b5191 -->

Classes and collections quietly assumed one thread doing one thing at a time. But what happens while a programme waits for a network reply that might take far longer than the next line of work? A `Future` is a promised result that arrives later, a stream is a sequence of results arriving over time, and an isolate is a separate unit of execution with its own memory for work that must not block the waiting. Waiting, sequences of values, and heavy computation are three different shapes, and Dart gives each its own spelling.

## Think of it like this
<!-- bite: 2a940ad0-ed71-4a99-bff3-8f1e92c50d7f -->

Think of one cook in a kitchen. While the kettle boils, the cook chops vegetables instead of standing still — that is waiting without freezing. Kneading dough for an hour is different: the counter is blocked the whole time. For that, a helper at a second counter gets a photocopy of the recipe card, works alone, and sends the result back on paper.

**Where the analogy stops working.** A real helper shares the same kitchen tools, but a Dart isolate shares no memory at all: the recipe crossing over is a copy of the data, made by the message, not the original card. The unit counts in the traces below are modelled steps, not real cooking times.

## Where we stopped
<!-- bite: 5fd7afb1-e885-473b-bde5-eaceff4e76ed -->

The thread so far is by name: the syntax and greet snippets from [[languages/10-dart/01-installing-and-setting-up-dart|lesson 01]], the maybe snippet from [[languages/10-dart/02-types-and-null-safety|lesson 02]], and the `User` and users collection snippets from [[languages/10-dart/03-classes-and-collections|lesson 03]]. This lesson adds standalone snippets of its own — the `fetchUser` fragment, the `countTo` stream and the `expensiveComputation` isolate snippet. The originals are standalone snippets rather than files built up lesson by lesson, so no cumulative project folder is claimed and no project tree is shown; a whole programme says so and carries a `main`, and a fragment leaning on types defined elsewhere is labelled. Nothing here was run on the authoring machine: outputs are what each snippet should print or return, modelled in `scripts/diagrams/dart_course.py`.

## Terms used in this lesson
<!-- bite: d0be01b0-3eb7-42b7-b0fe-86df95e4b4f2 -->

1. **Future**: A promised result that is not there yet. `Future<User>` promises a `User` when a slow operation finishes; until then, code that awaits it waits without freezing the app.
2. **`async` and `await`**: An `async` function can pause at `await` and hand the thread back to the event loop. `await` on a `Future` yields until that `Future` completes, then continues with its value.
3. **Microtask queue**: The queue drained first and completely whenever the event loop gets a turn. Completed-future work and awaited continuations live there.
4. **Event queue**: The queue holding the next outside happenings — I/O replies, timers and taps. The loop takes one event after the microtasks are drained.

## Terms used in this lesson: sequences and parallel memory
<!-- bite: e315ade0-eb4e-4650-ba3d-be1a06dce32e -->

5. **Stream**: A sequence of values arriving over time, each one handed to a listener as it is produced. `countTo(3)` below is a stream that yields $1$, then $2$, then $3$.
6. **Single-subscription stream**: The default kind, which can be listened to once. Listening a second time throws.
7. **Broadcast stream**: The kind made with `.asBroadcastStream()` or `StreamController.broadcast()`, which many listeners can share.
8. **Isolate**: A unit of execution with its own memory and its own event loop. Two isolates share nothing; they communicate only by passing messages, which are copied.

## The model
<!-- bite: 5dfad07d-8e60-438e-9f6b-fea9cba2855f -->

**Dart is single-threaded per isolate.** One thread, one event loop, no shared-memory concurrency, and therefore **no locks, no data races, no `synchronized`.**

Two queues feed that loop, stated here in words: a microtask queue, drained first and completely, and an event queue holding I/O, timers and taps. The modelled trace in the diagram script starts both queues full and drains the two microtasks before either event.

**Consequence:** async code is concurrent but not parallel. `await` yields to the loop; it never runs two Dart functions at the same instant.

**And the important consequence for Flutter: a long synchronous computation blocks the UI**, because rendering happens on the same loop. Dropped frames come from exactly this.

## Futures and async/await
<!-- bite: 90a4d5af-20eb-4854-9e11-bedcac6c9f40 -->

A fragment leaning on an `http` package, a `$base` spelling, `jsonDecode` and a `User.fromJson` defined elsewhere:

```dart
Future<User> fetchUser(String id) async {
  final response = await http.get(Uri.parse('$base/users/$id'));
  if (response.statusCode != 200) throw HttpException('${response.statusCode}');
  return User.fromJson(jsonDecode(response.body));
}

try {
  final user = await fetchUser('1');
} on HttpException catch (e) {
  handle(e);
} finally {
  cleanup();
}
```

## Futures and async/await: `on`, `catch` and `finally`
<!-- bite: 98f05fb6-b566-4ce1-9571-360bd2bc7bab -->

**`on` catches a specific type; `catch` catches everything.** `catch (e, stackTrace)` gives you both.

An error thrown inside an awaited call travels back through the `await`: the modelled trace in Worked example 1 throws an `HttpException` from the fetch, catches it once on its `on` clause at the caller, and runs the `finally` cleanup exactly once for that attempt. The `finally` arm runs whether the call returned or threw, which is why cleanup lives there.

## Parallel awaits
<!-- bite: fa2946a5-e617-40ff-a2fc-28e8828c0b98 -->

```dart
// Sequential — 2 round trips in series
final user = await fetchUser(id);
final posts = await fetchPosts(id);

// Concurrent
final results = await Future.wait([fetchUser(id), fetchPosts(id)]);
```

**`Future.wait` fails fast** — if one throws, it throws, and the others keep running unobserved. Pass `eagerError: false` or handle each individually if that matters.

## Step 1: predict the sequential fetch programme
<!-- bite: 8a07dc56-6ec4-40f3-b0bb-d6b138a063fb -->

Write the sequential shape as a whole programme, with stand-in fetches defined here so it stands alone. Predict both printed lines before running it:

```dart
Future<String> fetchUser(String id) async => 'User($id)';
Future<String> fetchPosts(String id) async => 'Posts($id)';

Future<void> main() async {
  final user = await fetchUser('1');
  final posts = await fetchPosts('1');
  print(user);
  print(posts);
}
```

## Step 1, continued: the `Future.wait` variant and its units
<!-- bite: fb4d54da-d7da-4f59-abee-0106c1e3c346 -->

The parallel shape changes only the waiting, not the values:

```dart
final results = await Future.wait([fetchUser('1'), fetchPosts('1')]);
print(results[0]);
print(results[1]);
```

**Done when** the sequential programme should print `User(1)`, then `Posts(1)`, and the `Future.wait` variant should print the same two lines in the same order — while the modelled unit trace, with the user fetch costing $3$ units and the posts fetch $2$, counts $3 + 2 = 5$ units sequentially and $\max(3, 2) = 3$ units under `Future.wait`. Those units are invented counts for the trace, not durations.

## Streams
<!-- bite: 2cbb5bd9-2e83-4f4c-b946-0522e8e8fc78 -->

A fragment: `countTo` is defined here, and the `await for` line belongs in an async caller defined elsewhere, as Step 2 supplies:

```dart
Stream<int> countTo(int n) async* {       // async* = a generator
  for (var i = 1; i <= n; i++) {
    await Future.delayed(const Duration(seconds: 1));
    yield i;
  }
}

await for (final n in countTo(3)) print(n);
```

## Streams: two kinds, and cancelling
<!-- bite: 44ac56e6-2020-4ba7-8fab-1b2d6adafb18 -->

**Two kinds, and the distinction causes real bugs:**

- **Single-subscription** (the default) — **can be listened to once.** Listening twice throws
- **Broadcast** (`.asBroadcastStream()`, `StreamController.broadcast()`) — many listeners

**Always cancel subscriptions.** In Flutter, cancel in `dispose()` — an uncancelled stream subscription is the most common Flutter memory leak:

```dart
StreamSubscription? _sub;
@override void dispose() { _sub?.cancel(); super.dispose(); }
```

**`StreamController`** when you need to push events manually. `rxdart` adds operators (`debounce`, `combineLatest`) if you want them.

## Step 2: predict the `countTo` emissions
<!-- bite: a09a0e32-8cef-4075-9245-64a98c7402e5 -->

Write the stream as a whole programme. The stand-in removes the one-second delay from the fragment above, so the emission count is modelled without any timing claim. Predict all three printed lines:

```dart
Stream<int> countTo(int n) async* {
  for (var i = 1; i <= n; i++) {
    yield i;
  }
}

Future<void> main() async {
  await for (final n in countTo(3)) print(n);
}
```

## Step 2, continued: count the yields
<!-- bite: 57b03f16-b0d1-494a-a05f-c2e25c0a39c4 -->

1. **First yield.** `i` is $1$, so $1$ is produced and printed — $1$ emission.
2. **Second yield.** `i` is $2$, so $2$ is produced and printed — $2$ emissions.
3. **Third yield.** `i` is $3$, so $3$ is produced and printed — $3$ emissions, and the loop ends.

**Done when** the programme should print $1$, $2$, $3$ — three emissions from `countTo(3)`, the delay removed and no duration claimed for the original fragment's spelling.

## Isolates — the real parallelism
<!-- bite: b9bd0152-a7d8-464f-b308-9e23ee06f295 -->

**An isolate has its own memory and its own event loop.** Nothing is shared; they communicate by **passing messages**, which are copied. A fragment leaning on an `expensiveComputation` and its `data` defined in Step 3:

```dart
final result = await Isolate.run(() => expensiveComputation(data));   // Dart 2.19+
```

**`Isolate.run` is the modern, simple form** — it spawns, runs, returns and cleans up. The older `Isolate.spawn` with `SendPort`/`ReceivePort` is still there for long-lived workers.

**In Flutter, `compute()` is the same idea** with a friendlier name.

## Isolates: when one is needed, and what it costs
<!-- bite: deb13fd9-d5bd-4046-831c-354dade05b97 -->

**When you need one:**

- Parsing a large JSON payload
- Image processing
- Cryptography
- Anything CPU-bound taking more than a frame's budget (~16ms)

**The cost:** messages are **copied**, so passing a large object has real overhead. For a big list, the copy can outweigh the computation. **Measure** — sometimes the answer is to send the raw bytes and parse in the isolate rather than sending the parsed result back.

**And note there's no shared mutable state at all**, which eliminates data races by construction — the same choice Erlang made, and it's why Dart has no concurrency primitives to learn. Spawn and copy costs beyond the modelled message counts are **[reference]** shapes: no timing is claimed here.

## Step 3: predict the isolate sum programme
<!-- bite: 05287aa2-deb4-48a9-91a2-bfc0f4bf55f3 -->

Write the isolate shape as a whole programme, reusing the prices list from [[languages/10-dart/03-classes-and-collections|lesson 03]]. Predict both printed lines before running it:

```dart
import 'dart:isolate';

int expensiveComputation(List<int> data) {
  var total = 0;
  for (final n in data) {
    total += n;
  }
  return total;
}
```

## Step 3, continued: the `main` and the copy it models
<!-- bite: 3d18cc79-62fa-4333-9e2f-849757b0f959 -->

```dart
Future<void> main() async {
  final data = [2500, 1400, 900];
  final result = await Isolate.run(() => expensiveComputation(data));
  print(result);
  print(data);
}
```

**Done when** the programme should print $4800$, then `[2500, 1400, 900]` unchanged — and the modelled copy check agrees: the worker mutating its own copy (appending $999$ in the model) leaves the sender's list at its three entries, with $2$ messages passed, one request and one reply, and $0$ shared references between the sides.

## Seeing the modelled event loop and await order
<!-- bite: f74a776a-b4f8-41c9-8fb5-66c26f321f77 -->

The queue order and the await counts in one picture, modelled as explicit state traces rather than observed scheduling. Sequential awaits cost $5$ modelled units here; `Future.wait` costs the maximum, $3$.

![Modelled async trace: microtasks drain first and completely before timer and socket events on the event queue, sequential awaits take 3 plus 2 modelled units totalling 5, Future wait takes the maximum 3 units, and an HttpException through an await chain is caught once with cleanup running once](images/dt-async-event-loop.svg)

## Seeing the isolate message boundary
<!-- bite: 2e2c8106-2fff-4e8a-b003-1b58eacc42f1 -->

The boundary itself: data crosses as a copy in each direction, and nothing is shared. Spawn and copy costs stay labelled reference shapes beside the picture.

![Modelled isolate boundary: the main isolate sends a copied request holding 2500, 1400, 900 to a worker isolate with its own memory and event loop, which replies with a copied total of 4800, exactly 2 messages passing with zero shared references and no timing claimed](images/dt-isolate-boundary.svg)

## Key insight
<!-- bite: d590101d-7ed0-4258-8e0f-98a38508d5b6 -->

**Dart chose message passing over shared memory, so concurrency bugs mostly don't exist** — no locks, no races, nothing to synchronise. The price is that parallelism requires copying data between isolates, and **anything CPU-bound on the main isolate freezes your UI.** Knowing which of your work is I/O-bound (use `async`) and which is CPU-bound (use an isolate) is the whole skill.

## Worked example 1: sequential units, parallel units, and an error through the chain
<!-- bite: bbf744b4-74d2-49d5-ae65-0c25fbf6f4b5 -->

Trace the Step 1 programme in modelled units, one stage per line:

1. **Sequential.** The user fetch runs $3$ units and completes; only then does the posts fetch start, running $2$ more units: $3 + 2 = 5$ units in total.
2. **Parallel.** Under `Future.wait` both fetches are started together, so the wait ends when the slower one ends: $\max(3, 2) = 3$ units. The saving against the sequential trace is $5 - 3 = 2$ units.
3. **Error propagation.** Let the user fetch throw `HttpException(500)` instead. The modelled `await` at the caller sees that one error, the caller's `on HttpException` clause catches it — $1$ catch — and the `finally` cleanup runs exactly once. Under fail-fast `Future.wait`, the same error is the one the await sees while the posts fetch is still running, unobserved.

**Answer:** $5$ units in series, $3$ units crossed together, $1$ catch and $1$ cleanup on the error path — all modelled counts, none of them measured durations.

## Worked example 2: stream emissions, counted
<!-- bite: a26830b1-24b2-404f-a8f1-122e41571761 -->

Model `countTo(3)` and its two kinds, one stage per line:

1. **Emissions.** The generator yields $1$, then $2$, then $3$: $3$ emissions, and `countTo(0)` would yield none.
2. **Single-subscription.** A first listener receives all $3$ values. A second `listen` on the same single-subscription stream throws in the model — the $1$-listener limit in the original fragment's stated rule.
3. **Broadcast.** Two listeners on the broadcast kind both receive the same $3$ values, $[1, 2, 3]$.
4. **Cancelling.** The `dispose` step cancels the subscription exactly once in the model, so nothing keeps arriving into a dead screen.

**Answer:** $3$ emissions for `countTo(3)`, $1$ listener allowed single-subscription against $2$ modelled broadcast listeners receiving the same sequence, and $1$ cancel on disposal.

## Worked example 3: the isolate boundary, element by element
<!-- bite: d8aad490-f6a4-4414-9961-e118deb668b8 -->

1. **The sum.** The worker adds $2500 + 1400 = 3900$, then $3900 + 900 = 4800$, and returns $4800$.
2. **The copy across.** The request message carries a copy of $[2500, 1400, 900]$. In the model the worker appends $999$ to its copy — proof by construction that the sender's list still holds exactly its $3$ original entries afterwards.
3. **The messages.** One request crosses, one reply crosses back: $2$ messages, carrying $0$ shared references between the isolates.
4. **The cost claim.** Copying a large object can outweigh the computation, and the remedy — sending raw bytes and parsing inside the isolate — is a stated shape. Spawn cost and copy cost are labelled **[reference]** here: the model counts messages, it does not time them.

**Answer:** a total of $4800$ computed on the far side of the boundary, $2$ copied messages, $0$ shared references, and no timing claimed for spawning or copying.

## The Dart in this lesson
<!-- bite: f72f5d27-2cdd-49de-9d51-f18e280aa431 -->

1. **Queues**: one thread per isolate, a microtask queue drained first and completely, then an event queue of I/O, timers and taps — so `await` yields without ever running two functions at once.
2. **Futures**: `async` functions pause at `await`; a throw inside an awaited call arrives at the caller's `on` clause, `catch` takes everything else, and `finally` always runs.
3. **Parallel waits**: sequential awaits add their modelled units, $3 + 2 = 5$ here, while `Future.wait` takes the maximum, $3$ — and fails fast, leaving the others running unobserved unless `eagerError: false` is passed.

## The Dart in this lesson: sequences, isolates and the dividing line
<!-- bite: 87391f3e-d0b7-4ad6-8e84-9e11f1008b7c -->

4. **Streams**: `async*` generators yield a counted sequence ($3$ emissions from `countTo(3)`); single-subscription streams take one listener, broadcast streams many, and every subscription is cancelled in `dispose`.
5. **Isolates**: separate memory, copied messages, $0$ shared references — `Isolate.run` for one job, `Isolate.spawn` with ports for long-lived workers, `compute()` for the same idea in Flutter.
6. **The dividing line**: I/O-bound waiting belongs to `async`; CPU-bound work belongs in an isolate, because a long synchronous computation on the main loop blocks rendering itself.

## Common mistakes
<!-- bite: 6a10ba85-19f9-4719-a6bf-92e49f71f1ea -->

```dart
// Not awaited — errors vanish, ordering is undefined
saveToDatabase(user);

// Awaited
await saveToDatabase(user);
// or, deliberately fire-and-forget:
unawaited(saveToDatabase(user).catchError(log));
```

**An unawaited Future silently swallows its error.** The `unawaited_futures` lint catches this — **enable it.**

```dart
// Blocks the UI for a second
for (var i = 0; i < 1e9; i++) { }

// Isolate
await Isolate.run(() => heavyLoop());
```

**And `await` inside a loop is sequential** — use `Future.wait` over a mapped list when the iterations are independent.

## Check your understanding
<!-- bite: 8a130ebb-cc79-46e2-8073-04e8450c8e3f -->

Try each one before you open the answer.

1. <!-- q: mcq id="3a65927a" -->
   Both queues have work waiting. Which queue does the event loop drain first, and how completely?

   - [ ] The event queue, one item per turn, interleaved with microtasks
   - [x] The microtask queue, drained first and completely, before the next event
   - [ ] Whichever queue was filled most recently

   <details><summary>Answer</summary>

   The microtask queue, completely. Completed-future work and awaited continuations held there run to empty before the loop takes the next timer, socket reply or tap from the event queue.

   </details>

2. <!-- q: exact id="727c9673" answer="5" -->
   A user fetch costs $3$ modelled units and a posts fetch costs $2$, awaited one after the other. How many modelled units does the sequential pair take?

   <details><summary>Answer</summary>

   $5$ units — $3 + 2$: the second await does not start until the first fetch has completed in the sequential trace.

   </details>

3. <!-- q: mcq id="dcd19d4e" -->
   Under `Future.wait`, one of the two fetches throws. What does the await see, by default?

   - [ ] Both results, with the failed slot holding the error
   - [x] That one error, thrown at once — the other fetch keeps running unobserved
   - [ ] Nothing, until every fetch has finished

   <details><summary>Answer</summary>

   The one error, at once. `Future.wait` fails fast by default; pass `eagerError: false` or handle each future individually if the others' outcomes matter.

   </details>

4. <!-- q: exact id="164d4e23" answer="3" -->
   `await for (final n in countTo(3)) print(n);` — how many values should be printed?

   <details><summary>Answer</summary>

   $3$ values — the generator yields $1$, then $2$, then $3$, one per loop step.

   </details>

5. <!-- q: gap id="47b7bb22" answers="copied" -->
   Nothing is shared between two isolates. The data in each message is ___, never referenced from the other side.

   <details><summary>Answer</summary>

   Copied. That is the design's price and its protection: no shared mutable state means no data races by construction, and a large payload's copy cost is the thing to measure.

   </details>

6. <!-- q: open id="225a896c" -->
   Why does a long synchronous loop freeze a Flutter screen, even though the same loop with `await` does not?

   <details><summary>Answer</summary>

   Model answer: rendering happens on the same single-threaded loop. `await` yields to that loop while waiting, so frames keep drawing; a synchronous CPU loop never yields, so no frame is produced until it finishes — dropped frames from exactly this. Heavy computation belongs in an isolate instead.

   </details>

## Check your understanding: worked problems
<!-- bite: a9c43fbe-9d7f-43b0-b7f8-d7ffeff3f373 -->

1. <!-- q: exact id="fa8a5b8b" answer="4" -->
   A user fetch costs $4$ modelled units and a posts fetch costs $2$, both started together under `Future.wait`. How many modelled units should the wait take?

   <details><summary>Answer</summary>

   $4$ units — the maximum of the two, $\max(4, 2) = 4$: the wait ends when the slower fetch ends, not when both unit counts are added.

   </details>

2. <!-- q: exact id="86073ba1" answer="4" -->
   `await for (final n in countTo(4)) print(n);` — how many values should be printed?

   <details><summary>Answer</summary>

   $4$ values — $1$, $2$, $3$, $4$: one emission per loop step up to $n = 4$.

   </details>

3. <!-- q: exact id="427a67f8" answer="2" -->
   An `Isolate.run` call sends one list to a worker and receives one total back. How many messages cross the boundary in total?

   <details><summary>Answer</summary>

   $2$ messages — one request carrying the copied data, one reply carrying the copied result, with $0$ shared references between the isolates.

   </details>

4. <!-- q: open id="f4e059fc" -->
   Inside a `try`, `await fetchUser('1')` throws `HttpException(500)`; the caller has an `on HttpException` clause and a `finally` cleanup. Predict what runs, and in what order, saying how many times each arm runs.

   <details><summary>Answer</summary>

   Model answer: the throw travels back through the `await` to the caller; the `on HttpException` clause catches it exactly once — $1$ catch — and the `finally` cleanup then runs exactly once for that attempt, whether the call returned or threw.

   </details>

## Practice — independent task
<!-- bite: 261b8894-c0ec-4276-8fe8-bdc3575ebb21 -->

1. In the Step 1 programme, change the modelled costs so the posts fetch is the slower one, and predict the sequential and `Future.wait` unit counts before running either shape.
2. Change `countTo(3)` to `countTo(5)` and predict the five printed lines; then say what a second listener on that single-subscription stream would do.

**Done when** both predictions match what the programmes should print — the unit counts following your new costs ($3 + 2$ against $\max(3, 2)$ becomes your own pair summed and maximised), the five lines $1$ to $5$ — and you can say why the second listener throws while a broadcast listener would not.

## Tradeoffs, limits and extensions
<!-- bite: 426aaf88-e944-40c2-b6c5-96705ad56dbd -->

Async trades parallelism for responsiveness: waiting costs nothing on the thread, but two Dart functions still never run at the same instant in one isolate. `Future.wait` trades safety for speed — fail-fast is the default, and the surviving work runs unobserved unless `eagerError: false` or per-future handling says otherwise. Isolates trade shared memory for copied messages: the copy can outweigh the computation on a large payload, so the standing advice is to measure, and sometimes to send raw bytes and parse inside the isolate instead of sending a parsed result back. Those spawn and copy costs stay **[reference]** shapes here — the modelled counts above count units and messages, they do not time a Dart runtime. Streams add one more contract: cancel in `dispose`, or the subscription outlives its screen.

## Before moving on
<!-- bite: 0b2699b6-c0e7-4fe0-aa5e-ec6daf39ea38 -->

Waits now yield instead of freezing, sequences arrive as counted emissions, and heavy work crosses to its own memory as a copied message. Everything awaited along the way can also fail, and in Dart nothing in a signature announces that — so the next ground to cover is what a failure looks like when it arrives, and how code that expects it is tested.

**Next:** [[languages/10-dart/05-testing-and-errors|05 — Testing and Error Handling]]. Dart's loose exception model — no checked exceptions, `Error` against `Exception` by convention — and the test shapes that pin behaviour down before it ships.

## Related
<!-- bite: a3ff8e1e-1b65-4b2c-8fd4-e6a324a7f673 -->
- [[languages/10-dart/03-classes-and-collections|collections]] — `Iterable` laziness is a related idea
- [[mobile/frameworks/flutter/index|Flutter]] — where blocking the loop is visible
- [[languages/09-kotlin/05-coroutines-and-flow|Kotlin coroutines]] — the comparison
- [[os/10-io-models|I/O models]] — event loops generally

## About this lesson
<!-- bite: 53235206-1f49-459e-b45c-b0619b229f7d -->

- **Not run yet:** no Dart or Flutter toolchain exists on the authoring machine (one bounded recheck: `which dart flutter` found nothing; `/opt/flutter/bin/dart`, `~/flutter/bin/dart`, `~/.pub-cache/bin/dart` and `/usr/lib/dart/bin/dart` do not exist; nothing was installed or downloaded), so the Step 1, Step 2 and Step 3 programmes and every trace above are what they should print or return, modelled in `scripts/diagrams/dart_course.py` (microtasks draining before events; sequential units $3 + 2 = 5$ against a `Future.wait` maximum of $3$; one catch and one cleanup on the error path; `countTo(3)` emitting $[1, 2, 3]$; an isolate request and reply totalling $4800$ over the $[2500, 1400, 900]$ fixture with $0$ shared references) — asserted there before drawing, not observed Dart behaviour. Event-loop scheduling and fail-fast `Future.wait` behaviour are stated as language rules with the traces modelled explicitly. Spawn and message-copy costs, and the frame-budget figure in the when-to-isolate list, are labelled `[reference]` shapes, not measured. A LIVE-style queue entry for this subject puts the first real compile-and-run of these async and isolate snippets first among lessons 04's risks, ahead of any `http` or `compute()` check.
- **Level:** Intermediate → Advanced. Part of [[languages/10-dart/index|the Dart subject]]: the single-threaded event loop, and the escape hatch when that isn't enough. This subject stays deliberately shorter because Dart holds few surprises for anyone who knows Java, C#, Kotlin, Swift or TypeScript, and the Flutter and mobile framework material lives in the mobile track — so `compute()` and widget-level async depth stays bounded to what the snippets above state. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Dart subject's pre-conversion lesson 04 notes and subject page (reference, Aug 2026).
