---
id: d90623fe-bead-45c8-b5eb-674f9802b926
---

# Practice Exercises

**These exercises measure the ideas of computer architecture on your own machine: number formats, caches, branch prediction and performance.**

## What these exercises need
<!-- bite: 56e9a590-4c6e-40ef-8334-957c9cc5ab8d -->

What do you need? No hardware to buy and no lab: just a C compiler, `perf` and an afternoon.

**Setup:** a C compiler (`gcc` or `clang`) and, on Linux, `perf`:
```bash
sudo apt install linux-tools-common linux-tools-$(uname -r)   # Debian/Ubuntu
sudo dnf install perf                                          # Fedora
sudo sysctl kernel.perf_event_paranoid=1                       # allow user counters
```
No `perf`? Most exercises work with wall-clock timing alone; the ones that don't are marked.

**A warning that is itself the lesson: several of these fail to reproduce at `-O2`.** That isn't a broken exercise — modern compilers defeat the classic demonstrations, and finding out *how* teaches more than the original result. Solutions in [[computer-architecture/15-practice-exercises-solutions|note 15]].

## Know your machine first
<!-- bite: 7a2cada2-44ee-49cb-8c70-cffae5583b9c -->

**First, know your machine:**
```bash
lscpu | grep -E "Model name|^CPU\(s\)|cache"
```
Write down your L1d, L2 and L3 sizes. Several exercises need them.

## Part A — Representation and instructions (notes 02–04)
<!-- bite: 22cd156e-bca5-4f51-8e8a-429de5618bc4 -->

**1. Find the floating-point edges.**
In any language, print `0.1 + 0.2`, then find the largest integer `n` where `float(n) != float(n+1)` for a 64-bit double. Then compute `(2**53) + 1` as a float.
**Done when:** you can state how many significant decimal digits a double actually carries, and why the failure begins exactly where it does → [[computer-architecture/02-data-representation|note 02]].

**2. Overflow deliberately, three ways.**
In C, overflow a signed `int`, an `unsigned int`, and shift a value by more than its width. Compile at `-O0` and `-O2` and compare. Then compile with `-fsanitize=undefined`.
**Done when:** the sanitiser has reported something, and you can say which of the three is defined behaviour and which is UB → [[computer-architecture/02-data-representation|note 02]] · [[languages/04-c/index|C]].

**3. Read what the compiler actually emits.**
Take a five-line function and compile it at `-O0`, `-O1`, `-O2`, `-O3` (`gcc -S`, or use [godbolt.org](https://godbolt.org)). Diff the assembly. Then write a function whose entire body is optimised away.
**Done when:** you've watched a loop become a constant, and can point at the instruction that replaced it → [[computer-architecture/04-assembly|note 04]].

---

## Part B — The memory hierarchy (notes 09–10)
<!-- bite: f09d4600-6ef3-4d98-a7cb-c355c86bf44e -->

**4. Measure your own cache sizes.**
Walk an array of size *N* with a stride of 64 bytes, timing per-access latency, for *N* from 4 KB up to 64 MB. Plot latency against *N* on a log axis.
**Done when:** the plot has visible **steps**, and the positions of those steps match the L1/L2/L3 sizes you wrote down. **This is the single best exercise in this course** — you will have measured the memory hierarchy without being told it exists → [[computer-architecture/09-the-memory-hierarchy|note 09]].

**5. Make stride cost you.**
Sum every element of a large array. Then sum every 2nd, 4th, 8th, 16th, 32nd element, *normalising per element touched*.
**Done when:** you can explain why per-element cost rises until stride 16 (on 64-byte lines with 4-byte ints) and then stops rising → [[computer-architecture/10-caches-in-depth|note 10]].

**6. The 5× from reordering identical arithmetic.**
Write a 1024×1024 matrix multiply three ways: naive `ijk`, loop-interchanged `ikj`, and blocked (tile 64). Same arithmetic, same result. Time all three.
**Done when:** you have three timings and can explain the difference **purely in terms of access patterns**, without mentioning instruction count. Try N=512 as well — **the effect changes, and why is the point** → [[computer-architecture/10-caches-in-depth|note 10]].

---

## Part C — Speculation and parallelism (notes 07–08, 11–12)
<!-- bite: afeb2d72-ba03-4cd4-8dbc-a14e15ceb4b4 -->

**7. Reproduce the sorted-array result — and then fail to.**
The classic: sum only elements `>= 128` in a 32K array of random bytes, sorted vs unsorted. Compile at **`-O0`** and measure. Now compile the same code at **`-O2`** and measure again.
**Done when:** you have a large difference at `-O0` and **almost none at `-O2`**, and you have found the instruction in the `-O2` assembly that explains it. **This is the most instructive exercise here** → [[computer-architecture/08-branch-prediction-and-speculation|note 08]].

**8. Count the mispredictions.** *(needs `perf`)*
```bash
perf stat -e branches,branch-misses ./your_program
```
Run it on both the sorted and unsorted `-O0` versions.
**Done when:** the miss *rate* — not count — differs by roughly an order of magnitude, and you can relate it to the ~15–20 cycle penalty note 08 describes.

**9. Make a program faster by adding memory.**
Two threads each incrementing their own counter in a shared array: `counter[0]` and `counter[1]`. Time it. Now pad so each counter sits on its own 64-byte cache line. Time again.
**Done when:** the padded version is **substantially faster despite using more memory**, and you can name the phenomenon → [[computer-architecture/12-multicore-and-memory-models|note 12]].

**10. Break sequential consistency.** *(hard)*
Two threads: thread 1 sets `x=1` then reads `y`; thread 2 sets `y=1` then reads `x`. Run the pair millions of times, counting how often **both** read 0.
**Done when:** you have observed a non-zero count on x86, or explained why you didn't — then inserted a fence and watched it go to zero → [[computer-architecture/12-multicore-and-memory-models|note 12]].

---

## Part D — Method (note 13)
<!-- bite: d5dae9b7-c01e-4f18-8e37-a81d2097c4fb -->

**11. Get IPC on something you wrote.**
```bash
perf stat ./your_program
```
**Done when:** you can state your IPC, whether it's good for this workload, and **which counter you'd look at next** to find out why. IPC alone is not a verdict → [[computer-architecture/13-performance|note 13]].

**12. Predict, then measure, then be wrong.**
Before running exercise 6 or 9, **write down your predicted ratio.** Then measure.
**Done when:** you have a written prediction and a measurement side by side. **If you were within 20%, pick a harder experiment.** The habit this builds is the entire content of note 13 — the point is not to be right, it's to notice you weren't.

## Related
<!-- bite: 30bbf52b-49ba-4bbf-838d-4e800d3f4bc7 -->
- [[computer-architecture/15-practice-exercises-solutions|Solutions]] — with measured results
- [[computer-architecture/index|the course]]
- [[gpu-and-parallel-computing/08-practice-exercises|GPU exercises]] — the same method, other hardware

## About this lesson
<!-- bite: 64fca351-34ec-4cef-967f-8135dea3a7dd -->

**Level:** Intermediate → Advanced. **Covers:** Twelve experiments on the machine you're reading this on. **Every claim in this course is measurable in minutes, for free.**

*Source: [reference] — built from this course's own "what would close the gap" list. Results in note 15 measured Aug 2026.*
