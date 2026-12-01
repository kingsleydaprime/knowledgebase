---
id: 9f4827cf-51a1-42a5-aa6d-e5286a781b79
---

# NumPy

NumPy is a Python library for doing maths on whole grids of numbers at once.

## What NumPy is
<!-- bite: bc4343b0-1130-4f9f-812a-728bbcd47ff8 -->

NumPy is a Python library for storing long lists and grids of numbers and doing maths on all of them at once. It is much faster than looping over the numbers one by one. A photo on your phone is a grid of numbers like this, and almost every data and AI tool in Python uses NumPy underneath.

Next: the ndarray, NumPy's grid of numbers.

## The ndarray
<!-- bite: fab0572f-77fe-4d7b-afde-336adc3904f6 -->

NumPy's one data structure is the **ndarray** — an n-dimensional grid of a *single* dtype, stored in a contiguous block of memory (which is why it's fast — the [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/index|vectors and matrices]] of linear algebra, in code):

```python
import numpy as np
a = np.array([1, 2, 3])              # 1-D, shape (3,)
b = np.array([[1, 2, 3], [4, 5, 6]]) # 2-D, shape (2, 3)
b.shape      # (2, 3) — rows, cols
b.dtype      # int64
b.ndim       # 2
np.zeros((2, 3)); np.ones(5); np.arange(0, 10, 2); np.linspace(0, 1, 5)
np.random.rand(3, 3)                  # random, for quick experiments
```

Unlike a Python list, an ndarray is fixed-dtype and fixed-size, stored raw — that's the tradeoff that buys speed.

## Vectorization — the whole point
<!-- bite: d0b54d8b-655f-4fc7-b3a0-4cf12c410495 -->

The mental shift: operations apply to the **entire array at once**, element-wise, in compiled C — no Python loop. Compare:

```python
# The way you'd do it in Java/JS — slow in Python
result = []
for x in data:
    result.append(x * 2 + 1)

# The NumPy way — fast, and reads like math
result = data * 2 + 1
```

Everything vectorizes: arithmetic (`a + b`, `a * b`), comparisons (`a > 5`), math functions (`np.sqrt(a)`, `np.exp(a)`, `np.log(a)`). A rule to live by: **if you're writing a `for` loop over a NumPy array, you're probably doing it wrong** — there's almost always a vectorized form that's shorter *and* 10–100× faster. This is the same "push work into the library" principle from [[machine-learning/02-python-and-data-tools/01-python-for-data|Python for data]].

## Indexing, slicing, and boolean masks
<!-- bite: 749fc66e-05d7-4653-91a9-c54fe8341455 -->

Slicing extends Python's, per dimension:

```python
b[0, 2]       # single element (row 0, col 2)
b[0]          # first row
b[:, 1]       # second column (all rows)
b[0:2, 1:3]   # sub-block
```

**Boolean masking** is the killer feature — select/modify by condition, no loop:

```python
a = np.array([1, -2, 3, -4, 5])
a[a > 0]           # array([1, 3, 5]) — keep positives
a[a < 0] = 0       # clamp negatives to zero, in place
mask = (a > 0) & (a < 4)   # combine conditions with & | ~ (not and/or)
```

This "filter and transform by condition" pattern is everywhere in data cleaning ([[machine-learning/03-working-with-data/index|working with data]]) and carries directly into [[machine-learning/02-python-and-data-tools/03-pandas|pandas]].

## Broadcasting — operating on mismatched shapes
<!-- bite: e776aaa6-64a3-4993-8dce-dd8afc3bc9e9 -->

The concept people find magic at first: NumPy automatically "stretches" smaller arrays to match bigger ones in element-wise ops, *without copying*, when shapes are compatible:

```python
prices = np.array([[10], [20], [30]])   # shape (3, 1)
taxes  = np.array([0.05, 0.10])          # shape (2,)  -> broadcast to (3, 2)
prices * taxes    # (3, 2) — every price × every tax rate

matrix - matrix.mean(axis=0)   # center each column: (n,m) - (m,) broadcasts
```

The rule: dimensions are compatible when they're equal or one of them is 1. Broadcasting is *why* you rarely need loops — normalizing data (`(x - mean) / std`), applying weights, batch operations all rely on it. It's also exactly how neural-network layers apply the same operation across a batch ([[machine-learning/08-deep-learning/01-neural-network-fundamentals|deep learning]]).

## Axis operations
<!-- bite: 8ca6c699-2b5e-48c9-a5d7-d364472c4a15 -->

Aggregations take an `axis` — the dimension to collapse *along*. This trips everyone up, so anchor it: `axis=0` collapses rows → per-**column** result; `axis=1` collapses columns → per-**row** result:

```python
m = np.array([[1, 2, 3], [4, 5, 6]])
m.sum()            # 21 — everything
m.sum(axis=0)      # [5, 7, 9] — one value per column
m.sum(axis=1)      # [6, 15]  — one value per row
m.mean(axis=0); m.max(axis=1); m.std()
```

## Why it's fast (and the one gotcha)
<!-- bite: 73b11b9c-33f4-4e4f-8511-8d2821878db5 -->

Speed comes from contiguous typed memory + vectorized C loops + SIMD, plus **views**: slicing returns a *view* into the same memory, not a copy — efficient, but it means **modifying a slice modifies the original**:

```python
sub = a[1:3]
sub[0] = 999      # also changes a[1]!  use a[1:3].copy() if you need independence
```

Knowing view-vs-copy avoids a whole class of "why did my data change" bugs.

## Check your understanding
<!-- bite: 44b1c6cf-ee99-4638-b8e1-57c57aa6cd8b -->

Try each one before you open the answer.

1. <!-- q: gap id="3dcbd688" answers="[3, 9, 15]|[3,9,15]" -->
   Fill in the gap. `data = np.array([1, 4, 7])`, so `data * 2 + 1` is ___.

   <details><summary>Answer</summary>

   `[3, 9, 15]`. The operation applies to every element at once, with no Python loop.

   </details>

2. <!-- q: mcq id="02cdbea2" -->
   `m = np.array([[1, 2, 3], [4, 5, 6]])`. What is `m.sum(axis=0)`?

   - [x] `[5, 7, 9]`
   - [ ] `[6, 15]`
   - [ ] `21`

   <details><summary>Answer</summary>

   `[5, 7, 9]`. `axis=0` collapses the rows and leaves one value per column. `axis=1` gives `[6, 15]`, one per row, and `m.sum()` gives 21.

   </details>

3. <!-- q: gap id="8128ea26" answers="[1, 3, 5]|[1,3,5]" -->
   Fill in the gap. `a = np.array([1, -2, 3, -4, 5])`, so `a[a > 0]` is ___.

   <details><summary>Answer</summary>

   `[1, 3, 5]`. `a > 0` makes a boolean mask, and indexing with it keeps only the elements where the mask is True.

   </details>

4. <!-- q: exact id="75c624ea" answer="(3, 2)" accept="3, 2|3x2|3 x 2|(3,2)" -->
   An array of shape (3, 1) is multiplied by an array of shape (2,). What shape is the result? Write it like (rows, cols).

   <details><summary>Answer</summary>

   (3, 2). Broadcasting stretches each dimension of size 1 to match the other array, so every price is multiplied by every tax rate.

   </details>

5. <!-- q: open id="c5e88d0f" -->
   You write `sub = a[1:3]` and then `sub[0] = 999`. Why did `a` change too, and how do you stop it?

   <details><summary>Answer</summary>

   Slicing returns a view into the same memory, not a copy, so changing the slice changes the original. Use `a[1:3].copy()` when you need an independent array.

   </details>

## Practice
<!-- bite: 84c1d70c-6606-4927-8481-7bfaf4bd413c -->

- Reimplement a small numeric loop you'd write in Java (e.g. normalize a list, compute a moving average) as one vectorized expression.
- Implement `k-means` or `linear regression` using *only* NumPy (no scikit-learn) — the fastest way to make [[machine-learning/07-linear-algebra-calculus-and-optimisation/index|the math]] and vectorization click. (These are in [[project-ideas|PROJECTS]].)

## Before moving on
<!-- bite: 24918100-4d6c-43b0-ab0c-9b5949ebeb54 -->

NumPy holds numbers, but real data comes as tables with named columns, dates and text. **Next:** [[machine-learning/02-python-and-data-tools/03-pandas|pandas]], the library for working with tables.

## Related
<!-- bite: ae558ba4-724f-45eb-b885-6ff0875e0aca -->
- [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/index|Linear Algebra]] — what arrays represent
- [[machine-learning/02-python-and-data-tools/03-pandas|pandas]] — labeled tables built on ndarrays
- [[machine-learning/08-deep-learning/01-neural-network-fundamentals|Neural Network Fundamentals]] — broadcasting is how layers process batches

## About this lesson
<!-- bite: bd06ac79-e308-4ac6-9d99-cd50f6e0a097 -->

**Level:** reference / practice. **Covers:** the foundation of the entire Python numeric stack (pandas, scikit-learn, PyTorch all build on it). The core skill is a **mental shift: stop writing loops, start operating on whole arrays**. Type these out and run them.
