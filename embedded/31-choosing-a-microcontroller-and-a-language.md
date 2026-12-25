---
id: 3fb917cf-fd88-4509-b02d-c3fb96df568e
---

# Choosing a Microcontroller and a Language

**Choosing a microcontroller means matching its pins, peripherals, memory, speed, power and cost to the job; choosing a language means weighing compiler support, efficiency, hardware access, portability, the team's skills, safety rules and tools, which is why C remains the most used embedded language.**

## Before you start
<!-- bite: e63eacfb-cc1a-44ba-b417-cd917974e6d8 -->

You should have read [[embedded/02-microprocessors-microcontrollers-and-single-board-computers|02 — Microprocessors, Microcontrollers and Single-Board Computers]] and [[embedded/25-memory-on-a-small-chip|25 — Memory on a Small Chip]].

After this lesson you will be able to:

1. list the factors for choosing a microcontroller and apply them to a design;
2. list the factors for choosing an embedded programming language;
3. explain why C is the most widely used embedded language;
4. compare C, C++, Rust, Arduino and assembly for embedded work.

## What the choice is
<!-- bite: 3263f1b0-de71-4209-8377-8994a6eb51a1 -->

You know now what a microcontroller has to do. How do you pick one for a new product, and the language to write it in? Every embedded project starts with two decisions that are hard to undo: **which chip** and **which language**. A chip with too few pins or too little RAM forces a redesign of the board; a language with no compiler for the chip, or that nobody on the team knows, stalls the project.

## Think of it like this
<!-- bite: 0f60f638-4a22-4a76-8b3a-8246cd69b780 -->

Choosing a microcontroller is like choosing a vehicle for a delivery business: you count the parcels (pins and memory), the distance (speed), the fuel bill (power) and the price, and you pick the smallest vehicle that does the job with a little room to grow. A lorry for one envelope wastes money; a bicycle for furniture fails.

Choosing the language is like choosing the drivers' common language: it must be one the vehicle understands (a compiler exists) and the drivers speak (the team's skills). Where it stops matching: here the "vehicle" can only be changed by redesigning the whole board.

## Choosing a microcontroller
<!-- bite: 8b4082a7-b93c-4162-9b0d-f0e741716627 -->

- **I/O:** enough GPIO pins, with room for one or two more.
- **Peripherals:** the timers, ADC channels and resolution, PWM outputs, UART, SPI, I²C, CAN or USB the job needs.
- **Memory:** Flash for the program and RAM for the data ([[embedded/25-memory-on-a-small-chip|lesson 25]]), with a margin of about a third.
- **Speed and word size:** 8-bit for simple control; 32-bit for signal processing, networking or heavy arithmetic.
- **Power:** sleep current and wake-up time for battery devices.
- **Cost and availability:** unit price at the production quantity, and whether it can be bought for years.
- **Robustness:** operating temperature, noise immunity, brown-out reset, watchdog.
- **Tools and support:** free compiler and IDE, debugger, libraries, examples, community.

## Worked example: a chip for the washing machine
<!-- bite: 926e13a7-a7cc-484d-b461-bf4ab9c0420b -->

**The needs ([[embedded/22-state-machines-and-event-driven-firmware|lesson 22]]):** about 10 outputs (relays, valve, pump, heater, lock, buzzer, LEDs), 5 digital inputs (door, buttons, selector), 2 analogue inputs (temperature, level), 1 PWM (spin speed), 3 timers, a watchdog, good noise immunity, very low cost.

**Check a PIC18F452:** over 30 I/O pins (enough, with spare); 10-bit ADC with 8 channels (2 needed); CCP for PWM; four timers; a watchdog and brown-out reset; 32 KB Flash and 1536 bytes RAM (a state machine needs a few kilobytes and a few hundred bytes); low cost; free MPLAB X and XC8.

**Decision:** an 8-bit PIC is enough. A 32-bit ARM would work but costs more and adds nothing the job needs.

## Seeing the check
<!-- bite: 3fb9b422-f2ba-4f9a-bdce-bccf31030f81 -->

![A table checking the PIC18F452 against the washing machine's needs: about 10 digital outputs and 5 inputs against over 30 I/O pins, 2 analogue inputs against an 8-channel 10-bit ADC, 1 PWM against 2 CCP modules, 3 timers against 4, watchdog and brown-out yes, a few KB of program against 32 KB Flash, a few hundred bytes of RAM against 1536, very low cost against low cost with free tools; every row ticked.](images/ssg434-selection.svg)

Writing the needs down as a table before choosing makes a missing peripheral obvious, and shows how much room is left for the next version.

## Choosing a language
<!-- bite: afe8fdba-c242-4167-81ca-84d5290b15dc -->

The factors:

1. **Support for the target:** is there a good compiler for this chip?
2. **Efficiency:** speed, code size and RAM use.
3. **Hardware access and real-time behaviour:** direct register access, bit manipulation, interrupts, predictable timing.
4. **Portability:** can the code move to another chip?
5. **Skills and community:** does the team know it; are there libraries, examples, people to ask?
6. **Safety and certification:** standards (MISRA C for cars, DO-178C for aircraft) and tools that check them.
7. **Tools:** debuggers, static analysers, IDE support.
8. **Cost and licensing** of compilers and libraries.

In a short answer, take any five of these, each with a sentence on why it matters.

## Why C is the most widely used
<!-- bite: add741dc-73ee-495d-97b1-128bd835854e -->

- **Close to the hardware:** pointers, bit operators and `volatile` reach registers directly, like assembly.
- **Yet high-level:** functions, structures and types make code readable and maintainable.
- **Efficient:** compilers produce small, fast code with a tiny run-time (no garbage collector, no hidden allocation).
- **Everywhere:** a C compiler exists for almost every microcontroller ever made, usually from the chip's maker.
- **Portable:** the same C runs on a PIC, an AVR or an ARM with only the register names changed.
- **Huge base of skills, code and tools,** including safety standards such as MISRA C.

## The other choices
<!-- bite: ae4072ce-82b7-492b-ba6e-0a6a25913fe8 -->

| Language | Strengths | Weaknesses | Typical use |
| :--- | :--- | :--- | :--- |
| Assembly | full control, smallest and fastest code | slow to write, not portable, error-prone | start-up code, tight ISRs, tiny chips |
| C | close to hardware, efficient, everywhere | no protection from memory errors | most firmware |
| C++ | classes and templates with C's efficiency (if exceptions and heap are avoided) | larger toolchains; features that hide cost | larger 32-bit firmware |
| Rust | memory safety checked by the compiler, no garbage collector | younger tools, fewer chips supported, harder to learn | new 32-bit projects that need safety |
| Arduino (C++ with a library) | very quick to start, huge community | hides the hardware; libraries cost speed and memory | prototypes, teaching, hobby |
| MicroPython | fastest to write and change | slow, needs much more memory | prototypes on 32-bit boards |

This subject's tool lessons build the same device in Arduino, Embedded C, Embedded C++, Embedded Rust and on the Raspberry Pi, so the trade-offs can be felt, not just read.

## Your turn: pick a language
<!-- bite: d24f8178-5f78-41e5-aa08-1def7d461e5c -->

A team must write firmware for an insulin pump on a 32-bit ARM chip. It will be certified for medical safety, and the team knows C well. Which language would you choose, and why?

<details><summary>Check</summary>

**C under a safety standard** (MISRA C, with static analysis): the team knows it, compilers and certified tools exist, and the standard closes C's most dangerous gaps. **Rust** is a defensible alternative for its compiler-checked memory safety, but the team would need training and certified tools for the target. Arduino and MicroPython are unsuitable for a certified medical device.

</details>

## Common pitfalls
<!-- bite: aa246d9d-2cad-4ce6-97f8-b9380ec837e3 -->

1. **The biggest chip "to be safe".** It costs more in every unit built; pick the smallest that meets the needs with a margin.
2. **Forgetting availability.** A cheap chip that goes out of production forces a redesign.
3. **Answering "C is fast" and stopping.** A full answer needs hardware access, efficiency, compiler availability, portability and the skills base.
4. **Choosing by habit.** Arduino is ideal for a prototype and poor for a product that must be certified or squeezed into a cheap chip.

## Check your understanding
<!-- bite: a4a2d098-dc19-483a-9ee1-a5742a3bbfaf -->

1. <!-- q: mcq id="18fa16a7-9537-4392-84fc-879a7464cf29" -->
   Which is the strongest reason C dominates embedded programming?

   - [ ] it has automatic garbage collection
   - [x] it reaches the hardware directly yet compiles efficiently, with compilers for almost every chip
   - [ ] it prevents all memory errors
   - [ ] it is newer than assembly

   <details><summary>Answer</summary>

   Direct hardware access, efficiency and universal compiler support. C has no garbage collector and does not prevent memory errors.

   </details>

2. <!-- q: mcq id="1c12125f-9054-4957-8dd2-03e87b386eff" -->
   A battery-powered sensor wakes once a minute. Which microcontroller property matters most for battery life?

   - [ ] the number of ADC channels
   - [ ] the Flash size
   - [x] the sleep current and wake-up time
   - [ ] the number of UARTs

   <details><summary>Answer</summary>

   The device sleeps almost all the time, so sleep current and how quickly it wakes dominate the energy used.

   </details>

3. <!-- q: open id="be54632f-5cdb-48ca-84af-315eb8602ea1" -->
   Briefly examine five factors that are considered before selecting an embedded programming language.

   <details><summary>Answer</summary>

   Target support: a reliable compiler must exist for the chip. Efficiency: code size, speed and RAM use must fit a small, cheap device. Hardware access and real-time behaviour: the language must reach registers and handle interrupts with predictable timing. Portability: code that can move to another chip protects the investment. Developer skills and community: a known language with libraries and support shortens development. Also: safety and certification standards, tools and debugging support, cost and licensing.

   </details>

## Before moving on
<!-- bite: e4de6cad-0c70-4aa2-9c72-45e6ac254587 -->

You can choose a microcontroller and a language for a job and defend the choice. This is the last lesson of the subject's main route; the tool subjects in [[embedded/tools/index|Embedded tools]] build the NEPA Watch device with each language.

## Related
<!-- bite: 1ec46290-7749-401e-9251-c046305f75fb -->

- [[embedded/03-the-pic18-and-the-8051|03 — The PIC18 and the 8051]]: two chips to compare against the checklist
- [[embedded/ssg-434-question-bank|SSG 434 question bank]]: the language-choice and why-C questions

## About this lesson
<!-- bite: 010d8c52-6c38-4627-981b-023c234bc116 -->

**Level:** Intermediate. **Covers:** microcontroller selection factors and a worked choice, language selection factors, why C dominates, and assembly, C, C++, Rust, Arduino and MicroPython compared. **Sources:** the SSG 434 class notes (Unit IV) and the 2020/21 paper. Planned on 2026-12-17 in this subject's first lesson list.
