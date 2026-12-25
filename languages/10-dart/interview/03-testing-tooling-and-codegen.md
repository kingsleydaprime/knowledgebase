---
id: c745fb38-8d34-4e54-9122-861e0e66322c
kind: interview-bank
---

# Dart Interview Questions: Testing, Tooling and Code Generation

This round tests whether you can say what a fragment promises without pretending a machine kept it. Every test, tool and codegen spelling below is a written-not-run fragment; every counted claim — setups, calls, generated members, caret admissions — is a labelled model asserted in the diagram script, and no coverage percentage, timing or observed run appears anywhere in it. Each question links back to the note in [[languages/10-dart/index|the Dart course]] that teaches it.

## Testing as fragments, verdicts as models

### Group and setUp freshness
<!-- q: interview id="9280c48b" level="intermediate" hot="2" -->

What does `setUp` buy a test group that a shared fixture object would not — traced over three tests?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `group` names a family of tests over one subject, and `setUp` runs before every test in it, building that test's world fresh.
- Modelled trace over $3$ tests: $3$ setups, each test's fake api starting at $0$ calls because the fake object itself is new — freshness by construction, not by resetting a shared counter.
- With the cache exercised once per world, api counts read $1$, $1$, $1$ across the three worlds: worlds never accumulate into each other.
- The failure this prevents is order-dependence: a test passing only because a previous test left the fixture in a kind mood.

Fragment (written-not-run; the setup counts are the labelled model):

```dart
group('UserRepository', () {
  late FakeApi api;
  setUp(() {
    api = FakeApi();   // fresh before every test
  });
  test('caches', () { /* ... */ });
});
```

**Follow-up:** `setUp` builds the repo but the test mutates the fake's canned response. Is the next test safe?

**Detail worth adding:** Yes, by the same construction: the mutation happened to an object the next test never sees, because `setUp` builds another. The modelled $3$-setup trace is this lesson's evidence, and the capstone spec spends it over its parse, aggregate and cache tests ([[languages/10-dart/09-capstone-3-logwatch-dart-testing-and-pricing|capstone 3]]; [[languages/10-dart/05-testing-and-errors|note 05]]).

**Revise:** [[languages/10-dart/05-testing-and-errors|Testing and Error Handling]].

</details>

### The cache test
<!-- q: interview id="86ebf3fa" level="intermediate" hot="1" -->

Two `get('1')` calls reach the api how many times — and what would a test with no cache see instead?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Once: the first get calls through and caches `User(1)`; the second is served from the cache, modelled api count $1$ after $2$ gets.
- Without the cache the same two gets model $2$ api calls — the contrast is the test's whole assertion.
- The test earns its keep by pinning the count, not the value: both gets return the same string either way, so only the call count distinguishes cached from uncached behaviour.

Fragment (written-not-run; the counts are the modelled verdict):

```dart
test('caches the second get', () {
  repo.get('1');
  repo.get('1');
  expect(api.callCount, 1);   // 2 gets, 1 underlying call
});
```

**Follow-up:** The test passes on the model. What could a real run still falsify?

**Detail worth adding:** Everything the fragment assumes about spellings — the fake's shape, the repository's field names, the assertion's form — because no runner executed it. The modelled verdict says the trace is internally consistent; the first real `dart test` run is the event that could prove the fragment's spellings wrong, which is why this course labels verdicts modelled rather than passing ([[languages/10-dart/05-testing-and-errors|note 05]]).

**Revise:** [[languages/10-dart/05-testing-and-errors|Testing and Error Handling]].

</details>

### FakeAsync and virtual time
<!-- q: interview id="3a632036" level="advanced" hot="1" -->

What does `fakeAsync` let you assert about timers — and what time is it not claiming?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- It runs timers against a virtual clock the test advances by hand: modelled as $3$ scheduled timers completing at a virtual count of $3$, instantly in the model.
- The claim is about ordering and completion against virtual time — which timer fires when the clock is advanced — never about wall-clock duration.
- No real time passes in the assertion: a test that would wait seconds against real timers resolves against the virtual count.
- The honesty boundary is the same as every modelled unit in this course: virtual units trace control flow, and durations on a real machine are a measurement nobody here made.

Fragment (written-not-run; the virtual count $3$ is the model):

```dart
fakeAsync((async) {
  scheduleTimers();
  async.elapse(const Duration(seconds: 3));
  // modelled completions: 3 timers, virtual now advanced by the elapse
});
```

**Follow-up:** A timer scheduled inside the elapse window fires during that same elapse. Is that a race?

**Detail worth adding:** No — against a virtual clock it is deterministic ordering: the clock advances through the window step by step, and timers due inside it complete in due order. That determinism is the entire point of the fake clock; against real time the same shape would be a race, which is why the virtual claim and the real claim must never be quoted interchangeably ([[languages/10-dart/05-testing-and-errors|note 05]]).

**Revise:** [[languages/10-dart/05-testing-and-errors|Testing and Error Handling]].

</details>

### Matchers
<!-- q: interview id="2555eb00" level="beginner" hot="1" -->

Name the matcher shapes a Dart test reaches for, and which of them speak about async outcomes.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Value and type: `equals` for exact values, `isA` for types, `contains` for membership, `isNull` and `predicate` for conditions, `orderedEquals` for ordered sequences — $6$ of the lesson's $8$ named matchers.
- Async outcomes: `throwsA` for a future or call that completes with an error, and `completion` for one that completes with a value — the other $2$.
- The async pair is what lets a repository test assert "this missing user throws `NotFoundException`" as a modelled expectation over the fragment, in [[languages/10-dart/05-testing-and-errors|lesson 05]]'s shape.
- Matchers are assertions about the verdict, and here every verdict is modelled: the matcher names the expectation, the script model supplies the count behind it.

Fragment (written-not-run; the missing-user expectation is the modelled shape):

```dart
expect(() => repo.get('nope'), throwsA(isA<NotFoundException>()));
```

**Follow-up:** `completion` passes against a future that never completes. What does the test see?

**Detail worth adding:** A hang, not a failure — which is precisely why timeouts and virtual clocks belong in async test design. The matcher vocabulary separates "completed with this value" from "completed with this error", and neither says anything about when; the when is the fake clock's department ([[languages/10-dart/05-testing-and-errors|note 05]]).

**Revise:** [[languages/10-dart/05-testing-and-errors|Testing and Error Handling]].

</details>

### Coverage honesty
<!-- q: interview id="ac617fcd" level="advanced" hot="2" -->

"Coverage is at eighty percent." What can you honestly say about coverage for this course's programmes — and why?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Nothing numeric: no collector ever ran over these fragments, so no percentage exists to quote — modelled arms hit is a hand count over written cases, never a measured percent.
- The CI spellings are fragments for the learner's machine — `flutter test --coverage`, `dart analyze --fatal-infos`, `dart format --set-exit-if-changed .` are the lesson's $3$ commands — and their outputs are recorded there, not here.
- The modelled discipline asserts counts the script traces — setups, calls, members — and refuses counts nobody measured; coverage percentage claimed stands at $0$ in the model, deliberately.
- Quoting a percent from hand-counted arms would convert a labelled model into a fake measurement, which is the one dishonesty this round exists to refuse.

Fragment (written-not-run; the three spellings are fragments, the outputs unclaimed):

```bash
flutter test --coverage                 # fragment
dart analyze --fatal-infos              # fragment
dart format --set-exit-if-changed .     # fragment
```

**Follow-up:** A team reports ninety percent coverage from their CI. What would you ask before trusting the number?

**Detail worth adding:** What ran, on what code, collected how — and whether the percent counts lines, branches or something looser. The course's refusal to quote any figure is the same question turned inward: until a collector measures on a real toolchain, the honest coverage statement for logwatch-dart is that its spec's expectations are modelled verdicts over fragments ([[languages/10-dart/06-tooling-and-codegen|note 06]]; [[languages/10-dart/09-capstone-3-logwatch-dart-testing-and-pricing|capstone 3]]).

**Revise:** [[languages/10-dart/06-tooling-and-codegen|Tooling and Code Generation]].

</details>

## Code generation, counted

### Freezed members
<!-- q: interview id="6e18ac1b" level="intermediate" hot="2" -->

Dart has no macros. A `freezed` class with three fields gains how many generated members — and where do they physically come from?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- $5$ generated members over the $3$ fields `id`, `name`, `age`: `copyWith`, `==`, `hashCode`, `toString` and JSON conversion — the set Kotlin's `data class` gives built in.
- They come from a separate `build_runner` step writing `.freezed.dart` files — `build` once, or `watch` regenerating on save — because with no macros nothing expands at compile time.
- The counts are the model's: no generator ran here to produce a file, and the fragments are what the generated output should contain.
- Forgetting to re-run the step after editing an annotation leaves stale generated members: the classic confusing-error shape of the separate-build tax.

Fragment (written-not-run; the member count $5$ over $3$ fields is the model):

```dart
@freezed
class User with _$User {
  const factory User({
    required String id,
    required String name,
    @Default(0) int age,
  }) = _User;
}
```

**Follow-up:** Why not hand-write those five members and skip the build step?

**Detail worth adding:** Because the same five members, hand-written in every codebase, are the boilerplate the lesson's `User` carried and the rot [[languages/10-dart/03-classes-and-collections|lesson 03]] warned about — identity equality until `==` is written, hash following fields, `copyWith` drifting from the field list. Paying the build-step tax properly beats fighting it by hand, and the sealed `UiState` renders its $3$ cases exhaustively for the same price ([[languages/10-dart/06-tooling-and-codegen|note 06]]).

**Revise:** [[languages/10-dart/06-tooling-and-codegen|Tooling and Code Generation]].

</details>

### Json_serializable round trips
<!-- q: interview id="44e39214" level="intermediate" hot="1" -->

A payload carries `display_name` and one key the class never declared. Trace the round trip: what parses, what is ignored, and what emits?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- $2$ generated methods do the work: `fromJson` reads, `toJson` writes, each delegating to its generated helper.
- Snake-case renaming maps the JSON key `display_name` to the Dart field `displayName` on the way in, and back to `display_name` on the way out — modelled both directions.
- The undeclared key is the $1$ ignored key, dropped by the stated default: unknown JSON keys are ignored, which is the safe behaviour beside newer servers.
- An unknown server enum value maps to its `unknown` fallback instead of failing the parse — $3$ modelled status values, the fallback absorbing values like `archived`.

Fragment (written-not-run; the round-trip counts are the model):

```dart
@JsonSerializable(fieldRename: FieldRename.snake)
class User {
  final String id;
  final String displayName;   // maps to display_name
  User({required this.id, required this.displayName});
  factory User.fromJson(Map<String, dynamic> j) => _$UserFromJson(j);
  Map<String, dynamic> toJson() => _$UserToJson(this);
}
```

**Follow-up:** A newer server adds a field old app versions must survive. Which default saves them, and what does it cost?

**Detail worth adding:** The ignored-unknown-key default: parse succeeds, the new field is dropped, and emitted JSON never reintroduces it. The cost is silence — a renamed or misspelled known key fails the same quiet way — which is why the round trip is traced key by key in the model rather than trusted to the annotation ([[languages/10-dart/06-tooling-and-codegen|note 06]]).

**Revise:** [[languages/10-dart/06-tooling-and-codegen|Tooling and Code Generation]].

</details>

## Tooling and versions, labelled

### Analyzer and lints
<!-- q: interview id="525fbefd" level="intermediate" hot="1" -->

The `analysis_options.yaml` fragment names four lint rules. Which two catch real problems, and why are generated files excluded?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `prefer_const_constructors` — free Flutter performance, canonicalising what can be `const`.
- `unawaited_futures` — catches errors vanishing into unobserved futures, the $0$-observed-errors shape from the async round.
- The other $2$ rules shown, `avoid_print` and `prefer_final_locals`, are hygiene; the $4$ together are the fragment's count.
- Generated files are excluded — $2$ patterns, `**/*.g.dart` and `**/*.freezed.dart` — because their warnings cannot be fixed by hand: the next build overwrites any edit, and analyzing them drowns the fixable warnings.

Fragment (written-not-run; the ruleset spelling is checked on the learner's machine):

```yaml
linter:
  rules:
    - prefer_const_constructors
    - unawaited_futures
    - avoid_print
    - prefer_final_locals
analyzer:
  exclude:
    - "**/*.g.dart"
    - "**/*.freezed.dart"
```

**Follow-up:** `--fatal-infos` makes lint findings fail a build. When does that policy backfire?

**Detail worth adding:** When the findings are noise at scale — which is target fatigue, the same failure as a strict checker switched on across an old codebase at once. The course's shape is the middle path: two rules that catch real problems switched on deliberately, generated code excluded, and the stricter `very_good_analysis` ruleset named as a consideration rather than a default ([[languages/10-dart/06-tooling-and-codegen|note 06]]).

**Revise:** [[languages/10-dart/06-tooling-and-codegen|Tooling and Code Generation]].

</details>

### Caret semantics in pub
<!-- q: interview id="6a7c354c" level="intermediate" hot="1" -->

Under the stated caret rule, which of $1.2.0$, $1.9.0$, $2.0.0$ and $1.1.0$ satisfy `^1.2.0` — and what is the rule in words?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The rule: compatible within the major version — at or above the base, inside major $1$.
- Modelled trace: $2$ of the $4$ candidates satisfy it — $1.2.0$ itself and $1.9.0$.
- $2.0.0$ leaves the major version, so it is outside however close its minor looks; $1.1.0$ sits below the base.
- Applications commit `pubspec.lock` pinning resolved versions; libraries do not — the same stated rule finishing the versioning picture.

Fragment (written-not-run; the admissions are the model's trace):

```yaml
dependencies:
  http: ^1.2.0        # compatible within the major version
```

**Follow-up:** `dart pub outdated` suggests a major upgrade. What does the caret refuse to do for you there?

**Detail worth adding:** Cross the major for you — `dart pub upgrade --major-versions` exists precisely because the caret's within-major promise stops at the boundary, and breaking changes live on the other side of it. The modelled $2$-of-$4$ count is small, but it is the whole semantics in miniature: a floor, a ceiling, and a major wall ([[languages/10-dart/06-tooling-and-codegen|note 06]]).

**Revise:** [[languages/10-dart/06-tooling-and-codegen|Tooling and Code Generation]].

</details>

## Flutter testing shapes

### Widget-test pumps
<!-- q: interview id="7805dd3c" level="intermediate" hot="1" -->

Trace a widget test's pump sequence, and say what `pumpAndSettle` adds — and what it risks.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The sequence: `pumpWidget` once to mount, a `tap` to act, a `pump` to rebuild — $2$ pump calls in the modelled trace around $1$ tap.
- The assertion reads the rebuilt tree: $1$ matching text widget models the expected label present after the rebuild.
- `pumpAndSettle` pumps until the tree stops changing — and hangs on an infinite animation, which is its modelled risk stated as a rule.
- The three tiers frame it: unit, widget and integration — $3$ tiers, with the widget tier the one that needs pumps at all.

Fragment (written-not-run; the pump counts are the model):

```dart
await tester.pumpWidget(app);
await tester.tap(find.text('Logwatch'));
await tester.pump();
expect(find.text('2650 bytes'), findsOneWidget);
```

**Follow-up:** The test taps and immediately expects the new text without a pump. What does the finder see?

**Detail worth adding:** The old tree — the rebuild the tap scheduled has not run, so the assertion reads pre-tap state and fails for a scheduling reason, not a logic one. That is why the pump sequence is traced as steps: mount, act, rebuild, assert, each earning the next ([[languages/10-dart/05-testing-and-errors|note 05]]).

**Revise:** [[languages/10-dart/05-testing-and-errors|Testing and Error Handling]].

</details>

### Mocks and fakes
<!-- q: interview id="2bfa0d66" level="intermediate" hot="1" -->

`mockito` and `mocktail` differ on one axis in this course. Which one, and why does it matter for the test shapes above?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Code generation: `mockito` needs a `build_runner` codegen step — modelled as needing codegen $=$ true — while `mocktail` needs none, modelled $=$ false.
- The no-codegen route is why hand-written fakes like [[languages/10-dart/05-testing-and-errors|lesson 05]]'s `FakeApi` sit comfortably beside either: a fake is a class you write, with a call count you assert on.
- The axis matters because the course's test fragments are hand-spelled: a mock shape that demands a generation step adds a build dependency the modelled traces do not exercise.
- Checking pub.dev health before adopting either is [[languages/10-dart/06-tooling-and-codegen|lesson 06]]'s standing rule: scores, recency, and abandonment risk over the $9$ package rows.

Fragment (written-not-run; the codegen booleans are the stated shapes):

```dart
class FakeApi implements Api {
  int callCount = 0;
  // hand-written fake: no codegen step anywhere in the trace
}
```

**Follow-up:** When is a generated mock worth the build step over a hand-written fake?

**Detail worth adding:** When the interface is wide and churns: the generated mock tracks the interface by construction, where the hand fake must be edited member by member — the same tax [[languages/10-dart/06-tooling-and-codegen|lesson 06]] prices for `freezed`. For the narrow, stable fakes this course traces, the hand-written call count is the cheaper honest shape ([[languages/10-dart/05-testing-and-errors|note 05]]; [[languages/10-dart/06-tooling-and-codegen|note 06]]).

**Revise:** [[languages/10-dart/05-testing-and-errors|Testing and Error Handling]].

</details>
