---
id: 1f0dd4ce-0b44-4fb6-96d3-17e6267d182c
---

# Capstone 2: Concurrency, Tests and Atomic Reports

**Logwatch grows its right half in this lesson: it fetches a summary of each named URL concurrently — bounded, timed out, and structured so one failure cannot strand the rest — writes its report so a crash leaves the previous file intact, and gains a test suite that proves the whole pipeline before anyone optimises it.**

## Before you start
<!-- bite: 3716106d-3f7f-484a-8a4a-cd9eaefb2b16 -->

You should be able to overlap waits with a `TaskGroup` and bound them with a semaphore from [[languages/06-python/17-asyncio-in-depth|17 — asyncio in Depth]], write atomically (temp file, fsync, `os.replace`) from [[languages/06-python/15-files-and-io|15 — Files and I/O]], write `tmp_path` and `monkeypatch` tests with behavioural names from [[languages/06-python/13-testing-and-tooling|13 — Testing and Tooling]], and have logwatch's parser and aggregator running from [[languages/06-python/20-capstone-1-the-spec-and-the-parser|20 — Capstone 1]].

After this lesson you will be able to:

1. Fetch URL summaries concurrently with a stated bound, a timeout on every fetch, and results in input order.
2. Write the report atomically, and prove with a failing-replace test that the previous file survives.
3. Run a $13$-test pytest suite covering the parser, aggregator, report writer and fetcher against a local stub server — no external network.
4. Replace the interim command with the full one and predict its report before running it.

Study route: build Steps 1–3 (fetch, report, tests), run the suite, then replace the entry point in Step 4 and do the stub-server run. Do not optimise anything yet — that discipline is the next lesson's whole point.

## What the second half is
<!-- bite: e1ce23a3-e8cb-410c-818f-2ef29d173cd3 -->

[[languages/06-python/20-capstone-1-the-spec-and-the-parser|Lesson 20]] ended with a summary printed to the terminal and a spec promising three more things. What does "concurrently, but bounded, with a timeout" mean concretely for a list of URLs? It means the waits overlap ([[languages/06-python/17-asyncio-in-depth|lesson 17]]'s tasks, not sequential awaits), a semaphore caps how many are in flight at once, every fetch carries a deadline, and a `TaskGroup` owns the lifetimes so a failure cancels siblings instead of abandoning them. And "written atomically" means the report path is only ever replaced whole: write beside it, flush, fsync, rename — so the file a reader sees is always a finished report or the previous finished report, never half of either.

## Think of it like this
<!-- bite: caa8d75f-4641-4b9f-b853-f07576f5d9d0 -->

Think of a clerk phoning branch offices for their counters. One call at a time is a day gone. All calls at once is every phone line jammed and the branches hanging up. So the clerk works with, say, five lines open: while one branch looks up its number, the clerk is already talking to the next. Each call has a "ring off after a minute" rule, and a branch that does not answer is written down as *did not answer* — the other branches' numbers still make the sheet, in the order the calls were placed.

**Where the analogy stops working.** The clerk's lines are bounded by telephones; here the bound is a semaphore you choose and must justify. And a real branch that answers with an error ("we moved") is a successful *answer* with a disappointing status — the fetcher records the status either way, and only a failure to get any answer becomes an error.

## Where we stopped
<!-- bite: 9aa36b4e-35a6-4684-a53a-4e29dae99227 -->

`logwatch/` holds the spec, the CLF parser, the one-pass aggregator (still with its list-scan unique-IP check) and the interim printing command. The sample log's totals match the prediction from [[languages/06-python/20-capstone-1-the-spec-and-the-parser|lesson 20]]. Nothing in the package touches the network or writes a file yet. This lesson adds `fetch.py` and `report.py`, four test files under the existing `tests/` folder, and replaces `__main__.py` in full. The aggregator's internals do not change — the tests are about to lock its behaviour so the final lesson can change them safely.

## Terms used in this lesson
<!-- bite: 168249f7-29b9-4965-9e69-319d098aca59 -->

1. **URL summary**: What one fetch learned, as a value: the URL, an HTTP status or `None`, a byte count, and an error string or `None`. Exactly one of "status" and "error" describes a completed fetch.
2. **Bounded fan-out**: Starting many concurrent operations with a hard cap on how many run at once. The cap here is a semaphore; the queue waits on it instead of opening connections unboundedly.
3. **Stub server**: A local test server on your own machine answering fixed responses. Tests and the worked run fetch from `127.0.0.1` only — no external network is needed or used.
4. **Atomic replace**: Moving a fully written temp file over the destination in one `os.replace` step, in the same folder. Readers see the old file or the new one, never a mixture.
5. **fsync**: Asking the operating system to flush the file's bytes to storage before the rename, so the renamed file is the content you wrote, not a promise of it.
## Terms used in this lesson: tests as the lock
<!-- bite: 8d90332b-7e20-4018-b732-296312fb2b23 -->

6. **Behavioural test name**: A test function named for the promise it checks (`test_dash_bytes_means_zero`), so a failure reads as the broken promise without opening the test.
7. **Fixture**: Setup injected into a test — here `tmp_path` for files and a module-scoped stub server — with teardown owned by the fixture, not copied into every test body.

## Step 1: The fetcher — bounded, timed out, structured
<!-- bite: b9f8a0bb-743c-4640-bed7-4c459cb06c43 -->

Create `logwatch/fetch.py`. The standard library has no async HTTP client, so each blocking `urllib` call runs in a worker thread via `asyncio.to_thread` ([[languages/06-python/17-asyncio-in-depth|lesson 17]]'s escape hatch) while the loop stays free. An HTTP error status is an *answer* (`UrlSummary(status=404, error=None)`); only a failure to get any answer sets `error`:

```python
"""Fetch a short summary of each URL, concurrently but bounded.

The standard library has no async HTTP client, so the blocking
``urllib`` call runs in a worker thread via ``asyncio.to_thread`` while
the event loop stays free. A semaphore bounds how many fetches are in
flight at once, a ``TaskGroup`` owns their lifetimes, and every fetch
carries a timeout. One bad URL becomes an ``error`` field, never an
exception that takes the others down.
"""

import asyncio
import urllib.error
import urllib.request
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class UrlSummary:
    """What one fetch learned: a status, a size, or an error."""

    url: str
    status: int | None
    nbytes: int
    error: str | None


def _fetch_sync(url: str, timeout: float) -> UrlSummary:
    """One blocking fetch. Runs in a thread; never touches the event loop."""
    request = urllib.request.Request(url, headers={"User-Agent": "logwatch/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read()
            return UrlSummary(url=url, status=response.status, nbytes=len(body), error=None)
    except urllib.error.HTTPError as exc:
        # An HTTP error status is an answer, not a failure to fetch.
        return UrlSummary(url=url, status=exc.code, nbytes=0, error=None)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return UrlSummary(url=url, status=None, nbytes=0, error=str(exc)[:120])


async def fetch_all(
    urls: list[str], *, limit: int = 5, timeout: float = 5.0
) -> list[UrlSummary]:
    """Fetch every URL with at most ``limit`` in flight, in input order."""
    semaphore = asyncio.Semaphore(limit)

    async def fetch_one(url: str) -> UrlSummary:
        async with semaphore:
            async with asyncio.timeout(timeout):
                return await asyncio.to_thread(_fetch_sync, url, timeout)

    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(fetch_one(url)) for url in urls]
    return [task.result() for task in tasks]
```

Note the three disciplines composed, not alternatives: semaphore (bound) inside `timeout` (deadline) inside `TaskGroup` (lifetime), with results read from the task handles *after* the block exits, preserving input order.

**Done when** `fetch.py` exists complete and you can point at the line that bounds concurrency (`Semaphore`), the line that bounds waiting (`asyncio.timeout`), and the line that owns lifetimes (`TaskGroup`).

## Seeing the fetch and the write
<!-- bite: 77f7322f-e1b9-4ece-ab61-940cc107cf8b -->

The two mechanisms of this lesson in one picture: bounded overlap on the way in, atomic replacement on the way out.

![Logwatch fetching and reporting: URL summaries are fetched concurrently with at most the semaphore limit in flight and a timeout on each, failures become error fields while siblings complete, then the rendered report is written to a temp file in the same folder, flushed and fsynced, and os.replace moves it over the destination in one step so readers see the old report or the new one, never half of either](images/py-capstone-flow.svg)

Left: the semaphore admits `limit` fetches; the rest queue. Right: the temp file becomes the report only at the replace — everything before that line is invisible to readers, which is the atomicity claim the tests will prove.

## Step 2: The report — rendering and atomic writing
<!-- bite: 7e80aca2-27d1-41c6-abdc-ee26fdece040 -->

Create `logwatch/report.py`. Rendering is pure and deterministic (same input, same text — that is what makes it testable by equality); writing is the lesson-15 pattern with the temp file's cleanup in a `finally`:

```python
"""Render the report text and write it so a crash cannot corrupt it.

``write_atomic`` writes to a temporary file in the same folder, flushes
and fsyncs it, then ``os.replace``s it over the destination in one step.
A crash mid-write leaves the previous report intact.
"""

import os
import tempfile
from collections.abc import Sequence
from pathlib import Path

from logwatch.aggregate import Summary
from logwatch.fetch import UrlSummary


def render_report(
    summary: Summary,
    fetches: Sequence[UrlSummary],
    *,
    source_files: Sequence[str],
) -> str:
    """Build the report text. Pure and deterministic: same input, same text."""
    lines = [
        "logwatch report",
        "===============",
        f"sources: {', '.join(source_files)}",
        f"valid lines: {summary.total}",
        f"malformed lines: {summary.malformed}",
        f"bytes served: {summary.bytes_total}",
        f"unique IPs: {summary.unique_ips}",
        "",
        "status classes:",
    ]
    for label in sorted(summary.by_status_class):
        lines.append(f"  {label}: {summary.by_status_class[label]}")
    lines += ["", "top paths:"]
    for path, count in summary.top_paths():
        lines.append(f"  {count:6d}  {path}")
    if fetches:
        lines += ["", "url summaries:"]
        for item in fetches:
            if item.error is not None:
                lines.append(f"  ERROR {item.url} ({item.error})")
            else:
                lines.append(f"  {item.status}  {item.nbytes:6d} bytes  {item.url}")
    return "\n".join(lines) + "\n"


def write_atomic(path: Path, text: str) -> None:
    """Write ``text`` to ``path`` atomically, encoded as UTF-8 explicitly."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_name: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=path.name + ".",
            suffix=".tmp",
            delete=False,
        ) as tmp:
            tmp_name = tmp.name
            tmp.write(text)
            tmp.flush()
            os.fsync(tmp.fileno())
        os.replace(tmp_name, path)
        tmp_name = None
    finally:
        if tmp_name is not None:
            Path(tmp_name).unlink(missing_ok=True)
```

**Done when** `report.py` exists complete and you can say why the temp file is created in the destination's folder (`os.replace` is atomic only within one filesystem) and why `tmp_name` is reset to `None` after a successful replace (the `finally` must not delete the report).

## Step 3: The test suite — parser and aggregator first
<!-- bite: efc13512-3a0b-40ca-9306-9807a8f71bef -->

Create `tests/test_parser.py` and `tests/test_aggregate.py`. Names state promises; `tmp_path` owns the file; the aggregator tests build `LogEntry` values directly so aggregation is tested without the parser in the loop:

```python
# tests/test_parser.py
from logwatch.parser import parse_file, parse_line

LINE = '203.0.113.7 - frank [10/Oct/2024:13:55:36 +0000] "GET /index.html HTTP/1.1" 200 2326'


def test_parse_valid_line_fields():
    entry = parse_line(LINE)
    assert entry is not None
    assert entry.ip == "203.0.113.7"
    assert entry.method == "GET"
    assert entry.path == "/index.html"
    assert entry.status == 200
    assert entry.nbytes == 2326


def test_dash_bytes_means_zero():
    entry = parse_line(LINE.replace(" 2326", " -"))
    assert entry is not None
    assert entry.nbytes == 0


def test_malformed_line_returns_none_not_exception():
    assert parse_line("this is not a log line") is None
    assert parse_line("") is None


def test_trailing_junk_rejected_by_fullmatch():
    assert parse_line(LINE + " extra") is None


def test_parse_file_yields_entry_then_none(tmp_path):
    log = tmp_path / "access.log"
    log.write_text(LINE + "\nnot a log line\n", encoding="utf-8")
    items = list(parse_file(log))
    assert items[0] is not None and items[0].status == 200
    assert items[1] is None
```

```python
# tests/test_aggregate.py
from collections import Counter

from logwatch.aggregate import summarise
from logwatch.parser import LogEntry


def entry(ip="203.0.113.7", path="/index.html", status=200, nbytes=100):
    return LogEntry(
        ip=ip,
        timestamp="10/Oct/2024:13:55:36 +0000",
        method="GET",
        path=path,
        status=status,
        nbytes=nbytes,
    )


def test_counts_totals_classes_and_bytes():
    summary = summarise([entry(), entry(status=404, nbytes=50), None, entry(path="/a.css")])
    assert summary.total == 3
    assert summary.malformed == 1
    assert summary.bytes_total == 250
    assert summary.by_status_class == Counter({"2xx": 2, "4xx": 1})


def test_unique_ips_and_top_paths():
    entries = [entry(), entry(), entry(ip="198.51.100.9", path="/a.css")]
    summary = summarise(entries)
    assert summary.unique_ips == 2
    assert summary.top_paths(2) == [("/index.html", 2), ("/a.css", 1)]


def test_empty_input_is_all_zeroes():
    summary = summarise([])
    assert summary.total == 0
    assert summary.malformed == 0
    assert summary.top_paths() == []
```

**Done when** both files exist and running only them (`python -m pytest tests/test_parser.py tests/test_aggregate.py -q`) passes $8$ tests — the behaviour lock for [[languages/06-python/20-capstone-1-the-spec-and-the-parser|lesson 20]]'s code, before the new code is tested.

## Step 3: The test suite — report and fetcher
<!-- bite: abb35094-a523-4a7f-939a-1692a96fba8d -->

Create `tests/test_report.py` and `tests/test_fetch.py`. The report tests include the atomicity proof: patch `os.replace` to raise, and assert both that the original survives *and* that no temp file is left behind. The fetcher tests run against a stub server on an ephemeral localhost port — the same stub the worked run uses:

```python
# tests/test_report.py
import os

import pytest

from logwatch.aggregate import summarise
from logwatch.fetch import UrlSummary
from logwatch.parser import LogEntry
from logwatch.report import render_report, write_atomic


def sample_summary():
    entry = LogEntry("203.0.113.7", "t", "GET", "/index.html", 200, 2326)
    return summarise([entry, None])


def test_render_is_deterministic_and_complete():
    summary = sample_summary()
    fetches = [UrlSummary("http://127.0.0.1/health", 200, 12, None)]
    text = render_report(summary, fetches, source_files=["access.log"])
    assert render_report(summary, fetches, source_files=["access.log"]) == text
    assert "valid lines: 1" in text
    assert "malformed lines: 1" in text
    assert "200" in text and "health" in text


def test_write_atomic_creates_and_replaces(tmp_path):
    target = tmp_path / "report.txt"
    write_atomic(target, "first\n")
    assert target.read_text(encoding="utf-8") == "first\n"
    write_atomic(target, "second\n")
    assert target.read_text(encoding="utf-8") == "second\n"
    assert list(tmp_path.glob("*.tmp")) == []


def test_failed_replace_leaves_original_intact(tmp_path, monkeypatch):
    target = tmp_path / "report.txt"
    target.write_text("ORIGINAL\n", encoding="utf-8")

    def boom(src, dst):
        raise OSError("simulated crash before replace")

    monkeypatch.setattr(os, "replace", boom)
    with pytest.raises(OSError, match="simulated crash"):
        write_atomic(target, "replacement\n")
    assert target.read_text(encoding="utf-8") == "ORIGINAL\n"
    assert list(tmp_path.glob("*.tmp")) == []
```

```python
# tests/test_fetch.py
import asyncio
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from logwatch.fetch import fetch_all


class StubHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/missing":
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"nope")
            return
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok-body")

    def log_message(self, *args):
        pass


@pytest.fixture(scope="module")
def stub_url():
    server = ThreadingHTTPServer(("127.0.0.1", 0), StubHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


def test_fetch_ok_and_missing_in_order(stub_url):
    results = asyncio.run(
        fetch_all([f"{stub_url}/missing", f"{stub_url}/health"], limit=2, timeout=5.0)
    )
    assert [r.status for r in results] == [404, 200]
    assert results[1].nbytes == len(b"ok-body")
    assert all(r.error is None for r in results)


def test_bad_url_is_captured_not_raised(stub_url):
    results = asyncio.run(fetch_all(["http://127.0.0.1:9/nope"], timeout=2.0))
    assert results[0].status is None
    assert results[0].error
```

**Done when** all four test files exist. Run the whole suite now, before Step 4:

```bash
python -m pytest tests -q
```

It printed `13 passed` here (Python 3.14.10) — five parser, three aggregator, three report, two fetcher. If yours passes a different count, a file differs; find it by name now, while the names still help.

## Step 4: The full command — replace `__main__.py`
<!-- bite: e615dc8d-796e-4561-a1cc-a034ef2fafa6 -->

Replace `logwatch/__main__.py` in full. `argparse` owns the flags (repeatable `--url` via `action="append"`), `asyncio.run(fetch_all(...))` is called exactly once at the top, and the report goes through `write_atomic`:

```python
"""Command line: aggregate logs, fetch URL summaries, write the report.

    python -m logwatch access.log --url http://127.0.0.1:8000/health \
        --out report.txt
"""

import argparse
import asyncio
from collections.abc import Sequence
from itertools import chain
from pathlib import Path

from logwatch.aggregate import summarise
from logwatch.fetch import fetch_all
from logwatch.parser import parse_file
from logwatch.report import render_report, write_atomic


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="logwatch",
        description="Summarise access logs, fetch URL summaries, write a report.",
    )
    parser.add_argument("logs", nargs="+", type=Path, help="access-log files to aggregate")
    parser.add_argument(
        "--url", action="append", default=[], metavar="URL",
        help="URL to summarise; repeat for several",
    )
    parser.add_argument(
        "--out", type=Path, default=Path("report.txt"),
        help="report path, written atomically (default: report.txt)",
    )
    parser.add_argument(
        "--limit", type=int, default=5,
        help="maximum URL fetches in flight at once (default: 5)",
    )
    parser.add_argument(
        "--timeout", type=float, default=5.0,
        help="per-URL timeout in seconds (default: 5.0)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    entries = chain.from_iterable(parse_file(path) for path in args.logs)
    summary = summarise(entries)
    fetches = asyncio.run(fetch_all(args.url, limit=args.limit, timeout=args.timeout))
    text = render_report(
        summary, fetches, source_files=[str(path) for path in args.logs]
    )
    write_atomic(args.out, text)
    print(f"wrote {args.out} ({summary.total} valid lines, {len(fetches)} urls)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

**Done when** the interim command is fully replaced (no printing version remains) and `python -m logwatch --help` lists `logs`, `--url`, `--out`, `--limit` and `--timeout` with the defaults shown in Step 4's run below.

## Step 5: Run it against a local stub — end to end
<!-- bite: ed0ba78a-91c6-4dc4-882a-ab80763bdd99 -->

No external network: serve a stub yourself from any folder containing a file to fetch, in a second terminal:

```bash
python -m http.server 8000 --bind 127.0.0.1
```

Then, from `python-course/`:

```bash
python -m logwatch data/sample.log \
    --url http://127.0.0.1:8000/data/sample.log \
    --url http://127.0.0.1:8000/no-such-file \
    --out report.txt
cat report.txt
```

Here the same command against the lesson's stub server printed `wrote report.txt (7 valid lines, 2 urls)` and a report whose URL section read (status $200$ with the stub's body size, then $404$ for the missing path — your byte count and port will differ; the statuses, order and error-free shape are the claim):

```text
url summaries:
  200     712 bytes  http://127.0.0.1:8000/data/sample.log
  404       0 bytes  http://127.0.0.1:8000/no-such-file
```

The log section above it is [[languages/06-python/20-capstone-1-the-spec-and-the-parser|lesson 20]]'s summary unchanged ($7$ valid, $1$ malformed, $8063$ bytes, $3$ unique IPs) — the pipeline's left half did not move while the right half was built. That stability, locked by the suite, is what makes the next lesson's optimisation safe.

**Done when** the run writes `report.txt` with both URL lines in argument order ($200$ health-style first as given, $404$ second), `python -m pytest tests -q` still reads $13$ passed, and no `.tmp` file remains beside the report.

## The Python in this lesson
<!-- bite: 91fa9831-254d-4631-9f47-7c8fbd49fc53 -->

1. **Bounded overlap**: `Semaphore(limit)` + `TaskGroup` + `asyncio.to_thread` — the blocking stdlib client runs off-loop, at most `limit` in flight, lifetimes scoped, order preserved via task handles.
2. **Timeout on every fetch**: `asyncio.timeout(...)` around the await, *and* the same deadline passed to `urlopen` — two bounds at two layers, neither redundant.
3. **Errors as values**: `HTTPError` becomes a status; `URLError`/`TimeoutError`/`OSError` become an `error` string. One bad URL never cancels its siblings or vanishes.
4. **Atomic write**: temp file in the destination folder → `flush` → `os.fsync` → `os.replace`, with `finally` cleanup that cannot delete a successful report (`tmp_name = None` after replace).
5. **Deterministic rendering**: sorted classes, tie-broken paths, pure function of its inputs — equality-testable, which `test_render_is_deterministic_and_complete` exploits directly.
6. **Stub-server tests**: `ThreadingHTTPServer` on port $0$ (the OS picks a free port) serves fixed answers on localhost; the suite needs no network and no third-party packages beyond pytest itself.

## Common pitfalls and traps
<!-- bite: 2a87b3aa-a05f-4925-a191-3504e856540f -->

1. **Unbounded `gather`.** Thousands of URLs means thousands of connections. Semaphore first, gather/group second — the peak is a design decision, not an accident.
2. **Sequential awaits in disguise.** Creating tasks inside the loop body one `await` at a time re-serialises the waits. Create all tasks first; await the group.
3. **Treating $404$ as an exception to hide.** An HTTP error status is an answer the report should carry; catching it into `error` (or worse, letting it cancel siblings) loses information twice.
4. **Temp file in the wrong folder.** `os.replace` across filesystems is copy-then-delete — not atomic. Same folder, always; `/tmp` is a different filesystem on many systems.
5. **Missing the `finally` cleanup (or over-cleaning).** Skip it and crashes litter `.tmp` files; forget `tmp_name = None` and the cleanup deletes your finished report.
6. **Testing the mock.** Assertions on stub-internal state instead of returned summaries prove the stub works. Assert behaviour at the `fetch_all` boundary.

## Check your understanding
<!-- bite: 543553be-7c35-46b6-954f-3ee2de7aec89 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f7958e4c" -->
   `fetch_all` is given `[missing_url, ok_url]` with `limit=2`. What order do the results come back in?

   - [ ] Completion order — the fast $404$ first either way
   - [x] Input order — handles are collected in argument order
   - [ ] Sorted by status code

   <details><summary>Answer</summary>

   Input order. Tasks are created in argument order and `.result()` is read back in that same order after the group exits — measured by `test_fetch_ok_and_missing_in_order` asserting $[404, 200]$ for a $[missing, ok]$ input.

   </details>

2. <!-- q: exact id="9ce07cfb" answer="13" -->
   The suite holds $5$ parser tests, $3$ aggregator tests, $3$ report tests and $2$ fetcher tests. How many tests run in total?

   <details><summary>Answer</summary>

   $\text{total} = 5 + 3$ (parser plus aggregator, put the values in)

   $\text{total} = 8$ (add)

   $\text{total} = 8 + 3$ (add the report tests)

   $\text{total} = 11$ (add)

   $\text{total} = 11 + 2$ (add the fetcher tests)

   $\text{total} = 13$ (add)

   $13$ — the count the Step 3 run printed.

   </details>

3. <!-- q: gap id="6cecd675" answers="replace" -->
   `os.___(tmp_name, path)` moves the finished temp file over the destination in one step.

   <details><summary>Answer</summary>

   `replace`. `os.replace` is the atomic rename that makes readers see the old file or the new one — provided the temp file lives in the same folder (same filesystem).

   </details>

4. <!-- q: mcq id="06929f35" -->
   A URL returns HTTP $500$. What does its `UrlSummary` carry?

   - [ ] `error` set, `status` `None` — fetched failed
   - [x] `status` $500$, `error` `None` — an answer was received
   - [ ] It cancels the whole `TaskGroup`

   <details><summary>Answer</summary>

   The status. `HTTPError` is caught as an answer (`status=exc.code`), so a $500$ sibling reports $500$ and the group completes. Only failures to get any response become `error` values.

   </details>

5. <!-- q: open id="03bf7e1d" -->
   Explain why `test_failed_replace_leaves_original_intact` patches `os.replace` to raise, instead of simply writing a bad path.

   <details><summary>Answer</summary>

   Because the claim under test is about the *moment between fsync and replace*: patching `os.replace` stops time exactly there, with the temp file fully written, proving the destination still holds the original and the `finally` removes the temp file. A bad path fails earlier and proves nothing about that window.

   </details>

6. <!-- q: mcq id="bec6814d" -->
   Why two timeouts — `asyncio.timeout` around the await *and* `timeout=` passed to `urlopen`?

   - [ ] Redundancy for safety theatre
   - [x] The outer bounds the task's wait; the inner bounds the blocking socket call in its thread
   - [ ] One of them is ignored

   <details><summary>Answer</summary>

   They bound different waits. The socket timeout bounds the blocking call in its worker thread; the `asyncio.timeout` bounds how long the coroutine will wait for that thread's result before cancelling its await. A hung socket without the inner bound would hold the thread past the deadline.

   </details>

## Check your understanding: worked problems
<!-- bite: 8858e3d3-8c5b-4d35-9b3b-98c3fda0ac28 -->

1. <!-- q: exact id="abade030" answer="4" -->
   Twelve URLs are fetched behind `limit=3`, each fetch taking $0.05$s, assuming all twelve queue at once and ignoring overhead. How many batches run?

   <details><summary>Answer</summary>

   $\text{batches} = \dfrac{12}{3}$ (URLs divided by admitted at once, put the values in)

   $\text{batches} = 4$ (divide)

   $4$ batches — the semaphore peak [[languages/06-python/17-asyncio-in-depth|lesson 17]] measured at exactly its limit by the same arithmetic.

   </details>

2. <!-- q: exact id="29f497ca" answer="0.2" -->
   Continuing: four batches of $0.05$s each, ignoring overhead. What is the total fetching time?

   <details><summary>Answer</summary>

   $\text{total} = 4 \times 0.05$ (batches times one fetch each, put the values in)

   $\text{total} = 0.20$ (multiply)

   $0.20$s — against [[languages/06-python/17-asyncio-in-depth|lesson 17]]'s measured $0.203$s at peak $3$ over twelve fetches.

   </details>

3. <!-- q: exact id="eb0f6a62" answer="4" -->
   `--limit 5` admits $5$ fetches at once. $20$ URLs queue. Ignoring overhead, how many sequential batches do they form?

   <details><summary>Answer</summary>

   $\text{batches} = \dfrac{20}{5}$ (URLs divided by the limit, put the values in)

   $\text{batches} = 4$ (divide)

   $4$ batches — raising the bound from $3$ to $5$ cut the batch count from the twelve-URL case's shape; the bound is a dial you justify by measurement.

   </details>

4. <!-- q: gap id="83109a3c" answers="Semaphore" -->
   The bound on in-flight fetches is `asyncio.___(limit)`, acquired around each fetch.

   <details><summary>Answer</summary>

   `Semaphore`. It admits at most `limit` holders at once; the remaining tasks wait on it instead of opening connections.

   </details>

## Practice — independent task
<!-- bite: 3aff6a3a-f2c2-4640-bed7-4c459cb06c43 -->

In your `python-course/`:

1. Run the full command twice against your local stub: once with `--limit 1`, once with `--limit 10`, naming the same eight URLs (your `http.server` folder's files plus missing paths interleaved). Time both runs with `time.perf_counter` prints or your shell's `time`.
2. Break one fetch on purpose: add a `--url` for a port with nothing listening, and confirm the report gains an `ERROR` line while the other URLs still report statuses, in input order.

**Done when** the limit-$1$ run takes visibly longer wall time than limit-$10$ (same work, less overlap), the dead-port URL appears as an `ERROR` line without aborting the run, and `python -m pytest tests -q` still reads $13$ passed afterwards.

## Your project so far
<!-- bite: 09aff263-5277-414d-9ccd-4a0d5b292342 -->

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
├── logwatch/fetch.py      ← capstone 2: bounded concurrent URL summaries
├── logwatch/report.py     ← capstone 2: deterministic render, atomic write
├── logwatch/__main__.py   ← capstone 2: full command (replaces the interim one)
├── report.txt             ← capstone 2: written by the stub-server run; yours regenerate
├── tests/test_parser.py   ← capstone 2: fields, dash-bytes, malformed, fullmatch, file
├── tests/test_aggregate.py ← capstone 2: totals, classes, unique IPs, empty input
├── tests/test_report.py   ← capstone 2: deterministic render, replace, failed-replace proof
└── tests/test_fetch.py    ← capstone 2: stub server order/status, captured bad URL
```

## Tradeoffs, limits and extensions
<!-- bite: da573924-07db-4ff6-9b02-a9581dedef6a -->

The fetcher trades a thread per in-flight call (via `to_thread`) for staying in the standard library: no third-party async client, at the cost of thread-pool sizing becoming part of the design at large limits — the default bound of $5$ keeps the pool trivially small. An HTTP error status counts as a successful fetch with a disappointing status; if a future spec wanted "fail the run on any $5xx$ URL", that is a policy predicate over `UrlSummary`, not a fetcher change. The stub server proves shapes (order, status capture, error capture) on localhost; real latency, redirects beyond `urllib`'s defaults, TLS behaviour and server rate limits are reported, not run — the same honesty labels as [[languages/06-python/12-concurrency-and-the-gil|lesson 12]], [[languages/06-python/14-performance-and-the-runtime|lesson 14]] and [[languages/06-python/17-asyncio-in-depth|lesson 17]]. And the report's durability claim is process-crash atomicity (via same-folder replace); power-loss durability additionally needs the directory fsynced on some filesystems, named in [[languages/06-python/15-files-and-io|lesson 15]] and not claimed here.

## Before moving on
<!-- bite: 7d4ae6af-b454-463d-1920-b0a2e48a5f4f -->

The pipeline is complete and locked: bounded concurrent fetching with deadlines, an atomic report whose crash window is test-proven, and $13$ behavioural tests that passed before the entry point was replaced and still pass after. Logwatch does everything its spec promised — slowly, in one known place. The aggregator rescans a growing list for every new IP, which the sample log cannot feel and a real log will. Optimising it *now*, with the suite as the safety net and a profiler to point, is the correct order; optimising it before the tests would have been guessing.

**Done when** the stub-server run's report shows both URLs in argument order, `python -m pytest tests -q` reads $13$ passed, and you can name the line in `summarise` that a profiler will shortly accuse.

**Next:** [[languages/06-python/22-capstone-3-profiling-polish-and-shipping|22 — Capstone 3: Profiling, Polish and Shipping]]. Profile the aggregate, fix what the profile names (measuring again), add the README, and ship logwatch as a finished artefact.

## Related
<!-- bite: 1f584c2c-14b0-492f-9374-65dfc2b065cf -->

- [[languages/06-python/17-asyncio-in-depth|asyncio in depth]] — the TaskGroup, semaphore and timeout mechanisms in full
- [[languages/06-python/13-testing-and-tooling|testing and tooling]] — fixtures, `tmp_path`, patch-where-used
- [[languages/06-python/index|Python course]]

## About this lesson
<!-- bite: 624479cb-6d40-4276-93c0-2b4c1a7aec55 -->

- **Run-verified:** the complete programme assembled from this lesson's steps was built first in scratch and run on this machine's `python3` (Python 3.14.10, pytest 9.2.0 in the scratch environment): $13$ tests passed ($5$ parser, $3$ aggregator, $3$ report, $2$ fetcher against a `ThreadingHTTPServer` stub on `127.0.0.1`), the full command completed end to end against a local stub (statuses $200$ and $404$ in argument order, report written), and the failed-replace test confirmed the original survives with no temp file left. Lesson files are printed from the scratch files that ran; the final capstone lesson reports the independent re-extraction check. The Step 5 byte count ($712$) is the stub folder example's shape — your `http.server` folder's file size will differ; statuses and order are the claim.
- **Level:** Intermediate → Advanced. **Covers:** Capstone part 2 of 3 — bounded concurrent fetching (`TaskGroup`, semaphore, timeouts, `to_thread`), atomic report writing, pytest suite with a stub server.
- **Reported, not run:** real-network latency and rate limits, TLS and redirect behaviour beyond `urllib` defaults, thread-pool sizing at large limits, and power-loss durability beyond process-crash atomicity.

*Source: [reference] — built for this course Dec 2026 on the standard library only (`asyncio`, `urllib`, `http.server` for tests).*
