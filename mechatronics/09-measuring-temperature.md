---
id: 7c6f315f-0096-4728-aef9-38779fad2cde
---

# Measuring Temperature

**Temperature is never measured directly by these three sensors: a thermocouple turns a temperature difference into a voltage, a resistance thermometer turns temperature into a resistance, and a thermistor turns it into a resistance that falls steeply — and each conversion is a calculation you can do on paper.**

[[mechatronics/08-measurement-uncertainty|Lesson 8]] ended with uncertainty in a calculated result. This lesson meets the temperature sensors themselves, and every worked example here is a paper calculation: no real sensor is in your hand, and nothing in this lesson claims a bench measurement. The numbers are datasheet-style teaching values, asserted by the diagram script, so you can learn the conversions exactly and check them by hand.

## Before you start
<!-- bite: 757ff39d-dd55-408b-b8e0-51b97983e416 -->

You should know what a sensor converts ([[mechatronics/05-sensors-and-transducers|Sensors and Transducers]]), the performance words ([[mechatronics/06-sensor-performance-characteristics|Sensor Performance Characteristics]]), active and passive sensors ([[mechatronics/07-choosing-and-classifying-sensors|Choosing and Classifying Sensors]]) and how uncertainty propagates ([[mechatronics/08-measurement-uncertainty|Measurement Uncertainty and Error Propagation]]). You need simple rearrangement of formulas with fractions.

After this lesson you will be able to:

1. calculate a thermocouple voltage from a junction difference, and work backwards from voltage to temperatures;
2. calculate a Pt100 resistance at a temperature, and work backwards from resistance to temperature;
3. calculate a thermistor-divider voltage, and read a temperature back off the curve.

**Honesty box:** every calculation below is on paper. In a laboratory you would also watch the reading settle, check the reference junction and worry about self-heating; here those limits are named in words, and the arithmetic is the part you practise.

## What measuring temperature is
<!-- bite: 0eb4771c-751b-4763-a67e-ebd90b4334e3 -->

A thermometer does not display temperature itself; it displays something temperature *caused*. Heat a metal junction pair and a small voltage appears. Heat a platinum wire and its resistance creeps up. Heat a ceramic bead (a thermistor) and its resistance falls fast. Three different causes, three different electrical answers — and the job of this lesson is the translation in both directions: temperature to signal, and signal back to temperature.

## Three families, three translations
<!-- bite: 7e5b4e69-6909-4eca-aa7c-25e88395c217 -->

We take the families in turn — thermocouple, resistance thermometer, thermistor — because each one asks for a different calculation, and your exam will ask for each translation separately.

## Think of it like this
<!-- bite: b9b5e2a1-80d0-4795-a64c-daebd9386e68 -->

Think of three different shop scales for the same sack of rice. One scale reads the *difference* between the sack and a known weight you put on the other pan. One reads how much a spring stretches, a little more for every kilogram. One is a rubber band that snaps its reading down sharply as things warm up. Nobody scale shows you "weightness" itself; each shows you its own effect, and you convert.

**Where the analogy stops working.** A shop scale is calibrated once and then trusted. Temperature sensors drift, self-heat and respond slowly through their covers, so the conversion numbers below are teaching values — a real datasheet curve for your exact part replaces them.

## Terms used in measuring temperature
<!-- bite: 53ba476d-d38f-4cae-9113-e2eb1be3c0e4 -->

1. **Thermocouple**: this is two different metals joined at a hot junction; a temperature difference between that junction and the other ends makes a small voltage. It is passive — it makes its own output, with no supply.
2. **Reference junction**: this is also called the cold junction. This is the end of a thermocouple held at a known temperature, because the voltage responds to the *difference* between the two ends, never to either end alone.
3. **Resistance thermometer**: this is also called a resistance temperature detector (RTD). This is a metal element whose resistance rises steadily with temperature, read by driving a current through it, so it is an active sensor.

## More terms used in measuring temperature
<!-- bite: b9870db1-aa32-4468-a86a-8bfa683bf223 -->

Three more words the calculations below use:

4. **Pt100**: this is a platinum resistance thermometer whose resistance is $100\ \Omega$ at $0\ ^\circ\text{C}$. Platinum is chosen because its rise is steady and it resists corrosion.
5. **Thermistor**: this is a temperature-sensitive resistor, usually ceramic. The common kind is **NTC** (negative temperature coefficient): its resistance *falls* as temperature rises, steeply and curved.
6. **Divider**: this is two resistors in series across a supply. The voltage at the middle rises or falls as one of them changes, which is how a thermistor's resistance becomes a voltage a computer can read.

## Why temperature is measured by proxy
<!-- bite: 98a44541-3e3b-4335-b88c-6b098b66490e -->

Temperature itself does nothing electrical. What every temperature sensor really measures is an *effect* of temperature on a material: a voltage appearing at a junction, or a resistance changing. That is why each family below starts with its cause-and-effect sentence, then a formula, never the other way round.

It is also why the performance words from [[mechatronics/06-sensor-performance-characteristics|lesson 6]] keep returning: sensitivity differs wildly between families (a thermocouple gives microvolts per degree, a thermistor divider gives volts per degree), and range and speed trade against each other. Classification from [[mechatronics/07-choosing-and-classifying-sensors|lesson 7]] returns too: the thermocouple is passive and deflection-type; the resistance thermometer and thermistor are active and need a supply and a divider or bridge to read.

## The three families side by side
<!-- bite: f4783835-b94c-4431-bb65-69c530477c4d -->

| Family | Effect used | Signal size | Character |
| --- | --- | --- | --- |
| Thermocouple | voltage from a difference | $\approx 41\ \mu\text{V}/^\circ\text{C}$ (teaching value) | passive, wide range, needs amplification and reference compensation |
| Pt100 resistance thermometer | resistance rises $\approx 0.385\ \Omega/^\circ\text{C}$ | $100\ \Omega$ at $0\ ^\circ\text{C}$, steady rise | active, accurate, slower through its sheath |
| NTC thermistor | resistance falls steeply | $30\ \text{k}\Omega$ to $0.9\ \text{k}\Omega$ over $0$ to $100\ ^\circ\text{C}$ (teaching curve) | active, very sensitive, strongly curved |

Those teaching values are the whole arithmetic kit for this lesson. A real part's datasheet curve replaces them; the *methods* — difference, straight line, divider — do not change.

## Thermocouples: a voltage from a difference
<!-- bite: 182bfa56-a38b-41f1-a3ff-a1c7864701b2 -->

Join two different metals at one end, keep the other ends apart, and heat the joined end. The junction effect (the Seebeck effect) pushes a voltage out of the open ends, and that voltage grows with the temperature *difference* between the joined end and the open ends. In words first: bigger difference, bigger voltage, and zero difference, zero voltage — which is why the reference junction must be at a known temperature before the voltage means anything.

As a formula, with a teaching sensitivity $S$ that we treat as constant over the range:

$$V = S \times (\text{hot junction} - \text{reference junction})$$

Real thermocouple sensitivity changes a little with temperature; the straight $V = S\,\Delta T$ model here is the teaching simplification, and the limits bite says so plainly.

## Worked example 1: thermocouple voltage from a difference
<!-- bite: 5b02d44f-d67d-4f10-a036-c45565354af3 -->

**Formula.** $V = S \times \Delta T$, with $S = 41\ \mu\text{V}/^\circ\text{C}$.

**Knowns:** difference $= 80\ ^\circ\text{C}$. **Want:** $V = ?$

**Put in the values:** $V = 41 \times 80 = 3280\ \mu\text{V} = \mathbf{3.28\ \text{mV}}$. Notice the size: millivolts, not volts. That tiny signal is why [[mechatronics/07-choosing-and-classifying-sensors|lesson 7]] called passive sensors cheap on power but hungry for amplification.

![Worked example 1: a thermocouple with sensitivity 41 microvolts per degree and a junction difference of 80 degrees gives 3.28 millivolts](images/model-temp-tc-we1.svg)

## Worked example 2: work backwards from the voltage
<!-- bite: 9acc5c8a-1255-40cf-b087-61bd2094caf7 -->

**Formula.** Rearranged: $\Delta T = V / S$. Then the hot junction is the reference plus the difference.

**Knowns:** $V = 2.05\ \text{mV}$, $S = 41\ \mu\text{V}/^\circ\text{C}$, reference junction at $25\ ^\circ\text{C}$. **Want:** hot junction temperature $= ?$

**Put in the values:** $\Delta T = 2050 / 41 = 50\ ^\circ\text{C}$, so hot junction $= 25 + 50 = \mathbf{75\ ^\circ\text{C}}$. The slip this guards against is answering "$50\ ^\circ\text{C}$" and stopping: $50$ is the *difference*, and the question asked for a temperature. The reference junction is half the measurement.

![Worked example 2: 2.05 mV at 41 microvolts per degree is a 50 degree difference; with the reference at 25 degrees the hot junction is 75 degrees](images/model-temp-tc-we2.svg)

## Resistance thermometers: resistance that rises steadily
<!-- bite: 69abf60f-1bef-4d3a-9528-74f6dad68f80 -->

Metals resist current more when hot, because their atoms jostle more. Platinum does this steadily and repeatably, so a Pt100 — $100\ \Omega$ at $0\ ^\circ\text{C}$ — is the laboratory favourite. Being active, it needs a measuring current pushed through it ([[mechatronics/07-choosing-and-classifying-sensors|lesson 7]] again), and the resistance is read from the voltage that current produces.

As a formula, the steady rise, with $\alpha = 0.00385$ per degree for platinum:

$$R = 100\,(1 + \alpha T)$$

where $T$ is in degrees Celsius. This straight line is a teaching approximation to the platinum characteristic over a modest range; over very wide ranges the real curve bends slightly, and the datasheet replaces the line.

## Worked example 3: Pt100 resistance at a temperature
<!-- bite: 5dd13768-4918-4fc2-8224-cdd4449e9f57 -->

**Formula.** $R = 100\,(1 + 0.00385\,T)$.

**Knowns:** $T = 80\ ^\circ\text{C}$. **Want:** $R = ?$

**Put in the values:** $R = 100 \times (1 + 0.00385 \times 80) = 100 \times 1.308 = \mathbf{130.8\ \Omega}$. Each degree adds a steady $0.385\ \Omega$ — steady is the selling point, and the reason this family calibrates so cleanly.

![Worked example 3: a Pt100 at 80 degrees has resistance 100 times (1 + 0.00385 times 80) = 130.8 ohms, on the straight rising line from 100 ohms at 0 degrees](images/model-temp-rtd-we3.svg)

## Worked example 4: temperature from a measured resistance
<!-- bite: 38f3f35d-2216-419d-8e4c-c704d1ca7338 -->

**Formula.** Rearranged: $T = (R/100 - 1) / \alpha$.

**Knowns:** $R = 115.4\ \Omega$. **Want:** $T = ?$

**Put in the values:** $T = (115.4/100 - 1) / 0.00385 = 0.154 / 0.00385 = \mathbf{40\ ^\circ\text{C}}$. The slip to avoid: the straight line starts at $100\ \Omega$ at $0\ ^\circ\text{C}$, so the "$-1$" (removing that starting $100$) is compulsory — dividing $115.4$ by $0.385$ directly answers a question nobody asked.

![Worked example 4: a Pt100 measuring 115.4 ohms is at (115.4/100 - 1) / 0.00385 = 40 degrees](images/model-temp-rtd-we4.svg)

## Thermistors: resistance that falls, then a divider
<!-- bite: ec1c0bdf-3866-4584-9d8d-29ae0f7efc7c -->

An NTC thermistor does the opposite, and harder: its resistance *falls* steeply and curved as temperature rises. Our teaching curve, in kilohms, is:

| Temperature ($^\circ\text{C}$) | 0 | 25 | 50 | 75 | 100 |
| --- | --- | --- | --- | --- | --- |
| Thermistor resistance ($\text{k}\Omega$) | 30 | 10 | 4.0 | 1.8 | 0.9 |

A resistance alone is not a voltage, so the thermistor goes in a divider with a fixed resistor across a supply. The current is the same through both, so the middle voltage takes the fixed resistor's share of the supply, in proportion:

$$V_{\text{node}} = V_s \times \frac{R_{\text{fixed}}}{R_{\text{thermistor}} + R_{\text{fixed}}}$$

As the thermistor falls with temperature, its share shrinks and the node's share grows: voltage *rises* with temperature in this wiring, which is the curve you will read backwards next.

## Worked example 5: divider voltage at 50 degrees
<!-- bite: 3f88c74a-8538-4dd7-afa1-35d669e79be4 -->

**Formula.** $V_{\text{node}} = V_s \times R_{\text{fixed}} / (R_{\text{thermistor}} + R_{\text{fixed}})$.

**Knowns:** $V_s = 5\ \text{V}$, $R_{\text{fixed}} = 10\ \text{k}\Omega$, and at $50\ ^\circ\text{C}$ the table gives $R_{\text{thermistor}} = 4.0\ \text{k}\Omega$. **Want:** $V_{\text{node}} = ?$

**Put in the values:** $V_{\text{node}} = 5 \times 10 / (4.0 + 10) = 50 / 14 = \mathbf{3.57\ \text{V}}$. Compare the cold end from the runnable check below: at $0\ ^\circ\text{C}$ the same divider gives $1.25\ \text{V}$. That swing — over $2\ \text{V}$ across the range — is the thermistor's famous sensitivity, bought with curvature.

## Seeing worked example 5
<!-- bite: 858c755d-c16a-4611-affb-1f53f3b44ded -->

![Worked example 5: a 5 volt divider with a 4 kilohm thermistor at 50 degrees over a fixed 10 kilohm resistor gives 5 times 10 / 14 = 3.57 volts at the middle node](images/model-temp-therm-we5.svg)

## Worked example 6: read the temperature back off the curve
<!-- bite: 986d5ce9-5a33-43b8-83c2-84c8836e365a -->

**Formula.** Rearranged for the thermistor: $R_{\text{thermistor}} = R_{\text{fixed}} \times (V_s - V_{\text{node}}) / V_{\text{node}}$. Then read the temperature off the teaching table.

**Knowns:** $V_{\text{node}} = 2.5\ \text{V}$, $V_s = 5\ \text{V}$, $R_{\text{fixed}} = 10\ \text{k}\Omega$. **Want:** temperature $= ?$

**Put in the values:** $R_{\text{thermistor}} = 10 \times (5 - 2.5) / 2.5 = \mathbf{10\ \text{k}\Omega}$, and the table puts $10\ \text{k}\Omega$ at $\mathbf{25\ ^\circ\text{C}}$. The slip: swapping numerator resistors inverts the answer. Writing which resistor is on top, as the picture does, is what prevents it.

## Seeing worked example 6
<!-- bite: 211665e7-660c-44d1-82fd-df5dd61ff01a -->

![Worked example 6: the divider node reads 2.5 volts, so the thermistor is 10 kilohms, and the falling NTC teaching curve places 10 kilohms at 25 degrees](images/model-temp-therm-we6.svg)

## Runnable check
<!-- bite: 2b7b88d5-e38c-4ccf-b68c-9020f1ee2d05 -->

All three translations in one small program. Save it as `temperature_check.py` and run `python3 temperature_check.py`:

```python
# temperature_check.py — run: python3 temperature_check.py

def thermocouple_mv(difference_deg, sensitivity_uv_per_deg=41):
    return sensitivity_uv_per_deg * difference_deg / 1000


def pt100_ohms(temp_deg):
    return 100 * (1 + 0.00385 * temp_deg)


def divider_volts(thermistor_kohm, fixed_kohm=10.0, supply_v=5.0):
    return supply_v * fixed_kohm / (thermistor_kohm + fixed_kohm)


print(thermocouple_mv(80))            # 3.28 mV for an 80-degree difference
print(round(pt100_ohms(80), 1))       # 130.8 ohms at 80 degrees
print(round(divider_volts(4.0), 2))   # 3.57 V from a 4 kohm thermistor
for temp in (0, 25, 50, 75, 100):
    print(temp, round(pt100_ohms(temp), 1), round(divider_volts({0: 30, 25: 10, 50: 4, 75: 1.8, 100: 0.9}[temp]), 2))
```

You should see `3.28`, `130.8`, `3.57`, then five rows: at $0\ ^\circ\text{C}$ the Pt100 is $100.0\ \Omega$ and the divider $1.25\ \text{V}$; at $25$, $109.6\ \Omega$ and $2.5\ \text{V}$; at $50$, $119.2\ \Omega$ and $3.57\ \text{V}$; at $75$, $128.9\ \Omega$ and $4.24\ \text{V}$; at $100$, $138.5\ \Omega$ and $4.59\ \text{V}$. The Pt100 column climbs evenly; the divider column climbs fast then flattens — the curve, in numbers.

## Common pitfalls and traps
<!-- bite: d87d0e9f-6148-48b2-93bd-fd99d9dfa9a8 -->

1. **Reporting a thermocouple difference as a temperature.** $50\ ^\circ\text{C}$ of difference with a $25\ ^\circ\text{C}$ reference is a $75\ ^\circ\text{C}$ hot junction. Always add the reference back.
2. **Forgetting the Pt100's starting $100\ \Omega$.** Temperature comes from $(R/100 - 1)/\alpha$, not from $R$ alone.
3. **Swapping the divider resistors.** The node voltage takes the *fixed* resistor's share in this wiring. Label the circuit before computing, every time.
4. **Expecting the thermistor to be straight.** Its curve flattens at high temperature; equal degree steps give unequal voltage steps. That is the family character, not a fault.
5. **Confusing sensitivity with size.** A thermocouple's $41\ \mu\text{V}/^\circ\text{C}$ and a divider's volts-per-degree describe different circuits; the divider's big swing is mostly the supply talking.
6. **Treating teaching values as a part number.** $41\ \mu\text{V}/^\circ\text{C}$, $0.00385$ and the kilohm table teach the methods. A real build reads its own datasheet curve.

## Limits: paper sensors, teaching curves
<!-- bite: 7e0f09db-c22a-424c-8329-e9f4fec66777 -->

- **Reference compensation is real work.** A bench thermocouple needs its reference junction measured and added back in electronics; worked example 2's extra step is exactly that work, done by hand here.
- **Lead wires count.** A two-wire Pt100 reads its leads as extra resistance — a $1\ \Omega$ lead error is about $2.6\ ^\circ\text{C}$. Real instruments use three- or four-wire sensing; the formula here assumes the resistance is the element's alone.
- **Self-heating.** The measuring current that reads a resistance thermometer or divider warms the element slightly. Keep the current small; the paper formula cannot feel it.
- **Curves bend at the ends.** The Pt100 line and the constant-$S$ thermocouple are teaching approximations over modest ranges. Outside them, use the part's datasheet curve — the methods still apply, point by point.
- **Speed is not in these formulas.** A sheathed probe lags the temperature it reports. Response time is a datasheet number to check ([[mechatronics/07-choosing-and-classifying-sensors|lesson 7]]), not something divider algebra can give you.

## Check your understanding
<!-- bite: 0784e956-2d5e-49bc-af2d-c7674166ca2a -->

Try each one before you open the answer.

1. <!-- q: mcq id="f41c76c1" -->
   Using the course definitions, which temperature sensor is **passive** — it produces its output with no external supply?

   - [x] A thermocouple
   - [ ] A Pt100 resistance thermometer
   - [ ] An NTC thermistor in a divider

   <details><summary>Answer</summary>

   The thermocouple makes its voltage from the junction difference itself. The Pt100 and the thermistor both need a current pushed through them to produce a readable signal, so both are active.

   </details>

2. <!-- q: gap id="0f1aba52" answers="difference;reference|known" -->
   A thermocouple voltage responds to the ___ between its hot junction and its ___ junction, which is why the reference must be held at a known temperature.

   <details><summary>Answer</summary>

   The difference, and the reference (known-temperature) junction. Zero difference always means zero voltage, whatever the absolute temperatures are.

   </details>

3. <!-- q: mcq id="96979dec" -->
   As temperature rises, what happens to an NTC thermistor's resistance, and to the divider node voltage in this lesson's wiring (thermistor on top, fixed resistor below)?

   - [x] Resistance falls; node voltage rises
   - [ ] Resistance rises; node voltage falls
   - [ ] Resistance falls; node voltage falls

   <details><summary>Answer</summary>

   NTC means the resistance falls. With the thermistor on top, its shrinking share leaves more of the supply across the fixed resistor, so the node voltage rises — $1.25\ \text{V}$ cold to $4.59\ \text{V}$ hot in the runnable check.

   </details>

4. <!-- q: open id="67a522c7" -->
   Why can a thermocouple alone never tell you the hot junction's absolute temperature?

   <details><summary>Answer</summary>

   Its voltage is proportional to the difference between the hot junction and the reference junction. A reading of $2.05\ \text{mV}$ is a $50\ ^\circ\text{C}$ difference at $41\ \mu\text{V}/^\circ\text{C}$ — that difference on a $25\ ^\circ\text{C}$ reference is a $75\ ^\circ\text{C}$ hot junction, but on a $0\ ^\circ\text{C}$ reference it would be $50\ ^\circ\text{C}$. Without measuring the reference separately, the absolute temperature is unknowable from the voltage alone.

   </details>

5. <!-- q: mcq id="f9a6da9c" -->
   A Pt100 reads $115.4\ \Omega$. Which calculation gives its temperature?

   - [x] $(115.4/100 - 1) / 0.00385 = 40\ ^\circ\text{C}$
   - [ ] $115.4 / 0.00385$
   - [ ] $115.4 \times 0.00385$

   <details><summary>Answer</summary>

   The first: strip off the $100\ \Omega$ it has at $0\ ^\circ\text{C}$, then divide the rise by the per-degree coefficient. The other two forget where the line starts.

   </details>

## Check your understanding: worked problems
<!-- bite: 8a3bfac1-4f6e-4c2d-9265-e0aa670027e6 -->

Fresh numbers, paper only. Work each one out before you type.

1. <!-- q: exact id="4c1bb92f" answer="40" tolerance="0.01" -->
   A thermocouple ($S = 41\ \mu\text{V}/^\circ\text{C}$) reads $1.64\ \text{mV}$. What junction difference, in degrees Celsius, does that represent?

   <details><summary>Answer</summary>

   $\Delta T = 1640 / 41 = \mathbf{40\ ^\circ\text{C}}$.

   </details>

2. <!-- q: exact id="ef427b35" answer="123.1" tolerance="0.01" -->
   What is the resistance, in ohms, of a Pt100 at $60\ ^\circ\text{C}$? Use $R = 100\,(1 + 0.00385\,T)$.

   <details><summary>Answer</summary>

   $R = 100 \times (1 + 0.00385 \times 60) = 100 \times 1.231 = \mathbf{123.1\ \Omega}$.

   </details>

3. <!-- q: exact id="c9a5056b" answer="4" tolerance="0.01" -->
   In this lesson's divider ($V_s = 5\ \text{V}$, fixed resistor $10\ \text{k}\Omega$ below), the thermistor is $2.5\ \text{k}\Omega$. What is the node voltage, in volts?

   <details><summary>Answer</summary>

   $V = 5 \times 10 / (2.5 + 10) = 50 / 12.5 = \mathbf{4.0\ \text{V}}$.

   </details>

4. <!-- q: exact id="3d53da03" answer="30" tolerance="0.01" -->
   The same divider's node reads $1.25\ \text{V}$. What is the thermistor resistance, in kilohms?

   <details><summary>Answer</summary>

   $R = 10 \times (5 - 1.25) / 1.25 = 37.5 / 1.25 = \mathbf{30\ \text{k}\Omega}$ — the cold end of the teaching table, $0\ ^\circ\text{C}$.

   </details>

## Practice — independent task
<!-- bite: 057a5b3a-42d7-4fb8-9b72-2a44becb4642 -->

No sensor is in your hand for any of this; it is all paper, deliberately.

1. **Two readings, one thermocouple.** A thermocouple ($41\ \mu\text{V}/^\circ\text{C}$) reads $2.46\ \text{mV}$ with its reference in iced water at $0\ ^\circ\text{C}$, and later $1.64\ \text{mV}$ with its reference at $20\ ^\circ\text{C}$. Find the hot junction temperature both times, and show the two routes land on the same hot junction.
2. **Build the Pt100 table.** Using $R = 100\,(1 + 0.00385\,T)$, tabulate resistance every $20\ ^\circ\text{C}$ from $0$ to $100\ ^\circ\text{C}$, then mark where a $1\ \Omega$ lead-wire error lands in degrees (about $2.6\ ^\circ\text{C}$ — show your division).
3. **Divider extremes.** For the lesson divider, compute the node voltage at every teaching-table temperature, and state which end of the range resolves temperature more finely, and why.

**Done when** all three are worked in full — formula, knowns, values, bold answer — the thermocouple pair agrees, and the divider table matches the runnable check's column.

## Before moving on
<!-- bite: be5f8f52-68f8-4150-bd72-5a6497889880 -->

You are done when you can turn a difference into millivolts and back (adding the reference), a temperature into Pt100 ohms and back (removing the starting $100$), and a thermistor resistance into a divider voltage and back onto the curve — and say which of the three is passive.

Recap: thermocouple $V = S\,\Delta T$ (difference, then add the reference); Pt100 $R = 100\,(1 + 0.00385\,T)$; NTC divider $V = V_s R_{\text{fixed}} / (R_{\text{thermistor}} + R_{\text{fixed}})$ with resistance falling as temperature rises.

**Next:** [[mechatronics/10-measuring-vibration-and-acceleration|Measuring Vibration and Acceleration]] swaps temperature for shake: an accelerometer turns acceleration into charge, and the same formula-first discipline turns picocoulombs into volts.

## Related
<!-- bite: bbdf7e1e-6835-4a77-b7b4-c2d8ec70b938 -->

- [[mechatronics/05-sensors-and-transducers|Sensors and Transducers]]: the conversion chain these temperature sensors sit in.
- [[mechatronics/06-sensor-performance-characteristics|Sensor Performance Characteristics]]: sensitivity, resolution and accuracy for each family.
- [[mechatronics/12-designing-a-sensor-system|Designing a Sensor System]]: putting a temperature sensor into a complete, budgeted system.

## About this lesson
<!-- bite: 3eba53b0-9e55-4b20-8114-941754303963 -->

**Level:** introductory, simple rearrangement. It covers thermocouples (difference voltage, reference junction), Pt100 resistance thermometers, and NTC thermistors in a divider, each with worked examples in both directions, a runnable check, and paper-only practice — no real sensor is used or claimed. It is in section B (sensors and measurement), after [[mechatronics/08-measurement-uncertainty|Measurement Uncertainty and Error Propagation]].

**Source:** planned from the SSG 415 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide (thermocouples, RTDs and thermistors). Teaching values ($41\ \mu\text{V}/^\circ\text{C}$, $0.00385$ per degree, the kilohm table) are stated as teaching values; every pictured number is asserted in `scripts/diagrams/mechatronics_models.py`.
