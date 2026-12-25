---
id: 522c5f19-9273-4d40-8aa7-8a6216ec9ff6
---

# Testing and Tooling

**Testing and tooling are the outside checks that replace compile-time safety in Python: tests prove behaviour, and linters, formatters and type checkers keep the code changeable.**

## Before you start
<!-- bite: eb752716-5ace-4759-96f0-ff88e9ffcfc7 -->

You should be able to activate the `python-course/` environment and install its declared dev packages from [[languages/06-python/01-installing-and-setting-up-python|01 — Installing and Setting Up Python]], where `pyproject.toml` already declares a `dev` group holding pytest, ruff and mypy. You should also know what a type hint does not check from [[languages/06-python/08-typing-and-type-hints|08 — Typing and Type Hints]], and have met `with` blocks and exceptions from [[languages/06-python/07-decorators-and-context-managers|lesson 07]] and [[languages/06-python/09-errors-and-exceptions|lesson 09]].

After this lesson you will be able to:

1. Write a pytest test with parametrised cases and a `pytest.raises` check, and read its assert-rewriting output when it fails.
2. Build a test fixture with `yield`, explain function scope against session scope, and say where shared fixtures live.
3. Patch a function where it is *used*, after watching the patch-where-defined version fail.
4. Split the tooling correctly: fast hooks on staged files before a commit, the full suite in CI on push.

## What testing and tooling are
<!-- bite: 517b0e74-bbc3-41a5-bbee-1d6dca82c74b -->

What protects a Python codebase where a compiled language is protected by its compiler? [[languages/06-python/08-typing-and-type-hints|Lesson 08]] ended with the uncomfortable half of that answer: the interpreter ignores annotations, so a wrong type, a renamed function, a missing argument all survive until runtime. **The tooling is what replaces compile-time checking**, and a codebase without it is genuinely harder to change than an equivalent one in a compiled language. Tests are the load-bearing half — they state what the code must do and fail loudly when it stops — and around them sit the smaller tools that keep the codebase tidy enough for those tests to stay readable: a linter and formatter, a type checker, coverage as a finder of gaps, and hooks that run the fast checks before every commit.

## Think of it like this
<!-- bite: 3540629b-3aef-4ca3-b1ae-8e9e8ed45bfa -->

Think of a theatre rehearsal before opening night. The dress rehearsal is the test suite: every scene run end to end, in order, with the props that will actually be on stage, so a dropped cue shows up in rehearsal instead of in front of an audience. The stage manager's checklist — props reset, costumes hung, notes pinned where the next person will see them — is the tooling around it: nobody's job, everybody's habit, and the reason the rehearsal itself stays usable night after night.

**Where the analogy stops working.** A rehearsal only proves the scenes you run, in the conditions you run them — which is exactly the coverage warning below: code that merely *ran* during a test proves nothing unless an assert checked what it did. And a checklist cannot rewrite itself: the hooks in this lesson run because they are installed deliberately, in files that travel with the project.

## Where we stopped
<!-- bite: 146cd3d4-39e3-46a5-9855-e1e8128fd590 -->

`python-course/` holds [[languages/06-python/01-installing-and-setting-up-python|lesson 01]]–[[languages/06-python/12-concurrency-and-the-gil|lesson 12]], ending with `gil_cpu_timing.py`, `waiting_overlap.py` and `async_blocking.py`. Every one of those scripts was checked by running it once, by hand, in the lesson that introduced it — and nothing in the folder would catch a break if you edited one tomorrow. This lesson gives the folder its first `tests/` folder, three small modules for those tests to aim at, and the config that runs the suite with one command.

## Terms used in this lesson
<!-- bite: 96c4012a-edc4-45ab-8d10-91013e6faa38 -->

1. **Test**: A function whose asserts state what a piece of code must do. It passes when every assert holds and fails with a rewritten message showing both sides of the comparison that broke.
2. **Assertion, or assert**: A statement claiming a value has a stated property — `assert add(2, 3) == 5`. In pytest a failed assert is reported with the actual values substituted in, which is what makes failures readable.
3. **Fixture**: Set-up (and tear-down) that a test requests **by naming it as a parameter**. pytest builds it, hands it over, runs the test, then runs the teardown half.
4. **Scope**: How often a fixture is built. `function` (the default) builds it per test; `session` builds it once for the whole run; `class` and `module` sit between.
## Terms used in this lesson: cases, doubles and hooks
<!-- bite: d9af39dc-eca7-4e36-998a-3bc33ca6a256 -->

5. **Parametrise**: `@pytest.mark.parametrize` runs one test function once per row of cases, each reported separately. Four rows are four tests wearing one name.
6. **Marker**: A label on a test, such as `@pytest.mark.slow`, that selects which tests a run includes — `pytest -m "not slow"`. Custom markers must be registered in the config, or `--strict-markers` rejects them.
7. **Mock and patch**: A mock is a fake object that records how it was called. `unittest.mock.patch` swaps a name for a mock inside a `with` block, and puts the real thing back afterwards. Patch where the name is *used*, not where it is defined.
8. **Hook, and CI**: A pre-commit hook is a fast check run on staged files before a commit lands. CI (continuous integration) is the server that runs the full suite on every push, where the time is affordable.

## pytest
<!-- bite: f056aee0-ada2-4e5b-9fc0-d6a3189a72f8 -->

The standard, despite `unittest` being in the stdlib. The reason is visible immediately. Fragment — `add` stands for a function of yours:

```python
# unittest
class TestMath(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add(2, 3), 5)


# pytest
def test_add():
    assert add(2, 3) == 5
```

## pytest: failures rewritten to show both sides
<!-- bite: 8d728d96-b9a3-4dc9-814e-861315b5df04 -->

Plain functions, plain `assert`. pytest rewrites the assert statement so failures still show you both sides. Captured from a deliberately wrong run against `describe` in worked example 1 (pytest 9.2.0, the version used to verify this lesson):

```text
    def test_wrong():
>       assert describe(0) == "one"
E       AssertionError: assert 'zero' == 'one'
E
E         - one
E         + zero
```

The expected value is on the minus side, the actual one is on the plus side, and the function call is shown evaluated — no print statements, no reading the failure backwards. Older pytest versions formatted this differently ("`+ where 6 = add(2, 3)`" was the classic shape); the values-shown-both-sides behaviour is the constant.

**Done when** you can look at a failure like the one above and say, without re-running anything, which value the code produced and which value the test expected.

## Fixtures: setup you request by name
<!-- bite: 8f4b2be0-157d-44b0-80f9-de57465c9592 -->

Dependency injection for tests. Fragment — `create_test_db` and `User` stand for yours:

```python
import pytest


@pytest.fixture
def db():
    conn = create_test_db()
    yield conn                 # the test runs here
    conn.close()               # teardown, even if the test fails


def test_user_creation(db):    # ← requesting it by name
    db.insert(User("Ada"))
    assert db.count() == 1
```

The `yield` is the same shape as [[languages/06-python/07-decorators-and-context-managers|lesson 07]]'s context managers: before it is setup, after it is teardown, and the teardown runs on the failure path too. Worked example 2 runs this shape complete, on a stock list instead of a database.

## Fixtures: scopes and where shared ones live
<!-- bite: b0b03fd7-942b-4c97-b868-b0ad301a920a -->

Scopes control how often a fixture is built: `function` (default), `class`, `module`, `session`. An expensive fixture — a container, a database — wants `session` scope, built once and shared; anything mutable that tests could pollute wants `function`, rebuilt fresh so one test's leftovers never become another test's opening state. Worked example 2 proves the pollution half with a list.

Shared fixtures go in **`conftest.py`**, and are available to every test in that directory and below, with no import. Run-verified scoping facts to keep: a function-scoped fixture is built once per test that requests it, teardown included; a session-scoped one is built once per run. If a "session" fixture held mutable state, the tests after the first would be testing the first test's leftovers — the exact failure the isolation test in worked example 2 is built to catch.

**Done when** you can pick a scope for an expensive read-only database and for a mutable in-memory store, and give the one-sentence reason for each.

## Parametrising: many cases, one function
<!-- bite: 430ab09a-63c7-4370-9c2b-89cd79a27261 -->

Fragment — `describe` is worked example 1's function, named here so the shape is recognisable:

```python
@pytest.mark.parametrize("value,expected", [
    (0, "zero"), (1, "one"), (-1, "negative"), (10**9, "large"),
])
def test_describe(value, expected):
    assert describe(value) == expected
```

**Four tests, reported separately, one function.** This is the single highest-return pytest feature — it makes covering edge cases cheap enough that you actually do it → [[programming-fundamentals/10-errors-and-debugging|test the edges]]. The expensive part of a test was never the assert; it was writing the boilerplate four times and reading it four times. Parametrise removes both.

**Done when** you can add a fifth case — say $2$ expecting `"one"` is wrong for this `describe`, so pick a value whose word you know — without touching the function.

## The rest of the daily kit
<!-- bite: 517fcae0-f157-448e-8844-e8a618f50f97 -->

Four pieces you will use weekly, each run complete in the worked examples below:

- **`pytest.raises`** for the failure path: `with pytest.raises(ValueError, match="must be positive"):` around the call that must blow up — the `match` is a regex searched in the message, so it also pins the wording.
- **Custom markers** for slow tests: `@pytest.mark.slow`, run with `-m "not slow"` in the fast loop. Register the marker in config (next sections) or `--strict-markers` rejects the run — that registration is easy to forget and the error is the teacher.
- **`tmp_path`**, a built-in fixture handing the test a real temporary directory that pytest cleans up: worked example 2 saves and reloads a file through it.
- **`capsys`**, a built-in fixture capturing stdout: worked example 4 asserts the exact text a function printed.

## The rest of the daily kit: the command loop
<!-- bite: 70ffbcf6-be95-4c2f-9745-4f51513e3805 -->

The command-line loop, run for real in the worked examples:

```bash
pytest                    # everything
pytest -x                 # stop at the first failure
pytest -k "user"          # only tests matching "user"
pytest --lf               # only what failed last run — the tightest loop
pytest -q --tb=short      # quiet, short tracebacks
```

**`pytest --lf` is the one to remember.** Fix, rerun only the failures, repeat. Note also what `-q` does twice: the config below sets `-q` once in `addopts`, and adding another `-q` on the command line suppresses even the summary line — dots, then nothing. Run the plain command when you want the count.

## Mocking: patch where it is used
<!-- bite: fe2cb880-d27a-4dbe-8323-4211bb7f16d6 -->

Fragment — the decorator form in the original shape:

```python
from unittest.mock import patch


@patch("myapp.services.send_email")
def test_signup(mock_send):
    signup("ada@example.com")
    mock_send.assert_called_once_with("ada@example.com")
```

**Patch where the name is *used*, not where it's defined.** `@patch("myapp.services.send_email")` — not `@patch("myapp.email.send_email")` — because `from ... import` already bound a separate reference in the consuming module. This trips up nearly everyone once; worked example 3 is built so that it trips you up deliberately, on a toy, where the tuition is cheap.

## Mocking: sparingly, at the true boundaries
<!-- bite: 8d379417-12ef-40e9-8d50-aa4cfb6c68c1 -->

**Mock sparingly.** Each mock encodes an assumption about a collaborator, and a suite full of them passes while the system is broken. Prefer real objects, fakes, or a test database; mock at the true boundaries — network, time, randomness, paid APIs. Worked example 3 mocks an email send, which is a boundary; mocking the `Stock.add` method inside the inventory tests would instead test your mock's memory of what you wrote, and worked example 2 pointedly does not.

**Done when** you can name, for one test of yours, the boundary it mocks and the two real things it refused to mock.

## The tooling
<!-- bite: b2f5bf2d-db92-468d-b448-95e2aabc8e2d -->

**`ruff`** — linter and formatter, written in Rust, and it has effectively replaced flake8, isort, pyupgrade and (increasingly) black:

```bash
ruff check --fix .        # lint, autofixing what it can
ruff format .             # format
```

Labelled, not run here: ruff was not installed in the environment used to verify this lesson, so these two commands are the configuration to copy into your project, not output captured from them. It is fast enough to run on every save, which is what makes it actually get used — that speed claim is ruff's own well-known selling point and is not measured in this lesson either. The `dev` group from [[languages/06-python/01-installing-and-setting-up-python|lesson 01]] already declares it, so in your activated environment it is one `pip install -e ".[dev]"` away.

## The tooling: type checkers and coverage
<!-- bite: 85d4e121-afcd-423a-9916-9e14ccfea162 -->

**`mypy`** or **`pyright`** — static type checking → [[languages/06-python/08-typing-and-type-hints|note 08]]. Also declared in your `dev` group, also not run in this lesson's verification; [[languages/06-python/08-typing-and-type-hints|lesson 08]] is where their behaviour was exercised.

**`pytest-cov`** — coverage:

```bash
pytest --cov=src --cov-report=term-missing
```

Labelled likewise: `pytest-cov` was not installed in the verification environment, so no coverage number is quoted anywhere here, because a coverage percentage without the run behind it is exactly the trap in the next paragraph.

**Coverage measures what ran, not what was checked.** A test with no assertions gives full coverage of the code it touches. Treat it as a *finder of untested regions*, never as a quality target — the moment it becomes a target, people write tests that execute code and assert nothing.

## One config file for the tools
<!-- bite: 0eaa7454-a4ca-4f61-95c3-34d4050f4f85 -->

Everything configured in one place — add these sections to the `python-course/pyproject.toml` from [[languages/06-python/01-installing-and-setting-up-python|lesson 01]]. The pytest sections below were run exactly as printed (testpaths, pythonpath, strict markers with the `slow` marker registered); the ruff and mypy sections make the same one-file promise but were not executed here, for the reason given in the previous section.

## One config file: the tool sections
<!-- bite: 11985ebd-93c5-43d3-8f4f-d989cf846973 -->

```toml
[tool.ruff]
line-length = 100

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]
addopts = "-q --strict-markers"
markers = [
    "slow: marks tests that are too slow for the every-change loop",
]

[tool.mypy]
python_version = "3.14"
warn_return_any = true
```

## One config file: two details that earn their lines
<!-- bite: a0e9344e-8654-4f5d-9754-4cb4c3cb8621 -->

Two details in that block earn their lines. `pythonpath = ["."]` is what lets tests under `tests/` import the modules in the project root when pytest is run from the folder — without imported-package plumbing, the tests would fail to import the very code they exist to test. And the `markers` list is what makes `--strict-markers` survivable: an unregistered `slow` marker is an error under strict markers, registered it is documentation. The original sketch of this config carried `python_version = "3.12"`; this course runs 3.14, so the checker is told 3.14.

**Done when** `pytest` from the `python-course/` folder collects the `tests/` folder with no arguments, and a deliberate typo in a marker name fails the run instead of passing silently.

## Pre-commit and CI
<!-- bite: fbdd148c-ecda-45af-be4b-da8b83a564ce -->

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.6.0
    hooks: [{id: ruff, args: [--fix]}, {id: ruff-format}]
```

## Pre-commit and CI: installing the hook
<!-- bite: 3363f1ee-c715-421b-b28b-483835ab0887 -->

Configuration to copy, labelled not run here: `pre-commit` was not installed in the verification environment either, and the `rev` above is the version string from the original sketch — take the current ruff-pre-commit release tag when you adopt it, since ruff moves weekly and a pinned old rev is a hook that formats to yesterday's rules. Install and wire it in your environment:

```bash
pip install pre-commit && pre-commit install
```

## Pre-commit and CI: fast hooks, full suite on push
<!-- bite: 88558bb5-b81d-4fc6-85d7-19e383dce5cf -->

**Hooks must be fast** — lint and format on staged files, seconds not minutes. The full test suite belongs in [[devops/05-ci-cd/index|CI]] on push. A slow hook trains people to use `--no-verify`, which defeats it entirely. The split is the lesson: pre-commit guards the commit with checks cheap enough to never be skipped; CI guards the push with the expensive truth.

`pre-commit` is the language-agnostic framework; the Node equivalent is Husky. Both exist because a script dropped in `.git/hooks/` isn't version-controlled and doesn't survive a clone.

**Done when** you can say which checks run before a commit, which run after a push, and why swapping them would train everyone to bypass the fast ones.

## What to test
<!-- bite: 2e86b1f0-3cec-41bb-8126-26d968703085 -->

The value isn't uniform, and the ordering is:

1. **Business logic and calculations** — highest value, easiest to test
2. **Edge cases** — empty, zero, one, huge, negative, `None`, malformed. `parametrize` makes this cheap
3. **Bug fixes** — write the failing test *first*, then fix. It's the only way to know the fix works and the only defence against regression
4. **Integration points** — the seams where your code meets a database or an API

Low value: getters, framework behaviour, and anything whose test is a restatement of the implementation.

**In a dynamically typed language, tests carry load a compiler carries elsewhere.** A rename in Java breaks the build; in Python it breaks at runtime, in whatever code path hits it, possibly in production. Types and tests are how you get that back → [[concepts/01-best-practices/03-testing-fundamentals/index|testing fundamentals]].

## Worked example 1: one function, seven tests
<!-- bite: 6445eafe-3440-48a3-97ea-c90547b96a9d -->

Save as `sign_words.py` in `python-course/`:

```python
def describe(value):
    if value > 1_000_000:
        return "large"
    if value > 0:
        return "one"
    if value == 0:
        return "zero"
    return "negative"


def require_positive(value):
    if value <= 0:
        raise ValueError("must be positive")
    return value


def announce(value):
    print(f"value is {describe(value)}")
```

## Worked example 1: the tests for it
<!-- bite: 9f35d221-32ee-424d-8d5a-e9da7ec12eaf -->

Save as `tests/test_sign_words.py`, add the config section above to `pyproject.toml`, install the dev group in your environment, and run `pytest` from the folder:

```python
import pytest

from sign_words import describe, require_positive


def test_describe_zero():
    assert describe(0) == "zero"


@pytest.mark.parametrize("value,expected", [
    (0, "zero"),
    (1, "one"),
    (-1, "negative"),
    (10**9, "large"),
])
def test_describe(value, expected):
    assert describe(value) == expected


def test_require_positive_rejects_zero():
    with pytest.raises(ValueError, match="must be positive"):
        require_positive(0)


def test_require_positive_returns_value():
    assert require_positive(5) == 5
```

Seven tests from three test functions: one plain, one function parametrised into four reported separately, one `raises` check that also pins the message wording, and its happy-path partner (a raises test with no return-value test would happily pass against a function that always raised). Verified here with pytest 9.2.0: `7 passed`.

**Done when** breaking `describe` at the $0$ branch makes exactly the zero cases fail — the plain test and one parametrised case — and you can predict that before running it.

## Worked example 2: the module under test
<!-- bite: 1717e889-70c2-487a-9c08-ac0973ee1e3e -->

Save as `inventory.py` in `python-course/`. A deliberately small store: enough surface for a fixture, a round trip, and a teardown to be honest about:

```python
import json


class Stock:
    def __init__(self):
        self.items = []

    def add(self, name):
        self.items.append(name)

    def count(self):
        return len(self.items)

    def save(self, path):
        path.write_text(json.dumps(self.items), encoding="utf-8")

    def load(self, path):
        self.items = json.loads(path.read_text(encoding="utf-8"))
        return self
```

## Worked example 2: a fixture with a teardown
<!-- bite: ee85c902-d583-40b0-a3e8-6b304d1b3cf8 -->

Save as `tests/test_inventory.py` and run `pytest`:

```python
import pytest

from inventory import Stock


@pytest.fixture
def stock():
    fresh = Stock()
    yield fresh
    fresh.items.clear()      # teardown: leave nothing behind for the next test


def test_add_updates_count(stock):
    stock.add("rice")
    assert stock.count() == 1


def test_fixture_starts_empty(stock):
    assert stock.items == []


def test_save_and_load_round_trip(stock, tmp_path):
    stock.add("beans")
    saved = tmp_path / "stock.json"
    stock.save(saved)

    loaded = Stock().load(saved)
    assert loaded.items == ["beans"]
```

Trace the isolation claim, because it is the fixture lesson in miniature: `test_add_updates_count` puts `"rice"` in its stock; `test_fixture_starts_empty` then asks for a stock and asserts it is empty. That second assert passes only because the fixture is function-scoped — built fresh per test — *and* because its teardown cleared the first test's stock anyway. Either mechanism alone would pass this test; together they are belts on braces, which is what you want around mutable state. The third test uses `tmp_path`, pytest's built-in fixture: a real directory, created for the test, removed by pytest after it. Verified: `3 passed`.

**Done when** you can re-scope the fixture to `session` in a scratch copy, watch `test_fixture_starts_empty` fail, and explain which test polluted it.

## Worked example 3: patching the wrong module first
<!-- bite: b2ee9448-be61-4332-a4a6-aff1b6a06171 -->

Save as `email_sender.py` and `signup.py` in `python-course/`. The real sender records into a list instead of sending anything; the trap needs no network to spring:

```python
# email_sender.py
SENT = []


def send_email(address):
    SENT.append(address)
    return True
```

```python
# signup.py
from email_sender import send_email


def signup(address):
    send_email(address)
    return "welcome"
```

Note the import form in `signup.py`: `from email_sender import send_email` copies a *reference* into signup's namespace at import time. That one line is the whole trap, loaded and waiting.

## Worked example 3: the failing test, on purpose
<!-- bite: d41ce3e6-63fe-4e05-9f84-988029629a8d -->

Save as `tests/test_signup.py` and run `pytest tests/test_signup.py`:

```python
from unittest.mock import patch

import signup as signup_module


def test_patch_where_defined():
    with patch("email_sender.send_email") as mock_send:
        result = signup_module.signup("ada@example.com")

    assert result == "welcome"
    mock_send.assert_called_once_with("ada@example.com")


def test_patch_where_used():
    with patch("signup.send_email") as mock_send:
        result = signup_module.signup("ada@example.com")

    assert result == "welcome"
    mock_send.assert_called_once_with("ada@example.com")
```

Verified here (pytest 9.2.0): `1 failed, 1 passed`. The failure is `AssertionError: Expected 'send_email' to be called once. Called 0 times.` — patching `email_sender.send_email` replaced the name in the module that *defines* it, but `signup` calls its own imported reference, untouched, so the real sender ran and appended to `SENT` while the mock recorded nothing. The second test patches `signup.send_email`, where the name is used, and passes. Before fixing anything, `pytest --lf` reruns just the failure: `1 failed` in about a tenth of a second on this machine — the tight loop, demonstrated on the exact failure you are staring at.

**Done when** you can predict which of the two tests fails before running the file, and name the import line that decides it.

## Worked example 3: the fix
<!-- bite: af7d0067-77e8-4d52-8759-55dda067502b -->

Delete `test_patch_where_defined` — the wrong version has taught its lesson and keeping it keeps the suite red — and keep only the patch-where-used test. Rerun `pytest`: the signup test passes, and with the other worked examples in place the whole suite reports `13 passed` by the end of this lesson. If the real sender had run during your failing test in a real project, that side effect is the second tuition payment: a mock installed at the wrong address does not merely fail to observe, it fails to *prevent* — which is why patching where-used matters most exactly at the expensive boundaries.

## Seeing one function become four tests
<!-- bite: d3daf8c5-f194-491c-957d-37938fdb5cea -->

The case matrix from worked examples 1 and 2 in one picture: parametrise multiplying one function into cases, and scope deciding how often the fixture underneath is built.

![One parametrised test function becoming four cases for zero one negative and large, beside a function scoped fixture built fresh per test and a session scoped fixture built once for the whole run](images/py-fixture-matrix.svg)

The picture is a labelled model of counts, asserted before drawing: four cases checked against a locally run `describe`, four scope names listed as data, and isolation proved not by pytest but by the underlying fact the fixture relies on — a factory handing out a fresh list per call leaves the second caller's list empty.

## Worked example 4: capture, markers and the fast loop
<!-- bite: c43eee8e-324c-46b3-b0cd-ff2bb2de7aac -->

Save as `tests/test_kit.py` and run the suite, then the selections below it:

```python
import pytest

from sign_words import announce


def test_announce_prints(capsys):
    announce(0)
    captured = capsys.readouterr()
    assert captured.out == "value is zero\n"


@pytest.mark.slow
def test_slow_path():
    total = 0
    for value in range(10):
        total += value
    assert total == 45
```

Verified here, after worked example 3's fix: the full suite reports `13 passed`; `pytest -m "not slow"` reports `12 passed, 1 deselected`; `pytest -k announce` reports `1 passed, 12 deselected`. The slow test is not actually slow — it is marked slow to prove the selection works; a genuinely slow suite earns the marker by measurement, the same discipline as every other number in this course. Note the marker is only legal because the config registers it: remove the `markers` entry and `--strict-markers` fails every run with an unknown-mark error, which is the config doing its job loudly instead of letting a typo silently deselect your slowest test forever.

**Done when** the full run, the `-m "not slow"` run and one `-k` run each report the counts above on your machine (counts identical, timings yours), and the unregistered-marker experiment fails the run.

## The Python in this lesson
<!-- bite: eb797387-7ac2-44cd-9c27-de2aa655ec69 -->

1. **Plain test functions and asserts**: `def test_name():` plus `assert`, with pytest rewriting failures to show both sides. No base class, no `self.assertEqual`.
2. **`@pytest.mark.parametrize("a,b", rows)`**: One function, one reported test per row. The highest-return feature for edge cases.
3. **`@pytest.fixture` with `yield`**: Setup before the yield, the test at the yield, teardown after it — on the failure path too. Scope (`function` default, `session` for built-once) decides freshness.
4. **Built-in fixtures `tmp_path` and `capsys`**: A real temporary directory per test, and captured stdout/stderr. Requested by name like any fixture.
5. **`unittest.mock.patch`**: Swaps a name for a recording mock. Patch where the name is *used* — the module holding the reference your code calls — never merely where it is defined.
6. **One `pyproject.toml`**: `[tool.pytest.ini_options]` with `testpaths`, `pythonpath`, `addopts` and registered `markers`; ruff and mypy sections sit beside it. Pre-commit runs the fast subset on staged files; CI runs everything on push.

## Common pitfalls and traps
<!-- bite: 17fbc994-3f31-4e1c-aa82-8fd60d114599 -->

1. **An assert-free test.** It passes whether the code works or not, and coverage reports the lines as tested. Every test needs an assert that could fail — or a `raises` block that fails if nothing is raised.
2. **Patching where defined.** `from x import f` binds `f` in the importing module; patching `x.f` leaves your code calling the real function. Patch the name where it is looked up, and check by watching the mock record the call.
3. **Mocking your own code.** A mock of `Stock.add` proves your test remembers your implementation. Mock boundaries — network, time, randomness, paid APIs — and use real objects everywhere else.
4. **Mutable session fixtures.** A session-scoped fixture holding mutable state makes test order the hidden variable. Expensive-and-read-only earns `session`; mutable earns `function`.
## Common pitfalls and traps: the tooling ones
<!-- bite: f11db782-888a-49bb-8ff5-762691ec4e93 -->

5. **Unregistered markers under `--strict-markers`.** The run errors on `@pytest.mark.slow` until the marker is declared in config. Register it, with a line saying what it means.
6. **Coverage as a target.** The number measures execution, not verification. Use `--cov-report=term-missing` to find untested regions, then write asserts for them; chasing the percentage produces assert-free tests.
7. **Slow pre-commit hooks.** A hook that takes minutes trains `--no-verify`, and then nothing runs at commit time at all. Lint and format staged files in the hook; the full suite belongs in CI.
8. **Tests that assume an order.** If test B only passes because test A ran first and left state behind, the suite is a story, not a check. Function-scoped fixtures and fresh state per test are the cure.

## Check your understanding
<!-- bite: ca9c4371-3c8b-4422-b8b8-f36bce605ed0 -->

Try each one before you open the answer.

1. <!-- q: mcq id="56b4c965" -->
   A fixture yields a fresh store and clears it after the yield. When does the clearing code run?

   - [ ] Only when the test passes
   - [x] After every test that requested it, pass or fail
   - [ ] Once, at the end of the whole session

   <details><summary>Answer</summary>

   After every requesting test, on both paths — the `yield` shape is [[languages/06-python/07-decorators-and-context-managers|lesson 07]]'s context-manager guarantee in test clothing. Once-per-session is `session` scope, and nothing here sets it.

   </details>

2. <!-- q: exact id="962c421f" answer="4" -->
   One test function is parametrised over `(0, "zero")`, `(1, "one")`, `(-1, "negative")` and `(10**9, "large")`. How many tests does pytest report for it?

   <details><summary>Answer</summary>

   $4$ tests — one per row, reported separately under the one function name. That multiplication is the feature: edge cases at the price of one line each.

   </details>

3. <!-- q: gap id="29b1fe29" answers="signup.send_email" -->
   `signup.py` does `from email_sender import send_email` and calls it. To mock that call, `patch("___")` is the correct target.

   <details><summary>Answer</summary>

   `signup.send_email` — patch where the name is used. Patching `email_sender.send_email` replaces the definition module's name and leaves signup's imported reference calling the real function, which worked example 3 watched happen.

   </details>

4. <!-- q: mcq id="ad3586ab" -->
   `--strict-markers` is set in the config, and a test is decorated `@pytest.mark.slow` with no `markers` entry in config. What happens?

   - [ ] The test runs, marked slow
   - [x] The run fails with an unknown-mark error until `slow` is registered
   - [ ] pytest silently ignores the decoration

   <details><summary>Answer</summary>

   The run fails loudly. Strict markers turn an unregistered custom marker into an error, which is the point — a typo'd marker would otherwise silently stop selecting the tests you meant to exclude.

   </details>

5. <!-- q: open id="c8c6a27a" -->
   A suite reports 100% coverage, and production still shipped a wrong-total bug. Explain, in terms of what coverage measures, how both can be true.

   <details><summary>Answer</summary>

   Coverage measures which lines executed during the tests, not what was asserted about their results. A test can run every line of the totalling code and assert nothing about the total — full coverage, zero verification. The missing piece is an assert on the value, which is why coverage is a finder of untested regions, not a quality score.

   </details>

6. <!-- q: exact id="9f088cb8" answer="pre-commit" -->
   Lint and format run on staged files before every commit; the full test suite runs on the server at push. The before-commit half is called ___.

   <details><summary>Answer</summary>

   A pre-commit hook. The split exists because hooks must be fast enough never to be bypassed with `--no-verify`, while CI can afford the whole suite on every push.

   </details>

## Check your understanding: worked problems
<!-- bite: ba53c1ac-511c-453b-8606-24662c1fbea2 -->

1. <!-- q: exact id="8a67c293" answer="7" -->
   A file holds one plain test, one function parametrised over $4$ rows, and two further plain tests (one `raises`, one return-value). How many tests does pytest collect from the file?

   <details><summary>Answer</summary>

   One operation per line, groups first: plain is $1$ (the single test); parametrised is $4$ (one per row); further plain is $2$ (raises plus return value).

   $\text{total} = 1 + 4$ (add plain and parametrised) $= 5$

   $\text{total} = 5 + 2$ (add the further plain tests) $= 7$

   $7$ tests — the count worked example 1 verified.

   </details>

2. <!-- q: exact id="befdfc77" answer="12" -->
   After worked example 3's fix the suite holds $13$ tests, one of them marked `slow`. `pytest -m "not slow"` reports how many passed?

   <details><summary>Answer</summary>

   $\text{selected} = 13 - 1$ (remove the slow test)

   $\text{selected} = 12$ (subtract)

   $12$ passed, $1$ deselected — the fast loop, with the slow test waiting for the full run.

   </details>

3. <!-- q: exact id="32ee2f56" answer="1" -->
   `describe` returns `"large"` only above $1{,}000{,}000$. Of the values $2$ and $10^9$, how many return `"large"`?

   <details><summary>Answer</summary>

   Test each value against the threshold, one at a time:

   | Value | Above $1{,}000{,}000$? | Word |
   |---|---|---|
   | $2$ | No | `"one"` |
   | $10^9$ | Yes | `"large"` |

   $\text{count} = 0 + 1$ (add the two verdicts: false is $0$, true is $1$)

   $\text{count} = 1$ (add)

   Exactly **one** of the two returns `"large"` — the case the parametrised row $(10^9, \text{"large"})$ exists to pin down.

   </details>

4. <!-- q: open id="e06091fb" -->
   `test_patch_where_defined` patches `email_sender.send_email`, calls `signup_module.signup("ada@example.com")`, gets `"welcome"` back, and then fails on `assert_called_once_with`. Predict, before any mock was involved, what `email_sender.SENT` contains after that call, and why the `"welcome"` assert passed.

   <details><summary>Answer</summary>

   `SENT == ["ada@example.com"]`. The patch replaced the name in `email_sender`'s namespace, but `signup` held its own imported reference and called the real `send_email`, which appended to `SENT` and returned `True`; `signup` then returned `"welcome"` normally — that assert passing is exactly what the trap looks like from the inside, right up until the mock assertion reports $0$ calls.

   </details>

## Practice — independent task
<!-- bite: d7a7b550-6c8d-43b5-aeeb-f4e297b25daa -->

In your own `python-course/` folder:

1. Add a bug-fix test the right way round: pick one worked example from [[languages/06-python/01-installing-and-setting-up-python|lesson 01]]–[[languages/06-python/12-concurrency-and-the-gil|lesson 12]], break its module copy on purpose in a scratch file, write the failing test first, confirm it fails for the reason you expect, then fix the copy and watch it pass. Keep the test in `tests/`.
2. Parametrize one existing check from an earlier lesson script into at least three cases, including one edge case (zero, empty, or a boundary value).
## Practice — independent task: the loop and the linter
<!-- bite: ee71ee59-0804-42f6-beca-ced87daf8bc5 -->

3. Run the loop once each way: full suite, `-x` against a deliberately broken assert (then undo it), `-k` on one test name, `-m "not slow"`, and `--lf` immediately after a failure.
4. Add this lesson's config sections to your `pyproject.toml` if you have not already, install the dev group, and run the fast checks by hand: `ruff check .` and `ruff format --check .` in your environment. Note in a comment which of those two you had to fix anything for.

**Done when** `pytest` collects everything under `tests/` with no arguments and passes, the bug-fix test is seen to fail before its fix and pass after it, each selection flag has been run once with its count read, and the ruff commands ran in *your* environment with their output in front of you — the one environment this lesson's verification could not run them in.

## Your project so far
<!-- bite: 94383ce3-2361-4894-b988-19f44c001d8d -->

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
├── sign_words.py          ← worked example 1: describe, require_positive, announce
├── inventory.py           ← worked example 2: Stock with save and load
├── email_sender.py        ← worked example 3: the real sender that records
├── signup.py              ← worked example 3: imports send_email by value
├── tests/test_sign_words.py ← worked example 1: plain, parametrised, raises
├── tests/test_inventory.py  ← worked example 2: fixture, isolation, tmp_path
├── tests/test_signup.py     ← worked example 3: patch where used, after failing
└── tests/test_kit.py        ← worked example 4: capsys and the slow marker
```

## Tradeoffs, limits and extensions
<!-- bite: 26ffaa71-b712-4701-824a-6779bea8e6fc -->

The tooling trades a small amount of ceremony on every change for the ability to change at all. Tests cost writing time up front and repay it at the first rename, the first refactor, the first "did that bug come back?" — with the standing risk that a suite becomes a restatement of the implementation, guarding the code as written instead of the behaviour intended; the ordering under "What to test" exists to keep the suite aimed at behaviour. Mocks trade realism for control at boundaries and exact the opposite price everywhere else. Coverage trades nothing and must never be allowed to buy anything: it finds unrun lines, it cannot certify any of them. The hook/CI split is the same trade at directory scale — fast checks where a human is waiting, expensive truth where nobody is. What this lesson deliberately did not run is part of the honest boundary: ruff, mypy, pytest-cov and pre-commit are configured and described, and their commands are labelled as such, because the verification environment had none of them installed as tools; the pytest side of every claim *was* run, with the exact version named where it matters.

## Before moving on
<!-- bite: a15e6dbd-bcbc-4263-a336-ed7e8683f052 -->

Thirteen tests pass in your folder, a fixture proves its own isolation, a mock was caught patching the wrong module, and the fast loop separates from the full suite: the code is now safe to change, which raises the next question in its sharpest form — change it *toward what*, and how would you know it got faster?

**Next:** [[languages/06-python/14-performance-and-the-runtime|14 — Performance and the Runtime]]. Why CPython is slow, where the time actually goes, and the ordered list of fixes — each one measured before and after.

## Related
<!-- bite: b69cd9a5-9e35-41c9-ae68-bae8cf418c18 -->
- [[languages/06-python/08-typing-and-type-hints|typing]] — the other half of the safety net
- [[concepts/01-best-practices/03-testing-fundamentals/index|testing fundamentals]] — the concepts
- [[devops/05-ci-cd/index|CI/CD]] — where this runs automatically
- [[languages/06-python/01-installing-and-setting-up-python|the toolchain]] — venvs and pyproject.toml

## About this lesson
<!-- bite: f5967004-250e-425f-a532-06bf25926829 -->

- **Run-verified:** the complete pytest programs printed here were run in a scratch copy of `python-course/` with this machine's Python 3.14.10, using pytest 9.2.0 supplied ephemerally with `uv run --no-project --with pytest` (nothing installed into the vault or the system Python; pytest was not otherwise installed here) — `test_sign_words.py` ($7$ passed), `test_inventory.py` ($3$ passed, fixture isolation and `tmp_path` round trip observed), `test_kit.py` with the full suite at $13$ passed, `-m "not slow"` at $12$ passed and $1$ deselected, `-k announce` at $1$ passed, and `test_signup.py` failing exactly as printed ($1$ failed, $1$ passed; the real sender appended to `SENT` while the mispatched mock recorded $0$ calls), with `pytest --lf` then rerunning only that failure. The config block's pytest sections were run as printed, including `--strict-markers` with the registered `slow` marker; the assert-rewriting failure text is captured output from pytest 9.2.0.
- **Labelled not run here:** ruff, `pytest-cov`, mypy/pyright and pre-commit were not installed in the verification environment. Their commands and config are presented as configuration to copy, no output or speed figure from them is claimed, and the practice task hands the ruff run to your own environment. The `rev: v0.6.0` pin is from the original sketch and is flagged in-text as stale-by-design to replace.
- **Level:** Intermediate. pytest, and the four-tool setup that makes a dynamic language safe to change.

*Source: [reference] — from the pytest and ruff documentation.*
