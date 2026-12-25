---
id: 9959fb95-25be-48fd-a88d-6756b85a41a1
kind: checkpoint
minutes: 60
---

# Checkpoint 1: Fundamentals and Sensors

A 1-hour test on [[mechatronics/01-what-mechatronics-is|lesson 01]] to [[mechatronics/09-measuring-temperature|lesson 09]]: what mechatronics is, its five elements and design process, real mechatronic systems, then sensors and measurement — transducers, performance characteristics, classification and datasheets, uncertainty, and measuring temperature. Take it when you have finished [[mechatronics/09-measuring-temperature|lesson 09]], before vibration ([[mechatronics/10-measuring-vibration-and-acceleration|lesson 10]]).

**Instructions:** answer **all 18 questions**. The paper is out of $60$ marks. Time allowed: **1 hour**; you can pause it. Have paper, a pen and a calculator ready. The short questions are marked for you; for the longer ones, write your answer on paper, then mark yourself against the worked answer after you submit. All questions use fresh numbers and examples, so you apply what you learned rather than remember the lessons' own examples.

## Question 1
<!-- q: mcq id="22d90741" marks="3" -->

Anti-lock braking measures each wheel's speed, spots a wheel about to lock, and releases that wheel's brake pressure. Which description fits it best?

- [x] A mechatronic system: sensing, deciding and acting designed together
- [ ] A purely mechanical brake with electronics bolted on afterwards
- [ ] A sensor, because it contains wheel-speed sensors
- [ ] An actuator, because it moves brake fluid

<details><summary>Solution</summary>

The first: no single part does this. The wheel-speed sensing, the control law and the hydraulic actuation only work as one integrated loop — the definition from [[mechatronics/01-what-mechatronics-is|lesson 1]] and [[mechatronics/04-examples-of-mechatronic-systems|lesson 4]]. Calling it "a sensor" names one part; calling the whole loop mechatronic names the system.

**Revise:** [[mechatronics/04-examples-of-mechatronic-systems|04 — Examples of Mechatronic Systems]].

</details>

## Question 2
<!-- q: gap id="710604c1" marks="3" answers="physical modelling|physical-modelling;software and data acquisition|software" -->

The five elements of mechatronics are: ___; sensors and actuators; signals and systems; computers and logic systems; and ___.

<details><summary>Solution</summary>

**Physical modelling** first (the maths of the machine), then sensors and actuators, signals and systems, computers and logic systems, and finally **software and data acquisition**. Remove any one and the product stops being mechatronic.

**Revise:** [[mechatronics/02-the-five-elements-of-mechatronics|02 — The Five Elements of Mechatronics]].

</details>

## Question 3
<!-- q: mcq id="b6c23809" marks="3" -->

In the mechatronic design process, at which stage do you first write the system's equations from first principles?

- [ ] Hardware-in-the-loop testing
- [x] First-principle mathematical modelling, early in the process (before detailed design)
- [ ] Deployment and life-cycle support
- [ ] Recognising the need

<details><summary>Solution</summary>

Modelling comes early: after the need is recognised and the functional specification written, you model from first principles, *then* select sensors/actuators against that model, then detail-design, prototype and test. Testing (hardware-in-the-loop) verifies the model; it does not create it.

**Revise:** [[mechatronics/03-the-mechatronic-design-process|03 — The Mechatronic Design Process]].

</details>

## Question 4
<!-- q: mcq id="4347cb9d" marks="3" -->

Electronic stability control reuses the ABS hydraulic valve block to brake individual wheels. Why is that reuse a sign of mechatronic design?

- [x] One actuator set serves several control functions, designed together
- [ ] ESC therefore needs no sensors of its own
- [ ] It proves hydraulics is electronic
- [ ] It removes the need for a controller

<details><summary>Solution</summary>

Sharing actuators across control functions is efficient integration: ESC adds its own sensing (accelerometers, yaw rate) and computing, and shares only the actuation hardware with ABS. One actuator set, several functions — cost and weight saved, functions designed as one system.

**Revise:** [[mechatronics/04-examples-of-mechatronic-systems|04 — Examples of Mechatronic Systems]].

</details>

## Question 5
<!-- q: exact id="5a4bfb78" marks="3" answer="23.4" tolerance="0.01" -->
A spring used as a force transducer has stiffness $K = 260\ \text{N/m}$ and stretches $0.09\ \text{m}$ under load. Using $F = Ky$, what force in newtons is applied? (3 marks)

<details><summary>Solution</summary>

$F = 260 \times 0.09 = \mathbf{23.4\ \text{N}}$.

**Revise:** [[mechatronics/05-sensors-and-transducers|05 — Sensors and Transducers]].

</details>

## Question 6
<!-- q: sketch id="81deefcc" marks="3" -->

Draw the instrumentation chain for a drone holding its height: measurand → sensor/transducer → signal processing → input/output structure → application. Label each stage with the drone example (height by barometer/rangefinder, conditioned height signal, into the flight computer, holding altitude). (3 marks)

<details><summary>Solution</summary>

![The instrumentation chain: a measurand is picked up by a sensor or transducer, passed through signal processing and an input/output structure, and used by the application](images/mecha-instrumentation-chain.svg)

What to check:
- the measurand named first (height), not the sensor;
- the sensor stage converting height to a signal (barometer pressure or rangefinder distance);
- conditioning/processing and the converter/interface before the application;
- the flight computer (application) last, acting back through the motors.

**Revise:** [[mechatronics/05-sensors-and-transducers|05 — Sensors and Transducers]].

</details>

## Question 7
<!-- q: exact id="73cb4258" marks="3" answer="20" tolerance="0.01" -->
A temperature sensor gives $0.6\ \text{V}$ at $30\ ^\circ\text{C}$ and $1.8\ \text{V}$ at $90\ ^\circ\text{C}$. What is its sensitivity, in mV/°C? (3 marks)

<details><summary>Solution</summary>

$S = (1.8 - 0.6)/(90 - 30) = 1.2/60 = 0.020\ \text{V}/^\circ\text{C} = \mathbf{20\ \text{mV}/^\circ\text{C}}$.

**Revise:** [[mechatronics/06-sensor-performance-characteristics|06 — Sensor Performance Characteristics]].

</details>

## Question 8
<!-- q: exact id="ef3eedaa" marks="3" answer="-2" tolerance="0.01" -->
A bath is truly at $80\ ^\circ\text{C}$ and the sensor reads $78.4\ ^\circ\text{C}$. What is the error as a percentage of the true value? Give the signed number only. (3 marks)

<details><summary>Solution</summary>

Error $= 78.4 - 80 = -1.6\ ^\circ\text{C}$; $-1.6/80 \times 100 = \mathbf{-2\ \%}$ (it reads low — denominator is the true value).

**Revise:** [[mechatronics/06-sensor-performance-characteristics|06 — Sensor Performance Characteristics]].

</details>

## Question 9
<!-- q: mcq id="ad5e802e" marks="3" -->

The true value is $25.00\ \text{N}$. Sensor P reads $25.01, 24.99, 25.02, 24.98$; sensor Q reads $26.40, 26.42, 26.41, 26.39$; sensor R reads $24.2, 25.8, 25.1, 24.9$. Which is precise but **not** accurate?

- [ ] P
- [x] Q
- [ ] R
- [ ] Neither — all are inaccurate

<details><summary>Solution</summary>

Q: its readings agree within $0.03\ \text{N}$ (precise) but sit about $1.4\ \text{N}$ above truth (not accurate) — a fixed offset calibration could remove. P is precise and accurate; R scatters around the truth.

**Revise:** [[mechatronics/06-sensor-performance-characteristics|06 — Sensor Performance Characteristics]].

</details>

## Question 10
<!-- q: mcq id="4d574312" marks="3" -->

Using the course definitions, which of these temperature sensors is **passive** (makes its own output, no supply)?

- [ ] Pt100 resistance thermometer
- [ ] NTC thermistor in a divider
- [x] Thermocouple

<details><summary>Solution</summary>

The thermocouple generates its voltage from the junction difference itself. The Pt100 and thermistor are resistive: both need a drive current through a divider/bridge to produce a voltage.

**Revise:** [[mechatronics/07-choosing-and-classifying-sensors|Choosing and Classifying Sensors]].

</details>

## Question 11
<!-- q: open id="a1f99b48" marks="6" -->

A drone must land within $\pm 10\ \text{cm}$ using a downward rangefinder whose datasheet says: range $0.2$–$8\ \text{m}$, accuracy $\pm 3\ \text{cm}$, update rate $500\ \text{Hz}$. The flight controller needs height from ground level to $120\ \text{m}$ and updates at $400\ \text{Hz}$. (a) Check range, accuracy margin and rate against the requirements, with numbers. (b) State the right design conclusion. (6 marks)

<details><summary>Solution</summary>

(a) Range coverage $= 8/120 = 0.067 \ll 1$: **fails** for transit height (fine for landing only). Accuracy margin $= 10/3 = 3.33 > 1$: passes. Rate ratio $= 500/400 = 1.25 > 1$: passes. (2 marks per check if the ratio is computed and compared with 1 — 3 marks total for (a) with all verdicts.)

(b) (3 marks) Pair the rangefinder (landing, $0$–$8\ \text{m}$) with a barometer/GPS for height above $8\ \text{m}$. One failed must-have (range) rules a sensor out *for that part of the job*; it does not waste its passing accuracy/rate where it does cover.

**Revise:** [[mechatronics/07-choosing-and-classifying-sensors|Choosing and Classifying Sensors]].

</details>

## Question 12
<!-- q: exact id="76d40d63" marks="3" answer="4.4721" sigfigs="3" -->
Power is $P = V^2/R$. Voltage is known to $\pm 1\ \%$ and resistance to $\pm 4\ \%$. What is the relative uncertainty in $P$, in percent (3 s.f.)? (3 marks)

<details><summary>Solution</summary>

Components: voltage $2 \times 1\ \% = 2\ \%$ (squared), resistance $1 \times 4\ \% = 4\ \%$. Root-sum-square: $\sqrt{2^2 + 4^2} = \sqrt{20} = \mathbf{4.47\ \%}$.

**Revise:** [[mechatronics/08-measurement-uncertainty|Measurement Uncertainty and Error Propagation]].

</details>

## Question 13
<!-- q: exact id="210aaa27" marks="3" answer="5" tolerance="0.01" -->
A result is $q = x^3/y^2$. The relative uncertainty of $x$ is $1\ \%$ and of $y$ is $2\ \%$. What is the relative uncertainty of $q$, in percent? (3 marks)

<details><summary>Solution</summary>

Power rule: $\sqrt{(3 \times 1)^2 + (2 \times 2)^2} = \sqrt{9 + 16} = \mathbf{5\ \%}$.

**Revise:** [[mechatronics/08-measurement-uncertainty|Measurement Uncertainty and Error Propagation]].

</details>

## Question 14
<!-- q: exact id="5cc29ac2" marks="3" answer="30" tolerance="0.01" -->
A thermocouple with sensitivity $41\ \mu\text{V}/^\circ\text{C}$ reads $1.23\ \text{mV}$. What junction difference, in degrees Celsius, does that represent? (3 marks)

<details><summary>Solution</summary>

$\Delta T = 1230/41 = \mathbf{30\ ^\circ\text{C}}$ (a *difference* — add the reference junction to get an absolute temperature).

**Revise:** [[mechatronics/09-measuring-temperature|09 — Measuring Temperature]].

</details>

## Question 15
<!-- q: sketch id="5d718bc9" marks="3" -->

Sketch the Pt100 resistance–temperature line ($R = 100(1 + 0.00385T)\ \Omega$) from $0$ to $100\ ^\circ\text{C}$, marking the values at $0$, $50$ and $100\ ^\circ\text{C}$. (3 marks)

<details><summary>Solution</summary>

![Pt100 resistance rising steadily from 100 ohms at 0 degrees through 119.2 ohms at 50 degrees to 138.5 ohms at 100 degrees](images/model-cp1-rtd.svg)

What to check:
- straight line starting at $100\ \Omega$ at $0\ ^\circ\text{C}$;
- $119.2\ \Omega$ (about $119$) marked at $50\ ^\circ\text{C}$;
- $138.5\ \Omega$ (about $139$) at $100\ ^\circ\text{C}$;
- steady rise of $0.385\ \Omega$ per degree (equal steps, straight line).

**Revise:** [[mechatronics/09-measuring-temperature|09 — Measuring Temperature]].

</details>

## Question 16
<!-- q: sketch id="c85fbefa" marks="3" -->

Draw the thermistor divider of [[mechatronics/09-measuring-temperature|lesson 9]] ($5\ \text{V}$ supply, thermistor $10\ \text{k}\Omega$ at $25\ ^\circ\text{C}$ on top, fixed $10\ \text{k}\Omega$ below) and mark the node voltage. (3 marks)

<details><summary>Solution</summary>

![Divider: 5 V supply, thermistor 10 kilohms at 25 degrees on top, fixed 10 kilohms below; node voltage = 5 x 10/(10+10) = 2.5 V](images/model-cp1-divider.svg)

What to check:
- supply at top, ground at bottom, thermistor and fixed resistor in series;
- node taken between them (thermistor above, fixed below);
- node labelled $2.5\ \text{V}$ ($5 \times 10/(10+10)$).

**Revise:** [[mechatronics/09-measuring-temperature|09 — Measuring Temperature]].

</details>

## Question 17
<!-- q: open id="940394a2" marks="6" -->

A furnace must be monitored from $200\ ^\circ\text{C}$ to $900\ ^\circ\text{C}$ in exhaust gas, and a battery pack must be watched from $0$ to $60\ ^\circ\text{C}$ for warming. Choose a sensor family for each from {thermocouple, Pt100, NTC thermistor}, justifying with range, sensitivity/signal size, and active/passive behaviour. (6 marks)

<details><summary>Solution</summary>

Furnace: **thermocouple** (2 marks) — refractory range to many hundreds of degrees, rugged junction in gas; its $\approx 41\ \mu\text{V}/^\circ\text{C}$ needs amplification and reference compensation, the accepted price. Pt100/thermistor electronics and elements do not belong in $900\ ^\circ\text{C}$ exhaust.

Battery: **NTC thermistor** (2 marks) — huge resistance swing ($30\ \text{k}\Omega \to$ a few $\text{k}\Omega$) over $0$–$60\ ^\circ\text{C}$ gives volts of divider swing from a $5\ \text{V}$ supply, ideal for watchdog thresholds. Active divider current costs a little power and self-heats slightly — keep the divider current small (named here, 1 mark).

General justification marks (1 mark): range fit stated for both choices; passive/active consequence named for at least the thermocouple (no supply, tiny signal) vs the divider (supply needed, big signal).

**Revise:** [[mechatronics/09-measuring-temperature|09 — Measuring Temperature]].

</details>

## Question 18
<!-- q: exact id="dcc42949" marks="3" answer="15" tolerance="0.01" -->
In the lesson divider ($V_s = 5\ \text{V}$, fixed $10\ \text{k}\Omega$ below the thermistor), the node reads $2.0\ \text{V}$. What is the thermistor resistance, in kilohms? (3 marks)

<details><summary>Solution</summary>

$R_{th} = R_f (V_s - V)/V = 10 \times (5 - 2)/2 = \mathbf{15\ \text{k}\Omega}$.

**Revise:** [[mechatronics/09-measuring-temperature|09 — Measuring Temperature]].

</details>

## About this checkpoint

Checkpoint 1 of 3: [[mechatronics/01-what-mechatronics-is|lesson 01]]–[[mechatronics/09-measuring-temperature|lesson 09]], leaning on section B (sensors and measurement, [[mechatronics/05-sensors-and-transducers|lesson 05]]–[[mechatronics/09-measuring-temperature|lesson 09]]), per the subject's 25/50/75% checkpoints after [[mechatronics/09-measuring-temperature|lesson 09]], [[mechatronics/18-electrical-systems-and-analogies|lesson 18]] and [[mechatronics/28-supervisory-and-sequential-control|lesson 28]]. Every number is asserted in `scripts/diagrams/mechatronics_models.py` (wave-16 check block) before use; the two fresh sketch pictures are generated there too. Questions are written from the lessons with fresh numbers — no past paper is reproduced (none is held in the vault's sources for this subject).
