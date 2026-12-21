---
id: cc34a509-b70c-40ae-9d93-7ee0a4380796
---

# Parallel Patterns

**Parallel patterns are the common shapes of work that can be split up and done at the same time by many workers.**

## What parallel patterns are
<!-- bite: 8356efc5-64fa-427d-abd9-ba9b566940e3 -->

What kinds of work split well? Examples are doing the same thing to every item, adding everything up and sorting. Counting votes at many polling units at once and then adding the totals together is the same idea.

## Map
<!-- bite: 3936c9d8-4b07-4f24-84b1-6799c927da50 -->

**Apply a function to every element independently.**

$$y_i = f(x_i)$$

**Perfectly parallel, no communication, linear speedup.** The easy case, and it's what element-wise operations in NumPy or PyTorch are.

**The only real concern is memory access order** — read and write contiguously so accesses coalesce. → [[gpu-and-parallel-computing/05-memory-and-data-movement|Coalescing]]

## Reduce
<!-- bite: e17a389f-d4a1-4984-b033-8b2bfb3632a6 -->

**Combine all elements into one with an associative operator** — sum, max, min, product, logical and.

**Serially it's $O(n)$ and inherently sequential. In parallel it's a tree:**

```text
 [a][b][c][d][e][f][g][h]
   \ /    \ /    \ /    \ /
   [ab]  [cd]  [ef]  [gh]        log n levels
     \    /      \    /
      [abcd]     [efgh]
         \        /
          [abcdefgh]
```

**$O(\log n)$ depth with $n/2$ processors.**

> **Associativity is what makes this legal.** $(a+b)+c = a+(b+c)$, so the tree can regroup freely.
>
> **Floating-point addition is not associative**, so **a parallel reduction gives a different answer than a serial one** — and a different answer depending on how many threads you use. **This is why ML training isn't bit-reproducible across GPU counts**, and it isn't a bug. → [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1|Summation]]

**The GPU implementation, and the standard escalation:**

1. **Each thread loads several elements** and reduces them serially (better than one element per thread — fewer idle threads at the top of the tree)
2. **Tree-reduce in shared memory** within the block, `__syncthreads()` between levels
3. **Warp-level primitives for the last 32** — `__shfl_down_sync` needs no shared memory or barriers at all
4. **One `atomicAdd` per block** to combine, or a second kernel

**Step 3 is the one people miss** and it's a meaningful win — the final warp needs no synchronisation because it's already in lockstep.

## Scan (prefix sum)
<!-- bite: e0e3d00b-83a3-4f61-81a3-a7be85e14cce -->

**The pattern that looks sequential and isn't.**

$$y_i = x_0 \oplus x_1 \oplus \cdots \oplus x_i$$

```text
 input:      [3, 1, 7, 0, 4, 1, 6, 3]
 inclusive:  [3, 4, 11, 11, 15, 16, 22, 25]
 exclusive:  [0, 3, 4, 11, 11, 15, 16, 22]
```

> **Every element depends on all previous ones — so it looks fundamentally sequential.** It isn't. **Scan parallelises in $O(\log n)$ depth**, and that result is one of the more surprising things in parallel algorithms.

**Two algorithms:**

**Hillis–Steele** — $\log n$ steps, each adding an element $2^k$ back. **Simple, $O(n\log n)$ total work** — not work-efficient, but low depth and fine within a warp.

**Blelloch** — an up-sweep (reduce) then a down-sweep. **$O(n)$ work, $2\log n$ depth.** Work-efficient, and what libraries use.

**Why scan matters so much:**

**Stream compaction** — removing elements that fail a predicate. **Scan the 0/1 flags to get output indices**, then scatter. This is *the* way to filter on a GPU, and it's not obvious until you've seen it.

```text
 data:   [a, b, c, d, e]
 keep:   [1, 0, 1, 1, 0]
 scan:   [0, 1, 1, 2, 3]   ← output index for each kept element
 result: [a, c, d]
```

**Radix sort** — each pass is a scan over digit counts.

**Sparse matrix operations** — computing row offsets in CSR.

**Allocation** — many threads each needing a variable amount of space: scan the sizes to get offsets.

**Resource allocation, histogram offsets, run-length encoding, quicksort partitioning.**

> **If you find yourself thinking "each thread needs to know how many threads before it did X", the answer is a scan.** It's the pattern that unlocks the most non-obvious GPU algorithms.

## Stencil
<!-- bite: 599a607a-cae3-4aba-9404-582e8bd0529d -->

**Each output depends on a local neighbourhood.**

$$y_i = f(x_{i-1}, x_i, x_{i+1})$$

**Convolutions, image filters, finite-difference PDE solvers, cellular automata, blur kernels.** → [[mathematics/07-applied-and-computational/01-numerical-methods/13-partial-differential-equations-1|Finite Differences]]

**The optimisation that matters: shared memory tiling.**

**Naive:** each thread reads all its neighbours from global memory. **With a 3×3 stencil, every element is read 9 times.**

**Tiled:** the block cooperatively loads a tile plus a halo into shared memory, then each thread reads from there. **Each element is read from global memory once.**

**A 9× reduction in global traffic**, and for a bandwidth-bound stencil that's close to a 9× speedup.

**The halo is the fiddly part** — a $16\times16$ tile with a radius-1 stencil needs an $18\times18$ load, so the loading pattern doesn't match the compute pattern and some threads load more than one element.

## Gather and scatter
<!-- bite: b03d84a5-8b79-4c75-ba80-55f809344481 -->

**Gather:** `y[i] = x[idx[i]]` — indirect *read*.

**Scatter:** `y[idx[i]] = x[i]` — indirect *write*.

**Gather is safe.** Scatter has a problem: **if two threads write to the same index, the result is undefined** unless you use atomics.

> **Prefer gather to scatter.** When you have a choice — and you often do, by inverting the index mapping — **gather avoids both the race and the atomic cost.** This is a standard transformation in GPU algorithm design.

**Both break coalescing** because the accesses are irregular. **Sorting the indices first can be a net win** despite the sort cost, because it restores locality.

## Sort
<!-- bite: d44093ba-d0b3-48c7-9e6d-2f371301e084 -->

**Radix sort dominates on GPUs.** $O(n)$ for fixed-width keys, and every pass is a scan — so it's built from the primitives above.

**Bitonic sort** is a sorting *network* — a fixed pattern of compare-exchange operations, data-independent, so **no divergence and no dynamic allocation.** $O(n\log^2 n)$ comparisons, worse asymptotically, but the regularity makes it competitive for small arrays and fully in-shared-memory sorts.

**Merge sort** parallelises reasonably; **quicksort is awkward** because the partition sizes are data-dependent and cause load imbalance.

**Use `cub::DeviceRadixSort` or `thrust::sort`.** They're extremely well optimised and you will not beat them.

## Histogram
<!-- bite: b308fe5a-170f-49a8-ade8-a80e38710eba -->

**Deceptively hard**, because it's a scatter with collisions.

**Naive:** every thread does `atomicAdd(&hist[bin], 1)` on global memory. **Correct, and catastrophically slow when the data is skewed** — all threads hammering one bin serialises completely.

**The standard fix — privatisation:**

1. **Each block builds a private histogram in shared memory** (atomics there are much cheaper)
2. **One atomic per bin per block** to merge into the global histogram

**Often 10× faster**, and it generalises: **privatise the contended resource, then combine.** That's the same principle as per-thread accumulators on a CPU. → [[computer-architecture/12-multicore-and-memory-models|Sharding]]

**Sub-histograms per warp** help further when bin counts are small enough to fit.

## Matrix multiply
<!-- bite: b1c87651-1320-445f-8a81-e684ece10751 -->

**The pattern that matters most in practice**, because it's the bulk of every neural network.

**Naive: each thread computes one output element** by reading a full row and column. **$O(n^3)$ work with $O(n^3)$ global memory reads** — hopelessly bandwidth-bound.

**Tiled:** load a tile of A and a tile of B into shared memory, compute partial products, advance.

```text
 for each tile k:
     load A[i, k-tile] and B[k-tile, j] into shared memory
     __syncthreads()
     accumulate the partial product
     __syncthreads()
```

**Each element is loaded $n/T$ times instead of $n$** — arithmetic intensity rises by the tile size $T$, and that's what moves the kernel from bandwidth-bound to compute-bound. → [[gpu-and-parallel-computing/06-performance-and-the-roofline|The Roofline Model]]

**Production implementations add:** register-level tiling (each thread computes a small tile, not one element), double buffering to overlap loads with compute, tensor core intrinsics, and per-architecture tuning.

> **This is why hand-written GEMM reaches maybe 30% of cuBLAS.** The gap is real engineering, not magic — and it's why **you call the library.** → [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/04-matrix-multiplication|Matrix Multiplication]]

## Kernel fusion
<!-- bite: a5f638eb-afe8-479c-84b7-938775f6680d -->

**Not a pattern so much as the most important optimisation.**

```text
 unfused:  y = relu(x)      → write to memory
           z = y * w        → read, write
           out = z + b      → read, write        3 round trips

 fused:    out = relu(x) * w + b                 1 round trip
```

> **Element-wise operations are almost always bandwidth-bound**, so fusing them is nearly free performance. **Three separate kernels each read and write global memory; one fused kernel does it once.**
>
> **This is the main thing `torch.compile`, XLA and Triton do**, and it's why they give large speedups on models with many small operations without changing the maths at all.

**FlashAttention is the celebrated example:** it fuses the attention computation so the $N\times N$ attention matrix **is never written to global memory** — it's tiled through shared memory instead. **Same output, dramatically less memory traffic, and it made long contexts practical.**

## Practical notes
<!-- bite: 724b31b3-e935-49e0-b077-0ae5f9c4f54a -->

**Use the library primitives.** CUB (device-wide), Thrust (STL-like), and the framework's built-ins. **`cub::DeviceScan`, `cub::DeviceReduce`, `thrust::sort` are excellent.**

**Compose from patterns rather than inventing.** Most parallel algorithms are map/reduce/scan in some arrangement, and recognising which is most of the design.

**Check associativity before parallelising a reduction.** Subtraction and division aren't associative; floating-point addition is only approximately.

**Privatise contended writes.** Per-block, then combine.

**Prefer gather over scatter.**

**Fuse aggressively**, or use a compiler that does.

**Measure arithmetic intensity.** It tells you whether tiling will help or whether you're already compute-bound. → [[gpu-and-parallel-computing/06-performance-and-the-roofline|Roofline]]

---

## Related
<!-- bite: 1b1a4ac1-d137-46ca-8e83-a0266f546ca8 -->
- [[gpu-and-parallel-computing/05-memory-and-data-movement|Memory and Data Movement]] — why tiling works
- [[gpu-and-parallel-computing/06-performance-and-the-roofline|Performance and the Roofline]] — knowing which bound you're against
- [[01-growth-and-asymptotic-notation|Algorithms]] — the sequential versions
- [[gpu-and-parallel-computing/index|GPU and parallel map]]

## About this lesson
<!-- bite: 3d040bdd-bb2e-45e7-9f42-e019c6d30268 -->

**Level:** Advanced. **Covers:** The handful of primitives every parallel algorithm is built from, and why scan is the surprising one.
