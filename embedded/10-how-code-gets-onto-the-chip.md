---
id: 291325d3-7188-4ee6-8be4-7f19d054533a
---

# How Code Gets onto the Chip

**Firmware is written on a laptop, turned into machine code by a cross-compiler or assembler, joined into one program by a linker, saved as a HEX file and written into the microcontroller's Flash by a programmer, then tested with a simulator and a debugger.**

## Before you start
<!-- bite: ad7b7251-9e49-4eac-b0b5-a055152e6d12 -->

You should have read [[embedded/02-microprocessors-microcontrollers-and-single-board-computers|02 — Microprocessors, Microcontrollers and Single-Board Computers]]. [[compilers/09-linking-and-loading|Linking and Loading]] in the compilers subject explains linkers in more depth.

After this lesson you will be able to:

1. list the steps from C source to a programmed chip, and what each tool makes;
2. explain what a two-pass assembler, an object file and a linker do, and static against dynamic linking;
3. read an Intel HEX record and check its checksum;
4. describe MPLAB X IDE, the XC compilers and MPLAB IPE, and the workflow for creating, building and debugging a project;
5. explain the oscillator, watchdog-timer and power-up-timer configuration bits and when to set each.

## What the toolchain is
<!-- bite: 88041db3-29d8-4559-bb37-384a87717323 -->

How does firmware written on a laptop end up in the chip's Flash? Through a **toolchain**, the set of programs that turn your source code into those bytes. It is a **cross**-toolchain: it runs on a laptop (x86 or ARM) but makes code for a different processor (a PIC). For Microchip parts the toolchain is the **XC8** (8-bit), XC16 or XC32 compiler, inside the **MPLAB X IDE**, with **MPLAB IPE** for programming.

## Think of it like this
<!-- bite: 10911b69-3af4-4afa-8eca-414ecb089f92 -->

Writing firmware is like publishing a book in another language. You write the manuscript (source code), a translator turns each chapter into the target language (the compiler), an editor joins the chapters, adds the standard front pages and numbers the pages (the linker), the printer gets a print-ready file (the HEX file), and the press prints it onto paper (the programmer writes it into Flash).

Where it stops matching: a printed book cannot be tested before printing, but firmware can be run in a simulator first, and changed and reprinted in seconds.

## The steps from source to chip
<!-- bite: 2ec0926a-8cc0-4066-b2e5-bf9ae7658950 -->

1. **Write** the source: `.c` files in C, or `.asm` files in assembly.
2. **Compile or assemble** each file into an **object file** (`.o`): machine code with gaps where it calls functions or uses variables defined in other files.
3. **Link** the object files with library code. The **linker** fills the gaps, decides where each function and variable goes in memory (using the **linker script**, which describes the chip's memory), and produces one program.
4. **Output** the program as an **Intel HEX** file (`.hex`) for programming, and an ELF file (`.elf`) with symbols for the debugger.
5. **Program** the chip: a programmer (PICkit, ICD, Snap) writes the HEX file into Flash, through MPLAB IPE or the IDE.
6. **Debug and test**, first in the simulator, then on the real chip.

## Seeing the toolchain
<!-- bite: d67a452d-8e74-44cc-a77c-087af1f82fbf -->

![The toolchain left to right: source files, compile or assemble (XC8), object files, link with libraries and the linker script, HEX file, program with a PICkit or ICD through the IPE. MPLAB X IDE covers the first five steps; a debug band underneath shows the simulator then the in-circuit debugger.](images/ssg434-toolchain.svg)

## Assemblers and object files
<!-- bite: ab13f7cf-08d3-46e9-bb79-21bf3d84d822 -->

An **assembler** turns assembly language into machine code, one instruction at a time. Examples: MPASM (Microchip), MASM, TASM, NASM and GAS (the GNU assembler).

A label can be used before it is defined (`GOTO done` near the top, `done:` near the bottom), so most assemblers are **two-pass**:

- **pass 1** reads the whole file, counts the bytes of each instruction and records the address of every label in a **symbol table**;
- **pass 2** reads it again and writes the machine code, looking up each label's address in the table.

The output is an **object file** in a standard format: **ELF** (Linux and most embedded toolchains), **COFF** (older Microchip and Unix tools) or **PE** (Windows).

## The linker: static and dynamic linking
<!-- bite: 2ccc8433-e3b6-44d2-8765-8ec530c02238 -->

The **linker** joins object files and libraries. It **resolves** each symbol (matches a call to `ADC_Read` with the one place it is defined) and **relocates** the code (fixes every address once it knows where each piece will sit). Two definitions of the same name give a "duplicate symbol" error; a call to a name defined nowhere gives "undefined reference".

- **Static linking** copies the library code into the program. The file is bigger but self-contained. Microcontroller firmware is always statically linked: there is no operating system to load libraries.
- **Dynamic linking** leaves the library out and loads a shared copy (`.so` or `.dll`) at run time. The program is smaller and libraries are shared, but it needs an operating system with a loader, as on a Raspberry Pi.

## The Intel HEX file
<!-- bite: d2696e7b-1f60-4e84-8a3c-4b3804b699c5 -->

A HEX file is plain text, one **record** per line:

`:LLAAAATT` followed by the data bytes, then `CC`.

- `:` starts the record;
- `LL` is the number of data bytes;
- `AAAA` is the address where the data goes;
- `TT` is the record type: `00` data, `01` end of file (others give extended addresses);
- `CC` is the **checksum**: add every byte from `LL` to the last data byte, keep the low byte, and take its two's complement ($100_{16}$ minus it). A correct record's bytes, checksum included, add to $00$ modulo $100_{16}$.

The last line of every HEX file is `:00000001FF`.

## Worked example: reading a HEX record
<!-- bite: ff4560a1-c093-4363-825a-7678e9fd1054 -->

**The record:** `:0400000000EF01F01C`.

**Split it:** `04` data bytes; address `0000` (the reset vector); type `00` (data); data `00 EF 01 F0`; checksum `1C`. On a PIC18 these four bytes are the instruction `GOTO 0x0200`: jump over the interrupt vectors to the start-up code.

**Check the checksum:** $04 + 00 + 00 + 00 + 00 + EF + 01 + F0 = 1E4_{16}$. Keep the low byte, $E4$. Two's complement: $100 - E4 = 1C_{16}$. It matches, so the record arrived intact.

## Seeing the record
<!-- bite: 0f853196-6428-42c1-89cd-764eb0e07548 -->

![The record :0400000000EF01F01C split into coloured fields: start colon, byte count 04, address 0000, type 00, data 00 EF 01 F0, checksum 1C, with the checksum sum written underneath.](images/ssg434-hex.svg)

## MPLAB X IDE, the compiler and the IPE
<!-- bite: b4f9f484-e325-4bf6-8720-bbcc11a1651a -->

- The **IDE** (integrated development environment), MPLAB X, is the workspace: a project manager, an editor with syntax highlighting and code completion, the build buttons, **MPLAB Code Configurator** (MCC, or Harmony for PIC32) which writes peripheral set-up code from menus, the configuration-bits window, the simulator and the debugger views (breakpoints, watch windows, registers, memory, a stopwatch), and plug-ins such as the data visualiser.
- The **compiler** (XC8, XC16, XC32) translates C into machine code and, with the linker, produces the `.hex` and `.elf` files. The IDE calls it when you press Build.
- The **IPE** (integrated programming environment), MPLAB IPE, is a separate small program that only **programs, verifies, reads and erases** chips from a HEX file. It is used in production, where workers program hundreds of boards without opening the IDE.

**Example in one project:** write `main.c` in the IDE; press Build, and XC8 makes `project.hex`; debug it in the IDE with a PICkit; then the factory programs every board from `project.hex` with the IPE.

## The workflow for a PIC32 project
<!-- bite: ab2677aa-4b3d-4f20-bae7-7a05bab5f7ce -->

1. **Create a project:** File, New Project; choose the device (for example a PIC32MX), the tool (simulator or PICkit) and the compiler (XC32).
2. **Configure:** set the configuration bits; use MCC or Harmony to set up the clock and peripherals.
3. **Write the code** in the editor.
4. **Build:** compile and link; fix errors and warnings until it builds clean.
5. **Simulate:** run in the simulator, with breakpoints, watch windows, the stopwatch and stimulus files for inputs.
6. **Debug on hardware:** connect the PICkit or ICD; step through on the real chip, watching registers and variables.
7. **Program** the final build (from the IDE or the IPE) and **test** on the hardware; go back to step 3 as needed.

## Simulator first, then the hardware debugger
<!-- bite: 2935227e-f640-4ba9-87f4-e15185adea79 -->

The **simulator** runs the program on the laptop, pretending to be the chip. It needs no hardware, cannot damage anything, counts cycles exactly (so delays can be measured with the stopwatch), and lets you feed in inputs from a **stimulus** file. It is the place to find logic errors early.

The **hardware debugger** (in-circuit debugger such as a PICkit or ICD) runs the program on the real chip and lets you stop it at breakpoints, step and read its registers. It is the only way to check the real peripherals, the real timing and the wiring. Start in the simulator, move to hardware when the logic is right.

## Configuration bits
<!-- bite: ded00dd1-18fb-46e4-86ca-8244d9f0685f -->

**Configuration bits** are settings stored in special Flash locations, read at reset, before any code runs. In XC8 they are set with `#pragma config`. Three that matter on every project:

| Bit | What it sets | Set it like this when… |
| :--- | :--- | :--- |
| Oscillator (`OSC`; `FOSC` on PIC16s) | which clock source: LP, XT or HS crystal, HS with the 4× PLL, an external RC network, or an external clock (EC) | HS for an 8 to 20 MHz crystal (accurate timing, serial ports); RC (a resistor and capacitor) to save the crystal's cost when timing need not be exact. Newer PICs, such as the PIC18F4520, also have an internal oscillator |
| Watchdog timer (`WDT`; `WDTE` on PIC16s) | whether the watchdog resets a stuck program | ON in a product that must recover by itself (a pump controller); OFF while debugging or when the code does not clear it |
| Power-up timer (`PWRT`; `PWRTE` on PIC16s) | holds the chip in reset for about 72 ms after power-on | ON when the supply rises slowly, so the chip starts only once the voltage is steady |

Wrong configuration bits are the most common reason a correct program "does nothing": with the oscillator bits set for a crystal that is not fitted, the chip has no clock.

## Your turn: check a HEX record
<!-- bite: df4816a5-20a9-4153-9a6f-c25d7a6e56a6 -->

Is `:02001000FF00EF` a correct record? What does it hold?

<details><summary>Check</summary>

Two data bytes, `FF` and `00`, at address `0010`, type `00` (data). Sum: $02 + 00 + 10 + 00 + FF + 00 = 111_{16}$; low byte $11$; $100 - 11 = EF_{16}$. The checksum is `EF`, so the record is correct.

</details>

## Common pitfalls
<!-- bite: 27825b8d-56a9-4950-8cd1-67b456840033 -->

1. **Confusing the IDE, the compiler and the IPE.** The IDE is the workspace, the compiler translates, the IPE only programs chips.
2. **Debugging on hardware first.** Logic errors are quicker to find in the simulator; hardware debugging is for timing and wiring.
3. **Getting the checksum sign wrong.** It is the two's complement of the sum's low byte, so that the whole record adds to zero; the sum itself is not the checksum.
4. **Leaving the watchdog on during development.** A program that never clears it is reset every time the watchdog runs out (about 2.3 s on a PIC18F452 with the default postscaler) and seems to "restart randomly".

## Check your understanding
<!-- bite: adf1846a-a520-4372-9a9c-97f543d7b774 -->

1. <!-- q: mcq id="50ca05b8-5243-4f7b-988c-177bd7b1aa43" -->
   Which tool turns several object files and libraries into one program with every address fixed?

   - [ ] the assembler
   - [ ] the IPE
   - [x] the linker
   - [ ] the simulator

   <details><summary>Answer</summary>

   The linker resolves symbols between files and relocates the code, using the linker script.

   </details>

2. <!-- q: mcq id="b9239edf-6375-492c-b2bb-fc0b90c52e16" -->
   Why is the simulator used before the hardware debugger?

   - [ ] it checks the real peripherals and wiring
   - [x] it needs no hardware and finds logic errors safely and early
   - [ ] it programs the chip faster
   - [ ] it is the only tool that can set breakpoints

   <details><summary>Answer</summary>

   The simulator runs without hardware, cannot damage anything and counts cycles exactly. Breakpoints work in both.

   </details>

3. <!-- q: open id="056a9402-de5e-471c-b96d-b6f6dba2c99f" -->
   Explain the significance of the oscillator selection bit, the watchdog timer enable bit and the power-up timer bit, with a scenario where each would be set differently.

   <details><summary>Answer</summary>

   The oscillator bits choose the clock source, which sets every timing in the program: HS for an 8 to 20 MHz crystal when timing must be accurate (serial communication), an RC oscillator (a resistor and capacitor, or the internal oscillator on newer chips) when cost matters more than precision. The watchdog enable decides whether a stuck program is reset automatically: on in a deployed controller that must recover unattended, off during development or when the code cannot clear it in time. The power-up timer holds the chip in reset for about 72 ms after power-on: on when the supply rises slowly (a battery or a large capacitor), so the chip starts only on a steady voltage; it can be off when the supply is already stable.

   </details>

## Before moving on
<!-- bite: 02f78596-3163-4309-af0a-282fda13bdaf -->

You can follow code from source to Flash, read a HEX record, describe MPLAB X, XC8 and the IPE, and set the configuration bits. **Next:** [[embedded/11-registers-and-memory-mapped-peripherals|11 — Registers and Memory-Mapped Peripherals]], making the first pin do something.

## Related
<!-- bite: c8a4847d-b4ab-43db-a4b9-8c1d8d2517e2 -->

- [[compilers/09-linking-and-loading|Linking and Loading]]: relocation, symbol resolution and loaders in depth
- [[embedded/02a-the-pic18-and-the-8051|02a — The PIC18 and the 8051]]: the chip this lesson programs
- [[embedded/ssg-434-question-bank|SSG 434 question bank]]: the MPLAB, debugging and configuration-bit questions

## About this lesson
<!-- bite: 3659abe9-74b0-43bc-abb3-ed69ec38a54c -->

**Level:** Intermediate. **Covers:** cross-toolchains, compiling, two-pass assembly, object-file formats, linking (static and dynamic), the Intel HEX format and its checksum, MPLAB X IDE, the XC compilers and MPLAB IPE, the PIC32 project workflow, simulators and hardware debuggers, and the oscillator, watchdog and power-up-timer configuration bits. **Sources:** the SSG 434 class notes (Unit III) and the 2023/24 test and exam. The pictures and the checksum checks come from `scripts/diagrams/embedded_ssg434.py`. Planned on 2026-12-17 in this subject's first lesson list.
