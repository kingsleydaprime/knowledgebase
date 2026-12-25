---
id: 6feb4a46-caea-42d3-b6fe-61943337f65b
---

# Capstone 3: Profiling, Polish and Shipping

**Logwatch is finished in this lesson: profiled on a workload big enough to feel, fixed where the profile points with the before-and-after measured, documented in a README, and shipped as a small standard-library programme with its test suite green.**

## Before you start
<!-- bite: 59500c34-07e7-4aa3-80ef-57dc9585c102 -->

You should be able to name the ordered fix list (algorithm, then I/O, then built-ins/cache/vectorise, measuring between) from [[languages/06-python/14-performance-and-the-runtime|14 — Performance and the Runtime]], have a green suite worth refactoring against from [[languages/06-python/21-capstone-2-concurrency-tests-and-atomic-reports|21 — Capstone 2]], and state logwatch's help surface (`--url`, `--out`, `--limit`, `--timeout`) from that lesson's command.

After this lesson you will be able to:

1. Profile the aggregator on a $30{,}000$-entry workload and name the function and line that own the time, from `cProfile` output.
2. Replace the list scan with a set, and quote the before/after pair measured on this machine.
3. Prove the optimisation changed nothing observable: the same $13$ tests pass, and the sample report is byte-identical.
4. Ship logwatch with a README and a clean `--help`, and say honestly what shipping-as-a-publisher would still add.

Study route: write the profiling script in Step 1 and predict its winner before running; Step 2 is the one-line-concept fix plus the re-measure; Steps 3–4 are polish and shipping. Stop conditions are the Done-whens — do not skip the second measurement to save the minute it takes.

## What shipping means here
<!-- bite: 78581691-be67-440f-bc52-90a6344530e0 -->

A programme that runs on your machine, in your folder, is a demo. What turns it into an artefact somebody else can run? Three things this lesson adds: evidence it is fast enough where it was slow (measured, not claimed), documentation a stranger can follow without you in the room, and a help surface that tells the truth. Packaging logwatch for strangers to `pip install` from an index is the publisher half of that story — named honestly at the end as the remaining step, not quietly implied. The learner side — run it anywhere with `python -m logwatch`, tests included — is finished here.

## Think of it like this
<!-- bite: 2b67b3fd-8fbf-4244-851a-03ea35fc48f9 -->

Think of a market stall that works. The owner knows the queue forms at her scale because customers ahead of you each check a long paper list for their name. She does not buy a faster chair. She rewrites the list as a set of name cards in a box: checking a name is now one reach, whoever is ahead of you. Then she hangs a small sign — what the stall sells, when, what things cost — and the stall is *finished*, in the only sense that matters: strangers can use it without asking her anything.

**Where the analogy stops working.** The stall's improvement is judged by the queue getting shorter this morning; the programme's must be judged by a measurement recorded before and after, on a workload stated in numbers, with the answers proven unchanged by the test suite. "Feels faster" is the stall; "0.44s to 0.02s, 13 tests green" is the programme.

## Where we stopped
<!-- bite: d536f420-5bf2-43be-97db-b40f3388b218 -->

Logwatch is complete by its spec: `parser.py`, `aggregate.py` (list-scan unique IPs), `fetch.py`, `report.py`, the full `__main__.py`, `SPEC.md`, and four test files with $13$ tests passing. The sample log ($8$ lines) cannot feel the aggregator's flaw: with $3$ unique IPs the list scan checks at most $3$ names per line. A real access log — tens of thousands of lines, thousands of IPs — feels it immediately. This lesson first makes that workload, profiles against it, and only then touches the code.

## Terms used in this lesson
<!-- bite: aa4079f9-155b-4edc-8b83-b3c3a7d9bc43 -->

1. **Profile**: A measured breakdown of where time went — here `cProfile`'s per-function totals. The profile is evidence; the fix follows it, never precedes it.
2. **Hot path**: The code the workload spends its time in. On the big workload the hot path is the unique-IP membership check inside `summarise`.
3. **Before/after pair**: Two measurements of the same workload before and after one change, everything else held still. One number is an anecdote; a pair is a claim.
4. **Membership cost**: What `ip in seen` costs: a list pays a scan from the front (worse as the list grows); a set pays one hash probe, independent of how many IPs came before.
5. **Shipped (here)**: Runnable by a stranger from the folder, documented by README and `--help`, tested by its suite. Publishing a distribution to an index is the separately-named publisher step (interview file 03, the packaging question).
## Terms used in this lesson: reading the output
<!-- bite: 99c866db-19c9-40bb-9c32-eaf37dda880c -->

6. **`tottime`**: A function's own time excluding calls it makes. The largest `tottime` owns the seconds; `cumtime` (with callees) tells you who to blame for calls.
7. **Workload**: The stated input the numbers belong to — here $30{,}000$ entries over $3{,}000$ unique IPs. Timings without a workload are weather reports without a city.

## Step 1: Build the workload that can feel the flaw
<!-- bite: 1e38f985-aebe-4db4-81c1-afe549562443 -->

Create `profile_aggregate.py` at the `python-course/` root. It builds $30{,}000$ entries cycling through $3{,}000$ unique IPs — enough distinct IPs that the list scan averages about $1{,}500$ comparisons per new-shape lookup — times one `summarise` pass, and prints the result. Predict before running: which line owns the time?

```python
"""Profile the aggregator on a workload big enough to feel the list scan."""

import time

from logwatch.aggregate import summarise
from logwatch.parser import LogEntry

entries = [
    LogEntry(
        ip=f"10.0.{(i % 3000) // 256}.{(i % 3000) % 256}",
        timestamp="t",
        method="GET",
        path="/index.html",
        status=200,
        nbytes=100,
    )
    for i in range(30_000)
]

start = time.perf_counter()
summary = summarise(iter(entries))
print(f"valid={summary.total} unique={summary.unique_ips} "
      f"elapsed={time.perf_counter() - start:.3f}s")
```

**Done when** the script exists and your written prediction names the membership line in `summarise` — the `if entry.ip not in seen` check — as the predicted owner of the time.

## Step 1: Profile first, then the stopwatch agrees
<!-- bite: 4067acb4-ed7f-4f44-81c1-afe549562443 -->

Run it, then profile it. Your machine's digits will differ; the ordering and the owner will not:

```bash
python profile_aggregate.py
python -m cProfile -s tottime profile_aggregate.py | head -n 12
```

Here (Python 3.14.10): the stopwatch printed `valid=30000 unique=3000 elapsed=0.435s` on one run (later repeats under load read $0.53$s–$0.56$s — same shape, machine-dependent digits), and `cProfile` put `summarise` first by a wide margin:

```text
   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.530    0.530    0.530    0.530 aggregate.py:36(summarise)
        1    0.046    0.046    0.630    0.630 profile_aggregate.py:1(<module>)
    30000    0.042    0.042    0.042    0.042 <string>:2(__init__)
```

One function owns essentially the whole profile, and inside it the only super-linear work is the list membership scan: each new IP is compared against every IP already seen, so the pass costs roughly the square of the unique count in comparisons. This is [[languages/06-python/14-performance-and-the-runtime|lesson 14]]'s stage 1 in miniature — fix the algorithm (list → set) before reaching for anything cleverer, and note what the profile does *not* accuse: parsing is absent (entries are built directly), the counters are innocent.

**Done when** your `cProfile` output names `summarise` first by `tottime` and you can say which single line inside it the set swap will replace.

## Step 2: The fix — a set for membership, nothing else moves
<!-- bite: 22a1693f-e276-4083-8ed4-ad545206dcca -->

Replace `logwatch/aggregate.py` with the version below. The change is exactly the membership structure: `unique_ips_seen` becomes a `set`, the scan-and-append becomes `add`, and every counter, class and ordering rule is untouched:

```python
"""Aggregate parsed log entries into a summary.

``summarise`` consumes any iterable of entries (``None`` marks a malformed
line) in one pass. Unique IPs live in a set: membership is the hot path,
and the profiling lesson measured the list-scan version this replaced.
"""

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field

from logwatch.parser import LogEntry


@dataclass
class Summary:
    """Running totals over a set of log files."""

    total: int = 0
    malformed: int = 0
    bytes_total: int = 0
    by_status_class: Counter[str] = field(default_factory=Counter)
    by_path: Counter[str] = field(default_factory=Counter)
    unique_ips_seen: set[str] = field(default_factory=set)

    @property
    def unique_ips(self) -> int:
        return len(self.unique_ips_seen)

    def top_paths(self, limit: int = 5) -> list[tuple[str, int]]:
        """Most-requested paths, ties broken by path so output is stable."""
        ranked = sorted(self.by_path.items(), key=lambda item: (-item[1], item[0]))
        return ranked[:limit]


def summarise(entries: Iterable[LogEntry | None]) -> Summary:
    """Fold entries into a ``Summary`` in a single streaming pass."""
    summary = Summary()
    seen: set[str] = summary.unique_ips_seen
    for entry in entries:
        if entry is None:
            summary.malformed += 1
            continue
        summary.total += 1
        summary.bytes_total += entry.nbytes
        summary.by_status_class[f"{entry.status // 100}xx"] += 1
        summary.by_path[entry.path] += 1
        seen.add(entry.ip)
    return summary
```

**Done when** the file is replaced and a diff against the old version shows only the set type, the `add` line, and the docstring sentence — no counter logic moved.

## Step 2: Measure again — the pair, and the unchanged answers
<!-- bite: 19e1f7a2-1227-44f2-80d7-06369fa287f7 -->

Same script, same workload, second measurement:

```bash
python profile_aggregate.py
python -m pytest tests -q
python -m logwatch data/sample.log --out report.txt
```

Here the profile script printed `valid=30000 unique=3000 elapsed=0.024s` — against the list scan's $0.435$s first run ($0.53$s–$0.56$s under load), a $18$–$23\times$ pair on this machine's runs. The answers did not move: $30{,}000$ valid, $3{,}000$ unique, sample totals unchanged ($7$ valid, $8063$ bytes), and the suite still reads `13 passed`. That triple — faster, same answers, suite green — is the whole optimisation claim, and each leg is one command you just ran.

**Done when** your second run is at least an order of magnitude under your first, `pytest` reads $13$ passed, and the sample report's totals match [[languages/06-python/20-capstone-1-the-spec-and-the-parser|lesson 20]]'s exactly.

## Seeing the pair drawn
<!-- bite: 8f826494-8dad-42e8-a03f-962837c29a20 -->

The before/after pair as bars. The diagram script re-runs this lesson's workload on every regeneration, asserts the set version wins by a wide margin, and draws the seconds of the run that drew it — so the picture is a fresh measurement each time, labelled as such.

![Before and after bars for the aggregator fix: the list-scan version of summarise takes well over four tenths of a second over thirty thousand entries with three thousand unique IPs, while the set version takes a few hundredths of a second, with both totals and unique counts identical — seconds labelled from the run that drew the picture on this machine](images/py-capstone-profile.svg)

Modelled versus measured, honestly: the bar *lengths* are each regeneration's measured seconds (they will differ from yours and from each run's neighbour); the *ordering* and the identical totals are the asserted claim. That is the same labelling [[languages/06-python/12-concurrency-and-the-gil|lesson 12]] and [[languages/06-python/14-performance-and-the-runtime|lesson 14]] use for their timing pictures.

## Step 3: Polish — the README a stranger can follow
<!-- bite: f9df7703-7bfc-41cb-b659-13f440a7f9bc -->

Create `logwatch/README.md`. It states what the programme does, shows the one command that matters, names every flag's default, and tells a stranger how to test it — including the honest dependency line (pytest is test-only; the programme is standard-library only):

```markdown
# logwatch

Reads web access logs (Common Log Format), aggregates them, optionally
fetches a summary of URLs you name, and writes a report atomically.

## Run

    python -m logwatch data/sample.log \
        --url http://127.0.0.1:8000/health \
        --out report.txt

- `logs` — one or more CLF access-log files (required, UTF-8).
- `--url URL` — summarise this URL; repeat for several. Fetches run
  concurrently, at most `--limit` in flight, each with `--timeout`.
- `--out PATH` — report path, written atomically (default `report.txt`).
- Malformed log lines are counted, never fatal. An HTTP error status is
  reported as that status; only a failed fetch becomes an `ERROR` line.

## Test

    python -m pytest tests -q

The suite (13 tests) covers the parser, aggregator, report writer and
fetcher against a local stub server — no external network needed.
Requires Python 3.11+ and pytest (test-only dependency; the programme
itself uses only the standard library).

## Layout

- `parser.py` — CLF pattern (`fullmatch`), `LogEntry`, streaming `parse_file`.
- `aggregate.py` — one-pass `Summary` (totals, status classes, top paths, unique IPs).
- `fetch.py` — bounded concurrent URL summaries (`TaskGroup`, semaphore, timeout).
- `report.py` — deterministic rendering and atomic writing (temp + fsync + replace).
- `__main__.py` — the command line (`argparse`, one `asyncio.run`, atomic out).
- `SPEC.md` — the written contract this package was built against.
```

And check the help surface a stranger meets first — it printed here:

```bash
python -m logwatch --help
```

```text
usage: logwatch [-h] [--url URL] [--out OUT] [--limit LIMIT]
                [--timeout TIMEOUT]
                logs [logs ...]

Summarise access logs, fetch URL summaries, write a report.
```

**Done when** the README exists with run, test and layout sections, and `--help` exits $0$ showing all four flags with the defaults from the spec.

## Step 4: Ship it — run it from a clean copy
<!-- bite: 001bb894-057a-4b45-96e8-3aabc43905bb -->

The shipping test is boring on purpose: copy `logwatch/`, `tests/`, `data/` and `profile_aggregate.py` into a fresh folder (no `.venv`, no earlier lessons' files except the shared `pyproject.toml` tool sections if you keep them), then from that folder:

```bash
python -m logwatch data/sample.log --out report.txt
python -m pytest tests -q
python profile_aggregate.py
```

All three run on the standard library plus pytest alone — that is the shipped artefact. What shipping-as-a-*publisher* would still add (a build backend, a wheel and sdist, an index upload with credentials kept out of the repo) is interview file 03's packaging question, named there as a gap this course reports but does not build. Logwatch as a *user-runnable* programme is complete; claiming more would be the finished-looking-is-not-finished failure the standard warns against.

**Done when** a clean copy runs the command, passes the suite, and re-measures the fast aggregator — with no file outside the copied set required.

## The Python in this lesson
<!-- bite: c3932c2e-ea54-48e8-8565-7909b21649b9 -->

1. **Profile to `tottime`**: `python -m cProfile -s tottime` ranked `summarise` first at $0.530$s of a $0.630$s profile — the function owning the time named itself, no guessing.
2. **Algorithm before micro-optimisation**: list membership is $O(u)$ per check ($u$ uniques so far); the set makes it one hash probe. Measured pair on $30{,}000$ entries / $3{,}000$ uniques: about $0.44$s (first run; $0.53$s–$0.56$s loaded) against $0.024$s — $18$–$23\times$ on this machine.
3. **Behaviour locked by tests**: the $13$-test suite written in [[languages/06-python/21-capstone-2-concurrency-tests-and-atomic-reports|lesson 21]] passed unchanged against the swapped internals, and the sample totals are identical — the optimisation is proven to be *only* a speed change.
4. **Clean-copy shipping**: standard library at runtime (`re`, `asyncio`, `urllib`, `tempfile`), pytest test-only; `python -m logwatch` and `--help` are the whole install story for a user.
5. **Honest labels carried through**: timing pictures re-measure per regeneration and say so; the publisher half is named as a gap, not implied.

## Common pitfalls and traps
<!-- bite: 837713cf-fec3-4b7a-ba0a-1b80d61aa6ec -->

1. **Optimising before profiling.** The slow line was findable by reading, but the *order* (measure, fix, measure) is what makes the claim checkable — and what catches the cases reading gets wrong.
2. **Changing behaviour with the fix.** Swapping the structure is safe only because the suite pins behaviour first. Without [[languages/06-python/21-capstone-2-concurrency-tests-and-atomic-reports|lesson 21]]'s tests this step is a rewrite, not an optimisation.
3. **Quoting one machine's decimals as constants.** $0.435$s is this machine, this run, this load. Quote the workload, the ratio shape and the ordering; re-measure on yours.
4. **Stopping at the profile.** A profile without a second measurement is a hypothesis with formatting. The pair is the deliverable.
5. **Claiming the publisher story.** `python -m logwatch` from a copied folder is user-shipping. Building and uploading a distribution is a different, named gap — say which one you did.

## Check your understanding
<!-- bite: 321fd2f1-b7e0-4b3e-a1f3-2813187629ce -->

Try each one before you open the answer.

1. <!-- q: mcq id="8603e077" -->
   `cProfile -s tottime` ranks `summarise` first with $0.530$s of $0.630$s total. What does that tell you?

   - [ ] The whole programme is slow everywhere equally
   - [x] One function owns essentially all the time — fix inside it first
   - [ ] The profiler itself is the bottleneck

   <details><summary>Answer</summary>

   The second. `tottime` excludes callees, so `summarise`'s own lines (the membership scan) own the seconds; the module and `LogEntry.__init__` trail far behind. Stage 1 of [[languages/06-python/14-performance-and-the-runtime|lesson 14]]: fix the algorithm there before anything else.

   </details>

2. <!-- q: exact id="6df6ef77" answer="18" -->
   The first list-scan run measured $0.435$s; the set version measured $0.024$s. To the nearest whole number, how many times faster is the set version (slow divided by fast)?

   <details><summary>Answer</summary>

   $\text{ratio} = \dfrac{0.435}{0.024}$ (put the values in)

   $\text{ratio} = 18.125$ (divide)

   $\text{rounded} = 18$ (nearest whole number)

   About $18\times$ on those two runs — loaded repeats ($0.53$s–$0.56$s) put the pair at $22$–$23\times$; quote the workload with whichever pair you cite.

   </details>

3. <!-- q: gap id="0a68d464" answers="set" -->
   The fix replaces the list `seen` with a `___`, so `seen.add(entry.ip)` is one hash probe instead of a scan.

   <details><summary>Answer</summary>

   `set`. Membership cost drops from $O(u)$ comparisons (growing with uniques seen) to one probe — the algorithmic stage of the fix order, measured rather than assumed.

   </details>

4. <!-- q: mcq id="70657252" -->
   The suite passes $13$ tests against the swapped aggregator. What does that prove?

   - [ ] The new version is faster
   - [x] The observable behaviour did not change — only the speed did
   - [ ] The profile was wrong

   <details><summary>Answer</summary>

   The second. The tests pin totals, classes, uniques and ordering; passing them unchanged is the evidence that the swap is behaviour-preserving. Speed is proven by the stopwatch pair, a separate measurement.

   </details>

5. <!-- q: open id="fd98d666" -->
   State, in your own words, the full claim this lesson makes about the optimisation — workload, pair, and unchanged answers — as you would report it to a teammate.

   <details><summary>Answer</summary>

   "On $30{,}000$ entries over $3{,}000$ unique IPs, `summarise` took about $0.44$s with the list scan (first run; $0.53$s–$0.56$s under load) and $0.024$s with the set — roughly $18$–$23\times$ on this machine. Valid totals, unique counts and the sample report are unchanged, and all $13$ tests pass." A complete answer carries the workload and both legs (speed pair, same answers) with the machine label.

   </details>

6. <!-- q: mcq id="7928863d" -->
   Which sentence honestly describes the shipping state?

   - [ ] Published to an index; anyone can install it with pip
   - [x] Runnable from a clean copy with `python -m logwatch`; publishing a distribution is the named remaining step
   - [ ] Only runnable inside this exact `python-course/` folder

   <details><summary>Answer</summary>

   The second. User-side shipping (clean copy, README, `--help`, green suite, stdlib-only runtime) is done and tested; publisher-side shipping (build backend, wheel/sdist, index upload) is interview file 03's named gap — reported, not built.

   </details>

## Check your understanding: worked problems
<!-- bite: 4b24d4ba-08a0-4daf-a843-9d091babb12a -->

1. <!-- q: exact id="aa639642" answer="1500" -->
   The workload cycles $3{,}000$ unique IPs. Ignoring the exact distribution, a new IP's average position in a list of the uniques seen so far is about half the list. About how many comparisons does one late membership check cost, on average?

   <details><summary>Answer</summary>

   $\text{average} = \dfrac{3000}{2}$ (half the uniques, put the values in)

   $\text{average} = 1500$ (divide)

   About $1500$ comparisons per late check — the growth the set removes, which is why the pair differs by an order of magnitude rather than a percentage.

   </details>

2. <!-- q: exact id="07e1f6e8" answer="0.411" sigfigs="3" -->
   First runs here: list scan $0.435$s, set version $0.024$s. How many seconds does the swap save on this workload, to three significant figures?

   <details><summary>Answer</summary>

   $\text{saved} = 0.435 - 0.024$ (put the values in)

   $\text{saved} = 0.411$ (subtract)

   $0.411$s saved per $30{,}000$ entries on those runs — scale it by your own machine's pair, not by copying the digits.

   </details>

3. <!-- q: exact id="e156c111" answer="13" -->
   The suite held $13$ tests before the swap ([[languages/06-python/21-capstone-2-concurrency-tests-and-atomic-reports|lesson 21]]) and the swap changed only aggregator internals. How many tests does the post-swap run execute?

   <details><summary>Answer</summary>

   $\text{total} = 13$ (no tests added or removed by an internals-only swap, put the value in)

   $\text{total} = 13$ (unchanged)

   $13$ — and all passing is the behaviour-preservation evidence, worth more than the speed number.

   </details>

4. <!-- q: gap id="4b24d4ba" answers="tottime" -->
   `cProfile -s ___` ranks functions by their own time excluding callees, naming the owner of the seconds.

   <details><summary>Answer</summary>

   `tottime`. It is the column that isolated `summarise` at $0.530$s; `cumtime` would fold in everything it calls and blur the owner.

   </details>

## Practice — independent task
<!-- bite: fd460ba5-b197-486f-9500-694324544df2 -->

This lesson has no separate practice build — the capstone *is* the practice, and its Done-whens above are the checks. Two honest extensions, in order:

1. Re-run the profile pair on a workload ten times larger ($300{,}000$ entries, same $3{,}000$ uniques) and record how the fast version scales against the slow version's — predict the slow version's growth factor first.
2. Add one behavioural test the suite lacks (a log line whose path contains a query string, or a second file in one run via `chain`), watch it pass, and name the promise it now protects.

**Done when** the larger-workload pair is recorded with your prediction written before the run, and the new test passes inside the suite (now $14$ tests) with its behavioural name in the failure list if you break it on purpose.

## Your project so far
<!-- bite: 25a2ba2d-5031-4b97-8713-d35372b257eb -->

```text
python-course/
├── .venv/                 ← this project's own interpreter link and site-packages; never shared
├── .gitignore             ← names .venv, because the environment is build output
├── pyproject.toml         ← declared ranges, plus pytest/ruff/mypy tool sections from lesson 13
├── hello.py               ← lesson 01: reports the interpreter it ran on
├── enumerate_check.py     ← lesson 01: range-with-index against enumerate
├── aliasing.py            ← lesson 02: one list, two names; rebinds on ints
├── identity_check.py      ← lesson 02: equal is not identical
├── basket_default.py      ← lesson 02: the default that remembers, and its fix
├── copying_check.py       ← lesson 02: shallow shares, deep separates
├── string_cost.py         ← lesson 03: modelled copy count, += against join
├── scan_cost.py           ← lesson 03: counted list scan against a set probe
├── grouping.py            ← lesson 03: defaultdict grouping, Counter top two
├── dedupe_order.py        ← lesson 03: dedupe that keeps first-seen order
├── args_packing.py        ← lesson 04: every parameter kind, direct and unpacked
├── passing_trace.py       ← lesson 04: mutation seen, rebinding unseen
├── legb_trace.py          ← lesson 04: enclosing found, global and nonlocal fixes
├── closure_binding.py     ← lesson 04: captured variables, the late-binding fix
├── account.py             ← lesson 05: Account, plus the basket trap and its fix
├── money.py               ← lesson 05: repr, str, eq, hash, lt, add on Money
├── circle_point.py        ← lesson 05: property validation, frozen slotted Point
├── mro_walk.py            ← lesson 05: computed MRO, cooperative super() chain
├── iterator_trace.py      ← lesson 06: cursor, suspension and exhaustion trace
├── log_pipeline.py        ← lesson 06: streamed log pipeline over a temp file
├── running_totals.py      ← lesson 06 practice: lazy running totals
├── decorator_wrap.py      ← lesson 07: log_calls, wraps, the missing return
├── retry_with_args.py     ← lesson 07: a decorator factory with times=3
├── fib_cache.py           ← lesson 07: 177 plain calls against 11 misses
├── context_transaction.py ← lesson 07: commit, rollback, teardown, suppress
├── tax_runtime.py         ← lesson 08: wrong types reach the body
├── narrowing_check.py     ← lesson 08: is None and isinstance narrowing
├── protocol_closeable.py  ← lesson 08: structural Closeable, no inheritance
├── generic_and_friends.py ← lesson 08: first[T], Literal, TypedDict, NewType
├── eafp_race.py           ← lesson 09: modelled steps, real file behaviour
├── hierarchy_catch.py     ← lesson 09: subclass tests and sibling else
├── chained_error.py       ← lesson 09: from e against implicit context
├── custom_app_error.py    ← lesson 09: AppError base, field attribute
├── import_cache_check.py  ← lesson 10: search order, cache, guard
├── shadow_check.py        ← lesson 10: a local json.py wins, then goes
├── circular_demo.py       ← lesson 10: half-executed, then module import
├── relative_and_package.py ← lesson 10: src/, -m, the public face
├── pathlib_check.py       ← lesson 11: joins, mkdir, read, glob
├── datetime_utc.py        ← lesson 11: offsets exact, naive refused
├── json_roundtrip.py      ← lesson 11: round trip, refusal, default=str
├── secrets_vs_random.py   ← lesson 11: seed 42 repeats, tokens differ
├── gil_cpu_timing.py      ← lesson 12: arithmetic three ways, small chunks flip
├── waiting_overlap.py     ← lesson 12: four waits, overlapped two ways
├── async_blocking.py      ← lesson 12: blocked loop, then to_thread frees it
├── sign_words.py          ← lesson 13: describe, require_positive, announce
├── inventory.py           ← lesson 13: Stock with save and load
├── email_sender.py        ← lesson 13: the real sender that records
├── signup.py              ← lesson 13: imports send_email by value
├── tests/test_sign_words.py ← lesson 13: plain, parametrised, raises
├── tests/test_inventory.py  ← lesson 13: fixture, isolation, tmp_path
├── tests/test_signup.py     ← lesson 13: patch where used, after failing
├── tests/test_kit.py        ← lesson 13: capsys and the slow marker
├── runtime_sizes.py       ← lesson 14: 3.14 bytecode, 56/28, slots 48 vs 139
├── algorithm_first.py     ← lesson 14: list scan against set probe
├── fetch_waiting.py       ← lesson 14: serial simulated fetches, threaded
├── builtin_speed.py       ← lesson 14: join, comprehension, genexp correction, cache
├── vectorise_scores.py    ← lesson 14: NumPy pre-made against convert-every-run
├── file_modes.py          ← lesson 15: w truncates at open, x/a/r+ behaviours
├── encoding_check.py      ← lesson 15: utf-8, errors, newlines, csv bytes
├── streaming_files.py     ← lesson 15: tracemalloc peaks, chunked hash
├── atomic_write.py        ← lesson 15: naive REPL against atomic ORIGINAL
├── safe_paths.py          ← lesson 15: glob, resolve, traversal refused
├── regex_functions.py     ← lesson 16: search/match/fullmatch, findall ladder
├── log_parsing.py         ← lesson 16: compiled log fields, greedy/lazy
├── backtracking_guard.py  ← lesson 16: guarded growth, flat and possessive
├── without_regex.py       ← lesson 16: plain strings, csv module, json
├── async_fetchers.py      ← lesson 17: unawaited warning, three timings
├── structured_tasks.py    ← lesson 17: TaskGroup failure, semaphore peak 3
├── cancellation_timeouts.py ← lesson 17: timeouts, uncancel counts, shield
├── loop_freeze.py         ← lesson 17: blocking tick timestamps, to_thread
├── async_protocols.py     ← lesson 17: async for/with/generator on fakes
├── profile_aggregate.py   ← capstone 3: the 30k-entry profiling workload
├── data/sample.log        ← capstone 1: eight lines, one malformed, one dash
├── logwatch/SPEC.md       ← capstone 1: the written contract, before code
├── logwatch/README.md     ← capstone 3: run, test and layout for a stranger
├── logwatch/__init__.py   ← capstone 1: package docstring and version
├── logwatch/parser.py     ← capstone 1: CLF pattern, LogEntry, streaming parse
├── logwatch/aggregate.py  ← capstone 3: one-pass summary (set membership, profiled)
├── logwatch/fetch.py      ← capstone 2: bounded concurrent URL summaries
├── logwatch/report.py     ← capstone 2: deterministic render, atomic write
├── logwatch/__main__.py   ← capstone 2: full command (replaces the interim one)
├── report.txt             ← capstone 2/3: written by runs; yours regenerate
├── tests/test_parser.py   ← capstone 2: fields, dash-bytes, malformed, fullmatch, file
├── tests/test_aggregate.py ← capstone 2: totals, classes, unique IPs, empty input
├── tests/test_report.py   ← capstone 2: deterministic render, replace, failed-replace proof
└── tests/test_fetch.py    ← capstone 2: stub server order/status, captured bad URL
```

## Tradeoffs, limits and extensions
<!-- bite: 78758285-6b50-46e1-bc98-ac7e82892e4b -->

The set swap trades the list's insertion-ordered `unique_ips_seen` for unordered membership — correct here because nothing downstream reads the order (only the count), and the tests now prove that ordering-independence is safe to rely on. The profiling workload ($30{,}000$ / $3{,}000$) was chosen so the slow version finishes in under a second: big enough to feel, small enough to iterate — a $10\times$ workload is the practice extension, with the slow version's quadratic growth becoming the lesson. Timings are this machine's (Python 3.14.10, loaded repeats quoted as a range); the orderings and the behaviour-preservation are the portable claims. What shipping still omits, by name: a distribution build and index upload (publisher packaging), `py.typed` and a `src/` restructure if logwatch ever becomes an installed library, and any live-network verification beyond localhost stubs.

## Before moving on
<!-- bite: e20b64e3-0d69-4fe8-b295-858f2fed2551 -->

Logwatch is done: spec-first, parsed with whole-line patterns, aggregated in one streaming pass, fetched bounded and timed out, reported atomically, tested against a stub with $13$ behavioural tests, profiled and fixed where the profile pointed with the pair measured, and documented for a stranger. The `python-course/` thread that began with `hello.py` now ends with a shipped programme — mechanisms taught, traps reproduced in lessons 18–19, and the whole subject assembled by your own hands in [[languages/06-python/20-capstone-1-the-spec-and-the-parser|lesson 20]]–[[languages/06-python/22-capstone-3-profiling-polish-and-shipping|lesson 22]].

**Done when** a clean copy runs, tests green, profiles fast — and you can state the optimisation claim with its workload, its pair, and its unchanged answers without looking.

**Next:** [[languages/06-python/interview/index|Python interview prep]] — three bank files covering the language, the runtime, and typing/files/tooling — and [[languages/projects|Languages — Projects]] for the language projects that reuse these same traps at portfolio scale. The publisher half of shipping (building and uploading a distribution) is named in the packaging question there as the honest remaining gap.

## Related
<!-- bite: c1dc9c7b-e9ee-4a12-9d42-d5cab810873e -->

- [[languages/06-python/14-performance-and-the-runtime|performance and the runtime]] — the ordered fix list this lesson executed
- [[languages/06-python/index|Python course]]
- [[languages/projects|Languages — Projects]] — where the thread goes next

## About this lesson
<!-- bite: 105a012f-e03a-408a-a9ec-09b00d5659b6 -->

- **Run-verified:** the complete final programme assembled from the three capstone lessons' steps was built first in scratch (`/tmp/opencode/python-capstone/`, standard library only, Python 3.14.10) and run end to end: parser and aggregator on the printed sample ($7$ valid, $1$ malformed, $8063$ bytes, $3$ unique IPs), concurrent fetching against a local stub server only (statuses in argument order, report written atomically), pytest suite green ($13$ passed, before and after the set swap), and one profiling before/after pair measured on $30{,}000$ entries over $3{,}000$ unique IPs (list scan $0.435$s first run, $0.53$s–$0.56$s loaded repeats; set $0.024$s), with `cProfile` ranking `summarise` first by `tottime` ($0.530$s of $0.630$s). Extraction honesty: lessons print the scratch files verbatim by construction, and the independent re-extraction was also run — the complete programmes pulled back out of the three lesson texts into a fresh folder are byte-identical to the scratch originals (parser fragments concatenated, test-file header comments stripped only), and from that extracted path the suite passes $13$ tests, the interim and full commands print the lesson totals, and the profile script re-measures the fast aggregator.
- **Level:** Intermediate → Advanced. **Covers:** Capstone part 3 of 3 — profiling method applied, algorithm-stage fix measured, README/`--help` polish, clean-copy shipping as a user (publisher packaging named as the gap).
- **Reported, not run:** publisher packaging (building/uploading a distribution), live-network behaviour, and timings on any machine but the authoring one — shapes and orderings are the claim, digits are labelled per run.

*Source: [reference] — built for this course Dec 2026; closes the `python-course/` cumulative thread from [[languages/06-python/01-installing-and-setting-up-python|lesson 01]].*
