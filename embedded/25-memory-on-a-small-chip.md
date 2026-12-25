---
id: 18748222-c151-4ab4-ac5c-b8b4b1b3d848
---

# Memory on a Small Chip

**A microcontroller has a few kinds of memory: non-volatile Flash and EEPROM that keep the program and settings without power, and volatile RAM for variables and the stack; the memory map says where each lives, and firmware is written to fit their small sizes and limited write cycles.**

## Before you start
<!-- bite: 9f08f331-eb41-461e-9cde-64030fca42d6 -->

You should have read [[embedded/24-rtos-tasks-scheduling-and-queues|24 — RTOS Tasks, Scheduling and Queues]] and [[embedded/11-how-code-gets-onto-the-chip|11 — How Code Gets onto the Chip]].

After this lesson you will be able to:

1. compare volatile and non-volatile memory, with the types of each;
2. read the memory map of the PIC18F452 and the 8051;
3. say what goes in Flash, RAM and EEPROM, and how the stack is used;
4. explain why embedded firmware avoids the heap;
5. outline the three steps to put a file system on an embedded device.

## What memory on a small chip is
<!-- bite: 604d61dd-87f4-4db3-a54c-5478b326fdf1 -->

Every task needs a stack, every setting must survive a power cut, and the program itself must live somewhere. Where does it all fit? A desktop has gigabytes of RAM and a disk. A PIC18F452 has **32 KB of Flash**, **1536 bytes of RAM** and **256 bytes of EEPROM**. Every kind of memory has a job, and the **linker script** ([[embedded/11-how-code-gets-onto-the-chip|lesson 11]]) tells the linker which addresses hold which kind.

## Think of it like this
<!-- bite: 14ef29bc-ca96-407b-9377-9e6c6d5553c5 -->

Flash is a printed book: it keeps its words when the lights go out, and you can reprint it, but slowly and not too often. RAM is a whiteboard: quick to write and rub out, but wiped clean when the power goes. EEPROM is a small notebook: it keeps its notes like the book, but you can change one line at a time.

Where it stops matching: a book can be read for ever, but Flash and EEPROM wear out after a fixed number of writes (thousands to a million), so firmware must not rewrite them in a tight loop.

## Volatile against non-volatile memory
<!-- bite: 3180882d-2045-44f8-9774-6b89496a7187 -->

| | Volatile | Non-volatile |
| :--- | :--- | :--- |
| Without power | loses its contents | keeps its contents |
| Types | SRAM, DRAM | ROM, Flash, EEPROM, FRAM |
| Speed | fast to read and write | fast to read; slow to write |
| Write cycles | unlimited | limited: about 10 000 to 100 000 for Flash, about 1 000 000 for EEPROM |
| Holds | variables, the stack, buffers | the program, constants, settings and calibration data |
| Cost per byte | higher (SRAM) | lower (Flash) |

Microcontrollers use **SRAM** (static RAM, no refresh needed); DRAM, which needs refreshing, appears only on larger boards. **FRAM** is a newer non-volatile memory with RAM-like write speed and almost unlimited write cycles.

## The memory maps
<!-- bite: 48c108d3-075e-4bc8-a0ec-2338edf3cfa7 -->

**PIC18F452 program memory (Flash):** 0x0000 to 0x7FFF, 32 KB. The **reset vector** is at 0x0000, the high-priority interrupt vector at 0x0008 and the low-priority one at 0x0018; the program follows.

**PIC18F452 data memory (RAM):** the general-purpose registers (your variables) in banks 0 to 5, 0x000 to 0x5FF (6 × 256 = 1536 bytes); the SFRs at 0xF80 to 0xFFF (128 bytes). EEPROM is separate, reached through its own SFRs.

**8051 internal RAM:** register banks 0 to 3 at 0x00 to 0x1F; a bit-addressable area at 0x20 to 0x2F (16 bytes = 128 single bits); general scratch RAM and the stack at 0x30 to 0x7F; and the SFRs at 0x80 to 0xFF. Program memory (4 KB of ROM, 0x0000 to 0x0FFF) is a separate space: the 8051 is a Harvard machine.

## Seeing the memory maps
<!-- bite: e7eab083-5e15-4cb0-b912-93a5b262572f -->

![Three memory maps side by side. PIC18 program Flash: reset vector at 0x0000, high-priority vector 0x0008, low-priority vector 0x0018, then code and constants up to 0x7FFF. PIC18 data RAM: GPRs in banks 0 to 5 from 0x000, unused from 0x600, SFRs from 0xF80. 8051 internal RAM: register banks from 0x00, bit-addressable from 0x20, scratch RAM and stack from 0x30, SFRs from 0x80.](images/ssg434-memory-map.svg)

## What goes where
<!-- bite: 173015c6-b3de-4fea-92b9-6aef69414757 -->

- **Flash:** the program, and constants. In XC8 a `const` table (a seven-segment code table, a sine table) stays in Flash and saves RAM.
- **RAM:** global and static variables, the **stack** (return addresses, local variables, saved registers in interrupts) and buffers.
- **EEPROM:** settings that must survive power-off and change rarely: a thermostat's set-point, a calibration offset, a meter's running total saved once an hour.

The **stack** grows with every nested call and interrupt. On the PIC18 the return-address stack is a separate hardware stack of 31 levels; recursion or deeply nested calls overflow it and reset the chip (a stack-overflow reset). On other chips the stack lives in RAM, and an overflow silently overwrites variables.

## Why the heap is avoided
<!-- bite: 162725eb-999b-470b-ac3f-46a4a20ef33c -->

`malloc()` and `free()` take memory from the **heap** at run time. On a small chip this is avoided because:

- with a few kilobytes, repeated allocation **fragments** the heap: there is free memory in total, but no single piece big enough, and `malloc` fails hours into the run;
- allocation time **varies**, which breaks real-time deadlines;
- a failed allocation has no good recovery in a device nobody is watching.

Instead, memory is allocated **statically** (fixed arrays, decided at build time) or from fixed-size **pools** that an RTOS provides. The same reasoning is behind the lab advice to avoid Arduino's `String` class, which allocates on the heap.

## Worked example: does it fit?
<!-- bite: 55e1d69a-0914-4ddf-a539-b5a880659bdb -->

**What we know:** a data logger on the PIC18F452 keeps the last 200 readings, each a 16-bit number, plus 300 bytes of other variables, and the compiler reserves about 100 bytes for its own use.

**What we want:** whether the RAM is enough.

**Put in the values:** readings $= 200 \times 2 = 400$ bytes. Total $= 400 + 300 + 100 = 800$ bytes. The chip has 1536 bytes of GPR RAM, so it fits with 736 bytes to spare. Keeping 1000 readings ($2000$ bytes) would not fit; they would go to an external EEPROM or SD card.

## A file system on an embedded device
<!-- bite: ce968c90-860d-4e8b-8757-3bf62be82869 -->

When a device must store many records (a logger, a camera), it uses a file system. Implementing one comes down to three steps:

1. **choose the storage medium and its driver:** an SD card (over SPI) or the chip's own Flash, and initialise the low-level block driver that reads and writes sectors;
2. **choose or port a file system and mount it:** FAT for SD cards a PC must read; LittleFS or SPIFFS for internal Flash, which spread writes out (**wear levelling**) and survive power loss;
3. **use the file API:** open, read, write, close, with care for power failure: flush or close after each write, as in the SD-logger lab, so a power cut loses at most the last record.

[[os/07-filesystems-and-storage|Filesystems and Storage]] explains file systems in general.

## Your turn: address bits
<!-- bite: e27dcd40-bbac-4a16-9445-3c60fa4e4dc7 -->

A microcontroller has 64 KB of Flash. How many address bits does its program counter need to reach every byte?

<details><summary>Check</summary>

$64\text{ KB} = 65\,536 = 2^{16}$ bytes, so 16 address bits.

</details>

## Common pitfalls
<!-- bite: 0aa73e99-9efb-4ab7-a4b8-7e3e7ccf1b7e -->

1. **Saving to EEPROM in a fast loop.** A write every second wears out a 1 000 000-cycle EEPROM in under twelve days. Save only when the value changes, or on a slow schedule.
2. **Big local arrays.** They go on the stack and can overflow it; make large buffers `static` or global.
3. **Putting constant tables in RAM.** Declare them `const` so they stay in Flash.
4. **Calling Flash "RAM".** Code runs from Flash; RAM is only for data that changes.

## Check your understanding
<!-- bite: e2593a8d-4299-4797-b8eb-750b97e80ad4 -->

1. <!-- q: mcq id="8bdcfac8-5bce-4b36-8cf0-82968242263b" -->
   Which memory should hold a thermostat's set-point so it survives a power cut?

   - [ ] SRAM
   - [ ] the stack
   - [x] EEPROM
   - [ ] the SFRs

   <details><summary>Answer</summary>

   EEPROM is non-volatile and can be rewritten a byte at a time; SRAM and the stack are volatile.

   </details>

2. <!-- q: mcq id="333ffb42-17af-4bae-a080-4df15a170bfb" -->
   Where are the 8051's SFRs in its internal data memory?

   - [ ] 0x00 to 0x1F
   - [ ] 0x20 to 0x2F
   - [ ] 0x30 to 0x7F
   - [x] 0x80 to 0xFF

   <details><summary>Answer</summary>

   0x80 to 0xFF. The lower 128 bytes are register banks, the bit-addressable area and scratch RAM.

   </details>

3. <!-- q: open id="d599cd10-7ca8-49d4-affb-81e89d8a18c4" -->
   Enumerate the differences between volatile and non-volatile memory used in embedded systems.

   <details><summary>Answer</summary>

   Volatile memory (SRAM, DRAM) loses its contents without power; non-volatile memory (ROM, Flash, EEPROM, FRAM) keeps them. Volatile memory is fast to read and write with unlimited write cycles; non-volatile memory is fast to read but slow to write, and Flash and EEPROM wear out after a limited number of writes. Volatile memory holds variables, the stack and buffers; non-volatile memory holds the program, constants and settings or calibration data. Flash is cheaper per byte than SRAM, so microcontrollers have far more Flash than RAM.

   </details>

## Before moving on
<!-- bite: f82f3d7d-7931-4958-a5b5-10a92ee36743 -->

You can compare memory types, read a memory map, decide what goes where, and plan a file system. **Next:** [[embedded/26-power-and-sleep|26 — Power and Sleep]].

## Related
<!-- bite: 51a2e843-34dd-478c-b8ca-8aa597b7cd54 -->

- [[os/07-filesystems-and-storage|Filesystems and Storage]]: file systems in general
- [[embedded/ssg-434-question-bank|SSG 434 question bank]]: the memory and file-system questions

## About this lesson
<!-- bite: ccbe60d2-a171-400c-9bcd-e20181a18e64 -->

**Level:** Intermediate. **Covers:** volatile and non-volatile memory and their types, the PIC18F452 and 8051 memory maps, what goes in Flash, RAM and EEPROM, the stack, why the heap is avoided, a RAM budget, and the three steps to an embedded file system. **Sources:** the SSG 434 class notes (Units I and II), lab experiments 3 and 10 and the 2020/21 paper. The picture and the sizes come from `scripts/diagrams/embedded_ssg434.py`. Planned on 2026-12-17 in this subject's first lesson list.
