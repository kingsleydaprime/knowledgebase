---
id: 5b18ed7a-4358-4b5d-962a-fa833cddc071
---

# Designing a Sensor System

**A sensor system is designed stage by stage — measurand, sensor, conditioning, converter, reading — with a budget at every stage: range, sensitivity, resolution from the converter's bits, sampling from the signal's frequency, and error from every stage combined.**

[[mechatronics/09-measuring-temperature|Lesson 9]] to [[mechatronics/11-measuring-pressure-and-flow|lesson 11]] measured one thing each, on paper. This lesson joins them up. Still no hardware is in your hand: this is the complete paper design of a measurement — the specification, the stage budgets and the checks — that you would finish before buying or wiring anything, and that an examiner can mark without a laboratory.

## Before you start
<!-- bite: 8a2d53c6-1dc7-4381-b2d4-023fe1acda99 -->

You should know the instrumentation chain ([[mechatronics/05-sensors-and-transducers|Sensors and Transducers]]), the performance numbers ([[mechatronics/06-sensor-performance-characteristics|Sensor Performance Characteristics]]), datasheet checking by ratios ([[mechatronics/07-choosing-and-classifying-sensors|Choosing and Classifying Sensors]]), error propagation ([[mechatronics/08-measurement-uncertainty|Measurement Uncertainty and Error Propagation]]), and one measurand each from [[mechatronics/09-measuring-temperature|lesson 9]]–[[mechatronics/11-measuring-pressure-and-flow|lesson 11]]. You need powers of two and square roots.

After this lesson you will be able to:

1. budget a measurand's range against a sensor's range, stage by stage;
2. turn converter bits into a voltage step and a measurand step;
3. choose a sampling rate from the signal's highest frequency;
4. multiply stage sensitivities into one chain sensitivity and check the output fits the converter;
5. combine stage errors into one budget and name the weak stage.

**Honesty box:** this is a paper design. The budgets below use teaching numbers exactly as [[mechatronics/09-measuring-temperature|lesson 9]]–[[mechatronics/11-measuring-pressure-and-flow|lesson 11]] did; a real design substitutes the chosen parts' datasheet numbers into the same five checks, then buys the parts.

## What a sensor system is
<!-- bite: d4384e13-e42e-4f74-ab4f-f0187297a66e -->

A sensor alone measures nothing a computer can use. The *system* is the whole chain from [[mechatronics/05-sensors-and-transducers|lesson 5]], designed as one object.

Each stage has one job and one budget. The measurand stage fixes *what and how much* (range). The sensor fixes sensitivity and its own accuracy. Conditioning scales and cleans. The converter's bits fix the smallest step the reading can show. Sampling fixes whether fast changes survive into numbers at all. Design is checking every budget, in order, because a weak stage spoils strong stages before and after it — the lesson this whole section has been walking towards.

## Seeing the whole chain
<!-- bite: ea92a17e-bf82-4774-8d86-cde18441d2ad -->

![A complete sensor system stage by stage: measurand, sensor, signal conditioning, analogue-to-digital converter and reading, each stage with its own budget to check](images/model-design-chain.svg)

## Think of it like this
<!-- bite: af6ce37f-1333-4de9-b3c3-047cd7cf6bcd -->

Think of a relay race. The baton is your measurement, handed runner to runner: sensor to amplifier to converter to display. A brilliant first runner cannot rescue a teammate who drops the baton, fumbles the exchange, or runs the wrong way. Designing the system is picking each runner to a standard, and checking the handovers — range into the amplifier, voltage into the converter, samples into the computer.

**Where the analogy stops working.** Runners tire independently; measurement stages interact. Too much gain early makes the converter saturate and throws the signal away, which no later stage can recover. The budgets below are mostly handover checks, and saturation is the drop that ends the race.

## Terms used in sensor system design
<!-- bite: 21bb829f-80fa-4001-81f9-e99a1c5a6955 -->

1. **Measurand specification**: this is the written requirement — what quantity, over what range, how accurately, how fast it changes. It comes first, before any part is chosen.
2. **Span**: this is the width of a range, largest minus smallest. A sensor covering $0$ to $100\ ^\circ\text{C}$ has a span of $100\ ^\circ\text{C}$; a job needing $-10$ to $110\ ^\circ\text{C}$ spans $120\ ^\circ\text{C}$.
3. **Resolution step**: this is the smallest change the reading can show. For a converter it is set by the span divided by the number of codes: $\text{step} = \text{span} / (2^{\text{bits}} - 1)$.

## More terms used in sensor system design
<!-- bite: 07598554-1da1-4c1b-b85e-c03f983f8d4b -->

Three more budget words the examples use:

4. **Sampling rate**: this is how often, per second, the converter takes a reading, in hertz. A signal changing at $f$ hertz needs sampling above $2f$ (the Nyquist rule) or its shape is lost.
5. **Chain sensitivity**: this is the overall volts-per-unit of the whole chain — sensor sensitivity multiplied by every stage's gain. It is checkable at the converter's door: does the biggest signal fit the input span?
6. **Error budget**: this is the list of each stage's uncertainty, combined as in [[mechatronics/08-measurement-uncertainty|lesson 8]]. Its purpose is comparative: improve the biggest contributor first.

## The five budgets, in order
<!-- bite: a17d4717-8fb7-41fe-8b8b-37d8e356bfc4 -->

Work the stages in chain order, and write each check as a number, in [[mechatronics/07-choosing-and-classifying-sensors|lesson 7]]'s ratio style where it fits:

1. **Range budget** — does the sensor's span cover the measurand's span, with margin at both ends?
2. **Sensitivity budget** — multiplied stage gains: does the largest measurand produce a voltage that fits the converter span, without saturating or wasting it?
3. **Resolution budget** — bits to step size, in volts, then in measurand units through the chain sensitivity. Is the step finer than the accuracy the job needs?
4. **Sampling budget** — highest signal frequency to sampling rate: above twice the highest frequency, with margin.
5. **Error budget** — each stage's uncertainty combined (root-sum-square for independent stages, [[mechatronics/08-measurement-uncertainty|lesson 8]]), naming the dominant stage.

Five worked examples follow, one per budget, all on one running system where the numbers connect: a temperature channel, sensor sensitivity $10\ \text{mV}/^\circ\text{C}$, because [[mechatronics/09-measuring-temperature|lesson 9]] already built its divider — now conditioned, converted and sampled.

## Worked example 1: the range budget (a fail case)
<!-- bite: 874f82ef-f76b-4a11-8055-87c71a3e7b0e -->

**Formula.** Compare spans: $\text{span} = \text{largest} - \text{smallest}$, at both ends, not just in total.

**Knowns:** the job needs $-10$ to $110\ ^\circ\text{C}$; the candidate sensor covers $0$ to $100\ ^\circ\text{C}$. **Want:** pass or fail $= ?$

**Put in the values:** needed span $= 110 - (-10) = 120\ ^\circ\text{C}$; sensor span $= 100 - 0 = 100\ ^\circ\text{C}$. The candidate fails at *both* ends — $10\ ^\circ\text{C}$ short at the bottom and $10\ ^\circ\text{C}$ short at the top — however good its sensitivity is. This is [[mechatronics/07-choosing-and-classifying-sensors|lesson 7]]'s coverage ratio wearing a span: check the ends, because a span that fits in total can still miss at one end.

## Seeing worked example 1
<!-- bite: 825e9467-5ec4-4be0-9ef2-c944d083ee27 -->

![Worked example 1: the job needs a span of 120 degrees from -10 to 110, but the candidate sensor spans only 100 degrees from 0 to 100, so it fails at both ends](images/model-design-we1.svg)

## Worked example 2: bits become a step size
<!-- bite: 94bb54cf-c4e1-4d6f-b8e8-37a7fe03ae44 -->

**Formula.** Converter step $= \text{span} / (2^{\text{bits}} - 1)$, then divide by the chain sensitivity to speak in measurand units.

**Knowns:** $10$-bit converter, span $0$ to $5\ \text{V}$; sensor sensitivity $10\ \text{mV}/^\circ\text{C}$ (no extra gain yet). **Want:** step in volts and in degrees $= ?$

**Put in the values:** codes $= 2^{10} - 1 = 1023$; step $= 5\ \text{V} / 1023 = 4.89\ \text{mV}$; in degrees, $4.89\ \text{mV} / (10\ \text{mV}/^\circ\text{C}) = \mathbf{0.489\ ^\circ\text{C}}$. So this converter cannot show temperature finer than about half a degree with that sensor alone — a fact to know *before* promising $0.1\ ^\circ\text{C}$ readings. The slip: using $2^{10} = 1024$ here changes the third figure only; using a sensitivity in the wrong units changes the answer's meaning entirely.

## Seeing worked example 2
<!-- bite: 834fc5cf-a43d-4486-bc26-b1284f163be1 -->

![Worked example 2: a 10-bit converter over 0 to 5 volts steps by 5 / 1023 = 4.89 millivolts, which at 10 millivolts per degree is a temperature step of 0.489 degrees](images/model-design-we2.svg)

## Worked example 3: the sampling budget
<!-- bite: 19f21fad-8b2a-473c-a85f-6e62097a56d3 -->

**Formula.** Nyquist: sample above twice the highest frequency present. Then choose a rate with margin.

**Knowns:** the vibration riding on the machine reaches $20\ \text{Hz}$. **Want:** a sampling rate $= ?$

**Put in the values:** minimum $= 2 \times 20 = 40\ \text{Hz}$; choosing $\mathbf{100\ \text{Hz}}$ gives five samples per cycle, enough to see the wave's shape, not just its existence. Sampling at $30\ \text{Hz}$ would not show a slower wave — it would show a *false* wave at a frequency that is the arithmetic difference ($30 - 20 = 10\ \text{Hz}$ apparent): aliasing, the sampling budget's named failure.

## Seeing worked example 3
<!-- bite: 4a69eef3-fde5-4db1-8c32-9b484f541fb6 -->

![Worked example 3: a 20 hertz signal sampled at 100 hertz, five samples per cycle, with the Nyquist minimum above 40 hertz](images/model-design-we3.svg)

## Worked example 4: the sensitivity budget (chain gain)
<!-- bite: 77b02c26-572b-4327-9657-2d9205a1e5da -->

**Formula.** Chain sensitivity multiplies: $S_{\text{chain}} = S_{\text{sensor}} \times \text{gain}$, and output $= S_{\text{chain}} \times \Delta(\text{measurand})$.

**Knowns:** sensor $10\ \text{mV}/^\circ\text{C}$, amplifier gain $10$, temperature rise $25\ ^\circ\text{C}$. **Want:** output voltage, and does it fit $0$–$5\ \text{V} = ?$

**Put in the values:** $S_{\text{chain}} = 10 \times 10 = 100\ \text{mV}/^\circ\text{C}$; output $= 100 \times 25 = 2500\ \text{mV} = \mathbf{2.5\ \text{V}}$ — inside the span, with headroom. Halve the rise or double the gain and the same arithmetic tells you whether you saturate ($5\ \text{V}$ ceiling) or waste the converter's top half. Gain is chosen by this budget, not by habit.

## Seeing worked example 4
<!-- bite: 1b521c20-a791-4443-8948-6664d4243afe -->

![Worked example 4: a 10 millivolt-per-degree sensor through an amplifier of gain 10 gives 100 millivolts per degree overall, so a 25 degree rise gives 2.5 volts, inside a 0 to 5 volt input](images/model-design-we4.svg)

## Worked example 5: the error budget
<!-- bite: 9b19b8be-a47f-42a1-97fd-8d8201ed5bd2 -->

**Formula.** Independent stage errors combine root-sum-square ([[mechatronics/08-measurement-uncertainty|lesson 8]]): $\delta_{\text{total}} = \sqrt{\delta_1^2 + \delta_2^2 + \cdots}$, all in the same units — here, degrees.

**Knowns:** sensor $\pm 1.0\ ^\circ\text{C}$, conditioning $\pm 0.2\ ^\circ\text{C}$, converter step $\pm 0.25\ ^\circ\text{C}$. **Want:** total and dominant stage $= ?$

**Put in the values:** $\sqrt{1.0^2 + 0.2^2 + 0.25^2} = \sqrt{1.1025} = \mathbf{1.05\ ^\circ\text{C}}$, and the sensor dominates: it contributes $1.00$ of the $1.1025$ under the root. Upgrading the converter to a finer step would move the total from $1.05$ to about $1.02\ ^\circ\text{C}$ — money spent where it cannot help. The budget's job is to aim the money.

## Seeing worked example 5
<!-- bite: d8d1b940-608e-4a5a-8098-1126c7b5b50f -->

![Worked example 5: an error budget of sensor plus or minus 1.0, conditioning plus or minus 0.2 and converter step plus or minus 0.25 degrees combines to plus or minus 1.05 degrees, dominated by the sensor](images/model-design-we5.svg)

## Runnable check
<!-- bite: 8dbae9a2-6df5-4877-ab24-ec2758ba12d0 -->

All five budgets in one program. Save it as `design_check.py` and run `python3 design_check.py`:

```python
# design_check.py — run: python3 design_check.py
import math

def adc_step_v(span_v=5.0, bits=10):
    return span_v / (2 ** bits - 1)


def chain_v(temp_change_deg, sens_v_per_deg=0.010, gain=10):
    return sens_v_per_deg * gain * temp_change_deg


def error_budget(*errors_deg):
    return math.sqrt(sum(e * e for e in errors_deg))


print(round(adc_step_v() * 1000, 2))        # 4.89 mV per step, 10 bits over 5 V
print(round(adc_step_v() / 0.010, 3))       # 0.489 degrees per step at 10 mV/degree
print(chain_v(25))                          # 2.5 V for a 25-degree rise
print("Nyquist minimum:", 2 * 20, "Hz; chosen 100 Hz")
print(round(error_budget(1.0, 0.2, 0.25), 2))   # 1.05 degrees combined
```

You should see `4.89`, `0.489`, `2.5`, the Nyquist line, and `1.05` — worked examples 2 to 5, recomputed. Change `bits=10` to `bits=12` and re-run: the step falls to about $1.22\ \text{mV}$ ($0.122\ ^\circ\text{C}$), which is the resolution budget arguing for the dearer converter with numbers, not adjectives.

## Common pitfalls and traps
<!-- bite: 26b5840a-f1d5-4657-b72b-4f7c915467a4 -->

1. **Designing the sensor and hoping about the rest.** Range, gain, bits and sampling are all budgets; a perfect sensor feeding a saturated or under-sampled converter is a failed system.
2. **Quoting bits as resolution.** $10$ bits is not a resolution until it meets a span: $5\ \text{V} / 1023 = 4.89\ \text{mV}$, then degrees through the sensitivity.
3. **Sampling at the signal frequency because it "worked in the demo".** Below twice the highest frequency the reading aliases into a false slow wave. Nyquist is a floor, not a target to sit on.
4. **Gain chosen by habit.** Worked example 4's check takes one line; skipping it saturates the converter full-scale at exactly the values you most wanted to see.
5. **Spending on the smallest error.** In worked example 5 the converter step barely matters. Budgets exist to aim money at the dominant term.
6. **Mixing units inside the error budget.** Root-sum-square needs one unit throughout — convert every stage to degrees (or volts) before combining, as [[mechatronics/08-measurement-uncertainty|lesson 8]] insisted.

## Limits: a paper design is a design, not a measurement
<!-- bite: a63853ba-6983-44be-b7e3-9803d117fde7 -->

- **Teaching numbers, real method.** Every budget here uses the lesson's teaching values. A real design runs the identical five checks on the chosen parts' actual datasheets — that substitution is the whole difference, and it is why the method is worth learning exactly.
- **Budgets assume independence.** [[mechatronics/08-measurement-uncertainty|Lesson 8]]'s caution applies: correlated stage errors (one warm enclosure drifting sensor and amplifier together) sit between root-sum-square and the plain sum.
- **Nyquist is necessary, not sufficient.** Sampling above $2f$ preserves information; reconstructing a pretty curve wants several samples per cycle, as worked example 3's five-per-cycle choice shows. Fast spikes above the assumed $f_{\max}$ still alias.
- **Nothing here was wired.** Offsets, grounding, cable capacitance and connector sins live downstream of paper. The design lesson's claim is narrower and honest: with these five budgets passed on paper, the wired system starts from a position where the failures left are the interesting ones.

## Check your understanding
<!-- bite: 5fb5ad49-b068-4c41-9601-aad7ea172724 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2976dfa2" -->
   In which order should a sensor system be designed?

   - [x] Write the measurand specification, then budget range, sensitivity, resolution, sampling and error stage by stage
   - [ ] Buy the best sensor, then see what the rest of the chain can do
   - [ ] Pick the converter first because it is the most expensive part

   <details><summary>Answer</summary>

   Specification first, then the five budgets in chain order. Every later choice (gain, bits, sample rate) is justified against a number in the specification; buying first designs backwards.

   </details>

2. <!-- q: gap id="467722c1" answers="1023|2^10 - 1|2^{10} - 1;4.89" -->
   A $10$-bit converter over $0$–$5\ \text{V}$ has ___ steps intervals (codes minus one), so its step is $5\ \text{V} / 1023 \approx$ ___ $\text{mV}$.

   <details><summary>Answer</summary>

   $1023$ intervals, step $\approx 4.89\ \text{mV}$. Bits become a resolution only after meeting the span.

   </details>

3. <!-- q: mcq id="bc21b16e" -->
   A $15\ \text{Hz}$ vibration is sampled at $20\ \text{Hz}$. What will the sampled record show?

   - [ ] The true $15\ \text{Hz}$ wave, slightly coarsely
   - [x] An aliased false wave (near $5\ \text{Hz}$): sampling must exceed twice the highest frequency
   - [ ] Nothing at all

   <details><summary>Answer</summary>

   Below the Nyquist floor of $30\ \text{Hz}$, the $15\ \text{Hz}$ wave folds to an apparent $20 - 15 = 5\ \text{Hz}$ wave. It is not a coarse version of the truth; it is a different signal wearing the truth's amplitude.

   </details>

4. <!-- q: open id="8213d97c" -->
   A chain's error budget reads: sensor $\pm 1.0\ ^\circ\text{C}$, amplifier $\pm 0.2\ ^\circ\text{C}$, converter $\pm 0.25\ ^\circ\text{C}$. The budget must improve. Where do you spend, and why?

   <details><summary>Answer</summary>

   On the sensor. Root-sum-square gives $\sqrt{1.00 + 0.04 + 0.0625} = 1.05\ ^\circ\text{C}$, of which the sensor's $1.00$ is over $90\ \%$ of the variance. Perfecting the converter would only reach about $1.02\ ^\circ\text{C}$; halving the sensor error reaches about $0.57\ ^\circ\text{C}$.

   </details>

5. <!-- q: mcq id="ea95b0de" -->
   Doubling a chain's amplifier gain (verified by worked example 4's budget arithmetic) does what to the converter?

   - [ ] Nothing: gain is before the converter
   - [x] Doubles the voltage for the same measurand, risking saturation at the $5\ \text{V}$ ceiling — which is why gain is budgeted
   - [ ] Halves the resolution step in degrees

   <details><summary>Answer</summary>

   The converter sees twice the voltage for the same input, so large measurands reach full scale sooner. (It also halves the measurand step *if* the signal still fits — the budget check decides whether that trade is available.)

   </details>

## Check your understanding: worked problems
<!-- bite: 42f06b0d-f414-4c75-b0a1-91cf71600fc8 -->

Fresh numbers, paper design only.

1. <!-- q: exact id="5c96ed0b" answer="0.8059" sigfigs="3" -->
   A $12$-bit converter spans $0$ to $3.3\ \text{V}$. What is its step, in millivolts? Use span $/(2^{\text{bits}} - 1)$.

   <details><summary>Answer</summary>

   $3300\ \text{mV} / 4095 = \mathbf{0.806\ \text{mV}}$.

   </details>

2. <!-- q: exact id="854eb114" answer="30" tolerance="0.01" -->
   A signal's highest frequency is $15\ \text{Hz}$. What sampling rate must you exceed, in hertz, by the Nyquist rule?

   <details><summary>Answer</summary>

   Above $2 \times 15 = \mathbf{30\ \text{Hz}}$ — and in practice several times that, to see the wave's shape.

   </details>

3. <!-- q: exact id="440e3109" answer="1.25" tolerance="0.01" -->
   A sensor gives $20\ \text{mV}/^\circ\text{C}$ through an amplifier of gain $5$. A $12.5\ ^\circ\text{C}$ rise occurs. What output voltage, in volts, reaches the converter?

   <details><summary>Answer</summary>

   Chain sensitivity $= 20 \times 5 = 100\ \text{mV}/^\circ\text{C}$; output $= 100 \times 12.5 = 1250\ \text{mV} = \mathbf{1.25\ \text{V}}$.

   </details>

4. <!-- q: exact id="3475a5fb" answer="0.5" tolerance="0.01" -->
   Stage errors are $\pm 0.3$, $\pm 0.4$ and $\pm 0.0$ (the last stage ideal) degrees. What is the combined uncertainty, in degrees, by root-sum-square?

   <details><summary>Answer</summary>

   $\sqrt{0.3^2 + 0.4^2 + 0^2} = \sqrt{0.25} = \mathbf{0.5}$ degrees. (The $3$-$4$-$5$ triangle: the budget's favourite trap is expecting $0.7$.)

   </details>

5. <!-- q: exact id="c3d1630c" answer="0.122" tolerance="0.01" -->
   The runnable check's $10$-bit, $5\ \text{V}$ converter is upgraded to $12$ bits. At the same $10\ \text{mV}/^\circ\text{C}$ sensor sensitivity, what is the new temperature step, in degrees Celsius?

   <details><summary>Answer</summary>

   Step $= 5000 / 4095 = 1.22\ \text{mV}$; in degrees $1.22 / 10 = \mathbf{0.122\ ^\circ\text{C}}$ (about a quarter of the $10$-bit $0.489\ ^\circ\text{C}$).

   </details>

## Practice — independent task
<!-- bite: 4f330ddd-98c5-4330-99fa-be69b0721d6c -->

Design one system completely, on paper. Nothing is wired; the deliverable is the five budgets, worked.

**Brief.** Monitor a water tank's temperature from $-5$ to $60\ ^\circ\text{C}$ for a slow control loop (temperatures move over minutes). Available: a lesson-9-style thermistor divider on $5\ \text{V}$, whose output you may treat as $0$–$5\ \text{V}$ over that span for this exercise; a converter you may choose at $10$ or $12$ bits; sampling you may choose.

1. **Range:** state the measurand span and what sensor span you require. **Sensitivity/chain:** the divider output reaches the converter directly — state the chain sensitivity as volts per degree over the span. **Resolution:** compute the temperature step for both bit depths and choose one, justifying in degrees. **Sampling:** the signal's fastest real change is well under $0.01\ \text{Hz}$; choose a rate by Nyquist with margin and say why a slow rate is not a weakness here. **Error budget:** assume sensor $\pm 0.8\ ^\circ\text{C}$, conditioning $\pm 0.1\ ^\circ\text{C}$, and your chosen step as the converter term; combine and name the dominant stage.

## Practice: done when
<!-- bite: bc2d5fc8-d871-4bb4-8de8-4097285c6e4c -->

**Done when** all five budgets show numbers with units, the bit choice is argued from the step in degrees, the sampling choice cites Nyquist, and the budget names its dominant stage — a one-page design you could hand to a buyer.

## Before moving on
<!-- bite: 0c1a2698-551f-4cf4-bc19-6a6637204ba2 -->

You are done when you can take a measurand specification and run it through all five budgets — range, sensitivity, resolution, sampling, error — producing numbers at every stage and a verdict at the end, for a channel you have never seen wired.

Recap: span $=$ largest $-$ smallest, checked at both ends; step $=$ span$/(2^{\text{bits}} - 1)$; sample above $2f_{\max}$ with margin; chain sensitivities multiply and must fit the input span; independent errors root-sum-square, and the biggest term owns the budget.

**Next:** [[mechatronics/13-mechanical-system-elements|Mechanical System Elements]] opens section C, modelling the machines themselves: the mass, spring and damper that [[mechatronics/09-measuring-temperature|lesson 9]]–[[mechatronics/12-designing-a-sensor-system|lesson 12]]'s sensors will now go and measure. Its starting point is [[mechatronics/02-the-five-elements-of-mechatronics|lesson 2]]'s modelling element and Newton's second law — nothing in the sensor lessons blocks it, and nothing in it needs them first.

## Related
<!-- bite: 5faff1a6-50be-4bc1-9f94-5e136f8ad63d -->

- [[mechatronics/09-measuring-temperature|Measuring Temperature]], [[mechatronics/10-measuring-vibration-and-acceleration|Measuring Vibration and Acceleration]], [[mechatronics/11-measuring-pressure-and-flow|Measuring Pressure and Flow]]: the three channels this design method budgets.
- [[mechatronics/08-measurement-uncertainty|Measurement Uncertainty and Error Propagation]]: the root-sum-square behind the error budget.
- [[mechatronics/07-choosing-and-classifying-sensors|Choosing and Classifying Sensors]]: datasheet ratios, the style of every budget check here.

## About this lesson
<!-- bite: 11d22c52-f588-43f8-bda0-a049f814fa57 -->

**Level:** introductory-to-intermediate, powers of two and root-sum-squares. It covers analysing and designing a complete sensor system from sensor to reading — range, sensitivity chain, resolution from bits, sampling from Nyquist, and an error budget — each with a worked example, a runnable check, and a paper design exercise: no real system is built or claimed. It is lesson 12, closing section B, before [[mechatronics/13-mechanical-system-elements|Mechanical System Elements]] opens section C.

**Source:** planned from the SSG 415 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide (analysing and designing a complete sensor system from sensor to reading). Teaching values are stated as teaching values; every pictured number is asserted in `scripts/diagrams/mechatronics_models.py`.
