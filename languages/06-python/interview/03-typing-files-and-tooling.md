---
id: 0fc2000c-d94e-4901-8abe-e07d892a7583
kind: interview-bank
---

# Python Interview Questions: Typing, Files and Tooling

The production round: what annotations do and do not do, how tests earn their keep, and the file and packaging decisions that decide whether code survives contact with a different machine. Code snippets here were run on Python 3.14.10; checker findings are labelled as the lesson's measured runs where they stand.

## Typing as a contract

### Annotations are ignored at runtime
<!-- q: interview id="9031deb4" level="intermediate" hot="2" -->

Prove that type annotations do nothing at runtime. Then say what they *do* do.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Calling a function with the wrong type runs happily: `f("not-an-int")` for an `int` parameter returns the string untouched — the interpreter never checks.
- The proof lives on the function object: `f.__annotations__` is just a dict the decorator/definition machinery stored, `{'count': int, 'return': int}`, readable and ignorable.
- Annotations are a *contract for tools*: static checkers (mypy/pyright), editors, documentation generators and human readers — enforced by leaving the process, not by running inside it.
- Consequence: nothing crosses a trust boundary checked. Data from an API, a form or a file must be validated at the boundary (Pydantic-style models, explicit parsing), whatever you annotated.
- Modern spellings cost nothing: `list[str]`, `X | None`, evaluated lazily or stored — the runtime indifference is the same older and newer.

```python
def f(count: int) -> int:
    return count

print(f.__annotations__)   # {'count': <class 'int'>, 'return': <class 'int'>}
print(f("not-an-int"))     # not-an-int — runs anyway; nothing checked it
```

**Follow-up:** If annotations are inert, why annotate production code at all?

**Detail worth adding:** Because the checker is the enforcement, run in CI before the code ever meets traffic — the same split as a linter: runtime indifference, build-time teeth. The interview-grade answer names both halves (inert at runtime, checked statically) and the boundary consequence; either half alone is half an answer ([[languages/06-python/08-typing-and-type-hints|note 08]]).

**Revise:** [[languages/06-python/08-typing-and-type-hints|Typing and Type Hints]].

</details>

### Protocol versus ABC
<!-- q: interview id="e495f8d6" level="intermediate" hot="1" -->

When do you reach for `Protocol` instead of an abstract base class?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A `Protocol` checks *shape*: any class with the right methods satisfies it structurally, with no inheritance — duck typing made checkable, which matches how Python code actually gets reused.
- An ABC checks *lineage*: the class must inherit, and the base can enforce behaviour, shared state and `__init__` discipline that a protocol cannot.
- At runtime, `isinstance` against a protocol needs `@runtime_checkable`, and even then it checks method presence only, never signatures — a static-checker concept with a deliberately weak runtime shadow.
- Rule of thumb: `Protocol` for "anything that can be closed/read/written like this" (IO, storage, senders); ABC when the base class carries *implementation* you want every subclass to inherit.
- The failure mode to avoid is the "interface hierarchy" transplant: three ABC layers mirroring a Java design in a language whose reuse was never inheritance-first.

```python
from typing import Protocol, runtime_checkable

@runtime_checkable
class Closeable(Protocol):
    def close(self) -> None: ...

class File:
    def close(self) -> None: ...

print(isinstance(File(), Closeable))   # True — no inheritance needed
```

**Follow-up:** `@runtime_checkable` says `True` for a class whose `close` takes two arguments. What does that tell you about runtime checks?

**Detail worth adding:** That runtime protocol checks are presence checks, not contract checks — the signature is checked statically, by mypy/pyright, at build time (the same inert-at-runtime split as annotations). Relying on the runtime check for anything more than a coarse guard is relying on the weakest form of the contract ([[languages/06-python/08-typing-and-type-hints|note 08]]).

**Revise:** [[languages/06-python/08-typing-and-type-hints|Typing and Type Hints]].

</details>

### Narrowing and how it fails
<!-- q: interview id="59fe1a07" level="intermediate" hot="1" -->

Your checker accepts `if items is None: return` and then complains two lines later anyway. What is narrowing, and what breaks it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Narrowing is the checker refining a type along a guard: after `if items is None: return`, `items` is `list[int]` on the surviving path — the `is None` early return is the canonical form.
- The recognised guards are the simple ones: `is None` / `is not None`, `isinstance`, truthiness on containers, `assert` statements, and assignment of a narrower value.
- What breaks it: passing the variable into a closure or another function that could mutate it, aliasing (`y = items` then mutating `y`), attribute access (`self.items` can change between check and use), and any flow the checker cannot model — it then widens back or errors.
- The honest escapes are restructuring (bind to a local the checker can track, validate at the boundary into a typed model) — or a deliberate `assert` where the invariant is yours to state.
- At runtime none of this exists: narrowing is checker reasoning about `__annotations__`-stored intent, which is why a narrowed-guard bug pattern (check the attribute, use the attribute) still crashes in production.

```python
def total(items: list[int] | None) -> int:
    if items is None:
        return 0          # narrowed: items is list[int] below
    return sum(items)

print(total(None), total([1, 2, 3]))    # 0 6
```

**Follow-up:** The checker knows `self.items` is not `None` after your guard, yet still flags the later use. Why is it right to refuse?

**Detail worth adding:** Because between the guard and the use, any other code — a callback, another thread, a property with side effects — may rebind `self.items`; the checker refuses to promise what the program does not guarantee. Binding to a local (`items = self.items`, then guard the local) is the standard fix because the local's value cannot change behind the checker's back ([[languages/06-python/08-typing-and-type-hints|note 08]]).

**Revise:** [[languages/06-python/08-typing-and-type-hints|Typing and Type Hints]].

</details>

### `Unknown` versus `Any`
<!-- q: interview id="eaa1a9bf" level="intermediate" hot="1" -->

`json.loads` hands you a value your checker calls `Any`. Why is that different from `object`, and when does `Any` hurt?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `Any` disables checking *and spreads*: assign an `Any` into a typed variable and operations on it are unchecked everywhere downstream — one untyped boundary poisons the graph it touches.
- `object` is the top type with the opposite discipline: everything is an `object`, but you may do nothing with it until you narrow (`isinstance`, Protocol shape, explicit parsing).
- Library calls like `json.loads` return `Any` by design (the JSON value space has no static shape), so the discipline is: accept `Any` at the exact boundary line, validate/narrow it there into a `TypedDict`, dataclass or model, and let the rest of the program see only checked types.
- Untyped code produces `Unknown`-ish findings rather than `Any`: the checker is telling you the *absence* of a contract, which `--strict` turns into errors — the fix is annotating boundaries, not sprinkling `Any`.
- `cast` is the deliberate, greppable exception: it asserts a shape you verified by other means, and a reviewer can find every one.

```python
import json
from typing import Any

data: Any = json.loads('{"a": 1}')   # Any at the boundary — accepted here only
print(type(data), data["a"])         # <class 'dict'> 1 — runtime never checked it
```

**Follow-up:** A teammate "fixes" twenty checker errors by annotating everything `Any`. What have they actually shipped?

**Detail worth adding:** Silence, not safety. Each `Any` trades a checker error today for an unchecked runtime path tomorrow — the same alert-fatigue failure as ignoring the warnings, except now the tool reports green while checking nothing on those paths. The adoption rule from the lesson applies: strict on new/touched modules, tighten the rest module by module ([[languages/06-python/08-typing-and-type-hints|note 08]]).

**Revise:** [[languages/06-python/08-typing-and-type-hints|Typing and Type Hints]].

</details>

## Tests that earn their keep

### Fixtures and `parametrize` naming
<!-- q: interview id="0253c69a" level="intermediate" hot="1" -->

How do fixtures and `parametrize` change what a test suite looks like — and what makes a test name earn its place?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `parametrize` turns one function into a table of cases: each row is a *named* test (`test_status_parse[200-200]`), so edge cases cost one line and failures point at the exact row.
- Fixtures inject setup (`tmp_path`, a stub server, a seeded store) with explicit scope and teardown; the test body states arrangement/act/assert instead of rebuilding the world per test.
- Patch where it is *used*, not where it is defined — the importing module's namespace is the seam (`patch("signup.send_email")` when `signup` imported the name by value); getting this backwards is the classic "mock not called" mystery.
- Names state behaviour, not implementation: `test_dash_bytes_means_zero` survives a refactor; `test_parse_line_2` dies with the line numbers. A failing name should read as the broken promise.
- `capsys` for stdout, `monkeypatch` for environment/attributes, markers (`slow`) for CI splits — the tooling serves the naming, never the reverse.

```python
import pytest

@pytest.mark.parametrize(
    "raw,expected",
    [("200", 200), ("404", 404), ("abc", None)],
)
def test_status_parse(raw, expected):
    assert (int(raw) if raw.isdigit() else None) == expected
```

**Follow-up:** Your fixture builds a database handle for every test in the module. Three tests run in $0.1$s and one in $40$s. What went wrong?

**Detail worth adding:** Scope and lifecycle: a per-test fixture that does per-suite work (or a suite-scoped fixture that leaks state between tests) — the fix is choosing scope deliberately (`function` by default, `module`/`session` only for immutable setup) and isolating mutable state per test, e.g. `tmp_path` per test. The slow test then names itself in the failure list instead of hiding in the suite ([[languages/06-python/13-testing-and-tooling|note 13]]).

**Revise:** [[languages/06-python/13-testing-and-tooling|Testing and Tooling]].

</details>

### Coverage honesty
<!-- q: interview id="82145e60" level="intermediate" hot="1" -->

The suite reports $100\%$ coverage. Production still crashes on an edge case. Explain.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Coverage measures which lines *ran*, not what was *checked*: a test can execute a line and assert nothing about its result — $100\%$ line coverage with vacuous assertions is $0\%$ verification.
- Line coverage also misses branches: both sides of an `if`, the `except` path, the loop-never-runs case — branch coverage is the stricter claim, and error paths are where production crashes live.
- The dishonest move is chasing the number (pragma no-covers, assertion-free tests, testing the mock instead of the behaviour); the honest move is reading the uncovered lines as a *list of untested promises* and asking which deserve a case.
- Generated code, defensive `assert`s and platform branches legitimately sit outside the number — the honest report names its exclusions instead of hiding them.
- Coverage gates belong in CI as a floor against regression, with the real argument made by assertions on error paths and boundary values.

```python
def parse_status(raw: str) -> int | None:
    if raw.isdigit():
        return int(raw)
    return None        # ← line coverage sees this run;
                       #   only an assert ("abc" case) verifies it
```

**Follow-up:** Line and branch coverage both read $100\%$. Can the code still be wrong on an untested *value*?

**Detail worth adding:** Yes — coverage is about control flow, not input values: `parse_status("999999")` exercises no new line. That is what `parametrize` tables and boundary values are for (the $0$, $-1$, huge and empty cases), and why the lesson's rule is "coverage measures what ran, not what was checked" ([[languages/06-python/13-testing-and-tooling|note 13]]).

**Revise:** [[languages/06-python/13-testing-and-tooling|Testing and Tooling]].

</details>

## Files, secrets and packages

### Encoding defaults and error handlers
<!-- q: interview id="819f37fe" level="intermediate" hot="2" -->

`open(path)` works on your laptop and corrupts text in production. What defaults bit you, and what do you write instead?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Text mode without an explicit encoding uses the locale-preferred encoding, which differs by platform and container image — UTF-8 on the laptop, something else (or ASCII under `LANG=C`) in production, where non-ASCII text then raises or mojibakes.
- The rule is one line: always `encoding="utf-8"` for text you produce or consume across machines. (The crash-safety half — atomic writes — is the file-01 question; this one is about bytes meaning the same thing everywhere.)
- `errors=` chooses the failure mode on undecodable bytes: the default `"strict"` raises (usually what you want for data correctness); `"replace"` silently substitutes `�` and corrupts quietly — a debugging nightmare either way if unchosen.
- Newlines also translate in text mode (universal newlines on read; platform separators on write) — for CSV, hashes and protocols, open in binary (`"rb"`) or set `newline=""` and own the bytes yourself.
- Path handling is part of the same discipline: `pathlib` joins, `resolve()` before trusting a path, and refusing traversal outside the intended folder.

```python
import locale
from pathlib import Path

print(locale.getpreferredencoding(False))   # whatever this machine defaults to
Path("note.txt").write_text("café", encoding="utf-8")  # explicit, everywhere
print(Path("note.txt").read_text(encoding="utf-8"))    # café — round-trips
```

**Follow-up:** The file is JSON full of `\uXXXX` escapes and reads fine in binary. Why still prefer text mode with the encoding named?

**Detail worth adding:** Because the encoding declaration is documentation the *next* reader (human or tool, possibly on another platform) can trust — binary mode reads the same bytes today and invites the next maintainer to decode them with a guessed encoding tomorrow. Named encoding is a contract; guessed encoding is a coincidence ([[languages/06-python/15-files-and-io|note 15]]).

**Revise:** [[languages/06-python/15-files-and-io|Files and I/O]].

</details>

### `secrets` versus `random`
<!-- q: interview id="f26e8ac6" level="intermediate" hot="1" -->

A token generator uses `random.randint`. It passes every functional test. What is wrong?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `random` is a deterministic Mersenne Twister: seed it (or observe enough outputs) and the next values are predictable — `random.seed(42)` reproduces the identical sequence, shown below.
- Anything an attacker would like to guess — session tokens, password-reset links, API keys, OTPs — must come from `secrets`, which draws on the operating system's cryptographic entropy source.
- The failure is invisible functionally: lengths, formats and uniqueness all pass tests; predictability only shows against an adversary who models the generator.
- `secrets` also offers the right shapes directly: `token_hex`, `token_urlsafe`, `choice` over an alphabet for codes.
- Rule: `random` for simulations, shuffles and jitter (predictability harmless, reproducibility a feature); `secrets` for anything crossing a trust boundary.

```python
import random, secrets

random.seed(42)
first = random.random()
random.seed(42)
print(first == random.random())        # True — fully reproducible

a, b = secrets.token_hex(8), secrets.token_hex(8)
print(a != b, len(a))                  # True 16 — fresh entropy, different tokens
```

**Follow-up:** You seeded `random` from `secrets` once at startup. Is the stream now safe?

**Detail worth adding:** No — seeding well does not fix a predictable *algorithm*: Mersenne Twister state is recoverable from observed outputs regardless of how the seed was chosen. Entropy at the source (`secrets`/`os.urandom`) per token is the requirement, not a well-chosen seed ([[languages/06-python/11-the-standard-library|note 11]]).

**Revise:** [[languages/06-python/11-the-standard-library|The Standard Library]].

</details>

### Modules, `src/` layout and `-m`
<!-- q: interview id="1ce29588" level="intermediate" hot="1" -->

Why do serious projects use a `src/` layout, and what does `python -m pkg` buy you over `python pkg/main.py`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Without `src/`, running from the project root puts the root on `sys.path`, so `import mypackage` resolves to the *source folder* instead of the installed package — it works locally and breaks installed, hiding packaging errors until release.
- The `src/` layout forces the import to resolve through the install (editable or wheel), so tests exercise what users get; the classic symptom it prevents is "works from the repo, import error after pip install".
- `python -m pkg` runs the package as a module: relative imports resolve against the package, `__package__` is set, and cwd `sys.path[0]` accidents disappear — `python pkg/main.py` breaks relative imports by design.
- `__init__.py` is the public face: what it re-exports is the API; everything else is internal, whatever its module path.
- The search order itself is knowable: script directory / cwd, then `PYTHONPATH`, then site-packages — most "why is it importing the wrong file" bugs are a stray same-named file early in that order (the shadowing trap).

```text
src/
└── logwatch/
    ├── __init__.py      ← public face: __version__, re-exports
    ├── __main__.py      ← python -m logwatch lands here
    └── parser.py
```

**Follow-up:** A stray `json.py` in your project folder breaks imports only when you run from that folder. Mechanism?

**Detail worth adding:** The script/cwd directory leads `sys.path`, and it precedes the standard library, so your `json.py` shadows the real `json` for everything imported afterwards in that process — circular-looking `ImportError`s and missing attributes included. Deleting the shadow (and knowing the order) is the fix the lesson demonstrates by doing it ([[languages/06-python/10-modules-packages-and-imports|note 10]]).

**Revise:** [[languages/06-python/10-modules-packages-and-imports|Modules, Packages and Imports]].

</details>

### Packaging: user versus publisher
<!-- q: interview id="3175079c" level="advanced" hot="1" -->

Distinguish using packages from publishing them. What does each side actually involve?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- As a *user*: declare ranges in `pyproject.toml`, record exact versions in a lockfile, install into an isolated environment (`venv`/`uv`), and read what `pip list` resolved — reproducibility is the whole job.
- As a *publisher*: build a distribution (wheel + sdist) with a build backend, declare metadata (name, version, dependencies, readme, licence), and upload to an index (PyPI) with credentials that never live in the repo.
- The vault's honest line: user-side packaging is taught and practised here; publishing *as a publisher* (building and uploading to PyPI) is a named gap, reported but not built — say so plainly rather than implying the tutorial covered it.
- Version ranges are promises: `>=`, `<` bounds and upper pins decide whether an install today resembles an install next year; the lockfile is where the promise becomes a fact.
- `src/` layout (previous question) is what makes the built artefact identical to what was tested — the publisher's concern leaking into the user's daily work.

```python
import tomllib

manifest = tomllib.loads("""
[project]
name = "logwatch"
version = "1.0.0"
requires-python = ">=3.11"
dependencies = []
""")
print(manifest["project"]["name"], manifest["project"]["version"])
# logwatch 1.0.0 — declared here; a lockfile records what was resolved
```

**Follow-up:** Two installs from the same `pyproject.toml` a month apart differ. Which file was missing?

**Detail worth adding:** The lockfile. Ranges permit drift by design (that is their purpose — security fixes flow in); the lock records the exact resolved set that was tested. Shipping ranges without a lock makes "works on my machine" a scheduled event, while *library* publishing deliberately ships ranges and lets applications lock ([[languages/06-python/01-installing-and-setting-up-python|lesson 01]]).

**Revise:** [[languages/06-python/01-installing-and-setting-up-python|Installing and Setting Up Python]].

</details>

## Related
- [[languages/06-python/index|the Python course]]
- [[languages/06-python/interview/01-the-python-round|The Python Round]] — the language questions
- [[languages/06-python/interview/02-concurrency-and-runtime|Concurrency and the Runtime]] — the runtime round

*Source: [reference] — subjects from the converted lessons; checker and runtime claims measured where labelled.*
