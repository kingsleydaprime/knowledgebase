---
id: e423d630-179b-4905-bc56-bad4dae22cc8
---

# Module: Memoisation and Tabulation (Writing the DP)

**Memoisation and tabulation are the two ways to write a dynamic programming solution as code.**

## Before you start
<!-- bite: 15fcc338-bb1f-45e0-85fe-9c57b0de7c37 -->

- You can test a problem for overlapping subproblems and optimal substructure — [[01-what-makes-a-problem-dp|what makes a problem DP]].
- You can write a recursive function and know that Python's recursion limit is about 1,000 frames — [[01-recursion-fundamentals|recursion fundamentals]].
- You can read a complexity as *states × transition cost* — [[01-growth-and-asymptotic-notation|growth and asymptotic notation]].

**After this lesson you will be able to:**

1. Name the **state**, **transition** and **base case** for a problem, and write either implementation from them.
2. Choose between **memoisation** and **tabulation** from the problem's properties rather than by habit.
3. Determine the correct **fill order** from the transition, and demonstrate what a wrong order produces.
4. Reduce a DP's memory by a whole dimension when the transition allows it.

**Study route:** read 1–4, answer the prediction in section 5, then run the lab. Section 6's memory discussion is the part that is usually missing from tutorials.

---

## What memoisation and tabulation are
<!-- bite: b3c6b7ae-6fea-4814-a3fd-130272b538ff -->

This lesson turns a DP idea into working code, and then makes it smaller.

There are two ways to fill the table — top-down with a cache, bottom-up with loops — and a third step most people skip, which is throwing most of the table away afterwards.

## 1. The three things you must name
<!-- bite: b2f669ec-137f-4782-8c15-8e915744353e -->

Every dynamic program, without exception, is these three declarations plus a loop:

1. **STATE** — what one cell of the table *means*. Written as a sentence, not a variable name.
2. **TRANSITION** — how a cell is computed from cells with smaller indices. This is the recurrence.
3. **BASE CASE** — the cells you fill in directly, because there is nothing smaller to build them from.

## 1. The three things, named for climbing stairs
<!-- bite: cccead83-e70e-4711-aa8e-c8a24646754c -->

Here are the three things named for one small problem.

Take climbing stairs — you can climb 1 or 2 steps at a time; how many distinct ways to reach step $n$?

- **STATE:** `ways[i]` = the number of distinct ways to reach step $i$.
- **TRANSITION:** `ways[i] = ways[i-1] + ways[i-2]` — you arrived at step $i$ either from $i-1$ with a 1-step, or from $i-2$ with a 2-step, and those are disjoint.
- **BASE:** `ways[0] = 1` (one way to stand still), `ways[1] = 1`.

**Write those three lines down before writing any code.** They are the design; everything after is transcription.

**The state is the hard one, and the hardest part of the state is making it a complete sentence.** "`dp[i]` is about index `i`" is not a state. "`dp[i]` is the number of ways to reach step `i`" is. If you cannot finish the sentence, you do not yet have a DP.

---

## Terms used here
<!-- bite: 5532e619-d34b-4a34-984f-788ddef4dca2 -->

1. **State**: This is one subproblem, identified by its parameters. The **state space** is the set of all of them, and its size is the first factor in the complexity.
2. **Transition**: This is also called the **recurrence** or the **recurrence relation**. This is the rule computing one state's answer from other states' answers. Its cost is the second factor in the complexity.
3. **Base case**: This is a state whose answer is known outright and needs no transition.

## Terms: two ways to fill a table, and what comes after
<!-- bite: 24949d62-ac5d-4f2e-8e64-a6bb5c068f08 -->

These terms describe how a table is filled and what you can do with it afterwards.

4. **Memoisation**: This is also called **top-down DP**. This is writing the recursion naturally and adding a cache, so a state is computed the first time it is requested and looked up thereafter.
5. **Tabulation**: This is also called **bottom-up DP**. This is filling the table with explicit loops in an order you choose, with no recursion.
6. **Fill order**: This is the sequence in which tabulation computes cells. **It is dictated by the transition**: every cell a transition reads must already hold its final value.
7. **Rolling array**: This is also called **space optimisation**. This is keeping only the last row (or the last few cells) of a table, when the transition never reaches further back than that.
8. **Reconstruction**: This is recovering the actual solution — the path, the subset, the string — rather than just its value, usually by walking the table backwards from the answer cell.

---

## 2. Filling the table, one cell at a time
<!-- bite: acae747c-61dd-4bcf-93d2-aa918a2fd084 -->

The lab traces climbing stairs for $n = 8$:

```text
     after |  0  1  2  3  4  5  6  7  8
      base |  1  1  0  0  0  0  0  0  0
       i=2 |  1  1  2  0  0  0  0  0  0
       i=3 |  1  1  2  3  0  0  0  0  0
       i=4 |  1  1  2  3  5  0  0  0  0
       i=5 |  1  1  2  3  5  8  0  0  0
       i=6 |  1  1  2  3  5  8 13  0  0
       i=7 |  1  1  2  3  5  8 13 21  0
       i=8 |  1  1  2  3  5  8 13 21 34
```

**Every new cell reads only cells already filled.** That single requirement is what fixes the fill order, and it is the whole of what "bottom-up" means.

(The values are Fibonacci numbers. That is not a coincidence — the recurrence is identical. Climbing stairs *is* Fibonacci with different base cases, which is worth noticing because it means the same table shape solves problems that sound unrelated.)

## Seeing what each cell reads
<!-- bite: 90e0866d-5118-427d-b6cb-38c40ec99956 -->

Here is the moment cell 6 is filled. It reads exactly two cells, 5 and 4, and both are already final (green). That is why the loop must run left to right.

![The climbing-stairs table ways(0..8) = 1, 1, 2, 3, 5, 8, 13, 21, 34, filled left to right; at the moment cell 6 is filled, it reads cells 5 and 4: 8 + 5 = 13; cells 7 and 8 are not filled yet.](../../images/alg-stairs-table.svg)

---

## 3. Four implementations, same recurrence
<!-- bite: 0edc8f98-3730-4b69-bc08-c39f881ce204 -->

The lab runs naive recursion, memoisation, tabulation and a space-optimised loop, counting operations:

```text
        n |     naive |  memoised | tabulated | rolling | answer agrees
       10 |       177 |        19 |         9 |       9 | True
       20 |    21,891 |        39 |        19 |      19 | True
       25 |   242,785 |        49 |        24 |      24 | True
       30 | 2,692,537 |        59 |        29 |      29 | True
```

**Naive is exponential; the other three are linear.** Memoisation's count is about $2n$ because each state is entered once as a miss and once as a hit; tabulation's is $n$ because there are no lookups at all.

## 3. Memoisation: top-down
<!-- bite: 52d5a771-aca7-4f7e-9fda-3f5b67d4956a -->

Memoisation keeps the recursion and adds a cache.

```python
def climb(n, memo=None):
    if memo is None:
        memo = {}
    if n <= 1:
        return 1
    if n in memo:
        return memo[n]
    memo[n] = climb(n - 1, memo) + climb(n - 2, memo)
    return memo[n]
```

**The recursion is unchanged from the naive version.** Three lines were added. This is why memoisation is the right first move: you write the recurrence exactly as you reasoned about it, then cache.

> **Use `memo=None` and create the dict inside.** `def climb(n, memo={})` shares one dictionary across every call for the lifetime of the process, including calls from unrelated code — a classic Python trap.

## 3. Tabulation: bottom-up
<!-- bite: c5315a1c-1cca-4148-bca2-bf27d086c55c -->

Tabulation fills the same table with a loop instead.

```python
def climb(n):
    ways = [0] * (n + 1)
    ways[0] = 1
    if n >= 1:
        ways[1] = 1
    for i in range(2, n + 1):
        ways[i] = ways[i - 1] + ways[i - 2]
    return ways[n]
```

Same recurrence, written as a loop, with the order made explicit by you rather than by the call stack.

---

## 4. Which one to use
<!-- bite: c9ba58bc-1298-4707-b7bc-d5131e3c4468 -->

| | Memoisation (top-down) | Tabulation (bottom-up) |
| :--- | :--- | :--- |
| Write it as | the recurrence, directly | a loop |
| Computes | only states actually **needed** | **every** state |
| Fill order | handled by the call stack | **you** choose it |
| Depth limit | yes — about 1,000 frames in CPython | none |
| Space optimisation | awkward | easy |
| Debugging | print on cache miss | print the table |

## 4. Which one to use: the depth limit and the rule
<!-- bite: 7216f047-0c6d-4989-bf3c-8761e2565639 -->

The lab shows the depth limit, and this part ends with a rule for choosing.

The lab makes the depth limit concrete:

```text
   memoised(50,000)     : RecursionError -- the recursion depth, not the cache
   tabulated(50,000)    : fine -- it is a loop. Answer has ~10,450 digits
```

**The rule:** if the state space is **sparse** — you only need a small fraction of reachable states — memoise, because tabulation would compute all of them. If it is **dense**, or the recursion would be deeper than ~1,000, tabulate.

**A practical order of work:** write the memoised version first, because it is the recurrence you already reasoned about and it is hard to get the order wrong. Convert to tabulation only if you need the depth or the space optimisation.

---

## 5. Fill order is not a detail
<!-- bite: 048a0f07-7764-46f8-a21f-5ce9a244d067 -->

> **Predict before reading on.** Tabulating climbing stairs, suppose you fill the array from right to left instead of left to right — `for i in range(n, 1, -1)`. Every cell still uses the same transition. **Does it produce the right answer, a wrong answer, or an error?**

**A wrong answer, silently.** The lab:

```text
   n=  5: correct order =    8   reversed order =    0   WRONG
   n=  8: correct order =   34   reversed order =    0   WRONG
   n= 12: correct order =  233   reversed order =    0   WRONG
```

Filling right-to-left computes `ways[n]` first, which reads `ways[n-1]` and `ways[n-2]` — both still zero, because they have not been computed. The zeros propagate and the answer is 0. **No exception, no warning.**

## 5. Fill order: the rule
<!-- bite: b7c76b5f-111a-409b-b306-ffeaa18d2932 -->

One rule gives the right fill order for every DP.

**The rule, and it generates the order for every DP you will ever write:** *the transition dictates the order — every cell a transition reads must already be final.* Read your recurrence, note which indices it reads, and choose the loop direction that guarantees those come first.

This is the one thing tabulation asks of you that memoisation handles automatically: **the call stack cannot get the order wrong**, because it computes a dependency at the moment it is needed.

---

## 6. Cutting the memory
<!-- bite: bb8cc91e-fb99-482e-9c39-977a0ddf3d53 -->

Most DP tutorials stop at a working table. **The step after is noticing how little of it you still need.**

Climbing stairs reads only `ways[i-1]` and `ways[i-2]` — never anything further back. So the whole array is unnecessary; two variables suffice:

```python
def climb(n):
    if n == 0:
        return 1
    prev2, prev1 = 1, 1
    for _ in range(2, n + 1):
        prev2, prev1 = prev1, prev1 + prev2
    return prev1
```

$O(n)$ space becomes $O(1)$.

## 6. Cutting the memory: the same move in two dimensions
<!-- bite: 3820dd6d-96d3-4887-93ec-0824209bd2a2 -->

The same trick works on a grid.

**The same move in two dimensions.** Unique grid paths has `table[i][j] = table[i-1][j] + table[i][j-1]` — it reads the row above and the cell to the left, never anything higher. So one row suffices:

```python
def grid(r, c):
    row = [1] * c
    for _ in range(1, r):
        for j in range(1, c):
            row[j] += row[j - 1]        # row[j] is still the row ABOVE; row[j-1] is the NEW row
    return row[c - 1]
```

## 6. Cutting the memory: what the lab confirms
<!-- bite: d74c77e4-4411-4aba-b30f-0d21d3bc4356 -->

The lab checks that all three versions agree, and this part ends with the general rule.

The lab confirms all three give identical answers:

```text
        grid | memoised | tabulated | rolling row | answer
      3x3    |        9 |         4 |           4 | 6
     18x18   |      579 |       289 |         289 | 2,333,606,220
```

$O(r \times c)$ space becomes $O(c)$.

**The general rule: if the transition reaches back at most $k$ rows, you need $k+1$ rows, not all of them.** And the price is real — **you lose the ability to reconstruct the solution**, because reconstruction walks the full table backwards. Optimise the space only when you need the value and not the path.

## Seeing the grid table
<!-- bite: c7acb10e-250c-4c24-b1f5-6ad3aaabbb95 -->

This is the full unique-paths table for a 4 × 5 grid. The top row and left column are all 1: there is only one way to reach them. Every other cell reads the cell above (blue) and the cell to the left (green). Because it never reaches higher than one row up, a single rolling row is enough.

![The unique-paths table for a 4 by 5 grid: the top row and left column are all 1; every other cell is the cell above plus the cell to the left, for example row 2, column 3 is 4 + 6 = 10; the bottom-right corner is 35.](../../images/alg-grid-paths-table.svg)

---

## 7. Worked example — complete runnable lab
<!-- bite: 8627e968-6491-4b2b-935b-e1af4c3fe108 -->

Save as `dp_memo_tab.py`. Standard library only.

```python
"""The same recurrence four ways: naive, memoised, tabulated, space-optimised.

Run:  python3 dp_memo_tab.py
"""

import sys
import time

sys.setrecursionlimit(10000)


# ------------------------------------------------ the problem: climbing stairs
# You can climb 1 or 2 steps at a time. How many distinct ways to reach step n?
#   STATE      ways[i] = number of ways to reach step i
#   TRANSITION ways[i] = ways[i-1] + ways[i-2]
#   BASE       ways[0] = 1 (one way to stand still), ways[1] = 1

def naive(n, counter):
    counter[0] += 1
    if n <= 1:
        return 1
    return naive(n - 1, counter) + naive(n - 2, counter)


def memoised(n, counter, memo=None):
    if memo is None:
        memo = {}
    counter[0] += 1
    if n <= 1:
        return 1
    if n in memo:
        return memo[n]
    memo[n] = memoised(n - 1, counter, memo) + memoised(n - 2, counter, memo)
    return memo[n]


def tabulated(n, counter):
    ways = [0] * (n + 1)
    ways[0] = 1
    if n >= 1:
        ways[1] = 1
    for i in range(2, n + 1):
        counter[0] += 1
        ways[i] = ways[i - 1] + ways[i - 2]
    return ways[n]


def space_optimised(n, counter):
    prev2, prev1 = 1, 1
    if n == 0:
        return 1
    for _ in range(2, n + 1):
        counter[0] += 1
        prev2, prev1 = prev1, prev1 + prev2
    return prev1


# --------------------------------------------------- table trace, for teaching
def trace_table(n):
    ways = [0] * (n + 1)
    ways[0], ways[1] = 1, 1
    rows = [("base", list(ways))]
    for i in range(2, n + 1):
        ways[i] = ways[i - 1] + ways[i - 2]
        rows.append((f"i={i}", list(ways)))
    return rows


# ----------------------------------------- a case where fill ORDER goes wrong
def tabulate_wrong_order(n):
    """Fill right-to-left: reads cells that have not been computed yet."""
    ways = [0] * (n + 1)
    ways[0], ways[1] = 1, 1
    for i in range(n, 1, -1):          # WRONG direction
        ways[i] = ways[i - 1] + ways[i - 2]
    return ways[n]


# ----------------------------------------------------- 2-D: unique grid paths
def grid_memo(r, c, counter):
    memo = {}

    def go(i, j):
        counter[0] += 1
        if i == 0 or j == 0:
            return 1
        if (i, j) in memo:
            return memo[(i, j)]
        memo[(i, j)] = go(i - 1, j) + go(i, j - 1)
        return memo[(i, j)]

    return go(r - 1, c - 1)


def grid_tab(r, c, counter):
    table = [[1] * c for _ in range(r)]
    for i in range(1, r):
        for j in range(1, c):
            counter[0] += 1
            table[i][j] = table[i - 1][j] + table[i][j - 1]
    return table[r - 1][c - 1]


def grid_rolling(r, c, counter):
    row = [1] * c
    for _ in range(1, r):
        for j in range(1, c):
            counter[0] += 1
            row[j] += row[j - 1]
    return row[c - 1]


def main():
    print("=== 1. The three parts of any DP, named ===")
    print("   STATE       what one cell of the table MEANS")
    print("               ways[i] = number of ways to reach step i")
    print("   TRANSITION  how a cell is built from earlier cells")
    print("               ways[i] = ways[i-1] + ways[i-2]")
    print("   BASE CASE   the cells you fill in by hand")
    print("               ways[0] = 1, ways[1] = 1")
    print("   Get these three right and the code is mechanical. Get the STATE")
    print("   wrong and no amount of debugging will save the transition.")

    print("\n=== 2. Filling the table, one cell at a time (n = 8) ===")
    print("        step |  0  1  2  3  4  5  6  7  8")
    for label, row in trace_table(8):
        cells = "".join(f"{v:>3}" for v in row)
        print(f"   {label:>9} | {cells}")
    print("   -> each new cell reads only cells already filled. That requirement")
    print("      is what fixes the fill ORDER.")

    print("\n=== 3. Four implementations, same answer, different cost ===")
    print("        n |     naive |  memoised | tabulated | rolling | answer agrees")
    for n in (10, 20, 25, 30):
        cn, cm, ct, cs = [0], [0], [0], [0]
        a = naive(n, cn)
        b = memoised(n, cm)
        c = tabulated(n, ct)
        d = space_optimised(n, cs)
        print(f"   {n:>6} | {cn[0]:>9,} | {cm[0]:>9,} | {ct[0]:>9,} | {cs[0]:>7,} "
              f"| {a == b == c == d}")
    print("   (columns are operation counts, not answers)")
    print("   -> naive is exponential; the other three are all linear.")

    print("\n=== 4. What each one costs in MEMORY ===")
    n = 1000
    ct, cs = [0], [0]
    tabulated(n, ct)
    space_optimised(n, cs)
    print(f"   tabulated(n={n})      : array of {n+1} ints      -> O(n) space")
    print(f"   space_optimised(n={n}): 2 ints                -> O(1) space")
    print("   memoised             : dict + O(n) call stack -> O(n) space, and the")
    print("                          stack is the part that breaks first")
    try:
        memoised(50_000, [0])
        print("   memoised(50,000)     : succeeded")
    except RecursionError:
        print("   memoised(50,000)     : RecursionError -- the recursion depth, not the cache")
    big = tabulated(50_000, [0])
    digits = int(big.bit_length() * 0.30103) + 1
    print(f"   tabulated(50,000)    : fine -- it is a loop. Answer has ~{digits:,} digits")

    print("\n=== 5. Top-down or bottom-up? ===")
    print("   MEMOISATION (top-down)                TABULATION (bottom-up)")
    print("   - write the recurrence directly       - write a loop")
    print("   - only computes states it NEEDS       - computes every state")
    print("   - order handled by the call stack     - YOU choose the fill order")
    print("   - limited by recursion depth          - no depth limit")
    print("   - easy to add to existing recursion   - easy to optimise space")
    print("   -> sparse state space: memoise. Dense, or deep: tabulate.")

    print("\n=== 6. Fill order is not a detail ===")
    for n in (5, 8, 12):
        right = tabulated(n, [0])
        wrong = tabulate_wrong_order(n)
        print(f"   n={n:>3}: correct order = {right:>4}   reversed order = {wrong:>4}   "
              f"{'MATCH' if right == wrong else 'WRONG'}")
    print("   -> filling right-to-left reads ways[i-1] before it has been computed,")
    print("      so it silently uses a 0 and produces nonsense. The transition")
    print("      dictates the order: every cell it reads must already be final.")

    print("\n=== 7. The same three techniques in 2-D (unique grid paths) ===")
    print("        grid | memoised | tabulated | rolling row | answer")
    for r, c in ((3, 3), (8, 8), (15, 15), (18, 18)):
        cm, ct, cs = [0], [0], [0]
        a = grid_memo(r, c, cm)
        b = grid_tab(r, c, ct)
        d = grid_rolling(r, c, cs)
        assert a == b == d
        print(f"   {r:>4}x{c:<3} | {cm[0]:>8,} | {ct[0]:>9,} | {cs[0]:>11,} | {a:,}")
    print("   -> the rolling row keeps ONE row instead of the whole grid:")
    print("      O(c) space instead of O(r*c), because the transition only ever")
    print("      reads the row above and the cell to the left.")


if __name__ == "__main__":
    main()
```

## 7. Worked example: what it prints
<!-- bite: 78010e75-6dde-4203-8beb-fc5551dcea64 -->

Here is what the lab prints when you run it.

Generated by running the file above:

```text
=== 1. The three parts of any DP, named ===
   STATE       what one cell of the table MEANS
               ways[i] = number of ways to reach step i
   TRANSITION  how a cell is built from earlier cells
               ways[i] = ways[i-1] + ways[i-2]
   BASE CASE   the cells you fill in by hand
               ways[0] = 1, ways[1] = 1
   Get these three right and the code is mechanical. Get the STATE
   wrong and no amount of debugging will save the transition.

=== 2. Filling the table, one cell at a time (n = 8) ===
        step |  0  1  2  3  4  5  6  7  8
        base |   1  1  0  0  0  0  0  0  0
         i=2 |   1  1  2  0  0  0  0  0  0
         i=3 |   1  1  2  3  0  0  0  0  0
         i=4 |   1  1  2  3  5  0  0  0  0
         i=5 |   1  1  2  3  5  8  0  0  0
         i=6 |   1  1  2  3  5  8 13  0  0
         i=7 |   1  1  2  3  5  8 13 21  0
         i=8 |   1  1  2  3  5  8 13 21 34
   -> each new cell reads only cells already filled. That requirement
      is what fixes the fill ORDER.

=== 3. Four implementations, same answer, different cost ===
        n |     naive |  memoised | tabulated | rolling | answer agrees
       10 |       177 |        19 |         9 |       9 | True
       20 |    21,891 |        39 |        19 |      19 | True
       25 |   242,785 |        49 |        24 |      24 | True
       30 | 2,692,537 |        59 |        29 |      29 | True
   (columns are operation counts, not answers)
   -> naive is exponential; the other three are all linear.

=== 4. What each one costs in MEMORY ===
   tabulated(n=1000)      : array of 1001 ints      -> O(n) space
   space_optimised(n=1000): 2 ints                -> O(1) space
   memoised             : dict + O(n) call stack -> O(n) space, and the
                          stack is the part that breaks first
   memoised(50,000)     : RecursionError -- the recursion depth, not the cache
   tabulated(50,000)    : fine -- it is a loop. Answer has ~10,450 digits

=== 5. Top-down or bottom-up? ===
   MEMOISATION (top-down)                TABULATION (bottom-up)
   - write the recurrence directly       - write a loop
   - only computes states it NEEDS       - computes every state
   - order handled by the call stack     - YOU choose the fill order
   - limited by recursion depth          - no depth limit
   - easy to add to existing recursion   - easy to optimise space
   -> sparse state space: memoise. Dense, or deep: tabulate.

=== 6. Fill order is not a detail ===
   n=  5: correct order =    8   reversed order =    0   WRONG
   n=  8: correct order =   34   reversed order =    0   WRONG
   n= 12: correct order =  233   reversed order =    0   WRONG
   -> filling right-to-left reads ways[i-1] before it has been computed,
      so it silently uses a 0 and produces nonsense. The transition
      dictates the order: every cell it reads must already be final.

=== 7. The same three techniques in 2-D (unique grid paths) ===
        grid | memoised | tabulated | rolling row | answer
      3x3   |        9 |         4 |           4 | 6
      8x8   |       99 |        49 |          49 | 3,432
     15x15  |      393 |       196 |         196 | 40,116,600
     18x18  |      579 |       289 |         289 | 2,333,606,220
   -> the rolling row keeps ONE row instead of the whole grid:
      O(c) space instead of O(r*c), because the transition only ever
      reads the row above and the cell to the left.
```

---

## 8. Common pitfalls and traps
<!-- bite: f971b4c2-c7aa-49c3-af33-127b35ba30ad -->

1. **A state you cannot write as a sentence.** If "`dp[i]` is..." has no natural ending, the state is wrong. Most failed DP attempts are this, presenting as a transition that "almost works".
2. **A mutable default argument as the cache.** `def f(n, memo={})` shares one dict across the whole process. Use `memo=None`.
3. **Getting the fill order wrong.** Silent zeros and a wrong answer, as section 5 shows. Derive the order from the transition; do not guess.
4. **Tabulating when the state space is sparse.** If only 200 of $10^6$ states are reachable, tabulation does 5,000× the necessary work. Memoise.

## 8. Common pitfalls: depth, space and the state count
<!-- bite: 78432e9e-5a1f-450f-b18c-8ef5f6a6c9e2 -->

These four pitfalls are about depth, memory and cost.

5. **Memoising when the recursion is deep.** `RecursionError` at around 1,000 frames. Convert to a loop rather than raising the limit.
6. **Optimising space before the DP is correct.** The rolling array is harder to debug and destroys reconstruction. Get the full table right first, then shrink it.
7. **Forgetting you need the solution, not just its value.** Space optimisation and reconstruction are mutually exclusive. Decide which you need before choosing.
8. **Not counting the state space first.** Complexity is *states × transition cost*. If that product is too big, no implementation detail rescues it — you need a different state.

---

## Check your understanding
<!-- bite: 3924129d-6edb-4e5c-aeca-775ebb1e3e8e -->

Try each one before you open the answer.

1. <!-- q: gap id="5dd3c630" answers="state;transition|recurrence;base case|base cases|base" -->
   Fill in the gaps. Every dynamic program names three things: the ___ (what one table cell means), the ___ (how a cell is computed from smaller ones), and the ___ (cells filled in directly).

   <details><summary>Answer</summary>

   State, transition, base case. Write them as sentences before writing code; the state is the hardest one.

   </details>

2. <!-- q: mcq id="1eddccec" -->
   Memoised climbing stairs does about 2n operations, while the tabulated version does about n. Why?

   - [ ] Memoisation computes each state twice
   - [x] Each state is entered once as a cache miss and again as a cache hit; tabulation writes each cell once with no lookups
   - [ ] Tabulation skips half the states
   - [ ] Memoisation is exponential

   <details><summary>Answer</summary>

   Both are O(n); only the constant differs. The lab counts 59 against 29 at n = 30.

   </details>

3. <!-- q: mcq id="b5466497" -->
   When is memoisation clearly better than tabulation?

   - [ ] When every state is needed
   - [x] When only a small part of a huge state space is actually reached
   - [ ] When the recursion is very deep
   - [ ] Never; tabulation is always faster

   <details><summary>Answer</summary>

   Tabulation fills every cell; memoisation computes only what is asked for. A knapsack with capacity 10⁹ but only a few hundred reachable capacities is impossible to tabulate and easy to memoise.

   </details>

4. <!-- q: mcq id="16c320ed" -->
   A tabulated DP with the wrong fill order returned 0 instead of 34, with no error. Why no error?

   - [x] The table was initialised to zeros, so reading an uncomputed cell just gives a valid-looking 0
   - [ ] Python catches the error silently
   - [ ] The recurrence was wrong
   - [ ] The base case was missing

   <details><summary>Answer</summary>

   Reading a cell before it is filled is not an error; it just reads the default. Silent wrong answers are the usual symptom of a bad fill order, so derive the order from which cells the transition reads.

   </details>

5. <!-- q: open id="9c522c59" -->
   You have a working O(n × m) DP and need the actual subsequence, not just its length. Can you keep only one rolling row? Why or why not?

   <details><summary>Answer</summary>

   No. Reconstruction walks the full table backwards from the answer cell, checking which neighbour produced each value, and a rolling row has thrown those rows away. Keep the full table, or use Hirschberg's algorithm to recover it in linear space.

   </details>

## Check your understanding: worked problems
<!-- bite: 2b683d4f-5da7-44fd-b4e0-875bff153d0d -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="0bfef3a3" answer="89" -->
   Climbing stairs: you climb 1 or 2 steps at a time. ways[0] = 1, ways[1] = 1, and ways[i] = ways[i−1] + ways[i−2]. What is ways[10]?

   <details><summary>Answer</summary>

   89. The table runs 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89.

   </details>

2. <!-- q: gap id="8cf84491" answers="4;7;13;24" -->
   Fill in the gaps. Now you may climb 1, 2 or 3 steps at a time: ways[i] = ways[i−1] + ways[i−2] + ways[i−3], with ways[0] = 1, ways[1] = 1, ways[2] = 2. Then ways[3] = ___, ways[4] = ___, ways[5] = ___ and ways[6] = ___.

   <details><summary>Answer</summary>

   4, 7, 13, 24. Each cell adds the three before it: 1 + 1 + 2 = 4, 1 + 2 + 4 = 7, 2 + 4 + 7 = 13, 4 + 7 + 13 = 24.

   </details>

3. <!-- q: exact id="a5356f01" answer="4000" accept="4,000" -->
   Coin change for amount 1,000 with 4 coin types: dp[a] = 1 + min over coins of dp[a − coin]. Estimating cost as number of states × cost of one transition, about how many steps does it take?

   <details><summary>Answer</summary>

   4,000. There are 1,000 amounts (states), and each transition tries 4 coins. Count states, multiply by transition cost: that predicts every DP's running time.

   </details>

4. <!-- q: sketch id="87f649cb" -->
   Draw the full tabulation table for unique grid paths on a grid with 3 rows and 4 columns, where you may only move right or down. Use `table[i][j] = table[i-1][j] + table[i][j-1]`, with the top row and left column all 1. How many paths reach the bottom-right corner?

   <details><summary>Answer</summary>

   ![The unique-paths table for a 3 by 4 grid: the top row and left column are 1; the middle row is 1, 2, 3, 4; the bottom row is 1, 3, 6, 10, so there are 10 paths.](../../images/alg-grid-paths-sketch.svg)

   What to check:
   - Row 0 is 1, 1, 1, 1 and column 0 is 1, 1, 1.
   - Row 1 is 1, 2, 3, 4: each cell is the 1 above it plus the cell to its left.
   - Row 2 is 1, 3, 6, 10, for example 6 = 3 above + 3 to the left.
   - The answer is the bottom-right cell, 10.

   </details>

## 10. Practice — independent task
<!-- bite: 6e602671-4b99-4725-816d-39bfede8258a -->

Build one problem four ways and measure every claim in this lesson.

**The problem: minimum path sum.** Given a grid of non-negative costs, find the cheapest path from top-left to bottom-right, moving only right or down.

**Part 1 — the three declarations.** Write the state as a full sentence, the transition, and the base cases, **before any code**. Predict the complexity from states × transition.

**Part 2 — four implementations.** Naive recursion, memoised, tabulated, and rolling-row. Instrument each with an operation counter. Confirm all four agree on 300 random grids, and that the counts match your prediction.

## 10. Practice: fill order and the depth wall
<!-- bite: 1d9e58d1-8af3-406a-853c-dc98e810ee82 -->

Next, break the fill order and find the depth limit.

**Part 3 — break the fill order.** Tabulate right-to-left and bottom-to-top. Report what each produces and explain it in terms of which cells were read before being written.

**Part 4 — the depth wall.** Find the grid size at which the memoised version raises `RecursionError`. Report it, and confirm the tabulated version handles a grid ten times larger.

## 10. Practice: reconstruction and sparse states
<!-- bite: f5009352-4e5a-4f3d-8c32-8e4a39858c34 -->

The last two parts weigh memory against getting the path back, then test sparse states.

**Part 5 — reconstruction versus space.** Extend the tabulated version to return the actual path. Then attempt it with the rolling row. **Explain precisely what information is missing** and what your options are.

**Part 6 — sparse states.** Modify the problem so movement is right, down, or a "jump" of exactly 7 cells right. On a 1000×1000 grid, measure how many states memoisation actually visits versus the $10^6$ tabulation would fill.

## 10. Practice: edge cases and when you are done
<!-- bite: 6b9a7108-95e1-43f1-ac85-b66d4dc0254d -->

Check these cases and this finish line before you call it done.

**Edge cases:** a 1×1 grid; a single row; a single column; a grid containing zeros; a non-rectangular input, which you should reject.

**Done when:** all four implementations agree on 300 grids; your predicted complexity matches the measured counts; part 3 explains both wrong answers mechanically; part 4 reports both numbers; part 5 states exactly what is lost; and part 6 gives the two state counts with a ratio.

Then apply it: [[111-unique-paths|Unique Paths]], [[099-climbing-stairs|Climbing Stairs]] and [[100-min-cost-climbing-stairs|Min Cost Climbing Stairs]] are the same table with different transitions.

---

## Before moving on
<!-- bite: b3f05d02-c7ce-45c7-9cd7-8c1abd94db8b -->

You can name a state, transition and base case and write either implementation from them; choose between top-down and bottom-up on evidence; derive the fill order from the transition; and cut a dimension of memory when the transition allows it.

**Recap:** every DP is three declarations — **state** (what one cell means, as a sentence), **transition** (how a cell is built from smaller ones), **base case** (what you fill by hand) — plus a loop. **Memoisation** is the recurrence with a cache: natural to write, computes only needed states, limited by recursion depth. **Tabulation** is a loop: no depth limit, easy to space-optimise, but it computes every state and *you* own the fill order. **The transition dictates the order** — every cell it reads must already be final, and getting this wrong yields silent zeros rather than an error. **Complexity is states × transition cost**, and that product is how you evaluate a state before writing code. Finally, if the transition reaches back at most $k$ rows, keep $k+1$ rows and not the whole table — at the cost of losing reconstruction.

**Next:** [[03-classic-one-dimensional|Classic One-Dimensional DP]] — house robber, coin change and longest increasing subsequence, each with its state named and its answer checked against brute force.

---

## Related
<!-- bite: 6aa0ffa5-519c-4841-a1d9-234b7a04794d -->

- [[01-what-makes-a-problem-dp|What Makes a Problem DP]] — the previous lesson
- [[03-classic-one-dimensional|Classic 1-D DP]] · [[04-classic-two-dimensional|Classic 2-D DP]] — the worked problems
- [[01-recursion-fundamentals|Recursion Fundamentals]] — where memoisation is introduced
- [[15-dynamic-programming|The DP pattern note]] — the problem-recognition layer above this folder
- [[07-dynamic-programming/index|the dynamic programming folder]]

## About this lesson
<!-- bite: 87c904a6-5d17-40a2-9c63-991f213dd245 -->

**Level:** Intermediate. **Covers:** [[01-what-makes-a-problem-dp|Lesson 01]] decided *whether* dynamic programming applies. This lesson is *how to write one*, and it reduces to naming three things: **the state, the transition, and the base case.** Get those right and the code is mechanical. Get the state wrong and no amount of debugging the loop will save you.
