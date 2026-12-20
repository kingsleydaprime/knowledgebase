---
id: f61eb927-6e1d-4084-aee1-9780ac020d63
---

# RTOS Tasks, Scheduling and Queues

**In an RTOS each job is a task with its own stack, priority and state; the scheduler picks which ready task runs, by fixed priority (rate-monotonic) or by nearest deadline (EDF), and tasks share data safely through semaphores, mutexes and message queues.**

## Before you start
<!-- bite: 1257fcb5-73fd-4701-b17d-c30c910e1fdf -->

You should have read [[embedded/21-the-super-loop-and-the-rtos|21 — The Super Loop and the RTOS]]. [[os/06-concurrency-primitives|Concurrency Primitives]] covers locks and semaphores for general operating systems.

After this lesson you will be able to:

1. describe a task, its control block (TCB) and its states;
2. explain pre-emptive priority, round-robin, cooperative, rate-monotonic and EDF scheduling, and what a context switch does;
3. test a set of periodic tasks with the utilisation bound, and draw its schedule;
4. use semaphores and mutexes, and explain priority inversion and deadlock;
5. explain how message queues decouple tasks.

## What a task is
<!-- bite: 35d358e7-573c-4959-b0a8-24b604371917 -->

A **task** (or thread) is one job of the firmware written as its own endless loop, as if it had the processor to itself: "read the sensor every 100 ms", "update the display", "send data when asked". The RTOS keeps, for each task, a **task control block** (TCB):

- the task's ID and **state**;
- its **type** (hard or soft deadline) and **priority**;
- a pointer to its saved **context** (registers) and its **stack pointer**;
- links to the next task in the scheduler's lists.

This lesson follows a task through its states, then schedules several tasks with deadlines, then shows how tasks share data without corrupting it.

## Think of it like this
<!-- bite: 6ff0b116-f255-4584-a155-a9b907b3658f -->

Tasks are patients in a clinic with one doctor. Each patient has a card (the TCB) with their name, how urgent they are and where the consultation stopped. Patients are **waiting** (ready), **with the doctor** (running), or **away for a test** (blocked) until the result comes back.

The receptionist (the scheduler) always sends in the most urgent waiting patient, and if an emergency walks in, the doctor stops mid-consultation, writes on the card where they were, and sees the emergency. Where it stops matching: the doctor here switches patients in microseconds, thousands of times a second.

## Task states
<!-- bite: 781620b9-0384-4139-a918-1df8372694b4 -->

- **Ready:** able to run, waiting for the CPU.
- **Running:** has the CPU. On one core, only one task at a time.
- **Blocked** (waiting): waiting for an event, a delay to end, a message, or a resource held by another task. It uses no CPU.
- **Created** and **terminated** (or deleted) at the start and end of its life.

## Seeing the task states
<!-- bite: 9f7ddf05-8e34-4f5b-8b21-36a5ae6ffaf8 -->

![Task-state diagram: Created leads to Ready; the scheduler dispatches the highest-priority Ready task to Running; a Running task that is pre-empted or uses up its time slice goes back to Ready; a Running task that waits for a delay, queue or semaphore becomes Blocked; when the event comes, Blocked goes to Ready; Running can also go to Terminated.](images/ssg434-task-states.svg)

A blocked task never goes straight to Running; it becomes Ready and waits for the scheduler.

## Scheduling and the context switch
<!-- bite: 9ebbefa0-6533-45b1-bed4-4d7782a5604f -->

- **Pre-emptive priority:** the highest-priority ready task always runs; when a higher one becomes ready it pre-empts the running one at once.
- **Round-robin time slicing:** tasks of **equal** priority take turns, one time slice (a few ticks) each.
- **Cooperative:** a task runs until it yields.
- **Rate-monotonic (RM):** a fixed-priority rule for periodic tasks: **the shorter the period, the higher the priority**.
- **Earliest deadline first (EDF):** a dynamic rule: at every moment run the ready task whose deadline is nearest.

A **context switch** saves the running task's registers and stack pointer into its TCB and loads the next task's, so it carries on exactly where it stopped.

## The utilisation test
<!-- bite: 79e29462-a12a-4944-b87f-03050c5b9fbc -->

A periodic task $i$ needs $C_i$ of CPU time every period $T_i$ (its deadline is the end of the period). The fraction of the CPU it uses is $C_i/T_i$, and the total **utilisation** of $n$ tasks is $U = \sum_{i=1}^{n} C_i/T_i$.

- **RM** is guaranteed to meet every deadline if $U \le n(2^{1/n} - 1)$: 1 for one task, 0.828 for two, 0.780 for three, falling towards $\ln 2 \approx 0.693$. Above the bound RM may or may not work; draw the schedule to find out.
- **EDF** meets every deadline if and only if $U \le 1$: it can use the whole CPU.

## Worked example 1: rate-monotonic
<!-- bite: c861d6ae-87b4-4dc7-b40c-e3ab373b2138 -->

**What we know:** three tasks, $(C, T)$ in ms: T1 $(1, 4)$, T2 $(2, 6)$, T3 $(2, 12)$.

**What we want:** whether RM meets every deadline, and the schedule.

**Put in the values:** $U = 1/4 + 2/6 + 2/12 = 0.25 + 0.333 + 0.167 = 0.75$. The bound for $n = 3$ is $3(2^{1/3} - 1) = 0.780$. $0.75 \le 0.780$, so RM is guaranteed. Priorities by period: T1 highest, then T2, then T3.

**The schedule over 0 to 12 ms:** T1 runs 0–1; T2 1–3; T3 3–4; T1 4–5 (it pre-empts T3, released at 4); T3 5–6; T2 6–8; T1 8–9; idle 9–12. Every job finishes before its next release.

## Seeing the schedule
<!-- bite: 47e22397-df85-4e61-a3f8-769b8ef3e04b -->

![Rate-monotonic timeline over 12 ms for T1 (C=1, T=4), T2 (C=2, T=6) and T3 (C=2, T=12): T1 runs at 0, 4 and 8; T2 at 1–3 and 6–8; T3 at 3–4 and 5–6; the CPU is idle from 9 to 12. U = 0.75 is below the bound 0.780.](images/ssg434-rm.svg)

## Worked example 2: when only EDF works
<!-- bite: d4a4636d-cd5d-4216-8ef5-18a215f25448 -->

**What we know:** T1 $(1, 4)$, T2 $(2, 5)$, T3 $(2, 6)$.

**Put in the values:** $U = 0.25 + 0.4 + 0.333 = 0.983$. That is above the RM bound of 0.780, so RM is not guaranteed; simulating it, T3 (lowest priority) has had only 1 ms of its 2 ms when its deadline arrives at 6 ms, so **RM misses**. $U \le 1$, so **EDF meets every deadline**: running whichever job's deadline is nearest gives T3 its second millisecond before 6 ms.

## Semaphores
<!-- bite: 21660de3-94d8-45d2-b926-c759c409c95c -->

A **critical section** is code that uses a shared resource (a variable, the UART, an SD card) and must not be run by two tasks at once. A **semaphore** (Dijkstra) is a counter with two operations:

- **wait** (P, take): if the count is above 0, decrease it and go on; if it is 0, **block** until it is not;
- **signal** (V, give): increase the count and wake a waiting task.

A **binary** semaphore counts 0 or 1 (one resource, or "an event happened"); a **counting** semaphore counts several identical resources.

**The restaurant:** a restaurant has 3 free tables, count = 3. Diners A, B and C arrive: each takes a table, count 2, 1, 0. Diner D arrives, finds 0 and waits (blocked). A leaves (signal): the count would go to 1, but D is waiting, so D is seated and the count stays 0.

## Mutexes and priority inversion
<!-- bite: 8b1befa7-4982-44d7-95f6-01f4b6ecadd4 -->

A **mutex** (mutual-exclusion lock) is like a binary semaphore with an **owner**: only the task that locked it may unlock it.

**Priority inversion:** a low-priority task L holds a mutex; high-priority H needs it and blocks; a medium task M, which needs nothing, pre-empts L and runs for a long time. H, the most urgent task, now waits for M, a less urgent one.

**The cure, priority inheritance:** while L holds a mutex that H wants, L temporarily runs at H's priority, so M cannot pre-empt it; L finishes the critical section quickly, unlocks, and drops back. RTOS mutexes do this; plain semaphores do not, which is the main reason to use a mutex for a shared resource.

## Deadlock
<!-- bite: 62e92c0d-64ee-4d29-ae0d-a48cdcf94313 -->

**Deadlock** is two or more tasks each waiting for a resource another holds, so none can go on. It needs all four conditions at once:

1. **mutual exclusion:** a resource is used by one task at a time;
2. **hold and wait:** a task holds one resource while waiting for another;
3. **no pre-emption:** a resource cannot be taken away from its holder;
4. **circular wait:** A waits for B's resource while B waits for A's.

Break any one: take locks in a **fixed global order** (no circle), take all at once, or wait with a **timeout** and release on failure.

## Message queues
<!-- bite: 3f64aa4f-9568-40c3-aa0c-e83125a8a1d2 -->

A **message queue** is a buffer of fixed-size messages owned by the RTOS: one task sends (puts a reading in), another receives (blocks until a message arrives). Queues:

- **decouple** producer and consumer: neither needs to know when the other runs, or how fast;
- make requests **asynchronous**: the sender carries on without waiting;
- **isolate faults**: if one consumer stops, the producer and other consumers carry on;
- pass data **safely**, because the RTOS copies each message under its own protection.

A **mailbox** is a queue of one message. Also used: event flags, pipes and shared memory protected by a mutex.

## FreeRTOS in brief
<!-- bite: 8a42d2b4-0ccf-4804-8588-a779672c2954 -->

**Fragment (FreeRTOS on an ESP32; not run here):**

```c
QueueHandle_t q = xQueueCreate(10, sizeof(float));     /* room for 10 readings */

void sensor_task(void *arg) {                          /* producer, priority 2 */
    for (;;) {
        float t = read_temperature();
        xQueueSend(q, &t, 0);                          /* do not block if full */
        vTaskDelay(pdMS_TO_TICKS(100));                /* blocked for 100 ms */
    }
}
void display_task(void *arg) {                         /* consumer, priority 1 */
    float t;
    for (;;) {
        if (xQueueReceive(q, &t, portMAX_DELAY))       /* blocked until a reading */
            show(t);
    }
}
```

`vTaskDelay` blocks the task (no CPU used). The tasks are started with `xTaskCreatePinnedToCore(sensor_task, "sensor", 2048, NULL, 2, NULL, 1)`, which fixes a task to core 0 or 1 of the ESP32's two cores. A task that never blocks starves lower ones and trips the **task watchdog**.

## Your turn: test a task set
<!-- bite: 30868379-879d-47c3-bda2-8b5b969e8dd9 -->

Tasks $(C, T)$ in ms: $(1, 5)$, $(1, 10)$, $(3, 15)$. Is the set guaranteed under RM?

<details><summary>Check</summary>

$U = 1/5 + 1/10 + 3/15 = 0.2 + 0.1 + 0.2 = 0.5$. The bound for three tasks is 0.780; $0.5 \le 0.780$, so RM is guaranteed (and so is EDF).

</details>

## Common pitfalls
<!-- bite: 98837f33-e9de-4edb-a2ed-53812a95e88c -->

1. **Reading the RM bound as a limit.** Above the bound RM *may* still work; the bound only guarantees it below.
2. **Blocked goes straight to Running.** It goes to Ready first, and runs only when it is the highest-priority ready task.
3. **A semaphore for mutual exclusion in a priority system.** Use a mutex, which has priority inheritance.
4. **Taking locks in different orders in different tasks.** That is how circular wait, and deadlock, begin.
5. **Busy-waiting in a task.** `while (!flag);` keeps the CPU from lower tasks; block on a semaphore or queue instead.

## Check your understanding
<!-- bite: a0e32b5d-8eb1-47b8-9d16-68f5dfa085a2 -->

1. <!-- q: mcq id="30937dab-d915-4072-a719-faffd9bcf6f7" -->
   Under rate-monotonic scheduling, which task gets the highest priority?

   - [ ] the one with the longest run time
   - [x] the one with the shortest period
   - [ ] the one created first
   - [ ] the one with the nearest deadline at this moment

   <details><summary>Answer</summary>

   RM gives fixed priorities by period, shortest first. "Nearest deadline now" is EDF.

   </details>

2. <!-- q: mcq id="0a13f520-5eb1-48e3-b26b-6e8dc7448f79" -->
   What is priority inversion?

   - [ ] a low-priority task is never scheduled
   - [x] a high-priority task waits for a lower-priority one that holds a resource, while a medium task runs
   - [ ] two tasks wait for each other forever
   - [ ] the scheduler reverses all priorities

   <details><summary>Answer</summary>

   H waits on L's lock while M pre-empts L. Priority inheritance fixes it. Waiting forever for each other is deadlock.

   </details>

3. <!-- q: open id="8138abeb-7fc4-4426-bbf9-d4f339752798" -->
   Name the four conditions for deadlock and one way to prevent it.

   <details><summary>Answer</summary>

   Mutual exclusion, hold and wait, no pre-emption, circular wait; all four must hold together. Prevent it by breaking one, for example by having every task take locks in the same fixed order (no circular wait), or by waiting with a timeout and releasing what is held.

   </details>

## Before moving on
<!-- bite: a495a8da-e059-436a-bc1b-e8ac94979263 -->

You can describe tasks and their states, test and draw schedules, and share data with semaphores, mutexes and queues. **Next:** [[embedded/23-memory-on-a-small-chip|23 — Memory on a Small Chip]].

## Related
<!-- bite: f4fc45f2-f767-455d-925a-3a92bf43200c -->

- [[os/03-scheduling|Scheduling]]: scheduling in general-purpose operating systems
- [[os/06-concurrency-primitives|Concurrency Primitives]]: semaphores, mutexes and deadlock in more depth
- [[embedded/ssg-434-question-bank|SSG 434 question bank]]: the RTOS and multitasking questions

## About this lesson
<!-- bite: c3d6fe9f-af8d-4364-986e-fc14965d2f90 -->

**Level:** Intermediate. **Covers:** tasks and the TCB, task states, pre-emptive, round-robin, cooperative, rate-monotonic and EDF scheduling, context switching, the utilisation test with schedules, semaphores, mutexes and priority inversion, deadlock, message queues and FreeRTOS. **Sources:** the SSG 434 class notes (RTOS unit) and lab experiment 16. The schedules are simulated, and every number and the pictures come from `scripts/diagrams/embedded_ssg434.py`. Planned on 2026-12-17 in this subject's first lesson list.
