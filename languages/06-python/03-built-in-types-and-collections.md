---
id: da152ad4-237a-402b-885e-b1ceb8a7ba15
---

# Built-in Types and Collections

**The built-in collections are ready-made containers — strings, lists, tuples, dictionaries and sets — whose different costs decide which one fits a job.**

## Before you start
<!-- bite: b67b65ec-911d-4b86-abf3-00e86f180e49 -->

You should have [[languages/06-python/02-the-data-model|02 — The Data Model]] paying off: names label objects, lists mutate in place, ints and strings rebind. You need `python-course/` with its environment from [[languages/06-python/01-installing-and-setting-up-python|lesson 01]], and lists and dictionaries met in [[programming-fundamentals/07-collections|collections]] at the level of "ordered sequence" and "key-value pairs".

After this lesson you will be able to:

1. State the cost of the common operations on `str`, `list`, `tuple`, `dict` and `set`, and pick the container whose cost fits the job.
2. Slice, unpack and merge the way idiomatic Python does, and format text with f-strings.
3. Replace hand-written counting, grouping and queue code with `Counter`, `defaultdict` and `deque`.
4. Say when a comprehension stops being a good idea and the loop underneath it is clearer.

## What built-in collections are
<!-- bite: 2a137406-d5f5-47a8-8c72-97fe31a56d83 -->

Python's built-in collections are unusually good, which is why idiomatic Python reaches for a plain `dict` where other languages would define a class. [[languages/06-python/02-the-data-model|Lesson 02]] gave every value the same object model; this lesson prices the containers that model hands you most. Knowing their costs is most of writing fast Python: the same search is a full scan in a list and a single probe in a set, and that difference, multiplied by a loop, is the whole performance story more often than any clever algorithm.

## Think of it like this
<!-- bite: bf34aadc-487e-4d8a-854e-7d125914efb0 -->

Think of containers in a kitchen. A shelf row keeps every jar in order: grabbing the third jar is instant, but squeezing a new jar in at the front means shuffling everything along. Labelled hooks by the door hold each key once: finding a key is instant, but there is no first or third hook. A labelled jar with a price tag answers "how much is the rice?" without opening anything.

**Where the analogy stops working.** Kitchen effort is never measured; these costs are exact counts of comparisons, probes and moved elements. And a shelf row of strings is immutable — putting a jar on it builds a whole new row — which no kitchen shelf has ever done.

## Where we stopped
<!-- bite: d2091ecc-e756-439b-a446-2ce6651133e4 -->

`python-course/` holds the [[languages/06-python/01-installing-and-setting-up-python|lesson 01]] scripts and [[languages/06-python/02-the-data-model|lesson 02]]'s four experiments. Nothing yet looks anything up for a living. This lesson adds `collections.py` experiments: string-building costs, counted scans, grouping, and order-keeping dedupe.

## Terms used in this lesson
<!-- bite: e65514d4-ce56-4751-9ad2-8031e42a4f94 -->

1. **Sequence**: An ordered container you can index by position — a string, a list, a tuple. Position $0$ is the first element.
2. **Slice**: A selection written `start:stop`, start included and stop excluded, producing a new sequence (or string) with what was selected.
3. **Hashable**: An object whose hash value never changes while it sits in a set or as a dictionary key. Immutable objects are hashable in practice; lists are not.
4. **Membership**: The test `x in container` — "is this value here?" Its cost is the container's defining price: a scan for a list, a probe for a set.
5. **Amortised cost**: The average cost per operation over a run. Appending to a list is $O(1)$ amortised: occasionally it buys a bigger home, usually it just writes.
6. **Comprehension**: A one-line loop-as-expression — `[x ** 2 for x in numbers if x % 2 == 0]` — that builds a list, set, dictionary or generator.

## Step 1: Strings — immutable text, f-strings and bytes
<!-- bite: 12f57c8b-dfce-422a-bf22-556aa68473bb -->

Strings are immutable sequences of Unicode code points. Every operation returns a new string:

```python
name = "Kingsley"
print(name.upper())    # a NEW string; name is unchanged
print(name[0])         # 'K'
print(name[-1])        # 'y'  — negative indexes count from the end
print(name[0:4])       # 'King'  — slice: start inclusive, stop exclusive
print(name)            # still 'Kingsley'
```

## Step 1: Strings: f-strings and bytes
<!-- bite: 160648f8-51e5-4004-adbe-449cfdacfa50 -->

**f-strings are the only formatting you need** (3.6+), with the debugging shorthand (3.8+) using `=`:

```python
name = "Kingsley"
value = 1234567.891
print(f"{name} has {len(name)} letters")
print(f"{value:.2f}")      # 2 decimal places
print(f"{value:,}")
print(f"{name=}")
```

**`str` vs `bytes` is a real distinction, not a legacy wart.** `str` is text; `bytes` is binary. Files, sockets and hashes give you `bytes`, and you `.decode()` to get text or `.encode()` to go back. Python 3 refuses to guess, which is why porting Python 2 code hurts and why your code that works locally doesn't break on a server with a different locale.

**Done when** you can say what `name.upper()` leaves behind, and write a thousands-separated, two-decimal f-string from memory.

## Step 2: Lists and what their operations cost
<!-- bite: 46e2defe-c161-462d-9bb4-4b83864bb068 -->

Lists are dynamic arrays: ordered, mutable, heterogeneous (though mixed types usually signal a design problem).

| Operation | Cost |
|---|---|
| `lst[i]`, `len(lst)` | $O(1)$ |
| `append`, `pop()` from the end | $O(1)$ amortised |
| `insert(0, x)`, `pop(0)` | $O(n)$ — everything shifts |
| `x in lst` | $O(n)$ — a full scan |
| `sort()` | $O(n \log n)$ — Timsort, and very fast on partly-sorted data |

**Two of those rows are where slow Python comes from.** `insert(0, x)` in a loop is quadratic — use `collections.deque` (step 7). And `x in lst` inside a loop over another list is $O(n \times m)$ — use a `set` → [[programming-fundamentals/07-collections|collections]].

## Step 2: Lists: slicing copies
<!-- bite: b399c0da-9abd-4f4e-b402-eb71f4b4481d -->

Slicing works on any sequence and always produces a copy:

```python
lst = [0, 1, 2, 3, 4, 5]
print(lst[2:5])     # elements 2, 3, 4
print(lst[::2])     # every second element
print(lst[::-1])    # reversed (a copy)
print(lst[:])       # a shallow copy of the whole thing
```

**Done when** you can look at `insert(0, x)` in a loop and name the container that replaces it, and the cost row that condemns it.

## Step 3: Tuples — records and hashable sequences
<!-- bite: 082f8f9a-f08a-444c-a33f-993142b99048 -->

Tuples are immutable sequences with two genuinely different uses. **A fixed record**, where position has meaning — `(x, y)`, `(name, age)`. This is the real use, and `NamedTuple` or a dataclass is usually clearer → [[languages/06-python/05-classes-and-the-object-model|note 05]]. **A hashable sequence**, so it can be a `dict` key or sit in a `set` — which lists cannot.

```python
point = (3, 4)
x, y = point
print(x, y)

items = ["rice", "beans", "ripe plantain"]
first, *rest = items
print(first, rest)          # rest is a list

a, b = 1, 2
a, b = b, a                 # swap, no temp variable
print(a, b)

prices_by_day = {(1, "rice"): 1400}   # a tuple key: hashable, lists are not
print(prices_by_day[(1, "rice")])
```

## Step 3: Tuples: unpacking everywhere
<!-- bite: 873768a5-30a0-408a-9b18-ce9d36c2d02c -->

`enumerate` and `mapping.items()` hand you these unpackings in loops everywhere: `for i, item in enumerate(items): ...` and `for k, v in mapping.items(): ...`.

**Done when** you can say which of the two tuple uses a `(x, y)` coordinate needs, and why neither use works with a list.

## Step 4: Dictionaries — the most important type
<!-- bite: 8ddfbc52-fa6b-40ce-8e2b-c9053d881ee0 -->

Dictionaries are hash maps, and the single most important type in Python — objects, modules, classes and keyword arguments are all backed by them.

```python
prices = {"apple": 1.20, "bread": 2.50}
print(prices["apple"])              # 1.20 — KeyError if missing
print(prices.get("milk"))           # None if missing
print(prices.get("milk", 0))        # a default
print(prices.setdefault("milk", 0))         # get, inserting the default if absent
print(prices)                       # milk now stands in the dict
```

## Step 4: Dictionaries: order, keys and idioms
<!-- bite: fadd4afc-8bd6-4d07-bfc4-e773a7377e51 -->

Insertion order is preserved (guaranteed since 3.7). Keys must be **hashable** — immutable, in practice. The idioms worth internalising:

```python
pairs = [("a", 1), ("b", -2), ("c", 3)]
print({k: v for k, v in pairs if v > 0})       # comprehension
defaults = {"salt": 1, "stock": 2}
overrides = {"stock": 5}
print({**defaults, **overrides})              # merge (or | in 3.9+)
for key, value in defaults.items():
    print(key, value)                          # NOT for key in d: d[key]
```

**Done when** you reach for `.get(...)` with a default instead of subscripting a maybe-missing key, and iterate `.items()` without thinking.

## Step 5: Sets — uniqueness and fast membership
<!-- bite: 097aacc9-7638-4a7e-afd5-ef01b4d1b3c9 -->

Sets are unordered collections of unique hashable items. **$O(1)$ membership**, and that's the reason to use them:

```python
seen = set()
for item in ["rice", "rice", "beans"]:
    if item not in seen:            # O(1) — vs O(n) for a list
        seen.add(item)
print(sorted(seen))

a, b = {"rice", "beans"}, {"beans", "yam"}
print(sorted(a & b))                # intersection
print(sorted(a | b))                # union
print(sorted(a - b))                # difference
print(list(dict.fromkeys(["rice", "beans", "rice"])))  # dedupe, PRESERVING order
```

That last line matters: `set()` deduplicates but discards order. `dict.fromkeys` keeps it, because dicts are ordered.

**Done when** you can name the one promise a set makes that a list cannot, and the way to dedupe without giving up order.

## Step 6: Comprehensions, and when to write the loop instead
<!-- bite: 4813f4aa-7e2b-4576-93fb-b35bac735a92 -->

The most recognisable Python idiom, and it isn't only brevity — it's usually faster than the equivalent loop, because the append happens in C rather than through an attribute lookup per iteration:

```python
numbers = [1, 2, 3, 4]
print([x ** 2 for x in numbers])
print([x for x in numbers if x % 2 == 0])
users = [(1, "NG"), (2, "GH"), (3, "NG")]
print({u_id: u_id for u_id, _country in users})
print({country for _u_id, country in users})
print(sum(x ** 2 for x in numbers))     # lazy generator — computes on demand
```

## Step 6: Comprehensions: when they stop earning their keep
<!-- bite: 14e5a42a-dcd3-45cb-8e76-a511729d78d8 -->

**Where they stop being a good idea:** more than one `for` plus a condition, or a body that no longer fits on a line. A comprehension you have to decode is worse than the loop it replaced. ## Step 6: Comprehensions: when the loop wins
<!-- bite: 70bf4b41-0ab7-4334-a5a0-eeb836e0881b -->

Fragment — `transform`, `check` and `other` stand for your own callables; this is not a standalone program:

```python
[transform(y) for x in matrix for y in x if check(y) and other(y)]   # ✗ write the loop instead
```

**Done when** you can rewrite that fragment as a loop with the same meaning, and say which line of it forced the rewrite.

## Step 7: collections — Counter, defaultdict and deque
<!-- bite: 2c464ff1-49d4-41b0-8f7e-ae79d34936f1 -->

```python
from collections import Counter, defaultdict, deque

words = "rice beans rice yam beans rice".split()
print(Counter(words).most_common(3))     # frequency counting, done

d = defaultdict(list)                    # missing keys auto-create
for idx, word in enumerate(words):
    d[word].append(idx)
print(dict(d))
```

## Step 7: collections: deque at both ends
<!-- bite: 8d54a69c-9c7b-478c-aea0-93fc17dcabb4 -->

`deque` is the both-ends container the list cost table asked for:

```python
from collections import deque

q = deque()                              # O(1) at BOTH ends
q.appendleft("beans")
q.popleft()
q = deque(maxlen=100)                    # a bounded ring buffer, free
print(list(q))
```

`Counter(words).most_common(3)` replaces the `get(k, 0) + 1` pattern entirely. **`Counter` and `defaultdict` between them remove most of the fiddly dictionary code people write by hand**, and `deque` is the fix for every $O(n)$ `list.pop(0)`. Also worth knowing: `heapq` (priority queue on a plain list), `bisect` (binary search into a sorted list), `itertools` → [[languages/06-python/06-iterators-generators-and-comprehensions|note 06]].

**Done when** you can replace a hand-written count loop, a `setdefault` grouping loop, and a `pop(0)` queue with the three names above.

## Worked example 1: building a string without copying it to death
<!-- bite: 5dc7cffb-d969-4375-8d36-6e1e7dc575e0 -->

**The performance trap:** building a string by repeated `+=` in a loop is $O(n^2)$, because each step copies everything so far. Save as `string_cost.py` and run it — the counts are modelled char-by-char (the loop counts what `+=` must copy), the products are real:

```python
pieces = ["ab", "cd", "ef", "gh"]

copied = 0          # modelled characters copied by repeated +=
built = ""
for piece in pieces:
    copied += len(built) + len(piece)
    built += piece

joined = "".join(pieces)        # ✓ one allocation
assert built == joined
print("+= result:", built, "| modelled chars copied:", copied)
print("join result:", joined, "| chars copied once:", len(joined))
```

## Worked example 1: building a string without copying it to death: the trace
<!-- bite: 58332c7c-8db0-463d-846a-26ff67b99b30 -->

Trace the modelled count, one addition per line, with everything else copied unchanged:

1. `copied` starts at $0$ — nothing built yet.
2. Add `"ab"`: copies $2$ characters. $0 + 2 = 2$.
3. Add `"cd"`: copies $4$ characters. $2 + 4 = 6$.
4. Add `"ef"`: copies $6$ characters. $6 + 6 = 12$.
5. Add `"gh"`: copies $8$ characters. $12 + 8 = 20$.

The `join` version copies each character once: $20$ characters copied against $8$, for the same four pieces — and the gap widens quadratically as pieces grow. Use `"".join(pieces)`.

## Worked example 2: counting a list scan against a set probe
<!-- bite: f4b07bc4-5a75-4b13-af89-257a77d24eb9 -->

Save as `scan_cost.py` and run it. The list counts are observed: the loop counts every comparison the `in` operator would make. The set count is the modelled single hash probe from the picture, labelled as modelled wherever it appears:

```python
items = [10, 20, 30, 40]
lookup = set(items)


def scan(target):
    comparisons = 0
    for value in items:
        comparisons += 1
        if value == target:
            return comparisons
    return comparisons


print("find 10:", scan(10), "comparisons")
print("find 40:", scan(40), "comparisons")
print("find 99:", scan(99), "comparisons")
print("40 in set:", 40 in lookup, "| modelled probes: 1")
print("99 in set:", 99 in lookup, "| modelled probes: 1")
```

## Worked example 2: counting a list scan against a set probe: the trace
<!-- bite: 2c430629-3fb5-4f0e-b101-1444fc168ab6 -->

Trace the finds one comparison per line: finding $10$ stops after the $1$st comparison; finding $40$ walks $10$, $20$, $30$, then $40$ — $4$ comparisons; missing $99$ scans all $4$ and fails. The set answers the same two questions with a modelled $1$ probe each, which is why `x in lst` inside a loop over another list — $O(n \times m)$ — becomes a set lookup instead.

## Seeing the counted scan
<!-- bite: d2ee8158-2492-4f52-9539-126ede31edae -->

The two prices side by side: per-element comparisons on the list against a single modelled probe in the set, and the modelled front-pop shift against the deque's one step.

![Membership costs counted on a list of 10 20 30 40 where finding 40 compares 4 elements and finding 10 compares 1, a set membership modelled as 1 hash probe at either outcome, popping from the front of a 6-element list shifting a modelled 5 elements while a deque pops in 1 step at either end](images/py-collection-costs.svg)

## Worked example 3: grouping with defaultdict and counting with Counter
<!-- bite: b0c3bd60-d541-4416-816f-cae93da55781 -->

Save as `grouping.py` and run it: dishes grouped by city with no `KeyError` guard, and the three most-counted words with no hand loop:

```python
from collections import Counter, defaultdict

orders = [
    ("Lagos", "jollof"),
    ("Abuja", "suya"),
    ("Lagos", "chin-chin"),
    ("Lagos", "jollof"),
    ("Abuja", "suya"),
]

by_city = defaultdict(list)
for city, dish in orders:
    by_city[city].append(dish)
print(dict(by_city))

dishes = [dish for _city, dish in orders]
print(Counter(dishes).most_common(2))
```

## Worked example 3: grouping with defaultdict and counting with Counter: the trace
<!-- bite: ce0d4e3c-52f4-4c2a-9903-f4bd42eeb6a6 -->

Trace it: the first Lagos order creates `by_city["Lagos"]` as an empty list on the spot — that auto-creation is the whole `defaultdict` trick — then every order appends. `Counter` counts jollof $2$ times, suya $2$ times and chin-chin $1$ time; the counts here are distinct enough that `most_common(2)` is unambiguous on any run.

## Worked example 4: dedupe that keeps order
<!-- bite: 71e72994-5d9b-4500-8a6a-a5c2c3a865df -->

Save as `dedupe_order.py` and run it:

```python
menu = ["rice", "beans", "rice", "yam", "beans", "rice"]

unique_set = set(menu)
order_kept = list(dict.fromkeys(menu))

print("set, sorted for display:", sorted(unique_set))
print("order kept:", order_kept)
assert order_kept == ["rice", "beans", "yam"]
assert len(unique_set) == len(order_kept) == 3
```

Both routes keep $3$ unique items; only `dict.fromkeys` keeps them in first-seen order — rice, beans, yam — because dictionaries preserve insertion order. The set's own iteration order is unspecified (and for strings varies between runs), so the program sorts it purely for display and claims nothing about it.

## The Python in this lesson
<!-- bite: fd6a760a-fa3a-489c-9f03-492837a7af91 -->

1. **`"".join(pieces)`**: Builds a string in one allocation, copying each piece once. The fix for the $O(n^2)$ `+=` loop of worked example 1.
2. **Slicing**: `lst[2:5]`, `lst[::2]`, `lst[::-1]`, `lst[:]` — every slice is a copy, and `[:]` is the shallow-copy idiom from [[languages/06-python/02-the-data-model|lesson 02]].
3. **`dict.fromkeys(items)`**: Duplicate keys collapse while first-seen order stands, so `list(...)` of it is order-keeping dedupe.
4. **`Counter.most_common(k)`**: The $k$ most frequent items, counted without a hand-written `get(k, 0) + 1` loop.
5. **`defaultdict(list)`**: Missing keys are created by calling the factory, so grouping needs no `setdefault` and no `KeyError` guard.
6. **`deque`**: $O(1)$ at both ends, queue and sliding window in one type, with `maxlen` as a free ring buffer.

## Common pitfalls and traps
<!-- bite: ed8253b3-89aa-465c-a668-e2cf1a4fb474 -->

1. **Building strings with `+=` in a loop.** Each step recopies everything so far: $O(n^2)$. `"".join(pieces)` allocates once.
2. **`insert(0, x)` or `pop(0)` in a loop.** Everything shifts every time — $O(n)$ per operation on a list. `deque` does both ends in $O(1)$.
3. **`x in lst` inside a loop over another list.** A scan inside a scan is $O(n \times m)$. A `set` of one side turns the inner test into one probe.
4. **Assuming set order means anything.** Sets dedupe and discard order; for first-seen order use `list(dict.fromkeys(items))`.
5. **Unhashable keys.** A list cannot be a dictionary key or set member. Use a tuple for a hashable sequence — and remember a tuple holding a list is unhashable again.
6. **Iterating `for key in d: d[key]`.** Slower and noisier than `for key, value in d.items():`, and it looks the key up twice.

## Check your understanding
<!-- bite: fb93dec1-52bb-4b23-b196-3e959f929479 -->

Try each one before you open the answer.

1. <!-- q: mcq id="11676c4d" -->
   Which container answers `x in container` in $O(1)$, at the price of giving up order?

   - [ ] `list`
   - [x] `set`
   - [ ] `str`

   <details><summary>Answer</summary>

   `set`. Membership is one modelled hash probe; the price is that iteration order is unspecified. A list answers in $O(n)$ by scanning.

   </details>

2. <!-- q: exact id="c1e2afa2" answer="yth" -->
   What does the slice `"python"[1:4]` produce?

   <details><summary>Answer</summary>

   `yth` — start $1$ included, stop $4$ excluded: positions $1$, $2$, $3$ of `p-y-t-h-o-n`.

   </details>

3. <!-- q: gap id="b5425298" answers="hashable" -->
   A dictionary key must be ___: its hash cannot change while it sits in the dictionary.

   <details><summary>Answer</summary>

   Hashable. Immutables qualify in practice (tuples, strings, numbers); lists do not, which is why a tuple can key a dict where a list cannot.

   </details>

4. <!-- q: mcq id="898560ce" -->
   A loop builds a long string with `result += piece` each pass and grows slower and slower. What fixes it?

   - [x] Collect the pieces and call `"".join(pieces)` once
   - [ ] Switch the pieces to a `set` first
   - [ ] Bill it as $O(1)$ and move on

   <details><summary>Answer</summary>

   `"".join(pieces)`. Each `+=` recopies everything built so far ($O(n^2)$ in total); `join` allocates once and copies each piece exactly once.

   </details>

5. <!-- q: open id="b500a814" -->
   You must dedupe a menu list but keep first-seen order. Name the one-liner, and say why the set version cannot promise order.

   <details><summary>Answer</summary>

   `list(dict.fromkeys(items))`. Dictionaries preserve insertion order, so collapsed duplicates keep their first positions. A set's iteration order is unspecified — for strings it even varies between runs.

   </details>

6. <!-- q: exact id="b8a70c74" answer="pop(0)" accept="pop from the front|insert(0, x)" -->
   On a plain list, which front operation costs $O(n)$ because everything shifts — type `pop(0)` or `pop()`?

   <details><summary>Answer</summary>

   `pop(0)`: removing at the front moves every remaining element. `pop()` from the end is $O(1)$ amortised, and `deque.popleft()` is the front operation done in $O(1)$.

   </details>

## Check your understanding: worked problems
<!-- bite: 26b6b087-c453-44a6-be54-909bbfed4942 -->

1. <!-- q: exact id="b975beea" answer="3" -->
   A list scan compares element by element from position $0$. In `[7, 8, 9, 10]`, how many comparisons does finding `9` cost?

   <details><summary>Answer</summary>

   $3$: compare $7$ (no), $8$ (no), $9$ (yes) — one line per comparison, copying everything else unchanged.

   </details>

2. <!-- q: exact id="18b874fb" answer="jollof" -->
   `Counter(["suya", "jollof", "suya", "jollof", "jollof"]).most_common(1)` — which word stands first?

   <details><summary>Answer</summary>

   `jollof`, counted $3$ times against suya's $2$: $1$ more jollof than suya. The counts are distinct, so the top is unambiguous.

   </details>

3. <!-- q: exact id="879934c5" answer="6" -->
   Building `"abc"` by `+=` from `["a", "b", "c"]` copies $1$, then $2$, then $3$ characters. What is the modelled total copied?

   <details><summary>Answer</summary>

   $6 = 1 + 2 + 3$: one addition per line — $1 + 2 = 3$, then $3 + 3 = 6$. `join` would copy $3$.

   </details>

4. <!-- q: open id="9d7f2f90" -->
   A nested comprehension reads `[transform(y) for x in matrix for y in x if check(y) and other(y)]` and nobody can say what it keeps. Rewrite it as the loop it should be, in words or code, and name the rule it broke.

   <details><summary>Answer</summary>

   Model answer: outer `for x in matrix`, inner `for y in x`, skip unless `check(y) and other(y)`, else append `transform(y)` — written as four lines with the append last. It broke the rule that more than one `for` plus a condition, or a body that will not fit on a line, means write the loop instead.

   </details>

## Practice — independent task
<!-- bite: ca223858-a0f0-42be-82fa-a437f447476f -->

In `python-course/`, write `collections_lab.py` with two functions and your own checks:

1. `dedupe_preserve_order(items)` — returns the unique items in first-seen order without sorting anything. Your checks must include `["b", "a", "b", "c", "a"]` giving `["b", "a", "c"]`, an empty input giving `[]`, and an all-duplicates input giving one item.
2. `group_by_first_word(records)` — using `defaultdict`, groups string records by their first word, preserving input order inside each group. Your checks must include two records sharing a first word landing in one list of length $2$.

**Done when** both functions pass your checks, `dedupe_preserve_order` uses the ordered-dict route rather than a set-plus-index search, and you can say in one line each why a list membership scan, a `pop(0)` queue, and a hand-written `get(k, 0) + 1` count loop are the wrong tools for the jobs they were doing.

## Your project so far
<!-- bite: 5b1b5738-75e8-4904-9bce-6d0ab0993871 -->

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
├── string_cost.py         ← worked example 1: modelled copy count, += against join
├── scan_cost.py           ← worked example 2: counted list scan against a set probe
├── grouping.py            ← worked example 3: defaultdict grouping, Counter top two
└── dedupe_order.py        ← worked example 4: dedupe that keeps first-seen order
```

## Tradeoffs, limits and extensions
<!-- bite: 1b8fba64-cfb8-4974-869e-3fc36e46a998 -->

Every container here trades something away: lists pay $O(n)$ scans and front shifts for order and cheap ends; sets pay order away for $O(1)$ membership; dictionaries pay memory for lookup and in return back objects, modules, classes and keyword arguments, which is why they are the most important type in the language. Tuples pay mutability for hashability and record honesty. The `collections` types exist precisely where those trades pinch — counting, grouping, both-ends queues — and `heapq`, `bisect` and `itertools` extend the same idea for priority queues, sorted search and lazy pipelines.

## Before moving on
<!-- bite: db69a9af-bcf8-4098-bfa9-bdf2671b5fdf -->

Strings rebuild, lists shift, sets probe, dicts remember insertion order, and the three `collections` stand ready where hand loops used to be — each chosen by what its operations cost. Functions are next, and they inherit all of it: parameters are names bound to these very objects, with scope deciding which object a name finds.

**Next:** [[languages/06-python/04-functions-and-scope|04 — Functions and Scope]]. Argument packing, pass-by-assignment, LEGB, closures and the late-binding trap.

## Related
<!-- bite: f4d54846-ba30-47a4-9917-76063114a189 -->
- [[languages/06-python/06-iterators-generators-and-comprehensions|iterators and generators]] — lazy versions of all of this
- [[languages/06-python/05-classes-and-the-object-model|classes]] — when a dict should have been a type
- [[dsa/index|DSA]] — why these costs are what they are
- [[programming-fundamentals/07-collections|collections]] — the language-agnostic version

## About this lesson
<!-- bite: 4993a7a6-04be-4eff-b781-a32f928cdb87 -->

- **Run-verified:** every complete program printed here was run with this machine's `python3` using only the standard library — the step snippets and worked examples 1–4. Two counts are labelled modelled wherever they appear, in the text and in `scripts/diagrams/python_course.py`: the single set hash probe and the elements shifted by a front pop, neither of which Python code can observe directly. The list-scan comparisons, string copy counts, grouping and dedupe orders are observed from the running programs.
- **Level:** Beginner. `str`, `list`, `dict`, `set`, `tuple` — their costs, their idioms, and the `collections` types that are usually the better answer.

*Source: [reference] — from the Python standard library documentation.*
