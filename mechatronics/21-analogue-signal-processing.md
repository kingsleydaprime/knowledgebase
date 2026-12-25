---
id: 777d91a0-02a1-43b6-adb9-bd331f686e24
---

# Analogue Signal Processing

**Signal conditioning is what analogue circuits do to a sensor's raw signal — amplify it, invert it if needed, average it over time or strip out fast noise — using op-amps whose gains and time constants you set with resistors and capacitors.**

[[mechatronics/20-karnaugh-maps|Lesson 20]] ended with digital logic. This lesson goes back to the analogue chain from [[mechatronics/05-sensors-and-transducers|lesson 5]]: before a sensor's millivolts can be counted ([[mechatronics/22-counters-and-timers|lesson 22]]) or minimised, they must be scaled and cleaned. Everything here is paper design — no circuit is wired, no oscilloscope is switched on — and every gain and cut-off below is a calculation you can check by hand and in the runnable check. Real op-amps saturate, drift and oscillate; the limits bite names those behaviours instead of hiding them.

## Before you start
<!-- bite: 30fbf9ba-1ba3-4400-8335-383bbd9ff878 -->

You should know the instrumentation chain and signal conditioning ([[mechatronics/05-sensors-and-transducers|Sensors and Transducers]]), sensitivity in units ([[mechatronics/06-sensor-performance-characteristics|Sensor Performance Characteristics]]), and the electrical elements from the analogies ([[mechatronics/18-electrical-systems-and-analogies|Electrical Systems and the Two Analogies]]). You need Ohm's law and simple rearrangement.

After this lesson you will be able to:

1. calculate non-inverting and inverting op-amp gains from two resistors, and predict the output voltage;
2. calculate an integrator's or differentiator's output from its time constant;
3. calculate a first-order low-pass cut-off frequency and say what it does to noise above it.

**Honesty box:** paper calculations only. The resistor and capacitor values are teaching values; a real build also checks supply rails, slew rate and stability, in that order — the limits bite lists them.

## What analogue signal processing is
<!-- bite: b7d86059-8eff-43ad-b3c1-d49b4e1d0cd2 -->

A sensor rarely hands you a friendly voltage. A thermistor divider ([[mechatronics/09-measuring-temperature|lesson 9]]) might swing $0.3\ \text{V}$ over the whole range you care about, buried in $50\ \text{Hz}$ hum and amplifier noise. 
## Conditioning: amplify, filter, average
<!-- bite: 204f667b-6f5c-40d9-a218-52b7b9423e87 -->

Analogue signal processing is the set of small circuits that stand between sensor and converter and fix exactly that: **amplify** the useful part to fill the converter's range, **filter** out what changes too fast to be signal, **integrate** to average, or **differentiate** to get a rate.

## The workhorse: the op-amp
<!-- bite: edb9ceff-27fd-4458-84a7-939a705584a7 -->

The workhorse is the operational amplifier — op-amp — a differential amplifier with enormous open-loop gain that becomes predictable the moment you feed part of its output back through resistors.

## Think of it like this
<!-- bite: 0144bb25-c77c-4a69-b63e-f4acc2c12140 -->

Think of a microphone chain at a concert. The mic signal is tiny and noisy; the desk amplifies it (gain), the mixing board's tone controls cut the hiss above the music (filtering), and a compressor could smooth the loud parts (averaging/integrating). Nobody shouts into the speaker directly. A sensor signal deserves the same courtesy before it meets a converter.

**Where the analogy stops working.** A sound desk will happily distort creatively. An op-amp saturates hard at its supply rails and slews at a fixed maximum volts-per-second; push it past either and the output is not "creatively clipped", it is simply wrong. The calculations below always end by asking whether the answer fits the rails.

## Terms used in analogue signal processing
<!-- bite: 7465e199-c4bc-48ab-a81c-df1a8da80816 -->

1. **Op-amp**: this is an amplifier with two inputs (inverting, marked −, and non-inverting, marked +) and one output. With negative feedback its gain is set almost entirely by external resistors, not by the chip.
2. **Non-inverting amplifier**: this is the circuit that amplifies without flipping sign: input to the + pin, a resistor divider from output back to the − pin sets the gain.
3. **Inverting amplifier**: this is the circuit that amplifies and flips sign: input through an input resistor to the − pin, + pin grounded, feedback resistor sets the gain.
4. **Virtual earth**: this is the inverting node of a feedback op-amp. It stays near $0\ \text{V}$ (it does not move, though current flows into it through the resistors).
5. **Integrator**: this is an inverting amplifier with a capacitor in the feedback path. Its output ramps in proportion to input over time: it averages.

## More terms used in analogue signal processing
<!-- bite: 29410114-e7ee-43aa-ba8d-ecf38b6556d1 -->

6. **Differentiator**: this is the dual circuit, capacitor in the input path. Its output is proportional to how fast the input is changing.
7. **Time constant**: this is $RC$ for a resistor–capacitor pair, in seconds. It sets integration/differentiation speed and, for a filter, the cut-off.
8. **Cut-off frequency, $f_c$**: this is the frequency where a low-pass filter's gain falls to $1/\sqrt{2} \approx 0.71$ of its low-frequency gain. Above $f_c$ the filter increasingly rejects.
9. **Saturation**: this is the output hitting the supply rail and going no further, however large the input demands. Every design check ends here.

## The op-amp idea: feedback makes it honest
<!-- bite: 7cdce391-58f9-4118-a306-094418f01bcb -->

An op-amp alone amplifies by an unpredictable factor in the thousands. Wrap feedback around it and the circuit behaves as if the two inputs were equal (the comparator the chip is constantly, internally performing). That single ideal — *with negative feedback, the − and + inputs sit at the same voltage* — derives every gain formula in this lesson. Non-inverting: the + pin takes the input, the − pin sees a divider fraction of the output, equality gives the gain. Inverting: the + pin is grounded, so the − node is a virtual earth, and currents through the two resistors must balance. Two circuits, one idea.

## Worked example 1: non-inverting gain
<!-- bite: 0e49db6f-c724-44db-b1f9-e1b9b4d4404e -->

**Formula.** $A = 1 + R_f/R_1$, output $= A \times V_{in}$.

**Knowns:** $R_f = 47\ \text{k}\Omega$, $R_1 = 10\ \text{k}\Omega$, $V_{in} = 0.3\ \text{V}$. **Want:** gain and output $= ?$

**Put in the values:** gain $= 1 + 47/10 = \mathbf{5.7}$; output $= 5.7 \times 0.3 = \mathbf{1.71\ \text{V}}$. Note the $1+$: even with $R_f = 0$ (output wired straight back) the gain is $1$, a buffer — the slip of writing gain $= R_f/R_1 = 4.7$ understates every non-inverting design.

![Worked example 1: non-inverting amplifier, Rf = 47 kilohms, R1 = 10 kilohms to ground, gain = 1 + 47/10 = 5.7, so 0.3 V in gives 1.71 V out](images/logic-opamp-noninv.svg)

## Worked example 2: inverting gain (the sign is the point)
<!-- bite: baebfdbe-ee77-4b10-a0af-dfc5a19a1700 -->

**Formula.** $A = -R_f/R_{in}$, output $= A \times V_{in}$.

**Knowns:** $R_{in} = 20\ \text{k}\Omega$, $R_f = 100\ \text{k}\Omega$, $V_{in} = 0.4\ \text{V}$. **Want:** gain and output $= ?$

**Put in the values:** gain $= -100/20 = \mathbf{-5}$; output $= -5 \times 0.4 = \mathbf{-2.0\ \text{V}}$. The minus sign is not decoration: a rising input drives the output negative rail-ward. With $\pm 15\ \text{V}$ supplies this design is comfortable; with a single $5\ \text{V}$ supply it would saturate — the rails check is part of the calculation, every time.

![Worked example 2: inverting amplifier, Rin = 20 kilohms, Rf = 100 kilohms, plus pin grounded; gain = -5, so 0.4 V in gives -2.0 V out](images/logic-opamp-inv.svg)

## Worked example 3: the integrator (a ramp with a budget)
<!-- bite: fd09d043-0928-4aa5-85b5-7736aac1fb09 -->

**Formula.** With feedback capacitor $C$ and input resistor $R$: $V_{out} = -\dfrac{V_{in}\,t}{RC}$ for a held input; $RC$ is the time constant.

**Knowns:** $R = 10\ \text{k}\Omega$, $C = 10\ \mu\text{F}$, $V_{in} = 2\ \text{V}$ held for $t = 0.05\ \text{s}$. **Want:** $V_{out} = ?$

**Put in the values:** $RC = 10^4 \times 10^{-5} = 0.1\ \text{s}$; $V_{out} = -2 \times 0.05 / 0.1 = \mathbf{-1.0\ \text{V}}$. And it keeps ramping: at $0.75\ \text{s}$ it would demand $-15\ \text{V}$ and saturate on $\pm 15\ \text{V}$ rails. Integrators in real instruments are reset or bounded; the unbounded ramp in the picture is the teaching circuit, limits bite below.

## Seeing worked example 3
<!-- bite: 70ec6a74-2fa0-4c81-aa80-446f5dd623a8 -->

![Worked example 3: integrator output ramping down from 0, reaching -1.0 V at 0.05 s with RC = 0.1 s](images/logic-opamp-int.svg)

## Worked example 4: the differentiator (slope in, level out)
<!-- bite: c0d68846-ac28-47d2-92fb-9f1d41c773af -->

**Formula.** $V_{out} = -RC \times dV_{in}/dt$.

**Knowns:** $R = 10\ \text{k}\Omega$, $C = 0.1\ \mu\text{F}$ (so $RC = 1\ \text{ms}$); input ramp rising at $500\ \text{V/s}$. **Want:** $V_{out} = ?$

**Put in the values:** $V_{out} = -0.001 \times 500 = \mathbf{-0.5\ \text{V}}$, constant while the ramp holds. The slip this guards against: a differentiator amplifies fast noise (high slope) far more than slow signal — which is why practical differentiators are always paired with a low-pass. The formula is clean; the circuit is delicate.

![Worked example 4: differentiator on a rising ramp gives a constant -0.5 V output, slope turned into level](images/logic-opamp-diff.svg)

## Worked example 5: low-pass cut-off
<!-- bite: 8b74936d-8b65-4f34-a71b-a7a582c7c474 -->

**Formula.** $f_c = \dfrac{1}{2\pi RC}$.

**Knowns:** $R = 10\ \text{k}\Omega$, $C = 1\ \mu\text{F}$. **Want:** $f_c = ?$

**Put in the values:** $f_c = 1 / (2\pi \times 10^4 \times 10^{-6}) = 1 / 0.0628 = \mathbf{15.9\ \text{Hz}}$. Signals well below $15.9\ \text{Hz}$ pass nearly unattenuated; at $f_c$ the gain is $0.71$ of low-frequency; well above, each decade of frequency loses another factor of ten (first-order roll-off). Choosing $f_c$ is choosing what counts as noise — a design decision, stated as a number.

![Worked example 5: first-order low-pass gain falling past the cut-off at 15.9 Hz for R = 10 kilohms, C = 1 microfarad](images/logic-opamp-filter.svg)

## Runnable check
<!-- bite: e1e70362-ca4e-4a31-b0d1-616287e738b8 -->

The gain and cut-off arithmetic, in one program. Save it as `signal_check.py` and run `python3 signal_check.py`:

```python
# signal_check.py — run: python3 signal_check.py
import math

def noninv_gain(rf, r1):
    return 1 + rf / r1


def inv_gain(rf, rin):
    return -rf / rin


def cutoff_hz(r, c):
    return 1 / (2 * math.pi * r * c)


print(noninv_gain(47e3, 10e3))          # 5.7
print(inv_gain(100e3, 20e3))            # -5.0
print(round(cutoff_hz(10e3, 1e-6), 1))  # 15.9 Hz
```

You should see `5.7`, `-5.0` and `15.9` — worked examples 1, 2 and 5 recomputed.

## Common pitfalls and traps
<!-- bite: 629af50b-1839-4805-a03a-5e99f224893a -->

1. **Dropping the $1+$ in non-inverting gain.** Gain is $1 + R_f/R_1$; the $R_f = 0$ buffer ($A = 1$) is the proof.
2. **Losing the inverting sign.** $-R_f/R_{in}$ — rising input, falling output. The sign is a design feature (phase), not a typo.
3. **Forgetting the rails.** Worked example 2 needs negative output; on a single positive supply it saturates. Always compare $|V_{out}|$ with the rails.
4. **Integrating forever.** An integrator ramps until it saturates. Real designs reset it, bound it, or leak it deliberately.
5. **Differentiating noise.** Slope amplification means spikes dominate. Pair differentiation with filtering, or expect garbage at high gain.
6. **Confusing $RC$ tolerance with $f_c$ tolerance.** $f_c$ inherits the looser of $R$ and $C$ tolerances (often ±20 % for capacitors) — quote cut-offs accordingly.

## Limits: ideal op-amps, real rails
<!-- bite: 9a996e0d-1022-46a7-852f-96aa1f150412 -->

- **Saturation and slew.** Outputs stop at the rails (minus a volt or two) and cannot change faster than the slew rate. Both are datasheet numbers that cap the ideal formulas.
- **Offset and drift.** Real op-amps add millivolts of their own offset, amplified by the same gain. At gain 5.7 that is tolerable; at gain 1000 it is the signal.
- **Stability.** Capacitive loads and high gains can make op-amps oscillate. The ideal gain formulas assume a stable, compensated circuit.
- **First-order filters are gentle.** One RC pair gives −20 dB/decade past cut-off. Rejecting interference hard needs more poles — same $f_c$ idea, cascaded.

## Check your understanding
<!-- bite: f3caf010-ffe1-4fa7-a97c-0ba183f94231 -->

Try each one before you open the answer.

1. <!-- q: mcq id="af14f5fd" -->
   With negative feedback, what sets an op-amp circuit's gain?

   - [x] The external resistors (and, for filters/integrators, capacitors), under the condition that the two inputs sit equal
   - [ ] The op-amp chip's internal gain, printed on the datasheet headline
   - [ ] The supply voltage

   <details><summary>Answer</summary>

   The external components. Feedback forces the inputs together (virtual earth on the inverting side), so resistor ratios — not the chip's thousands-times open-loop gain — set the result.

   </details>

2. <!-- q: gap id="fe6a2848" answers="virtual earth|virtual ground;same|equal" -->
   In an inverting amplifier the + pin is grounded, so the − node acts as a ___: it stays near 0 V while current flows through the resistors, because the inputs are held ___ by feedback.

   <details><summary>Answer</summary>

   Virtual earth, the same (equal). Current in through $R_{in}$ must leave through $R_f$, none entering the op-amp inputs — that current balance *is* the gain formula.

   </details>

3. <!-- q: mcq id="70a58f2a" -->
   An integrator's output has ramped to the negative rail. What most likely happened, and what is the standard cure?

   - [x] It integrated for too long ($-V_{in}t/RC$ grew past the rail); reset it periodically or bound the ramp
   - [ ] The capacitor failed open-circuit
   - [ ] The gain was too low

   <details><summary>Answer</summary>

   The ramp is unbounded by design. Real integrators are reset each cycle (e.g. by a switch or the next lesson's counters), or given a deliberate leak resistor.

   </details>

4. <!-- q: open id="07699167" -->
   A sensor swings $0.2\ \text{V}$ peak-to-peak and must fill a $0$–$5\ \text{V}$ converter centred at $2.5\ \text{V}$. Sketch the conditioning plan in words: which circuit type, roughly what gain, and what else besides gain?

   <details><summary>Answer</summary>

   Amplify (non-inverting, gain about $5/0.2 = 25$ to use the span, e.g. $1 + R_f/R_1 = 25$) and level-shift so the swing centres on $2.5\ \text{V}$ instead of $0\ \text{V}$, plus a low-pass filter with $f_c$ above the signal band but below the noise. Gain without the shift would clip the negative half against the $0\ \text{V}$ rail: the rails check decides the topology, not gain alone.

   </details>

5. <!-- q: mcq id="aee5498f" -->
   A first-order low-pass has $f_c = 100\ \text{Hz}$. A $100\ \text{Hz}$ interference tone and a $5\ \text{Hz}$ signal both enter. What happens to each, approximately?

   - [x] Signal passes nearly intact; tone is reduced to about 0.71 of its low-frequency gain — and far above $f_c$ it would fall faster
   - [ ] Both are cut completely at $f_c$
   - [ ] The tone passes better because it is stronger

   <details><summary>Answer</summary>

   At $f_c$ gain is $1/\sqrt2 \approx 0.71$, not zero — first-order filters roll off gently. The $5\ \text{Hz}$ signal (well below $f_c$) passes essentially unattenuated.

   </details>

## Check your understanding: worked problems
<!-- bite: f462567b-dc0c-4b9c-bfe9-b966b587bef4 -->

Fresh numbers, paper only.

1. <!-- q: exact id="b5dd7793" answer="4" tolerance="0.01" -->
   A non-inverting amplifier has $R_f = 33\ \text{k}\Omega$ and $R_1 = 11\ \text{k}\Omega$. What is its gain?

   <details><summary>Answer</summary>

   $A = 1 + 33/11 = 1 + 3 = \mathbf{4}$.

   </details>

2. <!-- q: exact id="5f461fcd" answer="-4" tolerance="0.01" -->
   An inverting amplifier has $R_f = 68\ \text{k}\Omega$ and $R_{in} = 17\ \text{k}\Omega$. What is its gain?

   <details><summary>Answer</summary>

   $A = -68/17 = \mathbf{-4}$.

   </details>

3. <!-- q: exact id="46bc4cba" answer="15.39" sigfigs="3" -->
   A low-pass filter uses $R = 4.7\ \text{k}\Omega$ and $C = 2.2\ \mu\text{F}$. What is its cut-off frequency, in hertz, to three significant figures?

   <details><summary>Answer</summary>

   $f_c = 1/(2\pi \times 4700 \times 2.2 \times 10^{-6}) = \mathbf{15.4\ \text{Hz}}$.

   </details>

4. <!-- q: exact id="e8cc7eb6" answer="-2" tolerance="0.01" -->
   An integrator has $R = 20\ \text{k}\Omega$, $C = 5\ \mu\text{F}$ ($RC = 0.1\ \text{s}$). A held input of $1\ \text{V}$ is applied for $0.2\ \text{s}$ from zero. What is the output, in volts?

   <details><summary>Answer</summary>

   $V_{out} = -V_{in}t/RC = -1 \times 0.2 / 0.1 = \mathbf{-2\ \text{V}}$.

   </details>

## Practice — independent task
<!-- bite: 2e369b94-1742-466b-9e15-6d0520636445 -->

Paper design only — no circuit is wired.

1. **Scale a sensor.** A pressure sensor gives $10$–$60\ \text{mV}$ over its range into a $0$–$5\ \text{V}$ converter. Choose a non-inverting gain that maps $60\ \text{mV}$ to about $4.5\ \text{V}$, pick standard-ish resistor values giving that gain, and state the output at $10\ \text{mV}$.
2. **Filter the hum.** Add a first-order low-pass before the converter with $f_c = 10\ \text{Hz}$: choose $R$ and $C$ ($RC = 1/(2\pi f_c)$), and state the gain at $50\ \text{Hz}$ hum relative to DC.
3. **Bound an integrator.** Your integrator (worked example 3 values) integrates a $0.5\ \text{V}$ offset error continuously. After how long does it hit a $-12\ \text{V}$ rail, and what reset interval prevents it?

**Done when** gains show the $1+$ where it belongs, the filter is specified by an $RC$ product, and the integrator task ends in a time in seconds with a reset rule.

## Before moving on
<!-- bite: f974c8bf-ef88-44ec-9c8e-b862f88be30e -->

You are done when you can set inverting and non-inverting gains from resistor ratios, ramp an integrator and differentiate a slope from $RC$, place a cut-off frequency — and check every answer against the rails.

Recap: non-inverting $1 + R_f/R_1$; inverting $-R_f/R_{in}$ on a virtual earth; integrator $-V_{in}t/RC$; differentiator $-RC\,dV/dt$; $f_c = 1/(2\pi RC)$; saturation ends every honest calculation.

**Next:** [[mechatronics/22-counters-and-timers|Counters and Timers]] adds the digital side of acquisition: counting these conditioned pulses and timing events with counters and timer circuits.

## Related
<!-- bite: 015ffa07-549d-4060-aae5-d11c2d7c6a75 -->

- Previous: [[mechatronics/20-karnaugh-maps|20 — Karnaugh Maps and Boolean Minimisation]] — the digital logic this analogue conditioning feeds.
- [[mechatronics/05-sensors-and-transducers|Sensors and Transducers]]: the conditioning stage in the instrumentation chain.
- [[mechatronics/18-electrical-systems-and-analogies|Electrical Systems and the Two Analogies]]: the R, L, C element laws behind these circuits.

## About this lesson
<!-- bite: 2d32876d-59b2-4e86-8bfb-c99c22723473 -->

**Level:** introductory, Ohm's law and rearrangement. It covers op-amp amplifiers, integrators, differentiators and first-order low-pass filtering as sensor signal conditioning, each with worked examples, a runnable check, and paper-only practice — no circuit is built or measured. It is the first of section F (signals, actuators and control), after [[mechatronics/20-karnaugh-maps|Karnaugh Maps and Boolean Minimisation]].

**Source:** planned from the SSG 415 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide (amplifiers and op-amp circuits that condition a sensor's signal). Teaching values are stated as such; every pictured number is asserted in `scripts/diagrams/mechatronics_logic.py`.
