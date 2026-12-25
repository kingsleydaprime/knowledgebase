# Go

## What Go is

**Go is a small, simple programming language made at Google for building servers and tools.** It is quick to learn and easy to read, even when someone else wrote the code.

A small language that made a deliberate trade: less expressiveness, in exchange for code a stranger can read at 3am during an incident. Whether that trade is worth it is the only interesting argument about Go, and you can only judge it after you've written some.

> **The one idea to take away:** Go's concurrency isn't just "goroutines are cheap." It's that **you write blocking code and it scales anyway** — no `async`/`await`, so no split between async and sync versions of every library. Java needed until version 21 to get here; Node never did. Almost everything else about Go is a cost paid for that, plus fast builds.

## By the end you'll be able to

- read and write everyday Go: zero values, slices and maps, structs, methods and interfaces;
- handle errors the Go way, with wrapping, `errors.Is` and sentinel or typed errors;
- write concurrent code with goroutines, channels, `select` and `context`, and read a race report;
- test, benchmark and profile a programme, and lay out a module;
- build `logwatch-go`, a concurrent log analyser with tests, benchmarks and a shipped binary.

## Lessons

**The language**

0. [[languages/02-go/00-introduction|00 — Introduction to Go]] — what Go is, what it is for, and the route through this subject
1. [[languages/02-go/01-installing-and-setting-up-go|01 — Installing and Setting Up Go]] — install Go on any system, record your version, set up VS Code with the Go extension, and start `menu/` with the single tool that replaces your whole build stack
2. [[languages/02-go/02-language-fundamentals|02 — Language Fundamentals]] — declarations, zero values, a stricter type system than you expect, multiple returns, `defer`, and the three control structures
3. [[languages/02-go/03-composite-types|03 — Composite Types]] — arrays, maps, structs, and **slices**, whose aliasing behaviour is the most common source of real Go bugs
4. [[languages/02-go/04-methods-and-interfaces|04 — Methods and Interfaces]] — receivers, implicit satisfaction, why interfaces are declared by the *consumer*, and the nil-interface trap

**Getting things wrong safely**

5. [[languages/02-go/05-errors|05 — Errors]] — errors as values, `%w` wrapping, `errors.Is`/`As`, sentinel vs typed, and the narrow legitimate use of `panic`

**Concurrency — the reason people choose Go**

6. [[languages/02-go/06-goroutines-and-channels|06 — Goroutines and Channels]] — the primitives, closing rules, `select`, deadlocks, and when *not* to use a channel
7. [[languages/02-go/07-concurrency-patterns|07 — Concurrency Patterns]] — `sync`, worker pools, fan-in/out, pipelines, `errgroup`, and the race detector
8. [[languages/02-go/08-context|08 — Context]] — cancellation and deadlines propagated across every API boundary, and the rules that stop it becoming a junk drawer

**The rest of the language**

9. [[languages/02-go/09-generics|09 — Generics]] — type parameters, `~` and unions, and the honest answer to when you should use them (less often than you think)
10. [[languages/02-go/10-the-standard-library|10 — The Standard Library]] — `io`, `net/http`, `encoding/json`, `time`, `slog`, and why the stdlib being sufficient is a cultural fact

**Working with it**

11. [[languages/02-go/11-testing-and-benchmarking|11 — Testing and Benchmarking]] — table-driven tests, test doubles without a mocking framework, benchmarks that don't lie, and fuzzing
12. [[languages/02-go/12-modules-and-project-layout|12 — Modules and Project Layout]] — `go.mod`, minimal version selection, and the layout argument (`pkg/` is not official)
13. [[languages/02-go/13-performance-and-runtime|13 — Performance and the Runtime]] — the G-M-P scheduler, escape analysis, the GC, and pprof

**Capstone — assemble it yourself**

14. [[languages/02-go/14-capstone-1-the-spec-and-the-parser|14 — Capstone 1: The Spec and the Parser]] — the `logwatch-go` spec written first, a CLF parser and one-pass aggregator, sample totals predicted before running
15. [[languages/02-go/15-capstone-2-concurrency-tests-and-atomic-reports|15 — Capstone 2: Concurrency, Tests and Atomic Reports]] — bounded worker-pool fetching against a local stub, a deterministic render, an atomic report, and the full test suite including a race run
16. [[languages/02-go/16-capstone-3-benchmarks-and-shipping|16 — Capstone 3: Benchmarks and Shipping]] — the stated-workload scan-vs-map benchmark pair, the representation swap behind unchanged tests, and shipping from a clean copy

**Interview bank:** [[languages/02-go/interview/index|Go — Interview Prep]] — 32 questions in three files (language & errors; concurrency & runtime; stdlib, testing & modules).

## Where the frameworks are

`languages/` teaches the language; `backend/frameworks/` teaches the frameworks:

### → **[[backend/frameworks/net-http/index|backend/frameworks/net-http/]]** — `net/http`, Chi, Gin

The stdlib case is unusually strong in Go. `net/http` is a production HTTP server, not a toy you replace, and Go 1.22's method-aware routing removed most of the remaining reason to pull in a router at all. Note 10 covers enough `net/http` to build a real service; the frameworks section covers what a router adds and when it's worth it.

## Reading Go you didn't write

Much of the tooling you already use is written in Go — Docker, Kubernetes, Terraform, Prometheus, and the [[git/23-the-github-cli-1|`gh` CLI]] are all Go. That makes it unusually easy to learn from real code:

```bash
go doc net/http.Server           # docs in the terminal
go doc -src net/http.ListenAndServe   # the actual source
```

The standard library source is famously readable and is the best available Go style guide.

## About this subject

- **Level:** beginner to advanced.
- **Sources:** cross-referenced against [roadmap.sh Go](https://roadmap.sh/golang). No real Go project sits behind these lessons yet; the first one belongs in [[project-ideas|Project Ideas]].
- **Checked:** every complete programme was compiled and run on `go1.26.10-X:nodwarf5`. Race-detector output, benchmark allocation counts and pprof figures were measured on one machine; figures that change from run to run are labelled single-run.
- **Not covered yet:** cgo and the FFI boundary; reflection beyond struct tags; gRPC and protobuf. Assembly and `unsafe` are left out on purpose.

## Related
- [[practicals/dynamically-typed-programming-language-in-go/index|A Dynamically Typed Programming Language in Go]] — use Go to build a small programming language, in four lessons
- [[backend/frameworks/net-http/index|Go Backends]] — the frameworks
- [[languages/index|Languages]] — the language/framework split rule
- [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|Runtime & Concurrency Models]] — goroutines among the alternatives
- [[languages/01-java/index|Java]] — the other language course here, and a useful contrast on nearly every decision
- [[languages/02-go/interview/index|Go Interview Prep]] — the question bank for this course
- [[project-ideas|Project Ideas]] — where the first Go project goes
