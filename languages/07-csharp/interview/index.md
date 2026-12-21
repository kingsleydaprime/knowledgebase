---
id: ab7cef78-08cb-4ff6-934f-2cfae0db9040
kind: reference
---

# C# — Interview Prep

Question bank from the [[languages/07-csharp/index|C# course]], weighted toward the choices C# makes you own — copied or shared, deferred or materialised, modelled or measured — because those are the seams a C# interviewer probes. Saying which numbers you worked out and which you measured is half of what the questions test.

Format: the question, what a **strong answer covers**, and the **detail worth adding** that separates memorised from understood. 🔥 = comes up constantly.

## Files
1. [[languages/07-csharp/interview/01-types-and-values|01 — Types and Values]] — the language round: value against reference, boxing, record equality, nullability, `var`/`dynamic`, readonly structs, implicit interfaces, pattern exhaustiveness, reified generics
2. [[languages/07-csharp/interview/02-async-memory-and-errors|02 — Async, Memory and Errors]] — **the runtime round**: the five-state machine, `ConfigureAwait` host rules, `ValueTask` discipline, span ref-safety and slice arithmetic, generations labelled reference, the exception ladder
3. [[languages/07-csharp/interview/03-linq-testing-and-performance|03 — LINQ, Testing and Performance]] — the practice round: deferred counts, the `IQueryable` boundary, variance, xUnit fragments with modelled verdicts, coverage honesty, allocation currency

## The three answers that matter most

If you prepare nothing else:

1. **"Assignment copies or shares — which, and how do you know?"** (01 Q1) — the modelled $p1$ stays $1$ against $b1$ becomes $99$ trace is the whole type-system in one answer.
2. **"When does a LINQ predicate run?"** (03 Q1) — build $0$, first walk $6$, re-enumeration $12$; candidates who say "at the `Where`" lose the round here.
3. **"Walk me through `await`."** (02 Q1) — five modelled states, suspension without blocking; the state-machine shape is what separates users of async from owners of it.

## Where the rest lives

The bank stops where the subjects begin, and each boundary is a real neighbour worth naming in the room:

- **Entity Framework shapes** (03 Q2) live in [[backend/frameworks/aspnet-core/02-the-core-backend/015-data-access|ASP.NET Core 015 — Data Access]] — the `IQueryable` boundary and the $5$-against-$1$ query counts run there, in the framework subject where they belong.
- **The game track** is [[game-development/engines/unity/index|Unity in game-development/engines/]] — C#'s allocation and span discipline repriced by Unity's older runtime.
- **The capstones** ([[languages/07-csharp/14-capstone-1-logwatch-cs-parse-and-aggregate|14]], [[languages/07-csharp/15-capstone-2-logwatch-cs-fetch-and-reporting|15]], [[languages/07-csharp/16-capstone-3-logwatch-cs-testing-and-pricing|16]]) are the build-it-yourself form of this bank: parse, aggregate, fetch, report, test shapes and pricing.
- **Projects** that would turn this into real experience — an async pipeline, a Unity jam, zero-allocation parsing under a profiler — are listed in [[languages/projects|the languages projects list]].

## About this bank

- **Checked:** no .NET SDK was available, so every programme is a labelled fragment and every count was worked out by the script that draws the course's pictures. Answers say what the code should do and label what a real run would show.

## Related
- [[languages/07-csharp/index|C# course]]
- [[languages/01-java/interview/index|Java interview prep]] — the erasure and memory-model contrast
- [[languages/06-python/interview/01-the-python-round|01 — Python interview prep]] — the data-model round
- [[dsa/interview/index|DSA interview prep]] — the coding round
