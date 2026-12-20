---
id: 78ba4665-2ebd-44c0-aafb-1ebf315f52d3
---

# Timers and Counters

**A timer is a hardware register that counts clock ticks by itself, setting a flag when it overflows, so firmware can measure and make exact time intervals without wasting the CPU in busy loops; fed from a pin instead of the clock, the same register counts events.**

## Before you start
<!-- bite: 73e6c909-5f3b-40fd-a4cf-bfa7f0e4dbb9 -->

You should have read [[embedded/12-digital-input-and-output|12 — Digital Input and Output]], and [[embedded/02a-the-pic18-and-the-8051|02a — The PIC18 and the 8051]] for the PIC's instruction cycle, $T_{cy} = 4/F_{osc}$.

After this lesson you will be able to:

1. explain how a timer counts, what a prescaler does and what overflow means;
2. calculate a timer's overflow time from the clock, prescaler and preload;
3. choose a prescaler and preload for a required interval, and write T0CON;
4. describe Timer1 with a watch crystal and Timer2 as the PWM time base;
5. state the benefits and challenges of software delays.

## What a timer is
<!-- bite: 15415d15-f780-4b5d-9e31-0e209549549c -->

A **timer** is a counter register (8 or 16 bits) that adds one on every tick of its clock. When it passes its maximum (255 or 65 535) it **overflows** back to 0 and sets an **interrupt flag**. The tick can come from the instruction clock, divided down by a **prescaler**, which makes it a timer; or from an external pin, which makes it a **counter** of events (pulses from a flow meter, say).

This lesson builds the overflow-time formula, works four examples with the PIC18's Timer0, then looks at Timer1, Timer2 and why software delays are a poor substitute.

## Think of it like this
<!-- bite: 7e29dcf0-f54d-4532-9858-893daae3bb7c -->

A timer is a kitchen egg-timer that ticks on its own while you do other things, and rings when it reaches the end. You don't stand and count seconds; you set it and get on with the cooking.

The **prescaler** is a gear that makes it tick slower: one click of the egg-timer for every 4, 8 or 256 ticks of the clock. The **preload** is where you start the dial: starting part-way round makes it ring sooner. Where it stops matching: the egg-timer stops when it rings; a hardware timer wraps to 0 and keeps counting, so firmware must reload the preload each time.

## Timer0 on the PIC18
<!-- bite: 0c8cf98b-247c-49bc-86db-7ca0516eb676 -->

Timer0 is set up by **T0CON**:

| Bit | 7 | 6 | 5 | 4 | 3 | 2 to 0 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Name | TMR0ON | T08BIT | T0CS | T0SE | PSA | T0PS2:T0PS0 |
| Meaning | 1 = run | 1 = 8-bit, 0 = 16-bit | 0 = instruction clock, 1 = T0CKI pin | edge for the pin | 0 = use the prescaler | prescale: 000 = 1:2, 001 = 1:4, … 111 = 1:256 |

The count is in TMR0L (and TMR0H in 16-bit mode). On overflow the hardware sets **TMR0IF** in INTCON.

## The overflow-time formula
<!-- bite: 321fdcac-03da-4741-9227-ade95f28dc86 -->

With the instruction clock as the source, each count takes $\frac{4}{F_{osc}} \times \text{prescale}$, and starting from the preload the timer needs $2^n - \text{preload}$ counts to overflow, where $n$ is 8 or 16 bits:

$$T_{\text{overflow}} = \frac{4}{F_{osc}} \times \text{prescale} \times (2^n - \text{preload})$$

Turned round, the preload for a wanted time $T$ is $\text{preload} = 2^n - \dfrac{T}{(4/F_{osc}) \times \text{prescale}}$, and the fraction must come out a whole number that fits in $n$ bits.

## Seeing a timer count
<!-- bite: 59cb46dc-2ad5-492b-aca4-434ad06f7178 -->

![Timer0 in 8-bit mode as a sawtooth: the count rises from the preload 6 to 255, then overflows to 0, sets TMR0IF and is reloaded with 6, three times over. One ramp is 250 counts of 4 µs, 1 ms.](images/ssg434-timer.svg)

## Worked example 1: the longest 8-bit interval at 8 MHz
<!-- bite: ae6a3efe-74b0-479f-8cc5-96c9e7852d84 -->

**Formula:** $T = \frac{4}{F_{osc}} \times \text{prescale} \times (256 - \text{preload})$.

**What we know:** $F_{osc} = 8$ MHz, prescale 1:256, preload 0, 8-bit.

**What we want:** the overflow time and T0CON.

**Put in the values:** $4/(8 \times 10^6) = 0.5\ \mu\text{s}$; $T = 0.5\ \mu\text{s} \times 256 \times 256 = 32.768$ ms. T0CON: TMR0ON = 1, T08BIT = 1, T0CS = 0, T0SE = 0, PSA = 0, T0PS = 111: $1100\,0111_2 = C7_{16}$.

## Worked example 2: a 1 ms tick
<!-- bite: 230dd4de-f1d1-4a1f-885c-a3823ff32891 -->

**What we know:** $F_{osc} = 4$ MHz, 8-bit mode, prescale 1:4; we want an overflow every 1 ms.

**What we want:** the preload and T0CON.

**Put in the values:** one count $= (4/(4 \times 10^6)) \times 4 = 4\ \mu\text{s}$. Counts needed $= 1\text{ ms}/4\ \mu\text{s} = 250$. Preload $= 256 - 250 = 6$. T0CON $= 1100\,0001_2 = C1_{16}$. This is the picture above: reload 6 after every overflow.

## Worked example 3: 100 ms in 16-bit mode
<!-- bite: 37d3b1eb-74b9-447e-b459-4b01ad5489b2 -->

**What we know:** $F_{osc} = 8$ MHz, 16-bit mode, prescale 1:4, $T = 100$ ms.

**Put in the values:** one count $= 0.5\ \mu\text{s} \times 4 = 2\ \mu\text{s}$; counts $= 0.1/(2 \times 10^{-6}) = 50\,000$; preload $= 65\,536 - 50\,000 = 15\,536 = 3CB0_{16}$. Write TMR0H = $3C_{16}$ first, then TMR0L = $B0_{16}$ (the PIC18 latches the high byte when the low byte is written). T0CON $= 1000\,0001_2 = 81_{16}$.

## Worked example 4: one second
<!-- bite: d6205bc2-3f6e-4415-9c75-a6c0a493a166 -->

**What we know:** $F_{osc} = 8$ MHz, 16-bit mode, $T = 1$ s.

**Try 1:256:** one count $= 128\ \mu\text{s}$; counts $= 1/(128 \times 10^{-6}) = 7812.5$. Not a whole number, so the timer would drift.

**Try 1:128:** one count $= 64\ \mu\text{s}$; counts $= 15\,625$, a whole number. Preload $= 65\,536 - 15\,625 = 49\,911 = C2F7_{16}$. T0CON $= 1000\,0110_2 = 86_{16}$.

**Check:** the longest Timer0 interval at 8 MHz is 16-bit, 1:256, preload 0: $0.5\ \mu\text{s} \times 256 \times 65\,536 \approx 8.39$ s, so 1 s is in range.

## Using the timer in code
<!-- bite: 67c10879-259b-4ddd-9ce7-32a209f97118 -->

**Fragment (XC8; not run here)**, for example 2's 1 ms tick by polling the flag:

```c
T0CON = 0xC1;                  /* on, 8-bit, instruction clock, 1:4 */
TMR0L = 6;                     /* preload: 250 counts to overflow */
while (1) {
    while (!INTCONbits.TMR0IF);    /* wait for the overflow */
    INTCONbits.TMR0IF = 0;         /* clear the flag: the hardware only sets it */
    TMR0L = 6;                     /* reload at once, before the next tick */
    ms++;                          /* one more millisecond */
}
```

Waiting on the flag still blocks; lesson 15, on interrupts, lets the timer interrupt the program instead.

## Timer1 and Timer2
<!-- bite: ae17f1c3-f134-4011-b206-ec7e888cc18a -->

**Timer1** is a 16-bit timer (TMR1H:TMR1L), set up by **T1CON**: TMR1ON (run), TMR1CS (clock source), T1CKPS1:0 (prescale 1, 2, 4 or 8), T1OSCEN (turn on its own oscillator for a 32.768 kHz watch crystal) and T1SYNC. With the watch crystal it counts the crystal directly: $65\,536/32\,768 = 2$ s per overflow, or exactly 1 s with a preload of $8000_{16}$. It keeps running in sleep, so it makes a **real-time clock**.

**Timer2** is 8-bit with a prescaler and postscaler (T2CON). It counts up to the value in **PR2**, then resets to 0: the period is set without reloading. It is the time base for **PWM**: period $= (PR2 + 1) \times 4\,T_{osc} \times \text{prescale}$. At 8 MHz, PR2 = 124 and 1:4: $125 \times 4 \times 0.125\ \mu\text{s} \times 4 = 250\ \mu\text{s}$, a 4 kHz PWM.

## Software delays: benefits and challenges
<!-- bite: 454e3089-f6db-4fa4-bffe-8df1c97c29f9 -->

A **software delay** is a loop that wastes a known number of instruction cycles. A loop that takes 4 cycles per pass at 8 MHz takes $4 \times 0.5 = 2\ \mu\text{s}$, so 1 ms is 500 passes. XC8's `__delay_ms()` builds such loops from `_XTAL_FREQ`.

**Benefits:** no hardware timer needed, and very simple to write and understand.

**Challenges:**

- the **CPU is busy** doing nothing: it cannot react to other inputs, and it wastes power;
- the **timing is fragile**: it depends on the clock frequency (the same 500 passes take 2 ms at 4 MHz), on the compiler's optimisation, and on interrupts that steal cycles in the middle.

Use software delays for short waits (an LCD's microseconds); use timers for anything the program must keep doing while it waits.

## Your turn: a 10 ms tick
<!-- bite: 1d053656-784c-4191-992c-1e8a05336f93 -->

At $F_{osc} = 8$ MHz with Timer0 in 8-bit mode, find a prescaler and preload for a 10 ms overflow.

<details><summary>Check</summary>

Counts needed $= 10\text{ ms} / (0.5\ \mu\text{s} \times \text{prescale})$, and must be at most 256. Prescale 1:128: $10^{-2}/(64 \times 10^{-6}) = 156.25$, not whole. Prescale 1:256: $10^{-2}/(128 \times 10^{-6}) = 78.125$, not whole. No 8-bit setting gives exactly 10 ms at 8 MHz. Use 16-bit mode with 1:8: one count $= 4\ \mu\text{s}$, counts $= 2500$, preload $= 65\,536 - 2500 = 63\,036 = F63C_{16}$; or tick at 1 ms (as in example 2, scaled) and count ten ticks.

</details>

## Common pitfalls
<!-- bite: 1950d5da-c973-4ab3-84ec-82f19de98c7d -->

1. **Using $F_{osc}$ instead of $F_{osc}/4$.** The PIC's timer counts instruction cycles, four oscillator clocks each.
2. **Forgetting to reload.** After an overflow the timer starts again from 0, not from your preload.
3. **Forgetting to clear the flag.** TMR0IF stays set until firmware clears it, so the next wait ends at once.
4. **A preload that is not a whole number.** The interval then drifts; change the prescaler.
5. **Writing TMR0L before TMR0H in 16-bit mode.** The high byte is latched when the low byte is written, so write the high byte first.

## Check your understanding
<!-- bite: 210166a4-4cdd-4b40-b556-04d2d289694e -->

1. <!-- q: mcq id="747e8a68-4567-450c-a7bc-968f3663b359" -->
   A PIC runs at 8 MHz. Timer0 is 8-bit with a 1:256 prescaler and preload 0. What is the overflow time?

   - [ ] 8.19 ms
   - [x] 32.768 ms
   - [ ] 65.536 ms
   - [ ] 8.39 s

   <details><summary>Answer</summary>

   $0.5\ \mu\text{s} \times 256 \times 256 = 32.768$ ms.

   </details>

2. <!-- q: mcq id="55a2bae8-0bca-472b-9f88-38d74c55819b" -->
   What does the prescaler do?

   - [ ] sets the value the timer starts from
   - [x] divides the clock so the timer counts more slowly
   - [ ] chooses 8-bit or 16-bit mode
   - [ ] clears the overflow flag

   <details><summary>Answer</summary>

   It divides the timer's input clock by 2, 4, … 256. The preload sets the start value.

   </details>

3. <!-- q: open id="da72b4f0-33cc-448e-bfce-9db967e30624" -->
   Delays between processes can be made with hardware or software delays. State two benefits and two challenges of software delays.

   <details><summary>Answer</summary>

   Benefits: no hardware timer is needed (timers can be kept for other jobs); they are simple to write and to understand. Challenges: the CPU is busy for the whole delay, so it cannot do other work or respond to events, and it wastes power; the delay's length depends on the clock frequency and the compiler's optimisation, and interrupts lengthen it, so it is inaccurate and not portable.

   </details>

## Before moving on
<!-- bite: 9760e10b-97c0-40cb-96a3-8b299e369f2d -->

You can calculate timer intervals, choose prescalers and preloads, and say when a software delay is acceptable. **Next:** [[embedded/14-pwm|14 — PWM]], then [[embedded/15-interrupts-1|15 — Interrupts 1]].

## Related
<!-- bite: d4629e4e-f508-4eda-83c7-df589e78a0c3 -->

- [[embedded/02a-the-pic18-and-the-8051|02a — The PIC18 and the 8051]]: the instruction cycle used in every formula here
- [[embedded/ssg-434-question-bank|SSG 434 question bank]]: the software-delay question

## About this lesson
<!-- bite: 4d3c2d5e-c3c1-4c11-a3c0-6397a905b99d -->

**Level:** Intermediate. **Covers:** timers and counters, prescalers, overflow and its flag, T0CON, the overflow-time formula and its inverse, four Timer0 examples, Timer1 with a watch crystal, Timer2 and the PWM period, and software delays. **Sources:** the SSG 434 class notes (Unit III) and the 2020/21 paper. Every number, and the picture, comes from `scripts/diagrams/embedded_ssg434.py`. Planned on 2026-12-17 in this subject's first lesson list.
