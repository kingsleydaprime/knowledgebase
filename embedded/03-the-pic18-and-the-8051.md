---
id: 132676a2-cd71-4f6a-aaed-7e4754a6ee20
---

# The PIC18 and the 8051

**The PIC18 (from Microchip) and the 8051 (first made by Intel) are two widely taught 8-bit microcontroller families: the PIC18 a RISC chip with separate program and data memories, the 8051 an older CISC design.**

## Before you start
<!-- bite: 5595b33d-fa95-4dd1-b9ba-cc7aab48948f -->

You should have read [[embedded/02-microprocessors-microcontrollers-and-single-board-computers|02 — Microprocessors, Microcontrollers and Single-Board Computers]].

After this lesson you will be able to:

1. name the blocks of the PIC18F452 and say what each does;
2. explain what special function registers (SFRs) are, with examples from both families;
3. state the features of the 8051 and of a modern 8051;
4. work out the instruction rate of a PIC from its crystal frequency;
5. list the supporting circuit a microcontroller needs to run.

## What these two chips are
<!-- bite: 54170762-1de3-4796-8691-34c8f095275b -->

[[embedded/02-microprocessors-microcontrollers-and-single-board-computers|Lesson 02]] listed four microcontroller families. What is inside two of them? The **PIC18F452** is an 8-bit RISC, Harvard microcontroller: 32 KB of Flash for the program, 1536 bytes of RAM, 256 bytes of EEPROM, five I/O ports, four timers, a 10-bit ADC and serial ports, in a 40-pin package. The **8051** is an older 8-bit CISC microcontroller, first made by Intel in 1980 and still made, in improved forms, by many companies.

## Think of it like this
<!-- bite: ce94c38b-cd0e-47b4-9121-158215918b15 -->

A microcontroller is like a small office building. The CPU is the manager, Flash is the filing cabinet of instructions, RAM is the whiteboard for today's numbers, and the peripherals (timers, ADC, serial port) are departments. Each department has a few **switches and dials on the wall in the manager's office**: those are the special function registers. The manager runs a department by setting its switches.

Where it stops matching: the switches are memory addresses. The CPU sets them with the same instructions it uses for ordinary variables.

## The PIC18F452, block by block
<!-- bite: 2b7f937a-a114-49c5-b2de-bb6060d9d779 -->

1. **CPU:** the ALU, the control unit, the program counter and the **W (working) register**, which acts as the accumulator: most arithmetic takes one operand from W.
2. **Program memory:** 32 KB of **Flash**, holding the instructions (16 bits each). It keeps its contents without power.
3. **Data memory:** 1536 bytes of RAM in **banks** of 256 bytes, holding the **general-purpose registers** (GPRs, your variables), plus the **SFRs** at the top of the data space.
4. **EEPROM:** 256 bytes of non-volatile data memory for settings and calibration values that must survive power-off.
5. **Stack:** a hardware stack of 31 return addresses for calls and interrupts.
## The PIC18F452: ports and peripherals
<!-- bite: cf2a04d2-27f0-460c-abca-286f095561f1 -->

6. **I/O ports** A to E: each pin's direction is set in **TRISx** (1 = input, 0 = output); pins are read through **PORTx** and written through **LATx**.
7. **Timers:** Timer0 (8 or 16 bits), Timer1 (16 bits), Timer2 (8 bits with a period register) and Timer3.
8. **10-bit ADC** with 8 input channels, controlled by ADCON0 and ADCON1; the result goes into ADRESH:ADRESL.
9. **Serial:** the USART (TX and RX) and the MSSP module (SPI or I²C).
10. **CCP modules:** capture (record the timer value at a pin edge), compare (act when the timer reaches a value) and PWM.
11. **Interrupts:** about 20 sources, three external pins (INT0 to INT2) and two priority levels.
12. **Also:** the oscillator, watchdog timer, brown-out and power-on reset, sleep mode and **ICSP** (in-circuit serial programming, for programming the chip on its board).

## Seeing the PIC18F452
<!-- bite: 948d2b08-2b45-4b94-a49e-bbc39f0a5632 -->

![Block diagram of the PIC18F452: program Flash (32 KB) and stack on the left, the CPU with W register and ALU in the middle, data RAM (1536 bytes of GPRs and SFRs) and EEPROM (256 bytes) on the right, and a data bus along the bottom to ports A to E, timers 0 to 3, the 10-bit ADC, USART, MSSP, CCP and the watchdog and oscillator.](images/ssg434-pic18.svg)

Flash and RAM are on different buses: that is the Harvard architecture from [[embedded/02-microprocessors-microcontrollers-and-single-board-computers|lesson 02]].

## Special function registers
<!-- bite: ca4d74eb-e7e5-4a4e-bacb-772d4a4ae21e -->

A **special function register** (SFR) is a register at a fixed address in data memory whose bits control or report the state of a hardware block. Writing to it changes what the hardware does; reading it tells you what the hardware is doing.

| Chip | Some SFRs | What they do |
| :--- | :--- | :--- |
| PIC18 | TRISB, PORTB, LATB | direction, input and output of port B |
| PIC18 | INTCON | interrupt enables and flags |
| PIC18 | ADCON0, ADCON1, ADRESH, ADRESL | ADC setup and result |
| 8051 | P0, P1, P2, P3 | the four ports |
| 8051 | TMOD, TCON, TH0, TL0 | timer modes, control and counts |
| 8051 | SCON, SBUF | serial port control and data |
| 8051 | IE, IP | interrupt enables and priorities |

On the 8051 the SFRs sit at data addresses 0x80 to 0xFF; on the PIC18 at 0xF80 to 0xFFF. [[embedded/12-registers-and-memory-mapped-peripherals|Lesson 12]] shows how C code reaches them.

## The 8051's features
<!-- bite: d60423d1-ff81-489b-92ea-0b0bee3e0887 -->

The original 8051 has:

1. an **8-bit CPU** with a Boolean (single-bit) processor;
2. **4 KB of on-chip ROM** for the program;
3. **128 bytes of on-chip RAM**;
4. **four 8-bit I/O ports**, P0 to P3: 32 I/O lines;
5. **two 16-bit timers/counters**;
6. a **full-duplex UART** (serial port);
7. **five interrupt sources** (six counting the serial port's two flags) with **two priority levels**;
8. an **on-chip oscillator**;
9. addressing for **64 KB each of external program and data memory**.

A **modern 8051** adds Flash (often in-system programmable), more RAM, an ADC, PWM, SPI and I²C, a watchdog, more timers and single-clock instructions.

## Clocks and instruction rate
<!-- bite: 5086d567-976b-4259-90f8-00d8c8792c43 -->

A PIC takes **four oscillator clocks** per instruction cycle, so the instruction rate is $F_{cy} = F_{osc}/4$ and one instruction cycle takes $T_{cy} = 4/F_{osc}$, where $F_{osc}$ is the crystal frequency. With an 8 MHz crystal, $T_{cy} = 4/(8 \times 10^6) = 0.5\ \mu\text{s}$, so the chip runs 2 million instructions a second. This number comes back in every timer and delay calculation.

## Worked example: instruction time and a 1 ms loop
<!-- bite: 62bde788-fbf0-40d7-ba94-2bcb62031437 -->

**Formula:** $T_{cy} = 4/F_{osc}$.

**What we know:** a PIC with a 20 MHz crystal; a loop body takes 5 instruction cycles.

**What we want:** the instruction time, and how many passes of the loop make 1 ms.

**Put in the values:** $T_{cy} = 4/(20 \times 10^6) = 0.2\ \mu\text{s}$. One pass takes $5 \times 0.2 = 1\ \mu\text{s}$, so 1 ms needs $1000$ passes.

## The supporting circuit
<!-- bite: a46cf637-d2f8-4e98-acfc-f088f7029ec1 -->

A microcontroller needs only a few parts around it to run:

- **power:** a regulated 5 V (for example from a 7805 regulator after a transformer and rectifier), with a decoupling capacitor near the chip's supply pins;
- **clock:** a crystal across the oscillator pins with two small capacitors (15 to 33 pF) to ground, or, where timing need not be exact, an external resistor–capacitor (RC) network (the PIC18F452 has no internal oscillator; newer PICs do);
- **reset:** the MCLR pin held high through a resistor of about 10 kΩ, with a push button to ground to reset by hand;
- **programming header:** for ICSP with a PICkit.

**Advantages of the PIC:** low cost and wide availability, a small RISC instruction set, good peripherals, low power and free tools (MPLAB X and the XC8 compiler).

## Your turn: count the cycles
<!-- bite: 0393f6ee-5bd1-4de8-afb5-fe6dab10e9e3 -->

A PIC runs from a 4 MHz crystal. How long is one instruction cycle, and how many instruction cycles fit in 1 ms?

<details><summary>Check</summary>

$T_{cy} = 4/(4 \times 10^6) = 1\ \mu\text{s}$, so 1 ms holds 1000 instruction cycles.

</details>

## Common pitfalls
<!-- bite: 61ae41a0-a674-485a-a60d-6a5c176f8b07 -->

1. **Using $F_{osc}$ as the instruction rate.** On a PIC an instruction cycle is four oscillator clocks; at 8 MHz the chip does 2 million instructions a second, not 8 million.
2. **TRIS backwards.** On a PIC, **1 makes a pin an input** and 0 an output (think 1 = "I" for input).
3. **Calling SFRs "memory".** They are at memory addresses, but each bit is wired to hardware; writing one can start a conversion or clear a flag.
4. **Listing only the original 8051.** A question on a *modern* 8051 wants Flash, ADC, SPI/I²C, watchdog and faster cores too.

## Check your understanding
<!-- bite: ad0a25de-f44f-48fb-9cf1-7e97c4181865 -->

1. <!-- q: mcq id="e843ae00-6630-49c9-bf07-51199d3fb569" -->
   On a PIC18, how do you make pin RB3 an output?

   - [ ] set bit 3 of PORTB to 1
   - [x] clear bit 3 of TRISB to 0
   - [ ] set bit 3 of TRISB to 1
   - [ ] clear bit 3 of LATB to 0

   <details><summary>Answer</summary>

   TRIS sets the direction: 0 is output, 1 is input. LAT and PORT carry the value, not the direction.

   </details>

2. <!-- q: mcq id="bada24c7-e191-42a5-9dc8-03e0348a654b" -->
   How much on-chip RAM does the original 8051 have?

   - [ ] 4 KB
   - [ ] 64 KB
   - [x] 128 bytes
   - [ ] 1536 bytes

   <details><summary>Answer</summary>

   128 bytes of RAM and 4 KB of ROM. 1536 bytes is the PIC18F452's RAM.

   </details>

3. <!-- q: open id="d7e0a4df-48b8-4847-aade-033a63b538d9" -->
   Briefly explain what SFRs are, and state five features of a modern 8051 microcontroller.

   <details><summary>Answer</summary>

   SFRs are registers at fixed addresses (0x80 to 0xFF on the 8051) whose bits control or report the on-chip hardware: ports P0 to P3, timers (TMOD, TCON), the serial port (SCON, SBUF), interrupts (IE, IP), the accumulator and PSW. Features of a modern 8051: 8-bit CPU with bit processor; on-chip Flash program memory; on-chip RAM (128 bytes or more); four 8-bit I/O ports (32 lines); two or more 16-bit timers; a full-duplex UART; several interrupt sources with two priorities; often an ADC, PWM, SPI/I²C and a watchdog.

   </details>

## Before moving on
<!-- bite: ee869021-68a7-4df4-b898-39be28a300d0 -->

You know what is inside the PIC18F452 and the 8051, what SFRs are, and how fast a PIC executes. **Next:** [[embedded/04-inside-a-microprocessor-system|04 — Inside a Microprocessor System]]: the CPU, memory and I/O around any processor. [[embedded/11-how-code-gets-onto-the-chip|11 — How Code Gets onto the Chip]] later shows how a PIC is programmed.

## Related
<!-- bite: a4d7b0e8-f296-47f1-a01a-0b26abd04a63 -->

- [[embedded/02-microprocessors-microcontrollers-and-single-board-computers|02 — Microprocessors, Microcontrollers and Single-Board Computers]]: the families table this lesson zooms into
- [[embedded/ssg-434-question-bank|SSG 434 question bank]]: the 8051 and SFR questions

## About this lesson
<!-- bite: 579adfe9-8711-4075-831e-9734add1427c -->

**Level:** Beginner. **Covers:** the PIC18F452's blocks, SFRs on the PIC18 and the 8051, the 8051's features and a modern 8051's, the instruction cycle of a PIC, the supporting circuit and the advantages of the PIC. **Sources:** the SSG 434 class notes (Unit II) and the 2020/21 paper. The picture comes from `scripts/diagrams/embedded_ssg434.py`.
