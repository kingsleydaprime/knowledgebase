---
id: f5969b3a-1620-444d-b9f8-228f9e1f111a
---

# Modules, Packages and Imports

**A module is one importable file and a package a folder of modules; `import` searches four places in order and caches the winner.**

## Before you start
<!-- bite: 811662ba-c16c-457b-809f-89faa571cda9 -->

You should be able to create a virtual environment and know what `site-packages` holds from [[languages/06-python/01-installing-and-setting-up-python|01 — Installing and Setting Up Python]], and write classes and functions in single files from [[languages/06-python/04-functions-and-scope|lesson 04]] and [[languages/06-python/05-classes-and-the-object-model|lesson 05]]. `if TYPE_CHECKING:` in this lesson needs the annotations from [[languages/06-python/08-typing-and-type-hints|08 — Typing and Type Hints]].

After this lesson you will be able to:

1. Trace the four places `import` searches, in order, and predict when a local file shadows the standard library.
2. Explain the `sys.modules` cache — one execution per process — and what it does to module-level code and to REPL reloads.
3. Use the `__main__` guard so importing a file stays quiet, and run a package module with `-m`.
4. Dissolve a circular import by restructuring first, and lay a project out under `src/` so tests import what ships.

## What modules, packages and imports are
<!-- bite: 59f4dd09-8cb2-4817-9a21-85c573891cee -->

Your `python-course/` folder holds one script per lesson, and every script begins with `import` lines it never has to explain. Where do those names come from? The moment you type `import json`, Python has to find a file called `json` somewhere, load it, and run it — once. Knowing how Python finds what you import saves you from confusing errors as a project grows: the baffling message is almost never random, and it is almost never about your code's logic. It is about which file won the search.

## Think of it like this
<!-- bite: ec2b8019-cf22-49eb-987e-99974410e234 -->

Think of `import` as borrowing a book through a library search. Your own shelf is checked first — the folder your script lives in. Then the city's list, the branches you told it about yourself. Then the national library's own shelves. Then the delivery warehouse where your installed packages wait. The first copy found is carried to your desk, and for the rest of the day the desk keeps it there: ask again and you get the same physical book, not a fresh trip.

**Where the analogy stops working.** The search matches filenames, not titles: your own notebook labelled `json.py` on your shelf wins over the national library's real `json`, every time, and the borrowing desk never asks which one you meant. And the desk copy is the one that was fetched — editing the shelf copy afterwards changes nothing at your desk until you clear it.

## Where we stopped
<!-- bite: 3c5db59e-fef8-4aac-a18b-88d607ced9f8 -->

`python-course/` holds [[languages/06-python/01-installing-and-setting-up-python|lesson 01]]–[[languages/06-python/09-errors-and-exceptions|lesson 09]] as single scripts in one folder, importing only the standard library and the package installed in lesson 01. There is no package yet, and no script imports another script in the folder. This lesson keeps the folder flat for its experiments — each worked example builds its temporary package or shadow file, watches the search decide, and cleans up — and the practice lays the folder's first real package under `src/`.

## Terms used in this lesson
<!-- bite: 1b486d76-655b-4a07-adfa-ffd13b728369 -->

1. **Module**: One `.py` file, made importable. Importing it runs its top-level code and binds the resulting module object to a name.
2. **Package**: A directory of modules, conventionally with an `__init__.py`. A package is itself importable, and its modules are addressed with dots: `mypackage.utils`.
3. **`__init__.py`**: The file that runs when the package is imported. Often empty, and that is fine and normal; when it re-exports names it becomes the package's public face.
4. **`sys.path`**: The ordered list of places `import` searches. Entries are tried in order and the first match wins.
5. **`sys.modules` cache**: The dictionary of already-imported modules, keyed by name. A second import returns the cached object without re-running anything.
## Terms used in this lesson: guards and layouts
<!-- bite: afe2dee4-171f-4135-a2e6-41b076a30dcb -->

6. **Shadowing**: When a file you can reach earlier in the search — above all a same-named file in the script directory — wins over the module you meant. Your own `json.py` shadows the standard library's.
7. **`__main__` guard**: The `if __name__ == "__main__":` block. It runs when the file is executed as a script and stays quiet when the file is imported.
8. **Circular import**: Two modules importing each other. The second import finds the first module half-executed in the cache, and the name it wants does not exist yet.
9. **`src/` layout**: Keeping the package under a `src/` directory, installed before use, so tests can only import the installed package — what you ship — rather than the loose source folder.

## The vocabulary
<!-- bite: 915c27ee-31f2-4ae0-a5ed-c788de9719aa -->

- **Module** — one `.py` file
- **Package** — a directory of modules (with `__init__.py`, conventionally)
- **`__init__.py`** — runs when the package is imported. Often empty; that's fine and normal

Fragment — the four import shapes, with `mypackage` standing for a package of your own:

```python
import json                          # whole module
import numpy as np                   # aliased
from pathlib import Path             # one name from it
from mypackage.utils import helper   # from a package
```

**Avoid `from module import *`.** It dumps unknown names into your namespace, shadows things silently, and makes it impossible to tell where a name came from. Linters flag it.

**Done when** you can say, for each of the four shapes, what name lands in your namespace and what kind of object it is.

## How resolution works
<!-- bite: 80c002ba-12d7-4204-bd45-a6c7abe5fd38 -->

`import foo` searches `sys.path` **in order**:

1. The directory of the script being run (or the cwd for the REPL)
2. `PYTHONPATH`, if set
3. The standard library
4. `site-packages` (your venv)

**The first entry causes the classic beginner failure.** Name a file `random.py` or `json.py` in your project directory and it *shadows the standard library module* — your own file is found first, and the error message is baffling. Same for a stray `email.py` or `string.py`. Worked example 2 runs a shadow on purpose so you can watch the search choose wrong.

**Done when** you can predict, for a folder containing your own `string.py`, which `string` an `import string` binds — before running anything.

## How resolution works: the cache in sys.modules
<!-- bite: e4d08f08-4705-487f-9f89-dc9526dad6e9 -->

**Modules are cached in `sys.modules` and execute exactly once per process.** Import the same module from ten places and its top-level code runs once. This is why:

- Module-level code is effectively a singleton — the standard way to do one
- Editing a module mid-REPL-session doesn't take effect without `importlib.reload`
- Expensive work at module level slows every import of it, everywhere — the first importer pays, the other nine are free, and every process pays again from cold

The cache also explains the circular-import failure two bites from now: a module halfway through its first execution is already in `sys.modules`, so a re-entrant import finds the half-built object instead of waiting.

**Done when** you can explain why editing a helper file changes nothing in a running REPL session, and name the call that forces a re-run.

## `if __name__ == "__main__":`
<!-- bite: d6d62e82-7f40-4160-b06a-48aa24a6b22c -->

```python
def main(): ...

if __name__ == "__main__":
    main()
```

`__name__` is `"__main__"` when the file is *run*, and the module's name when it's *imported*. So this block runs the script's behaviour on execution and stays quiet on import.

**Without it, importing your script executes it** — which is exactly what happens when a test file imports the module under test and suddenly your CLI runs. It also matters for `multiprocessing` on Windows and macOS, where child processes re-import the main module and will otherwise fork infinitely.

**Done when** you can say what prints, and what does not, when a guarded file is run directly and then imported.

## Absolute and relative imports
<!-- bite: b404d2bc-3813-4870-8933-b0fbffa12f1d -->

Fragment — `mypackage` and its `utils` stand for your own package:

```python
from mypackage.utils import helper       # absolute — preferred
from .utils import helper                # relative: same package
from ..core import thing                 # relative: parent package
```

**Prefer absolute imports.** They're unambiguous and don't break when a file moves. Relative imports are reasonable *within* a self-contained package, and they only work inside a package — a relative import in a directly-executed script raises `ImportError: attempted relative import with no known parent package`.

**The fix for that error is almost always `python -m package.module` rather than `python package/module.py`.** `-m` runs it with the package context set up. Worked example 4 runs both ways and prints both outcomes.

**Done when** you can choose between the two spellings for a helper inside your own package, and name the command that makes the relative one work.

## Circular imports
<!-- bite: c364e984-f51f-432d-be11-7f830364d334 -->

Two modules importing each other. Fragment — the pair, reduced to the two lines that collide:

```python
# a.py
from b import thing_b
# b.py
from a import thing_a       # ImportError: cannot import name 'thing_a'
```

**Why:** importing `a` starts executing it, which imports `b`, which imports `a` — already in `sys.modules` but only **half-executed**, so `thing_a` doesn't exist yet. The error is not a syntax problem. **Restructure first:** a cycle is nearly always a design signal — the two modules share a concept that wants extracting into a third they both import. That is the real fix, and the next bite is for the cases where you cannot restructure today.

**Done when** you can trace the two partial executions in order and name the exact name that does not exist yet.

## Circular imports: the fixes that defer
<!-- bite: 56b03a3b-a602-4b92-b194-8970bf339131 -->

Fixes, best first after restructuring. Fragment — the three deferring shapes, with `b` and `ThingB` standing for yours:

**Import inside the function**, deferring it to call time — by then both modules have finished loading:

```python
def process():
    from b import thing_b       # runs when called, by which point b is loaded
```

**Import the module, not the name** — the attribute is looked up at call time, when it exists:

```python
import b                        # binds the module object
def process(): return b.thing_b()
```

## Circular imports: TYPE_CHECKING and the ranking
<!-- bite: 38ce6bdd-958a-4a67-ba3e-e3c8b03e8c51 -->

**`if TYPE_CHECKING:`** for imports needed only by annotations — the checker sees them, the runtime doesn't:

```python
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from b import ThingB

def f(x: "ThingB") -> None: ...
```

Rank them honestly: the deferred import and the module import are bridges, not cures — they leave the shared concept tangled. If you reach for them twice in one pair of modules, extract the third module.

**Done when** you can rank the four fixes for a cycle you meet, and say which one you would defend in review.

## Project layout
<!-- bite: 99b23f0c-a21c-41cb-91a3-19f8ef8b41ea -->

The `src/` layout, which is the current recommendation:

```text
my-project/
├── pyproject.toml
├── src/
│   └── mypackage/
│       ├── __init__.py
│       ├── core.py
│       └── utils.py
└── tests/
    └── test_core.py
```

**Why `src/` rather than the package at the top level:** with a top-level package, the project root is on `sys.path` when you run tests, so your tests import the *source directory* — which can pass while the actual installed package is broken (a missing file in the manifest, a bad `__init__`). With `src/`, tests can only import what's genuinely installed (`pip install -e .`), so you test what you ship.

**Done when** you can explain, in one sentence, what a test imports under each layout.

## Project layout: the public face in __init__.py
<!-- bite: 5772fe00-945d-4db9-a323-ec6d124e8b1a -->

**`__init__.py` as a public API** — re-export so callers get a stable surface. Fragment — one file of your package, `src/mypackage/__init__.py`:

```python
from mypackage.core import Engine, run
__all__ = ["Engine", "run"]
```

Now `from mypackage import Engine` works regardless of where `Engine` actually lives, and you can move it later without breaking anyone. `__all__` also defines what `import *` would take, and signals intent to readers and linters.

**Keep `__init__.py` cheap.** Heavy imports there are paid by everyone who touches any part of the package — a common cause of slow CLI startup. Re-export the stable surface; leave the heavy machinery to be imported at its real address.

**Done when** you can say what `from mypackage import Engine` resolves to, where `Engine` lives, and what `__all__` promises a reader.

## Worked example 1: the search, the cache, and the guard
<!-- bite: d45587c9-6a49-411c-8071-bac237a5f7cd -->

Save as `import_cache_check.py` in `python-course/` and run it. It builds its module in a temporary folder, imports it twice in one process, and runs it as a script in a child process:

```python
import importlib
import subprocess
import sys
import tempfile
from pathlib import Path

order = ["script directory", "PYTHONPATH", "standard library", "site-packages"]
print("modelled search order:", order)

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "probe_mod.py").write_text(
        "STATE = []\n"
        "STATE.append('top level ran')\n"
        "VALUE = 7\n"
        "if __name__ == '__main__':\n"
        "    print('run as main')\n"
    )

    sys.path.insert(0, tmp)
    sys.modules.pop("probe_mod", None)
    try:
        first = importlib.import_module("probe_mod")
        second = importlib.import_module("probe_mod")
    finally:
        sys.path.remove(tmp)
        sys.modules.pop("probe_mod", None)

    print("imported __name__:", first.__name__)
    print("same module object:", first is second)
    print("top level ran:", first.STATE)

    out = subprocess.run([sys.executable, "probe_mod.py"], cwd=root,
                         capture_output=True, text=True, check=True)
    print("run as script:", out.stdout.strip())
```

Read the prints in order: the modelled search order; the module's `__name__` is `probe_mod`, not `__main__`, so its guard stayed quiet on import; both imports return the one cached object; its top level appended exactly once. Run as a script in the child process, the same file prints `run as main` — the guard, doing its one job, in both directions.

**Done when** you can predict all five lines from the search order, the cache, and the guard — before running it.

## Seeing the search
<!-- bite: 04df14d8-ba52-4517-8aea-9bcea6768777 -->

The four stops in order, with the cache waiting at the end: the first match wins, and the desk keeps it.

![How an import searches: import foo walks the script directory first, then the PYTHONPATH entries, then the standard library, then site-packages, the first match wins, and the loaded module is cached in sys.modules so importing it again in one process runs its top level only once](images/py-import-search.svg)

## Worked example 2: shadowing the standard library
<!-- bite: 656d0f1b-f8e5-41f7-bb90-85f73062e0da -->

Save as `shadow_check.py` and run it. The child processes do the importing; the parent just reports:

```python
import subprocess
import sys
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "json.py").write_text(
        "raise RuntimeError('my json shadow')\n"
    )
    (root / "usejson.py").write_text("import json\nprint(json)\n")

    out = subprocess.run([sys.executable, "usejson.py"], cwd=root,
                         capture_output=True, text=True)
    print("shadowed import return code:", out.returncode)
    print("shadowed error tail:", out.stderr.strip().splitlines()[-1])

    (root / "json.py").unlink()
    out = subprocess.run([sys.executable, "usejson.py"], cwd=root,
                         capture_output=True, text=True, check=True)
    print("unshadowed import works:", "json" in out.stdout)
```

With a local `json.py` beside the script, the script directory wins the search — the child exits $1$ with `RuntimeError: my json shadow`, a baffling message until you see the search order behind it. Delete the shadow and the very same importer loads the standard library's `json`. That is the whole classic failure, reproduced safely in a temporary folder so it can never shadow anything real.

## Worked example 3: the circular import, and the restructure behind it
<!-- bite: 4811c96a-8386-4e5c-9d28-b327c7785e43 -->

Save as `circular_demo.py` and run it:

```python
import subprocess
import sys
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "a.py").write_text(
        "from b import thing_b\nthing_a = 'A'\nprint('a finished')\n"
    )
    (root / "b.py").write_text(
        "from a import thing_a\nthing_b = 'B'\n"
    )
    (root / "main_circ.py").write_text("import a\n")

    out = subprocess.run([sys.executable, "main_circ.py"], cwd=root,
                         capture_output=True, text=True)
    print("circular import return code:", out.returncode)
    print("circular error tail:", out.stderr.strip().splitlines()[-1])

    # The bridge fix: import the module, look the attribute up at call time.
    (root / "a2.py").write_text(
        "import b2\n"
        "thing_a = 'A'\n"
        "def process():\n"
        "    return (thing_a, b2.thing_b())\n"
    )
    (root / "b2.py").write_text(
        "def thing_b():\n"
        "    return 'B'\n"
    )
    (root / "main_fixed.py").write_text(
        "import a2\nprint(a2.process())\n"
    )
    out = subprocess.run([sys.executable, "main_fixed.py"], cwd=root,
                         capture_output=True, text=True, check=True)
    print("module-import fix:", out.stdout.strip())
```

The first child exits $1$: `ImportError: cannot import name 'thing_a' from 'a'` — `b` asked for a name in a module that `a` had not finished defining. The fixed pair imports the module object and looks `thing_b` up when `process()` runs, by which time both top levels are done, and prints `('A', 'B')`. Treat the second pair as a bridge: the durable fix remains extracting what `a` and `b` share into a third module that both import.

## Worked example 4: src/, a public face, and -m
<!-- bite: d14f1a85-4e2b-4811-b781-3949c3e9932d -->

Save as `relative_and_package.py` and run it. It builds the `src/` layout from the step above in a temporary folder, then touches it three ways — as an installed-style import, as a `-m` run, and as a direct file run:

```python
import os
import subprocess
import sys
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    pkg = root / "src" / "mypackage"
    pkg.mkdir(parents=True)
    (pkg / "__init__.py").write_text(
        "from mypackage.core import Engine, run\n"
        "__all__ = ['Engine', 'run']\n"
    )
    (pkg / "core.py").write_text(
        "class Engine:\n"
        "    def start(self):\n"
        "        return 'engine started'\n"
        "def run():\n"
        "    return Engine().start()\n"
    )
    (pkg / "utils.py").write_text("def helper():\n    return 'helped'\n")
    (pkg / "needs_rel.py").write_text(
        "from .utils import helper\n"
        "print(helper())\n"
    )

    env = dict(os.environ, PYTHONPATH="src")

    out = subprocess.run([sys.executable, "-m", "mypackage.needs_rel"],
                         cwd=root, env=env, capture_output=True, text=True, check=True)
    print("-m run:", out.stdout.strip())

    out = subprocess.run([sys.executable, "src/mypackage/needs_rel.py"],
                         cwd=root, env=env, capture_output=True, text=True)
    print("direct run return code:", out.returncode)
    print("direct run error tail:", out.stderr.strip().splitlines()[-1])

    (root / "use_pkg.py").write_text(
        "import sys\n"
        "sys.path.insert(0, 'src')\n"
        "from mypackage import Engine, run\n"
        "print(run())\n"
        "print(Engine().start())\n"
    )
    out = subprocess.run([sys.executable, "use_pkg.py"], cwd=root,
                         capture_output=True, text=True, check=True)
    print("public face:", out.stdout.strip().splitlines())
```

Three results: `-m mypackage.needs_rel` with `PYTHONPATH=src` prints `helped`, because `-m` runs the module inside its package; the direct file run exits $1$ with `ImportError: attempted relative import with no known parent package`; and `from mypackage import Engine, run` works through the `__init__.py` re-export even though both names live in `core.py`. That third line is the `src/` habit in miniature — import the installed surface, not the loose folder.

**Done when** you can explain all three results from the search order, the package context `-m` sets up, and the re-export.

## The Python in this lesson
<!-- bite: 4627c532-2413-4ec0-abe0-1bf6512aa611 -->

1. **`sys.path` order**: Script directory (or cwd in the REPL), then `PYTHONPATH`, then the standard library, then `site-packages`. First match wins — which is why shadowing happens.
2. **`sys.modules`**: The import cache. One top-level execution per process; a second import returns the same object; `importlib.reload` is the deliberate exception.
3. **`__name__` guard**: `"__main__"` when run, the module name when imported. The guard is also what keeps `multiprocessing` child processes from re-running your script on Windows and macOS.
4. **`python -m package.module`**: Runs the module with its package context, so relative imports work. The direct-file spelling of the same module has no knowing parent.
5. **`__all__`**: The names a package or module offers publicly — what `import *` would take, and a signal of intent to readers and linters.
6. **`TYPE_CHECKING`**: `True` only under a static checker. Imports under it exist for annotations and cost nothing at runtime.

## Common pitfalls and traps
<!-- bite: 8aeaaaa5-6af7-4ecd-b20c-866c4d0a72c7 -->

1. **Naming a project file `json.py`, `string.py`, `random.py` or `email.py`.** It shadows the standard library module in every run from that directory, and the error message points everywhere except at your filename.
2. **`from module import *`.** Unknown names land in your namespace and silently shadow your own. Name what you use.
3. **Heavy top-level code and a fat `__init__.py`.** Every importer pays at import time, in every process — a common cause of slow CLI startup.
4. **Treating a circular import as a syntax puzzle.** Deferred imports bridge it; restructuring — a third module both sides import — is the fix. The cycle is a design signal.
5. **Relative imports in a directly-executed script.** There is no known parent package. Run it as `python -m package.module` instead.
6. **Top-level package, tests passing on the loose source.** The tests imported the folder, not the installed package, and a broken distribution shipped anyway. That is what `src/` prevents.

## Check your understanding
<!-- bite: 019170bb-95a4-498d-8e6a-f3092e4a347f -->

Try each one before you open the answer.

1. <!-- q: exact id="1861a5af" answer="script directory" accept="the script directory|directory of the script" -->
   `import foo` searches `sys.path` in order. What is searched first?

   <details><summary>Answer</summary>

   The script directory — the directory of the script being run, or the cwd at the REPL. That is also why a same-named local file shadows the standard library.

   </details>

2. <!-- q: mcq id="fe9e6dbf" -->
   Ten modules in one process each run `import probe`. How many times does `probe`'s top-level code execute?

   - [ ] Ten times, once per importer
   - [x] Once — the first import caches it in `sys.modules`
   - [ ] Zero — imports never execute top-level code

   <details><summary>Answer</summary>

   Once. The first import loads and caches the module object; the other nine imports return that same object. Editing the file mid-process changes nothing without a reload.

   </details>

3. <!-- q: gap id="b2f43549" answers="__main__" -->
   Inside `if __name__ == "___":`, the comparison is true when the file is run as a script.

   <details><summary>Answer</summary>

   `__main__`. When the same file is imported, `__name__` holds the module's name instead, and the block stays quiet.

   </details>

4. <!-- q: mcq id="08f43692" -->
   A script inside a package uses `from .utils import helper` and is run directly as `python package/module.py`. What happens, and what is the usual fix?

   - [ ] It works — relative imports resolve from the cwd
   - [x] `ImportError: attempted relative import with no known parent package` — run it with `python -m package.module`
   - [ ] It silently imports a top-level `utils` instead

   <details><summary>Answer</summary>

   The direct run has no package context, so the relative import cannot know its parent. `-m` runs the module as part of its package, which is what the dots need.

   </details>

5. <!-- q: exact id="1a16748b" answer="thing_a" -->
   `a` imports `thing_b` from `b`; `b` imports `thing_a` from the half-executed `a`. Which name does the `ImportError` say cannot be imported?

   <details><summary>Answer</summary>

   `thing_a`. Importing `a` registered it in `sys.modules` before its body finished, so `b`'s import found the placeholder — and the name defined further down `a` did not exist yet.

   </details>

6. <!-- q: open id="75139ca2" -->
   Why does the `src/` layout catch breakage that a top-level package lets through? Answer in terms of what the tests import.

   <details><summary>Answer</summary>

   With a top-level package, the project root is on `sys.path` during tests, so tests import the loose source directory — which can pass while the installed package is broken. Under `src/`, the source folder is not importable directly, so tests can only import the genuinely installed package: you test what you ship.

   </details>

## Check your understanding: worked problems
<!-- bite: 2156c7bf-6a22-42b9-9b94-5b29538ae60f -->

1. <!-- q: exact id="121b1464" answer="3" -->
   The search order is: script directory, `PYTHONPATH`, standard library, `site-packages`. At which numbered position is the standard library searched?

   <details><summary>Answer</summary>

   $3$. First the script's own directory, then any `PYTHONPATH` entries, then the standard library, and only then your environment's `site-packages`.

   </details>

2. <!-- q: exact id="5c5098ae" answer="1" -->
   A module's top level appends `"ran"` to its own list `STATE`. One process imports the module twice and reads `STATE` afterwards. How long is `STATE`?

   <details><summary>Answer</summary>

   $1$. The second import returns the cached module object from `sys.modules`; the top level that appends ran only on the first import.

   </details>

3. <!-- q: exact id="908331f9" answer="helped" -->
   A package `mypackage` under `src/` contains `utils.helper()` returning `"helped"`, and `needs_rel` does `from .utils import helper` then prints `helper()`. With `PYTHONPATH=src`, the command is `python3 -m mypackage.needs_rel`. Type the printed output.

   <details><summary>Answer</summary>

   `helped`. `-m` runs the module inside its package, so the relative import resolves; the same file run directly would raise the no-known-parent-package `ImportError`.

   </details>

4. <!-- q: open id="1cb58633" -->
   Two new modules import each other and the program dies with `ImportError: cannot import name` on the second. Diagnose the mechanism in two sentences, and give the best first fix.

   <details><summary>Answer</summary>

   The first module is registered in `sys.modules` while only half-executed, so the second's import of a not-yet-defined name fails. The best first fix is restructuring: extract what they share into a third module both import — deferring with a function-level import is a bridge, not a cure.

   </details>

## Practice — independent task
<!-- bite: 460c88d6-373b-4a3f-9225-9b1fcdc5531a -->

In your own `python-course/` folder:

1. Create `src/scripttools/` with `core.py` defining `greet(name)` returning a greeting, `utils.py` defining `shout(text)` returning the uppercased text, and `__init__.py` that re-exports `greet` and declares `__all__ = ["greet"]`.
2. Add `cli.py` inside the package that imports `shout` with a relative import and prints `shout(greet("Ada"))` under an `if __name__ == "__main__":` guard.
3. Run it three ways from `python-course/`: `PYTHONPATH=src python3 -m scripttools.cli`; the direct file `python3 src/scripttools/cli.py` (record its error); and a one-liner `PYTHONPATH=src python3 -c "from scripttools import greet; print(greet('Ada'))"`.

**Done when** the `-m` run prints the uppercased greeting, the direct run fails with the no-known-parent-package error you can now explain, and the public-face import works through `__init__.py` without naming `core`.

## Your project so far
<!-- bite: f62889bd-bcbf-4746-8a9e-00e9ed7d7da4 -->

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
├── import_cache_check.py  ← worked example 1: search order, cache, guard
├── shadow_check.py        ← worked example 2: a local json.py wins, then goes
├── circular_demo.py       ← worked example 3: half-executed, then module import
└── relative_and_package.py ← worked example 4: src/, -m, the public face
```

## Tradeoffs, limits and extensions
<!-- bite: 1525c2ad-640c-44bf-952b-80483382aee4 -->

Absolute imports are unambiguous and survive file moves; relative imports are honest inside a self-contained package and brittle outside one — the `-m` spelling is their price of admission. The `src/` layout costs an install step (`pip install -e .` in real projects) and buys the one thing a top-level package cannot: tests that import the shipped artifact. Letting `__init__.py` re-export a stable surface preserves that surface when implementations move, at the cost of import time paid by every consumer — keep it cheap and let heavy names live at their real address. And the cache that makes imports nearly free after the first is the same cache that makes REPL reloads stale and circular imports fail half-built: one mechanism, three faces.

## Before moving on
<!-- bite: 4b727889-1d7d-4941-8550-8bcc48f096d2 -->

The search order predicts your shadow, the cache predicts your stale REPL, the guard predicts your quiet import, and a `src/` package now stands in your folder importing through its public face. The last piece of the `python-course/` tour is everything Python already ships in the box.

**Next:** [[languages/06-python/11-the-standard-library|11 — The Standard Library]]. Paths as objects, times in UTC, and `secrets` where `random` would be a bug.

## Related
<!-- bite: a7a9a325-f071-44b7-823c-fae64a6bd416 -->
- [[languages/06-python/01-installing-and-setting-up-python|the toolchain]] — venvs and `pyproject.toml`
- [[languages/06-python/13-testing-and-tooling|testing]] — why layout and test imports interact
- [[languages/06-python/08-typing-and-type-hints|typing]] — `TYPE_CHECKING`
- [[backend/04-structuring-a-backend/index|structuring a backend]] — layout at application scale

## About this lesson
<!-- bite: e02f2692-1066-44df-9e8f-a26bfb83d087 -->

- **Run-verified:** every complete program printed here was run with this machine's `python3` (Python 3.14.10) using only the standard library — `import_cache_check.py` (top level observed running once, guard observed in both directions), `shadow_check.py` (local `json.py` observed winning, then the standard library loading), `circular_demo.py` (the half-executed `ImportError` observed, then the module-import bridge printing `('A', 'B')`) and `relative_and_package.py` (`-m` printing `helped`, the direct run's no-known-parent error, the `__init__.py` re-export). Fragments are labelled: the four import shapes, the `__main__` skeleton, the relative-import spellings, the circular pair and the `TYPE_CHECKING` sketch. The search-order list itself is the documented order, labelled modelled in worked example 1.
- **Level:** Intermediate. How `import` actually resolves, why circular imports happen, and the project layout that avoids most import pain.

*Source: [reference] — from the Python import system docs and the Packaging User Guide.*
