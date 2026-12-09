---
id: bc1b265f-adc8-4acc-a5c0-6c3df58411a2
---

# Matrix Multiplication

Matrix multiplication is many dot products done together.

## What matrix multiplication is
<!-- bite: 933ebf31-0eea-46d1-98e6-665f35f2b81c -->

Matrix multiplication is [[03-dot-product|dot products]], batched. Multiplying a matrix by a vector means taking the dot product of the vector with *each row* of the matrix, producing one output number per row. Multiplying two matrices together means doing that once for every row of the first matrix against every column of the second. It sounds like a lot of separate operations because it is — and that's exactly why this is the operation GPUs are built around accelerating.

Next: the mechanics step by step, then why it is what running a neural network actually is.

## The mechanics
<!-- bite: bd02a326-c139-46e7-b114-a3df83402ce3 -->

```python
import numpy as np
X = np.array([[1, 2], [3, 4]])
Y = np.array([[5, 6], [7, 8]])
X @ Y
# result[0][0] = row0 of X . col0 of Y = 1*5 + 2*7 = 19
# result[0][1] = row0 of X . col1 of Y = 1*6 + 2*8 = 22
# result[1][0] = row1 of X . col0 of Y = 3*5 + 4*7 = 43
# result[1][1] = row1 of X . col1 of Y = 3*6 + 4*8 = 50
```

For a matrix-vector product (the more common case in a neural network's forward pass), it's the same idea with the second "matrix" being a single column:

```python
W = np.array([[1, 0], [0, -1], [2, 1]])   # shape 3x2
x = np.array([2, 3])                       # shape 2
W @ x                                        # shape 3 -> [2, -3, 7]
```

## Seeing each entry as a dot product
<!-- bite: 3eebd944-ed65-4b23-b1f9-8c37a4003df8 -->

![X times Y, one entry at a time. Each entry of the result is the dot product of one row of X with one column of Y. Row 0 with column 0: 1 × 5 + 2 × 7 = 19. Row 0 with column 1: 1 × 6 + 2 × 8 = 22. Row 1 with column 0: 3 × 5 + 4 × 7 = 43. Row 1 with column 1: 3 × 6 + 4 × 8 = 50](../../images/sweep-mm-stages.svg)

The four comment lines above, one at a time: the highlighted row of X meets the highlighted column of Y, and their dot product fills one entry of the result: 19, 22, 43 and 50.

## Why this is what "running a neural network" actually is
<!-- bite: 2d4dcf43-9804-4c5d-9cf6-acd75c6ac41f -->

A layer's forward pass is: take the incoming vector, multiply by the layer's weight matrix, add a bias vector, apply a nonlinearity — then hand the result to the next layer as its input. "The model has 40 layers" means this operation repeats 40 times in sequence, each time with a different weight [[02-matrices|matrix]]. There's no separate, more exotic mechanism underneath a neural network's forward pass beyond this chain of matrix multiplications plus nonlinear functions between them — the nonlinearities (ReLU, GELU, and similar) are what stop the whole chain from mathematically collapsing into a single equivalent matrix multiplication, which is what would happen if every layer were purely linear.

## Why GPUs matter specifically for this
<!-- bite: 78bbf386-1e5d-4f44-b6f1-5521b2dd7eb5 -->

A GPU's core strength is doing huge numbers of independent arithmetic operations in parallel — and computing every entry of a matrix product is exactly that: independent multiply-and-sum operations that don't depend on each other's results. Training or running a large model means doing an enormous number of these matrix multiplications, which is the direct, mechanical reason GPU (or specialized AI accelerator) hardware is central to modern ML rather than an implementation detail.

## Complexity
<!-- bite: ab84c25b-8f08-4b38-97ec-5c4a0f545ce5 -->

Multiplying an `n×m` matrix by an `m×p` matrix takes O(n·m·p) time using the standard algorithm — the cost grows with all three dimensions involved. This is why layer width (the `m`/`p` dimensions) directly drives compute cost, not just parameter count in the abstract — a wider layer costs more per forward pass, not just more memory to store.

## Gotchas
<!-- bite: 302470e6-5686-403c-9ec2-3e8e087df10f -->

- Shapes must be compatible — the number of columns in the first matrix must equal the number of rows (or length, for a vector) in the second. A shape mismatch here is one of the most common errors when building or debugging model code by hand.
- Matrix multiplication is associative but **not commutative** — `(A @ B) @ C` equals `A @ (B @ C)`, but `A @ B` does not equal `B @ A` in general (and one order may not even be a valid shape). Order matters when chaining multiple transformations.

## Check your understanding
<!-- bite: f44f79c2-0b48-4e4e-943b-abed97f2457d -->

Try each one before you open the answer.

1. <!-- q: gap id="1b133bf0" answers="19;22;43;50" -->
   Fill in the gaps. `X = [[1, 2], [3, 4]]` and `Y = [[5, 6], [7, 8]]`. Then `X @ Y` is `[[___, ___], [___, ___]]`.

   <details><summary>Answer</summary>

   `[[19, 22], [43, 50]]`. Each entry is a row of X dotted with a column of Y. For example, the top left is 1×5 + 2×7 = 19.

   </details>

2. <!-- q: exact id="63511e65" answer="3" accept="three" -->
   W has shape 3 × 2 and x has length 2. How many numbers are in `W @ x`?

   <details><summary>Answer</summary>

   3. You take the dot product of x with each of W's 3 rows, which gives one number per row.

   </details>

3. <!-- q: mcq id="2bc0b4fd" -->
   What stops a chain of layers from collapsing into one single matrix multiplication?

   - [ ] The bias vectors
   - [x] The nonlinear functions between layers (ReLU, GELU and others)
   - [ ] The GPU
   - [ ] The number of layers

   <details><summary>Answer</summary>

   The nonlinearities. Without them, every layer is linear, and a chain of linear maps is mathematically just one linear map.

   </details>

4. <!-- q: mcq id="f373871c" -->
   Which is true about matrix multiplication?

   - [x] `(A @ B) @ C` equals `A @ (B @ C)`, but `A @ B` is generally not `B @ A`
   - [ ] `A @ B` always equals `B @ A`
   - [ ] Any two matrices can be multiplied in either order

   <details><summary>Answer</summary>

   It is associative but not commutative. Order matters, and one order may not even be a valid shape.

   </details>

5. <!-- q: open id="66b86e09" -->
   Why are GPUs so good at running neural networks?

   <details><summary>Answer</summary>

   Running a network is mostly matrix multiplication, and every entry of a matrix product is an independent multiply-and-add that doesn't depend on the others. A GPU's strength is doing huge numbers of independent operations at the same time, so it can compute many of those entries in parallel.

   </details>

## Check your understanding: worked problems
<!-- bite: 3720b938-c2b0-46de-b0a2-e8deeae3031b -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="a3b1087e" answer="(2, 4)" accept="2x4|2 x 4|2×4" -->
   A has shape 2 × 3 and B has shape 3 × 4. What shape is `A @ B`? Write it like (rows, cols).

   <details><summary>Answer</summary>

   (2, 4). The inner sizes (3 and 3) match and disappear; the outer sizes give the result's shape.

   </details>

2. <!-- q: gap id="ac5c52cf" answers="2;1;4;3" -->
   Fill in the gaps. `[[1, 2], [3, 4]] @ [[0, 1], [1, 0]]` is `[[___, ___], [___, ___]]`.

   <details><summary>Answer</summary>

   `[[2, 1], [4, 3]]`. Each entry is a row dotted with a column; for example, the top left is 1×0 + 2×1 = 2. Multiplying by this matrix swaps the columns.

   </details>

3. <!-- q: exact id="0e7e0c7b" answer="24" -->
   Multiplying a 2 × 3 matrix by a 3 × 4 matrix with the standard algorithm, how many multiplications does it take?

   <details><summary>Answer</summary>

   24. n·m·p = 2 × 3 × 4 = 24: there are 8 result entries, and each is a dot product of length 3.

   </details>

## Before moving on
<!-- bite: 762ffd2c-1eb0-43c9-94ab-8adb80bc3334 -->

You can now push numbers forward through a layer. To train it, you need to know which way to change each weight to make the error smaller. **Next:** [[machine-learning/07-linear-algebra-calculus-and-optimisation/02-calculus/01-derivatives|Derivatives]], the slope that tells you which way is downhill.

## Related
<!-- bite: f6e231df-2179-4a36-9b14-22b9b969eea4 -->
- [[03-dot-product|dot-product]]
- [[02-matrices|matrices]]
- [[01-vectors|vectors]]
