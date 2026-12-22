# Swift

## What Swift is

**Swift is Apple's programming language for building iPhone, iPad and Mac apps.** It is designed to be safe and quick to write.

**Apple's language, and the only first-class way onto iOS.** Statically typed, memory-safe, value-oriented, with a modern type system and structured concurrency.

> **The one idea:** Swift is *safe by making unsafety explicit.* You cannot accidentally use nil, accidentally alias a collection, accidentally update the UI off the main thread, or (in Swift 6) accidentally race. **The escape hatches all exist — `!`, `class`, `Unsafe`, `@unchecked` — and every one of them is deliberately noisy.** Read the language through that and its design stops feeling fussy.

**Learn Swift to ship on Apple platforms.** It is a well-designed language, but it is tied to one vendor; outside Apple's world it doesn't compete with Go or Python.

## By the end you'll be able to

- choose between structs and classes, and handle optionals without force-unwrapping;
- explain ARC and break reference cycles with `weak`;
- use enums, pattern matching, protocols, generics and typed errors;
- write Swift concurrency with `async`/`await` and actors, and decode JSON with `Codable`;
- test a package and call into C or Objective-C;
- build `logwatch-swift`, a log analyser that parses, fetches and reports.

## Lessons

**01–03 are the model** and are worth reading in order. 04–09 are the language's features. 10–12 are the runtime and the tooling. 13–15 are the capstone: one programme, `logwatch-swift`, built from the examples the earlier lessons used.

- [[languages/08-swift/00-introduction|00 — Introduction to Swift]] — what the language is for and the route through the subject, before lesson 01.
1. [[languages/08-swift/01-installing-and-setting-up-swift|01 — Installing and Setting Up Swift]] — install Swift on any system, record your version, VS Code with the Swift extension, run a first file and a first package with SPM, and an honest word about Xcode
2. [[languages/08-swift/02-values-references-and-optionals|02 — Values, References and Optionals]] — **the two defining ideas.** Structs copy, classes share; there is no null, and absence is a type
3. [[languages/08-swift/03-memory-and-arc|03 — Memory and ARC]] — deterministic deallocation without a GC, and **the one bug it doesn't prevent**: retain cycles, and `[weak self]`
4. [[languages/08-swift/04-protocols-and-generics|04 — Protocols and Generics]] — protocol extensions instead of base classes, and **`some` vs `any`, which is where the performance lives**
5. [[languages/08-swift/05-enums-and-pattern-matching|05 — Enums and Pattern Matching]] — sum types, and **the single biggest quality improvement available in application code**
6. [[languages/08-swift/06-error-handling|06 — Error Handling]] — `throws`, the three `try`s, typed throws, and where `try?` costs you
7. [[languages/08-swift/07-closures-and-collections|07 — Closures and Collections]] — the `$0` syntax that makes SwiftUI readable, laziness, `@escaping`, and why strings aren't arrays
8. [[languages/08-swift/08-structs-classes-and-initialisation|08 — Structs, Classes and Initialisation]] — the initialiser rules, property observers, and **what `@State` actually is**
9. [[languages/08-swift/09-codable-and-json|09 — Codable and JSON]] — free serialisation, and the two things you must customise: **dates, and unknown enum values**
10. [[languages/08-swift/10-concurrency-and-actors|10 — Concurrency and Actors]] — structured concurrency, actors and reentrancy, `@MainActor`, and **Swift 6 making data races a compile error**
11. [[languages/08-swift/11-testing-and-tooling|11 — Testing and Tooling]] — Swift Testing, what's worth testing, the sanitizers, and **the Xcode rituals that aren't your fault**
12. [[languages/08-swift/12-interop-and-performance|12 — Interop and Performance]] — Objective-C and C, and where Swift's costs actually are
13. [[languages/08-swift/13-capstone-1-logwatch-swift-parse-and-aggregate|13 — Capstone 1: Logwatch — Parsing and Aggregating]] — the independent assembly begins: CLF lines into a `LogEntry` struct or a nil refusal, one-pass dictionary aggregate, exhaustive status switch
14. [[languages/08-swift/14-capstone-2-logwatch-swift-fetch-and-report|14 — Capstone 2: Logwatch — Fetching and Reporting]] — bounded concurrent stub fetch through an actor-isolated fetcher, collected by name, and the atomic temp-and-replace report
15. [[languages/08-swift/15-capstone-3-logwatch-swift-testing-and-pricing|15 — Capstone 3: Logwatch — Testing and Pricing]] — XCTest fragments with modelled verdicts (no coverage claimed), and the pricing pass over the report in modelled creations — modelled, not measured

## If you only take three things

1. **Prefer structs.** Value semantics remove a whole class of aliasing bugs, and copy-on-write makes them cheap ([[languages/08-swift/02-values-references-and-optionals|02]]).
2. **`[weak self]` in closures you store.** That plus `weak` delegates is 90% of Swift memory management ([[languages/08-swift/03-memory-and-arc|03]]).
3. **Model state as an enum, not several booleans.** The compiler then makes invalid states unrepresentable ([[languages/08-swift/05-enums-and-pattern-matching|05]]).

## Interview prep

[[languages/08-swift/interview/index|Swift interview bank]] — 31 questions across values and optionals, memory/protocols/errors, and concurrency/Codable/interop, each with a strong answer, a follow-up and the detail worth adding.

## About this subject

- **Level:** beginner to advanced. Written alongside the [[mobile/index|mobile]] subject.
- **Checked:** no Swift compiler was available, so every programme, the capstone included, was written but not run, and each is labelled that way. Every counted claim was checked by the script that draws its picture. Actor and async scheduling are shown as worked traces, and allocation figures are labelled modelled, not measured.
- **Projects:** no real Swift project sits behind these lessons yet; see [[languages/projects|the languages projects list]].

## Related
- [[mobile/frameworks/ios/index|iOS]] — the platform this language exists for
- [[mobile/index|mobile]] — the course this was written alongside
- [[languages/index|languages]] · [[languages/projects|projects]]
- [[languages/03-rust/index|Rust]] — the nearest comparison: same safety instincts, stricter enforcement
