---
id: 4ef505e5-61a6-42bf-b33a-e3bd88d52f4f
---

# Counters and Timers

**A counter turns pulses into numbers — $2^n$ states for $n$ bits, counting up each clock edge — and a timer turns a resistor and capacitor into a duration, $1.1RC$ for one pulse or $0.693(R_a + 2R_b)C$ for a repeating one.**

[[mechatronics/21-analogue-signal-processing|Lesson 21]] produced clean analogue signals. Data acquisition now needs numbers and times: how many pulses arrived in a gate, how long to wait, how often to sample. Everything here is paper arithmetic on teaching values — no counter chip is clocked and no timer is wired in this lesson — and the waveforms in the pictures are asserted by the diagram script, state by state.

## Before you start
<!-- bite: 08d97018-5715-4dc3-9643-17cc18e812fc -->

You should know binary counting and logic levels ([[mechatronics/20-karnaugh-maps|Karnaugh Maps and Boolean Minimisation]]) and the conditioned-signal idea ([[mechatronics/21-analogue-signal-processing|Analogue Signal Processing]]). You need powers of two and $f = 1/T$.

After this lesson you will be able to:

1. state a counter's modulus ($2^n$) and divide a clock frequency by it;
2. count pulses over a gate time and recover frequency from count and gate;
3. set a one-shot pulse length and a repeating period with the 555-style $RC$ formulas.

**Honesty box:** paper timing only. Real counter chips have maximum clock rates and reset behaviour; the 555 formulas below are the standard teaching forms for that classic timer IC, used here as the timing model — the limits bite says exactly that.

## What counters and timers are for
<!-- bite: ab35bbaf-6cc5-4857-bfdc-a7825bf4449c -->

Acquisition has two primitive questions: *how many?* and *how long?* 
## Counters answer how many
<!-- bite: 84572a84-e9d8-43af-8709-c1dc953d4299 -->

A counter answers the first: each pulse steps a binary register, and reading the register counts events — wheel teeth, encoder pulses ([[mechatronics/26-smart-actuators|lesson 26]]), clock cycles. A timer answers the second: an $RC$ network charging toward a threshold turns component values into durations — sampling instants, debounce holds, blink periods. Section F's later lessons lean on both constantly: every sequence in [[mechatronics/28-supervisory-and-sequential-control|lesson 28]] waits on timers, and every smart actuator reports position by counting.

## Two teaching devices
<!-- bite: 7cca663d-177f-48ea-8434-bd9d1bef7655 -->

This lesson teaches the arithmetic of both, on the two standard teaching devices: the $n$-bit binary counter and the 555 timer in its monostable (one-shot) and astable (free-running) connections.

## Think of it like this
<!-- bite: c58901bd-371d-44bb-a448-ebdbaeeb50fd -->

A counter is a row of bicycle odometer wheels. Each wheel flips after its neighbour, the whole row cycles through its combinations and then rolls over to zero — a 4-wheel odometer rolls over after 9999, a binary one after 16. A timer is an egg timer: turn the knob (choose $R$ and $C$) and a known interval runs before it pings. Counting wheels gives you *how many*; egg timers give you *how long*; acquisition needs both, running at once.

**Where the analogy stops working.** An odometer wheel rolls over in public. A binary counter that overflows wraps silently to zero — count 17 on a 4-bit counter and it reads 1. That silent wrap (the modulus) is the first arithmetic of this lesson, and the most common counting mistake.

## Terms used in counters and timers
<!-- bite: 38e8f738-6c96-4be6-95ed-158252c1969c -->

1. **Counter**: this is a register that steps by one on each clock pulse. An $n$-bit binary counter holds values $0$ to $2^n - 1$.
2. **Modulus**: this is the number of states before roll-over to zero: $2^n$ for an $n$-bit binary counter. A 4-bit counter has modulus 16.
3. **Clock**: this is the regular pulse train driving the counter. Each rising (or falling) edge advances the count by one.
4. **Gate**: this is the controlled window during which pulses are counted. Count divided by gate time is frequency.
5. **Monostable**: this is a one-shot timer: idle until triggered, then one output pulse of set length, then idle again. “One-shot” is the other name.

## More terms used in counters and timers
<!-- bite: d749ac49-59d0-47fa-bb1b-3261a8628950 -->

6. **Astable**: this is a free-running oscillator timer: output forever high/low in turn, with a set period and no trigger needed.
7. **555 timer**: this is the classic timer IC used here as the teaching model, in monostable ($T = 1.1RC$) and astable ($T = 0.693(R_a + 2R_b)C$) connections.
8. **Period and frequency**: this is $T$ (seconds per cycle) and $f = 1/T$ (cycles per second, hertz). Every timer calculation ends by converting between them.
9. **Duty cycle**: this is the fraction of the period the output spends high. Astable 555 duty cycles are set by the two resistors separately.

## Worked example 1: modulus and frequency division
<!-- bite: 15800d5b-18c6-4113-b1b5-2d97dd278067 -->

**Formula.** Modulus $= 2^n$. The most significant output divides the clock: $f_{out} = f_{in} / 2^n$.

**Knowns:** $n = 4$ bits, clock $1\ \text{MHz}$. **Want:** modulus and divided frequency $= ?$

**Put in the values:** modulus $= 2^4 = \mathbf{16}$ states ($0$–$15$, then $0$ again); $f_{out} = 1\,000\,000 / 16 = \mathbf{62.5\ \text{kHz}}$. Each lower output divides by half as much again ($Q_0$: clock, $Q_1$: /2, $Q_2$: /4, $Q_3$: /16 — note $Q_2$ in the picture is /4 of the clock, completing each cycle every 4 pulses). The slip: calling the modulus “15” because the largest count is 15. Modulus counts states, including zero.

![Worked example 1: four counter outputs Q3 to Q0 with modulus 16; the most significant output divides a 1 MHz clock by 16 to 62.5 kHz](images/logic-counter-wave.svg)

## Worked example 2: counting pulses in a gate
<!-- bite: e31867b3-4bb7-4025-aadd-2b85f34a38c7 -->

**Formula.** $\text{count} = f \times t_{gate}$; rearranged, $f = \text{count} / t_{gate}$.

**Knowns:** $f = 2.5\ \text{kHz}$, gate $0.4\ \text{s}$. **Want:** count $= ?$

**Put in the values:** count $= 2500 \times 0.4 = \mathbf{1000}$. Conversely, $1000$ counts in $0.4\ \text{s}$ is $2500\ \text{Hz}$ — the same division the other way. The resolution limit hides here: $\pm 1$ count of ambiguity is $\pm 1/0.4 = \pm 2.5\ \text{Hz}$ of frequency uncertainty, which is why real counters lengthen the gate for slow signals.

![Worked example 2: a pulse train inside a 0.4 second gate at 2.5 kilohertz gives 1000 counts](images/logic-counter-gate.svg)

## Worked example 3: monostable pulse length
<!-- bite: 7fd2d811-de86-483e-afd9-7be15d92fc17 -->

**Formula.** $T = 1.1RC$ (555 monostable: the capacitor charges to two-thirds of the supply through $R$).

**Knowns:** $R = 100\ \text{k}\Omega$, $C = 10\ \mu\text{F}$. **Want:** $T = ?$

**Put in the values:** $T = 1.1 \times 100\,000 \times 10^{-5} = \mathbf{1.1\ \text{s}}$. One trigger, one $1.1\ \text{s}$ pulse, however long the trigger stays. The slip: using $0.693RC$ here (that constant belongs to the astable's half-supply charging) shortens the pulse by a third and fails the timing spec quietly.

![Worked example 3: monostable output, one pulse of length 1.1 seconds for R = 100 kilohms, C = 10 microfarads](images/logic-timer-mono.svg)

## Worked example 4: astable period and frequency
<!-- bite: 7b2fee23-8ad7-4102-89a8-3e42dfe43ad1 -->

**Formula.** $T = 0.693(R_a + 2R_b)C$; $f = 1/T$.

**Knowns:** $R_a = 10\ \text{k}\Omega$, $R_b = 100\ \text{k}\Omega$, $C = 10\ \mu\text{F}$. **Want:** $T$ and $f = ?$

**Put in the values:** $T = 0.693 \times (10\,000 + 200\,000) \times 10^{-5} = 0.693 \times 2.1 = \mathbf{1.46\ \text{s}}$; $f = 1/1.46 = \mathbf{0.69\ \text{Hz}}$. Note $R_b$ appears twice — once charging, once discharging — the slip of writing $(R_a + R_b)$ instead is the classic astable error.

![Worked example 4: astable waveform with period 1.46 s and frequency 0.69 Hz for Ra = 10 kilohms, Rb = 100 kilohms, C = 10 microfarads](images/logic-timer-astable.svg)

## Runnable check
<!-- bite: a3aea6f7-ce62-49fd-896a-3c676efc1691 -->

All four results recomputed. Save it as `counter_check.py` and run `python3 counter_check.py`:

```python
# counter_check.py — run: python3 counter_check.py

def modulus(bits):
    return 2 ** bits


def mono_s(r_ohms, c_farads):
    return 1.1 * r_ohms * c_farads


def astable_s(ra, rb, c_farads):
    return 0.693 * (ra + 2 * rb) * c_farads


print(modulus(4))                       # 16 states
print(1000000 / modulus(4))             # 62500.0 Hz: 1 MHz clock divided by 16
print(round(mono_s(100e3, 10e-6), 2))   # 1.1 s
print(round(astable_s(10e3, 100e3, 10e-6), 2))  # 1.46 s
```

You should see `16`, `62500.0`, `1.1` and `1.46` — worked examples 1, 3 and 4 in four lines.

## Common pitfalls and traps
<!-- bite: 12070e05-fa22-4b45-8265-087f6e50bb18 -->

1. **Modulus vs maximum count.** A 4-bit counter counts $0$–$15$ but its modulus is 16. Rollover arithmetic uses 16.
2. **Silent overflow.** Counting past modulus wraps to small numbers with no warning. Size the counter or read it before rollover.
3. **Gate resolution.** $\pm1$ count is the uncertainty floor: $\pm 1/t_{gate}$ in hertz. Short gates on slow signals give coarse frequency.
4. **Wrong 555 constant.** Monostable $1.1RC$ (two-thirds threshold); astable $0.693(R_a + 2R_b)C$ (one-to-two-thirds swing, $R_b$ twice). Swapping them mistimes by ~37 %.
5. **Trigger during the pulse.** A monostable ignores (or extends, by type) triggers arriving mid-pulse. State which behaviour the design assumes.
6. **Period/frequency slips.** $f = 1/T$ with $T$ in seconds. Milliseconds in, kilohertz out — convert before dividing.

## Limits: teaching counters, real chips
<!-- bite: f6ed6c4b-239a-44c1-9f0b-0966d9bff668 -->

- **555 formulas are the standard teaching forms** for that IC's thresholds thirds/two-thirds of supply. Other timer ICs and microcontroller timers use different constants and resolutions; the $RC$-to-time idea transfers, the constants must be re-read.
- **Maximum clock rates exist.** Ripple counters slow down at high clock rates because each stage waits for the last; synchronous counters exist for speed. Paper counts assume the clock is legal.
- **Capacitor tolerance is timing tolerance.** Electrolytic $C$ at ±20 % makes ±20 % timing. Precision timing uses film capacitors or crystals — the formulas are exact, the components are not.
- **Counting is not timestamping.** A gate count gives average frequency over the gate, not when individual edges occurred. Event timing needs capture hardware this lesson does not cover.

## Check your understanding
<!-- bite: 02ff8292-2832-4128-aa32-e2bc0a8859b0 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2659a264" -->
   A 4-bit binary counter is clocked continuously. After counting $0,1,\ldots,15$ it shows what next?

   - [x] $0$ again: modulus 16 (states 0–15, then wrap)
   - [ ] $16$ (needs a fifth bit)
   - [ ] It stops until reset

   <details><summary>Answer</summary>

   Modulus $2^4 = 16$ states, $0$ through $15$. The next pulse wraps to $0$ with no flag unless overflow logic is added — the silent-wrap pitfall.

   </details>

2. <!-- q: gap id="ccedb5b4" answers="count;gate" -->
   Frequency is measured by counting pulses for a known ___ time: $f$ equals the ___ divided by the gate time.

   <details><summary>Answer</summary>

   Gate, count. Count $= f \times t_{gate}$ rearranged — worked example 2 in both directions.

   </details>

3. <!-- q: mcq id="557718bb" -->
   Why does a monostable use $1.1RC$ while an astable uses $0.693(\ldots)C$?

   - [x] Different thresholds: monostable charges to two-thirds of supply ($1.1RC$), astable swings between one-third and two-thirds ($0.693$ per leg)
   - [ ] The constants are interchangeable approximations
   - [ ] $1.1$ includes the trigger pulse

   <details><summary>Answer</summary>

   Exponential charging reaches two-thirds in $1.1RC$ but a one-third-to-two-thirds swing takes $0.693RC$ per leg. The constants encode the thresholds, which is why swapping them mistimes by a third.

   </details>

4. <!-- q: open id="2b9c9e7c" -->
   A 4-bit counter clocks a $1\ \text{MHz}$ signal and is read every $1\ \text{ms}$ without resetting. A student reports “frequency = count $= 62$” from the MSB. Name two things wrong with that reading.

   <details><summary>Answer</summary>

   First, the MSB output is the clock divided by 16: its frequency is $62.5\ \text{kHz}$, and counting *that* for $1\ \text{ms}$ gives $62.5$ — the reading conflates the divided output with the input. Second, without reset the counter free-runs and wraps every 16 clocks ($16\ \mu\text{s}$), so a $1\ \text{ms}$-old reading is meaningless modulo 16 unless synchronised to the gate. Gate, count, divide — in that order.

   </details>

5. <!-- q: mcq id="a9fd303a" -->
   Which component tolerance most limits a 555 timer's period accuracy in this lesson's circuits?

   - [x] The capacitor (often ±20 % electrolytic) — period is proportional to $C$
   - [ ] The counter modulus
   - [ ] The supply voltage, which cancels in the threshold ratios

   <details><summary>Answer</summary>

   $T \propto C$ in both formulas, and electrolytic capacitors are loosely tolerated. The thresholds are ratiometric to supply, so supply variation largely cancels — $C$ (and $R$) tolerance is the timing error.

   </details>

## Check your understanding: worked problems
<!-- bite: 0e0861ef-e814-42a4-bfe0-eccf9eacc30f -->

Fresh numbers, paper only.

1. <!-- q: exact id="74bdeefe" answer="64" tolerance="0.01" -->
   What is the modulus of a 6-bit binary counter?

   <details><summary>Answer</summary>

   $2^6 = \mathbf{64}$ states ($0$–$63$).

   </details>

2. <!-- q: exact id="4ed627ba" answer="125" tolerance="0.01" -->
   An $8\ \text{MHz}$ clock feeds a 6-bit counter. What frequency, in kilohertz, appears at its most significant output?

   <details><summary>Answer</summary>

   $8\,000\,000 / 64 = 125\,000\ \text{Hz} = \mathbf{125\ \text{kHz}}$.

   </details>

3. <!-- q: exact id="8353b2f7" answer="1.1374" sigfigs="3" -->
   A monostable uses $R = 47\ \text{k}\Omega$, $C = 22\ \mu\text{F}$. What is its pulse length, $T = 1.1RC$, in seconds (3 s.f.)?

   <details><summary>Answer</summary>

   $T = 1.1 \times 47\,000 \times 22 \times 10^{-6} = \mathbf{1.14\ \text{s}}$.

   </details>

4. <!-- q: exact id="c645cb13" answer="4000" tolerance="0.01" -->
   A pulse train is counted for a gate of $2\ \text{s}$ and gives $8000$ counts. What is its frequency, in hertz?

   <details><summary>Answer</summary>

   $f = 8000 / 2 = \mathbf{4000\ \text{Hz}}$.

   </details>

## Practice — independent task
<!-- bite: 3a14b5ba-de23-44c9-8ea1-a493853e5697 -->

Paper timing only — no chip is clocked.

1. **Size the counter.** A shaft encoder gives $12$ pulses/revolution at up to $3000\ \text{rpm}$. How many pulses per second at top speed, and how many bits must a counter have to count one full second without wrapping?
2. **Set two timers.** (a) A monostable must hold a valve ([[mechatronics/25-hydraulic-and-pneumatic-actuators|lesson 25]]) open for $2.0\ \text{s}$: choose $R$ with $C = 10\ \mu\text{F}$. (b) An astable must blink once per second ($T = 1\ \text{s}$) with $C = 10\ \mu\text{F}$: choose $R_a + 2R_b$.
3. **Gate resolution.** For task 1's top speed, what gate time gives frequency resolution better than $1\ \text{Hz}$? (One count in the gate.)

**Done when** the counter size is justified by states-needed vs $2^n$, both $RC$ choices are solved from the formulas with units, and the gate time is a number of seconds from the $\pm1$-count rule.

## Before moving on
<!-- bite: 8300851a-0587-4baa-a85e-ebdf44678ea1 -->

You are done when you can size a counter by modulus, divide a clock by $2^n$, recover frequency from count and gate, and set both 555-style timings — stating the tolerance the capacitor imposes.

Recap: modulus $2^n$, wraps silently; $f_{out} = f_{in}/2^n$ at the MSB; count $= f \cdot t_{gate}$; monostable $1.1RC$; astable $0.693(R_a + 2R_b)C$, $f = 1/T$.

**Next:** [[mechatronics/23-labview-for-prototyping|LabVIEW for Prototyping]] puts these acquisitions into a graphical program: a virtual instrument whose dataflow reads sensors, counts and times exactly as this lesson's arithmetic does.

## Related
<!-- bite: f61c6fc6-b84c-4fda-aadb-46c6944b6a68 -->

- Previous: [[mechatronics/21-analogue-signal-processing|21 — Analogue Signal Processing]] — the conditioned signals counted here.
- [[mechatronics/20-karnaugh-maps|Karnaugh Maps and Boolean Minimisation]]: binary arithmetic and Gray order behind the counter states.
- [[mechatronics/28-supervisory-and-sequential-control|Supervisory and Sequential Control]]: timers inside sequences.

## About this lesson
<!-- bite: b4a06c54-caeb-41c0-a272-e6c8ec8d164a -->

**Level:** introductory, powers of two and $f = 1/T$. It covers binary counters and modulus, pulse counting over a gate, and 555-style monostable/astable timing, each with worked examples, a runnable check, and paper-only practice — no chip is clocked or wired. It is in section F, after [[mechatronics/21-analogue-signal-processing|Analogue Signal Processing]].

**Source:** planned from the SSG 415 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide (counting pulses and timing events in data acquisition). The 555 formulas are the standard teaching forms for that timer IC; every pictured number is asserted in `scripts/diagrams/mechatronics_logic.py`.
