---
id: d943a744-7a91-4bb4-8bd7-04e83f901a5a
kind: reference
---

# Kotlin Interview Questions

Kotlin interviews test the inversions that make the language: nullability in the type system, coroutines instead of threads, and Java interop that still respects the JVM underneath. Each question links back to the note in [[languages/09-kotlin/index|the Kotlin course]] that teaches it.

## Files

1. [[languages/09-kotlin/interview/01-null-safety-and-data-modelling|01 — Null Safety and Data Modelling]] — nullable and non-null types, smart casts, data classes, sealed hierarchies and exhaustive `when`.
2. [[languages/09-kotlin/interview/02-coroutines-and-flow|02 — Coroutines and Flow]] — structured concurrency, dispatchers, cooperative cancellation, `StateFlow` vs `SharedFlow`, and never swallowing `CancellationException`.
3. [[languages/09-kotlin/interview/03-interop-multiplatform-and-performance|03 — Interop, Multiplatform and Performance]] — calling Java from Kotlin and Kotlin from Java, `@JvmName`/`@JvmStatic`, `expect`/`actual`, and where Kotlin's costs sit on top of the JVM.

## Related

- [[languages/09-kotlin/index|Kotlin course map]]
- [[languages/01-java/interview/index|Java interview prep]] — the platform underneath still applies
- [[mobile/frameworks/android/index|Android]] — the main destination for Kotlin
- [[languages/index|languages]]
