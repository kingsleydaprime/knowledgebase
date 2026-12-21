---
id: 994b3d1b-1e4e-40e2-bf12-e3cf7f6de38e
---

# TypeScript

## What TypeScript is

**TypeScript is JavaScript with a checker that refuses programs whose values do not match their promised shapes, before anything runs.** The JavaScript underneath stays exactly as [[languages/13-javascript/index|JavaScript]] teaches it. What changes is where mistakes are found: at compile time, at the desk, instead of in production.

This subject assumes that JavaScript course and never re-teaches it. Every lesson here is about the labels, what the checker proves from them, and — stated plainly, with repros — what it cannot prove. The checker earns its keep at function boundaries, object shapes, unions, and the edges where data enters. Its blind spots are collected in lesson 13 rather than whispered along the way.

## By the end you'll be able to

- predict what the checker infers, widens and refuses, before compiling;
- type functions, objects, unions and classes so every call site is checked;
- narrow unions safely, including the guards that lie;
- trace generic inference call by call, empty calls included;
- build utility, mapped and conditional types from their mechanisms;
- run the strictness flags deliberately and test typed code on its emitted JavaScript;
- state, caveat by caveat, exactly what a green compile does not prove;
- assemble `logwatch-ts` — a typed CLI built, tested and measured end to end in the capstone.

## Lessons

Lessons 00–08 are the working core and are worth reading in order. Lessons 09–12 are the type-level machinery. Lesson 13 collects every caveat with a repro, and assumes the rest. Lessons 14–15 take the checker to the boundary with untyped code and to the toolchain. Lessons 16–17 are the reps, then their solutions worked line by line. Lessons 18–20 are the capstone: one typed programme, `logwatch-ts`, assembled independently from the mechanisms those lessons taught.

0. [[languages/14-typescript/00-introduction|00 — Introduction to TypeScript]] — what the checker adds, what emit erases, and the route through the subject
1. [[languages/14-typescript/01-installing-and-setting-up-typescript|01 — Installing and Setting Up TypeScript]] — Node, the local compiler install, a strict `tsconfig.json`, and a first compile
2. [[languages/14-typescript/02-why-types-what-ts-adds|02 — Why Types: What TypeScript Adds]] — wrong-kind values, missing properties, impossible claims, and the boundary the checker cannot see past
3. [[languages/14-typescript/03-basic-types-and-inference|03 — Basic Types and Inference]] — primitives, literal types, widening line by line, and `as const`
4. [[languages/14-typescript/04-functions-typing|04 — Typing Functions]] — parameters and return promises, optional against nullable, rest arguments, and overloads
5. [[languages/14-typescript/05-objects-interfaces-and-type-aliases|05 — Objects, Interfaces and Type Aliases]] — structural typing, width subtyping, the fresh-literal excess check, and `satisfies` against `as`
6. [[languages/14-typescript/06-unions-literals-and-null|06 — Unions, Literals and Null]] — literal unions, discriminated shapes, strict null checks, and `any` against `unknown` against `never` by permitted operations
7. [[languages/14-typescript/07-narrowing-and-control-flow|07 — Narrowing and Control Flow]] — typeof, tag, `in`, `Array.isArray` and predicate guards, plus the guards that lie
8. [[languages/14-typescript/08-arrays-tuples-and-enums|08 — Arrays, Tuples and Enums]] — array and readonly contracts, the tuple push-through, labelled tuples, and enums decided against literal unions
9. [[languages/14-typescript/09-generics|09 — Generics]] — type parameters traced through inference candidates, constraints, defaults, and the empty call settled to `never`
10. [[languages/14-typescript/10-classes-typing|10 — Classes, Typed]] — fields and parameter properties, `implements`, and the private-field nominal island
11. [[languages/14-typescript/11-utility-types-and-mapped-types|11 — Utility Types and Mapped Types]] — Partial, Required, Readonly, Pick, Omit and Record built by hand as mapped types, shallowness included
12. [[languages/14-typescript/12-conditional-types-and-infer|12 — Conditional Types and infer]] — pattern-settled type variables, distribution over unions, and NonNullable by hand
13. [[languages/14-typescript/13-the-caveats-collected|13 — The Caveats, Collected]] — every caveat of the subject re-run with its repro and its defence: erasure, assertions, bivariance, lying guards, tuple push, enum leaks, flag-gated reads
14. [[languages/14-typescript/14-modules-types-and-declaration-files|14 — Modules, Types and Declaration Files]] — typing an untyped JavaScript helper side-by-side, ambient claims, and `import type`
15. [[languages/14-typescript/15-tooling-emit-and-testing|15 — Tooling, Emit and Testing]] — check-only against emit, `noUncheckedIndexedAccess` and `exactOptionalPropertyTypes`, and `node:test` suites compiled then run
16. [[languages/14-typescript/16-practice-exercises|16 — Practice Exercises]] — prediction, repair and design exercises with scored prediction sheets
17. [[languages/14-typescript/17-practice-exercises-solutions|17 — Practice Exercises: Solutions]] — every exercise worked, misses routed to their parent lessons
18. [[languages/14-typescript/18-capstone-1-spec-parser-and-aggregator|18 — Capstone 1: Spec, Parser and Aggregator]] — the spec written first, a CLF parser returning a discriminated `ParsedLine` union, one-pass aggregation, and an interim command under the flagged strict compile
19. [[languages/14-typescript/19-capstone-2-bounded-fetch-and-atomic-report|19 — Capstone 2: Bounded Fetch and Atomic Report]] — a generic `mapBounded<T, R>` over a local stub with discriminated fetch summaries, the atomic temp-sync-rename report, and a typed ten-test suite on the emitted JavaScript
20. [[languages/14-typescript/20-capstone-3-tests-timing-and-shipping|20 — Capstone 3: Tests, Timing and Shipping]] — measured before and after: the `Set` swap with tests unchanged, sequential against bounded(3) stated as a measured inequality, and a clean-copy ship

**Then the reps:** predict before compiling on every exercise in 16, and let 17 score the sheets. A miss is calibration information, not failure. **Then the capstone:** build `logwatch-ts` in 18–20 without copying the mechanisms back out of their lessons first. **Then the interview bank:** [[languages/14-typescript/interview/index|TypeScript interview prep]] — types and narrowing, then generics and advanced, each question linked to the lesson that teaches it.

## The project

One project grows through the subject: `menu-card`, a small typed menu program. It ends with eight files: `package.json`, `tsconfig.json`, `src/menu.ts`, `src/prices.ts`, `src/orders.ts`, `src/legacy.d.ts`, `src/legacy.js`, and `tests/prices.test.ts`. The one JavaScript helper is deliberate: it is the boundary lesson 14 types with a declaration file, and the place where the checker trusts a label instead of a proof.

![The course project map showing eight files at the end of the subject: a package file and a configuration file, four source files, an untyped helper with its declaration file, and one test file.](images/ts-project-map.svg)

The capstone lessons 18–20 then assemble those mechanisms independently into a second programme, `logwatch-ts` — the JavaScript capstone's spec (CLF log parse → aggregate → bounded concurrent fetch against a local stub → atomic report) rebuilt typed end to end. The `menu-card` spine taught each mechanism on code the learner already owned; the capstone proves by independent assembly that they compose into one programme with a spec, a typed test suite, and measured timings.

## The things worth carrying

1. **The checker proves labels agree; it never proves reality does.** Boundaries arrive as `unknown` and earn their types by narrowing → [[languages/14-typescript/06-unions-literals-and-null|06]]
2. **Widening follows mutability.** `let` widens, `const` keeps literals, properties widen, `as const` fixes → [[languages/14-typescript/03-basic-types-and-inference|03]]
3. **Width subtyping passes variables; the excess check audits fresh literals.** Same object, opposite verdicts, on purpose → [[languages/14-typescript/05-objects-interfaces-and-type-aliases|05]]
4. **`satisfies` verifies and preserves; annotation replaces; `as` trusts.** Three verbs, choose deliberately → [[languages/14-typescript/05-objects-interfaces-and-type-aliases|05]]
5. **`any` permits five of six probed operations, `unknown` permits none, `never` permits four.** Permission is the distinction → [[languages/14-typescript/06-unions-literals-and-null|06]]
6. **typeof null is object, and `in` proves keys, not values.** The lying guards, named with survivors → [[languages/14-typescript/07-narrowing-and-control-flow|07]]
7. **Tuples bind reads, not `push`.** Declared-kind pushes grow the runtime array past the declared length → [[languages/14-typescript/08-arrays-tuples-and-enums|08]]
8. **Numeric enums leak number variables; literal unions admit exactly their members.** Closed data sets take the union → [[languages/14-typescript/08-arrays-tuples-and-enums|08]]
9. **Inference silence settles type parameters to `never`.** `first([])` returns plain `undefined` → [[languages/14-typescript/09-generics|09]]
10. **Private fields are the nominal island.** Everywhere else, shapes match structurally → [[languages/14-typescript/10-classes-typing|10]]
11. **Utility types are one mapped clause each, and all of them are shallow.** Depth is applied level by level, deliberately → [[languages/14-typescript/11-utility-types-and-mapped-types|11]]
12. **Distribution judges naked parameters member by member.** One pair of brackets switches it off → [[languages/14-typescript/12-conditional-types-and-infer|12]]
13. **Two strictness flags are opt-in promises.** Indexed reads and exact optionality exist only when switched on → [[languages/14-typescript/15-tooling-emit-and-testing|15]]
14. **Declaration files are defended claims about unseen code.** Write them from behaviour, test them at run time → [[languages/14-typescript/14-modules-types-and-declaration-files|14]]
15. **The capstone assembles it.** Guarded boundaries, discriminated unions, generic bounded fetching and a flagged compile, measured as inequalities → [[languages/14-typescript/18-capstone-1-spec-parser-and-aggregator|18]]

## Where this connects

- [[languages/13-javascript/02-values-types-and-typeof|02 — Values, Types and typeof]] — the dynamic values the checker labels, typeof wart included.
- [[languages/13-javascript/04-operators-coercion-and-equality|04 — Operators, Coercion and Equality]] — the silent cooperation unannotated mistakes hide behind.
- [[languages/13-javascript/09-functions-scope-and-closures|09 — Functions, Scope and Closures]] — the functions lesson 04 annotates.
- [[languages/13-javascript/10-this-and-arrow-functions|10 — This and Arrow Functions]] — arrow values behind the bivariance caveat.
- [[languages/13-javascript/11-prototypes-and-inheritance|11 — Prototypes and Inheritance]] — the runtime classes lesson 10 types.
- [[languages/13-javascript/15-modules-esm-and-cjs|15 — Modules, ESM and CJS]] — the module runtime declaration files describe.
- [[languages/13-javascript/16-the-event-loop|16 — The Event Loop]] — the runtime driving emitted output and tests.
- [[languages/13-javascript/17-promises-and-async-await|17 — Promises and Async/Await]] — async code the test suites await.
- [[languages/06-python/08-typing-and-type-hints|08 — Typing and Type Hints]] — gradual typing from the Python side, where hints never refuse a program.

## About this subject

- **Level:** intermediate to advanced. Read the [[languages/13-javascript/index|JavaScript]] subject first.
- **Sources:** the TypeScript Handbook; terms are the Handbook's.
- **Checked:** every compiles-or-refused claim comes from a real run of `tsc` 5.9.3 under Node v26.13.1, mostly with `--strict --target es2022 --module esnext --moduleResolution bundler --noEmit --skipLibCheck`. `noUncheckedIndexedAccess` and `exactOptionalPropertyTypes` were run both ways: with the flags on they refused exactly the lines their lessons predict. `logwatch-ts` was built under strict plus both flags, its ten `node:test` cases passed on the emitted JavaScript, and its timings were 433 ms sequential against 149 ms bounded fetching, and 278 ms list-scan against 17 ms `Set` aggregation. Every error code in the interview bank comes from the same compiler. A newer compiler may word an error differently while giving the same verdict. Vitest and `tsx` are named in lesson 15 but were not run.
- **Not covered yet:** project references, declaration emit at library scale, recursive conditional types beyond one level, and checker performance on large codebases.

## Try it yourself

1. **Run the `menu-card` project end to end on a second machine** with only lesson 01's steps, and diff every error message against the lessons. Expect some wording to differ.
2. **Adopt the flagged settings on a real older codebase** and count the refusals per flag. Lesson 15 predicts the categories; the count is the argument.
3. **Write one recursive conditional type with a test at each level.** Lesson 12 stops at one level of distribution; depth is the next exercise.
4. **Type one published untyped package with a hand-written stub**, then check the stub against its runtime with tests. Lesson 14's boundary work, practised at library scale.

## Related

- [[languages/index|languages/]] — every language course, and which language suits which work.
- [[languages/13-javascript/index|JavaScript]] — the runtime underneath every lesson here.
- [[languages/06-python/08-typing-and-type-hints|08 — Typing and Type Hints]] — the same annotations where no compiler refuses.
