---
id: 027834a4-1276-4493-9a54-38223b0377fc
kind: reference
---

# JavaScript — Interview Prep

Question bank from [[languages/13-javascript/index|the JavaScript course]], weighted toward what a **frontend or Node backend** role screens for: derive the conversion, trace the lookup, predict the ordering — out loud, before you run anything.

Format: the question, what a **strong answer covers**, and the **detail worth adding** that separates memorised from understood. Every code block in both files was run on Node `v26.13.1` while this bank was built (recorded with `node --version`); run the same blocks where you work against your own record, and expect version-shaped rows — lesson 16's `process.nextTick` ordering at ES-module top level, for instance — to be checked there, not assumed.

## Files
1. [[languages/13-javascript/interview/01-the-language-round|01 — The Language Round]] — the screening round: `==`/`===` derivation, truthiness, NaN and $0.1 + 0.2$, hoisting and the TDZ, the closure-in-a-loop, `this` and extraction loss, prototype lookup traces, `instanceof` failures, classes-as-sugar honesty, destructuring aliasing, and holes with the string-default sort
2. [[languages/13-javascript/interview/02-async-runtime-and-modules|02 — Async, Runtime and Modules]] — the ordering round: fresh event-loop puzzles traced then run, starvation, combinator choice, sequential awaits, the unhandled-rejection exit, async error propagation, ESM vs CJS live bindings, top-level `await`, engine honesty, and single-threaded scaling

## The three answers that matter most

If you prepare nothing else:

1. **"Derive `==` live."** (01, == vs ===) — the five-step ladder, the broken chain `"" == 0`, `0 == "0"`, yet `"" != "0"`, and `null` equal only to `undefined`. It is the whole language model in one derivation, and the follow-up ("why ban it if it's predictable?") separates derivation from memorisation.
2. **"Trace the event-loop puzzles."** (02, Event-loop ordering puzzles) — stack, drain microtasks to empty (new entries join the tail), one macrotask, drain again; plus `await` as a queued microtask after a synchronous run to the first `await`. Predict first, run second — that order *is* the answer.
3. **"What happens to `this` when a method is extracted?"** (01, this, and losing it) — strict-mode `undefined`, the `TypeError`, and the two repairs (`call`, `bind`) named without prompting. The fastest everyday probe in the bank.

## Where the rest lives

| Round | Bank |
|---|---|
| TypeScript layer over this runtime | [[languages/14-typescript/index|TypeScript]] |
| Frontend surface (React, browser JavaScript) | [[frontend/interview/index|Frontend interview prep]] |
| Node backend runtime and production debugging | [[backend/interview/index|Backend interview prep]] |
| Algorithms and the coding round | [[dsa/interview/index|DSA interview prep]] |

## Related
- [[languages/13-javascript/index|JavaScript course]]
- [[languages/13-javascript/24-capstone-1-spec-parser-and-aggregator|24 — Capstone 1: Spec, Parser and Aggregator]] — build the programme this bank asks about
- [[languages/13-javascript/21-the-caveats-collected|21 — The Caveats Collected]] — one runnable repro per trap
- [[languages/06-python/interview/index|Python interview prep]] — the contrast: one data model, different gotchas
