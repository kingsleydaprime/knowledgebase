# Embedded Systems

**Embedded systems are small computers built into things, such as a meter, a car or a microwave, running one program that controls that device.**

This subject teaches the ideas once: the microprocessor system, the microcontroller and its peripherals, and how firmware is designed. Each tool subject in [[embedded/tools/index|embedded tools]] then builds the same device its own way.

## What you'll build

**NEPA Watch**, a home power monitor: it notices whether the house is on grid power, generator or inverter, measures voltage and energy used, estimates how fast prepaid units or fuel are going, and warns about low or high voltage before it damages appliances. Small microcontroller nodes do the measuring and a Raspberry Pi hub keeps the history and shows a dashboard on your phone. Mains voltage is measured only through an isolated sensor module (PZEM-004T), and every lesson runs on a simulator first.

## Lessons

### Getting started

- [[embedded/00-introduction-to-embedded-systems|00 — Introduction to Embedded Systems]]: what embedded systems are, what this subject teaches, and the home power monitor every tool subject builds. *Coming soon.*
- [[embedded/01-what-embedded-systems-are|01 — What Embedded Systems Are]]: computers built into things, what makes them different from a laptop, and where you meet them every day.
- [[embedded/02-microprocessors-microcontrollers-and-single-board-computers|02 — Microprocessors, Microcontrollers and Single-Board Computers]]: the three kinds of computer in embedded work, what each holds on the chip, and when to pick each.
- [[embedded/02a-the-pic18-and-the-8051|02a — The PIC18 and the 8051]]: optional: the two 8-bit microcontrollers of the SSG 434 notes, block by block, their special function registers and the 8051's features.

### Part 1: the microprocessor system

- [[embedded/03-inside-a-microprocessor-system|03 — Inside a Microprocessor System]]: the CPU, memory and input/output joined by the address, data and control buses, and the fetch and execute cycle on them. *Coming soon.*
- [[embedded/04-typical-8-bit-and-16-bit-microprocessors|04 — Typical 8-bit and 16-bit Microprocessors]]: the Intel 8085 and 8086 and the Motorola 6800 and 68000: their pins, registers and what made each one matter. *Coming soon.*
- [[embedded/05-memory-interfacing-and-address-decoding|05 — Memory Interfacing and Address Decoding]]: joining ROM and RAM chips to a processor, working out address ranges, and decoding with gates and decoder chips. *Coming soon.*
- [[embedded/06-i-o-interfacing|06 — I/O Interfacing]]: memory-mapped and isolated input/output, how the processor tells memory from a device, and when each is used. *Coming soon.*
- [[embedded/07-bus-timing-and-wait-states|07 — Bus Timing and Wait States]]: reading a bus timing diagram, read and write cycles, and wait states for slow memory. *Coming soon.*
- [[embedded/08-programmable-peripheral-chips|08 — Programmable Peripheral Chips]]: the 8255 PPI, 6821 PIA and 8253/8254 timer: their modes, control words and how to program them. *Coming soon.*
- [[embedded/09-dma|09 — DMA]]: direct memory access: moving data without the CPU, the DMA controller and its transfer modes. *Coming soon.*

### Part 2: the microcontroller

- [[embedded/10-how-code-gets-onto-the-chip|10 — How Code Gets onto the Chip]]: cross-compilers, toolchains, the build from source to a hex file, flashing, programmers and bootloaders.
- [[embedded/11-registers-and-memory-mapped-peripherals|11 — Registers and Memory-Mapped Peripherals]]: how a peripheral is a handful of registers at fixed addresses, and setting bits to make a pin do things.
- [[embedded/12-digital-input-and-output|12 — Digital Input and Output]]: GPIO pins as inputs and outputs, pull-up and pull-down resistors, and debouncing a button.
- [[embedded/12a-driving-a-character-lcd|12a — Driving a Character LCD]]: optional: the HD44780 16×2 display, its pins, 4-bit and 8-bit modes, commands and cursor addresses.
- [[embedded/13-timers-and-counters|13 — Timers and Counters]]: counting clock ticks, prescalers, timer modes, and measuring and making time without busy loops.
- [[embedded/14-pwm|14 — PWM]]: pulse-width modulation: duty cycle, frequency, and dimming, buzzing and driving motors with it. *Coming soon.*
- [[embedded/15-interrupts-1|15 — Interrupts 1]]: what an interrupt is, the vector table, writing an interrupt routine, single and multiple interrupts, and priorities.
- [[embedded/16-interrupts-2|16 — Interrupts 2]]: shared data, volatile, critical sections, and the bugs interrupts cause. *Coming soon.*
- [[embedded/17-adc-and-dac|17 — ADC and DAC]]: turning a voltage into a number and back: resolution, reference voltage, sampling rate and the maths to convert.
- [[embedded/18-serial-communication-with-the-usart|18 — Serial Communication with the USART]]: how bits travel one at a time, baud rate, frames, and the USART inside the chip. *Coming soon.*
- [[embedded/19-i2c-and-spi-on-the-wire|19 — I2C and SPI on the Wire]]: the two common chip-to-chip buses, their signals, addressing and timing, and choosing between them. *Coming soon.*

### Part 3: designing firmware

- [[embedded/20-state-machines-and-event-driven-firmware|20 — State Machines and Event-Driven Firmware]]: drawing a device's states and events, and turning the drawing into code.
- [[embedded/21-the-super-loop-and-the-rtos|21 — The Super Loop and the RTOS]]: one big loop versus a real-time operating system, and when the loop stops being enough.
- [[embedded/22-rtos-tasks-scheduling-and-queues|22 — RTOS Tasks, Scheduling and Queues]]: tasks, priorities, scheduling, queues and mutexes, and the bugs they bring.
- [[embedded/23-memory-on-a-small-chip|23 — Memory on a Small Chip]]: flash and RAM, the stack, why the heap is avoided, linker scripts and the memory map.
- [[embedded/24-power-and-sleep|24 — Power and Sleep]]: where the current goes, sleep modes, waking up, and estimating battery life. *Coming soon.*
- [[embedded/25-reliability|25 — Reliability]]: watchdog timers, brown-out detection, fault handlers, and recovering without a human. *Coming soon.*

### Part 4: the wider system

- [[embedded/26-embedded-linux|26 — Embedded Linux]]: when a microcontroller is not enough, single-board computers like the Raspberry Pi, and what Linux adds and costs. *Coming soon.*
- [[embedded/27-testing-and-debugging-embedded-systems|27 — Testing and Debugging Embedded Systems]]: debug probes (JTAG, SWD), logic analysers, oscilloscopes, simulators and testing on the laptop. *Coming soon.*
- [[embedded/28-safety-and-mains-power|28 — Safety and Mains Power]]: why mains electricity kills, isolation, fuses, enclosures, and the rules for working near it. *Coming soon.*
- [[embedded/29-choosing-a-microcontroller-and-a-language|29 — Choosing a Microcontroller and a Language]]: comparing chips and boards, and C, C++, Rust and Arduino for a job.

## Test yourself

- [[embedded/ssg-434-question-bank|SSG 434 Question Bank]]: three SSG 434 Embedded Systems Programming papers (2020/21, 2023/24 test and exam) with model answers, each linked to its lesson.

## Related

- [[embedded/tools/index|Embedded tools]]: Arduino, Embedded C, Embedded C++, Embedded Rust, Raspberry Pi
- [[hardware/index|Hardware & Embedded]]: electricity, protocols, radio and circuit boards
- [[assembly/index|Assembly]] · [[machine-code/index|Machine Code]]
- [[computer-architecture/index|Computer Architecture]]

*Source: [scaffold] — Lesson list drafted from CPE 401 (CCMAS) and SSG 434 (old UNILAG) course contents plus the shared NEPA Watch build. Planned 2026-12-17. Lessons 01, 02, 10–13, 15, 17, 20–23 and 29, and the optional 02a and 12a, were written from the SSG 434 class notes and papers; the rest are still stubs.*
