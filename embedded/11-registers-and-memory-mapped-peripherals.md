---
id: 961bf4a0-e007-4be6-9a76-6bc618c36b16
---

# Registers and Memory-Mapped Peripherals

**A peripheral, such as a port, a timer or an ADC, is controlled through a handful of registers at fixed memory addresses: firmware makes a pin do something by setting, clearing or toggling bits in those registers.**

## Before you start
<!-- bite: 60d4c7f7-bc99-4757-b739-92b06b6500af -->

You should have read [[embedded/10-how-code-gets-onto-the-chip|10 — How Code Gets onto the Chip]], and know binary and hexadecimal. [[embedded/02a-the-pic18-and-the-8051|02a — The PIC18 and the 8051]] introduces SFRs.

After this lesson you will be able to:

1. explain memory-mapped and isolated (port) I/O;
2. set, clear, toggle and test single bits with masks;
3. declare and use an 8051 SFR in Keil C, and write and read a port;
4. set a PIC pin's direction and value with TRIS, PORT and LAT, and toggle an LED.

## What a memory-mapped peripheral is
<!-- bite: e1cac9e6-4f2f-4106-9c6c-c0d967d8a36d -->

With **memory-mapped I/O**, a peripheral's registers sit at addresses in the processor's ordinary memory map. The CPU reaches them with the same instructions it uses for variables: writing a byte to address 0x90 on an 8051 sets the eight pins of port 1. Microcontrollers (8051, PIC, AVR, ARM) all work this way.

The alternative is **isolated** or **port-mapped I/O**: devices have their own separate address space, reached only with special instructions (`IN` and `OUT` on the 8085 and x86), and a control line (M/IO) tells the bus whether an address means memory or a device. This lesson works with memory-mapped registers and the bit operations that drive them.

## Think of it like this
<!-- bite: a67ea7d1-d7c0-464d-b9b7-de3f86d97787 -->

A register is a row of eight light switches on a wall, numbered 7 on the left to 0 on the right. Each switch is wired to one thing: one pin, one enable, one flag. To turn on the light on switch 3 you flip that switch and leave the other seven exactly as they were.

Where it stops matching: you cannot reach out and flip one switch. The CPU reads all eight, changes one in the copy, and writes all eight back. The bit operations below are how you change one without disturbing the rest.

## Memory-mapped against isolated I/O
<!-- bite: 31bdb877-a95c-4e92-bb86-836ebcc760fe -->

| | Memory-mapped | Isolated (port) I/O |
| :--- | :--- | :--- |
| Address space | shared with memory | separate I/O space |
| Instructions | ordinary loads, stores, arithmetic | special `IN` and `OUT` only |
| Telling them apart | the address range | an M/IO control line |
| Effect on memory | uses up some addresses | all memory addresses free |
| Used in | microcontrollers, ARM | 8085, 8086 and x86 PCs |

Because a memory-mapped register is just an address, C can use it like a variable, and every C operator (`|`, `&`, `^`) works on it.

## Bit masks: set, clear, toggle, test
<!-- bite: 89281426-31cd-4f21-9f20-1561feda44f7 -->

A **mask** is a number with a 1 in each bit position you want to act on. `1 << n` is a mask for bit $n$.

| To… | Write | Why it works |
| :--- | :--- | :--- |
| set bit $n$ | `REG |= (1 << n);` | OR with 1 forces a 1; OR with 0 leaves the bit alone |
| clear bit $n$ | `REG &= ~(1 << n);` | `~` flips the mask to all 1s except bit $n$; AND with 0 forces a 0 |
| toggle bit $n$ | `REG ^= (1 << n);` | XOR with 1 flips; XOR with 0 leaves alone |
| test bit $n$ | `if (REG & (1 << n))` | the result is non-zero only if the bit is 1 |

The **read-modify-write** in each line is the switch picture: read all eight bits, change one, write all eight back.

## Worked example: three operations on one register
<!-- bite: ea283433-1ca3-4195-b052-12ecc55cbd7a -->

**Start:** `PORTB` holds $5A_{16} = 0101\,1010_2$.

- **Set bit 0:** $0101\,1010 \,|\, 0000\,0001 = 0101\,1011 = 5B_{16}$.
- **Clear bit 6:** the mask $\sim 0100\,0000 = 1011\,1111$; $0101\,1010 \,\&\, 1011\,1111 = 0001\,1010 = 1A_{16}$.
- **Toggle bit 3:** $0101\,1010 \oplus 0000\,1000 = 0101\,0010 = 52_{16}$.
- **Test bits 4 and 2:** bit 4 is 1, bit 2 is 0.

## Seeing the bits change
<!-- bite: 90dd2c8e-4712-4873-92f2-b48844c26fa6 -->

![Four rows of eight bit boxes: PORTB = 0x5A; after setting bit 0, 0x5B with bit 0 highlighted; after clearing bit 6, 0x1A with bit 6 highlighted; after toggling bit 3, 0x52 with bit 3 highlighted.](images/ssg434-bits.svg)

Each row starts again from $5A_{16}$; only the highlighted bit changes.

## SFRs in Keil C for the 8051
<!-- bite: 0dba2a81-746f-4c2a-bfb0-fc5eb03711b3 -->

The Keil C51 compiler adds the keyword `sfr` to name a special function register at a fixed address. A header file for the 8051 family declares the ports:

```c
/* BYTE registers */
sfr P0 = 0x80;
sfr P1 = 0x90;
sfr P2 = 0xA0;
sfr P3 = 0xB0;
```

After that, `P1` is used like a variable, but reading or writing it reads or drives the eight pins of port 1. (`sbit` names a single bit, for example `sbit LED = P1^0;`.)

## Worked example: write 00001111 to port 1, then read it
<!-- bite: b1ce3f41-f626-4770-bf5d-70451e113d97 -->

**Fragment (Keil C51; not run here):**

```c
sfr P1 = 0x90;          /* port 1 is the SFR at 0x90 */
unsigned char x;

void main(void) {
    P1 = 0x0F;          /* write 0000 1111: P1.0-P1.3 high, P1.4-P1.7 low */
    P1 = 0xFF;          /* write 1s first, so the pins can be read as inputs */
    x = P1;             /* read the eight pins of port 1 into x */
    while (1);          /* an embedded program never returns */
}
```

**Why `0xFF` before reading:** the 8051's ports are **quasi-bidirectional**. A pin driven to 0 is pulled hard low and would always read 0; a pin written 1 is only weakly pulled up, so an outside signal can pull it low and the read sees the real input. Writing 1s to a port makes it an input.

## Direction and value on the PIC
<!-- bite: 5bbe4cae-bc0d-4ed9-b69e-726777714afb -->

PIC ports have separate registers for direction and value:

- **TRISx** sets each pin's direction: **1 = input, 0 = output**;
- **PORTx** reads the pins' actual levels;
- **LATx** (PIC18) holds the value driven on output pins. Write outputs through LAT: a read-modify-write on PORT reads the pin, and a heavily loaded pin may read wrong and be written back wrong.

XC8 also gives named bits: `TRISBbits.TRISB3`, `LATBbits.LATB3`, `PORTBbits.RB3`.

## Worked example: toggle an LED on RB3 every second
<!-- bite: dd39ac37-df89-4b30-ac35-10187e9e1c29 -->

**The question (2023/24 exam):** toggle an LED on RB3 of a PIC16F877A, with an 8 MHz crystal, every 1 s.

**Fragment (XC8; not run here):**

```c
#define _XTAL_FREQ 8000000      /* tells __delay_ms() the clock: 8 MHz */
#pragma config FOSC = HS, WDTE = OFF, PWRTE = ON, BOREN = ON, LVP = OFF, CPD = OFF, WRT = OFF, CP = OFF
#include <xc.h>

void main(void) {
    TRISBbits.TRISB3 = 0;       /* RB3 is an output (0 = output) */
    PORTBbits.RB3 = 0;          /* start with the LED off */
    while (1) {
        PORTBbits.RB3 = !PORTBbits.RB3;   /* flip the LED */
        __delay_ms(1000);                 /* wait 1 s */
    }
}
```

**The decisions:** `FOSC = HS` because an 8 MHz crystal is in the high-speed range; `WDTE = OFF` because nothing clears the watchdog; `_XTAL_FREQ` must match the crystal or the delay is wrong. The PIC16 has no LAT register, so the output goes through PORTB.

## Your turn: a direction mask
<!-- bite: c71276f8-62da-4215-b7fd-675dc8330e24 -->

On a PIC18, make RD0 to RD3 outputs and RD4 to RD7 inputs with one assignment. Then write the line that sets only RD2 high.

<details><summary>Check</summary>

`TRISD = 0xF0;` ($1111\,0000_2$: the top four bits 1 for inputs, the bottom four 0 for outputs). Then `LATD |= (1 << 2);` sets RD2 without changing the other pins.

</details>

## Common pitfalls
<!-- bite: 41e64f82-635c-4f9f-b54c-aaa1ab0e5a0e -->

1. **Writing `REG = (1 << n)` to set one bit.** That clears the other seven. Use `|=`.
2. **Clearing with `& (1 << n)`.** That keeps only bit $n$. The mask must be inverted: `& ~(1 << n)`.
3. **Forgetting TRIS.** A PIC pin is an input after reset; writing to LAT does nothing on the pin until its TRIS bit is 0.
4. **Reading an 8051 port without writing 1s first.** A pin last written 0 always reads 0.

## Check your understanding
<!-- bite: 1217f336-98de-466c-b79f-beb0a320d08c -->

1. <!-- q: mcq id="21f0c237-7836-40aa-82fa-c2c97d8d1654" -->
   `LATC` holds $3C_{16}$. What does it hold after `LATC &= ~(1 << 2);`?

   - [ ] $3E_{16}$
   - [x] $38_{16}$
   - [ ] $04_{16}$
   - [ ] $34_{16}$

   <details><summary>Answer</summary>

   $3C = 0011\,1100$; clearing bit 2 gives $0011\,1000 = 38_{16}$.

   </details>

2. <!-- q: mcq id="14e10a79-013d-455f-a3e7-0ff22740f11e" -->
   What separates isolated I/O from memory-mapped I/O?

   - [ ] isolated I/O is faster
   - [x] isolated I/O has its own address space and special IN and OUT instructions
   - [ ] memory-mapped I/O needs special instructions
   - [ ] memory-mapped I/O cannot be used from C

   <details><summary>Answer</summary>

   Isolated I/O uses a separate address space and its own instructions; memory-mapped registers are ordinary addresses.

   </details>

3. <!-- q: open id="cf026e35-788b-4e15-883c-b33d52f91b65" -->
   An SFR header for an 8051 declares `sfr P1 = 0x90;`. Write lines of C to write 00001111 to port 1 and then read port 1.

   <details><summary>Answer</summary>

   `P1 = 0x0F;` writes 0000 1111. To read, first `P1 = 0xFF;` (writing 1s makes the quasi-bidirectional pins inputs), then `x = P1;` with `unsigned char x;` declared. End `main` with `while (1);`.

   </details>

## Before moving on
<!-- bite: 0e08e9a5-d6ab-43e7-b428-e4105db89855 -->

You can set, clear, toggle and test bits, and drive a port on the 8051 and the PIC. **Next:** [[embedded/12-digital-input-and-output|12 — Digital Input and Output]], buttons, pull-ups and debouncing.

## Related
<!-- bite: fd02b36c-21d1-4104-872a-927d9c7e63f3 -->

- [[embedded/02a-the-pic18-and-the-8051|02a — The PIC18 and the 8051]]: the SFR tables for both chips
- [[embedded/ssg-434-question-bank|SSG 434 question bank]]: the port-1 and LED-toggle questions

## About this lesson
<!-- bite: a71a3495-992e-419b-b92e-6ed2e1d9732e -->

**Level:** Beginner. **Covers:** memory-mapped against isolated I/O, bit masks and read-modify-write, Keil `sfr` declarations, writing and reading an 8051 port, PIC TRIS, PORT and LAT, and the RB3 LED toggle with its configuration bits. **Sources:** the SSG 434 class notes (Units I to III) and the 2020/21 and 2023/24 papers. The picture and the mask arithmetic come from `scripts/diagrams/embedded_ssg434.py`. Planned on 2026-12-17 in this subject's first lesson list.
