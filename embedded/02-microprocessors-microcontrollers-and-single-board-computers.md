---
id: 0ec9c930-85b2-4d56-a5b2-9912fbf35d21
---

# Microprocessors, Microcontrollers and Single-Board Computers

**Embedded work uses three kinds of computer: a microprocessor (a CPU that needs other chips around it), a microcontroller (a whole small computer on one chip) and a single-board computer (a microprocessor system on one board, running an operating system).**

## Before you start
<!-- bite: 035097f0-20c3-45fa-8b34-bd0d66feb2ff -->

You should have read [[embedded/01-what-embedded-systems-are|01 — What Embedded Systems Are]].

After this lesson you will be able to:

1. state the differences between a microprocessor and a microcontroller;
2. say what a single-board computer is and when to pick each of the three;
3. compare RISC and CISC processors;
4. compare the von Neumann and Harvard architectures;
5. describe the 8051, PIC, AVR and ARM families by bits, architecture, instruction set and memory.

## What the three kinds are
<!-- bite: 1e4ba85e-390a-4766-9855-6c427a408bff -->

A **microprocessor** (MPU) is a CPU on a chip and nothing else: to make a computer you add memory chips, I/O chips and timers on a shared set of buses. A **microcontroller** (MCU) puts the CPU, Flash, RAM, I/O pins, timers and converters on one chip, so a working computer is the chip, a crystal and a power supply. A **single-board computer** (SBC), such as a Raspberry Pi, is a complete microprocessor system (processor, gigabytes of RAM, storage, USB, network) on one small board, running an operating system like Linux.

This lesson compares the three, then the two big design choices inside any processor: the instruction set (RISC or CISC) and the memory architecture (von Neumann or Harvard), and ends with the four microcontroller families the course names.

## Think of it like this
<!-- bite: 1db99272-895a-42ba-bb69-e9b79cd513f4 -->

A microprocessor is an engine sold on its own: powerful, but you must build the car around it. A microcontroller is a motorbike: engine, wheels and tank already joined, small and cheap, made for one rider. A single-board computer is a small car: everything built in, comfortable, but heavier and thirstier than the bike.

Where it stops matching: a microcontroller is usually much **slower** than a microprocessor, not just smaller. It wins on cost, power and parts count, not speed.

## Microprocessor against microcontroller
<!-- bite: e97bfcee-d51a-40ac-b3a5-3cc62f92270a -->

| | Microprocessor | Microcontroller |
| :--- | :--- | :--- |
| On the chip | CPU only | CPU, Flash, RAM, I/O, timers, ADC, serial |
| Memory and I/O | external chips on the buses | built in |
| Speed and memory | high (GHz, gigabytes) | low (MHz, kilobytes) |
| Cost and power | high | low (cents to a few dollars, milliwatts) |
| Parts count | many chips, larger board | one chip, small board |
| Used for | general computing, PCs, servers | dedicated control: appliances, meters, toys |
| Examples | Intel Core, AMD Ryzen, Intel 8085 | PIC18F452, ATmega328P, 8051, STM32 |

Three differences are enough for most exam questions: **what is on the chip**, **cost and power**, and **what it is used for**.

## Seeing the difference
<!-- bite: fe0d883b-fbf0-48e6-89e7-05dd9289d131 -->

![On the left, a microprocessor system: the CPU alone, joined by buses to separate ROM, RAM, I/O and timer chips. On the right, a microcontroller: CPU, Flash, RAM, GPIO, timers and ADC/UART inside one chip outline.](images/ssg434-mpu-mcu.svg)

## The single-board computer
<!-- bite: dc045990-f386-4040-a55a-ff7da826a01d -->

A **single-board computer** is a microprocessor system already built for you. A Raspberry Pi 4 has a quad-core ARM processor, up to 8 GB of RAM, an SD card for storage, USB, Ethernet, Wi-Fi and HDMI, and a row of GPIO pins.

Pick an **SBC** when the job needs an operating system, a file system, a network stack, a camera or a database. Pick a **microcontroller** when it needs to react within microseconds, run for years on batteries, or cost very little. Many products use both: microcontroller nodes do the measuring and an SBC hub keeps the history, which is the shape of the NEPA Watch project this subject's tool lessons build.

## RISC against CISC
<!-- bite: d9b3f708-0201-42b3-843e-f76090fdae5c -->

The **instruction set** is the list of instructions a processor understands.

| | RISC (reduced instruction set) | CISC (complex instruction set) |
| :--- | :--- | :--- |
| Instructions | few and simple | many, some very complex |
| Length | fixed | variable |
| Cycles per instruction | mostly one | several |
| Memory access | only load and store; arithmetic on registers | arithmetic can work on memory directly |
| Registers | many | fewer |
| Control | hard-wired, easy to pipeline | often microcoded |
| Code size | larger (more instructions) | smaller |
| Examples | ARM, AVR, PIC | x86, 8051 |

RISC makes the hardware simple and fast per instruction; CISC makes each instruction do more, so programs are shorter.

## Von Neumann against Harvard
<!-- bite: 0d009995-6c91-4793-9855-c82a29ad6ca8 -->

The **von Neumann** architecture keeps instructions and data in **one memory**, reached over **one bus**. The CPU must take turns: fetch an instruction, then read or write data. The **Harvard** architecture has **separate program and data memories on separate buses**, so it can fetch the next instruction while the current one uses data. The two memories can even have different widths: the PIC18 has 16-bit instructions but 8-bit data.

## Seeing the two architectures
<!-- bite: 70dfccc0-858f-4c33-991a-22e069b34f07 -->

![Von Neumann: the CPU and one memory holding instructions and data, joined by one bus. Harvard: the CPU with a program Flash on an instruction bus and a data RAM on a separate data bus.](images/ssg434-harvard.svg)

Most microcontrollers are Harvard machines (PIC, AVR, 8051); PCs are von Neumann at the memory level but use separate instruction and data caches, a "modified Harvard" design.

## Microcontroller families
<!-- bite: aa0b5e9f-7121-4533-a920-3cce915b7f11 -->

| Family | Bits | Architecture | Instruction set | Memory |
| :--- | :--- | :--- | :--- | :--- |
| 8051 (Intel, now many makers) | 8 | Harvard: separate code and data spaces | CISC | original: 4 KB ROM, 128 bytes RAM; modern: more Flash and RAM |
| PIC (Microchip) | 8, 16, 32 | Harvard | RISC, about 35 instructions on the PIC16 | Flash program, RAM, EEPROM |
| AVR (Atmel, now Microchip) | 8 (and 32) | modified Harvard | RISC, 32 working registers, most instructions in one clock | Flash, SRAM, EEPROM; inside the Arduino Uno |
| ARM Cortex-M (many makers) | 32 | Harvard (M3, M4) or von Neumann (M0) | RISC (Thumb-2) | large Flash and RAM, many peripherals |

The PIC and the 8051 are looked at closely in the optional lesson that follows this one.

## Worked example: choosing the kind of computer
<!-- bite: bf83a234-deba-44e1-926b-be99c1dee4bd -->

**Three jobs.** (a) A TV remote control. (b) A shop's CCTV recorder that stores a week of video and streams it to a phone. (c) A motor controller that must switch every 50 µs.

- **(a) Microcontroller.** One job, a few buttons and an infrared LED, years on two AA batteries, very cheap. An 8-bit MCU in sleep between presses is ideal.
- **(b) Single-board computer.** It needs video compression, a large file system and networking, which is the work of an operating system. An SBC (or a microprocessor board) fits.
- **(c) Microcontroller.** A 50 µs deadline needs predictable timing. An operating system's scheduler could delay the switching; a microcontroller with a hardware timer and PWM meets it every time.

## Your turn: RISC or CISC?
<!-- bite: 4b89c30f-7811-41a0-90b7-3411f6b30f9b -->

A processor has 120 instructions of lengths 1 to 4 bytes, and its `ADD` can add a number in memory straight into the accumulator. Is it RISC or CISC? Give two reasons.

<details><summary>Check</summary>

CISC. Its instructions have **variable length**, and arithmetic works **directly on memory** (a RISC machine would load the value into a register first). The large instruction count points the same way. This describes the 8051.

</details>

## Common pitfalls
<!-- bite: f2c706e6-da28-44a4-97c3-26fbb2ccbf7d -->

1. **"A microcontroller is a small microprocessor."** It contains a processor, but the point is everything else on the chip.
2. **Mixing up the two comparisons.** RISC and CISC are about the **instructions**; von Neumann and Harvard are about the **memories and buses**. A machine has one answer to each: the PIC is RISC and Harvard; the 8051 is CISC and Harvard.
3. **Saying RISC is always faster.** It runs simpler instructions per cycle, but needs more of them; real speed depends on the whole design.
4. **Forgetting that SBCs run an operating system.** That is both their strength (files, networks) and their weakness (less predictable timing, longer boot).

## Check your understanding
<!-- bite: 55e8afe3-0a40-4825-b879-4786e21cd494 -->

1. <!-- q: mcq id="7b88b403-2dfc-4a39-91d5-19f2a67e0caa" -->
   Which statement about a microcontroller is true?

   - [ ] it needs external RAM and ROM chips to run
   - [x] it has the CPU, memory and I/O on one chip
   - [ ] it always runs an operating system
   - [ ] it is faster than a desktop microprocessor

   <details><summary>Answer</summary>

   A microcontroller is a computer on one chip. It usually has no OS and is far slower than a desktop CPU.

   </details>

2. <!-- q: mcq id="60e1143a-ccee-40f0-87fe-ad60657fabaf" -->
   What does the Harvard architecture let the CPU do that von Neumann does not?

   - [ ] use more than 8 bits of data
   - [x] fetch an instruction and access data at the same time
   - [ ] run complex instructions in one cycle
   - [ ] share one memory between program and data

   <details><summary>Answer</summary>

   Separate program and data memories, on separate buses, can be used at the same time.

   </details>

3. <!-- q: open id="59f1c491-ecc9-433c-aee3-26b9580949b4" -->
   Give four differences between the characteristics of CISC and RISC processors.

   <details><summary>Answer</summary>

   RISC has few simple instructions, CISC many complex ones; RISC instructions are fixed-length, CISC variable-length; RISC executes most instructions in one cycle, CISC needs several; RISC only loads and stores touch memory (arithmetic uses registers), CISC can do arithmetic on memory directly. Also: RISC has more registers and is easier to pipeline; CISC code is shorter and often microcoded. Examples: ARM, AVR, PIC (RISC); x86, 8051 (CISC).

   </details>

## Before moving on
<!-- bite: b03c39ff-a739-4d57-9978-d9e2ac13e0d0 -->

You can tell a microprocessor from a microcontroller and an SBC, and compare RISC with CISC and Harvard with von Neumann. **Next:** [[embedded/02a-the-pic18-and-the-8051|02a — The PIC18 and the 8051]], the two microcontrollers the SSG 434 notes and papers use; or carry on with the main route at [[embedded/03-inside-a-microprocessor-system|03 — Inside a Microprocessor System]].

## Related
<!-- bite: d92cedb7-db4c-4c3b-b61c-8c207360f08f -->

- [[hardware/04-microcontrollers|Microcontrollers]]: a short overview with the common boards
- [[embedded/ssg-434-question-bank|SSG 434 question bank]]: the past questions on MPU against MCU, RISC against CISC and the families

## About this lesson
<!-- bite: e4cb2e7b-44ed-4e6d-972a-1067de861fdf -->

**Level:** Beginner. **Covers:** microprocessors, microcontrollers and single-board computers; when to pick each; RISC against CISC; von Neumann against Harvard; the 8051, PIC, AVR and ARM families. **Sources:** the SSG 434 class notes (Units I and II) and the 2020/21 paper. The pictures come from `scripts/diagrams/embedded_ssg434.py`. Planned on 2026-12-17 in this subject's first lesson list.
