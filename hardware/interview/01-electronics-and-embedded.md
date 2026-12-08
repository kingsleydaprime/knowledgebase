---
id: e0795611-4784-4f8c-a5b5-b7b4cba09efe
kind: interview-bank
---

# Hardware Interview Questions: Electronics and Embedded

These questions check whether you've built boards and written firmware for them, not just read about it: sizing parts with real numbers, wiring buses that work, writing interrupt handlers that don't bite, and finding why a board won't start. Interviewers listen for method and for the failure you've clearly met before.

## Components

### A resistor for an LED
<!-- q: interview id="686a4d8f" level="beginner" hot="2" -->

You want to drive a red LED from a 3.3 V GPIO pin. Size the resistor.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The LED drops its forward voltage (about 2 V for red, about 3 V for blue or white) whatever the current, so the resistor sees only the difference.
- For 10 mA: $R = \dfrac{3.3 - 2.0}{0.010} = 130\ \Omega$, so pick the next standard value up, 150 Ω.
- Then check the pin can supply it: most microcontroller pins allow about 8–20 mA each, with a lower total for the whole port.
- Going over the limit doesn't always fail at once; it slowly damages the chip and causes odd behaviour later, which is worse.

**Follow-up:** Now it's a blue LED with a 3.1 V forward voltage on the same 3.3 V pin. What changes?

**Detail worth adding:** Only 0.2 V is left for the resistor, so the current becomes wildly sensitive to small changes in supply voltage and temperature: a 0.1 V dip halves it. The honest answer is "drive it from 5 V through a transistor, or use a constant-current driver", which shows you've built something rather than only done the arithmetic.

**Revise:** [[hardware/01-electricity|Electricity]].

</details>

### Decoupling capacitors
<!-- q: interview id="0f6424b8" level="intermediate" hot="2" -->

What is a decoupling capacitor, and where does it go?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A chip's current isn't steady: it spikes each time its transistors switch, over nanoseconds.
- The supply and its traces have inductance, so they can't deliver a fast spike; the rail sags, causing resets, corrupted reads and faults that look like firmware bugs.
- A decoupling capacitor is a small local store of charge at the chip that supplies those spikes from millimetres away.
- Placement matters more than value: 100 nF per power pin, as close to the pin as possible, with the shortest path to the ground plane.
- A perfect capacitor at the end of a long trace does nothing, because the trace's inductance is now in series with it.

**Follow-up:** Why do designs use a 100 nF *and* a 10 µF capacitor instead of one big one?

**Detail worth adding:** They cover different speeds. Small capacitors have low inductance and answer the fast spikes; a bulk capacitor (10 µF or more) covers slower, sustained demand but responds too slowly for fast edges because of its higher inductance. "More capacitance is better" is wrong. This is the most-asked hardware question, so get it right.

**Revise:** [[hardware/02-digital-and-analog|Digital and Analog]], [[hardware/10-kicad-basics|KiCad Basics]].

</details>

### Floating pins and pull-ups
<!-- q: interview id="39a38f83" level="beginner" hot="2" -->

What's a floating pin, and why do we use pull-up or pull-down resistors?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- An input pin connected to nothing floats: its voltage is undefined and drifts with electrical noise, even with your hand nearby, so reads are random.
- A pull-up (to VCC) or pull-down (to GND) resistor gives the pin a default level that an active signal can still override.
- The usual wiring is a button between the pin and ground with a pull-up, so the pin reads HIGH when released and LOW when pressed.
- It feels backwards to beginners but is standard, partly because pulling a line low is the reliable direction.

**Follow-up:** Most microcontrollers have internal pull-ups. When aren't they good enough?

**Detail worth adding:** Internal pull-ups are weak (tens of kΩ) and loosely specified, which is fine for a button on the board. For long wires, noisy environments or a bus with a timing requirement like I2C, fit an external resistor of a known value. Knowing that internal ones exist *and* when they fall short is the distinguishing answer.

**Revise:** [[hardware/04-microcontrollers|Microcontrollers]].

</details>

### Debouncing a button
<!-- q: interview id="c5ba3f44" level="beginner" hot="1" -->

Why does a button need debouncing?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A switch's metal contacts physically bounce for about 1–20 ms when pressed, so one press makes a burst of transitions.
- Anything that counts edges counts several presses.
- Software fix: ignore further changes for about 20–50 ms after the first, or require the level to stay the same over several reads.
- Hardware fix: an RC filter followed by a Schmitt-trigger input.

**Follow-up:** Which fix would you choose, and what's the wrong way to do it in software?

**Detail worth adding:** Software in most designs: it costs nothing and you can tune it. Hardware when the signal drives an interrupt you can't afford to enter falsely, or clocks a counter directly. The wrong way is a `delay(50)` inside the interrupt handler, which stalls the whole system.

**Revise:** [[hardware/04-microcontrollers|Microcontrollers]].

</details>

### LDO or switching regulator
<!-- q: interview id="02b1601b" level="intermediate" hot="2" -->

LDO or switching regulator: how do you choose?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- An LDO turns the extra voltage into heat: $P = (V_{in} - V_{out}) \times I$. It's simple, cheap, quiet and makes no switching noise.
- A buck converter switches fast and is 85–95% efficient whatever the drop, but needs an inductor, costs more, takes board space and adds switching noise.
- 12 V to 3.3 V at 500 mA through an LDO wastes $(12 - 3.3) \times 0.5 = 4.35\ \text{W}$: a heater, which will shut down from heat in a small box, so use a buck.
- A Li-ion cell (3.7 V) to 3.3 V at 50 mA wastes only $0.4 \times 0.05 = 0.02\ \text{W}$, so an LDO is clearly right.

**Follow-up:** What is dropout voltage, and why does it matter on a battery?

**Detail worth adding:** An LDO needs its input to stay above its output by a minimum margin (often 0.2–1.2 V) to regulate at all. A 3.3 V LDO fed from a Li-ion cell stops regulating as the cell discharges towards 3.4–3.5 V, so you get less of the battery than its datasheet curve suggests. Mentioning this shows you've thought about the whole discharge, not just the nominal voltage.

**Revise:** [[hardware/01-electricity|Electricity]].

</details>

### Absolute maximum ratings
<!-- q: interview id="dc89adf0" level="beginner" hot="1" -->

What's the difference between absolute maximum ratings and recommended operating conditions on a datasheet?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Absolute maximum is the stress beyond which the part may be permanently damaged; it's not a level you may run at.
- Recommended operating conditions are where the datasheet's performance figures are guaranteed.
- Between the two is a grey zone: the part works, isn't characterised, and fails unpredictably in the field.
- Design to the recommended conditions with margin.

**Follow-up:** Besides the datasheet, what document should you read before using a new chip?

**Detail worth adding:** The manufacturer's reference design or application note. The datasheet gives the limits; the app note shows how they intended it to be wired, with the decoupling, layout and component values they tested. Copying a reference design isn't a shortcut; it's reusing the work of the people who characterised the part.

**Revise:** [[hardware/03-embedded-systems|Embedded Systems]].

</details>

### Crystal load capacitors
<!-- q: interview id="b8fb715c" level="intermediate" hot="1" -->

Why do crystals need load capacitors, and what happens if you get them wrong?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A crystal resonates at its rated frequency only with a specified load capacitance across it.
- The two load capacitors, plus the stray capacitance of the pins and traces, make up that load.
- The usual formula is $C = 2(C_L - C_{stray})$ for each capacitor, with stray capacitance a few pF.
- Wrong values make the oscillator run slightly off frequency or fail to start reliably.

**Follow-up:** Why can a wrong crystal capacitor look like a firmware bug?

**Detail worth adding:** Being slightly off doesn't matter for blinking an LED, but UART needs both ends within a few percent, so the symptom is garbage on the serial port, which people blame on the baud rate setting for hours. It's also why "it works on the breadboard but not on the PCB" happens: the stray capacitance changed.

**Revise:** [[hardware/04-microcontrollers|Microcontrollers]], [[hardware/10-kicad-basics|KiCad Basics]].

</details>

## Buses and signals

### UART, I2C and SPI
<!-- q: interview id="b1fcebed" level="intermediate" hot="2" -->

Compare UART, I2C and SPI. When would you pick each?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- UART: two wires (TX and RX), about 115 kbps typical, one device to one device; for debug consoles and GPS or modem modules.
- I2C: two wires (SDA and SCL), 100–400 kHz, many devices by address; for lots of slow sensors when pins are short.
- SPI: four wires plus one chip-select per device, tens of MHz; for speed: displays, SD cards, radios.
- In one line: I2C buys fewer pins with speed and complexity; SPI buys speed with pins.

**Follow-up:** What's the deeper difference between UART and the other two?

**Detail worth adding:** UART has no clock line. Both ends agree a baud rate in advance and sample on timing alone, which is why a mismatched rate gives garbage instead of an error, and why both ends need reasonably accurate clocks. I2C and SPI are synchronous: the controller sends a clock, so both ends stay aligned by design. That's the real axis they differ on.

**Revise:** [[hardware/05-communication-protocols|Communication Protocols]].

</details>

### I2C pull-ups
<!-- q: interview id="d5548174" level="intermediate" hot="1" -->

Why does an I2C bus need pull-up resistors, and what value do you use?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- I2C lines are open-drain: devices can only pull a line LOW, never drive it HIGH.
- That's deliberate: several devices can share the line, and a device can hold the clock low to stretch it, without two outputs fighting and shorting VCC to ground.
- Something must bring the line back HIGH, and that's the pull-up.
- Typically 4.7 kΩ, a trade-off: too high and the line rises too slowly for the clock (fine at 100 kHz, corrupt at 400 kHz); too low and devices can't sink the current.

**Follow-up:** You add three sensor breakout boards and the bus stops working. Nothing in the firmware is wrong. Why?

**Detail worth adding:** Each breakout carries its own pull-ups, and three in parallel drop the effective resistance to a third (4.7 kΩ becomes about 1.6 kΩ), more than the devices can pull low. Use one pull-up pair per bus, not per device: remove the extras. Naming this failure is a strong signal.

**Revise:** [[hardware/05-communication-protocols|Communication Protocols]].

</details>

### Joining 5 V and 3.3 V
<!-- q: interview id="a4c99a1d" level="intermediate" hot="1" -->

How do you connect a 5 V device to a 3.3 V microcontroller?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Check the direction first.
- 3.3 V output into a 5 V input often needs nothing, because most 5 V logic reads anything above about 2.0 V as HIGH.
- 5 V into a 3.3 V input is the dangerous direction: it can exceed the pin's absolute maximum and damage it.
- Options: a level-shifter chip; a MOSFET bidirectional shifter (the standard trick for I2C); a resistor divider for slow signals; or a pin the datasheet says is 5 V tolerant.

**Follow-up:** Why is a resistor divider fine for a slow UART line but wrong for SPI at 10 MHz?

**Detail worth adding:** The divider's resistance and the pin's capacitance form a low-pass filter. At slow speeds the edges are still sharp enough; at 10 MHz the edges are rounded so much that bits are misread. "It depends on the edge rate" is the answer of someone who has looked at it on a scope.

**Revise:** [[hardware/02-digital-and-analog|Digital and Analog]].

</details>

### ADC resolution and aliasing
<!-- q: interview id="d631f408" level="intermediate" hot="1" -->

What does ADC resolution mean, and what is aliasing?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- An $n$-bit ADC divides its reference voltage into $2^n$ steps: 12 bits over a 3.3 V reference gives $3.3 / 4096 \approx 0.8\ \text{mV}$ per step.
- Resolution is relative to the reference, so a noisy or drifting reference ruins accuracy however many bits you paid for.
- Aliasing: sampling below twice the highest frequency in the signal (the Nyquist rate) makes high-frequency content show up as a fake low-frequency signal.
- After sampling, the fake signal can't be told from real data, so the fix is an analog low-pass filter *before* the ADC, not filtering in software afterwards.

**Follow-up:** You bought a 16-bit ADC. How many bits do you really get?

**Detail worth adding:** Often far fewer. On a noisy board with a poor reference, a 16-bit ADC may give 10 useful bits. The honest number is the effective number of bits (ENOB), which includes noise and distortion. Treating the headline bit count as what you'll get is a beginner tell.

**Revise:** [[hardware/02-digital-and-analog|Digital and Analog]].

</details>

### PWM as an analog output
<!-- q: interview id="60aa1d00" level="intermediate" hot="1" -->

How does PWM produce an "analog" output?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- PWM switches fully on and fully off at a fixed frequency and varies the duty cycle, the fraction of time it's on.
- The average output is proportional to the duty cycle.
- An LED looks dimmer because your eye averages it; a motor runs slower because its winding's inductance averages the current.
- For a real analog voltage, low-pass filter it with an RC circuit, or use a DAC.

**Follow-up:** How do you choose the PWM frequency for an LED and for a motor?

**Detail worth adding:** For an LED, above about 100 Hz to avoid visible flicker, and much higher if a camera may film it, because cameras catch flicker your eye misses. For a motor, above about 20 kHz to push the switching whine above human hearing. Saying *why* each threshold exists is the difference.

**Revise:** [[hardware/04-microcontrollers|Microcontrollers]].

</details>

## Firmware

### Inside an interrupt handler
<!-- q: interview id="cfc7069e" level="intermediate" hot="2" -->

What must you not do inside an interrupt handler?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Keep it short and never block: the rest of the system waits while it runs, and interrupts of equal or lower priority are held off.
- Don't allocate memory, take a lock that normal code might hold, call `printf` or serial output, busy-wait, or do anything with unbounded run time.
- The standard pattern: set a flag or push into a ring buffer in the handler, and do the real work in the main loop or a task.
- A variable written by the handler and read by the main loop must be `volatile`, or the compiler may keep it in a register and the loop never sees the change.

**Follow-up:** Does `volatile` make the shared variable safe?

**Detail worth adding:** No. It makes changes *visible*, not *atomic*. A 32-bit counter on an 8-bit microcontroller takes several instructions to read, and the interrupt can change it halfway through, giving a torn value. Read it with interrupts briefly disabled. The `volatile` bug also has a telltale sign: it disappears at `-O0` and appears at `-O2`, and people misdiagnose it as a hardware fault.

**Revise:** [[hardware/03-embedded-systems|Embedded Systems]], [[hardware/04-microcontrollers|Microcontrollers]].

</details>

### Bare metal or an RTOS
<!-- q: interview id="0e39d82d" level="advanced" hot="1" -->

Bare metal or an RTOS: when is an RTOS worth it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Bare metal is a `while(1)` loop plus interrupts: full control, little overhead and easy to predict.
- It degrades once you have several activities with different timing needs, because everything becomes hand-written state machines sharing one loop.
- An RTOS gives tasks, priorities, preemptive scheduling, and queues and semaphores, so each activity is written as if it had the CPU to itself.
- The costs: RAM for each task's stack, scheduler overhead, and new bugs such as priority inversion, stack overflow and races between tasks.
- Use an RTOS for several independent activities with different deadlines, especially if any of them block; stay bare metal for one loop plus interrupts, or when scheduler jitter is unacceptable.

**Follow-up:** What does "real-time" actually mean?

**Detail worth adding:** Deterministic deadlines, not "fast". A system that responds in 10 ms *every time* is more real-time than one averaging 1 ms with occasional 50 ms spikes. Caring about the worst case over the average is the same instinct as watching p99 latency rather than the mean on a server.

**Revise:** [[hardware/03-embedded-systems|Embedded Systems]].

</details>

### A board that won't power on
<!-- q: interview id="eb42f64d" level="advanced" hot="2" -->

A new board doesn't power on. Walk me through your diagnosis.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Look and smell before applying power: reversed polarity, a solder bridge, a cracked part, something already burnt.
- With power off, check continuity: is VCC shorted to GND? If so, find the short before powering again.
- Power it first from a bench supply with a current limit, so a fault makes the supply limit politely instead of destroying the board.
- Measure each rail in order (input, after the regulator, at the far end of the board) against the schematic; the first wrong rail bounds the problem.
- Then the prerequisites: reset line held correctly, crystal oscillating (check with a scope), boot-mode pins strapped right; only then suspect firmware.

**Follow-up:** What's the general principle behind that order?

**Detail worth adding:** Bisection: each measurement should halve the space where the fault can be, cheapest and least destructive tests first, with the schematic open the whole time. It's the same method as debugging a network layer by layer, and interviewers care about it far more than about any specific component.

**Revise:** [[hardware/09-putting-it-all-together|Putting It All Together]].

</details>

## Related
<!-- bite: fbde48a6-b1f6-47b0-9dc5-61e8f78bb82d -->
- [[hardware/index|Hardware course]]: the notes these come from
- [[hardware/interview/02-rf-and-iot|RF and IoT bank]]: the wireless and systems half
- IoT Bridge PCB: cite this; a real board beats any answer here
- [[INTERVIEW|Interview index]]
