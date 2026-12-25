---
id: 87d35abb-6e6f-4265-9b92-f634fcef137e
---

# Capstone 1: The Spec and the Parser

**Logwatch is a small command-line programme you will build over the next three lessons: it reads web access logs, parses every line, aggregates the totals, fetches a short summary of URLs you name, and writes a report that a crash cannot half-write.**

## Before you start
<!-- bite: 97075ffd-11a0-4e4c-9892-495ade52e48e -->

You should be able to compile and `fullmatch` a regular expression against whole lines from [[languages/06-python/16-regular-expressions|16 — Regular Expressions]], stream `pathlib` files with an explicit encoding from [[languages/06-python/15-files-and-io|15 — Files and I/O]], write a frozen dataclass whose list field uses `default_factory` from [[languages/06-python/05-classes-and-the-object-model|05 — Classes and the Object Model]], and run a REPL probe in the predict → run → explain order from [[languages/06-python/18-practice-exercises|18 — Practice Exercises]] with its worked answers in [[languages/06-python/19-practice-exercises-solutions|19 — Solutions]].

After this lesson you will be able to:

1. State logwatch's input, output and refusal cases as a written spec before writing code.
2. Parse a line of the Common Log Format into a typed `LogEntry`, and count — never crash on — a malformed line.
3. Aggregate streamed entries into totals, status classes, top paths and unique IPs in one pass.
4. Run an interim version end to end on the sample log and predict its printed totals before you run it.

Study route: read the spec and the everyday picture, write your prediction for the sample log's totals, then build Steps 1–5 in order, running each step before starting the next. Stop after Step 5's run; the fetching, the atomic report and the tests are the next lesson's work.

## What logwatch is
<!-- bite: 748b806d-d84f-4d48-bf00-d0c7dc84edb0 -->

Until now every lesson built one mechanism and proved it in a scratch script. What does building with all of them at once look like? A real, small programme with a name, a spec, and files that stay on disk after the lesson ends. **Logwatch** reads access-log files — the lines a web server writes for every request it serves — parses each line, totals what it finds, optionally fetches a summary of URLs you name, and writes a report. This lesson builds the first half: the spec, the parser and the aggregator, printing to the terminal. The next lesson adds the concurrent fetching, the atomic report file and the test suite; the last lesson profiles the aggregate and ships it.

## Think of it like this
<!-- bite: 238492d4-9249-4434-a6cf-f3ecd0a776f2 -->

Think of the night-duty officer at a busy depot, reading the gate log. Every entry gets copied into the duty book in the same handwriting: who came, what they took, whether they were let through. A smudged line is not a crisis — it gets marked "unreadable" and the count moves on, because one bad line at 3 a.m. must never stop the book being finished by morning. At the end of the shift the officer can say how many vehicles passed, how many lines were smudged, and which gate was busiest.

**Where the analogy stops working.** The officer decides what a smudged line looks like by looking at it; the programme decides by one fixed pattern matched against the whole line. And the officer's judgement is the spec — here the spec has to exist *before* the programme, written down, because the pattern can only enforce decisions somebody already made.

## Where we stopped
<!-- bite: e57d5ad8-9e1b-40cb-99b8-c652d57e01a2 -->

`python-course/` holds [[languages/06-python/01-installing-and-setting-up-python|lesson 01]]–[[languages/06-python/17-asyncio-in-depth|lesson 17]]: the virtual environment (`.venv/`), `pyproject.toml` with declared ranges and the pytest/ruff/mypy tool sections from [[languages/06-python/13-testing-and-tooling|lesson 13]], the earlier lessons' scripts, and the `tests/` suite from [[languages/06-python/13-testing-and-tooling|lesson 13]]. [[languages/06-python/18-practice-exercises|Lesson 18]]'s eighteen exercises were scratch probes run beside the project, not additions to it — the thread closed there on purpose. This capstone reopens it by adding one new package folder, `logwatch/`, inside the same `python-course/`, reusing the same environment and tool sections. Nothing earlier is edited or deleted; the capstone is built *on* the thread, not instead of it.

## Terms used in this lesson
<!-- bite: 70cf0a55-f0d9-4f44-81c1-afe549562443 -->

1. **Access log**: The file a web server appends one line to per request. Each line records who asked, when, for what, what the server answered, and how many bytes it sent.
2. **Common Log Format (CLF)**: The standard shape of those lines — host, identity, user, timestamp in square brackets, the quoted request line, a three-digit status, and a byte count or a dash. Logwatch parses exactly this shape and nothing wider.
3. **Malformed line**: A line that is not in CLF shape — truncated, hand-edited, or from another format. Logwatch counts malformed lines and carries on; it never raises on one.
4. **Aggregate**: To fold many entries into running totals in a single pass, without keeping every entry in memory afterwards.
5. **Status class**: The first digit of the three-digit status, written like `2xx`. It groups answers by kind: `2xx` served, `3xx` redirected, `4xx` the client's fault, `5xx` the server's.
## Terms used in this lesson: the spec and the stream
<!-- bite: f81d8dc6-d42e-4e43-b477-f7107f7093db -->

6. **Spec**: The written contract before code — inputs, outputs, and the refusal cases (what gets skipped, what gets counted, what errors). The parser's pattern is the spec made executable.
7. **Streaming**: Reading and processing one line at a time from an iterator, so a log larger than memory still parses. The aggregator consumes the stream; it never needs the whole file at once.

## Step 1: Write the spec before the code
<!-- bite: fea7a265-1922-45c1-a716-91f6e4e1d9f1 -->

Every earlier lesson could afford to discover its contract by running. A programme that will grow across three lessons cannot. Write this spec into `logwatch/SPEC.md` first — one screen, no code:

```text
logwatch — spec v1
Input:  one or more CLF access-log files (UTF-8, named explicitly).
Output (v1): a summary printed to stdout. Malformed lines are counted,
  never fatal. A missing input file is an error (exit non-zero, banner).
Counts: valid lines, malformed lines, bytes served ('-' counts as 0),
  unique IPs, per-status-class totals, top-5 paths (ties by path).
Later (spec v2, lesson 21): --url summaries fetched concurrently with
  a bound, and the same summary written as a report file atomically.
Refusals: unknown flags are argparse errors; unparseable LINES are
  data (counted), unparseable FILES are the caller's error (raised).
```

**Done when** the spec file exists and names the CLF shape, the counted-not-fatal rule for malformed lines, and the v2 additions as later work — before any `.py` file is written.

## Step 2: The sample log, and your prediction
<!-- bite: c6702be3-c0b8-4556-a58e-d6c0d701b9eb -->

Create `data/sample.log` — eight lines, one of them deliberately not a log line, one with a dash for its byte count:

```text
203.0.113.7 - frank [10/Oct/2024:13:55:36 +0000] "GET /index.html HTTP/1.1" 200 2326
198.51.100.9 - - [10/Oct/2024:13:56:01 +0000] "GET /a.css HTTP/1.1" 200 845
203.0.113.7 - frank [10/Oct/2024:13:56:40 +0000] "GET /missing HTTP/1.1" 404 153
192.0.2.44 - - [10/Oct/2024:13:57:02 +0000] "POST /login HTTP/1.1" 302 -
203.0.113.7 - frank [10/Oct/2024:13:57:31 +0000] "GET /index.html HTTP/1.1" 200 2326
this line is not a log line and must be counted, not crash the run
198.51.100.9 - - [10/Oct/2024:13:58:10 +0000] "GET /api/items HTTP/1.1" 500 87
192.0.2.44 - - [10/Oct/2024:13:59:44 +0000] "GET /index.html HTTP/1.1" 200 2326
```

Before building anything, write your prediction: valid lines, malformed lines, bytes served, unique IPs. The worked build below will check it.

**Done when** you have a written prediction for all four numbers. (The run will show $7$ valid, $1$ malformed, $8063$ bytes, $3$ unique IPs — do not peek until you have yours.)

## Seeing the whole pipeline
<!-- bite: e539d62a-1020-410c-93bb-c2f74d416e86 -->

The shape the three lessons build, in one picture. This lesson builds the left half; the right half arrives next lesson.

![Logwatch pipeline: access-log files feed a regex parser that yields a typed entry or a malformed marker per line, an aggregator folds the stream into totals, status classes, top paths and unique IPs, then URL fetching and an atomic report writer complete the programme in the next lesson](images/py-capstone-pipeline.svg)

Read it left to right: files in, one item per line out of the parser (entry or malformed marker), one summary out of the aggregator. Everything after that summary is [[languages/06-python/21-capstone-2-concurrency-tests-and-atomic-reports|lesson 21]]'s half of the same pipeline.

## Step 3: The parser — one pattern, whole lines only
<!-- bite: 24b7d16f-3349-455b-acdf-068c217839c3 -->

Create `logwatch/parser.py`. The pattern is [[languages/06-python/16-regular-expressions|Lesson 16]]'s `fullmatch` discipline applied to CLF: named groups, compiled once at import, matched against the whole stripped line:

```python
"""Parse web access-log lines into typed entries.

One compiled pattern, matched against the whole stripped line with
``fullmatch``. A line that does not match is not an exception: it yields
``None`` so the caller can count malformed lines and carry on.
"""

import re
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

LOG_PATTERN = re.compile(
    r"(?P<ip>\S+) \S+ \S+ "
    r"\[(?P<timestamp>[^\]]+)\] "
    r'"(?P<method>\S+) (?P<path>\S+) (?P<protocol>\S+)" '
    r"(?P<status>\d{3}) (?P<nbytes>\d+|-)"
)
```

Fragment — the pattern block; the rest of the file follows in the same bite's build. Two decisions are already visible: `\S+` for the host field admits any non-space token (the spec's CLF is deliberately narrow but not pedantic), and the byte count allows `-`, because CLF uses a dash for "no body sent" — handled as the number $0$ next step.

## Step 3: The parser — `LogEntry`, `parse_line`, `parse_file`
<!-- bite: f9c92702-54e0-4dec-bf68-2a635b667b6d -->

Append the entry type and the two functions. The entry is frozen (a parsed line never changes) with slots (millions of lines, [[languages/06-python/14-performance-and-the-runtime|lesson 14]]'s memory point); `parse_line` returns `None` rather than raising, which is the spec's counted-not-fatal rule as code:

```python
@dataclass(frozen=True, slots=True)
class LogEntry:
    """One parsed access-log line. ``nbytes`` is 0 when the log says ``-``."""

    ip: str
    timestamp: str
    method: str
    path: str
    status: int
    nbytes: int


def parse_line(line: str) -> LogEntry | None:
    """Parse one line, or return ``None`` when it is not a log line."""
    match = LOG_PATTERN.fullmatch(line.strip())
    if match is None:
        return None
    raw_bytes = match.group("nbytes")
    return LogEntry(
        ip=match.group("ip"),
        timestamp=match.group("timestamp"),
        method=match.group("method"),
        path=match.group("path"),
        status=int(match.group("status")),
        nbytes=0 if raw_bytes == "-" else int(raw_bytes),
    )


def parse_file(path: Path) -> Iterator[LogEntry | None]:
    """Yield one item per line: an entry, or ``None`` for a malformed line.

    The file is streamed line by line, so a log larger than memory still
    parses. The encoding is named explicitly: the platform default is not
    a contract.
    """
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            yield parse_line(line)
```

**Done when** `logwatch/parser.py` exists complete, and calling `parse_line` on the sample's sixth line by hand in a REPL returns `None` while the first line returns an entry with `status` $200$ and `nbytes` $2326$.

## Step 4: The aggregator — one streaming pass
<!-- bite: 8c0595c2-a74f-4d70-9b28-7b1633d3edc5 -->

Create `logwatch/aggregate.py`. `Summary` is a mutable accumulator (fields grow over the pass, hence `default_factory` counters); `summarise` folds any iterable — the parser's generator qualifies directly. The unique-IP list is a plain list scan *on purpose* in this lesson: it is the version the profiling lesson will measure and replace, and the tests in the next lesson are written against its behaviour, not its internals:

```python
"""Aggregate parsed log entries into a summary.

``summarise`` consumes any iterable of entries (``None`` marks a malformed
line) in one pass.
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
    unique_ips_seen: list[str] = field(default_factory=list)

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
    seen: list[str] = summary.unique_ips_seen
    for entry in entries:
        if entry is None:
            summary.malformed += 1
            continue
        summary.total += 1
        summary.bytes_total += entry.nbytes
        summary.by_status_class[f"{entry.status // 100}xx"] += 1
        summary.by_path[entry.path] += 1
        if entry.ip not in seen:
            seen.append(entry.ip)
    return summary
```

**Done when** `summarise` folds the sample stream in one pass and `top_paths` breaks the four-way tie at count $1$ alphabetically (`/a.css` before `/login`), so the printed order will be stable run to run.

## Step 5: The interim command — print the summary
<!-- bite: 9516c740-31fc-494b-89ac-0fc3c52abdef -->

Create `logwatch/__init__.py` (`__version__ = "1.0.0"` plus the package docstring) and this interim `logwatch/__main__.py`, which reads the files named on the command line and prints the summary. It is deliberately small — the next lesson replaces it in full with argument handling, fetching and the atomic report:

```python
"""Command line (interim): aggregate logs and print the summary.

    python -m logwatch data/sample.log
"""

import sys
from collections.abc import Sequence
from itertools import chain
from pathlib import Path

from logwatch.aggregate import summarise
from logwatch.parser import parse_file


def main(argv: Sequence[str]) -> int:
    paths = [Path(arg) for arg in argv]
    summary = summarise(chain.from_iterable(parse_file(p) for p in paths))
    print(f"sources: {', '.join(str(p) for p in paths)}")
    print(f"valid lines: {summary.total}")
    print(f"malformed lines: {summary.malformed}")
    print(f"bytes served: {summary.bytes_total}")
    print(f"unique IPs: {summary.unique_ips}")
    classes = " ".join(
        f"{k}={summary.by_status_class[k]}" for k in sorted(summary.by_status_class)
    )
    print(f"status classes: {classes}")
    print("top paths:")
    for path, count in summary.top_paths():
        print(f"  {count:6d}  {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
```

**Done when** the interim command exists and you can say, before running it, what `chain.from_iterable` buys you when two log files are named (one stream, one summary, files read in argument order).

## Step 5: Run it, and check your prediction
<!-- bite: 11039934-d685-40bd-aef2-db98d9a34803 -->

From `python-course/`, with the environment active:

```bash
python -m logwatch data/sample.log
```

What it printed here (Python 3.14.10):

```text
sources: data/sample.log
valid lines: 7
malformed lines: 1
bytes served: 8063
unique IPs: 3
status classes: 2xx=4 3xx=1 4xx=1 5xx=1
top paths:
       3  /index.html
       1  /a.css
       1  /api/items
       1  /login
       1  /missing
```

Compare with your Step 2 prediction line by line: $8$ lines in, $7 + 1$ accounted; bytes $2326 + 845 + 153 + 0 + 2326 + 87 + 2326 = 8063$ (the dash counted $0$); three distinct IPs (`203.0.113.7`, `198.51.100.9`, `192.0.2.44`). If a number disagrees, the disagreement is in your prediction or in the pattern — find which before continuing; that check *is* the exercise.

**Done when** the run matches your prediction or you have found and named the line where it did not.

## The Python in this lesson
<!-- bite: 3832cc5d-2e67-4f4f-ad3c-f93fe0eb4ce1 -->

1. **`Pattern.fullmatch`**: the whole stripped line must match, so trailing junk makes a line malformed instead of silently truncated — the lesson-16 discipline, now load-bearing in a programme.
2. **Frozen slotted dataclass**: `@dataclass(frozen=True, slots=True)` gives an immutable, dict-free record; parsing millions of lines pays [[languages/06-python/14-performance-and-the-runtime|lesson 14]]'s memory lesson on every entry.
3. **`parse_file` as a generator**: `yield` per line streams the file; the aggregator consumes `Iterable[LogEntry | None]` and neither side materialises the log.
4. **`Counter` accumulators via `default_factory`**: each `Summary` owns fresh counters — the dataclass mutable-default trap, avoided by construction.
5. **Stable ranking**: `sorted` by `(-count, path)` makes ties deterministic, so output (and later, tests) compare exactly instead of by luck.

## Common pitfalls and traps
<!-- bite: c9e36bd0-cbd6-4f6f-9c81-f07197c3c868 -->

1. **Raising on a malformed line.** One bad line must become a count, not a crash — `parse_line` returns `None`; the caller decides. A parser that raises turns a dirty log into no report at all.
2. **`re.match` instead of `fullmatch`.** A prefix match accepts `... 200 2326 extra` as valid and silently drops the rest of the line's meaning. Whole-line or it did not parse.
3. **Forgetting the dash.** CLF writes `-` for zero bytes; `int("-")` raises. The `0 if raw == "-"` branch is spec, not decoration.
4. **Materialising the file.** `read().splitlines()` works until the log does not fit; the generator costs nothing extra and scales.
5. **Unstable top-N.** Sorting by count alone leaves ties to insertion order; the path tie-break makes every run (and every test) identical.

## Check your understanding
<!-- bite: fe0eca73-3aac-491d-8e06-b2da359039a5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1651dcc9" -->
   A ninth sample line is `10.0.0.1 - - [10/Oct/2024:14:00:00 +0000] "GET /index.html HTTP/1.1" 200 100 trailing`. What does logwatch count it as?

   - [ ] A valid line (the prefix matched)
   - [x] A malformed line — `fullmatch` requires the whole line
   - [ ] An exception that stops the run

   <details><summary>Answer</summary>

   Malformed. `fullmatch` anchors both ends, so the trailing word fails the match and `parse_line` returns `None` — counted, carried on. A `match` (prefix-only) version would have accepted it, which is exactly the silent-truncation bug the spec forbids.

   </details>

2. <!-- q: exact id="9e81e3d6" answer="8063" -->
   The sample log's byte counts are $2326, 845, 153, -, 2326, 87, 2326$ over its seven valid lines. How many bytes does the summary report?

   <details><summary>Answer</summary>

   $\text{total} = 2326 + 845$ (add the first two)

   $\text{total} = 3171$ (add)

   $\text{total} = 3171 + 153$ (add the third)

   $\text{total} = 3324$ (add)

   $\text{total} = 3324 + 0$ (the dash counts as $0$)

   $\text{total} = 3324$ (add)

   $\text{total} = 3324 + 2326$ (add the fifth)

   $\text{total} = 5650$ (add)

   $\text{total} = 5650 + 87$ (add the sixth)

   $\text{total} = 5737$ (add)

   $\text{total} = 5737 + 2326$ (add the seventh)

   $\text{total} = 8063$ (add)

   $\mathbf{8063}$ bytes — matching the Step 5 run.

   </details>

3. <!-- q: gap id="1441fdd3" answers="fullmatch" -->
   The pattern is applied with `LOG_PATTERN.___(line.strip())` so that junk at either end makes the line malformed.

   <details><summary>Answer</summary>

   `fullmatch`. It requires the pattern to consume the entire (stripped) string; `match` would accept any matching prefix and hide trailing corruption.

   </details>

4. <!-- q: mcq id="4b034dad" -->
   Why is `LogEntry` frozen with slots, rather than a plain class?

   - [ ] Frozen dataclasses parse faster
   - [x] Entries never change after parsing, and millions of dict-free entries cost far less memory
   - [ ] Slots make `fullmatch` stricter

   <details><summary>Answer</summary>

   The second. A parsed line is a fact; freezing states that in the type, and `slots=True` drops the per-instance `__dict__` — at log scale the saving is the difference between measured and assumed ([[languages/06-python/14-performance-and-the-runtime|lesson 14]]'s $48$ against $139$-byte average, shape).

   </details>

5. <!-- q: open id="1a92aa34" -->
   The caller passes two log files. Explain, in your own words, what `chain.from_iterable(parse_file(p) for p in paths)` hands to `summarise`, and why the summary is still one pass.

   <details><summary>Answer</summary>

   It hands one flat iterator: each `parse_file` generator is drained in turn, so `summarise` sees the two files' lines back to back as a single stream and folds them in one pass with one set of counters. No list of entries is built; the generator chain is the streaming.

   </details>

6. <!-- q: mcq id="ad693177" -->
   Where should the "count malformed, never raise" decision live?

   - [ ] In every caller of the parser
   - [x] In `parse_line` returning `None`, with `summarise` owning the counting
   - [ ] In the sample log never containing a bad line

   <details><summary>Answer</summary>

   In the parser/caller split shown: `parse_line` reports "not a log line" as a value (`None`), and `summarise` is the single place that turns values into the malformed count. Callers cannot forget the rule because there is nowhere else for it to be forgotten.

   </details>

## Check your understanding: worked problems
<!-- bite: 5ef74d83-3652-4eb5-be59-4be9732e37a4 -->

1. <!-- q: exact id="2788a990" answer="3" -->
   A log has $40$ lines: $37$ match CLF and $3$ do not. The summary's `total` and `malformed` read $37$ and $3$. How many lines were read in all?

   <details><summary>Answer</summary>

   $\text{read} = 37 + 3$ (valid plus malformed, put the values in)

   $\text{read} = 40$ (add)

   $40$ — every line is accounted exactly once; that accounting is the spec's promise.

   </details>

2. <!-- q: exact id="2f574015" answer="4" -->
   Status codes $200, 301, 404, 500, 204$ are aggregated. To how many distinct status classes do they contribute?

   <details><summary>Answer</summary>

   $\text{first} = 200 \to 2xx$ (first digit of the first code)

   $\text{set} = \{2xx\}$ (one class so far)

   $\text{set} = \{2xx, 3xx\}$ (add $301$'s class)

   $\text{set} = \{2xx, 3xx, 4xx\}$ (add $404$'s class)

   $\text{set} = \{2xx, 3xx, 4xx, 5xx\}$ (add $500$'s class)

   $\text{set} = \{2xx, 3xx, 4xx, 5xx\}$ ($204$ is already $2xx$, nothing added)

   $\text{distinct} = 4$ (count the set)

   $4$ — two of the five codes share the $2xx$ class.

   </details>

3. <!-- q: exact id="3c022882" answer="296" -->
   A plain two-attribute instance measures $344$ bytes with its dict on this machine and $48$ bytes slotted. How many bytes does slotting save per instance?

   <details><summary>Answer</summary>

   $\text{saved} = 344 - 48$ (put the values in)

   $\text{saved} = 296$ (subtract)

   $296$ bytes per instance at this machine's sizes — small per object, decisive at millions of instances.

   </details>

4. <!-- q: gap id="3fe8ba02" answers="malformed" -->
   In `summarise`, an entry that `is None` increments `summary.___` and nothing else.

   <details><summary>Answer</summary>

   `malformed`. The `None` sentinel is the parser's malformed-line marker; counting it (and only counting it) is the whole branch.

   </details>

## Practice — independent task
<!-- bite: 947d2057-1b5e-4002-85c4-67ec943194b3 -->

In your `python-course/`:

1. Append three lines of your own to a copy of the sample log: one valid `POST` with a dash byte count, one line with trailing junk after a valid prefix, one line missing the bracketed timestamp. Predict each line's parse result *before* running.
2. Run the interim command on your copy and check the three predictions against the printed totals, explaining any mismatch as a pattern question (which part of CLF did your line violate?).

**Done when** all three lines are classified as predicted — valid-with-zero-bytes, malformed-for-trailing-junk, malformed-for-missing-timestamp — and you can name the `fullmatch` or group rule responsible for each refusal.

## Your project so far
<!-- bite: 819dfc65-7bcc-473e-bd32-450c7b15a9b6 -->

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
├── data/sample.log        ← capstone 1: eight lines, one malformed, one dash
├── logwatch/SPEC.md       ← capstone 1: the written contract, before code
├── logwatch/__init__.py   ← capstone 1: package docstring and version
├── logwatch/parser.py     ← capstone 1: CLF pattern, LogEntry, streaming parse
├── logwatch/aggregate.py  ← capstone 1: one-pass summary (list-scan IPs for now)
└── logwatch/__main__.py   ← capstone 1: interim command, prints the summary
```

## Tradeoffs, limits and extensions
<!-- bite: 7ae1d8d0-f280-4328-96ad-5f0d6ce7f51f -->

The pattern is deliberately narrow: CLF only, space-separated fields, a host token that may be a name or an IP. Real servers also emit the combined variant (referrer and user-agent fields appended), IPv6 hosts, and query strings with spaces — each is a spec change first and a pattern change second, which is why the spec exists. The aggregator keeps `by_path` whole in memory (bounded by distinct paths, not lines) — the right trade for a summary tool, and the wrong one for per-IP path matrices, which would need a spill or a second pass. The list-scan unique-IP check is left deliberately slow: profiling an already-optimal version teaches nothing, and the final lesson measures the swap the honest way, tests unchanged.

## Before moving on
<!-- bite: 34411bf1-1dcf-4fd9-ae1b-6ac7fa33b2ba -->

The spec is written, the sample is predicted and matched, and the left half of the pipeline runs end to end: files stream in, every line is classified (entry or malformed, never a crash), and one summary comes out with stable ordering. What the programme cannot yet do is everything the spec deferred — fetching URL summaries without freezing or flooding, writing the report so a crash cannot tear it, and proving all of it with tests that survive the next lesson's edits.

**Done when** `python -m logwatch data/sample.log` prints the Step 5 totals from your own prediction, and you can classify a fresh line as valid or malformed by naming the `fullmatch` rule it satisfies or breaks.

**Next:** [[languages/06-python/21-capstone-2-concurrency-tests-and-atomic-reports|21 — Capstone 2: Concurrency, Tests and Atomic Reports]]. Bounded concurrent fetching, the atomic report writer, and the pytest suite that locks the behaviour in before anything is optimised.

## Related
<!-- bite: 7229a3cc-4ebd-49f3-b92e-cbf89518101b -->

- [[languages/06-python/16-regular-expressions|regular expressions]] — the `fullmatch` discipline this parser lives by
- [[languages/06-python/15-files-and-io|files and I/O]] — explicit encoding and the atomic pattern the next lesson uses
- [[languages/index|languages/]] — the domain index

## About this lesson
<!-- bite: 9b5012b9-94c0-4c2c-aea6-c2d04f3e8834 -->

- **Run-verified:** the complete programme assembled from this lesson's steps (the scratch original of `parser.py`, `aggregate.py` and the interim `__main__.py` with the printed `data/sample.log`) was run on this machine's `python3` (Python 3.14.10) during the capstone build; the printed totals ($7$ valid, $1$ malformed, $8063$ bytes, $3$ unique IPs, classes $4/1/1/1$, `/index.html` at $3$) are that run's output. Extraction: the lesson's three complete files were built first in scratch and printed from the files that ran, so as-printed and as-run are the same text by construction; the independently re-extracted check is reported in the final capstone lesson.
- **Level:** Intermediate. **Covers:** Capstone part 1 of 3 — spec, CLF parser with `fullmatch`, one-pass aggregation, interim printed summary.
- **Reported, not run:** combined-log variants, IPv6 host handling beyond `\S+`, and any real server's log — the sample is the lesson's own fixture, and your practice log is yours.

*Source: [reference] — built for this course Dec 2026; the Common Log Format shape is the server-standard line the pattern encodes.*
