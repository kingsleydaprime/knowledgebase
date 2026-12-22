# Dart

## What Dart is

**Dart is the programming language you write Flutter apps in.** One Dart codebase can become an Android app, an iPhone app and a website.

**Google's client-application language, and in practice: the language you learn to use [[mobile/frameworks/flutter/index|Flutter]].**

> **The one idea:** Dart is a deliberately unsurprising language whose one clever decision is **shipping both a JIT and an AOT compiler from the same source** — JIT in development buys Flutter sub-second *stateful* hot reload, AOT in release buys native performance. That single trick is what justifies the language's existence.

**Learning Dart means committing to Flutter.** Dart on the server is niche and Dart for the web is legacy. That's a reasonable commitment; just make it knowingly, because as a general-purpose language Dart has no argument against Kotlin, TypeScript or Go.

## By the end you'll be able to

- use Dart's sound null safety and type system;
- write classes and work with collections, remembering that `map` and `where` are lazy;
- write async code with futures and streams, and move CPU work into isolates;
- test Dart code and handle errors;
- generate boilerplate with `freezed` and `build_runner`;
- build `logwatch-dart`, a log analyser that parses, fetches and reports.

## Lessons

Dart holds few surprises for anyone who knows Java, C# or TypeScript, so these lessons cover what's actually different.

- [[languages/10-dart/00-introduction|00 — Introduction to Dart]] — what the language is for and the route through the subject, before lesson 01.
1. [[languages/10-dart/01-installing-and-setting-up-dart|01 — Installing and Setting Up Dart]] — install the SDK (or Flutter), VS Code + the Dart extension, `dart_course/` and a first run, **the JIT/AOT trick that makes hot reload possible**, pub, and where Dart is weaker
2. [[languages/10-dart/02-types-and-null-safety|02 — Types and Null Safety]] — **sound** null safety (no platform-type hole, unlike Kotlin), flow promotion and where it fails, and Dart 3's records, patterns and sealed classes
3. [[languages/10-dart/03-classes-and-collections|03 — Classes and Collections]] — mixins, `const` constructors (a real Flutter performance win), lazy `Iterable`s, and **control flow inside collection literals** — the syntax that makes widget trees read well
4. [[languages/10-dart/04-async-and-isolates|04 — Async and Isolates]] — a single-threaded event loop, so **no locks and no data races** — and isolates for when CPU work would freeze the UI
5. [[languages/10-dart/05-testing-and-errors|05 — Testing and Error Handling]] — **Dart's exception model gives you no compiler help**, so sealed result types earn their place. Plus the three tiers of Flutter testing
6. [[languages/10-dart/06-tooling-and-codegen|06 — Tooling and Code Generation]] — `build_runner`, `freezed`, and **Dart's most-felt weakness: no macros, so everything needs a build step**
7. [[languages/10-dart/07-capstone-1-logwatch-dart-parse-and-aggregate|07 — Capstone 1: Logwatch-Dart — Parsing and Aggregating]] — **the independent assembly begins**: CLF records parsed or refused as null, $7$ valid of $8$, $2650$ bytes aggregated in one pass
8. [[languages/10-dart/08-capstone-2-logwatch-dart-fetch-and-report|08 — Capstone 2: Logwatch-Dart — Fetching and Reporting]] — stub-fed `Future.wait` units traced modelled, the isolate copy boundary at $2650$, and the atomic temp-and-rename report
9. [[languages/10-dart/09-capstone-3-logwatch-dart-testing-and-pricing|09 — Capstone 3: Logwatch-Dart — Testing and Pricing]] — the test-group spec with modelled verdicts, freshness over $3$ setups, and concatenation against `StringBuffer` priced as modelled-not-measured

- [[languages/10-dart/interview/index|Interview Prep]] — the Dart interview bank: sound null safety as type states, async units and the isolate boundary, testing/tooling/codegen honesty, each question revising back to its lesson

## If you only take three things

1. **`.toList()` after `map` and `where`** — they're lazy `Iterable`s, and forgetting is the classic Dart bug ([[languages/10-dart/03-classes-and-collections|03]]).
2. **CPU work goes in an isolate**, or it freezes the UI ([[languages/10-dart/04-async-and-isolates|04]]).
3. **Use `freezed`.** Hand-writing `==`, `hashCode` and `copyWith` is how Dart codebases rot ([[languages/10-dart/06-tooling-and-codegen|06]]).

## About this subject

- **Level:** beginner to intermediate, faster if you already know Java, C# or TypeScript. Written alongside the [[mobile/index|mobile]] subject.
- **Checked:** neither Dart nor Flutter was available, so the programmes, the capstone included, were written but not run, and each is labelled that way. Every counted claim was checked by the script that draws its picture. Async and isolate scheduling are shown as worked state traces.

## Related
- [[mobile/frameworks/flutter/index|Flutter]] — the reason this language exists for you
- [[mobile/index|mobile]] — the course this was written alongside
- [[languages/index|languages]] · [[languages/projects|projects]]
- [[languages/09-kotlin/index|Kotlin]] — the closest comparison, and the one Dart is usually weighed against
