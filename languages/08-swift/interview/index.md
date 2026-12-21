---
id: 033551c3-9963-4504-81da-6c5b3cbf1519
kind: reference
---

# Swift — Interview Prep

Question bank from the [[languages/08-swift/index|Swift course]], weighted toward the two ideas the subject is built on — what copies and what shares, and how absence, lifetime and failure are typed — because those are the seams a Swift interviewer probes. Saying which numbers you worked out and which you measured is half of what this round tests.

Format: the question, what a **strong answer covers**, and the **detail worth adding** that separates memorised from understood. The marker on each question carries its level and how often it comes up.

## Files
1. [[languages/08-swift/interview/01-values-and-optionals|01 — Values and Optionals]] — the language round: Point copies against Node shares, copy-on-write $0$ then $1$, the structs-versus-classes rule, `let` on each, optionals and chaining, force-unwrap as a rule, associated values, exhaustiveness, `Greeter`, `some` against `any` boxing, generic `firstMatch`
2. [[languages/08-swift/interview/02-memory-protocols-and-errors|02 — Memory, Protocols and Errors]] — ARC counts $1 \to 2 \to 1 \to 0$, the Person/Apartment cycle stuck $1$ and $1$, `weak` breaks it, closure self-capture, `throws` branch order, `try`/`try?`/`try!`, `defer` reverse order, deinit labelled reference, constraints, pattern order
3. [[languages/08-swift/interview/03-concurrency-codable-and-interop|03 — Concurrency, Codable and Interop]] — **the modelled round**: the actor's $8$-step hop trace, `Sendable` as stated rules, sequential $5$ against parallel $\max(2,3) = 3$ modelled units, TaskGroup collected by name, `Codable` synthesis, the unknown-case fallback, XCTest fragments with $7$ modelled checks and no coverage claimed, `@objc` $1$ of $3$ kinds bridging, profile-on-release discipline

## The three answers that matter most

If you prepare nothing else:

1. **"Point copies, Node shares — trace both."** (01) — the modelled original staying at $1$ while the copy takes $99$, against both names reading $99$ through one shared object, is value semantics versus reference semantics in a single answer.
2. **"Walk the actor hop trace."** (03) — $8$ modelled steps, one inside at a time, with reentrancy named as the trap: it separates candidates who have a model of isolation from candidates who have a slogan about actors.
3. **"Count the ARC cage: why is the cycle stuck?"** (02) — Person and Apartment modelled at $1$ and $1$ forever, `weak` adding $0$ to break it, is deterministic memory management with its one blind spot stated.

## Where the rest lives

The bank stops where its neighbours begin, and each boundary is worth naming in the room:

| Round | Where it lives |
|---|---|
| App, lifecycle, SwiftUI-in-practice depth | [[mobile/index|Mobile]] and [[mobile/interview/index|Mobile interview prep]] — this subject teaches the language; the platform depth is taught there |
| Nullability in a neighbouring language | [[languages/09-kotlin/02-null-safety|Kotlin null safety]] — safe calls and Elvis beside Swift's optionals and `??` |
| The other modelled-language banks | [[languages/06-python/interview/index|Python interview prep]] and [[languages/13-javascript/interview/index|JavaScript interview prep]] — the data-model round and the event-loop round |
| Capstone assembly | [[languages/08-swift/13-capstone-1-logwatch-swift-parse-and-aggregate|13]], [[languages/08-swift/14-capstone-2-logwatch-swift-fetch-and-report|14]] and [[languages/08-swift/15-capstone-3-logwatch-swift-testing-and-pricing|15]] — parse, fetch and atomic report, tested and priced |
| Every interview bank | [[INTERVIEW|Interview Prep Index]] |

## About this bank

- **Checked:** no Swift compiler was available, so every programme is a labelled fragment and every count was worked out by the script that draws the course's pictures. Answers say what the code should do and label what a real run would show.

## Related
- [[languages/08-swift/index|Swift course]]
- [[languages/01-java/interview/index|Java interview prep]] — the memory-model contrast
- [[languages/06-python/interview/01-the-python-round|01 — Python interview prep]] — the data-model round
- [[dsa/interview/index|DSA interview prep]] — the coding round
