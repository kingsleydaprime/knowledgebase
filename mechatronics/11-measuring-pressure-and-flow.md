---
id: 2a6f588c-1b9f-4f72-b973-dfa6358cc23e
---

# Measuring Pressure and Flow

**Pressure is measured by letting it bend a diaphragm and reading the strain in a bridge — quoted in millivolts per volt at full scale — and flow is measured by letting a fluid hurry through an orifice and reading the pressure drop that hurry costs, through a square root.**

No transducer is in your hand and no pipe is flowing for this lesson: every number is a paper calculation from datasheet-style teaching values. The two skills are pure and reusable — turning a $\text{mV/V}$ rating into millivolts at a given pressure, and turning a pressure drop into a flow rate with Bernoulli's square root.

## Before you start
<!-- bite: b9f80113-9244-4615-94a1-321658065035 -->

You should know sensors as conversion chains ([[mechatronics/05-sensors-and-transducers|Sensors and Transducers]]), sensitivity in units ([[mechatronics/06-sensor-performance-characteristics|Sensor Performance Characteristics]]), null-type bridges ([[mechatronics/07-choosing-and-classifying-sensors|Choosing and Classifying Sensors]]) and the square root as a power ([[mechatronics/08-measurement-uncertainty|lesson 8]]'s power rule, [[mechatronics/08-measurement-uncertainty|Measurement Uncertainty and Error Propagation]]). You need area of a circle and square roots.

After this lesson you will be able to:

1. turn a bridge rating in $\text{mV/V}$ at a rated pressure into output millivolts at any pressure and excitation;
2. work backwards from output millivolts to pressure;
3. calculate orifice flow from a pressure drop, and predict how flow changes when the drop changes.

**Honesty box:** paper only. A real pressure transducer would be plumbed, zeroed and leak-checked, and a real orifice meter would fight bubbles and density changes; the limits bite names those realities and the arithmetic stays clean.

## What measuring pressure is
<!-- bite: 0d269c6f-29b8-49d6-a52f-cb489f3dadd2 -->

Pressure pushes on everything it touches, evenly. To read it electrically, give it something thin to push on — a metal diaphragm — and measure how much that diaphragm bends. The bending stretches strain gauges bonded to it; the gauges' resistance changes; four gauges in a Wheatstone bridge turn that change into a small voltage. Pressure to bend, bend to resistance, resistance to voltage: [[mechatronics/05-sensors-and-transducers|lesson 5]]'s chain again, with a bridge doing the last conversion.

## The odd unit, $\text{mV/V}$
<!-- bite: c9245cc6-4967-4905-b34c-623786823b09 -->

The bridge output is tiny and it scales with the excitation voltage you drive the bridge with, which is why datasheets quote it in the odd unit $\text{mV/V}$: millivolts out per volt supplied, at the rated (full-scale) pressure. Decoding that unit is worked example 1.

## Think of it like this
<!-- bite: 3f605f97-8741-447a-b750-81783cf320d7 -->

Think of pushing on a trampoline. Push in the middle and the mat dips; press harder and it dips more, in proportion while the springs are happy. A pressure diaphragm is a stiff little trampoline in metal, and the strain gauges are bits of wire taped to the mat that report how stretched they feel. The bridge listens to four of them arguing, and reports the net case.

**Where the analogy stops working.** A trampoline returns to flat when you step off, and so — mostly — does the diaphragm. But a pressure sensor's zero can drift with temperature and age, so "no pressure, no output" is a calibration to check, not a law. And the trampoline's dip is enormous compared with a diaphragm's micrometres.

## Terms used in pressure and flow measuring
<!-- bite: 5a684aa4-ba66-42fe-8675-d5a6318ca3fd -->

1. **Diaphragm**: this is the thin metal disc pressure pushes on. It bends by a tiny amount proportional to pressure, and strain gauges bonded to it follow that bend.
2. **Strain gauge**: this is a foil resistor glued to a surface. Stretch it lengthways and its resistance rises slightly; it is an active element, read through a bridge.
3. **Wheatstone bridge**: this is four resistors in a diamond whose output is (near) zero when balanced. Unbalancing one side — as a diaphragm does — produces a small output voltage proportional to the change.
4. **Rated output**: this is the output at full-scale (rated) pressure, quoted in $\text{mV/V}$ — millivolts of output per volt of excitation. Change the excitation and the millivolts change with it; the $\text{mV/V}$ does not.
5. **Orifice meter**: this is a plate with a hole put across a pipe. Fluid hurries through the hole, pressure falls as it hurries (Bernoulli), and the pressure drop across the plate reports the flow.
6. **Discharge coefficient, $C_d$**: this is the fudge-free honesty factor of the orifice formula, a number below $1$ correcting the ideal flow for the jet narrowing and friction at the hole. Here $C_d = 0.62$, a standard teaching value.

## The bridge: reading strain as millivolts per volt
<!-- bite: a779b34f-5d0b-4130-986b-8e4b1805c401 -->

Four gauges sit on the diaphragm, two stretched by the bend and two compressed (or two stretched and two fixed, by design). Wired as a bridge, their resistance changes add up while temperature effects — which stretch all four alike — cancel in the difference. The output across the bridge's other diagonal is proportional both to the strain and to the excitation voltage across the first diagonal:

$$\text{output} = (\text{rating in mV/V}) \times (\text{excitation in V}) \times \frac{\text{pressure}}{\text{rated pressure}}$$

Read it in words before using it: at rated pressure the fraction is $1$ and you get the full $\text{mV/V}$ rating times your excitation; at half pressure, half of that. The worked examples are just this sentence with numbers in.

## Worked example 1: full-scale output in millivolts
<!-- bite: 6644d537-5be1-4109-8a04-d9e71d1ddf90 -->

**Formula.** $\text{output} = \text{rating} \times \text{excitation}$ at rated pressure.

**Knowns:** rating $2.0\ \text{mV/V}$ at $10\ \text{bar}$ (full scale), excitation $5\ \text{V}$. **Want:** full-scale output $= ?$

**Put in the values:** $2.0 \times 5 = \mathbf{10\ \text{mV}}$ at $10\ \text{bar}$. The slip this guards against is quoting "$2\ \text{mV}$" as the sensor's output: $2\ \text{mV/V}$ is a *rate*, and the millivolts only appear when a real excitation multiplies them.

![Worked example 1: a diaphragm sensor rated 2 millivolts per volt at 10 bar, driven at 5 volts, gives a full-scale output of 10 millivolts, read from its four-gauge bridge](images/model-press-we1.svg)

## Worked example 2: output at a part pressure
<!-- bite: be43bdd6-ab79-42bd-ba66-c289e3a3b625 -->

**Formula.** $\text{output} = \text{rating} \times \dfrac{P}{P_{\text{rated}}} \times \text{excitation}$.

**Knowns:** rating $2.0\ \text{mV/V}$, rated $10\ \text{bar}$, pressure $4\ \text{bar}$, excitation $5\ \text{V}$. **Want:** output $= ?$

**Put in the values:** fraction $= 4/10 = 0.4$, so output $= 2.0 \times 0.4 \times 5 = \mathbf{4.0\ \text{mV}}$. Half the pressure would give half the millivolts on the same excitation — the bridge is linear here by design, which is the deflection-type promise from [[mechatronics/07-choosing-and-classifying-sensors|lesson 7]].

![Worked example 2: the same sensor at 4 bar, which is 0.4 of its 10 bar rating, gives 2 times 0.4 times 5 = 4 millivolts](images/model-press-we2.svg)

## Worked example 3: work backwards to pressure
<!-- bite: ce74033b-2a6b-4313-ad10-364551fd8706 -->

**Formula.** Rearranged in two steps: first $\text{mV/V} = \text{output} / \text{excitation}$, then pressure $= (\text{mV/V} / \text{rating}) \times P_{\text{rated}}$.

**Knowns:** output $6\ \text{mV}$, excitation $5\ \text{V}$, rating $2.0\ \text{mV/V}$ at $10\ \text{bar}$. **Want:** pressure $= ?$

**Put in the values:** $\text{mV/V} = 6/5 = 1.2$, fraction $= 1.2 / 2.0 = 0.6$, pressure $= 0.6 \times 10 = \mathbf{6\ \text{bar}}$. The backwards slip is dividing millivolts by millivolts-per-volt and calling the answer pressure: that division gives a fraction, which still has to meet the rated pressure.

![Worked example 3: 6 millivolts on a 5 volt supply is 1.2 millivolts per volt, which is 0.6 of the 2 millivolt-per-volt rating, so the pressure is 6 bar](images/model-press-we3.svg)

## Flow: a pressure drop that reports a hurry
<!-- bite: a85f0dd0-fe5d-44e7-ba83-548f455b12c7 -->

Put a plate with a smaller hole across a pipe and the same water must squeeze through less area. Bernoulli's bargain: where fluid hurries, pressure falls. Taps either side of the orifice read the two pressures, and the higher the flow, the bigger the drop — but through a square root, because pressure here is buying *speed squared*.

The orifice formula, in words first: flow is the hole's area times the ideal jet speed $\sqrt{2\,\Delta p / \rho}$, corrected down by $C_d$ because the real jet narrows just past the hole:

$$Q = C_d\,A\,\sqrt{\frac{2\,\Delta p}{\rho}}$$

with $A = \pi d^2 / 4$ for the hole, $\Delta p$ the pressure drop across the plate, and $\rho$ the fluid density. [[mechatronics/08-measurement-uncertainty|Lesson 8]] already met this family of formula in its discharge-coefficient experiment; here the same square root runs the other way, from drop to flow.

## Worked example 4: flow from a pressure drop
<!-- bite: d1b19d59-20b7-4069-8e9e-9e0bd24e95c4 -->

**Formula.** $Q = C_d A \sqrt{2\,\Delta p / \rho}$, with $A = \pi d^2 / 4$.

**Knowns:** hole $d = 20\ \text{mm}$, $C_d = 0.62$, $\Delta p = 5\ \text{kPa} = 5000\ \text{Pa}$, water $\rho = 1000\ \text{kg/m}^3$. **Want:** $Q = ?$

**Put in the values:** $A = \pi \times 0.020^2 / 4 = 3.142 \times 10^{-4}\ \text{m}^2$; $\sqrt{2 \times 5000 / 1000} = \sqrt{10} = 3.16\ \text{m/s}$; so $Q = 0.62 \times 3.142 \times 10^{-4} \times 3.16 = \mathbf{6.16 \times 10^{-4}\ \text{m}^3/\text{s}}$, which is $\mathbf{0.616\ \text{L/s}}$ (about $37.0\ \text{L/min}$). Note the unit conversions doing quiet work: millimetres to metres, kilopascals to pascals, cubic metres per second to litres per second ($\times 1000$).

## Seeing worked example 4
<!-- bite: ada54283-1dd1-4447-90cb-c3a52317bc49 -->

![Worked example 4: water through a 20 millimetre orifice with discharge coefficient 0.62 and a drop of 5 kilopascals flows at 0.616 litres per second](images/model-flow-we4.svg)

## Worked example 5: the square-root slip case
<!-- bite: f6fd2840-b5f2-403d-ab9d-55c9f9f1312b -->

**Formula.** Everything in $Q = C_d A \sqrt{2\,\Delta p/\rho}$ is fixed except $\Delta p$, so flow scales with the square root of the drop: quadrupling the drop doubles the flow.

**Knowns:** at $\Delta p = 5\ \text{kPa}$ the flow is $0.616\ \text{L/s}$ (worked example 4). **Want:** flow at $20\ \text{kPa} = ?$ — four times the drop.

**Put in the values:** factor $= \sqrt{20/5} = \sqrt4 = 2$, so $Q = 2 \times 0.616 = \mathbf{1.232\ \text{L/s}}$. The slip this guards against is expecting $4 \times 0.616$: pressure drop grows with the *square* of flow, so flow grows only with the square root of the drop. [[mechatronics/08-measurement-uncertainty|Lesson 8]]'s power rule says the same thing — $\Delta p$'s power in the flow formula is $1/2$.

## Seeing worked example 5
<!-- bite: 335de0ad-251b-4fe5-8c97-e9b8aef46fc8 -->

![Worked example 5: quadrupling the pressure drop from 5 to 20 kilopascals only doubles the flow, from 0.616 to 1.232 litres per second, because flow follows the square root](images/model-flow-we5.svg)

## Runnable check
<!-- bite: cadea2c3-f0c9-4ec3-a3a8-ab82fa64a144 -->

Both translations in one program. Save it as `pressure_flow_check.py` and run `python3 pressure_flow_check.py`:

```python
# pressure_flow_check.py — run: python3 pressure_flow_check.py
import math

def bridge_mv(pressure_bar, rated_mv_per_v=2.0, full_scale_bar=10.0, excitation_v=5.0):
    return rated_mv_per_v * (pressure_bar / full_scale_bar) * excitation_v


def orifice_litre_per_s(dp_pa, diameter_m=0.020, cd=0.62, rho=1000.0):
    area = math.pi * diameter_m ** 2 / 4
    return cd * area * math.sqrt(2 * dp_pa / rho) * 1000


print(bridge_mv(10))                 # 10.0 mV at full scale
print(bridge_mv(4))                  # 4.0 mV at 4 bar
print(round(orifice_litre_per_s(5000), 3))    # 0.616 L/s at 5 kPa drop
print(round(orifice_litre_per_s(20000), 3))   # 1.232 L/s at 20 kPa drop
```

You should see `10.0`, `4.0`, `0.616` and `1.232` — the bridge doubling-and-halving cleanly, and the flow exactly doubling when the drop quadruples, which is the square root with its sleeves rolled up.

## Common pitfalls and traps
<!-- bite: 6fcbc1ca-3732-455b-b55f-7746427de683 -->

1. **Quoting "$2\ \text{mV}$" for a $2\ \text{mV/V}$ sensor.** Millivolts per volt is a rate; multiply by the actual excitation before calling anything millivolts.
2. **Forgetting the pressure fraction backwards.** Millivolts divided by excitation gives $\text{mV/V}$; divided by the rating gives a *fraction* of full scale. Pressure is that fraction times the rated pressure.
3. **Expecting flow to quadruple with the drop.** $Q \propto \sqrt{\Delta p}$. Worked example 5 exists because this slip is so natural.
4. **Unit soup in the orifice formula.** $d$ in metres, $\Delta p$ in pascals, $\rho$ in $\text{kg/m}^3$, $Q$ out in $\text{m}^3/\text{s}$. Convert before, not after.
5. **Dropping $C_d$.** The ideal $\sqrt{2\,\Delta p/\rho}$ speed overstates the flow by over a third here ($1/0.62$). The discharge coefficient is the honesty factor, not decoration.
6. **Assuming the zero is free.** Bridge zeros drift with temperature; a real installation zeroes at no pressure. Paper assumes the zero given.

## Limits: clean formulas, messy fluids
<!-- bite: def67750-c37f-4224-908b-0715a86bf00c -->

- **Density is doing hidden work.** The square root divides by $\rho$: the same drop in a thinner fluid flows faster. Gas orifice metering must also correct density with pressure and temperature — the constant-$\rho$ formula here is for a liquid like the water in the examples.
- **$C_d$ is not quite constant.** It depends on the flow regime and hole geometry; $0.62$ is the standard teaching value for a sharp-edged orifice in turbulent flow. Precision metering calibrates $C_d$ or uses a venturi.
- **Cavitation and damage.** Push the drop too far and the jet can cavitate, chewing the plate and breaking the formula's world. Drops are kept modest for a reason.
- **Overpressure.** A diaphragm sensor's tidy bridge linear range ends at its rated pressure; well past it the diaphragm yields and the zero moves for good. Range checks ([[mechatronics/07-choosing-and-classifying-sensors|lesson 7]]) are not bureaucracy.
- **Temperature drift.** Bridge zero and span both wander with temperature in real parts. The arithmetic assumes the datasheet numbers at the datasheet conditions.

## Check your understanding
<!-- bite: e3592f92-6b19-491c-8e4e-1f5f30789b88 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0b72787a" -->
   A pressure sensor is rated $2\ \text{mV/V}$ at full scale. The excitation is changed from $5\ \text{V}$ to $10\ \text{V}$. What happens to the full-scale output in millivolts?

   - [x] It doubles, to $20\ \text{mV}$: the $\text{mV/V}$ rating is unchanged, the millivolts scale with excitation
   - [ ] Nothing: $\text{mV/V}$ already is millivolts
   - [ ] It halves, to protect the bridge

   <details><summary>Answer</summary>

   Output $= 2.0 \times 10 = 20\ \text{mV}$. The $\text{mV/V}$ rating is the sensor's constant; millivolts are what your excitation makes of it. (In practice the excitation is limited by heating and the datasheet maximum.)

   </details>

2. <!-- q: gap id="14fd59dc" answers="square root;speed" -->
   In $Q = C_d A \sqrt{2\,\Delta p/\rho}$, flow grows with the ___ of the pressure drop, because the drop buys ___ squared.

   <details><summary>Answer</summary>

   The square root; speed. Quadrupling $\Delta p$ doubles the jet speed and so doubles the flow — worked example 5.

   </details>

3. <!-- q: mcq id="6f4c35d4" -->
   Why do four strain gauges on a diaphragm go into a bridge instead of reading one gauge's resistance directly?

   - [x] The bridge adds the strain signals and cancels effects (like temperature) that move all four gauges alike
   - [ ] Four gauges are needed to have enough resistance
   - [ ] A single gauge cannot be glued down

   <details><summary>Answer</summary>

   Gauges seeing opposite strain unbalance the bridge in the same direction, so their outputs add; temperature stretches all four together and cancels in the bridge difference. One gauge alone would report temperature as faithfully as pressure.

   </details>

4. <!-- q: open id="0854aa9c" -->
   An engineer doubles an orifice's pressure drop and expects double the pressure reading on a *second*, downstream gauge that measures absolute pressure (not the drop). What is wrong with the expectation, in terms of this lesson's formula?

   <details><summary>Answer</summary>

   The formula links flow to the *drop* $\Delta p$ across the plate through a square root, not to either absolute pressure. Doubling the drop doubles the flow; the downstream absolute pressure is set by the rest of the system (pump, loads, back-pressure) and the formula promises nothing direct about it. Only the difference across the orifice carries the flow information.

   </details>

5. <!-- q: mcq id="3bba2ac1" -->
   The discharge coefficient $C_d = 0.62$ in the orifice formula represents:

   - [x] The correction from ideal jet flow to real flow through the hole
   - [ ] The fraction of the pipe that is open
   - [ ] A calibration error to be ignored in exams

   <details><summary>Answer</summary>

   $C_d$ corrects the ideal $A\sqrt{2\,\Delta p/\rho}$ for the jet narrowing past the hole and for friction. Dropping it overstates flow by over a third at $0.62$.

   </details>

## Check your understanding: worked problems
<!-- bite: 272cf00e-fc04-4985-9860-21d6c94332ce -->

Fresh numbers, paper only.

1. <!-- q: exact id="38244d29" answer="4.95" tolerance="0.01" -->
   A bridge sensor is rated $1.5\ \text{mV/V}$ at full scale and driven with $3.3\ \text{V}$ excitation. What is its full-scale output, in millivolts?

   <details><summary>Answer</summary>

   $1.5 \times 3.3 = \mathbf{4.95\ \text{mV}}$.

   </details>

2. <!-- q: exact id="85666d94" answer="3294.8" sigfigs="3" -->
   Water ($\rho = 1000\ \text{kg/m}^3$) flows at $0.5\ \text{L/s}$ through the lesson's orifice ($d = 20\ \text{mm}$, $C_d = 0.62$). What pressure drop, in pascals, does that need? Rearrange $Q = C_d A \sqrt{2\,\Delta p/\rho}$.

   <details><summary>Answer</summary>

   $A = 3.142 \times 10^{-4}\ \text{m}^2$ and $Q = 5 \times 10^{-4}\ \text{m}^3/\text{s}$, so $\sqrt{2\,\Delta p/\rho} = Q/(C_d A) = 2.567$, giving $\Delta p = \rho/2 \times 2.567^2 \approx \mathbf{3290\ \text{Pa}}$ (about $3.3\ \text{kPa}$).

   </details>

3. <!-- q: exact id="52419a80" answer="1.4142" tolerance="0.01" -->
   The pressure drop truly doubles (from $5\ \text{kPa}$ to $10\ \text{kPa}$), not quadruples. By what factor does the orifice flow change? Give the factor (new flow divided by old flow) as a decimal.

   <details><summary>Answer</summary>

   Factor $= \sqrt{10/5} = \sqrt2 \approx \mathbf{1.41}$: the flow becomes $1.41$ times its old value, from $0.616$ to about $0.87\ \text{L/s}$.

   </details>

## Practice — independent task
<!-- bite: 38ce0d36-a20f-467b-9777-80fd161df8f7 -->

All paper — no pipe is flowing and no bridge is soldered.

1. **Bridge both ways.** A sensor rated $3\ \text{mV/V}$ at $25\ \text{bar}$ runs on $10\ \text{V}$ excitation. Find the output at $25\ \text{bar}$, at $5\ \text{bar}$, and the pressure when the output reads $18\ \text{mV}$.
2. **Orifice forward and back.** For the lesson orifice in water, find the flow at $\Delta p = 1.25\ \text{kPa}$ (a quarter of worked example 4's drop), then find the drop needed for $1.232\ \text{L/s}$ without recomputing $A$.
3. **Excitation honesty.** The bridge in task 1 is moved to a $5\ \text{V}$ supply to save power. Recompute its three answers and state, in one sentence, what did and did not change.

**Done when** every stage shows formula, knowns, values and a bold answer, the backwards bridge step passes through $\text{mV/V}$ and a fraction before reaching bar, and the orifice answers respect the square root.

## Before moving on
<!-- bite: 0fd4ad8f-da0b-4fca-8660-043b7c15fe7a -->

You are done when you can turn $\text{mV/V}$ and excitation into millivolts at any pressure (and back), and a pressure drop into a flow rate through $C_d A\sqrt{2\,\Delta p/\rho}$ — knowing the flow follows the drop's square root.

Recap: bridge output $= \text{rating} \times (P/P_{\text{rated}}) \times \text{excitation}$; orifice $Q = C_d A\sqrt{2\,\Delta p/\rho}$ with $A = \pi d^2/4$; $\Delta p$ quadrupled means $Q$ doubled.

**Next:** [[mechatronics/12-designing-a-sensor-system|Designing a Sensor System]] joins [[mechatronics/09-measuring-temperature|lesson 9]]–[[mechatronics/11-measuring-pressure-and-flow|lesson 11]] into complete systems: temperature, vibration and pressure channels budgeted stage by stage, from measurand to reading, with range, resolution and sampling checked at every stage.

## Related
<!-- bite: 9c041777-bc39-4be7-9cd6-641b8f3dea06 -->

- [[mechatronics/08-measurement-uncertainty|Measurement Uncertainty and Error Propagation]]: the discharge-coefficient experiment whose square root this lesson reuses.
- [[mechatronics/07-choosing-and-classifying-sensors|Choosing and Classifying Sensors]]: null-type bridges and datasheet range checks.
- [[mechatronics/12-designing-a-sensor-system|Designing a Sensor System]]: budgeting this bridge and this orifice into a complete measurement.

## About this lesson
<!-- bite: 4b449081-de88-4b4d-b3ef-666e432cd23d -->

**Level:** introductory, area and square roots. It covers diaphragm-and-bridge pressure transducers (the $\text{mV/V}$ rating decoded in both directions) and orifice flow measurement from Bernoulli's drop, each with worked examples, a runnable check, and paper-only practice — no real transducer, pipe or flow is used or claimed. It is in section B (sensors and measurement), after [[mechatronics/10-measuring-vibration-and-acceleration|Measuring Vibration and Acceleration]].

**Source:** planned from the SSG 415 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide (pressure transducers and flow meters). Teaching values ($2\ \text{mV/V}$ at $10\ \text{bar}$, $C_d = 0.62$, water density) are stated as teaching values; every pictured number is asserted in `scripts/diagrams/mechatronics_models.py`.
