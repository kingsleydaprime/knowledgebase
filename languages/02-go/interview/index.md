---
id: c8a7a21d-5b08-4270-a87a-14720e40fd6d
kind: reference
---

# Go — Interview Prep

Question bank from [[languages/02-go/index|the Go course]], weighted toward what a **backend / systems** role screens for in Go specifically: predict the zero value, trace the slice header, explain the nil-interface pair, then read a race report and a `GOMAXPROCS` answer out loud.

Format: the question, what a **strong answer covers**, and the **detail worth adding** that separates memorised from understood.

## Files
1. [[languages/02-go/interview/01-language-and-errors|01 — Language & Errors]] — the screening round: zero values against the nil-map write panic, `iota` matured into a `String()` enum, slice headers with measured growth ($2, 2, 4, 4, 8$ from a cap-$2$ start) and the aliasing trap ending `[1 99 3 100 5]`, randomised map iteration, receivers and promotion, the typed-nil interface trap, consumer-declared interfaces, `%w` chains with `Is` against `==` on `sql.ErrNoRows`, sentinel against typed errors, `panic`/`recover` by goroutine, and `defer` LIFO with named returns.
2. [[languages/02-go/interview/02-concurrency-and-runtime|02 — Concurrency & Runtime]] — **the measurement round**: who closes, `select` fairness ($8$/$12$ over $20$ picks in the recorded run), the all-asleep deadlock fatal error, a race report read line by line, worker pools and fan-in closing, context propagation down a tree and the `WithValue` junk drawer, the cgroup-corrected `GOMAXPROCS` answer in both its forms, G-M-P modelled where not measured, and blocking code scaling without async colouring.
3. [[languages/02-go/interview/03-stdlib-testing-and-modules|03 — Stdlib, Testing & Modules]] — table-driven tests, fakes and `httptest` doubles, benchmarks read allocation-first (three recorded `-benchmem` runs of the capstone workload), bounded fuzzing, including the invariant the fuzzer proved wrong, minimal version selection, the `pkg/`-is-not-official layout argument, stdlib sufficiency for `net/http`, `slog`/JSON choices, and escape analysis proven from `-gcflags='-m'` lines.

## The three answers that matter most

If you prepare nothing else:

1. **"Why is `err != nil` true when nothing failed?"** (01, The nil-interface trap) — a typed nil packed into an interface is the fastest probe in the bank: both halves of the pair, or memorised gotcha, separates in one follow-up.
2. **"Read this race report."** (02, Reading a race detector report) — two stacks on one address, a lost-increment total, and what a clean `-race` run does not prove. It is the concurrency round in one question.
3. **"Go ignores your container limit. Set `GOMAXPROCS` by hand, right?"** (02, GOMAXPROCS in containers, corrected) — the trap is version-dependent now: quote both forms (current quota-aware default, host-count fallback at language version $1.24$ and below) and the condition that selects each.

## Where the rest lives

| Round | Bank |
|---|---|
| JavaScript underneath the same service | [[languages/13-javascript/interview/index|JavaScript interview prep]] |
| TypeScript type layer | [[languages/14-typescript/interview/index|TypeScript interview prep]] |
| Python contrast round | [[languages/06-python/interview/index|Python interview prep]] |
| Backend runtime and production debugging | [[backend/interview/index|Backend interview prep]] |
| Algorithms and the coding round | [[dsa/interview/index|DSA interview prep]] |
| Every interview bank | [[INTERVIEW]] |
| Go backends (net/http, Chi, Gin) | [[backend/frameworks/net-http/index|Go frameworks]] |

## Where the rest of this course lives
- [[languages/02-go/14-capstone-1-the-spec-and-the-parser|14 — Capstone 1]] — build logwatch-go: the programme files 02–03 quote
- [[languages/02-go/13-performance-and-runtime|13 — Performance and the Runtime]] — G-M-P, escape lines, the measured optimisation pass
- [[languages/02-go/index|Go course]] — the lesson list and what is not covered yet (cgo, reflection, assembly)

## About this bank

- **Checked:** every code block was run with `go1.26.10-X:nodwarf5 linux/amd64`, standard library only. Race-report addresses, map iteration orders, benchmark nanoseconds and the deadlock stack change from run to run and are labelled trimmed or per-run; allocation counts and orderings hold on any machine.
- **No production stories:** there is no real Go project behind this bank yet, so the answers are built from the course's own runs.

## Related
- [[languages/02-go/index|Go course]]
- [[languages/01-java/interview/index|Java interview prep]] — virtual threads against goroutines, the contrast file 02 leans on
- [[INTERVIEW|Interview Prep Index]]
