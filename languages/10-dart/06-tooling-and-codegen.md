---
id: 4128cd30-012e-49c0-8aee-675273170112
---

# Tooling and Code Generation

**Code generation is having a tool write repetitive code for you in a separate build step, because Dart has no macros to do it at compile time.**

## Before you start
<!-- bite: 4a30bdf7-8135-403a-a8c2-5ab4d4537a89 -->

You should already be able to read the `User` class and its missing `==` and `copyWith` from [[languages/10-dart/03-classes-and-collections|03 — Classes and Collections]], trace an awaited call's failure from [[languages/10-dart/04-async-and-isolates|04 — Async and Isolates]], and name the code generation `mockito` needs from [[languages/10-dart/05-testing-and-errors|05 — Testing and Error Handling]].

After this lesson you will be able to:

1. Run the two `build_runner` shapes in words — build once, or watch on save — and name the two generated-file kinds.
2. Count the members `freezed` generates over the `User` fields, and render its three sealed `UiState` cases.
3. Predict a `json_serializable` round trip: `displayName` to `display_name`, an unknown key ignored, an unknown enum value mapped to its fallback.
4. State the four lint rules shown, the two that catch real problems, and the caret and lockfile rules for versions.

Every expansion and version count below is modelled in Python beside the rule it illustrates; the Dart, YAML and shell spellings are written-not-run fragments (see "About this lesson").

## What tooling and code generation are
<!-- bite: 8f2696ee-d6a5-4de4-8d7b-f0b834f8e2bb -->

A hand-written `User` class from [[languages/10-dart/03-classes-and-collections|lesson 03]] still owes its reader an equality check, a hash, a `copyWith` and JSON conversion — the same repetitive members, rewritten in every codebase. But where does that boilerplate come from when the language will not write it for you? Tooling is the set of programmes that help you write and check Dart code, and code generation is one of those programmes writing the repetitive parts from a short annotated declaration. Turning JSON into Dart classes is the everyday case, and real Flutter projects lean on it heavily.

## Think of it like this
<!-- bite: d8e33912-ae49-4aa9-b3cc-196457254967 -->

Think of a form letter: you fill in the name, the address and the date once, and a helper types out the full letter — same wording every time, never a typo in the boilerplate. If the helper is away, the form sits filled in and nothing is typed; forget to call the helper after changing the form, and the old letter goes out with the new address missing.

**Where the analogy stops working.** Helpers in an office improvise; a generator does not. It writes exactly the members its rules promise — counted below — into separate generated files, and it writes nothing until the separate build step is actually run.

## Where we stopped
<!-- bite: 42d43f5b-fb74-4422-937f-8c27fdd96fb6 -->

The thread so far is by name: the syntax and greet snippets from [[languages/10-dart/01-installing-and-setting-up-dart|lesson 01]], the maybe snippet from [[languages/10-dart/02-types-and-null-safety|lesson 02]], the `User` and users collection snippets from [[languages/10-dart/03-classes-and-collections|lesson 03]], the async and isolate snippets from [[languages/10-dart/04-async-and-isolates|lesson 04]], and the sealed `Result` and test-group snippets from [[languages/10-dart/05-testing-and-errors|lesson 05]]. This lesson adds standalone snippets of its own — the `freezed` `User` and sealed `UiState`, the `json_serializable` `User`, the `analysis_options.yaml` fragment and the version spellings. The originals are standalone snippets rather than files built up lesson by lesson, so no cumulative project folder is claimed and no project tree is shown; generated files are named as shapes the build step would write, never presented as files this lesson created. Nothing here was run on the authoring machine: expansions are modelled member counts in `scripts/diagrams/dart_course.py`, and every tool spelling is a labelled fragment.

## Terms used in this lesson
<!-- bite: 808f0f1f-3298-4f10-a7c4-0e371a69fb97 -->

1. **Code generation**: A tool writing repetitive code for you from a short declaration, in a separate build step. `freezed` and `json_serializable` below are the two generators a Flutter project meets first.
2. **Macro**: Compile-time metaprogramming — code that writes code while the programme itself compiles, with no separate step. Dart has none.
3. **`build_runner`**: The separate build step that runs the generators. Its two spellings here are `build`, which generates once, and `watch`, which regenerates on save.
4. **Generated file**: A `.g.dart` or `.freezed.dart` file written by a generator and never edited by hand. The analyzer is told to exclude both kinds.

## Terms used in this lesson: checking and versions
<!-- bite: 5ff794f5-e2bc-46fb-ae1f-e4f05e7df8ab -->

5. **Analyzer and lint**: The analyzer checks Dart code; a lint is one of its named rules, switched on in `analysis_options.yaml`. `--fatal-infos` in [[languages/10-dart/05-testing-and-errors|lesson 05]] makes violations fail a build.
6. **Annotation**: A marker such as `@freezed` or `@JsonSerializable(...)` placed on a declaration to tell a generator what to expand.
7. **Caret constraint**: A version spelling such as `^1.2.0` meaning, in the stated rule here, compatible within the major version — versions at or above the base inside major version $1$.
8. **`pubspec.lock`**: The resolved-version lockfile. Commit it for applications; do not commit it for libraries.

## Why code generation is unavoidable
<!-- bite: f82c4a7c-cbfd-4fde-a382-7304525b8335 -->

**Dart has no macros and no compile-time metaprogramming.** So the things Kotlin and Swift generate for free — `==`, `hashCode`, `copyWith`, JSON serialisation — require **a separate build step.** Labelled shell fragments, checked and recorded on the learner's machine:

```bash
dart run build_runner build --delete-conflicting-outputs
dart run build_runner watch                          # regenerate on save
```

## Why code generation is unavoidable: the build step and its files
<!-- bite: cf776cab-604d-4f44-a572-6572096b8ef9 -->

**This is Dart's most-felt weakness day to day:** it's slow on a large project, the generated `.g.dart` and `.freezed.dart` files clutter the tree, and forgetting to re-run it produces confusing errors. **Macros were long promised and the effort was shelved**, so this is the status quo.

The relative slowness of that step is a stated shape only — **[reference]**, with no timing claimed or measured here. The two generated-file kinds and the two command spellings are the modelled counts: $2$ commands, $2$ file kinds.

## `freezed` — near-universal in real Flutter code
<!-- bite: 66156d1b-df40-4b8b-8762-8ae6479c8670 -->

A fragment leaning on the generated mixin and helpers its own annotation produces:

```dart
@freezed
class User with _$User {
  const factory User({
    required String id,
    required String name,
    @Default(0) int age,
  }) = _User;

  factory User.fromJson(Map<String, dynamic> json) => _$UserFromJson(json);
}
```

**Generates `copyWith`, `==`, `hashCode`, `toString` and JSON — everything Kotlin's `data class` gives you built in.**

## `freezed`: sealed unions, the other half of its value
<!-- bite: c60cf23b-69f8-46ce-b5a9-9c0bfde68f63 -->

```dart
@freezed
sealed class UiState with _$UiState {
  const factory UiState.loading() = Loading;
  const factory UiState.success(List<Item> items) = Success;
  const factory UiState.error(String message) = Failure;
}

final text = switch (state) {
  Loading() => 'Loading…',
  Success(:final items) => '${items.length} items',
  Failure(:final message) => message,
};
```

**Exhaustive, with `copyWith`, in a few lines.** This is why nearly every serious Flutter codebase uses it.

## Step 1: predict the generated expansions
<!-- bite: aee37ecb-ff33-424a-b3b4-35fb3417bc74 -->

Before looking at the modelled expansion, predict it from the two fragments above:

1. The `freezed` `User` declares how many fields, and generates how many of the listed members?
2. The `json_serializable` `User` in the next section declares a `displayName` field — what JSON key should that map to under snake-case renaming, and how many generated methods does it gain?

Write both counts down before the next bite confirms or corrects them.

## Step 1, continued: the modelled expansion counts
<!-- bite: 90382712-b83b-4325-9109-fb1ac6f1783f -->

1. **Fields.** `id`, `name` and `age` with its default $0$: $3$ fields.
2. **Generated members.** `copyWith`, `==`, `hashCode`, `toString` and JSON: $5$ generated shapes over those $3$ fields.
3. **JSON methods.** `fromJson` and `toJson`: $2$ generated methods.
4. **Renaming.** `displayName` becomes `display_name` under `FieldRename.snake`.

**Done when** your prediction matches — $3$ fields, $5$ generated members, $2$ JSON methods and the key `display_name` — counted in the Python model, not read from a generated file, because no build step ran here.

## `json_serializable`
<!-- bite: 44c98bf2-41ca-4175-a059-c1dd22f3e06e -->

```dart
@JsonSerializable(fieldRename: FieldRename.snake)
class User {
  final String id;
  final String displayName;      // ← maps to display_name
  User({required this.id, required this.displayName});

  factory User.fromJson(Map<String, dynamic> j) => _$UserFromJson(j);
  Map<String, dynamic> toJson() => _$UserToJson(this);
}
```

**Unknown JSON keys are ignored by default**, which is the safe behaviour for a mobile app whose old versions live for years → [[mobile/08-networking-on-mobile|API compatibility]].

## `json_serializable`: unknown enum values
<!-- bite: 300c21c8-4f32-471b-bbce-ed9a45d0e4f3 -->

**For unknown enum values:**

```dart
enum Status {
  active, closed,
  @JsonValue('unknown') unknown,
}
// @JsonKey(unknownEnumValue: Status.unknown) on the field
```

**Do this for every server-controlled enum** — otherwise a new server value fails the whole parse. In the model, a server value of `archived` maps to the `unknown` case instead of failing it: the fallback absorbs the new value.

## Lints
<!-- bite: 8fa2f106-d918-4886-919f-c920130e3eaa -->

`analysis_options.yaml`: a labelled fragment, checked and recorded on the learner's machine:

```yaml
include: package:flutter_lints/flutter.yaml

linter:
  rules:
    - prefer_const_constructors        # REAL performance win in Flutter
    - unawaited_futures                # catches silently swallowed errors
    - avoid_print
    - prefer_final_locals

analyzer:
  errors:
    invalid_annotation_target: ignore
  exclude:
    - "**/*.g.dart"
    - "**/*.freezed.dart"
```

## Lints: the two that catch real problems, and a stricter set
<!-- bite: 746f8c47-f8d6-4137-8198-3a504c3aef19 -->

**`prefer_const_constructors` and `unawaited_futures` are the two that catch real problems.** The first is free performance; the second catches errors vanishing into unobserved Futures → [[languages/10-dart/04-async-and-isolates|async]].

**`very_good_analysis`** is a stricter ruleset worth considering. **Excluding generated files is essential** or you'll drown in warnings you can't fix. The fragment above names $4$ lint rules and excludes $2$ generated-file patterns.

## The packages you'll actually use
<!-- bite: f1a243c9-ef93-41f6-9870-95e7a8fb0618 -->

| | |
|---|---|
| **freezed** | Data classes and unions. **Effectively mandatory** |
| **json_serializable** | JSON |
| **collection** | `firstWhereOrNull`, `groupBy` — **add it immediately** |
| **dio** or **http** | Networking |
| **riverpod** / **bloc** / **provider** | State management → [[mobile/frameworks/flutter/index\|Flutter]] |
| **get_it** / **injectable** | Dependency injection |
| **drift** / **isar** / **sqflite** | Local database → [[mobile/07-data-and-offline-first\|offline-first]] |
| **mocktail** | Mocking, **no codegen needed** |
| **intl** | Localisation and formatting |

**Check pub.dev scores and last-updated before depending on anything.** The ecosystem is smaller than JS or the JVM, and **abandoned packages are a genuine risk** — a dead plugin blocking a Flutter upgrade is a real situation teams end up in.

## Versioning and upgrades
<!-- bite: 2ab52b68-76d6-4504-9a63-f6213be73d42 -->

Labelled fragments — version spellings to check and record on the learner's machine, pinned against no real registry here:

```yaml
environment:
  sdk: ^3.5.0
dependencies:
  http: ^1.2.0        # ^ = compatible within the major version
```

```bash
dart pub outdated
dart pub upgrade --major-versions
```

**Commit `pubspec.lock` for applications; don't for libraries.** Same rule as most ecosystems.

## Seeing the code generation pipeline
<!-- bite: 87d1e04e-103c-4132-98d3-b5c27387fa02 -->

The pipeline from annotation to generated file to analyzer exclusion, with the modelled counts beside each stage and every tool spelling labelled a fragment.

![Modelled code generation pipeline with fragments labelled: an annotated source file with a freezed User of 3 fields passes through the separate build_runner build or watch step into generated dart and freezed dart files, freezed modelling 5 generated members, json modelling 2 methods with displayName renamed to display_name, 1 unknown key ignored, and the analyzer excluding generated files](images/dt-codegen-pipeline.svg)

## Key insight
<!-- bite: c6159c62-8f58-4d6c-96e4-eaf62f821d20 -->

**Code generation is the tax Dart pays for having no macros**, and it's the thing that most makes the language feel less polished than Kotlin or Swift. **The correct response is to accept it and set it up properly** — `freezed`, `json_serializable`, `build_runner watch`, and generated files excluded from analysis. Fighting it by hand-writing `==` and `copyWith` is worse.

## Worked example 1: the `freezed` expansion, member by member
<!-- bite: 4e0dc9b1-3625-4cfd-9174-12c7f8f49e09 -->

Model the generated file the annotation above promises, one member per line:

1. **Fields first.** `id` and `name` are required; `age` carries `@Default(0)`, so an omitted age models as $0$. Three fields in all.
2. **The five generated shapes.** `copyWith` rebuilds the value with some fields replaced; `==` and `hashCode` compare fields instead of identity — the [[languages/10-dart/03-classes-and-collections|lesson 03]] problem, generated away; `toString` prints the fields; JSON conversion reads and writes the map.
3. **The factory.** `User.fromJson` delegates to the generated `_$UserFromJson`, so parsing is one of the generated shapes, not a sixth hand-written member.

**Answer:** $3$ fields, $5$ generated members — `copyWith`, `==`, `hashCode`, `toString`, JSON — with the default age modelling as $0$ when omitted. Counted in the model; no generator ran here to produce a file.

## Worked example 2: rendering `UiState`, case by case
<!-- bite: b6c3a56b-dc4c-4a7c-8606-87cc08c791f1 -->

1. **Loading.** The `loading` case renders the fixed string `Loading…` — $1$ case handled, no payload read.
2. **Success.** With a two-item list, the pattern reads `items.length` as $2$ and renders `2 items`. A four-item list would render `4 items` by the same count.
3. **Failure.** The `error` case renders its message payload as-is.
4. **Exhaustiveness.** The three cases — loading, success, error — are exactly the switch's $3$ arms. Remove one arm and the switch no longer covers the sealed type the annotation declares.

**Answer:** $3$ cases, rendering `Loading…`, `2 items` for the two-item list, and the failure message — each case counted once, no arm left over.

## Worked example 3: a JSON round trip with an unknown key and an unknown enum
<!-- bite: d83c8add-223c-4777-ad2f-253c5bbb6f9b -->

1. **Parse.** The payload `{'id': '7', 'display_name': 'Kemi', 'future_field': 'ignored'}` parses to `id` — `7` — and `displayName` — `Kemi`. The extra key `future_field` is the $1$ ignored key, dropped by the stated default.
2. **Emit.** `toJson` writes the same shape back: `id` — `7`, `display_name` — `Kemi`, the snake-case key restored. Two fields out, matching the $2$ modelled fields.
3. **Enum fallback.** A server status of `archived` is not among `active` and `closed`, so the `@JsonKey(unknownEnumValue:)` fallback maps it to `unknown` — the $3$rd modelled value — instead of failing the whole parse.

**Answer:** $1$ unknown key ignored, `display_name` round-tripping both ways, and `archived` absorbed as `unknown` — all modelled traces of the stated rules, with no generator run behind them.

## The Dart in this lesson
<!-- bite: a2e15746-42e4-46dc-93cc-baa7047b983d -->

1. **No macros**: `==`, `hashCode`, `copyWith` and JSON serialisation need a separate `build_runner` step — `build` once, or `watch` to regenerate on save — writing `.g.dart` and `.freezed.dart` files.
2. **`freezed`**: $3$ declared fields gain $5$ generated members, and a sealed union such as `UiState` renders exhaustively over its $3$ cases.
3. **`json_serializable`**: $2$ generated methods, `displayName` renamed to `display_name`, unknown JSON keys ignored by default, and a `@JsonKey` fallback absorbing unknown server enum values.
4. **Lints**: $4$ rules shown, with `prefer_const_constructors` for free Flutter performance and `unawaited_futures` against silently swallowed errors; generated files excluded from analysis.
5. **Packages**: $9$ rows a project actually reaches for, from `freezed` and `collection` to `mocktail` with no codegen needed — each checked on pub.dev before adoption.
6. **Versions**: caret constraints admit the stated within-major range, `dart pub outdated` and `--major-versions` manage upgrades, and `pubspec.lock` is committed for applications, not libraries.

## Common pitfalls and traps
<!-- bite: 342ac94c-4acb-4753-bdfe-4b3deb72695c -->

1. **Forgetting to re-run the build step.** Editing an annotation changes nothing until `build_runner` runs again; the stale generated file produces the confusing errors the original notes warn about.
2. **Editing a generated file by hand.** The next build overwrites it. The annotation is the source; the `.g.dart` and `.freezed.dart` files are its output.
3. **Analyzing generated files.** Without the $2$ exclusions, warnings pile up in code nobody can fix by hand — the generated shapes are excluded on purpose.
4. **Letting a new server enum value fail the parse.** Every server-controlled enum needs the `unknown` fallback, or one new value breaks the whole object.
5. **Hand-writing `==` and `copyWith`.** That is fighting the tax instead of paying it properly; `freezed` generates the same members from the annotation.

## Check your understanding
<!-- bite: 32d2ec02-ccb0-42e8-ac53-12e26af357e6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6c014a31" -->
   Dart has no macros. Where does a `freezed` class's `copyWith` come from?

   - [ ] The compiler expands it while compiling the annotated class
   - [x] A separate `build_runner` step writes it into a generated file
   - [ ] The class's mixin body, written out in the annotated source

   <details><summary>Answer</summary>

   The separate build step. With no compile-time metaprogramming, `build_runner build` — or `watch`, regenerating on save — writes the generated members into `.freezed.dart` files that the annotated source then uses.

   </details>

2. <!-- q: exact id="87c853f2" answer="5" -->
   The `freezed` `User` generates `copyWith`, `==`, `hashCode`, `toString` and JSON. How many generated members is that?

   <details><summary>Answer</summary>

   $5$ generated members over its $3$ declared fields — the set Kotlin's `data class` gives built in, produced here by the annotation instead.

   </details>

3. <!-- q: gap id="c02c7709" answers="ignored" -->
   A payload from a newer server carries a key the Dart class does not declare. By the stated default, that unknown key is ___ when the JSON is parsed.

   <details><summary>Answer</summary>

   Ignored. Unknown keys are dropped by default, which is the safe behaviour for a mobile app whose old versions live for years beside newer servers.

   </details>

4. <!-- q: mcq id="d2d4f525" -->
   A project is an application, not a library. What happens to its `pubspec.lock`?

   - [ ] It is deleted before every build so versions float free
   - [x] It is committed, pinning the resolved versions for the app
   - [ ] It is committed only when a lint rule demands it

   <details><summary>Answer</summary>

   Committed. Applications commit `pubspec.lock` and libraries do not — the same rule as most ecosystems, stated beside the version spellings above.

   </details>

5. <!-- q: open id="d9d30b7f" -->
   Why are the generated `.g.dart` and `.freezed.dart` files excluded from the analyzer in `analysis_options.yaml`?

   <details><summary>Answer</summary>

   Model answer: the warnings such files raise cannot be fixed by hand — the next build overwrites any edit — so analyzing them drowns the real warnings. Excluding the $2$ generated patterns keeps analysis pointed at code a human owns.

   </details>

6. <!-- q: exact id="cbee8a15" answer="3" -->
   The sealed `UiState` declares loading, success and error factories. How many cases must its `switch` handle to stay exhaustive?

   <details><summary>Answer</summary>

   $3$ cases — one arm per factory: `Loading`, `Success` with its items, and `Failure` with its message.

   </details>

## Check your understanding: worked problems
<!-- bite: bafc6920-1fcc-4604-8e67-10d3382c7705 -->

1. <!-- q: exact id="d6cb7efe" answer="2" -->
   Under the stated caret rule, `^1.2.0` admits versions at or above $1.2.0$ within major version $1$. Among $1.2.0$, $1.9.0$, $2.0.0$ and $1.1.0$, how many versions satisfy it?

   <details><summary>Answer</summary>

   $2$ versions — $1.2.0$ itself and $1.9.0$. Version $2.0.0$ leaves the major, and $1.1.0$ sits below the base.

   </details>

2. <!-- q: exact id="64432891" answer="2" -->
   The `json_serializable` `User` delegates its parsing and its writing to generated helpers. How many generated methods does it gain?

   <details><summary>Answer</summary>

   $2$ generated methods — `fromJson` and `toJson`, delegated to the generated helpers the annotation lists.

   </details>

3. <!-- q: exact id="6582bc20" answer="9" -->
   The packages table lists rows for data classes, JSON, collections, networking, state management, dependency injection, local databases, mocking and localisation. How many rows does it hold in total?

   <details><summary>Answer</summary>

   $9$ rows — one category per row, from `freezed` through `intl`, each to be checked on pub.dev for scores and recency before adoption.

   </details>

4. <!-- q: open id="325b4757" -->
   A parsed user holds `id` — `7` — and `displayName` — `Kemi`, and the original payload also carried one extra future key. Predict the emitted JSON map's keys and values, and say what happened to the extra key.

   <details><summary>Answer</summary>

   Model answer: the emitted map should hold `id` — `7` — and `display_name` — `Kemi`, the snake-case key restored by the renaming. The extra future key was the $1$ ignored key on the way in, so it does not reappear on the way out.

   </details>

## Practice — independent task
<!-- bite: 20baac91-06f7-47ef-9202-e952d3d7b48a -->

1. Predict the generated expansion of a `freezed` class with four fields of your own: how many fields, and how many generated members should the model count?
2. Predict whether each of $3.5.0$, $4.0.0$ and $3.4.0$ satisfies the SDK caret `^3.5.0` under the stated within-major rule, before checking against the modelled rule.

**Done when** both predictions match the modelled counts — your field count with the same $5$ generated members over it, and exactly one of the three candidate versions, $3.5.0$, satisfying `^3.5.0` while $4.0.0$ leaves the major and $3.4.0$ sits below the base.

## Tradeoffs, limits and extensions
<!-- bite: 0c6b4512-9c4f-4013-bf3b-73d09da853ff -->

Code generation is the tax for having no macros: it makes Dart feel less polished than Kotlin or Swift day to day, because the build step is separate, its generated files clutter the tree, and forgetting a re-run surfaces as confusing errors. The slowness of that step on a large project stays a **[reference]** shape here — no build timing was measured or is claimed. The correct response is the setup, not resistance: `freezed` for data classes and unions, `json_serializable` for JSON, `build_runner watch` while editing, generated files excluded from analysis, and pub.dev health checked before any package joins the $9$ rows. Hand-writing `==` and `copyWith` instead is worse, and every spelling in this lesson stays a fragment until a real toolchain runs it.

## Before moving on
<!-- bite: 300cc14d-6f27-4712-9cc6-1b3613be62ca -->

The toolchain round is complete: generation runs as its own step, lints guard the hand-written code, versions resolve under stated rules, and the lockfile pins what an application ships. What remains for this subject is the beast-tier phase that follows a finished course — a capstone that assembles everything taught into one independent build, and an interview bank to rehearse explaining it. Neither exists for Dart yet: the languages projects page carries no Dart capstone or interview bank today, and this lesson does not point at one.

**Next:** [[languages/projects|Languages — Projects]] — the projects thread where a Dart capstone would be taken up next, honestly empty for Dart at this point. There is no Dart capstone file and no Dart interview bank to link to yet; building both is the next phase, not a finished artefact.

## Related
<!-- bite: e2687782-50cb-4fcb-a1f6-511eeff9a9ca -->
- [[languages/10-dart/03-classes-and-collections|classes]] — what `freezed` generates
- [[languages/10-dart/05-testing-and-errors|testing]] — mocktail vs mockito
- [[mobile/frameworks/flutter/index|Flutter]] — where all of this is used

## About this lesson
<!-- bite: a3f7ffd5-a65e-4260-87ce-09cd20b8ee4f -->

- **Not run yet:** no Dart or Flutter toolchain exists on the authoring machine (one bounded recheck: `which dart flutter` found nothing; `/opt/flutter/bin/dart`, `~/flutter/bin/dart`, `~/.pub-cache/bin/dart` and `/usr/lib/dart/bin/dart` do not exist; nothing was installed or downloaded), so every `build_runner`, pub, analyzer and annotation spelling above is a labelled fragment checked on the learner's machine, and every expansion is a modelled count in `scripts/diagrams/dart_course.py` ($2$ build commands and $2$ generated-file kinds; $3$ `freezed` fields with $5$ generated members; $3$ `UiState` cases rendering `Loading…`, `2 items` and the failure message; $2$ JSON methods with `displayName` renamed to `display_name` and $1$ ignored key; $4$ lint rules and $2$ excluded patterns; $9$ package rows; $2$ of the $4$ modelled caret candidates satisfying `^1.2.0`) — asserted there before drawing, not observed from a generator run. Build-step slowness and package-health judgements are labelled `[reference]` shapes. A LIVE-style queue entry for this subject puts the first real `build_runner` run generating these files first among lessons 06's risks, ahead of any pub.dev recency recheck.
- **Level:** Intermediate. Part of [[languages/10-dart/index|the Dart subject]]: `build_runner`, the packages everyone uses, and Dart's most-felt weakness. This subject stays deliberately shorter because Dart holds few surprises for anyone who knows Java, C#, Kotlin, Swift or TypeScript, and the Flutter and mobile framework material lives in the mobile track — so state-management, database and localisation package depth stays bounded to the table above. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled expansions do not turn that into run evidence.
- **Sources:** the Dart subject's pre-conversion lesson 06 notes and subject page (reference, Aug 2026).
