---
id: bbc34816-ce4b-454f-b7bd-1c9439bee68c
---

# The Standard Library

**The standard library is what Python ships with the interpreter — `pathlib` for paths, `secrets` for tokens, `logging` for records.**

## Before you start
<!-- bite: bce4a7a3-871b-413c-a8c9-151d68c98b7e -->

You should be able to import modules and read a traceback from [[languages/06-python/10-modules-packages-and-imports|10 — Modules, Packages and Imports]], count and group with `collections` from [[languages/06-python/03-built-in-types-and-collections|03 — Built-in Types and Collections]], stream with generators from [[languages/06-python/06-iterators-generators-and-comprehensions|06 — Iterators, Generators and Comprehensions]], and open a file with `with` as [[languages/06-python/07-decorators-and-context-managers|lesson 07]] used it.

After this lesson you will be able to:

1. Work with paths as objects — join, test, read, write, glob — using `pathlib` in a temporary folder.
2. Store and compute times in UTC with timezone-aware datetimes, converting to named local zones only for display.
3. Round-trip data through `json`, and name what it refuses to serialise and the quick fix.
4. Pick the shipped module for a stated problem — subprocess, logging, arguments, tokens — and say why `secrets`, never `random`, guards anything guessable.

## What the standard library is
<!-- bite: 4f03d160-0c72-4a2b-a19f-3ba44e2c6280 -->

Every script in `python-course/` so far has imported its way through the standard library — `tempfile`, `subprocess`, `logging`, `zoneinfo` — without ceremony, because that is the point: Python ships a large standard library, and a real part of writing good Python is **knowing what's already there.** The failure mode isn't ignorance of syntax, it's hand-rolling something the stdlib does correctly. This lesson is the tour by problem, with the dated corners named as plainly as the treasures.

## Think of it like this
<!-- bite: cfbabddb-8073-403f-bb58-a22f41f2e8f2 -->

Think of the standard library as a well-kept kitchen drawer: knives already sharpened, measuring jugs marked, a thermometer, cling film, labels. You do not forge a knife to cut bread, and you do not guess at oven temperature when a probe is in the drawer. Most of cooking well is knowing what the drawer already holds.

**Where the analogy stops working.** Kitchens rarely keep two kinds of knife side by side, but the standard library does: older generations sit next to their replacements — `os.path` beside `pathlib`, `random` beside `secrets`, fixed offsets beside named zones. Everything older still works. Knowing which generation to reach for, not merely that something exists, is the skill this lesson teaches.

## Where we stopped
<!-- bite: 70e3d26d-8fb2-45cc-8dc9-95751a8855bf -->

`python-course/` holds [[languages/06-python/01-installing-and-setting-up-python|lesson 01]]–[[languages/06-python/10-modules-packages-and-imports|lesson 10]], ending with `import_cache_check.py`, `shadow_check.py`, `circular_demo.py` and `relative_and_package.py`. Its scripts already lean on the library scattered through nine lessons; none of that leaning is collected in one place yet. This lesson adds four scripts — paths, times, JSON, and tokens — that between them cover the modules you will reach for weekly.

## Terms used in this lesson
<!-- bite: 6c90aa7d-3931-4904-afe8-bcc10486dd6d -->

1. **Standard library**: The modules shipped with the interpreter itself — no install step, present in every environment from [[languages/06-python/01-installing-and-setting-up-python|lesson 01]] onwards. `pathlib`, `json`, `tempfile` and `secrets` are all in it.
2. **`pathlib` and `Path`**: Paths as objects rather than strings. The `/` operator joins components on every platform; methods test, read, write and glob.
3. **Naive and aware datetimes**: A naive datetime carries no `tzinfo` and says which timezone it belongs to nowhere. An aware one carries its zone, and arithmetic and comparison know the difference — mixing the two raises `TypeError`.
4. **UTC and named zones**: Store and compute in UTC, convert to a named zone such as `Africa/Lagos` only for display. Named zones know daylight saving; a fixed offset does not.
5. **`json` round trip**: `loads` and `dumps` convert between text and Python objects; `load` and `dump` do the same with file objects. `dumps` refuses sets, datetimes and your own classes unless taught otherwise.
## Terms used in this lesson: running and recording
<!-- bite: 85044dc1-c5b7-4b35-a22d-778834bed42d -->

6. **`secrets` versus `random`**: `random` is a fast, reproducible, predictable generator for games and tests. `secrets` draws from the operating system's secure randomness, for tokens, passwords and session IDs.
7. **`subprocess.run`**: Runs another program from Python. A list of arguments, `check=True` to raise on failure, `text=True` for strings instead of bytes.
8. **`logging`**: Records with levels, timestamps and module names, routed without changing call sites. Messages use `%s` placeholders so formatting is deferred until a record is actually emitted.

## `pathlib` — always, over `os.path`
<!-- bite: 77730b13-4193-4b66-8fad-2186b1e9d918 -->

```python
from pathlib import Path

p = Path("data") / "raw" / "input.csv"     # the / operator joins, cross-platform
print(p.suffix, p.stem, p.parent)          # .csv  input  data/raw
print(p.exists(), p.is_file())             # False False — until the file is made
```

The rest of the vocabulary, each line run for real in worked example 1: `p.read_text()` and `p.write_text(content)` are open, read or write, and close in one call; `p.mkdir(parents=True, exist_ok=True)` creates the parents and tolerates an existing folder; `list(p.parent.glob("*.csv"))` lists one level, and `list(Path(".").rglob("*.py"))` recurses.

**`pathlib` replaces `os.path` entirely** for new code — paths are objects with methods, not strings you `os.path.join`. It's what to reach for in every script.

**Done when** you can build a three-part path, read its suffix and parent, and say which two calls above replace an `open` block.

## `datetime` — and the timezone rule
<!-- bite: 449353dc-f88b-467e-a591-c3644617051c -->

```python
from datetime import datetime, timezone, timedelta

datetime.now(timezone.utc)              # timezone-AWARE
datetime.now()                          # naive — no timezone attached
datetime.now(timezone.utc) + timedelta(days=7)
```

**The rule that prevents an entire bug class: store and compute in UTC, convert to local only for display.** A *naive* datetime (no tzinfo) is ambiguous, and comparing or adding naive to aware raises `TypeError` — worked example 2 catches exactly that.

## `datetime` — and the timezone rule: named zones
<!-- bite: d913ea66-3be2-47cc-b932-def7037e8537 -->

`zoneinfo` (3.9+) gives you the named-zone database without a dependency:

```python
from datetime import datetime
from zoneinfo import ZoneInfo
datetime.now(ZoneInfo("Africa/Lagos"))
```

Use named zones rather than fixed UTC offsets — offsets don't know about daylight saving, and "UTC+1" is a different thing from "Europe/London", which is UTC+0 in winter and UTC+1 in summer.

**Done when** you can say why `datetime.now()` with no argument is a bug waiting for a second machine, and which module fixes it.

## `json`
<!-- bite: 43c7c52f-2f79-4b7e-8727-beac6597ec52 -->

Schematic fragment — `text` and `file_obj` stand for yours:

```python
import json
data = json.loads(text)                  # string  → Python
text = json.dumps(data, indent=2)        # Python → string
data = json.load(file_obj)               # note: load/dump take file objects
```

`json.dumps` fails on `datetime`, `Decimal`, `set` and your own classes — pass `default=str` for a quick fix, or a custom encoder for a real one. Worked example 3 runs the set failure and the `default=str` fix. For anything with a schema, validate rather than trusting: `pydantic` → [[backend/frameworks/fastapi/02-the-core-backend/002-fastapi|FastAPI]].

**Done when** you can match each of the four functions to its input and output without looking.

## `collections`, `itertools`, `functools`
<!-- bite: eede9f10-6f9c-41b1-bb32-9157e224f1ea -->

Covered in [[languages/06-python/03-built-in-types-and-collections|note 03]] and [[languages/06-python/06-iterators-generators-and-comprehensions|note 06]]. The `functools` highlights beyond [[languages/06-python/07-decorators-and-context-managers|lesson 07]]'s `cache`, `lru_cache` and `wraps`, runnable as printed:

```python
from functools import partial, reduce, cache, lru_cache, wraps, singledispatch


def add(a, b):
    return a + b


add_ten = partial(add, 10)              # pre-fill arguments; returns a new callable
print(add_ten(5))                       # 15
print(reduce(add, [1, 2, 3, 4]))        # 10 — a fold; sum(items) is usually clearer
```

**`partial(func, arg1)`** pre-fills leading arguments and returns a new callable. **`reduce(operator.add, items)`** folds a collection into one value — usually `sum()` or `math.prod()` says it more clearly, which is why `reduce` is the third choice, not the first.

## `dataclasses` and `enum`
<!-- bite: 0852e40a-eba3-4289-a056-221fdc215576 -->

```python
from enum import StrEnum


class Status(StrEnum):                   # 3.11+; compares equal to its string value
    ACTIVE = "active"
    SUSPENDED = "suspended"


print(Status.ACTIVE, Status.ACTIVE == "active")   # active True
```

**Use an enum instead of magic strings.** Typos become `AttributeError` at the point of the mistake — `Status.ACTVE` refuses immediately — instead of a silent comparison that's always `False`, which is the kind of bug that survives code review. `StrEnum` members are strings, so they drop into JSON and formatting without unwrapping. For the `dataclasses` half of the heading: [[languages/06-python/05-classes-and-the-object-model|lesson 05]] already ran them — generated `__init__`, `__repr__` and `__eq__` for plain data records — and they remain the default for a data-carrying class.

**Done when** you can give one case where a magic string survives review and the enum version does not.

## `subprocess`
<!-- bite: 2044fd4b-43dc-4401-b47d-27e56021ef19 -->

Fragment — `git` stands for whatever program your own script drives; the list form is the lesson:

```python
import subprocess

result = subprocess.run(
    ["git", "status", "--short"],        # a LIST, not a string
    capture_output=True, text=True, check=True,
)
print(result.stdout)
```

Three things that matter:

- **Pass a list, not a string.** `shell=True` with interpolated input is command injection → [[cybersecurity/04-web-security/01-input-validation-and-output-encoding/index|input validation]]
- **`check=True`** raises on a non-zero exit. Without it, failures are silent — success and failure look identical until you read `returncode`.
- **`text=True`** gives you `str` instead of `bytes`.

## `logging`
<!-- bite: cf6186d4-9193-4060-abec-36fca2b17040 -->

Fragment — `count` stands for your own counter:

```python
import logging
log = logging.getLogger(__name__)        # per-module logger

log.info("processing %s items", count)   # lazy — formatted only if emitted
log.exception("failed")                  # inside except: includes the traceback
```

**Use `logging`, not `print`, for anything long-lived.** You get levels, timestamps, module names, and routing to files or a collector without changing call sites → [[devops/07-observability/index|observability]].

**Use `%s` placeholders rather than f-strings in log calls.** With an f-string the message is formatted — `__str__` and all — even when the level is disabled and nothing will be emitted; with placeholders, the formatting is deferred until a record is actually emitted. (The arguments themselves are still evaluated at the call site; it is the formatting that is lazy.) On a hot path that's real cost.

## `logging`: configure once, at the entry point
<!-- bite: c7e4e186-75c7-404a-a1f6-9e83988969b3 -->

**Configure once, at the entry point** — never in a library module, which would hijack the application's configuration. A library gets `logging.getLogger(__name__)` and emits; the program that runs it decides levels, handlers and destinations, once. And `log.exception(...)` belongs *inside* an `except` handler, where it records the traceback automatically → [[languages/06-python/09-errors-and-exceptions|lesson 09]] ran it that way. Outside a handler there is no traceback to attach, and the call records only the message.

**Done when** you can say who configures logging in a library-plus-program pair, and why the library must not.

## `argparse`
<!-- bite: b724dbf5-e0a2-479f-ab7b-2443c572b89f -->

Fragment — run as a script it reads your real command line, so the shape is what matters here:

```python
import argparse
p = argparse.ArgumentParser(description="Process files.")
p.add_argument("input", type=Path)
p.add_argument("-v", "--verbose", action="store_true")
args = p.parse_args()
```

Free `--help`, type conversion and validation. `type=Path` converts the argument to a `Path` before your code sees it; `action="store_true"` makes the flag a boolean that defaults to `False`. For anything bigger, `click` or `typer` (third-party) are nicer, but `argparse` needs no dependency.

**Done when** you can add one optional argument with a type conversion to the fragment, in your head, without guessing its attribute name.

## The rest, by problem
<!-- bite: dc78a9bd-36ef-41ae-8b94-3802ef04cecb -->

| Need | Module |
|---|---|
| CSV | `csv` |
| SQL, zero setup | `sqlite3` → [[databases/index\|databases]] |
| Hashing, HMAC | `hashlib`, `hmac`, `secrets` |
| **Tokens, passwords** | **`secrets`** — never `random` |
| Regular expressions | `re` |
| Temp files/dirs | `tempfile` |
| Zip/tar | `zipfile`, `tarfile` |
| Config files | `configparser`, `tomllib` (3.11+, read-only) |
| Decimal money | `decimal` → [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1\|floating point]] |
| Concurrency | `threading`, `asyncio`, `multiprocessing`, `concurrent.futures` → [[languages/06-python/12-concurrency-and-the-gil\|lesson 12]] |
| Timing/profiling | `time.perf_counter`, `timeit`, `cProfile` → [[languages/06-python/14-performance-and-the-runtime\|lesson 14]] |
| Tests | `unittest` (but use `pytest`) → [[languages/06-python/13-testing-and-tooling\|lesson 13]] |

## The rest, by problem: secrets against random
<!-- bite: f34ff426-0932-4235-bc8b-b2754ef39a3c -->

**`secrets` vs `random` is a security bug waiting to happen.** `random` is a Mersenne Twister — fast, reproducible, and **predictable from a few outputs**. Use `secrets` for tokens, passwords, session IDs and anything an attacker benefits from guessing → [[cybersecurity/05-cryptography/index|cryptography]]. Worked example 4 runs both generators side by side so the predictability is observed, not asserted.

## What's not in the box
<!-- bite: 07530115-d50a-4624-a983-d97ec5348d87 -->

Notably: HTTP clients (`urllib` exists and is unpleasant — use `requests` or `httpx`), a good CLI framework, an ORM, and anything numeric. The community defaults are so standard they're effectively part of the language.

**The stdlib also has genuinely dated corners.** Prefer `pathlib` over `os.path`, `subprocess.run` over `os.system`, `secrets` over `random` for anything sensitive, and `zoneinfo` over `pytz`. Each older alternative still works; each newer one is shorter, safer, or both, and reaching for the older spelling now is a review comment waiting to happen.

## Worked example 1: paths as objects, in a temporary folder
<!-- bite: 3efe6e39-6460-4abd-811d-8de53994af21 -->

Save as `pathlib_check.py` in `python-course/` and run it:

```python
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp) / "data" / "raw"
    folder.mkdir(parents=True, exist_ok=True)
    folder.mkdir(parents=True, exist_ok=True)   # harmless the second time

    p = folder / "input.csv"
    p.write_text("a,b\n1,2\n", encoding="utf-8")
    (folder / "other.csv").write_text("x\n", encoding="utf-8")
    (folder / "notes.txt").write_text("hi\n", encoding="utf-8")

    print("suffix:", p.suffix)
    print("stem:", p.stem)
    print("parent name:", p.parent.name)
    print("exists, is_file:", p.exists(), p.is_file())
    print("read back:", p.read_text(encoding="utf-8").splitlines())
    print("csv files:", sorted(x.name for x in folder.glob("*.csv")))
    print("all files:", sorted(x.name for x in folder.iterdir()))
```

Every line the step promised, observed: `/` joins across platforms, `mkdir(parents=True, exist_ok=True)` creates `data/raw` and then tolerates it, `write_text` and `read_text` handle the open-work-close cycle, and `glob("*.csv")` returns exactly the two CSV files. The whole folder vanishes with the `TemporaryDirectory` — no cleanup code of yours anywhere.

**Done when** you can point at the one call that replaces `os.path.join`, the one that replaces `open(...).write(...)`, and the one that replaces a directory listing filtered by hand.

## Worked example 2: aware times, and the naive trap
<!-- bite: 5e72cce7-4053-4000-91ff-09fabc88b10d -->

Save as `datetime_utc.py` and run it:

```python
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

aware = datetime.now(timezone.utc)
print("utc offset:", aware.utcoffset())
print("lagos offset:", datetime.now(ZoneInfo("Africa/Lagos")).utcoffset())
print("plus seven days:", (aware + timedelta(days=7) - aware).days)

try:
    aware + datetime.now()
except TypeError as e:
    print("aware plus naive:", type(e).__name__, "-", e)

try:
    aware > datetime.now()
except TypeError as e:
    print("aware compared to naive:", type(e).__name__)
```

The offsets are exact: UTC is $0$ hours from itself, Africa/Lagos is $1$ hour ahead all year — no daylight-saving changes to spring a surprise. Adding seven days and subtracting the start gives $7$ back. Then the trap, twice: arithmetic and comparison between an aware and a naive datetime both raise `TypeError`, because the naive one refuses to say which timezone it claims to be in. That refusal is the rule working as intended.

**Done when** you can explain why the `TypeError` is a feature — which bug it stopped, at the moment of comparison rather than a month later in a report.

## Worked example 3: JSON round trip, and the refusal
<!-- bite: eb69ca39-4111-438f-ad3b-bd53fc4bb32b -->

Save as `json_roundtrip.py` and run it:

```python
import io
import json
from datetime import datetime, timezone

payload = {"user": "Ada", "tags": ["a", "b"], "score": 12}

text = json.dumps(payload, indent=2)
print("dumps:")
print(text)
print("round trip equal:", json.loads(text) == payload)

buffer = io.StringIO()
json.dump(payload, buffer)
buffer.seek(0)
print("load from file object:", json.load(buffer) == payload)

try:
    json.dumps({"tags": {"a", "b"}})
except TypeError as e:
    print("set refused:", type(e).__name__, "-", e)

stamp = datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc)
print("datetime with default=str:", json.dumps({"at": stamp}, default=str))
```

The round trip is exact: text to object and back loses nothing the payload held. The file-object pair does the same dance through `dump` and `load`. Then the refusal — a `set` has no JSON form, and `dumps` says so with a `TypeError` rather than guessing. The quick fix, `default=str`, renders the datetime as its string; a real encoder would render it properly, and anything with a schema should be validated rather than trusted (the step above).

## Worked example 4: reproducible random, unguessable secrets
<!-- bite: 6e7c54ea-a655-4dfe-b977-42277c7aa35c -->

Save as `secrets_vs_random.py` and run it:

```python
import random
import secrets


def seeded_sequence():
    rng = random.Random(42)
    return [round(rng.random(), 6) for _ in range(3)]


print("random seed 42, first run:", seeded_sequence())
print("random seed 42, second run:", seeded_sequence())
print("sequences identical:", seeded_sequence() == seeded_sequence())

token_a = secrets.token_hex(16)
token_b = secrets.token_hex(16)
print("token hex lengths:", len(token_a), len(token_b))
print("secrets draws differ:", token_a != token_b)
print("modelled entropy bits:", 16 * 8)
```

The `random` sequences are identical because the seed is the whole story: anyone who knows the seed — or observes a few outputs of a Mersenne Twister — can continue the sequence. That is exactly what you want in a test and exactly what an attacker wants in a token. The `secrets` draws differ on every call; each is $32$ hex characters carrying a modelled $128$ bits of entropy ($16$ bytes times $8$), a count the diagram script asserts before drawing. The token values themselves are different every run — described, not promised, which is rather the point.

**Done when** you can say which generator a game, a test fixture, a password reset, and a session cookie each belong to, and why.

## Seeing the two generators
<!-- bite: 174401ca-3e4d-4c6e-b063-c522a2380f7c -->

Seed 42 twice against two secret draws: reproducibility and entropy, counted side by side.

![Random against secrets counted: a seeded random sequence repeats exactly so the same three values come back every run with seed 42, while two secrets token_hex 16 calls return different 32 character hex strings holding a modelled 128 bits of entropy](images/py-secrets-entropy.svg)

## The Python in this lesson
<!-- bite: 97acc36b-9774-4a56-94b0-1a4b2706fb26 -->

1. **`Path` operators and methods**: `/` joins; `.suffix`, `.stem`, `.parent`, `.exists()` and `.is_file()` inspect; `read_text` / `write_text`, `mkdir(parents=True, exist_ok=True)` and `glob` / `rglob` do the work `os.path` and `open` used to share between them.
2. **`datetime.now(timezone.utc)` and `ZoneInfo`**: Aware by construction. Store and compute in UTC; convert with `astimezone(ZoneInfo(...))` only to display.
3. **`json.loads` / `dumps` and `load` / `dump`**: The `s` pair works on strings, the bare pair on file objects. `default=str` is the quick fix for unserialisable values; refusals are `TypeError`.
4. **`secrets.token_hex(n)`**: $2n$ hex characters from $n$ secure bytes. `random.Random(seed)` repeats its sequence for any seed, on any machine.
5. **`subprocess.run(args, capture_output=True, text=True, check=True)`**: List form, strings back, non-zero exits raise. Never a shell string with interpolated input.
6. **`logging.getLogger(__name__)`**: One logger per module, configured once at the entry point. `%s` placeholders defer formatting; `log.exception` attaches the traceback inside a handler.

## Common pitfalls and traps
<!-- bite: b64ea77b-1d14-4089-acd8-8c2ca5991150 -->

1. **Naive datetimes.** `datetime.now()` with no zone is ambiguous, and the first comparison or addition against an aware value raises `TypeError` — in production, at the worst moment. Pass `timezone.utc`.
2. **Fixed offsets as timezones.** UTC+1 is not London and not Lagos in the months daylight saving moves the first and leaves the second. Named zones from `zoneinfo` know the calendar.
3. **Trusting parsed JSON.** `loads` gives you Python objects, not validated ones. Anything with a schema gets validated at the boundary; anything `dumps` refuses — sets, datetimes, your classes — gets a real encoder, not a silent `str()`.
## Common pitfalls and traps: the shipped-module ones
<!-- bite: 23d08f31-ed1a-4130-b806-2e9c10aa15e6 -->

4. **`random` for anything guessable.** Tokens, passwords, session IDs: `secrets`. `random` is reproducible by design, and a Mersenne Twister sequence can be continued from a few outputs.
5. **`subprocess` with a string and `shell=True`.** Interpolated input becomes command injection. A list of arguments keeps each argument an argument.
6. **f-string log messages and library-side configuration.** The f-string formats even when the level suppresses the record; a library that configures logging hijacks the host program's output. Placeholders, and configure at the entry point.

## Check your understanding
<!-- bite: 7ec950d3-a0ce-4c1d-b7d6-acc06b7fad21 -->

Try each one before you open the answer.

1. <!-- q: exact id="07820e06" answer="secrets" -->
   A password-reset token must be unguessable. Which module generates it — `random` or ___?

   <details><summary>Answer</summary>

   `secrets`. `random` is a reproducible Mersenne Twister whose sequence can be continued from a few outputs; `secrets` draws from the operating system's secure source.

   </details>

2. <!-- q: exact id="96240ab6" answer="TypeError" -->
   An aware UTC datetime is added to a naive `datetime.now()` result. What exception does Python raise?

   <details><summary>Answer</summary>

   `TypeError`. The naive value carries no timezone, so the operation refuses rather than guess — the bug class the UTC rule exists to prevent, caught at the comparison.

   </details>

3. <!-- q: mcq id="23528fb2" -->
   With `pathlib`, which expression joins `Path("data")` and `"raw"` on every platform?

   - [x] `Path("data") / "raw"`
   - [ ] `Path("data") + "raw"`
   - [ ] `"data".join("raw")`

   <details><summary>Answer</summary>

   The `/` operator. It builds the platform-correct separator for you, which is half of why `pathlib` replaced string joining with `os.path.join`.

   </details>

4. <!-- q: gap id="52f6d103" answers="loads" -->
   `json.___` converts a JSON string into Python objects.

   <details><summary>Answer</summary>

   `loads`. The `s` pair works on strings — `loads` string to Python, `dumps` Python to string — while `load` and `dump` take file objects.

   </details>

5. <!-- q: mcq id="b74edb6c" -->
   A `subprocess.run` call must fail loudly when the child exits non-zero, and hand back text. Which arguments do that?

   - [ ] `shell=True` and a formatted string
   - [x] A list of arguments, with `check=True` and `text=True`
   - [ ] `capture_output=False` and `check=False`

   <details><summary>Answer</summary>

   The list form with `check=True` and `text=True`: exits raise instead of passing silently, output arrives as `str`, and no shell ever interprets the arguments.

   </details>

6. <!-- q: open id="5388e1ba" -->
   Name the modern replacement for each dated corner: `os.path`, `os.system`, `random` for tokens, and `pytz`. What does each replacement buy?

   <details><summary>Answer</summary>

   `pathlib` over `os.path` — paths as objects with methods. `subprocess.run` over `os.system` — argument lists, captured output, checked exits. `secrets` over `random` for anything sensitive — unguessable draws instead of a reproducible sequence. `zoneinfo` over `pytz` — named zones, including daylight saving, with no dependency.

   </details>

## Check your understanding: worked problems
<!-- bite: 7c2361c5-8836-4af5-bad8-9d8f0c9351ee -->

1. <!-- q: exact id="03b9e1bb" answer="32" -->
   `secrets.token_hex(16)` is called. How many hex characters does it return?

   <details><summary>Answer</summary>

   $32$. Sixteen bytes become two hex characters each — and $16 \times 8 = 128$ modelled bits of entropy behind them.

   </details>

2. <!-- q: exact id="d6c8ca68" answer="1" -->
   `datetime.now(ZoneInfo("Africa/Lagos")).utcoffset()` is measured in whole hours. What offset, in hours, does it report all year?

   <details><summary>Answer</summary>

   $1$ hour. Lagos keeps a fixed UTC+1 with no daylight-saving changes, which is exactly the calendar knowledge a fixed offset cannot supply for other zones.

   </details>

3. <!-- q: exact id="dd5e955b" answer=".csv" -->
   For `p = Path("data/raw/input.csv")`, what is `p.suffix`?

   <details><summary>Answer</summary>

   `.csv` — the final component's extension, dot included, with `p.stem` holding `input` and `p.parent` holding `data/raw`.

   </details>

4. <!-- q: open id="45bec2f1" -->
   A test fixture and a session cookie both need random-looking values. Assign each to `random` or `secrets`, and predict what repeating the fixture's generation with the same seed produces.

   <details><summary>Answer</summary>

   The fixture belongs to seeded `random`: repeating it with seed $42$ reproduces the identical sequence every run, which is what makes the test deterministic. The session cookie belongs to `secrets`: each draw differs, carrying modelled entropy an attacker cannot reproduce from earlier outputs.

   </details>

## Practice — independent task
<!-- bite: f735af57-b1eb-4924-800a-d7429bb51cb6 -->

In your own `python-course/` folder, write `stdlib_report.py`:

1. With `pathlib`, write three lines into `report.txt` in the current folder (`write_text` with `encoding="utf-8"`), read them back with `read_text`, and assert the lines match. List the folder's `*.txt` files with `glob` and print their names sorted.
2. Print `datetime.now(timezone.utc)` and the same moment in `ZoneInfo("Africa/Lagos")` via `astimezone`, and assert the UTC offset is zero.
3. Round-trip `{"at": <an aware datetime>, "n": 3}` through `json.dumps(..., default=str)` and `loads`, asserting the `n` value survives; catch the `TypeError` from dumping a `set` and print its type name.
4. Make a token with `secrets.token_hex(8)`, assert its length is $16$, and print only its length — the value itself is this run's secret, not a fixture.

**Done when** the script runs clean from the folder, every path operation goes through `Path`, no naive datetime appears, and the token's length — never its value copied into a fixture — is what the output proves.

## Your project so far
<!-- bite: 5fa4620f-8563-4014-8494-ceb103513652 -->

```text
python-course/
├── .venv/                 ← this project's own interpreter link and site-packages; never shared
├── .gitignore             ← names .venv, because the environment is build output
├── pyproject.toml         ← declared ranges: the floor version and the packages accepted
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
├── pathlib_check.py       ← worked example 1: joins, mkdir, read, glob
├── datetime_utc.py        ← worked example 2: offsets exact, naive refused
├── json_roundtrip.py      ← worked example 3: round trip, refusal, default=str
└── secrets_vs_random.py   ← worked example 4: seed 42 repeats, tokens differ
```

## Tradeoffs, limits and extensions
<!-- bite: 8ab34e54-06cc-46d2-b2ad-aacca3bf0fb4 -->

The library's two generations are its standing tradeoff: the older spelling always works and always reads worse — `os.path.join` where `/` does, a shell string where a list is safe, a fixed offset where a named zone knows the calendar. Reaching for the modern generation costs nothing at runtime and buys correctness at the boundaries (paths, times, tokens, child processes) where the older spelling quietly fails. What the box does not hold is equally load-bearing: no pleasant HTTP client, no CLI framework worth the name, no ORM, nothing numeric — for those, `requests` or `httpx`, `click` or `typer`, and the data stack exist precisely because the community defaults became effectively part of the language. Knowing the boundary of the drawer is part of knowing the drawer.

## Before moving on
<!-- bite: 01da70e1-2de9-43c4-b8fd-fbfdef565a51 -->

Paths, times, JSON and tokens now run from the shipped drawer instead of hand-rolled imitations, and the dated corners are named well enough to stop reaching for them. One property of the interpreter has shadowed every lesson since the first — the lock that decides what threads can and cannot parallelise.

**Next:** [[languages/06-python/12-concurrency-and-the-gil|12 — Concurrency and the GIL]]. Why threads wait beautifully and compute badly, and the three models that follow from it.

## Related
<!-- bite: 4abdb43b-49fd-4251-bd00-2e5ad43d9228 -->
- [[languages/06-python/12-concurrency-and-the-gil|concurrency]] — `asyncio` and friends
- [[languages/06-python/13-testing-and-tooling|testing and tooling]] — the third-party layer
- [[devops/01-linux/12-bash-scripting|bash scripting]] — when a shell script should have been Python
- [[machine-learning/02-python-and-data-tools/index|Python for data]] — the numeric stack

## About this lesson
<!-- bite: 9664a42e-0e3e-41bd-9ee3-a64997ffb50c -->

- **Run-verified:** every complete program printed here was run with this machine's `python3` (Python 3.14.10) using only the standard library — `pathlib_check.py`, `datetime_utc.py` (offsets $0$ and $1$ hour observed, naive arithmetic and comparison both `TypeError`), `json_roundtrip.py` (round trips equal, set refused, `default=str` rendering) and `secrets_vs_random.py` (seed $42$ sequences identical, token lengths $32$, draws differ; entropy $128$ bits is a modelled count, asserted as $16 \times 8$). The `git status` subprocess snippet and the `argparse` fragment are labelled fragments — the subprocess behaviour itself (`check=True` raising on a non-zero child, `text=True`, list form) was verified in scratch with a `sys.executable` child. The `functools` step block is complete and was run as printed.
- **Level:** Intermediate. "Batteries included" — the modules worth knowing by name, and the ones that have been superseded.

*Source: [reference] — from the Python standard library documentation.*
