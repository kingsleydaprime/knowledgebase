---
id: dab803b2-ccf1-4d49-bd5d-fa4f328bec60
---

# Testing and Error Handling

**Dart error handling gives you no compiler help about what throws, and a test is a small programme that checks your real code does what it should.**

## Before you start
<!-- bite: 05eb3015-6566-4fa5-8082-2741a389e5f0 -->

You should already be able to trace an awaited call and its error path from [[languages/10-dart/04-async-and-isolates|04 — Async and Isolates]], and read a sealed class and an exhaustive switch as [[languages/10-dart/02-types-and-null-safety|02 — Types and Null Safety]] left them.

After this lesson you will be able to:

1. Route a thrown object through `on`, `catch` and `finally`, and say why `rethrow` keeps the stack trace.
2. Distinguish `Error` from `Exception` as a convention, and use a sealed result type for expected failures.
3. Predict a `group` and `setUp` test run, including the modelled api call count after a cached second call.
4. Name the three Flutter testing tiers, and state which commands belong in CI without claiming a coverage percentage.

Every count below is modelled in Python beside the rule it illustrates; the Dart and Flutter test snippets are written-not-run labelled fragments (see "About this lesson").

## What testing and error handling are
<!-- bite: 80eb9866-49c9-42a5-9069-14e9228b11a2 -->

An awaited call can finish with a failure instead of a value, and the caller is the first to know. But which failures can a given function produce, and who checks that the handling actually works before a user meets it? Error handling is the part of a programme that decides what happens when something goes wrong; testing is writing small programmes that check the real ones, including what they do on the bad path. A Flutter app has to cope with no internet, bad data and failed logins, so both questions arrive together.

## Think of it like this
<!-- bite: ed12feaf-6367-47d2-b2e9-90a30d9f4f76 -->

Think of sending a toy car across a model bridge before real traffic uses it: the toy crosses the same route at small scale, and a crack shows up as a failed crossing, not as a fall. Think, beside it, of a parcel with no label saying what inside it might break — whoever opens it discovers the damage, or plans for the fragile things in advance.

**Where the analogy stops working.** A toy crossing proves only the route it crossed, and a test programme proves only the expectations it states. Dart labels none of the breakages in advance; the discipline of naming the expected failures is yours, in doc comments and in sealed result types.

## Where we stopped
<!-- bite: feb9c519-6f53-4626-9980-8dcbff581ff4 -->

The thread so far is by name: the syntax and greet snippets from [[languages/10-dart/01-installing-and-setting-up-dart|lesson 01]], the maybe snippet from [[languages/10-dart/02-types-and-null-safety|lesson 02]], the `User` and users collection snippets from [[languages/10-dart/03-classes-and-collections|lesson 03]], and the `fetchUser`, `countTo` and isolate snippets from [[languages/10-dart/04-async-and-isolates|lesson 04]]. This lesson adds standalone snippets of its own — the throw shapes, the sealed `Result`, the `UserRepository` test group and the widget-test fragment. The originals are standalone snippets rather than files built up lesson by lesson, so no cumulative project folder is claimed and no project tree is shown; a whole programme says so and carries a `main`, a test file is labelled a fragment leaning on the types it tests, and nothing here was run on the authoring machine. Outputs are what each snippet should print, return or expect, modelled in `scripts/diagrams/dart_course.py`.

## Terms used in this lesson
<!-- bite: cb7df8b1-9885-493b-82d7-b58cdee20152 -->

1. **Exception**: Any object thrown to signal that something went wrong. Dart lets any object be thrown, so a custom `MyCustomException` travels the same path as a built-in one.
2. **`Error`**: The convention's name for a programming mistake — `StateError`, `ArgumentError` and `RangeError` are its examples here. The distinction from `Exception` is convention, not enforcement.
3. **Matcher**: The expectation half of `expect(actual, matcher)`, such as `equals`, `isA<T>()`, `throwsA` or `completion`. The matcher states what shape of result the test will accept.
4. **`group` and `setUp`**: A `group` bundles related tests; `setUp` runs before each one and builds fresh fixtures, so no test inherits another test's api or cache.

## Terms used in this lesson: doubles and results
<!-- bite: c47016c5-d912-49fc-8b0d-d94af92307bf -->

5. **Fake**: A hand-written stand-in for a real dependency, backed by ordinary data — a `FakeApi` holding a map here. Fakes are preferred where you own the interface.
6. **Mock**: A stand-in generated or configured to record and script calls. `mockito` needs code generation in null-safe Dart; `mocktail` needs none.
7. **Sealed result type**: A sealed type with an `Ok` case carrying the value and an `Err` case carrying the message, so a `switch` over it must handle failure explicitly.
8. **`pump`**: A widget test's way of advancing one frame, as in `tester.pump()`. `pumpAndSettle()` instead runs until no animation is pending.

## Exceptions — the loose part
<!-- bite: 1828d67f-b5a4-444c-acba-19942c7e2b7f -->

**Dart has no checked exceptions and no `throws` in the signature.** Any function may throw anything, and nothing tells you.

```dart
throw ArgumentError('id must not be empty');
throw StateError('not initialised');
throw FormatException('bad JSON');
throw MyCustomException('domain-specific');    // any object can be thrown
```

## Exceptions: `Error` against `Exception`
<!-- bite: a1876c38-e5b3-41e4-b6b9-05786897f367 -->

**`Error` vs `Exception` is a convention, not enforcement:**

- **`Error`** — a programming mistake. **Should not be caught.** `StateError`, `ArgumentError`, `RangeError`
- **`Exception`** — a recoverable condition. `FormatException`, `IOException`

**In practice the distinction is weakly observed**, including within the SDK. Treat it as documentation.

## Exceptions: catching, `finally`, and `rethrow`
<!-- bite: 856966b3-73b3-471e-83ec-d9fffb7792a2 -->

A fragment leaning on a `risky()` defined elsewhere:

```dart
try {
  await risky();
} on FormatException catch (e) {
  handleBadData(e);
} on HttpException catch (e, stack) {
  log(e, stack);
} catch (e) {
  rethrow;                 // rethrow PRESERVES the original stack trace
} finally {
  cleanup();
}
```

**`rethrow`, not `throw e`.** The latter resets the stack trace and destroys your ability to debug it — this is a real and common mistake. The modelled trace in Worked example 2 routes each kind of failure to its clause and runs the `finally` cleanup exactly once per attempt.

## Exceptions: a sealed `Result` for expected failures
<!-- bite: a2787d67-8d6b-4c56-a660-6be1f1e066e4 -->

**Because nothing declares what throws, the discipline has to come from you:** document it in doc comments, and prefer returning a sealed result type for expected failures rather than throwing.

```dart
sealed class Result<T> {}
class Ok<T> extends Result<T> { final T value; Ok(this.value); }
class Err<T> extends Result<T> { final String message; Err(this.message); }
```

**`switch` over that is exhaustive**, which gives you something closer to Rust's or Swift's guarantees → [[languages/10-dart/02-types-and-null-safety|sealed classes]].

## Testing
<!-- bite: 04c19c98-4e93-45b5-a336-77cb2274d523 -->

A test-file fragment leaning on a `FakeApi` and a `UserRepository` defined elsewhere; the import spelling is a labelled fragment, checked on the learner's machine:

```dart
import 'package:test/test.dart';

void main() {
  group('UserRepository', () {
    late FakeApi api;
    late UserRepository repo;

    setUp(() {
      api = FakeApi();
      repo = UserRepository(api);
    });

  test('caches the second call', () async {
```

The two test bodies that follow in the next bite complete this fragment:

## Testing: the two test bodies
<!-- bite: 6f85f4a4-1e6a-4ab3-ab1f-1a9b87e42222 -->

```dart
      await repo.get('1');
      await repo.get('1');
      expect(api.callCount, 1);
    });

    test('throws on missing user', () {
      expect(() => repo.get('nope'), throwsA(isA<NotFoundException>()));
    });
  });
}
```

## Testing: matchers and async expectations
<!-- bite: b6b06978-81c2-4382-877f-6752e5a824be -->

**Matchers** are expressive and worth knowing: `equals`, `isA<T>()`, `contains`, `throwsA`, `completion`, `isNull`, `predicate`, `orderedEquals` — eight named here.

**Async testing:**

```dart
test('completes with a user', () {
  expect(repo.get('1'), completion(isA<User>()));
});

test('emits loading then success', () {
  expect(viewModel.stream, emitsInOrder([Loading(), isA<Success>()]));
});
```

**`fakeAsync`** (from `package:fake_async`) gives you a virtual clock so timers and delays complete instantly — the equivalent of Kotlin's `runTest`. The virtual count is modelled in Worked example 3; no real time is claimed for it.

## Step 1: predict the cache programme behind the first test
<!-- bite: 8a81164f-c584-4ecd-b011-1ac99e726ab4 -->

Behind the `caches the second call` test sits a small mechanism. Write it as a whole programme with a stand-in api, so the mechanism stands alone. Predict the printed call count:

```dart
class FakeApi {
  var callCount = 0;
  final _users = {'1': 'User(1)'};
  String fetch(String id) {
    callCount++;
    return _users[id]!;
  }
}
```

## Step 1, continued: the repository and its prediction
<!-- bite: 18e16300-16ce-4e80-b617-4b1eb10e8154 -->

```dart
class UserRepository {
  final FakeApi api;
  final _cache = <String, String>{};
  UserRepository(this.api);
  String get(String id) => _cache[id] ??= api.fetch(id);
}

void main() {
  final api = FakeApi();
  final repo = UserRepository(api);
  print(repo.get('1'));
  print(repo.get('1'));
  print(api.callCount);
}
```

**Done when** the programme should print `User(1)`, then `User(1)` again, then $1$ — the second get served from the cache, so two gets reach the api once, exactly the modelled expectation `expect(api.callCount, 1)` in the test fragment above. Without the cache the same two gets would call twice.

## Flutter testing
<!-- bite: b70ee4ac-3574-43ba-b538-b1a9c3748682 -->

Three tiers, and the cost curve matters. A labelled fragment: the unit and integration bodies are ellipses in the original, and the widget body leans on `MyApp` and Flutter finder spellings defined elsewhere:

```dart
// 1. Unit — pure logic. Fast. WHERE THE VALUE IS
test('discount is applied', () { ... });

// 2. Widget — a single widget, headless. Fast enough to run often
testWidgets('shows the count', (tester) async {
  await tester.pumpWidget(const MyApp());
  await tester.tap(find.byIcon(Icons.add));
  await tester.pump();
  expect(find.text('1'), findsOneWidget);
});

// 3. Integration — the real app on a device. Slow, flaky
```

## Flutter testing: `pump` against `pumpAndSettle`
<!-- bite: e799663a-2664-487c-a45e-04351a73072c -->

**`pump()` advances one frame; `pumpAndSettle()` runs until no animation is pending** — and hangs forever on an infinite animation, which is a classic test timeout.

**Weight heavily toward unit and widget tests.** Integration tests are slow and brittle; keep them for critical flows only. Those weights and timings are stated shapes of the three tiers, labelled reference where they compare speeds rather than count anything modelled here.

## Mocks and fakes
<!-- bite: 0187d6db-4197-40cb-86c3-8f7db9ba819e -->

**`mockito` needs code generation** in null-safe Dart (`@GenerateMocks` plus `build_runner`), which is friction. **`mocktail` needs none** and is the better default now.

**And prefer fakes to mocks** where you own the interface — a `FakeApi` backed by a map is more readable and doesn't break on refactor.

## Coverage and CI
<!-- bite: 4d620ed9-81b4-411b-b1d3-b2c0ac137976 -->

Labelled command fragments, checked and recorded on the learner's machine; nothing was run here, and no coverage percentage is claimed or derived from them:

```bash
flutter test --coverage
dart analyze --fatal-infos
dart format --set-exit-if-changed .
```

**Run all three in CI.** `--fatal-infos` makes lint violations fail the build, which is the only way lints get fixed.

## Seeing the test runner shapes
<!-- bite: 2e4834ff-8d90-41a2-9454-0b48182064fa -->

One picture for the group, the cache expectation and the tiers: `setUp` freshness, the modelled call count of $1$, and the sealed result beside them. Coverage percentages stay unclaimed beside the picture.

![Modelled test runner shapes as fragments: a UserRepository group whose setUp builds a fresh fake api before each of 2 tests, two cached gets reaching the api once, a missing user expecting NotFoundException, a sealed Result with Ok and Err cases handled by a switch, and three Flutter tiers unit, widget and integration with no coverage percentage claimed](images/dt-testing-runner.svg)

## Key insight
<!-- bite: ec2569b4-cfc1-493f-a051-1fdcfff147fc -->

**Dart's exception model gives you no compiler help at all** — nothing declares what throws, and `Error` vs `Exception` is convention. So for anything where failure is expected rather than exceptional, **a sealed result type gives you back the exhaustiveness the exception system doesn't provide** — and it's the single biggest reliability improvement available in Dart code.

## Worked example 1: the cache test and its `setUp` count
<!-- bite: acd755b2-ca09-4028-a8ad-558a82236887 -->

Trace the `UserRepository` group in the model, one stage per line:

1. **First test's `setUp`.** A fresh `FakeApi` and repository are built; the api count starts at $0$.
2. **Two gets.** `repo.get('1')` fetches once and caches; the second `repo.get('1')` is served from the cache. The api count is $1$ after $2$ gets, which is what `expect(api.callCount, 1)` states. Without the cache the same two gets would count $2$.
3. **Second test's `setUp`.** Fresh fixtures again: the count returns to $0$ before the missing-user test runs. Two tests therefore mean $2$ `setUp` runs, each starting clean — $3$ tests would mean $3$.

**Answer:** $2$ gets, $1$ underlying call, $2$ `setUp` runs for the $2$-test group — the freshness `setUp` buys, counted.

## Worked example 2: routing a failure, and `rethrow`
<!-- bite: d0d36b85-d20a-41f9-8916-c81f5a3302db -->

1. **Classification first.** `StateError`, `ArgumentError` and `RangeError` sit on the `Error` side — $3$ named programming mistakes that should not be caught. `FormatException` and `IOException` sit on the `Exception` side — $2$ recoverable conditions. The split is documentation, weakly observed even inside the SDK.
2. **Routing.** A `FormatException` lands in the first `on` clause; an `HttpException` in its own; anything else in the general `catch`. The modelled trace runs the `finally` cleanup exactly once on each of those $3$ paths.
3. **`rethrow`.** Catching only to pass the failure upwards: `rethrow` preserves the original stack trace, while `throw e` resets it and destroys the ability to debug it. That preservation is stated as a rule, and modelled here as a boolean beside the trace, not observed from a run.

**Answer:** $3$ `Error` examples against $2$ `Exception` examples by convention, $1$ clause matched per failure, $1$ `finally` cleanup per attempt, and `rethrow` — not `throw e` — when the trace must survive.

## Worked example 3: async expectations, counted
<!-- bite: df66b57b-c97e-4547-b70b-d420a7deeefa -->

1. **`completion`.** `expect(repo.get('1'), completion(isA<User>()))` expects the future to complete with a `User` — $1$ completion expected, $0$ errors expected on this path.
2. **Stream order.** `emitsInOrder([Loading(), isA<Success>()])` expects $2$ emissions in that order: loading first, success second, nothing else counted in that expectation.
3. **`fakeAsync`.** Three modelled timers of $1$ virtual unit each complete against the virtual clock: the virtual count reaches $3$ and $3$ completions are recorded, instantly in the model. The virtual clock is the model; no real waiting time is claimed for the spelling.
4. **Widget pumps.** The widget fragment pumps the widget once, taps once and pumps once more — pump-shaped steps totalling $2$ pumps around $1$ tap — and expects $1$ widget matching the text `1`.

**Answer:** $1$ expected completion, $2$ ordered emissions, $3$ virtual completions under `fakeAsync`, and $1$ matching widget after $2$ pumps and $1$ tap in the fragment's stated sequence.

## The Dart in this lesson
<!-- bite: 00e2fbea-671d-4fc2-82fa-3b2520a4d884 -->

1. **Loose throwing**: no checked exceptions and no `throws` declaration — any function may throw anything, including a custom object, and nothing in a signature warns the caller.
2. **Routing**: `on` catches one named type, the general `catch` takes the rest, `finally` runs exactly once per attempt, and `rethrow` preserves the stack trace that `throw e` would reset.
3. **Convention**: `Error` names programming mistakes that should not be caught; `Exception` names recoverable conditions. The line is documentation, weakly observed in practice.

## The Dart in this lesson: expected failures, tests and tiers
<!-- bite: 726ab588-b698-44a0-9ef1-a0486453b3ce -->

4. **Expected failures**: doc comments state what throws, and a sealed `Result` with `Ok` and `Err` makes a `switch` exhaustive over expected failure instead.
5. **Tests**: `group` bundles tests, `setUp` rebuilds fresh fixtures before each ($2$ runs for $2$ tests), matchers state expectations, and a cached second get reaches the api once.
6. **Tiers and doubles**: unit, widget and integration tests in that weight order; fakes backed by maps where you own the interface, `mocktail` when you need a mock without code generation.

## Common pitfalls and traps
<!-- bite: cb9d0d23-eb5f-429e-afe0-605dd9cf3c37 -->

1. **Writing `throw e` after a catch.** It resets the stack trace. Use `rethrow` when the failure must keep the trace that led to it.
2. **Catching an `Error` as if it were weather.** `StateError` and its kin name programming mistakes; the convention says they should not be caught and carried on past.
3. **Sharing fixtures between tests.** Skipping `setUp` lets one test's cache or call count leak into the next; the modelled freshness — a fresh api at $0$ per test — is the point of the setup.
4. **Reaching for `pumpAndSettle` on an endless animation.** It runs until nothing is pending, so an infinite animation hangs the test; `pump()` advances a counted one frame instead.
5. **Quoting a coverage percentage nobody measured.** The CI commands are fragments here; a percentage would need a real run on a real machine, and none is claimed.

## Check your understanding
<!-- bite: 1f338674-e154-4b25-8db3-bf7f9ae46aa2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="126a11fe" -->
   Neither `Error` nor `Exception` is enforced by the compiler. What kind of distinction is it, in practice?

   - [ ] A checked contract: the compiler rejects catching an `Error`
   - [x] A convention, weakly observed even inside the SDK — treat it as documentation
   - [ ] A lint rule that `dart analyze` turns into an error by default

   <details><summary>Answer</summary>

   A convention. `Error` names programming mistakes that should not be caught and `Exception` names recoverable conditions, but nothing enforces the split — the SDK itself observes it weakly, so it documents intent rather than guaranteeing behaviour.

   </details>

2. <!-- q: exact id="d89bdefb" answer="1" -->
   A cached repository is asked for user `'1'` twice in one test. How many times should the underlying api be called?

   <details><summary>Answer</summary>

   $1$ time — the first get fetches and caches, the second is served from the cache, which is exactly `expect(api.callCount, 1)`.

   </details>

3. <!-- q: gap id="eb32f8e9" answers="stack trace|stack-trace" -->
   A catch clause that passes a failure upwards should use `rethrow`, because it preserves the original ___ that `throw e` would reset.

   <details><summary>Answer</summary>

   Stack trace. `throw e` starts a new trace at the throw site and destroys the debugging information the original carried; `rethrow` keeps the trace that led to the failure.

   </details>

4. <!-- q: mcq id="d01e8293" -->
   A function can fail in an expected way — user not found — that callers must handle. Which shape forces that handling?

   - [ ] Throwing a custom exception with no declared signature
   - [x] Returning a sealed `Result` whose `switch` must cover both `Ok` and `Err`
   - [ ] Returning `null` from a non-nullable return type

   <details><summary>Answer</summary>

   The sealed result type. An exhaustive `switch` over `Ok` and `Err` cannot be written without a failure arm, giving back the guarantee the loose exception model does not provide.

   </details>

5. <!-- q: open id="3c6b0dfc" -->
   Why does `pumpAndSettle()` hang a widget test whose screen has an infinite animation, while `pump()` does not?

   <details><summary>Answer</summary>

   Model answer: `pumpAndSettle()` runs until no animation is pending, and an infinite animation is always pending, so it never settles — the classic test timeout. `pump()` advances one frame and returns, whatever the animation does next.

   </details>

6. <!-- q: exact id="c9900dcd" answer="1" -->
   One `try` attempt throws and is caught by its specific `on` clause. How many times does its `finally` cleanup run for that attempt?

   <details><summary>Answer</summary>

   $1$ time — `finally` runs once per attempt on every path: success, a matched `on`, or the general `catch`.

   </details>

## Check your understanding: worked problems
<!-- bite: cb703d47-5974-4dfd-b90a-fc7b59149f3a -->

1. <!-- q: exact id="da38e090" answer="3" -->
   A test group holds $3$ tests, each starting from the same `setUp` that builds a fresh api and repository. How many times does `setUp` run across the group?

   <details><summary>Answer</summary>

   $3$ times — once before every test, each time starting from a fresh fixture with an api call count of $0$.

   </details>

2. <!-- q: exact id="a97dfaa5" answer="3" -->
   `emitsInOrder` is given the sequence Loading, then Success, then Failure. How many emissions does that expectation count, in order?

   <details><summary>Answer</summary>

   $3$ emissions — loading first, success second, failure third, in the order the expectation lists them.

   </details>

3. <!-- q: exact id="37ac66cb" answer="3" -->
   Under `fakeAsync`, three modelled timers of $1$ virtual unit each are scheduled. How many completions should the virtual clock record, and what is the virtual count reached?

   <details><summary>Answer</summary>

   $3$ completions recording a virtual count of $3$ — one virtual unit per timer, completed instantly against the virtual clock with no real time claimed.

   </details>

4. <!-- q: open id="1b3c2022" -->
   A widget test fragment pumps the widget, taps the add icon once, pumps once more, and expects to find the text `1`. Predict the pump count, the tap count and the matching-widget count the fragment states.

   <details><summary>Answer</summary>

   Model answer: $2$ pumps — one `pumpWidget` and one `pump` — around $1$ tap, expecting $1$ widget matching the text `1`. An infinite animation would instead hang a `pumpAndSettle()` version of the same test.

   </details>

## Practice — independent task
<!-- bite: aed1be42-7336-4b71-8653-e9d5054f3b9c -->

1. In the Step 1 programme, remove the cache, predict the new printed call count, then restore it and predict $1$ again — saying which line changed the count.
2. Write the three matcher expectations from memory for: a completed user, a missing user throwing, and a stream emitting loading then success. Predict each expected count before comparing.

**Done when** both predictions match what the programmes and fragments should do — an uncached count of $2$ against the cached $1$, and the three expectations stating $1$ completion, $1$ thrown `NotFoundException` and $2$ ordered emissions.

## Tradeoffs, limits and extensions
<!-- bite: b47ef584-a346-443a-8fd8-bebf5acaf4d6 -->

Loose throwing trades compile-time safety for simplicity: nothing declares what throws, so the discipline moves into doc comments, `on` clauses that name the recoverable cases, and sealed result types for expected failure. The `Error`–`Exception` line stays documentation — useful intent, weakly observed, never a contract to lean on. Tests trade speed for reach along the three tiers: unit tests are fast and carry the value, widget tests run one headless widget often, and integration tests on a real device are slow and brittle enough to reserve for critical flows. Those speed comparisons are **[reference]** shapes here; the modelled counts are call counts, emissions and pump counts. Coverage sits in the same honesty boundary — the CI commands are fragments and no percentage is claimed from them.

## Before moving on
<!-- bite: 749fd1b0-cbef-4edf-ab5f-1b8797e03f7c -->

Failures now have named routes, expected ones have a sealed shape, and behaviour has expectations pinned against fresh fixtures. The machinery those expectations lean on — code generation for doubles, lints that fail a build, the packages a real project reaches for — is the next piece of ground, because several of the spellings above quietly assumed a build step behind them.

**Next:** [[languages/10-dart/06-tooling-and-codegen|06 — Tooling and Code Generation]]. No macros, so `freezed`, `json_serializable` and `build_runner` carry the repetitive work — and the lint rules that keep both honest.

## Related
<!-- bite: 9985ddee-b9b0-48b1-b03c-b6184975d63f -->
- [[languages/10-dart/02-types-and-null-safety|sealed classes]] — the Result pattern
- [[languages/10-dart/06-tooling-and-codegen|tooling]] — lints and build_runner
- [[mobile/frameworks/flutter/index|Flutter]] — widget testing

## About this lesson
<!-- bite: bdbfa31a-3221-492c-a065-5231795b9d2e -->

- **Not run yet:** no Dart or Flutter toolchain exists on the authoring machine (one bounded recheck: `which dart flutter` found nothing; `/opt/flutter/bin/dart`, `~/flutter/bin/dart`, `~/.pub-cache/bin/dart` and `/usr/lib/dart/bin/dart` do not exist; nothing was installed or downloaded), so every test, widget-test and CI spelling above is a labelled fragment checked on the learner's machine, and every trace is what it should expect or return, modelled in `scripts/diagrams/dart_course.py` (a cached second get reaching the api once against $2$ uncached; $2$ `setUp` runs for $2$ tests and $3$ for $3$; one `finally` per attempt on each routed path; $2$ ordered emissions and $3$ virtual `fakeAsync` completions; $2$ pumps and $1$ tap in the widget fragment; $8$ named matchers) — asserted there before drawing, not observed Dart behaviour. `rethrow` stack-trace preservation and the `Error`–`Exception` convention are stated as language rules. Test-tier speed comparisons and all coverage figures are labelled `[reference]` or left unclaimed — no percentage is claimed anywhere here. A LIVE-style queue entry for this subject puts the first real test run of these fragments first among lessons 05's risks, ahead of any `mocktail` or coverage-tooling check.
- **Level:** Intermediate. Part of [[languages/10-dart/index|the Dart subject]]: the test framework, and Dart's unusually loose exception model. This subject stays deliberately shorter because Dart holds few surprises for anyone who knows Java, C#, Kotlin, Swift or TypeScript, and the Flutter and mobile framework material lives in the mobile track — so widget-testing depth stays bounded to what the fragments above state. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Dart subject's pre-conversion lesson 05 notes and subject page (reference, Aug 2026).
