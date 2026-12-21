# Sorting

**Sorting is putting items in order, and there is no single best way to do it.**

"Sorting" is not one algorithm; it is a family with genuinely different trade-offs. Merge sort guarantees $O(n\log n)$ and costs $O(n)$ memory. Quicksort is faster in practice and has a quadratic worst case on the most common input shape there is. Counting sort is linear but needs small integer keys. Choosing well means knowing which property each one buys and what it charges.

## What you'll be able to do

By the end of this section you will be able to:

- describe a sort as stable, in-place or adaptive, and prove that no comparison sort beats $n\log n$ in the worst case;
- write bubble, selection, insertion, merge and quicksort, with their loop invariants;
- trigger quicksort's worst case on purpose and fix it;
- use counting, radix and bucket sort to beat the bound when the keys allow it;
- choose a sort for a given job from its guarantees and costs.

## Reading order

1. [[01-the-lower-bound|01 — The Sorting Lower Bound]] — stable, in-place, adaptive; the decision-tree **proof** that no comparison sort can do better; the master comparison table
2. [[02-elementary-sorts|02 — Elementary Sorts]] — bubble, selection, insertion, each with its loop **invariant**; why insertion sort is inside every production library
3. [[03-merge-sort|03 — Merge Sort]] — divide and conquer, guaranteed $O(n\log n)$, stable, and the basis of **external** sorting when data exceeds memory
4. [[04-quicksort|04 — Quicksort]] — Lomuto and Hoare partitioning, the worst case **triggered on purpose**, median-of-three, introsort, three-way partitioning
5. [[05-non-comparison-sorts|05 — Non-Comparison Sorts]] — counting, radix and bucket sort, and how they legitimately get under the bound

## The comparison table

| Algorithm | Best | Average | Worst | Space | Stable | Adaptive | Use it when |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| Bubble | $n$ | $n^2$ | $n^2$ | $1$ | ✅ | ✅ | Teaching only |
| Selection | $n^2$ | $n^2$ | $n^2$ | $1$ | ❌ | ❌ | **Writes** are expensive |
| Insertion | $n$ | $n^2$ | $n^2$ | $1$ | ✅ | ✅ | $n < 32$, or nearly sorted |
| Merge | $n\log n$ | $n\log n$ | $n\log n$ | $n$ | ✅ | ❌ | Guarantee needed; linked lists; **external** |
| Quick | $n\log n$ | $n\log n$ | $n^2$ | $\log n$ | ❌ | ❌ | General in-memory default |
| Heap | $n\log n$ | $n\log n$ | $n\log n$ | $1$ | ❌ | ❌ | Guarantee **and** no extra memory |
| Counting | $n+k$ | $n+k$ | $n+k$ | $n+k$ | ✅ | ❌ | Small integer key range |
| Radix | $nd$ | $nd$ | $nd$ | $n+k$ | ✅ | ❌ | Fixed-width integer or string keys |

## Choosing, in one page

- **Just sort it** → your language's built-in. Python's Timsort is stable and adaptive; C++'s introsort is fast with a hard $O(n\log n)$ ceiling.
- **Need stability** → merge family. Never quicksort or heapsort.
- **No spare memory** → heapsort, or quicksort with tail-recursion elimination.
- **Need a worst-case guarantee** → merge or heap. Quicksort only with introsort's fallback.
- **Data larger than RAM** → external merge sort.
- **Small integer keys** → counting or radix, and beat the bound.
- **Nearly sorted already** → insertion, or Timsort, which detects runs.
- **Only need the $k$th element** → do not sort. Quickselect is $O(n)$.

## Question banks

One bank per lesson: micro-questions with the answers hidden behind toggles, for closed-book recall rather than reading. Method explained in [[dsa/02-data-structures/01-arrays-qb|the arrays bank]].

- [[01-the-lower-bound-qb|The Sorting Lower Bound: question bank]]
- [[02-elementary-sorts-qb|Elementary Sorts: question bank]]
- [[03-merge-sort-qb|Merge Sort: question bank]]
- [[04-quicksort-qb|Quicksort: question bank]]
- [[05-non-comparison-sorts-qb|Non-Comparison Sorts: question bank]]

---

## Related

- [[index|Algorithms]] — the parent section
- [[01-growth-and-asymptotic-notation|Growth and Asymptotic Notation]] — the notation used throughout
- [[01-linear-and-binary-search|Linear and Binary Search]] — what sorting enables
- [[07-heaps|Heaps]] — heapsort, and the $k$-way merge's engine
- [[04-patterns/index|LeetCode Patterns]] — where sorting shows up as a problem-solving move

## About this section

- **Level:** beginner to advanced. Elementary Sorts is beginner, Quicksort advanced, the rest intermediate.
- **Sources:** written against a Codility course, then checked against the NeetCode 150 list.
- **Checked:** every lab was run and its expected output taken from that run. Several test a claim rather than illustrate one:
  - **The lower bound is about the worst case** — merge sort on random input exceeds $\log_2(n!)$, while on *reversed* input it does fewer comparisons, which is a best case, not a contradiction.
  - **Loop invariants asserted on every pass** of all three elementary sorts, over 200 random arrays each.
  - **Selection sort's instability shown**, using a class that compares on the key alone — comparing plain tuples would make every sort look stable.
  - **Merge sort's write count is identical** for sorted, reversed, random and all-equal input.
  - **Stability turns on one character** — `<=` versus `<` in the merge.
  - **Quicksort's worst case triggered deliberately**: 79,800 comparisons and depth 399 on sorted input against 3,420 and depth 16 on random, then fixed by median-of-three.
  - **Radix sort with an unstable inner sort produces an unsorted array**, demonstrating why that dependency is load-bearing.
  - **Bucket sort collapsing** on clustered input: 4,996 items in one bucket against a uniform 122.
- **Not covered yet:** heapsort and quickselect as taught lessons; they appear only as practice in Heaps and Quicksort.
