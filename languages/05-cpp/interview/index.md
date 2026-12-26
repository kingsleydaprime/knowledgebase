---
id: 135d6d13-1081-4f18-938f-a50e3f0f2946
kind: reference
---

# C++ Interview Prep

Question bank from the [[languages/05-cpp/index|C++ course]]: references, const and ownership first, then polymorphism, templates and containers, then errors, threads and the capstone build. Every programme quoted was compiled and run with g++ 16.2.1 while the course was written; the numbers below are those runs' outputs.

Format: the question, what a **strong answer covers**, a follow-up, and the **detail worth adding** that separates memorised from understood.

## Files
1. [[languages/05-cpp/interview/01-references-and-ownership|01 — References, Const and Ownership]] — the zero-overhead promise measured, mangled names read, references that cannot reseat, the copy counter, the rule of five's silent suppression, `unique_ptr` lifecycle, shared counts, and the leaked cycle
2. [[languages/05-cpp/interview/02-types-templates-and-containers|02 — Types, Templates and Containers]] — dispatch and the vptr's rent, the virtual destructor's two outputs, slicing, the diamond shared by virtual inheritance, symmetric operators, the spaceship, header/link errors, concepts against the 1,373-line error, vector growth, and the map that inserts on lookup
3. [[languages/05-cpp/interview/03-errors-threads-and-the-capstone|03 — Errors, Threads and the Capstone]] — catch order, unwinding order, `noexcept` termination, the three guarantees, `expected` against exceptions, the race's lost increments and its two exact fixes, predicate waits, CMake targets, and the stocktake report defended line by line

The capstone these questions probe is [[languages/05-cpp/17-capstone-1-the-tool-and-its-shape|17 — Capstone 1: The Tool and Its Shape]], continued in [[languages/05-cpp/18-capstone-2-aggregation-and-lookup|18 — Capstone 2: Aggregation and Lookup]] and [[languages/05-cpp/19-capstone-3-trend-fit-and-report|19 — Capstone 3: Trend Fit and Report]].

## The three answers that matter most

If you prepare nothing else:

1. **"The move that silently copied"** (01) — a destructor-only class, `std::move`, and a source that keeps its $3$ elements. It is the whole ownership model in one surprise.
2. **"1,373 lines against six"** (02) — the unconstrained sort error against the concept refusal, both measured. It separates people who recite templates from people who have debugged them.
3. **"Defend the stocktake report"** (03) — intercept $12.6000$, slope $1.6857$, day-$7$ flagged, residuals summing to zero. It is the habit this subject is built on: every number traceable to a run.

## Where the rest lives

| Topic you are chasing | Go deeper |
|---|---|
| Design patterns these lessons avoid | [[concepts/02-design-patterns/index|Design Patterns]] |
| The algorithms underneath the STL | [[dsa/01-loops-and-what-they-cost|Algorithms]] |
| The same ownership story, checked | [[languages/03-rust/03-ownership|Rust: Ownership]] |
| The same interview discipline in another language | [[languages/12-r/interview/index|R Interview Prep]] and [[languages/01-java/interview/index|Java — Interview Prep]] |

## About this bank

- **Source:** planned from the C++ course lessons 02–19 in [[languages/05-cpp/index|C++]].
- **Checked:** every programme quoted was compiled and run with g++ 16.2.1 (CMake 4.3.0 for the capstone) while the lessons were written; ThreadSanitizer and clang-tidy were not available on that machine and are labelled as such where they appear.

## Related
- [[languages/05-cpp/index|C++ course]]
- [[languages/05-cpp/19-capstone-3-trend-fit-and-report|19 — Capstone 3: Trend Fit and Report]] — the independent build these answers feed
- [[languages/projects|Projects]] — the languages project shelf
