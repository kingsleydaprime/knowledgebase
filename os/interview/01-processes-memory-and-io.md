---
id: 7fb1fe5a-9491-4ebc-8c45-70e5b999e32c
kind: interview-bank
---

# OS Interview Questions: Processes, Memory and I/O

These questions check whether your picture of a running program stops at the language runtime or goes below it, into the operating system. Nobody asks you to write a scheduler. They ask what a context switch costs or what happens on a page fault, and listen for the layer underneath.

## Processes and memory

### Process versus thread, and the cost of a context switch
<!-- q: interview id="450f98ee" level="intermediate" hot="2" -->

What's the difference between a process and a thread, and what does a context switch actually cost?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A process has its own virtual address space, file descriptor table and permissions; a thread shares all of those with the other threads in its process and owns only its stack, registers and program counter.
- On Linux both are "tasks" to the scheduler, and `clone()` flags decide what is shared, so the line is softer than textbooks suggest.
- Switching between threads of one process costs a register save and restore plus scheduler bookkeeping, about 1 to 2 microseconds.
- Switching between processes adds a page-table switch, which throws away TLB entries.
- The hidden cost is bigger than the switch itself: the new process starts with a cold TLB and cold caches and runs slowly for a while, and microbenchmarks don't show this.

**Follow-up:** If a context switch costs only a few microseconds, why do low-latency systems go out of their way to avoid one?

**Detail worth adding:** When the latency budget is below a microsecond, a few microseconds is an eternity, and the cold-cache cost comes on top. That is the whole case for busy-spinning instead of blocking, for lock-free data structures, and for pinning a thread to one core so its cache stays warm.

**Revise:** [[os/02-processes-and-threads|Processes and Threads]], [[os/03-scheduling|Scheduling]].

</details>

### Virtual memory and page faults
<!-- q: interview id="17f75870" level="intermediate" hot="2" -->

Explain virtual memory. What happens on a page fault?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Every process sees its own flat address space, and the MMU translates virtual addresses to physical ones through page tables, cached in the TLB.
- This gives isolation (a process can't address another's memory), sharing (one physical copy of a shared library) and lets the OS move pages freely.
- A minor fault is a page already in memory but not yet mapped in this process, such as the first touch of freshly allocated memory; it is cheap, with no disk access.
- A major fault needs the page read from disk (swap or a memory-mapped file), so the process blocks on I/O and it is expensive.
- An invalid address with nothing behind it ends in `SIGSEGV`.

**Follow-up:** When you call `malloc` for 1 GB, how much physical memory do you get straight away?

**Detail worth adding:** Almost none. `malloc` reserves virtual address space; physical pages arrive one by one on first touch, through minor faults. That is why a process's virtual size (VSZ) can be far above its resident size (RSS), why Linux can overcommit (and why the OOM killer exists), and why low-latency programs touch big buffers once at startup ("pre-faulting") so the faults don't land at an unpredictable moment later.

**Revise:** [[os/04-virtual-memory|Virtual Memory]], [[os/05-memory-allocation|Memory Allocation]].

</details>

### What a system call costs
<!-- q: interview id="e3aedd4d" level="intermediate" hot="2" -->

What is a system call, and why is it expensive?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A system call is a controlled jump from user mode into kernel mode: the CPU raises its privilege level, the kernel checks the arguments (it can't trust user pointers), does the work and returns.
- The mode switch itself is fairly cheap with the `syscall` and `sysret` instructions, around 100 nanoseconds.
- The real cost is indirect: it disturbs caches and branch predictors and may trigger a reschedule.
- Since the Spectre and Meltdown fixes (KPTI), a system call also switches page tables, which made syscall-heavy programs noticeably slower again.

**Follow-up:** If system calls are expensive, how do modern I/O interfaces reduce how many you make?

**Detail worth adding:** By batching. The path runs `select` → `epoll` → `io_uring`: `epoll` stops you re-sending the whole list of descriptors each time, and `io_uring` lets you submit many operations through a ring buffer shared with the kernel, so in steady state there is no system call at all. It is also a good example of a security fix changing performance trade-offs.

**Revise:** [[os/11-syscalls-interrupts-and-the-abi|Syscalls, Interrupts and the ABI]], [[networking/09-sockets-and-the-network-api|Sockets and the Network API]].

</details>

### The page cache and "no free memory"
<!-- q: interview id="9051ae75" level="intermediate" hot="1" -->

What's the page cache, and why does `free` show almost no free memory on a healthy Linux box?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The kernel keeps file contents in otherwise unused RAM, so a read that hits the cache never touches the disk.
- Writes go to the cache and are flushed later, so "the write returned" doesn't mean "the data is safe on disk"; that is what `fsync` is for.
- Cache memory shows as used but can be reclaimed instantly, so you read the `available` column, not `free`: free RAM is wasted RAM.
- Databases often bypass it with `O_DIRECT`, because they know their own access pattern better than the kernel's LRU does.

**Follow-up:** How can the page cache get a container OOM-killed?

**Detail worth adding:** Page cache counts against the container's cgroup memory limit, so an app that reads a lot of files can hit its limit with cache it never asked for. It is a confusing production failure. A related story is Postgres's 2018 "fsyncgate": a failed `fsync` could be reported once and then forgotten, so the data was never written and nobody knew.

**Revise:** [[os/07-filesystems-and-storage|Filesystems and Storage]], [[os/13-isolation-and-containers|Isolation and Containers]].

</details>

## Scheduling and concurrency

### How the scheduler picks what runs next
<!-- q: interview id="8625cc1b" level="intermediate" hot="1" -->

How does the Linux scheduler decide what runs next?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- CFS, the Completely Fair Scheduler, tracks each task's virtual runtime and always runs the one with the lowest, weighted by nice value.
- Tasks sit in a red-black tree, so picking the next one is $O(\log n)$.
- Newer kernels replace CFS with EEVDF, which is fairer about latency.
- Real-time classes (`SCHED_FIFO`, `SCHED_RR`) preempt every normal task; they are used in trading and audio, and a spinning real-time thread can starve the whole machine.
- For latency work: pin threads with `taskset` or `isolcpus` to keep caches warm, and keep memory on the same NUMA node as the thread.

**Follow-up:** A Kubernetes pod shows low average CPU but bad latency spikes. What's a likely scheduler cause?

**Detail worth adding:** CPU limits are enforced by cgroup throttling inside a 100 ms period. A bursty app uses its whole quota early in the period and then waits, throttled, for the rest of it, while its average CPU still looks low. It is one of the most common misdiagnosed container performance problems; the throttling counters (`nr_throttled`) show it.

**Revise:** [[os/03-scheduling|Scheduling]], [[os/13-isolation-and-containers|Isolation and Containers]].

</details>

### Deadlock and how to prevent it
<!-- q: interview id="5ac882c3" level="intermediate" hot="2" -->

What is a deadlock, and how do you prevent one?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Coffman's four conditions must all hold: mutual exclusion, hold-and-wait, no preemption and circular wait; break any one and deadlock can't happen.
- In practice you break circular wait with a global lock order: always take locks in the same order, for example by ID.
- Other options: `tryLock` with a timeout and back-off (breaks hold-and-wait), one coarse lock instead of several, or no shared mutable state at all (message passing, immutable data).
- It is told apart from its neighbours: livelock (busy but no progress), starvation (one thread never wins) and priority inversion.
- It is diagnosed with a thread dump; the JVM even prints "Found one Java-level deadlock" with the cycle.

**Follow-up:** What is priority inversion, and how is it fixed?

**Detail worth adding:** A low-priority thread holds a lock a high-priority thread needs, and a medium-priority thread preempts the low one, so the high-priority thread waits indefinitely. It famously froze the Mars Pathfinder lander. The fix is priority inheritance: while the low-priority thread holds the lock, it runs at the waiting thread's priority.

**Revise:** [[os/06-concurrency-primitives|Concurrency Primitives]].

</details>

## I/O and programs

### Blocking, non-blocking and async I/O
<!-- q: interview id="7d6f6561" level="intermediate" hot="1" -->

Explain the difference between blocking, non-blocking and async I/O.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Blocking: the thread sleeps until the operation finishes; it is simple, but you need one thread per concurrent operation.
- Non-blocking: the call returns at once with "would block", and you wait for readiness with `epoll`, so one thread can serve many descriptors as long as it never blocks.
- Async (completion-based): you submit the operation and are told when it is done, as with `io_uring` on Linux or IOCP on Windows.
- The key difference is readiness versus completion: `epoll` says "you can read now", and you still do the read; `io_uring` does the read and hands you the result.

**Follow-up:** Why did `epoll` never really work for regular files?

**Detail worth adding:** A regular file always counts as "ready", so readiness tells you nothing and the read can still block on the disk. Completion-based interfaces like `io_uring` finally fixed async file I/O on Linux. One layer up, goroutines and Java's virtual threads give you blocking-style code running on non-blocking execution: the programming model and the execution model don't have to match.

**Revise:** [[os/10-io-models|I/O Models]], [[languages/01-java/02-jvm-and-concurrency/03-virtual-threads|Virtual Threads]].

</details>

### What happens when a program starts
<!-- q: interview id="1e14b5c8" level="intermediate" hot="1" -->

What actually happens when a program starts on Linux?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `fork()` copies the current process using copy-on-write, so pages are shared until one side writes, which keeps fork cheap.
- `exec()` then replaces the process image with the new program.
- The kernel maps the ELF segments and loads the dynamic linker, which resolves shared libraries and relocations, lazily by default through the PLT and GOT (so the first call to a library function is slower).
- Control passes to `_start`, then runtime start-up, then `main`.

**Follow-up:** Why split it into two calls, `fork` and `exec`, instead of one "start this program" call?

**Detail worth adding:** Between the two calls you are in the child process before the new program exists, so you can set up redirections, close descriptors and drop privileges. That is exactly how a shell builds pipes and `>` redirection. When you don't need that gap, `posix_spawn` or `vfork` avoid copying a large address space.

**Revise:** [[os/02-processes-and-threads|Processes and Threads]], [[os/11-syscalls-interrupts-and-the-abi|Syscalls, Interrupts and the ABI]].

</details>

### LD_PRELOAD and dynamic linking
<!-- q: interview id="0dbc5f5b" level="advanced" hot="0" -->

Why is `LD_PRELOAD` interesting, and what does it tell you about dynamic linking?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `LD_PRELOAD` loads a library before all others, so its symbols win, and you can replace `malloc`, `open` or any libc function without recompiling.
- Legitimate uses: profilers, other allocators (jemalloc, tcmalloc), `fakeroot`, network shims and debugging tools.
- It is also a classic attacker technique for persistence and privilege escalation, which is why it is ignored for setuid programs.
- It shows that symbol resolution is a name lookup at run time, not a binding fixed at compile time.

**Follow-up:** What do you gain and lose by linking statically instead?

**Detail worth adding:** The same run-time lookup is what lets you update a shared library without relinking, what makes interposition possible, and what causes "wrong library version" dependency hell. Static linking gives all that up for a bigger but self-contained, predictable binary, which is why Go links statically by default and why distroless container images work.

**Revise:** [[os/11-syscalls-interrupts-and-the-abi|Syscalls, Interrupts and the ABI]].

</details>

### What "everything is a file" buys you
<!-- q: interview id="d2ddf573" level="intermediate" hot="2" -->

Unix says "everything is a file". What does that actually buy you?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Files, pipes, sockets, devices and even kernel state (`/proc`, `/sys`) are all used through file descriptors with the same small API: `read`, `write`, `close`, `epoll`.
- One event loop can wait on network I/O, timers (`timerfd`) and signals (`signalfd`) in a single `epoll` call.
- Shell pipes and redirection work the same for every program ever written.
- A tool that reads standard input works on a file, a socket or another program's output without knowing the difference.

**Follow-up:** Where does that abstraction leak?

**Detail worth adding:** A descriptor doesn't tell you message boundaries (TCP is a byte stream), a successful `write` doesn't mean delivery, regular files are always "ready" so `epoll` is useless on them, and `open()` on a network filesystem can block for minutes where a local one never would. The same interface hides very different failure modes, and that is where the hard bugs live.

**Revise:** [[os/10-io-models|I/O Models]], [[os/12-signals-and-ipc|Signals and IPC]], [[networking/09-sockets-and-the-network-api|Sockets and the Network API]].

</details>
