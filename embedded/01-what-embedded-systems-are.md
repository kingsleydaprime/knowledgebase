---
id: 402b0157-7ccd-4662-a30a-bccbb345bff8
---

# What Embedded Systems Are

**An embedded system is a small computer built into a larger device to do one dedicated job, such as controlling a microwave, a car's brakes or a prepaid meter, usually under tight limits of cost, size, power and time.**

## Before you start
<!-- bite: da550d43-27a5-4b87-b3be-5bcafd71fc73 -->

You need nothing beyond knowing roughly what a computer's processor and memory do. [[hardware/03-embedded-systems|Embedded Systems]] in the hardware subject is a short overview you can read first if you like.

After this lesson you will be able to:

1. define an embedded system and list its characteristics, with an example of each;
2. explain why an embedded system is task-specific and how it differs from a general-purpose computer;
3. describe how an embedded system works and name its typical components;
4. classify embedded systems by function and by scale, and name the kinds of processor inside them;
5. list the steps a device goes through from power-on to `main()`.

## What an embedded system is
<!-- bite: fdddf1e3-5243-4acc-8a27-de4632210ed7 -->

An **embedded system** is a microcontroller- or microprocessor-based system in which hardware and software are designed together for one dedicated task. It may stand alone (a digital watch) or be one part of a larger system (the airbag controller in a car). It has hardware, software (called **firmware**, because it is fixed in the chip's memory) and, in larger systems, a **real-time operating system** (RTOS).

This lesson covers what makes such a system different from a laptop, how it works from sensor to actuator, the kinds of processor used and how embedded systems are classified.

## Think of it like this
<!-- bite: f4802150-18c6-4523-bfbd-25b7a1438589 -->

A laptop is like a Swiss Army knife: one tool that can do many jobs, chosen by whoever holds it. An embedded system is like a can opener: it does exactly one job, it does it every time without being told how, and it was made as small and cheap as that job allows.

The picture stops matching in one way: a can opener has no brain. An embedded system does compute; it just runs one program, chosen by the maker, never by the user.

## A concrete case: why not just use a laptop?
<!-- bite: 2bdd28d3-7daa-4d44-99a7-2880e77f5ae9 -->

A prepaid electricity meter must measure current every few milliseconds, update the units left, and switch the supply off the moment credit runs out. It must run for ten years on a wall, sealed, without anyone restarting it.

A laptop could do the arithmetic, but it costs a hundred times more, draws tens of watts, needs a fan, may pause for an update, and cannot guarantee it will react within a few milliseconds. The meter needs a cheap computer that does one job, reliably and on time. That is an embedded system.

## Characteristics of embedded systems
<!-- bite: 2ecfe7d7-7e60-406b-bbd8-ef521bc63024 -->

| Characteristic | What it means | Example |
| :--- | :--- | :--- |
| Single-functioned | runs one program for one job | digital watch, pager |
| Tightly constrained | limits on cost, size, power and memory | heart-rate monitor, smart card |
| Reactive and real-time | must respond to events within a deadline | airbag, cruise control |
| Processor based | a microcontroller or microprocessor inside | washing machine, calculator |
| Program in ROM or Flash | firmware, not loaded by the user | TV remote, traffic-light controller |
| Connected peripherals | sensors, actuators, displays | barcode scanner |
| Hardware–software co-design | both designed together for the job | router, smart TV |

Embedded systems are also expected to be **reliable and safe**, often have **little or no user interface**, and run **unattended for years**.

## Why task-specific, and how that differs from a PC
<!-- bite: cbfc91ea-1550-4989-9492-8884e3ea861a -->

An embedded system is **task-specific** because its hardware and software are chosen for one application: just enough processor, memory and peripherals, and one program, optimised for cost and power. Nothing is wasted on jobs it will never do.

| | Embedded system | General-purpose computer |
| :--- | :--- | :--- |
| Purpose | one fixed job | many jobs, chosen by the user |
| Software | firmware, fixed by the maker | any application the user installs |
| Resources | small memory, slow cheap processor | large memory, fast processor |
| Timing | real-time deadlines | best average speed, no guarantees |
| Operating system | none, or a small RTOS | Windows, macOS, Linux |
| User interface | buttons, LEDs, small display, or none | keyboard, mouse, screen |

The two **fundamental differences**: an embedded system is **dedicated** (one job, fixed firmware) and **resource-constrained with real-time requirements**, whereas a desktop is general-purpose, with abundant resources and a full operating system.

## How an embedded system works
<!-- bite: 145a3c03-0fb4-40c5-b531-ae24e7f4dc0b -->

Every embedded system runs the same cycle: **read inputs, decide, drive outputs**, forever.

1. **Sensors** turn something physical (temperature, a button press, light) into an electrical signal.
2. The **input interface** turns that signal into numbers: an analogue-to-digital converter (ADC) for voltages, digital input pins (GPIO) for switches, timers for pulse lengths.
3. The **processor** runs the firmware, which decides what to do. The firmware lives in **Flash or ROM**; its variables live in **RAM**.
4. The **output interface** turns decisions back into signals: digital outputs, PWM, a digital-to-analogue converter (DAC), driver chips for motors and relays.
5. **Actuators and displays** act on the world: a motor turns, a relay switches, an LCD shows a value.

Supporting parts keep this running: the **power supply**, a **clock** (crystal oscillator), a **reset circuit**, a **watchdog timer** that restarts a stuck program, and **communication interfaces** (UART, SPI, I²C, CAN, USB) to talk to other chips and devices.

## Seeing the parts
<!-- bite: 6e7eedac-254d-4bbc-af76-2ee64e38a5ef -->

![Block diagram: sensors, input interface (ADC, GPIO, timers), processor running firmware, output interface (DAC, PWM, drivers), actuators; memory below the processor; comms to the side; power, clock, reset and watchdog along the bottom.](images/ssg434-block.svg)

Inside the processor itself, the **control unit** fetches each instruction using the program counter, decodes it and drives the buses; the **execution unit** (the ALU) does the arithmetic, logic, data transfers and jumps.

## Worked example: naming the parts of a real device
<!-- bite: 99e4ccb4-24f5-40d1-9813-c1ca6aa36fc2 -->

**Device:** a room thermostat that keeps a room at a temperature set on a dial.

- **Sensors:** a temperature sensor (an analogue voltage) and the dial (a potentiometer, also a voltage).
- **Input interface:** two ADC channels read the two voltages as numbers.
- **Processor and firmware:** compares the two numbers; if the room is colder than the setting, it turns the boiler on.
- **Output interface and actuator:** one digital output drives a relay that switches the boiler.
- **Supporting parts:** a 5 V supply, a crystal, a reset circuit and a watchdog (so a crash cannot leave the boiler on).

**Characteristics shown:** single-functioned, constrained (a cheap 8-bit microcontroller is enough), reactive, program in Flash.

## Kinds of processor inside
<!-- bite: e01988f7-aa07-44a5-b46d-6d4db3cea928 -->

1. **General-purpose processors:**
   - **microprocessor** (Intel Core, AMD Ryzen): the CPU only; needs external memory and I/O;
   - **microcontroller** (ATmega328P, PIC18F452, STM32, ESP32): a whole computer on one chip;
   - **embedded processor** (the Broadcom chip in a Raspberry Pi, NXP i.MX): a processor built for embedded boards;
   - **DSP** (TI TMS320): fast multiply-and-add for signals such as audio;
   - **media processor** (NVIDIA Tegra): video and graphics.
2. **ASSP** (application-specific standard product): made for one kind of job but sold to many makers, such as a USB-to-serial bridge or an Ethernet switch chip.
3. **ASIP** (application-specific instruction-set processor): a processor whose designer can add custom instructions, such as one "multiply matrices" instruction for audio.
4. **ASIC and FPGA:** custom hardware, made once in silicon (ASIC) or reconfigured by loading a design (FPGA).

## Classifying embedded systems
<!-- bite: 212cb503-7acb-4854-a333-63b5917ce25a -->

**By function:**

- **stand-alone:** works on its own (MP3 player, microwave);
- **real-time:** must meet deadlines. In **hard** real-time a missed deadline is a failure (airbag, pacemaker); in **soft** real-time it only lowers quality (video streaming);
- **networked:** connected to others (ATM, factory robot, smart meter);
- **mobile:** small and battery-powered (phone, smartwatch).

**By scale:**

- **small-scale:** 8- or 16-bit microcontroller, often battery-powered, little or no operating system;
- **medium-scale:** 16- or 32-bit processors, an RTOS, IDEs and debuggers;
- **sophisticated:** several 32- or 64-bit cores, ASIPs or FPGAs, hardware and software designed together.

**Applications:** consumer electronics, automotive, telecommunications, medical, industrial control, aerospace and defence.

## From power-on to main()
<!-- bite: c14e246b-da83-4b98-a7bb-4fd45aa97b57 -->

When power comes on or the reset pin is pulled low, the device:

1. starts at the **reset vector**, a fixed address in program memory;
2. **initialises the hardware**: clock, memory, the stack pointer and the peripherals;
3. **copies initialised variables** from Flash into RAM and sets the rest of the variables to zero;
4. starts the **RTOS scheduler**, if there is one;
5. jumps to **`main()`**, which never returns.

The compiler's start-up code does steps 2 and 3 for you; you write `main()`.

## Your turn: is it embedded?
<!-- bite: a282fb1e-24ed-4633-8e1b-535550707b19 -->

For each, say whether it is an embedded system and which characteristic decides it: (a) a smartphone's camera module; (b) a laptop; (c) a car's anti-lock braking controller.

<details><summary>Check</summary>

(a) Embedded: one job (capture and compress images), constrained, its own processor and firmware inside the phone. (b) Not embedded: general-purpose, the user installs and runs any program. (c) Embedded and **hard** real-time: it must release and reapply each brake within milliseconds, and a missed deadline could cause a crash.

</details>

## Common pitfalls
<!-- bite: 481cf7d6-a9d3-4aea-b2f1-362756188905 -->

1. **"Embedded means small."** A car has dozens of embedded systems, and an aircraft's flight computer is large. What makes it embedded is the dedicated job, not the size.
2. **"Real-time means fast."** It means **on time, every time**. A slow system that always meets its deadline is real-time; a fast one that sometimes misses it is not.
3. **Listing characteristics without examples.** Exam answers earn their marks with one example for each characteristic.
4. **Forgetting the supporting parts.** A list of components should include the power supply, clock, reset and watchdog, not only the processor and the sensors.

## Check your understanding
<!-- bite: fb3017ec-9866-40f7-bcac-efbde1e07057 -->

1. <!-- q: mcq id="a46e48c2-afea-4e1a-ab05-f83c6283904b" -->
   Which of these is the best reason an embedded system is called task-specific?

   - [ ] it is always smaller than a laptop
   - [x] its hardware and firmware are designed for one application
   - [ ] it never has an operating system
   - [ ] it runs faster than a desktop computer

   <details><summary>Answer</summary>

   Task-specific means designed for one job: just enough hardware and one program. Size, the lack of an OS and speed vary from system to system.

   </details>

2. <!-- q: mcq id="195b64a9-40c6-4b3f-8557-44ae9f537482" -->
   An airbag must fire within about 30 ms of a crash, and a late firing is a failure. What kind of system is the airbag controller?

   - [ ] soft real-time
   - [x] hard real-time
   - [ ] general-purpose
   - [ ] stand-alone but not real-time

   <details><summary>Answer</summary>

   A missed deadline is a failure, so it is hard real-time.

   </details>

3. <!-- q: open id="9833fa33-f15e-4ab2-b52d-9328adf97443" -->
   Explain how an embedded system works and outline the typical components found in such systems.

   <details><summary>Answer</summary>

   It reads inputs, processes them in firmware and drives outputs, in a loop. Sensors turn physical quantities into signals; the input interface (ADC, GPIO, timers) turns them into numbers; the processor (MCU, MPU or DSP) runs the firmware stored in Flash or ROM, using RAM for variables; the output interface (DAC, PWM, drivers) drives actuators and displays. Supporting parts are the power supply, clock oscillator, reset circuit, watchdog timer and communication interfaces (UART, SPI, I²C, CAN, USB).

   </details>

## Before moving on
<!-- bite: be9a118f-c797-457d-b3b1-01a457d8cbaf -->

You can say what an embedded system is, what makes it task-specific, how it works and how it is classified. **Next:** [[embedded/02-microprocessors-microcontrollers-and-single-board-computers|02 — Microprocessors, Microcontrollers and Single-Board Computers]], the three kinds of computer in embedded work.

## Related
<!-- bite: d1de65be-14c7-4159-ad6b-092990494b3a -->

- [[hardware/03-embedded-systems|Embedded Systems]]: the short overview in the hardware subject
- [[embedded/ssg-434-question-bank|SSG 434 question bank]]: the past questions on characteristics and components

## About this lesson
<!-- bite: 637c5e7c-4fd2-4577-ae42-8d13b078dc0e -->

**Level:** Beginner. **Covers:** the definition and characteristics of embedded systems, task-specific design, embedded against general-purpose computers, the components and how they work together, processor types, classification by function and scale, and the boot sequence. **Sources:** the SSG 434 class notes (Unit I) and the 2020/21 and 2023/24 papers. The picture comes from `scripts/diagrams/embedded_ssg434.py`. Planned on 2026-12-17 in this subject's first lesson list, which was drafted from CPE 401 and SSG 434.
