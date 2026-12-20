---
id: f30a64a0-fe98-4698-9cb4-bcb54b5ad24a
---

# Digital Input and Output

**A GPIO pin is either an output, driving a load such as an LED high or low, or an input, reading a switch as 1 or 0; inputs need a pull-up or pull-down resistor and debouncing, and several displays can share pins by multiplexing.**

## Before you start
<!-- bite: 3067b583-c7b6-4749-bef4-0c69fd417a31 -->

You should have read [[embedded/11-registers-and-memory-mapped-peripherals|11 — Registers and Memory-Mapped Peripherals]].

After this lesson you will be able to:

1. drive an LED from an output pin and read a button on an input pin;
2. explain why an input needs a pull-up or pull-down resistor;
3. explain switch bounce and debounce a button in software;
4. detect a press (an edge) rather than a held button;
5. multiplex several seven-segment digits and work out the refresh timing and pins saved.

## What digital input and output are
<!-- bite: f9731d7b-0024-4c2b-8b5a-e4c98d38044b -->

A **general-purpose input/output** (GPIO) pin is a pin whose job is chosen by firmware. As an **output** it is connected to the supply (logic 1) or to ground (logic 0), and can light an LED or switch a transistor. As an **input** it reads the voltage on the pin as 1 (near the supply) or 0 (near ground).

This lesson connects the simplest parts, an LED and a push button, then deals with the two problems real buttons bring (floating inputs and bounce), and ends with driving four seven-segment digits from twelve pins.

## Think of it like this
<!-- bite: ec2bb9e4-8441-42d6-884a-f6da22cdaf9d -->

An output pin is a tap: open (1) or shut (0). An input pin is a question asked of a wire: "is there pressure here?" If the wire is not connected to anything, the answer is random, so we fit a weak spring (a resistor) that holds it at a known level until the button pushes it the other way.

Where it stops matching: a button does not close cleanly like a tap. For a few milliseconds its contacts bounce, and the pin reads open-closed-open-closed before it settles.

## Outputs: driving an LED
<!-- bite: 65c27ffb-83e0-46dd-b13b-d6b2f53147f4 -->

An LED needs a series resistor to limit its current. With a 5 V pin, an LED that drops about 2 V and a current of 10 mA, the resistor is $R = (5 - 2)/0.010 = 300\ \Omega$; a standard 330 Ω is used.

- **Active high:** pin to resistor to LED to ground. Writing 1 lights it.
- **Active low:** supply to LED to resistor to pin. Writing 0 lights it.

A pin can only supply a few tens of milliamps (25 mA per pin on a PIC18). Motors, relays and buzzers are driven through a transistor, a Darlington array such as the ULN2003, or a driver chip.

## Inputs: why a pull-up resistor
<!-- bite: a8f609f8-7c96-480a-87c5-d60492d73eff -->

A button joins the pin to ground when pressed. When it is not pressed, the pin is connected to nothing: it **floats**, picks up noise and reads 1 or 0 at random.

- A **pull-up** resistor (about 10 kΩ) from the pin to the supply holds the pin at 1 until the button pulls it to 0. The button is **active low**: pressed reads 0.
- A **pull-down** resistor to ground holds the pin at 0, with the button to the supply: pressed reads 1.

Many chips have built-in pull-ups that firmware turns on: PORTB on the PIC18 (the RBPU bit in INTCON2), `INPUT_PULLUP` on an Arduino.

## Switch bounce
<!-- bite: 9c059f16-a3ce-45a7-9324-d1841d0ae89d -->

When a mechanical switch closes, its metal contacts hit, spring apart and hit again several times over a few milliseconds (typically under 10 ms). A program that reads the pin thousands of times a second sees several presses for one push. That is **bounce**.

Two ways to **debounce**:

- **in hardware:** a resistor and capacitor smooth the signal, often with a Schmitt-trigger input;
- **in software:** accept a change only when the pin has read the same value for long enough. Sample every 5 ms and accept a new level after four equal samples in a row (20 ms).

## Seeing bounce and its cure
<!-- bite: 6aed0634-2bbd-4586-98ee-c977c69b666c -->

![A raw pin signal that drops from 1 to 0 at 10 ms and flips several times until about 17 ms, sampled every 5 ms; below it the debounced signal, which drops once at 35 ms after four low samples in a row at 20, 25, 30 and 35 ms.](images/ssg434-debounce.svg)

The sample at 15 ms caught a bounce and read 1, so the count started again; the change was accepted only after four steady samples.

## Worked example: a debounced press counter
<!-- bite: bf0df31e-f8b1-4830-a60c-d3b153c2fc1d -->

**Fragment (XC8 style; not run here).** The button is on RB0 with a pull-up (pressed reads 0). The function is called every 5 ms from a timer tick.

```c
static unsigned char stable = 1;   /* the accepted level: 1 = released */
static unsigned char count  = 0;   /* how many samples in a row differ from it */
unsigned int presses = 0;

void button_tick(void) {           /* called every 5 ms */
    unsigned char now = PORTBbits.RB0;
    if (now == stable) { count = 0; return; }    /* no change, or a bounce that went back */
    if (++count < 4) return;                     /* not steady for 20 ms yet */
    stable = now;  count = 0;                    /* accept the new level */
    if (stable == 0) presses++;                  /* count only the falling edge: a press */
}
```

**The decisions:** counting only the change to 0 means a button held down for a minute counts once (**edge detection**: compare the new level with the old). Any bounce back resets the count, which is what happened at 15 ms in the picture.

## Multiplexing seven-segment displays
<!-- bite: 4bec9079-3ebf-4ef9-a839-8a383fd28203 -->

A **seven-segment display** has segments a to g (and a dot), one LED each. Lighting the pattern for a digit takes seven outputs: with bit 0 = a up to bit 6 = g, a common-cathode "5" (segments a, c, d, f, g) is $0110\,1101_2 = 6D_{16}$. A common-anode display lights a segment on 0, so its code is the complement.

Four digits wired separately would need $4 \times 8 = 32$ pins. **Multiplexing** wires the segment lines of all digits together (8 pins) and gives each digit's common pin its own transistor (4 pins): 12 pins. Firmware turns on **one digit at a time**, sets its segments, waits a few milliseconds and moves on. If each digit is refreshed more than about 50 times a second, persistence of vision makes all four look lit at once. Dot-matrix and LCD panels are scanned row by row the same way.

## Seeing the multiplexing
<!-- bite: d7b72568-a6de-450e-9d95-daf1af4da754 -->

![A seven-segment digit with segments a to g labelled, and the code 0x6D for 5; next to it, timing waveforms for four digit enables, each high for 5 ms in turn over 20 ms.](images/ssg434-sevenseg.svg)

## Worked example: refresh timing
<!-- bite: 32679bf1-7f0c-4d26-965c-8c74fb9c500b -->

**Formula:** time per digit $= \dfrac{1}{N f}$, where $N$ is the number of digits and $f$ the refresh rate of each digit.

**What we know:** $N = 4$ digits, each refreshed at $f = 50$ Hz.

**What we want:** how long each digit stays on, and the pins needed.

**Put in the values:** $1/(4 \times 50) = 1/200\ \text{s} = 5$ ms per digit, so the firmware switches digits 200 times a second. Pins: 8 segment lines + 4 digit enables = 12, instead of 32.

## Your turn: six digits
<!-- bite: d9edaf05-47ad-493f-ac55-36aac2db531e -->

A clock shows HH:MM:SS on six multiplexed digits, each refreshed at 60 Hz. How long is each digit on, and how many pins do the digits need (with the dot)?

<details><summary>Check</summary>

$1/(6 \times 60) = 1/360$ s, about 2.78 ms per digit. Pins: 8 segment lines + 6 enables = 14 (instead of 48).

</details>

## Common pitfalls
<!-- bite: 529fa4c2-05ba-434a-a2d6-bdee708d77d6 -->

1. **A floating input.** A button with no pull-up reads at random; turn on the internal pull-up or fit one.
2. **No debouncing.** One push counts as several, which breaks counters and menus.
3. **Counting levels instead of edges.** A held button then counts on every loop.
4. **Driving a load straight from a pin.** A relay or motor draws far more than a pin can give; use a transistor or driver chip, with a flyback diode on coils.
5. **Refreshing too slowly.** Below about 50 Hz per digit a multiplexed display flickers.

## Check your understanding
<!-- bite: 32ba4c4f-7017-4d79-b883-6801b51b0c4d -->

1. <!-- q: mcq id="d4f620c6-e2c5-44b4-b7b2-6bf9fb41c389" -->
   A button joins a pin to ground, with a pull-up resistor to 5 V. What does the pin read when the button is pressed?

   - [ ] 1
   - [x] 0
   - [ ] it floats
   - [ ] it depends on the bounce

   <details><summary>Answer</summary>

   Pressing joins the pin to ground, so it reads 0 (active low). The pull-up holds it at 1 when released.

   </details>

2. <!-- q: mcq id="76bd2728-2ebf-4043-83ba-9727462ce614" -->
   Why does a multiplexed display save pins?

   - [ ] each digit has its own segment lines
   - [x] all digits share the segment lines and are lit one at a time
   - [ ] the digits are lit only when a button is pressed
   - [ ] it uses an ADC instead of GPIO

   <details><summary>Answer</summary>

   The segment lines are shared; each digit gets only an enable line, and the digits take turns.

   </details>

3. <!-- q: open id="99bd95f6-48fb-44b6-9398-3b97200f2b8a" -->
   What is switch bounce, and how can it be handled in software?

   <details><summary>Answer</summary>

   When a mechanical switch closes or opens, its contacts bounce for a few milliseconds, so the input flips between 0 and 1 several times. In software, read the pin at intervals (say every 5 ms) and accept a new level only after it has read the same several times in a row (say four, 20 ms), or wait a short delay after the first change and read again. Then act on the edge (the change from released to pressed), not the level.

   </details>

## Before moving on
<!-- bite: 5406a462-a761-4092-9aa6-2fd9dfefed55 -->

You can drive outputs, read buttons safely, debounce them and multiplex a display. **Next:** [[embedded/13-timers-and-counters|13 — Timers and Counters]], making time without busy loops. For a character display, see [[embedded/12a-driving-a-character-lcd|12a — Driving a Character LCD]].

## Related
<!-- bite: 05daf70a-e9b1-4a05-9cba-345578d0ce73 -->

- [[hardware/02-digital-and-analog|Digital and Analog]]: logic levels and what 1 and 0 mean as voltages
- [[embedded/11-registers-and-memory-mapped-peripherals|11 — Registers and Memory-Mapped Peripherals]]: the bit operations used here

## About this lesson
<!-- bite: 8bd36ece-3ba0-4b01-bdff-4909fa3bbeb5 -->

**Level:** Beginner. **Covers:** GPIO outputs and LED resistors, driving larger loads, floating inputs and pull-up or pull-down resistors, switch bounce and software debouncing, edge detection, and multiplexed seven-segment displays with their timing. **Sources:** the SSG 434 class notes (Unit IV case studies) and lab experiment 1. The pictures and timing numbers come from `scripts/diagrams/embedded_ssg434.py`. Planned on 2026-12-17 in this subject's first lesson list.
