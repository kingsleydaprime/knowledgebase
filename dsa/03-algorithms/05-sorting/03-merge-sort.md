---
id: 596f3b69-4967-4cfb-b574-efbe3dc1be08
---

# Module: Merge Sort

**Merge sort is a way of sorting a list by splitting it into halves, sorting each half, then merging the two sorted halves back together.**

## Before you start
<!-- bite: 337f0fc3-fdbf-4fc1-aa39-1be57cf66b21 -->

- You know the lower bound and what stable means — [[01-the-lower-bound|the lower bound]].
- You can trace a recursive call — [[09-recursion-and-the-call-stack|recursion and the call stack]].

**After this lesson you will be able to:**

1. Implement merge sort and explain the **merge** step, which is where all the work happens.
2. Derive its $O(n\log n)$ cost from the recursion tree.
3. Explain why it is **stable**, and exactly which comparison operator that depends on.
4. Explain **external** merge sort, and why it is what you use for data larger than RAM.

**Study route:** read 1–4, attempt the prediction in section 3, then run the lab.

---

## What merge sort is
<!-- bite: a41d2c49-6255-497b-b2a4-b4cf3d05f38d -->

Merge sort is one of the two fast sorts used most in practice.

It is fast and keeps equal items in their original order. It is like two teachers each sorting half of the exam scripts by name, then combining their two piles into one.

## 1. Why this exists
<!-- bite: 6f1dafa1-0eab-43ce-aef9-70d2b63de498 -->

The elementary sorts are quadratic because each element is compared against many others. Merge sort attacks that by splitting: sort two halves independently, then combine them.

The combine step is the insight. **Merging two already-sorted lists is linear** — walk both with one pointer each, always taking the smaller head. No element is ever compared twice against the same one, because progress is made on every comparison.

That gives the guarantee no other common sort provides: $O(n\log n)$ in the **worst** case, not just on average. Quicksort is usually faster in practice and can degrade to $O(n^2)$; merge sort cannot.

## 2. The mechanism
<!-- bite: e5cb27b4-8d4b-4e08-935c-f2ce053e7546 -->

Going down, the array is split by position until every piece has one element (yellow). Coming back up, each pair of sorted pieces is merged, and each merge is linear in its two inputs:

![Merge sort on (38, 27, 43, 3, 9, 82, 10): split into (38, 27, 43) and (3, 9, 82, 10), down to single elements, then merged back up into (27, 43), (3, 9) and (10, 82), then (27, 38, 43) and (3, 9, 10, 82), and finally (3, 9, 10, 27, 38, 43, 82).](../../images/alg-merge-sort-split-merge.svg)

**The cost, from the tree.** Each level does $O(n)$ total work — every element is touched once per level during merging. The tree has $\log_2 n$ levels, since the size halves each time. So the total is $O(n\log n)$, and this holds for *every* input because the split is by position, not by value.

That last point is what separates it from quicksort, whose split depends on the data and can therefore be unbalanced.

## 2. Why merge sort is stable
<!-- bite: 77e498b4-f40b-4ac4-a147-12e166847247 -->

Merge sort keeps equal items in their original order, and this part shows the one line that does it.

In the merge, when the two heads are **equal**, take from the **left**:

```python
if left[i] <= right[j]:      # <= not <, and this is the whole reason
    out.append(left[i])
```

The left half came first in the original array, so preferring it preserves the original relative order. Change `<=` to `<` and the sort becomes unstable — a one-character difference with a real consequence. The lab demonstrates exactly this.

> [!TIP]
> **Predict before section 3.** Merge sort needs a temporary array. If you allocate a fresh one inside every recursive call rather than reusing a single buffer, does the asymptotic complexity change? What about the actual running time? Decide before opening the answers.

## Seeing one merge
<!-- bite: ecdfa8e6-1f97-4b43-9fba-8802f77e26dd -->

This is the last merge from the tree above, one row per step. The orange box is the head that wins the comparison. Grey cells are already used. Once the left list runs out, 82 is copied across without a single comparison, which is why this merge needs only 6 comparisons for 7 elements.

![Merging (27, 38, 43) with (3, 9, 10, 82): 3, 9 and 10 are taken from the right because each is smaller than 27; then 27, 38 and 43 are taken from the left because each is at most 82; finally 82 is copied, giving (3, 9, 10, 27, 38, 43, 82) in 6 comparisons.](../../images/alg-merge-step.svg)

## 3. External merge sort
<!-- bite: d8c10399-5266-48d8-a970-c1672fd35a07 -->

You have 100 GB to sort and 8 GB of RAM. No in-memory algorithm applies.

Merge sort does, because **merging reads sequentially**. The algorithm:

1. Read as much as fits — say 8 GB — sort it in memory, write it out as a sorted *run*. Repeat until the input is consumed. That gives about 13 runs.
2. Open all 13 runs at once and do a **$k$-way merge**: repeatedly take the smallest head across all runs, writing the result out. A [[07-heaps|min-heap]] over the run heads makes each step $O(\log k)$.

Every access is sequential, which matters enormously on disk — sequential reads are orders of magnitude faster than random ones, and this is exactly why quicksort, which jumps around during partitioning, is not used here.

This is what a database does for a large `ORDER BY` that cannot use an index, and what `sort(1)` does on a large file.

## 4. Worked example — runnable
<!-- bite: b7299472-167b-421d-b59b-a0de16269d1a -->

**Runnable example:** save as `merge_sort.py` in any empty directory and run `python3 merge_sort.py`. Standard library only; writes no files.

```python
"""Merge sort: the recursion tree, stability, and a k-way external merge."""
import heapq
import math
import random


class Counter:
    def __init__(self):
        self.comparisons = 0
        self.writes = 0
        self.depth = 0


def merge(left, right, c, stable=True):
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        c.comparisons += 1
        take_left = (left[i] <= right[j]) if stable else (left[i] < right[j])
        if take_left:
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
        c.writes += 1
    out.extend(left[i:]); out.extend(right[j:])
    c.writes += len(left) - i + len(right) - j
    return out


def merge_sort(xs, c=None, stable=True, depth=0):
    c = c or Counter()
    c.depth = max(c.depth, depth)
    if len(xs) <= 1:
        return xs, c
    mid = len(xs) // 2
    left, _ = merge_sort(xs[:mid], c, stable, depth + 1)
    right, _ = merge_sort(xs[mid:], c, stable, depth + 1)
    return merge(left, right, c, stable), c


class Item:
    """Compares on key only, so ties cannot silently break on anything else."""

    def __init__(self, key, tag):
        self.key, self.tag = key, tag

    def __lt__(self, other):
        return self.key < other.key

    def __le__(self, other):
        return self.key <= other.key

    def __repr__(self):
        return f"{self.key}{self.tag}"


def external_merge_sort(data, memory):
    """Sort a stream larger than 'memory' by making runs, then k-way merging."""
    runs = []
    for start in range(0, len(data), memory):
        runs.append(sorted(data[start:start + memory]))     # one in-memory sort per run
    merged, reads = [], 0
    heap = [(run[0], ri, 0) for ri, run in enumerate(runs)]
    heapq.heapify(heap)
    while heap:
        val, ri, i = heapq.heappop(heap)
        merged.append(val)
        reads += 1
        if i + 1 < len(runs[ri]):
            heapq.heappush(heap, (runs[ri][i + 1], ri, i + 1))
    return merged, len(runs), reads


if __name__ == "__main__":
    print("Block 1 - correctness, and the recursion depth is log2(n)")
    rng = random.Random(20260910)
    for _ in range(300):
        n = rng.randint(0, 40)
        data = [rng.randint(-30, 30) for _ in range(n)]
        out, _ = merge_sort(data)
        assert out == sorted(data)
    print("  correct on 300 random arrays")
    print("       n    recursion depth    ceil(log2 n)")
    for n in (1, 2, 8, 100, 1000):
        _, c = merge_sort(list(range(n, 0, -1)))
        print(f"  {n:6}    {c.depth:15}    {math.ceil(math.log2(max(n,1))):12}")
        assert c.depth <= math.ceil(math.log2(max(n, 1))) + 1

    print()
    print("Block 2 - the cost is the same whatever the input")
    N = 512
    shapes = {
        "sorted  ": list(range(N)),
        "reversed": list(range(N, 0, -1)),
        "random  ": [rng.randint(0, N) for _ in range(N)],
        "all equal": [7] * N,
    }
    print("   input       comparisons   writes   n*log2(n)")
    for label, data in shapes.items():
        _, c = merge_sort(data)
        print(f"   {label}   {c.comparisons:11,}   {c.writes:6,}   {N*math.log2(N):9.0f}")
    _, c_rand = merge_sort(shapes["random  "])
    _, c_rev = merge_sort(shapes["reversed"])
    assert c_rand.writes == c_rev.writes, "writes are input-independent"
    print("  the WRITE count is identical for every input: the split is by position,")
    print("  never by value, so the recursion tree has the same shape every time")
    print("  (comparisons vary a little, because a merge can exhaust one side early)")

    print()
    print("Block 3 - stability hangs on one character")
    demo = [Item(1, "a"), Item(1, "b"), Item(0, "c"), Item(1, "d"), Item(0, "e")]
    print(f"  input:              {demo}")
    stable_out, _ = merge_sort(demo, stable=True)
    unstable_out, _ = merge_sort(demo, stable=False)
    print(f"  merge with '<=':    {stable_out}   <- stable")
    print(f"  merge with '<' :    {unstable_out}   <- NOT stable")
    assert [it.tag for it in stable_out if it.key == 1] == ["a", "b", "d"]
    assert [it.tag for it in unstable_out if it.key == 1] != ["a", "b", "d"]
    print("  taking from the LEFT on ties is what preserves the original order")

    print()
    print("Block 4 - external merge sort: 10,000 items through 1,000 of memory")
    big = [rng.randint(0, 100000) for _ in range(10000)]
    MEM = 1000
    out, n_runs, reads = external_merge_sort(big, MEM)
    print(f"  memory holds {MEM:,} items, input is {len(big):,}")
    print(f"    -> {n_runs} sorted runs written, then a {n_runs}-way merge")
    print(f"    -> {reads:,} sequential reads during the merge")
    assert out == sorted(big)
    assert n_runs == math.ceil(len(big) / MEM)
    print(f"  result is fully sorted, and no more than {MEM:,} items were ever in memory")
    print(f"  each merge step costs O(log {n_runs}) via the heap, not O({n_runs})")

    print()
    print("merge_sort: passed")
```

## Worked example: what it prints
<!-- bite: b76ee843-59bc-4d91-a4f8-df0ef8335223 -->

Here is what the lab prints when you run it.

Expected output:

```text
Block 1 - correctness, and the recursion depth is log2(n)
  correct on 300 random arrays
       n    recursion depth    ceil(log2 n)
       1                  0               0
       2                  1               1
       8                  3               3
     100                  7               7
    1000                 10              10

Block 2 - the cost is the same whatever the input
   input       comparisons   writes   n*log2(n)
   sorted           2,304    4,608        4608
   reversed         2,304    4,608        4608
   random           3,979    4,608        4608
   all equal         2,304    4,608        4608
  the WRITE count is identical for every input: the split is by position,
  never by value, so the recursion tree has the same shape every time
  (comparisons vary a little, because a merge can exhaust one side early)

Block 3 - stability hangs on one character
  input:              [1a, 1b, 0c, 1d, 0e]
  merge with '<=':    [0c, 0e, 1a, 1b, 1d]   <- stable
  merge with '<' :    [0e, 0c, 1d, 1b, 1a]   <- NOT stable
  taking from the LEFT on ties is what preserves the original order

Block 4 - external merge sort: 10,000 items through 1,000 of memory
  memory holds 1,000 items, input is 10,000
    -> 10 sorted runs written, then a 10-way merge
    -> 10,000 sequential reads during the merge
  result is fully sorted, and no more than 1,000 items were ever in memory
  each merge step costs O(log 10) via the heap, not O(10)

merge_sort: passed
```

Block 2 is the guarantee, visible: the write count is **identical** for sorted, reversed, random and all-equal input. Nothing about the data can make merge sort slow, because the split never looks at the values.

## Common pitfalls and traps
<!-- bite: 3cda6aa8-3812-4c1b-91e9-203881078927 -->

- **Using `<` instead of `<=` in the merge.** Silently destroys stability. Block 3 shows both.
- **Allocating a new temporary on every merge.** Correct but wasteful: it makes the constant much worse and stresses the allocator. Real implementations allocate one buffer of size $n$ up front.
- **Forgetting the tail copy.** When one side is exhausted, the rest of the other must still be appended. Omitting it silently drops elements.
- **Expecting it to be in-place.** Standard merge sort needs $O(n)$ extra. In-place variants exist and are markedly slower and much more complex.
- **Using it on small arrays.** Below about 16 elements, insertion sort wins on constants. Timsort switches for exactly this reason.
- **Assuming linked lists behave the same.** Merge sort on a linked list *is* effectively in-place — you relink nodes instead of copying — which makes it the standard choice there.

## Check your understanding
<!-- bite: efeed9fd-5ac3-4345-ad06-b1e4efbcb679 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1c71b7f3" -->
   Why is merge sort O(n log n) in the worst case, not just on average?

   - [ ] Because it picks a random pivot
   - [x] Because it always splits by position into halves, so no input can unbalance the tree
   - [ ] Because merging is O(1)
   - [ ] Because it uses insertion sort on small pieces

   <details><summary>Answer</summary>

   The split ignores the values, so the tree always has about log₂ n levels, each doing O(n) merging. Quicksort's split depends on the data, which is why it can go wrong.

   </details>

2. <!-- q: gap id="5b01ed7a" answers="O(n)|n" -->
   Fill in the gap. Merge sort on an array needs ___ extra space, for the temporary buffer the merge writes into (plus O(log n) of call stack).

   <details><summary>Answer</summary>

   O(n). Merging in place without a big slowdown is not practical, so it needs a buffer as large as the input.

   </details>

3. <!-- q: mcq id="6d6c78a0" -->
   In the merge, which comparison keeps merge sort stable?

   - [x] `if left[i] <= right[j]`: take from the left when the heads are equal
   - [ ] `if left[i] < right[j]`: take from the right when the heads are equal
   - [ ] Either one works
   - [ ] Stability depends on the split, not the comparison

   <details><summary>Answer</summary>

   The left half holds the earlier elements, so preferring it on ties keeps equal items in their original order. Changing `<=` to `<` makes the sort unstable.

   </details>

4. <!-- q: mcq id="840b0584" -->
   Why is merge sort the usual choice for sorting a linked list?

   - [ ] Linked lists are always nearly sorted
   - [x] Merging lists only relinks pointers, so it needs O(1) extra space, and it needs no random access
   - [ ] Quicksort cannot handle duplicates
   - [ ] Merge sort is O(n) on linked lists

   <details><summary>Answer</summary>

   Relinking nodes avoids the O(n) buffer, and merge sort walks its inputs in order. Quicksort's partition needs the random access a linked list does not have.

   </details>

5. <!-- q: open id="97e04157" -->
   Why is merge sort preferred for external sorting, where the data lives on disk?

   <details><summary>Answer</summary>

   Merging reads each sorted run from start to end, and disks and network storage are fast at sequential reads. Quicksort's partitioning jumps around the data, which is very slow on external storage.

   </details>

## Check your understanding: worked problems
<!-- bite: b6438ac3-c7ca-4aa0-b12e-679592a6c661 -->

Work each one out on paper first, then type your answer.

1. <!-- q: gap id="6fad08ac" answers="2;3;4;6;9;10;12;5" -->
   Fill in the gaps. Merge the sorted lists [2, 6, 9] and [3, 4, 10, 12], always comparing the two heads and taking the smaller. The result is [___, ___, ___, ___, ___, ___, ___], using ___ comparisons.

   <details><summary>Answer</summary>

   [2, 3, 4, 6, 9, 10, 12] with 5 comparisons: 2v3, 6v3, 6v4, 6v10, 9v10. Then the left list is empty, and 10 and 12 are copied without comparing.

   </details>

2. <!-- q: exact id="cd202cb8" answer="3" -->
   How many comparisons does merging [1, 2, 3] with [7, 8, 9] take?

   <details><summary>Answer</summary>

   3. Each of 1, 2, 3 is compared with 7 and taken; then the left is empty and the right is copied over. Merging two lists of sizes m and k takes between min(m, k) and m + k − 1 comparisons.

   </details>

3. <!-- q: exact id="1aa8277a" answer="14" -->
   Top-down merge sort (split at len // 2, merge taking from the left on ties) sorts [5, 1, 4, 2, 8, 7, 3, 6]. How many comparisons do all the merges make in total?

   <details><summary>Answer</summary>

   14. The four pair merges use 1 each (4). Merging [1,5] with [2,4] uses 3 and [7,8] with [3,6] uses 2 (5). The final merge of [1,2,4,5] with [3,6,7,8] uses 5. 4 + 5 + 5 = 14.

   </details>

4. <!-- q: exact id="068d3901" answer="10" -->
   Merge sort halves an array of 1,000 elements again and again until each piece has one element. How many levels of merging are there?

   <details><summary>Answer</summary>

   10, because 2⁹ = 512 < 1000 ≤ 1024 = 2¹⁰, so ⌈log₂ 1000⌉ = 10. Each level does about n work, giving roughly 10,000 steps.

   </details>

5. <!-- q: sketch id="b7f60e53" -->
   Draw merge sort on [9, 4, 7, 1, 6, 2], splitting at `len // 2`. Draw the split rows going down until every piece has one element, then the merge rows coming back up, writing each merged piece in sorted order.

   <details><summary>Answer</summary>

   ![Merge sort on (9, 4, 7, 1, 6, 2): split into (9, 4, 7) and (1, 6, 2), then (9) and (4, 7), (1) and (6, 2), then single elements; merging back up gives (4, 7) and (2, 6), then (4, 7, 9) and (1, 2, 6), and finally (1, 2, 4, 6, 7, 9).](../../images/alg-merge-sort-sketch.svg)

   What to check:
   - The first split is by position: [9, 4, 7] and [1, 6, 2], three each.
   - A piece of 3 splits into 1 and 2 (len // 2 = 1), so [9] and [1] reach the bottom a level early.
   - The merges give [4, 7], [2, 6], then [4, 7, 9] and [1, 2, 6].
   - The final merge gives [1, 2, 4, 6, 7, 9], and the tree has the same shape for any 6 values.

   </details>

## Practice — independent task
<!-- bite: a76282be-e192-4ee5-b8a9-b073d9830b4b -->

Implement **Timsort's core idea**: exploit runs that are already sorted.

1. Write `find_runs(xs)` that scans once and returns the maximal already-sorted stretches, reversing any strictly-descending run in place so it becomes ascending.
2. Merge the runs pairwise until one remains. Assert the result equals `sorted()`.
3. **Extend short runs.** If a natural run is shorter than some `minrun` (Timsort uses 32–64), extend it with binary insertion sort until it reaches that length. Explain in a comment why this helps.

## Practice: measure the gain
<!-- bite: 1cfdab8e-90d9-48ed-b2a2-0ef8a2032a81 -->

Now measure how much the run-aware version saves.

4. Measure comparisons against plain merge sort on: fully random data; already-sorted data; reverse-sorted data; and data made of a handful of long sorted runs concatenated.
5. **The fourth case is the point.** Show that your run-aware version does dramatically fewer comparisons there, and state roughly how much. Then explain why random data shows almost no improvement.

**Edge cases:** an array that is entirely one run; strictly descending input (your reversal must keep the sort **stable** — reversing a run with equal elements breaks stability, so reverse only *strictly* descending runs, and explain why).

**Done when:** your run-aware sort is correct and stable on every test, the concatenated-runs case shows a large comparison reduction, and you can explain the strictly-descending subtlety in step 5's edge case.

## Before moving on
<!-- bite: 4608adf6-8ced-48d4-9873-836db5c6dca7 -->

You can implement merge sort, derive its cost from the recursion tree, explain its stability, and describe external sorting.

**Recap:** split by position into halves, sort each, merge linearly; $O(n\log n)$ **worst case** because the split never depends on the data; $O(n)$ extra space; stable if the merge takes from the left on ties (`<=`); the basis of external sorting via sorted runs plus a $k$-way heap merge; the natural choice for linked lists.

**Next:** [[04-quicksort|Quicksort]] — usually faster, in-place, and with a worst case you must actively prevent.

## Related
<!-- bite: 470fd604-c86f-451a-b7f5-c968efa65cf3 -->

- [[01-the-lower-bound|The Lower Bound]] — merge sort essentially meets it
- [[07-heaps|Heaps]] — the $k$-way merge's engine
- [[04-linked-lists|Linked Lists]] — where merge sort becomes in-place

## About this lesson
<!-- bite: 0ea1c6cf-c990-49d7-81c7-aa88ef1d1a2d -->

**Level:** Intermediate. **Covers:** divide and conquer, guaranteed $O(n\log n)$, stable, and the only one here that works when the data does not fit in memory.
