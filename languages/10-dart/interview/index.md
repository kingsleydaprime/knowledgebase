---
id: a56bb255-0dfe-4835-ba9b-bccc5e5c2d84
kind: reference
---

# Dart — Interview Prep

Question bank from [[languages/10-dart/index|the Dart course]]. **Dart interviews test the guarantee and the schedule, not syntax** — sound null safety traced as type states, awaits traced as modelled units, and code generation counted.

## Files
1. [[languages/10-dart/interview/01-types-and-null-safety|01 — Types and Null Safety]] — soundness, `?.` chains short-circuiting, `??`, the bang, local promotion against field non-promotion, `late` lazy-once, `dynamic` against `Object?`, records, sealed exhaustiveness, division
2. [[languages/10-dart/interview/02-async-errors-and-collections|02 — Async, Errors and Collections]] — sequential against `Future.wait` modelled units, fail-fast siblings, single-subscription streams raising on a second listen, broadcast and cancel, the isolate copy boundary, spawn costs as labelled reference, `Error` against `Exception` routing, lazy pipelines with `fold` and `groupBy`
3. [[languages/10-dart/interview/03-testing-tooling-and-codegen|03 — Testing, Tooling and Codegen]] — `group` and `setUp` freshness, the cache count, `fakeAsync` virtual time, matchers, what coverage does and doesn't prove, `freezed`'s $5$ members over $3$ fields, `json_serializable` round trips, analyzer lints, pub caret semantics, widget-test pumps, mocks against fakes

## The three answers that matter most

If you prepare nothing else:

1. **"Why is a local promoted after its check but a field is not?"** (01, Local promotion versus field promotion) — it is the whole null-safety model in one question, and the follow-up about mutation between check and use is where memorised snippets come apart.
2. **"Sequential awaits against `Future.wait` — what totals, in what units?"** (02, Sequential versus parallel awaits) — tests whether you give the shape (sum against maximum, $5$ against $3$ on the carried pair, $9$ against $4$ in the capstone) while refusing to dress invented units as durations.
3. **"Where do a `freezed` class's five generated members come from?"** (03, Freezed members) — the fastest way to find out whether you know Dart pays for `==` and `copyWith` with a separate build step, or whether you are still thinking in Kotlin's compile-time generation.

## Where the rest lives

| Round | Where it lives |
|---|---|
| Flutter and mobile depth | [[mobile/index|the mobile track]] — Dart here stays the language; widget and framework depth is owned there |
| Kotlin comparison | [[languages/09-kotlin/02-null-safety|Kotlin's null safety]] — the platform-type hole Dart does not have; Kotlin has no interview bank yet |
| Swift comparison | [[languages/08-swift/02-values-references-and-optionals|Swift optionals]] — the same promise in another spelling |
| JavaScript round | [[languages/13-javascript/interview/index|JavaScript interview prep]] |
| TypeScript round | [[languages/14-typescript/interview/index|TypeScript interview prep]] |
| Python round | [[languages/06-python/interview/index|Python interview prep]] |
| The capstone build | [[languages/10-dart/07-capstone-1-logwatch-dart-parse-and-aggregate|07 — Capstone 1: Logwatch-Dart — Parsing and Aggregating]], [[languages/10-dart/08-capstone-2-logwatch-dart-fetch-and-report|08 — Capstone 2: Logwatch-Dart — Fetching and Reporting]], [[languages/10-dart/09-capstone-3-logwatch-dart-testing-and-pricing|09 — Capstone 3: Logwatch-Dart — Testing and Pricing]] — the spoken counts above, assembled |
| Every interview bank | [[INTERVIEW|Interview Prep]] |

## About this bank

- **Checked:** no Dart toolchain was available, so every spelling is a labelled fragment and every count a labelled model. The answers are explanations from sources, not results from runs.

## Related
- [[languages/10-dart/index|Dart course]]
- [[mobile/frameworks/flutter/index|Flutter]] — where the widget shapes are used
- [[languages/projects|Languages — Projects]]
