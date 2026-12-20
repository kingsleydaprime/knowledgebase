---
id: 587d3cec-55af-4f2b-9f2a-af6fda7cd974
---

# The Super Loop and the RTOS

**Small firmware runs as a super loop, one `while (1)` that calls each job in turn forever; when jobs with different deadlines and priorities outgrow the loop, a real-time operating system (RTOS) splits them into tasks and decides, predictably, which runs when.**

## Before you start
<!-- bite: c59cf5c5-76c2-4fd0-a932-e9981d82b443 -->

You should have read [[embedded/20-state-machines-and-event-driven-firmware|20 — State Machines and Event-Driven Firmware]] and [[embedded/15-interrupts-1|15 — Interrupts 1]]. [[os/01-what-an-os-is|What an OS Is]] covers operating systems in general.

After this lesson you will be able to:

1. write a super loop for a simple controller, such as a central-heating system;
2. state the strengths and weaknesses of super loops, and work out how long an event can wait;
3. say what an operating system does, and compare monolithic and microkernels;
4. explain how an RTOS differs from a general-purpose OS;
5. compare cooperative and pre-emptive multitasking.

## What the super loop and the RTOS are
<!-- bite: 67d8db9f-f362-4cb1-8870-28eb1aa89bd7 -->

A **super loop** is the simplest firmware structure: after start-up, the program enters `while (1)` and calls each job (read inputs, compute, drive outputs) in a fixed order, forever. It is needed because there is **no operating system to return to**: if `main()` ended, the processor would run off into empty memory.

A **real-time operating system** is a small kernel that runs several **tasks**, each with a priority, and switches between them so that every deadline is met. This lesson starts from the super loop, shows where it runs out, and compares the two ways an RTOS can share the CPU.

## Think of it like this
<!-- bite: cbc7adc0-9ee8-4b78-9c49-9da2d52eab90 -->

A super loop is one cook working down a fixed list again and again: stir the soup, check the oven, chop onions, wash a pan, back to the top. Fine while the list is short. If the phone rings while the cook is washing up, it waits until "answer phone" comes round on the list.

An RTOS is a kitchen with a head chef. Each job is given to a cook with a rank; when something urgent happens, the head chef pulls the senior cook off what they are doing. Where it stops matching: there is still only one processor, so the "cooks" take turns very fast; they do not really work at the same time.

## The super loop
<!-- bite: 0ed7922f-d750-4526-b927-4d012f9fa001 -->

```c
void main(void) {
    init();              /* set up clocks, pins, peripherals once */
    while (1) {          /* the super loop: never exits */
        read_inputs();
        process();
        write_outputs();
    }
}
```

**Strengths:**

- simple to write, read and debug;
- small: no operating-system code or memory;
- portable: plain C that runs on any microcontroller;
- no task switching, so no shared-data races between tasks.

## Where the super loop falls short
<!-- bite: 21ddefa6-6f1b-442e-9dbe-a13693a44083 -->

**Weaknesses:**

- **timing is imprecise:** the loop's period changes when a job takes longer;
- **slow response:** an event waits until its check comes round, up to a whole loop;
- **wasted power:** the CPU is busy all the time, even when nothing changes;
- **hard to mix rates and priorities:** a job needed every 1 ms and one needed every second share one loop.

Interrupts patch the second weakness: an ISR catches the event at once and sets a flag the loop handles.

## Worked example: a central-heating controller
<!-- bite: b4f3aa75-456d-40b1-a620-2cf24cac4629 -->

**The question (2020/21, Q3c):** a controller reads the desired temperature from a dial and the room temperature from a sensor, and switches a gas boiler. Write a super loop in C.

**Fragment (C; not run here):**

```c
void main(void) {
    C_HEAT_Init();                          /* set up the sensor, dial and boiler I/O */
    while (1) {                             /* super loop */
        C_HEAT_Get_Required_Temperature();  /* read the dial (ADC channel 0) */
        C_HEAT_Get_Actual_Temperature();    /* read the sensor (ADC channel 1) */
        C_HEAT_Control_Boiler();            /* boiler on if actual < required, else off */
    }
}
```

**The decisions:** one function per job keeps the loop readable; `Control_Boiler` should use a small **hysteresis** (on below the setting minus 0.5 °C, off above the setting plus 0.5 °C) so the boiler is not switched on and off every pass.

## Seeing how long an event waits
<!-- bite: 57b6a405-f536-46bd-91ab-2db59d636309 -->

![The central-heating loop as code: read_dial 1 ms, read_sensor 2 ms, control_boiler 1 ms, update_display 6 ms, 10 ms a round. Beside it a timeline of one round; the dial is turned at 1.3 ms, just after it was read, so the change is not seen until the next round, up to 10 ms later.](images/ssg434-superloop.svg)

**Worked:** the jobs take $1 + 2 + 1 + 6 = 10$ ms, so the loop runs 100 times a second. An event just after its check waits almost a full round, about 10 ms, to be seen. For a heating system that is fine; for a motor that must react in 50 µs it is not.

## What an operating system does
<!-- bite: a3ec10bb-28dc-4dd3-ac27-f9da557b7ba9 -->

An operating system manages the machine for the programs on it:

- **process (task) management:** creating, scheduling and ending tasks;
- **memory management:** giving memory to tasks and protecting it;
- **file system:** storing data as named files;
- **I/O and device management:** drivers for every device;
- **protection:** stopping one task from damaging another;
- **communication and synchronisation** between tasks.

**Kernel types.** A **monolithic** kernel runs all these services in one privileged program: fast, but one faulty driver can crash everything (Linux). A **microkernel** keeps only scheduling, communication and basic memory management in the kernel and runs the rest as separate servers: more robust and modular, but slower because services talk by messages (QNX). Apple's XNU is a hybrid.

## RTOS against general-purpose OS
<!-- bite: 37bb8653-9222-4f93-9590-97f7089ee2fe -->

| | RTOS | General-purpose OS |
| :--- | :--- | :--- |
| Aim | every deadline met, predictably | best average speed and fairness |
| Response time | **deterministic**, bounded | varies; no guarantee |
| Scheduling | priority-based, pre-emptive | fair sharing, time slices |
| Size | kilobytes | gigabytes |
| Interrupt latency and context switch | small and fixed | larger, varies |
| Services | tasks, timers, queues, semaphores | files, networking, GUI, users |
| Examples | FreeRTOS, VxWorks, Zephyr, QNX | Windows, macOS, desktop Linux |

A **hard RTOS** guarantees every deadline (VxWorks in aircraft); a **soft RTOS** meets them almost always.

**What a real-time kernel provides:** task management and scheduling, task synchronisation, error and exception handling, fast and deterministic memory allocation, low-latency interrupt handling, and time management (a regular **system tick**, for example every 1 ms, that drives delays and time slices).

## Cooperative against pre-emptive multitasking
<!-- bite: c50e263d-2f2a-41fb-920c-69915be1601f -->

**Cooperative** (non-pre-emptive) multitasking: each task runs until it **gives up** the CPU itself, by finishing or calling `yield()`. The scheduler only chooses who goes next.

**Pre-emptive** multitasking: the scheduler can **stop** a running task at any moment, on a timer tick or when a higher-priority task becomes ready, save its context and switch.

| | Cooperative | Pre-emptive |
| :--- | :--- | :--- |
| Who decides when to switch | the running task | the scheduler |
| Responsiveness | poor: an urgent task waits for the current one to yield | good: a high-priority task runs at once |
| One slow or stuck task | blocks every other task | is pre-empted; others carry on |
| Overhead | low: few switches, one stack can do | more: context switches, a stack per task |
| Shared data | safe: switches only at known points | needs mutexes and semaphores; risk of races, priority inversion, deadlock |
| CPU use | can be wasted if a task holds on too long | shared by priority |

A super loop is cooperative multitasking at its simplest.

## Your turn: will the loop do?
<!-- bite: 68ea95a2-e133-43e5-94f0-55f63f75dab3 -->

A super loop takes 40 ms a round. A safety cut-out must switch off a heater within 20 ms of an over-temperature switch closing. Can the loop do it, and if not, what would you change?

<details><summary>Check</summary>

No: in the worst case the switch closes just after it was read and waits about 40 ms. Connect the switch to an **interrupt** pin and turn the heater off in the ISR (a few microseconds), or shorten the loop below 20 ms, or move to an RTOS with the cut-out as the highest-priority task.

</details>

## Common pitfalls
<!-- bite: 2e5af6f5-0c18-4a66-a757-108abef8406c -->

1. **Saying a super loop "has no timing".** It has timing, just imprecise: the round time is the sum of the jobs, and it changes.
2. **"Real-time means fast."** An RTOS is about **predictable** worst-case response, not raw speed.
3. **Calling cooperative multitasking unsafe.** It avoids most shared-data races; its problem is responsiveness.
4. **Blocking calls in a super loop.** One `__delay_ms(500)` makes every other job half a second late.

## Check your understanding
<!-- bite: dd672ec6-e7a3-42a8-af54-34abdd7ee2b9 -->

1. <!-- q: mcq id="afa80015-fec7-4478-b2ac-5d847b13928a" -->
   Why does embedded firmware end `main()` with an endless loop?

   - [ ] to save power
   - [x] there is no operating system to return to
   - [ ] the compiler requires it
   - [ ] to let interrupts run

   <details><summary>Answer</summary>

   With no OS, returning from `main()` leaves the processor running into undefined memory.

   </details>

2. <!-- q: mcq id="a67ef111-7dfa-479b-9850-85f4c1c119a9" -->
   Which is true of pre-emptive multitasking?

   - [ ] a task runs until it chooses to yield
   - [x] a higher-priority task that becomes ready can stop the running task at once
   - [ ] it needs no synchronisation between tasks
   - [ ] it has lower overhead than cooperative multitasking

   <details><summary>Answer</summary>

   The scheduler pre-empts; that gives responsiveness at the cost of overhead and the need for synchronisation.

   </details>

3. <!-- q: open id="07d76d2b-af9b-4b6c-a38a-f9baab54fd99" -->
   How do real-time operating systems differ from general-purpose operating systems?

   <details><summary>Answer</summary>

   An RTOS aims to meet deadlines predictably: bounded, deterministic response; priority-based pre-emptive scheduling; small, fixed interrupt latency and context-switch time; a small footprint (kilobytes); minimal services (tasks, timers, queues, semaphores). Examples: FreeRTOS, VxWorks. A GPOS aims at average throughput and fairness: response times vary, scheduling shares time fairly, it is large, with rich services (files, networking, GUI, users). Examples: Windows, Linux desktop.

   </details>

## Before moving on
<!-- bite: 502383f1-612a-4cf5-9e7c-684f9fa74f21 -->

You can write and judge a super loop, and explain what an RTOS adds and how cooperative and pre-emptive multitasking differ. **Next:** [[embedded/22-rtos-tasks-scheduling-and-queues|22 — RTOS Tasks, Scheduling and Queues]].

## Related
<!-- bite: 435fb2c0-8eee-4bea-8ecb-588ed9bb88ff -->

- [[os/01-what-an-os-is|What an OS Is]]: operating systems in general
- [[os/03-scheduling|Scheduling]]: how general-purpose schedulers share the CPU
- [[embedded/ssg-434-question-bank|SSG 434 question bank]]: the super-loop, RTOS and multitasking questions

## About this lesson
<!-- bite: f93da659-4ff9-4eb7-872e-fca7b79f8570 -->

**Level:** Intermediate. **Covers:** the super loop, its strengths and weaknesses and worst-case wait, the central-heating example, what an operating system does, monolithic and microkernels, RTOS against general-purpose OS, real-time kernel functions, and cooperative against pre-emptive multitasking. **Sources:** the SSG 434 class notes (RTOS unit) and the 2020/21 and 2023/24 papers. The picture and the loop timing come from `scripts/diagrams/embedded_ssg434.py`. Planned on 2026-12-17 in this subject's first lesson list.
