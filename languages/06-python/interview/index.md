---
id: cb6eeb54-8396-459a-8139-e82401522f5f
kind: reference
---

# Python — Interview Prep

From [[languages/06-python/index|the Python course]]. **Python interviews test the data model and the gotchas, not syntax** — and the questions cluster tightly, because the same handful of behaviours account for most real Python bugs.

## Files
1. [[languages/06-python/interview/01-the-python-round|01 — The Python Round]] — mutable defaults, `is` vs `==`, the GIL, generators, decorators, EAFP, type hints, why it's slow, dataclasses, chaining, circular imports, regex and atomic writes
2. [[languages/06-python/interview/02-concurrency-and-runtime|02 — Concurrency and the Runtime]] — **the measurement round**: choosing threads/processes/asyncio, sequential awaits, TaskGroup failure, bounded fan-out, the blocking call, free-threading honesty, profiling and `__slots__`
3. [[languages/06-python/interview/03-typing-files-and-tooling|03 — Typing, Files and Tooling]] — annotations ignored at runtime, Protocol vs ABC, narrowing, `Any`, pytest naming, coverage honesty, encoding defaults, `secrets`, `src/` layout and packaging

## The three answers that matter most

If you prepare nothing else:

1. **"Walk me through the mutable default."** (01, The mutable default argument) — it's the data model in one question, and the follow-up ("is it a wart, or does it follow from `def` building a function object?") is where memorised gotchas come apart.
2. **"Threads, processes or asyncio — how do you choose?"** (02, Threads, processes or asyncio?) — tests whether you choose from a measurement (computing versus waiting, with numbers) or from a slogan.
3. **"What do type hints actually do?"** (01/03, What type hints do / Annotations are ignored at runtime) — the fastest way to find out whether someone knows the runtime/checker split, and why boundary validation is still on them.

## What this round is actually testing

**Whether you understand that names bind to objects.** Nearly every question above resolves to that one fact: the mutable default, the aliasing surprise, `is` vs `==`, why `global` behaves as it does. A candidate who has the model answers all of them; one who memorised the gotchas answers each in isolation and comes apart on the follow-up.

**The tell:** ask *why* the mutable default happens. "Because the default is evaluated once at definition" is correct. "Because `def` is an executable statement that builds a function object, and the default becomes an attribute of it" is the one that shows the model.

## Where the rest lives

| Round | Bank |
|---|---|
| Frameworks (FastAPI/Django/Flask) | [[backend/frameworks/index\|backend/frameworks/]] |
| Data stack (NumPy/pandas) | [[machine-learning/02-python-and-data-tools/index\|Machine Learning]] |
| Algorithms | [[dsa/interview/index\|DSA interview prep]] |
| API/auth/testing, stack-agnostic | [[concepts/interview/index\|Concepts]] |

## Related
- [[languages/06-python/18-practice-exercises|18 — Practice exercises]] — **do these before the interview**; every question above is reproducible in a REPL
- [[INTERVIEW|Interview Prep Index]]
