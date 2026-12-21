---
id: f2d4aaae-1069-460d-8221-1e8fce6ac0e4
kind: reference
---

# TypeScript — Interview Prep

Question bank from [[languages/14-typescript/index|the TypeScript course]], weighted toward what a **frontend or Node backend** role screens for on the type layer: predict what the checker infers, narrows and refuses — out loud, before you compile anything. The JavaScript underneath is [[languages/13-javascript/interview/index|the JavaScript interview bank]]'s ground; this bank is the labels on top of it.

Format: the question, what a **strong answer covers**, and the **detail worth adding** that separates memorised from understood. Every code block in both files was compiled with tsc 5.9.3 under Node v26.13.1 while this bank was built, mostly `--strict --target es2022 --module esnext --moduleResolution bundler --noEmit`; error codes quoted are that run's, trimmed. Run the same blocks where you work and expect your compiler to keep the verdicts while possibly rewording the messages.

## Files
1. [[languages/14-typescript/interview/01-types-and-narrowing|01 — Types and Narrowing]] — the screening round: structural against nominal live, width against the fresh-literal excess check, the `any`/`unknown`/`never` decision procedure, narrowing that lies (`typeof null`, `in` on optionals, predicates and assertion functions believed absolutely), discriminated unions against enums decided aloud, `satisfies` against `as` against annotation, and the tuple push-through
2. [[languages/14-typescript/interview/02-generics-and-advanced|02 — Generics and Advanced]] — the deep round: inference traced per call site including the empty call, constraint failures, conditional and `infer` mechanics, mapped and utility types on a real shape with their shallowness, variance and bivariance honesty, a declaration file typed from behaviour, the two beyond-strict flags run on and off, and emit erasure

## The three answers that matter most

If you prepare nothing else:

1. **"Walk me through `any` against `unknown` against `never`."** (01, the decision procedure) — six operations, three counts (5 of 6, 0 of 6, 4 of 6), each counted by running the operations individually. It is the whole boundary discipline in one matrix, and the follow-up separates a procedure from a slogan.
2. **"When does narrowing lie?"** (01, `typeof null` and the `in` guard) — `typeof null` is `"object"`, and `"val" in x` proves the key, not a usable value. Naming both lies with their survivors is the fastest everyday probe in the bank.
3. **"Trace `first([])`."** (02, inference per call site) — no candidate, so `T` settles to `never` and the return collapses to plain `undefined`. Silence is a settlement, not an error; saying that out loud is the generic-inference answer.

## Where the rest lives

| Round | Bank |
|---|---|
| The JavaScript runtime underneath | [[languages/13-javascript/interview/index|JavaScript interview prep]] |
| Frontend surface (React, browser JavaScript) | [[frontend/interview/index|Frontend interview prep]] |
| Node backend runtime and production debugging | [[backend/interview/index|Backend interview prep]] |
| Algorithms and the coding round | [[dsa/interview/index|DSA interview prep]] |
| Every interview bank | [[INTERVIEW]] |

## Related
- [[languages/14-typescript/index|TypeScript course]]
- [[languages/14-typescript/18-capstone-1-spec-parser-and-aggregator|18 — Capstone 1: Spec, Parser and Aggregator]] — build the typed programme this bank asks about
- [[languages/14-typescript/13-the-caveats-collected|13 — The Caveats Collected]] — one runnable repro per trap
- [[languages/06-python/interview/index|Python interview prep]] — the contrast: hints that never refuse a program
