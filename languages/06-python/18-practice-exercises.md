---
id: 74624d8d-189c-4cc0-8155-620483713fb2
---

# Practice Exercises

**Practice exercises are eighteen short programs that make you reproduce Python's traps yourself, so each behaviour is something you have seen happen rather than something you merely read.**

## Before you start
<!-- bite: 60250975-4686-414c-a28e-6899a0bdd906 -->

You should have worked through [[languages/06-python/01-installing-and-setting-up-python|lesson 01]]–[[languages/06-python/17-asyncio-in-depth|lesson 17]]: the data model, scope, classes, generators, decorators, typing, files, regular expressions, concurrency and asyncio — every exercise below links back to the lesson that taught its mechanism, and you will need that lesson's vocabulary in your head while you run it. You also need your `python-course/` folder from [[languages/06-python/17-asyncio-in-depth|lesson 17]], still on disk with its virtual environment.

After this lesson you will be able to:

1. Predict each exercise's output *before* running it, write the prediction down, and say afterwards which mechanism made the real output differ or agree.
2. Reproduce all eighteen traps — identity, defaults, copying, scope, hashing, generation, teardown, files, imports, backtracking, the GIL and the blocked loop — from a blank file, without copying a solution.
3. Explain each trap in plain words well enough that a nearby bug report would remind you of the exercise.

What to have ready: Python 3.11 or newer (the course was measured on 3.14.10, and the shapes below are the claim, not the exact digits on your machine), a virtual environment, and `pip install pytest mypy ruff httpx` only when an exercise reaches for them. Most exercises are provable in a REPL or a ten-line scratch script — keep them as scratch probes, not as new permanent files in `python-course/`.

How to attempt every exercise, in this order: **predict → run → explain → check.** Write your predicted output first, in a comment or on paper. Run the code. Then say, out loud or in a sentence, *why* the output came out as it did — that sentence is the point of the exercise. Only after you have attempted an exercise and written your explanation may you open the matching solution in lesson 19; checking early turns a reproduction into a copying task and deletes the surprise that does the teaching. If you are stuck after a genuine attempt, re-read the linked lesson section first, and use lesson 19 last.

## What these exercises are
<!-- bite: 7ed88989-3350-482b-911e-43e49eeb6f79 -->

[[languages/06-python/17-asyncio-in-depth|Lesson 17]] ended with the course turning from learning each mechanism to reproducing every trap on demand. That is what these eighteen exercises are: the same behaviours the lessons taught, rebuilt by your own hands in an order that walks the whole course again — the data model first, then the idioms, then real Python in files, imports, expressions and concurrency. Almost all of them are provable in a REPL or a ten-line script, because the point is to *see* the behaviour: a gotcha you have reproduced is one you will recognise at 2 a.m., and a gotcha you have only read about is one you will ship.

## Think of it like this
<!-- bite: 7de0944e-c6b3-4c1f-864b-7a6ef63b18a7 -->

Think of it like a fire drill. Nobody learns where the exits are by reading the building's safety notice on a quiet afternoon; you learn by walking the stairs in noise, finding the door that sticks, and doing it until the route is in your legs. These exercises are drills for failure: each one makes a small, safe version of a real mistake happen on purpose, in a scratch file where nothing matters, so the pattern is familiar when it shows up uninvited in real work.

**Where the analogy stops working.** A drill has an instructor watching for mistakes, and here there is no instructor — your prediction written before the run is the closest thing to a witness. And unlike a fire drill, every drill here ends with an explanation you owe yourself: the walk is worthless if you cannot say why the door stuck.

## Where we stopped
<!-- bite: 39112086-0bbc-4709-a46d-d6581383108a -->

`python-course/` holds [[languages/06-python/01-installing-and-setting-up-python|lesson 01]]–[[languages/06-python/17-asyncio-in-depth|lesson 17]], ending with the five asyncio scripts from [[languages/06-python/17-asyncio-in-depth|lesson 17]] — `async_fetchers.py`, `structured_tasks.py`, `cancellation_timeouts.py`, `loop_freeze.py` and `async_protocols.py` — on top of everything from the earlier lessons. This lesson adds no new stage to that project: the eighteen exercises are short scratch probes, run in a REPL or in throwaway files, and anything worth keeping from them can stay in your notes beside the project rather than inside it. The project thread closes here; the reps are yours.

## Seeing the exercise map
<!-- bite: 615766b0-e0cd-4e7c-8b8c-a0d2068af58f -->

![Exercise map grouped by gotcha family: environment exercise 1, identity defaults and copies exercises 2 to 4, scope and closures 5 to 6, classes sets and dataclasses 7 to 8, laziness and generators 9 to 10, decorators context managers and typing 11 to 13, files imports and regular expressions 14 to 16, concurrency 17 to 18 — eight families, eighteen exercises, each appearing once](images/py-exercise-map.svg)

Eight families, eighteen exercises, each one appearing exactly once — the same grouping the parts below use to walk the course again.

## Part A — The data model (notes 01–04)
<!-- bite: d8281ea6-9dac-4215-b485-377296a10b3f -->

The foundation first: environments, identity, defaults, copying and scope — the behaviours underneath everything else in the course. Work them in order if you can; exercise 3's mechanism comes back deliberately in exercise 6.

**Done when** you have attempted all six, predicted each output first, and can explain each result without opening the solutions.

## Exercise 1: Break your own environment, then fix it
<!-- bite: 109c052e-a721-4768-bfb2-16c4b2268da1 -->

In one venv, `pip install "requests==2.28.0"`. In a second venv, install `requests==2.31.0`. Show both installed simultaneously and independently. Then run `pip list` in each and outside both.

**Done when:** you can explain what `activate` actually changed (hint: `which python`, `echo $PATH`) → [[languages/06-python/01-installing-and-setting-up-python|lesson 01]].

## Exercise 2: Make `is` lie to you
<!-- bite: c17110f3-c2d6-44d7-a385-ef00a7bfa3d0 -->

In an **interactive REPL** (this matters), enter `a = 257` and `b = 257` on separate lines, then `a is b`. Repeat with `256`. Now put the same four lines in a **script** and run it — you'll get a different answer. Finally, in the script, try `a = int("257"); b = int("257"); a is b`.

**Done when:** you have three different results from code that means the same thing, and can explain why the script differs from the REPL. **This is the exercise that should permanently stop you writing `is` for value comparison** → [[languages/06-python/02-the-data-model|note 02]].

## Exercise 3: Catch the mutable default in the act
<!-- bite: 546510a0-27d9-44b7-82c3-4a7fb90a1381 -->

Write `def add(item, basket=[])`, call it three times, and print the result each time. Then print `add.__defaults__` and explain what you're looking at. Fix it.

**Done when:** you've seen the accumulating list *and* inspected the function object holding it → [[languages/06-python/02-the-data-model|note 02]].

## Exercise 4: Defeat your own copy
<!-- bite: 75d6ecbf-a7dd-4b36-bbc7-bfce5fb3df09 -->

Take `grid = [[1,2],[3,4]]`. Copy it three ways (`.copy()`, `list(grid)`, `grid[:]`), mutate an inner list, and show all three "copies" changed. Then fix it, and time `copy.deepcopy` on a 10,000-element nested structure.

**Done when:** you can state what shallow copies share and why deep copying isn't the default → [[languages/06-python/02-the-data-model|note 02]].

## Exercise 5: Trigger `UnboundLocalError` deliberately
<!-- bite: b7356c32-a6b6-4090-b472-e8e81725c414 -->

Write a function that reads a module-level counter and increments it. Watch it fail *before printing anything*. Then fix it three ways: `global`, passing-and-returning, and a class.

**Done when:** you can explain why the error happens on the read, given the assignment is on the same line → [[languages/06-python/04-functions-and-scope|note 04]].

## Exercise 6: Get `[2, 2, 2]` from a loop over `range(3)`
<!-- bite: 1a75205c-6d27-49f8-ad69-cb1c4451c9cf -->

Build a list of lambdas in a comprehension that each return the loop variable. Call them all.

**Done when:** you've reproduced the late-binding result, fixed it with a default argument, and can say what the closure captured → [[languages/06-python/04-functions-and-scope|note 04]].

## Part B — Idioms (notes 05–08)
<!-- bite: 7323683b-1e11-4618-bd39-079a465b9564 -->

Now the idioms every real codebase leans on: classes and hashing, laziness, decorators, teardown and gradual typing — each exercised at the exact point where the idiom fails if written carelessly.

**Done when** you have attempted all seven, predicted each output first, and can point at the line in each case where the careless version went wrong.

## Exercise 7: Break a set with a bad class
<!-- bite: 6cd491c8-17cf-43b6-bd88-1083d3e23dcf -->

Write a `Point` with `__eq__` comparing x and y, and **no** `__hash__`. Put one in a set. Then add `__hash__`, put two equal points in a set, and check the length.

**Done when:** you've seen the `TypeError`, know what Python did to `__hash__` when you defined `__eq__`, and the set of two equal points has length 1 → [[languages/06-python/05-classes-and-the-object-model|note 05]].

## Exercise 8: Get Python to protect you, once
<!-- bite: ec753928-4b79-492d-8a6b-3c9833528a45 -->

Write `@dataclass class Cart: items: list = []`. Run it.

**Done when:** you've read the error, and can say why the dataclass machinery can catch this when a plain `def` cannot → [[languages/06-python/05-classes-and-the-object-model|note 05]].

## Exercise 9: Measure the memory difference laziness buys
<!-- bite: fd7f9b6c-f3a1-47a8-bd26-5f6fa1b5afbc -->

Build `[x*x for x in range(5_000_000)]` and measure the process's memory. Do the same with a generator expression. Then `sum()` both.

**Done when:** you have two memory figures roughly three orders of magnitude apart and identical sums → [[languages/06-python/06-iterators-generators-and-comprehensions|note 06]].

## Exercise 10: Consume a generator twice
<!-- bite: 6dd0c785-68de-43ae-b3f0-a2bd952b576e -->

Write a function returning a generator of the lines in a file. Call `sum(1 for _ in gen)` then `list(gen)`.

**Done when:** the second returns empty, you understand why, and you've written a version where calling it twice works → [[languages/06-python/06-iterators-generators-and-comprehensions|note 06]].

## Exercise 11: Ruin a traceback, then repair it
<!-- bite: da2148da-c59d-4b6e-8e8b-8d2feaa3a6df -->

Write a logging decorator **without** `@functools.wraps`. Decorate a function, raise inside it, and read the traceback and `func.__name__`. Add `@wraps` and compare.

**Done when:** you can point at exactly what changed in the traceback and in `help(func)` → [[languages/06-python/07-decorators-and-context-managers|note 07]].

## Exercise 12: Write a context manager that survives an exception
<!-- bite: 91448fe0-2b33-4f36-b6d1-54859729b417 -->

Build a `@contextmanager` timer that prints elapsed time. Test it on a block that raises. Then remove the `try/finally` and test again.

**Done when:** you've seen the timing *not print* without `finally`, which is the whole reason the pattern exists → [[languages/06-python/07-decorators-and-context-managers|note 07]].

## Exercise 13: Let a type checker find a real bug
<!-- bite: 1d4ebe8a-7397-4360-b94d-42a0635e969e -->

Take any script of yours over ~100 lines. `pip install mypy`, run it, and count the findings. Fix the `None`-related ones.

**Done when:** you have a count, and at least one finding is a genuine bug rather than a missing annotation. **If mypy finds nothing, your script is too small** → [[languages/06-python/08-typing-and-type-hints|note 08]].

## Part C — Real Python (notes 09–17)
<!-- bite: 66144052-20c1-48a4-84ff-515c989118b8 -->

The last five are where careless code stops being untidy and starts losing data, hanging servers or freezing loops. Each one is bounded — a scratch file, two small modules, a handful of timings — so the damage stays in the drill.

**Done when** you have attempted all five, predicted each output first, and can say what you would change in production code that showed the same shape.

## Exercise 14: Lose a file to `"w"`, then make it atomic
<!-- bite: c1fd6efe-9683-45b8-9e42-5687774d12e0 -->

Write a script that opens a file with `"w"` and then raises before writing. Show the original is gone. Then implement the temp-file + `os.replace` pattern and repeat.

**Done when:** the naive version destroys data and yours doesn't → [[languages/06-python/15-files-and-io|note 15]].

## Exercise 15: Build a circular import, then fix it three ways
<!-- bite: 636dbe59-2eb3-4b06-b965-bc8abba4a304 -->

Two modules importing a name from each other. Reproduce the `ImportError`. Fix it by (a) extracting a third module, (b) importing inside the function, (c) `import module` rather than `from module import name`.

**Done when:** you can say which fix you'd actually use and why the error message mentions a *partially initialised* module → [[languages/06-python/10-modules-packages-and-imports|note 10]].

## Exercise 16: Hang your own program with a regex
<!-- bite: 83da49c0-c838-4792-9b74-4034d9f4a201 -->

Time `re.match(r"(a+)+$", "a" * n + "b")` for n = 15, 20, 25, 28.

**Done when:** you have four timings showing roughly doubling per step, and can explain why an *almost*-matching input is the worst case → [[languages/06-python/16-regular-expressions|note 16]].

## Exercise 17: Prove the GIL exists, then defeat it
<!-- bite: 92ffa9f7-c45c-45dd-818f-4faa1db06542 -->

Write a CPU-bound function (a tight numeric loop). Run it: serially ×4, in 4 threads, and in 4 processes. Time all three. Then repeat with an **I/O-bound** function (`time.sleep(1)`).

**Done when:** you have six timings, and the threading result flips between the two workloads. **This is the single most valuable exercise here** → [[languages/06-python/12-concurrency-and-the-gil|note 12]].

## Exercise 18: Make async actually concurrent, then break it
<!-- bite: ee72ffef-e4fa-4f6d-94d8-a970f8c7592a -->

With `httpx.AsyncClient`, fetch 10 URLs with sequential `await`s and time it. Switch to `asyncio.gather` and time again. Then insert a single `time.sleep(2)` into one coroutine and observe the effect on the others.

**Done when:** you have three timings, and the blocking call demonstrably froze tasks that had nothing to do with it → [[languages/06-python/17-asyncio-in-depth|note 17]].

## Check your understanding
<!-- bite: b3b51849-84f8-451e-9977-6cca1b45925d -->

These are not the exercises again — the exercises you have just run are the practice, and repeating them here would only test whether you remember outputs. Each question below uses the same traps with fresh numbers, so it tests whether you can predict a *new* case: Try each one before you open the answer.

1. <!-- q: mcq id="be090fd3" -->
   `funcs = [lambda: i for i in range(4)]`, then `[f() for f in funcs]` is evaluated after the loop finishes. What comes out?

   - [ ] `[0, 1, 2, 3]`
   - [x] `[3, 3, 3, 3]`
   - [ ] `[0, 0, 0, 0]`

   <details><summary>Answer</summary>

   $[3, 3, 3, 3]$ — the lambdas capture the variable `i`, not its value at definition time, and by the time any of them is called the loop has left `i` at $3$. The fix binds the value at definition: `lambda i=i: i`.

   </details>

2. <!-- q: mcq id="b7effce6" -->
   `def remember(word, seen=[]): seen.append(word); return seen` is called as `remember("first")` and then `remember("second")`. What does the second call return?

   - [ ] `["second"]`
   - [x] `["first", "second"]`
   - [ ] `["first"]`

   <details><summary>Answer</summary>

   `["first", "second"]` — the default list is created once, when the function is defined, and both calls append into that same list, which you can inspect afterwards in `remember.__defaults__`. The fix is a `None` sentinel with a fresh list per call.

   </details>

3. <!-- q: exact id="d028d901" answer="2.4" -->
   Twelve simulated fetches of $0.2$s each are awaited one at a time, ignoring overhead. How many seconds does the sequential version take?

   <details><summary>Answer</summary>

   $\text{sequential} = 12 \times 0.2$ (twelve waits end to end, put the values in)

   $\text{sequential} = 2.4$ (multiply)

   $2.4$s — and under a gather over the same twelve, about $0.2$s, one wait's length, which is the whole difference between async syntax and actual concurrency.

   </details>

4. <!-- q: open id="116eb029" -->
   Pick the exercise whose result surprised you most. State what you predicted before you ran it, what actually came out, and the mechanism that explains the gap — in your own words, without looking at the solution.

   <details><summary>Answer</summary>

   A complete answer names a specific prediction ("the script and the REPL will agree"), the observed result that broke it, and the mechanism in plain words ("the compiler shares equal constants within one compiled module, but each REPL statement compiles separately"). If your only surprise is now "I should have predicted that," write down what evidence would have changed the prediction — that is the part your future self needs at 2 a.m.

   </details>

## Tradeoffs, limits and extensions
<!-- bite: b3ab6fa9-4c5a-4731-8884-51195aef8f3b -->

These drills reproduce CPython's behaviour specifically: identity tricks, constant sharing and the GIL are implementation details that other interpreters and the free-threaded build may change, so treat the *mechanisms* as the lesson and the exact outputs as a snapshot to re-observe on your own build. Timings in exercises 16–18 are shapes on your machine, not constants — a quieter machine, a different core count or a loaded laptop will move every digit while keeping the orderings. Exercise 18's real fetches depend on your network and your ten URLs; lesson 19 measures the same shapes with simulated waits, labelled as such. Exercises 1 and 13 need packages installed, and 13 needs a script of yours worth checking — a two-line file will tell you nothing, which is itself the finding the exercise warns about. What these exercises deliberately do not do: none of them is a project. They are reps against known traps; the building comes next.

## Before moving on
<!-- bite: a35801aa-d42d-4ac6-aaf0-71a44df47e13 -->

Eighteen traps, each reproduced by your own hand, predicted before it ran and explained after: environments that isolate, names that alias, defaults that remember, scopes that decide early, hashes that refuse, generators that empty, tracebacks that lie, teardowns that skip, files that truncate, imports that half-load, patterns that explode, threads that wait and loops that freeze. The Python course thread — `python-course/` from [[languages/06-python/01-installing-and-setting-up-python|lesson 01]]'s first script to [[languages/06-python/17-asyncio-in-depth|lesson 17]]'s async protocols — is complete, and these exercises are its proof rather than its continuation.

**Done when** all eighteen have been attempted in the predict → run → explain order, and you can reproduce any one of them from a blank file without opening the solutions.

**Next:** [[languages/06-python/19-practice-exercises-solutions|19 — Practice Exercises: Solutions]]. Now — and only now that every exercise has been attempted — open the worked answers, compare shapes rather than digits, and read the three places where this conversion's re-run corrected the original figures.

Beyond the solutions, **build something real**: the language projects at [[languages/projects|Languages — Projects]] are the subject's next step (several Python entries there reuse these exact traps), and [[programming-fundamentals/12-choosing-what-to-build-next|what to build next]] helps you pick one rather than starting a nineteenth exercise.

## Related
<!-- bite: ef32db0d-f7f8-4a18-af6f-e625a1e46d1b -->

- [[languages/06-python/19-practice-exercises-solutions|Solutions]] — after you've tried
- [[languages/06-python/index|Python course]]
- [[learning/06-ai-as-sparring-partner|AI as sparring partner]]

## About this lesson
<!-- bite: 0eac1fd9-aa3d-43cd-9349-035f135b0cd2 -->

- **Run-verified:** every exercise here was re-checked against its solution run on this machine's `python3` (Python 3.14.10) during the December 2026 conversion — both venv installs of `requests` side by side (2.28.0 and 2.31.0, system copy untouched), the REPL/script identity split, the memory figures in exercise 9 reproduced byte for byte, the circular import and all three fixes, the atomic write leaving the original intact, and simulated timings for exercises 16–18. Three figures in the solutions needed correction; lesson 19 flags each one where it stands.
- **Level:** Beginner → Advanced. **Covers:** Eighteen exercises over the whole course. **Every one reproduces a real Python behaviour rather than describing it.**
- **Reported, not run here:** the timings your machine produces for exercises 16–18, real `httpx` fetches in exercise 18 against live URLs, and mypy findings on your own script in exercise 13 — those are the learner's runs, and their shapes, not their digits, are the claim.

*Source: [reference] — written Aug 2026 to close the gap this course's exercises then named; converted to the teaching standard Dec 2026.*
