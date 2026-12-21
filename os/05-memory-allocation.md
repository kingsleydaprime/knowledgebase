---
id: 76343f08-8636-4391-bb6b-9941e90fb15b
---

# Memory Allocation

**Memory allocation is how a program asks for a piece of memory while it runs and gives it back when it is done.**

## What memory allocation is
<!-- bite: 577bea7e-1e88-4f8b-98f2-ee0f9203eb36 -->

Where does an app's extra memory come from? Every time an app loads a photo or opens a new chat, it needs some extra memory to hold it.

## Two layers
<!-- bite: 6743778f-b328-4b21-9049-79171250b3d0 -->

```text
your code:   malloc(64)
                 │
      ┌──────────▼──────────┐
      │  ALLOCATOR (libc)   │   user space — manages a pool, splits and merges blocks
      │  glibc / jemalloc   │   fast path: no syscall at all
      └──────────┬──────────┘
                 │  occasionally, in large chunks
      ┌──────────▼──────────┐
      │  KERNEL             │   brk / mmap — hands over whole pages
      └─────────────────────┘
```

**`malloc` is not a syscall.** It's user-space code managing a pool it obtained from the kernel earlier. A typical `malloc` involves no kernel interaction at all — that's why it costs tens of nanoseconds rather than a microsecond.

The kernel deals only in **pages** (4KB). The allocator's job is turning that into arbitrary-sized blocks with acceptable speed and waste.

## Getting memory from the kernel
<!-- bite: 52bf9f6e-5643-441f-b06b-b6e3aa604e62 -->

```c
void *brk(void *addr);          // move the heap boundary — the old way
void *sbrk(intptr_t incr);
void *mmap(...MAP_ANONYMOUS...); // map fresh pages anywhere — the modern way
```

glibc uses both: `brk` to grow the main heap for small allocations, and `mmap` directly for large ones (over `M_MMAP_THRESHOLD`, 128KB by default).

That threshold has a visible consequence:

```c
void *p = malloc(200 * 1024);   // > threshold → its own mmap
free(p);                         // munmap'd — returned to the OS IMMEDIATELY

void *q = malloc(100);           // from the heap
free(q);                         // stays in the allocator's free list — NOT returned
```

**Small frees don't return memory to the OS.** They return it to the allocator, which keeps it for the next `malloc`. RSS doesn't drop.

This is correct behaviour — asking the kernel for memory is expensive, so keeping a pool is the point — and it's the source of endless "my program has a leak" confusion. `malloc_trim(0)` forces a return where the layout permits it.

## How an allocator works
<!-- bite: 6da82bb8-256f-4a09-802b-39f83bbe94ae -->

The core problem: satisfy variable-sized requests from a pool, quickly, without wasting too much.

**Free lists.** Each free block carries a header (size, flags) and is linked into a list. `malloc` searches for a suitable block; `free` puts it back and **coalesces** with adjacent free blocks to fight fragmentation.

**Size classes / bins.** Searching one list is O(n), so allocators bin blocks by size — glibc has fastbins, tcache, smallbins, largebins, and unsorted. A request goes to the right bin and takes the first entry, which is O(1).

**Thread caches.** A global lock on every `malloc` destroys multithreaded performance. Modern allocators give each thread a private cache:

- **glibc**: `tcache` (per-thread, small sizes) plus multiple **arenas** — separate heaps that threads are assigned to
- **jemalloc / tcmalloc**: per-thread caches over per-CPU or per-arena structures

The trade is memory for speed. Per-thread caches mean the same total allocation is spread across more pools, so RSS is higher.

**A glibc detail worth knowing:** the number of arenas defaults to 8× the core count. On a 64-core machine that's 512 arenas, each potentially holding a 64MB heap — which is why a threaded C program can show surprising RSS. `MALLOC_ARENA_MAX=2` caps it, and is a standard container tuning.

## Fragmentation
<!-- bite: 550a04a9-f854-40e2-a92f-28c47f8c0025 -->

**External** — enough total free memory, no single block big enough:

```text
[used 1KB][free 2KB][used 1KB][free 2KB][used 1KB]
5KB free, but a 3KB request fails
```

**Internal** — the allocator rounds up. Request 100 bytes, get a 112-byte block plus a 16-byte header. Waste inside the allocation.

Fragmentation is **why RSS climbs in a long-running process that has no leak.** Every allocation is freed correctly, and the heap can't be shrunk because a live object sits near the top. It's the classic "we restart the service nightly" cause, and it's genuinely hard to fix in-place.

Mitigations: allocators with better placement (jemalloc is meaningfully better here), size-segregated pools, or arenas that free everything at once.

```bash
MALLOC_ARENA_MAX=2 ./prog          # fewer glibc arenas
LD_PRELOAD=/usr/lib/libjemalloc.so ./prog     # swap allocator without recompiling
```

That `LD_PRELOAD` swap is worth knowing — it's a one-line experiment that sometimes cuts RSS substantially, and it works because `malloc` is a dynamically-linked symbol. → [[os/14-boot-and-init|dynamic linking]]

## Which allocator
<!-- bite: dcf8964d-e2d8-48ff-b67d-f22c96380a62 -->

| | Character |
|---|---|
| **glibc malloc** (ptmalloc2) | the default. Fine; fragments more; many arenas |
| **jemalloc** | lower fragmentation, excellent multithreaded, great introspection. FreeBSD's default, Rust's old default |
| **tcmalloc** | Google's; very fast small allocations, good profiling |
| **mimalloc** | Microsoft's; small, fast, often the best on benchmarks now |
| **musl malloc** | tiny, simple, **noticeably slower under thread contention** |

That last one matters in practice: **Alpine-based containers use musl**, and a threaded, allocation-heavy service can be measurably slower there than on glibc. It's a real and frequently-missed cause of "the same binary is slower in this image".

## Allocation strategies that avoid the problem
<!-- bite: 724c61ed-9a26-4bab-879a-0da1cb76a80d -->

The fastest allocation is the one you don't make.

**Arena / bump allocator** — allocate by advancing a pointer; free everything at once:

```c
void *arena_alloc(Arena *a, size_t n) {
    n = (n + 15) & ~(size_t)15;                  // align
    if (a->used + n > a->cap) return NULL;
    void *p = a->base + a->used;
    a->used += n;
    return p;
}
```

Allocation is a pointer bump. There's no individual `free`, so **no fragmentation, no use-after-free, no double-free, no leaks** — you reset the arena. Ideal where lifetimes are naturally grouped: per request, per frame, per compilation unit. Compilers, game engines and web servers all use them.

**Pool allocator** — fixed-size blocks on a free list. O(1), zero fragmentation for that size class.

**Slab allocator** — the kernel's own approach: caches of pre-initialised objects of one type. `cat /proc/slabinfo`.

**Object pooling** — reuse instead of reallocating. `sync.Pool` in Go, `ObjectPool` in Java.

**Stack allocation** — free, automatic, and bounded. Prefer it when the size is known and modest. → [[languages/04-c/07-memory-management|C: Memory Management]]

## Managed runtimes
<!-- bite: aa708452-3a42-4764-b570-dbbebcf59438 -->

A garbage collector changes the allocation profile entirely:

**Bump allocation in a nursery.** Allocating in a generational GC is a pointer increment — *faster* than `malloc`. The cost moves to collection.

**Compaction.** A moving collector relocates live objects to eliminate fragmentation. That's something `malloc` fundamentally cannot do, because C pointers are raw addresses that would become invalid.

So the trade isn't "GC is slower" — it's:

| | Manual | GC |
|---|---|---|
| Allocation | ~20–50ns | ~1–5ns (bump) |
| Deallocation | explicit, immediate | deferred, batched |
| Fragmentation | permanent | fixed by compaction |
| Pauses | none | some (sub-ms in Go/ZGC) |
| Memory overhead | low | 2–5× headroom typical |

→ [[languages/01-java/02-jvm-and-concurrency/01-jvm-internals|JVM internals]] · [[languages/02-go/13-performance-and-runtime|Go's GC]]

## Huge pages for allocation
<!-- bite: 8bdef302-07fd-43f0-892a-c5cacaf06eb9 -->

```c
madvise(addr, len, MADV_HUGEPAGE);
mmap(..., MAP_HUGETLB, ...);          // explicit, from a preallocated pool
```

2MB pages reduce TLB pressure for large working sets — worth real percentages for databases and JVMs with big heaps. Explicit hugepages (`vm.nr_hugepages`) are predictable; transparent hugepages can stall you at allocation time while `khugepaged` compacts. → [[os/04-virtual-memory|Virtual Memory]]

## Debugging
<!-- bite: 932d9c05-0131-4fc2-9166-6178daae580c -->

```bash
valgrind --leak-check=full --show-leak-kinds=all ./prog
gcc -fsanitize=address ./prog                    # faster; also catches overflow, UAF
heaptrack ./prog && heaptrack_gui heaptrack.*    # allocation profiler — where and how much
MALLOC_CHECK_=3 ./prog                            # glibc's own consistency checks
jemalloc: MALLOC_CONF=prof:true,prof_prefix:jeprof ./prog
```

**`heaptrack` is the underused one.** Valgrind and ASan tell you about *bugs*; heaptrack tells you where your memory is *going*, which is the question when RSS is high and nothing is leaking.

For "is this a leak or fragmentation?": a leak grows without bound and the allocations are live; fragmentation plateaus at a higher-than-expected level with everything correctly freed. `malloc_stats()` or jemalloc's `stats.allocated` vs `stats.mapped` distinguishes them — a large gap between allocated and mapped is fragmentation.

---

## Check your understanding
<!-- bite: 81bea3e6-d53f-44b9-8b76-80337902e374 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3c429b49" -->
   A program allocates and frees a million 100-byte objects, and afterwards its RSS hasn't dropped. Is it leaking?

   - [ ] Yes, `free` must have failed
   - [x] Not necessarily; small frees go back to the allocator's free lists, not to the OS
   - [ ] Yes, RSS always drops after `free`
   - [ ] No, because RSS only counts the stack

   <details><summary>Answer</summary>

   Not necessarily. The allocator keeps freed small blocks for the next `malloc`, because asking the kernel is expensive. Blocks above the `mmap` threshold (128 KB by default in glibc) are returned at once. A real leak keeps growing; this plateaus.

   </details>

2. <!-- q: exact id="afda15cd" answer="128" -->
   In glibc, allocations above how many KB get their own `mmap` by default, and are returned to the OS as soon as they are freed?

   <details><summary>Answer</summary>

   128 KB (`M_MMAP_THRESHOLD`). Smaller ones come from the heap grown with `brk`.

   </details>

3. <!-- q: exact id="0d14b4b8" answer="512" -->
   glibc creates up to 8 arenas per core by default. How many arenas can a threaded program get on a 64-core machine?

   <details><summary>Answer</summary>

   512 (8 × 64), each able to hold its own heap. That's why a threaded C program can show a surprising RSS on a big machine. `MALLOC_ARENA_MAX=2` limits it.

   </details>

4. <!-- q: mcq id="6f6f9736" -->
   A heap has free blocks of 2 KB, 2 KB and 1 KB, with used blocks between them, and a 3 KB request fails. What kind of fragmentation is this?

   - [x] External
   - [ ] Internal
   - [ ] Neither; it's a leak
   - [ ] Stack overflow

   <details><summary>Answer</summary>

   External: 5 KB is free in total, but no single block is big enough. Internal fragmentation is the waste inside a block when a request is rounded up.

   </details>

5. <!-- q: open id="13559cf7" -->
   A web server allocates many small objects while handling each request, and they all die when the request ends. Why does an arena (bump) allocator suit this, and what bugs does it remove?

   <details><summary>Answer</summary>

   Every object shares the request's lifetime, so you can allocate by bumping a pointer and free everything at once by resetting the arena at the end of the request. There's no individual `free`, so there's no fragmentation, no use-after-free, no double-free and no leak within the request.

   </details>

6. <!-- q: mcq id="5a83727f" -->
   The same threaded, allocation-heavy service is noticeably slower in an Alpine container than in a Debian one. What is a likely cause?

   - [ ] Alpine has a slower kernel
   - [x] Alpine uses musl, whose malloc is much slower under thread contention than glibc's
   - [ ] Alpine has no page cache
   - [ ] Debian uses jemalloc by default

   <details><summary>Answer</summary>

   musl's allocator. Try a glibc-based image, or swap in jemalloc or mimalloc with `LD_PRELOAD`, and measure.

   </details>

## Related
<!-- bite: 34ba49b3-8e24-42d9-a3dc-1dd69ed9942c -->
- [[os/04-virtual-memory|Virtual Memory]] — where the pages come from
- [[languages/04-c/07-memory-management|C: Memory Management]] — the user-space view, and arenas
- [[languages/02-go/13-performance-and-runtime|Go: Performance]] — escape analysis and the GC
- [[os/index|OS course map]]

## About this lesson
<!-- bite: f5b7d4e3-b0c9-4491-8972-455a7abda886 -->

**Level:** Intermediate → Advanced. **Covers:** What `malloc` actually does, why freed memory doesn't return to the OS, and how fragmentation looks like a leak.
