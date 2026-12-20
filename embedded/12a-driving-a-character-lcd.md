---
id: 1476a343-512b-411f-bd0a-6a0ba39f8bae
---

# Driving a Character LCD

**A 16×2 character LCD with the HD44780 controller shows two lines of sixteen characters; the microcontroller sends it command bytes and character bytes over 4 or 8 data lines, using RS to say which is which and a pulse on EN to latch each one.**

## Before you start
<!-- bite: 6156d9ab-1528-4600-a8ae-fe7f851b058e -->

You should have read [[embedded/12-digital-input-and-output|12 — Digital Input and Output]].

After this lesson you will be able to:

1. name the pins of a 16×2 LCD module and what each does;
2. explain 8-bit and 4-bit modes and why 4-bit is common;
3. use the main commands: function set, display on, clear, entry mode and set cursor;
4. work out the command that moves the cursor to any position;
5. write the steps that send one byte in 4-bit mode.

## What a character LCD is
<!-- bite: 091bfa63-21ab-44c7-bf9b-907216218e38 -->

Seven-segment digits show numbers. What do you use when a device must show words? A **character LCD** module has a glass display and a small controller chip, almost always the **HD44780** or a copy of it. The controller holds the character shapes and a small display memory (DDRAM). The microcontroller never draws pixels: it sends **commands** (clear, move the cursor) and **character codes** (ASCII), and the controller does the rest.

## Think of it like this
<!-- bite: bf8bcf19-cc8b-442c-a7f1-024b1bb1209e -->

The LCD is a typist with a two-line notepad. You hand the typist slips of paper one at a time. A slip marked "instruction" says something like "start a new page" or "go to line 2"; a slip marked "text" says which letter to write next. Each time you tap the typist's shoulder, they read the slip in front of them.

The mark is the **RS** pin, the slip is the **data lines**, and the tap is a pulse on **EN**. Where it stops matching: the typist is slow, so after "clear the page" you must wait about 2 ms before the next slip.

## The pins
<!-- bite: 6306bb6d-445c-4f80-a0af-ddf5362c543d -->

| Pin | Name | Job |
| :--- | :--- | :--- |
| 1, 2 | VSS, VDD | ground and +5 V |
| 3 | VEE (V0) | contrast, from a potentiometer |
| 4 | RS | register select: 0 = command, 1 = data (a character) |
| 5 | RW | 0 = write to the LCD, 1 = read; usually tied to ground |
| 6 | EN | enable: a high-then-low pulse latches the byte on the data lines |
| 7 to 14 | D0 to D7 | data lines |
| 15, 16 | LED+, LED− | backlight |

## 8-bit and 4-bit modes
<!-- bite: a93226f5-afc6-4c35-80e0-64a8a672dc2b -->

In **8-bit mode** each byte goes over D0 to D7 in one EN pulse: 8 data pins plus RS and EN, 10 pins in all. In **4-bit mode** only D4 to D7 are used, and each byte is sent as two **nibbles**, high nibble first, each with its own EN pulse: 4 data pins plus RS and EN, 6 pins. It is a little slower, which does not matter for a display, and saves four pins, so 4-bit mode is the usual choice.

## The main commands
<!-- bite: 2517bb95-07be-4ac5-a195-c72943a94f0e -->

| Command | Hex | Effect |
| :--- | :--- | :--- |
| Function set, 8-bit, 2 lines | $38$ | 8-bit interface, two lines, 5×8 dots |
| Function set, 4-bit, 2 lines | $28$ | 4-bit interface, two lines, 5×8 dots |
| Display on, cursor off | $0C$ | show the text, hide the cursor |
| Clear display | $01$ | blank the screen, cursor home; needs about 2 ms |
| Entry mode | $06$ | move the cursor right after each character |
| Set cursor, line 1 | $80 + c$ | column $c$ (0 to 15) of line 1 |
| Set cursor, line 2 | $C0 + c$ | column $c$ of line 2 |

A start-up routine waits at least 15 ms after power-on, then sends function set, display on, clear and entry mode, in that order. The controller always wakes up in 8-bit mode, so in 4-bit mode the routine first sends the nibble $3$ three times and then $2$ (each with its own EN pulse, a few milliseconds apart) before the $28$ function set.

## Where the characters go
<!-- bite: 7cbb77e2-7dea-4135-a0c3-1c903e7723d1 -->

Set-cursor commands write an address into DDRAM: bit 7 set ($80_{16}$) means "set address", line 1 starts at address $00$ and line 2 at $40_{16}$. So the command is $80_{16} + c$ on line 1 and $80_{16} + 40_{16} + c = C0_{16} + c$ on line 2, where $c$ counts from 0.

## Seeing the wiring and the addresses
<!-- bite: f1c766ff-2c91-460d-a050-982e40cf6c71 -->

![A microcontroller wired to the LCD in 4-bit mode: RD0 to RS, RD1 to EN, RD4 to RD7 to D4 to D7, RW to ground. The display shows HELLO on line 1; the address of positions 0, 5 and 15 is printed under each line: 80, 85, 8F and C0, C5, CF, with line 2 position 5 highlighted.](images/ssg434-lcd.svg)

## Worked example: put "5" on line 2, sixth character
<!-- bite: 34d3b7a7-a73a-4e29-b6dd-8d77c4575617 -->

**What we know:** line 2; the sixth character is column $c = 5$ (columns count from 0); the character "5" is ASCII $35_{16}$.

**What we want:** the two bytes to send, and the nibbles in 4-bit mode.

**Put in the values:**

1. Command: $C0 + 5 = C5_{16}$, with RS = 0. Nibbles: $C$, then $5$.
2. Data: $35_{16}$, with RS = 1. Nibbles: $3$, then $5$.

Each nibble goes on D4 to D7 with its own EN pulse.

## Sending a byte in 4-bit mode
<!-- bite: 23e7f19b-aa60-4637-bc76-031990166110 -->

**Fragment (XC8 style; not run here).** RS on RD0, EN on RD1, D4 to D7 on RD4 to RD7.

```c
static void lcd_nibble(unsigned char n) {
    LATD = (LATD & 0x0F) | (n << 4);   /* put the nibble on RD4-RD7, keep RD0-RD3 */
    LATDbits.LATD1 = 1;                /* EN high ... */
    __delay_us(1);
    LATDbits.LATD1 = 0;                /* ... and low: the LCD latches on this edge */
    __delay_us(50);                    /* most commands finish within about 40 us */
}

void lcd_send(unsigned char byte, unsigned char is_data) {
    LATDbits.LATD0 = is_data;          /* RS: 0 = command, 1 = character */
    lcd_nibble(byte >> 4);             /* high nibble first */
    lcd_nibble(byte & 0x0F);           /* then the low nibble */
}
```

Then `lcd_send(0xC5, 0); lcd_send('5', 1);` puts "5" on line 2 at column 5. After `lcd_send(0x01, 0)` (clear), wait about 2 ms.

## Your turn: an address and a letter
<!-- bite: 77a46dfb-2473-408e-b838-651ebdbceb44 -->

What command moves the cursor to the fourth character of line 1? What two nibbles carry the letter "H" (ASCII $48_{16}$)?

<details><summary>Check</summary>

The fourth character is column 3: $80 + 3 = 83_{16}$. "H" is $48_{16}$: high nibble $4$, then low nibble $8$, sent with RS = 1.

</details>

## Common pitfalls
<!-- bite: 99fe6433-755b-4120-8ccb-83fcc0f0aaff -->

1. **Nothing on the screen.** Most often the contrast (VEE) is wrong: turn the potentiometer until a row of blocks appears.
2. **Counting columns from 1.** The first character is column 0, so the sixth is $C0 + 5$, not $C0 + 6$.
3. **Too little delay after clear.** Clear and return-home take about 2 ms; a character sent sooner is lost.
4. **Low nibble first.** The HD44780 expects the high nibble first in 4-bit mode.
5. **RS the wrong way round.** Text sent with RS = 0 is taken as commands and scrambles the display.

## Check your understanding
<!-- bite: 75338288-23ef-41c6-a592-2bb1d37d782c -->

1. <!-- q: mcq id="0a053a82-3f34-4c8d-bd9b-d7928adcc040" -->
   What does the RS pin select?

   - [ ] read or write
   - [x] command or character data
   - [ ] 4-bit or 8-bit mode
   - [ ] line 1 or line 2

   <details><summary>Answer</summary>

   RS = 0 sends a command, RS = 1 a character. RW selects read or write.

   </details>

2. <!-- q: mcq id="eacd1220-e7c1-4910-8ff4-55f67ea715e1" -->
   Which command puts the cursor at the start of line 2?

   - [ ] $01_{16}$
   - [ ] $80_{16}$
   - [x] $C0_{16}$
   - [ ] $28_{16}$

   <details><summary>Answer</summary>

   Line 2 starts at DDRAM address $40_{16}$; with the set-address bit, $C0_{16}$.

   </details>

3. <!-- q: open id="9b7ed0fb-b2c5-4ccd-9ac6-ccde7be7645b" -->
   Explain the difference between 8-bit and 4-bit modes of an HD44780 LCD, and why 4-bit mode is often used.

   <details><summary>Answer</summary>

   In 8-bit mode each byte is sent on D0 to D7 with one EN pulse, using 10 pins with RS and EN. In 4-bit mode only D4 to D7 are used: each byte is sent as two nibbles, high first, each latched with its own EN pulse, using 6 pins. 4-bit mode is a little slower but saves four microcontroller pins, and display updates are slow enough that the speed does not matter. Function set $28_{16}$ selects it.

   </details>

## Before moving on
<!-- bite: 134895d6-e732-4275-9b4f-6fdc5c3b39b5 -->

You can wire, initialise and write to a character LCD. **Next:** [[embedded/13-timers-and-counters|13 — Timers and Counters]].

## Related
<!-- bite: de918529-20c3-4fe4-a025-4a591a4799c4 -->

- [[embedded/12-digital-input-and-output|12 — Digital Input and Output]]: the output pins this lesson drives
- [[embedded/11-registers-and-memory-mapped-peripherals|11 — Registers and Memory-Mapped Peripherals]]: the masking used in `lcd_nibble`

## About this lesson
<!-- bite: 30167cda-d463-4bef-ad92-69ab51991e90 -->

**Level:** Beginner. **Covers:** the HD44780 16×2 LCD's pins, 8-bit and 4-bit modes, the start-up commands, DDRAM addresses and set-cursor commands, and sending bytes as nibbles. **Sources:** the SSG 434 class notes (Unit III). The picture and the addresses come from `scripts/diagrams/embedded_ssg434.py`. An optional lesson (letter suffix) so the subject's plan is not renumbered.
