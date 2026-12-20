---
id: 03f4e512-7747-4b59-8d2d-746e9fef853e
---

# ADC and DAC

**An analogue-to-digital converter (ADC) turns a voltage into a whole number the firmware can use, and a digital-to-analogue converter (DAC) turns a number back into a voltage; their resolution and reference voltage set how fine each step is.**

## Before you start
<!-- bite: 3427c837-f2b9-4fd7-a806-7fd2b9c0d86e -->

You should have read [[embedded/15-interrupts-1|15 — Interrupts 1]] and [[embedded/11-registers-and-memory-mapped-peripherals|11 — Registers and Memory-Mapped Peripherals]]. [[hardware/02-digital-and-analog|Digital and Analog]] explains the two kinds of signal.

After this lesson you will be able to:

1. explain resolution, reference voltage and step size;
2. convert an ADC reading to a voltage and a voltage to the expected reading;
3. turn a sensor reading into a physical value;
4. set up the PIC18's 10-bit ADC (ADCON0, ADCON1, the A/D clock) and read a channel;
5. work out a DAC's output voltage.

## What an ADC and a DAC are
<!-- bite: 0597dcdc-1c7d-4fe3-b248-c42f99cce55f -->

Most sensors give a **voltage** that varies smoothly: a temperature sensor, a potentiometer, a light-dependent resistor. A processor only handles numbers. An **ADC** samples the voltage and gives a number between 0 and $2^n - 1$, where $n$ is its number of bits. A **DAC** does the reverse: a number in, a voltage out.

This lesson builds the conversion formula, works through sensor examples, sets up the PIC18's ADC in C, and ends with a short look at DACs.

## Think of it like this
<!-- bite: 58e61979-ae89-4fa3-b0a3-452d578bbfaa -->

An ADC is a measuring jug with lines marked on it. A 10-bit ADC has 1024 marks between empty (0 V) and full (the reference voltage). It doesn't tell you the exact level of the water, only which mark it has reached.

More bits means more marks and finer readings. A higher reference means the jug is bigger, so each mark is further apart. Where it stops matching: the ADC takes a short time to read the level, and the input must hold still while it does (the acquisition time).

## Resolution and step size
<!-- bite: c881db3b-9410-449d-ae93-a62c9087ca4a -->

An $n$-bit ADC has $2^n$ codes, from 0 to $2^n - 1$. With a reference voltage $V_{ref}$, the input range 0 to $V_{ref}$ is split into steps, and the reading $D$ stands for the voltage

$$V_{in} = D \times \frac{V_{ref}}{2^n - 1}$$

where $D$ is the code and $n$ the number of bits. A 10-bit ADC with a 5 V reference has steps of $5/1023 \approx 4.89$ mV. (Some datasheets divide by $2^n$ instead; the difference is one step, under 0.1% at 10 bits.)

## Seeing the steps
<!-- bite: 8dc6708f-2bf4-4bb7-a2ea-46d76f2d137a -->

![A staircase graph of code against input voltage for a 3-bit converter: eight codes 000 to 111, each a flat step, following the dashed straight line from 0 V to Vref. One step is Vref/(2^n − 1); for 10 bits at 5 V about 4.89 mV.](images/ssg434-adc.svg)

A 3-bit converter is drawn so the steps show; a 10-bit one has 1024 steps, too fine to see.

## Worked example 1: reading to voltage
<!-- bite: dbe5b8a6-1e1d-4a79-a8f4-4f8d24576e16 -->

**Formula:** $V_{in} = D \times V_{ref}/(2^n - 1)$.

**What we know:** 10-bit ADC, $V_{ref} = 5$ V, reading $D = 512$.

**What we want:** the input voltage.

**Put in the values:** $V_{in} = 512 \times 5/1023 = 2.502$ V, just over half the reference, as a reading just over half of 1023 should be.

## Worked example 2: a temperature sensor
<!-- bite: ce380e0c-4235-4e39-9f76-0860dfb88c18 -->

**What we know:** an LM35 gives 10 mV per °C. The 10-bit ADC with a 5 V reference reads $D = 62$.

**What we want:** the temperature.

**Put in the values:** $V_{in} = 62 \times 5/1023 = 0.3030$ V. Temperature $= 0.3030/0.010 = 30.3$ °C.

**Going the other way:** a 3.3 V input should read $3.3 \times 1023/5 = 675.2$, so 675.

## The PIC18's 10-bit ADC
<!-- bite: db114d5d-708e-40b4-bd5d-ee045cb307bd -->

- **ADCON0:** bits 7 to 6 ADCS1:ADCS0 (A/D clock, with ADCS2 in ADCON1); bits 5 to 3 CHS2:CHS0 (which channel, AN0 to AN7); bit 2 GO/DONE (set to start, the hardware clears it when finished); bit 0 ADON (turn the ADC on).
- **ADCON1:** bit 7 ADFM (1 = right-justified: the 10-bit result sits in the low bits); bit 6 ADCS2; bits 3 to 0 choose which pins are analogue.
- **The result** is in ADRESH:ADRESL. Right-justified, it is `(ADRESH << 8) + ADRESL`, 0 to 1023.
- **The A/D clock** $T_{AD}$ must be at least the datasheet minimum, 1.6 µs on the PIC18F452. Choose $F_{osc}/2$, /8, /16, /32 or /64 (or the internal RC) to meet it. One 10-bit conversion takes 12 $T_{AD}$.

## Worked example 3: choosing the A/D clock
<!-- bite: 7b66c9c0-3fa9-43e9-8338-1b3af8e8cc98 -->

**What we know:** $F_{osc} = 8$ MHz, so $T_{osc} = 0.125\ \mu\text{s}$; $T_{AD}$ must be at least 1.6 µs.

**Try $F_{osc}/8$:** $T_{AD} = 8 \times 0.125 = 1$ µs. Too short.

**Try $F_{osc}/16$:** $T_{AD} = 16 \times 0.125 = 2$ µs. Long enough, and the fastest that is. One conversion takes $12 \times 2 = 24$ µs.

$F_{osc}/16$ is ADCS2:ADCS1:ADCS0 = 101: ADCS2 = 1 in ADCON1, ADCS1:ADCS0 = 01 in ADCON0.

## Reading a channel in C
<!-- bite: d3853097-4216-4991-af1f-7295e538b4c7 -->

**Fragment (XC8, PIC18F452; not run here)**, the class notes' routine:

```c
#define _XTAL_FREQ 8000000
void ADC_Init(void) {
    ADCON0 = 0x41;    /* ADCS1:0 = 01, channel 0, ADON = 1 */
    ADCON1 = 0xC0;    /* ADFM = 1 right-justified, ADCS2 = 1: Fosc/16; all pins analogue */
}
unsigned int ADC_Read(unsigned char ch) {
    ADCON0 &= 0xC5;               /* clear the channel bits CHS2:0, keep the rest */
    ADCON0 |= ch << 3;            /* select channel ch */
    __delay_ms(2);                /* acquisition: let the sampling capacitor charge */
    GO_nDONE = 1;                 /* start the conversion */
    while (GO_nDONE);             /* the hardware clears it when done (12 T_AD) */
    return (ADRESH << 8) + ADRESL;   /* 10-bit result, 0 to 1023 */
}
```

Selecting channel 3 leaves ADCON0 $= (41 \,\&\, C5) \,|\, (3 \ll 3) = 59_{16}$.

## The DAC
<!-- bite: ddc732a4-0bab-46cc-a87b-1e8cd9100e1a -->

A **DAC** turns an $n$-bit number $D$ into a voltage, $V_{out} = D \times V_{ref}/2^n$ for the common R-2R ladder type. An 8-bit DAC with a 5 V reference gives 2.5 V for $D = 128$ and 1.25 V for $D = 64$. Uses: audio output, setting a reference level, driving an analogue control input.

Many microcontrollers have no DAC. They make an analogue level with **PWM** and a resistor–capacitor filter: the average of a fast on–off signal is the duty cycle times the supply.

## Your turn: a 3.3 V system
<!-- bite: aa8e7aa6-ced6-4387-af31-a147c2f6e4c9 -->

A 10-bit ADC with a 3.3 V reference reads 310. What is the input voltage?

<details><summary>Check</summary>

$310 \times 3.3/1023 = 1.000$ V.

</details>

## Common pitfalls
<!-- bite: 47f4b047-bf5b-4d13-a395-392bb33ce20c -->

1. **Using the wrong reference.** If the reference is 3.3 V, dividing by 5 gives every reading wrong by a third.
2. **Reading before the conversion finishes.** Wait until GO/DONE clears.
3. **No acquisition time after changing channel.** The sampling capacitor needs a few microseconds to follow the new input.
4. **An A/D clock that is too fast.** Below the minimum $T_{AD}$ the readings are inaccurate.
5. **Left-justified by mistake.** With ADFM = 0 the 10-bit result is shifted left by 6, so `(ADRESH << 8) + ADRESL` is 64 times too big.

## Check your understanding
<!-- bite: d8d5ba0c-bf49-4c22-b224-45466207e04a -->

1. <!-- q: mcq id="ca2001df-d040-47c6-aeee-73817f8bc397" -->
   What is the step size of a 10-bit ADC with a 5 V reference?

   - [ ] 19.6 mV
   - [x] about 4.89 mV
   - [ ] 0.5 V
   - [ ] 1.22 mV

   <details><summary>Answer</summary>

   $5/1023 \approx 4.89$ mV. 19.6 mV is 8-bit; 1.22 mV is 12-bit.

   </details>

2. <!-- q: mcq id="ebc4ae20-65a5-45a3-82a1-0b695b36e0b3" -->
   At 8 MHz on a PIC18F452 ($T_{AD} \ge 1.6\ \mu\text{s}$), which A/D clock should be chosen?

   - [ ] $F_{osc}/2$
   - [ ] $F_{osc}/8$
   - [x] $F_{osc}/16$
   - [ ] $F_{osc}/64$

   <details><summary>Answer</summary>

   $F_{osc}/16$ gives 2 µs, the fastest setting that meets 1.6 µs. $F_{osc}/64$ also works but is four times slower.

   </details>

3. <!-- q: open id="7540bd97-e21e-4f52-b5d7-11caf9f72a85" -->
   An LM35 (10 mV per °C) is read by a 10-bit ADC with a 5 V reference, giving 82. What is the temperature, and what reading would 25 °C give?

   <details><summary>Answer</summary>

   $82 \times 5/1023 = 0.4008$ V, so about 40.1 °C. At 25 °C the sensor gives 0.25 V: $0.25 \times 1023/5 = 51.15$, so the reading is 51.

   </details>

## Before moving on
<!-- bite: 461f8e89-624a-4d4d-8e02-a80ff5637d0e -->

You can convert between readings and voltages, set up the PIC's ADC and work out a DAC's output. **Next:** [[embedded/18-serial-communication-with-the-usart|18 — Serial Communication with the USART]].

## Related
<!-- bite: 0af3e3cf-3df7-4aa3-8010-6ce3cee205ce -->

- [[hardware/02-digital-and-analog|Digital and Analog]]: analogue and digital signals
- [[embedded/13-timers-and-counters|13 — Timers and Counters]]: Timer2 and PWM, the DAC substitute

## About this lesson
<!-- bite: e07f34ac-9a63-43bf-a98a-d9c7ea1cf30e -->

**Level:** Intermediate. **Covers:** resolution, reference and step size, reading-to-voltage conversion, sensor scaling, the PIC18's ADCON0 and ADCON1, the A/D clock and conversion time, a channel-reading routine, and DACs with the PWM alternative. **Sources:** the SSG 434 class notes (Units II and III) and lab experiment 2. Every number, and the picture, comes from `scripts/diagrams/embedded_ssg434.py`. Planned on 2026-12-17 in this subject's first lesson list.
