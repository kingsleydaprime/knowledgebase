---
id: 3f85fd42-9d7d-4d75-83cf-d6147107b935
---

# Solenoids and Relays

**A solenoid turns coil current into a pull that falls with the square of the air gap, and a relay uses a small coil current to switch a much larger load through its contacts — both sized by three divisions: force, coil current, and contact rating.**

These are the simplest electromagnetic actuators and switches in mechatronics, and the ones a prototype reaches for first: a solenoid to tug a latch or valve, a relay to switch a heater or motor from a logic signal. Everything here is paper sizing with teaching values — no coil is energised in this lesson — and each worked example ends in a check against a rating, which is how these parts are actually chosen.

## Before you start
<!-- bite: 39d0b264-b398-4632-bda9-9ba4573475c1 -->

You should know the sensor/actuator loop ([[mechatronics/04-examples-of-mechatronic-systems|Examples of Mechatronic Systems]]), passive/active devices ([[mechatronics/07-choosing-and-classifying-sensors|Choosing and Classifying Sensors]]) and Ohm's law ([[mechatronics/18-electrical-systems-and-analogies|Electrical Systems and the Two Analogies]]). You need area of a circle and squares.

After this lesson you will be able to:

1. estimate solenoid pull from ampere-turns, pole area and gap, and predict the effect of doubling the gap;
2. size a relay coil: current from voltage and resistance, power, pull-in voltage;
3. check a load against a contact rating in volt-amperes.

**Honesty box:** paper sizing only. The force formula is the standard flat-pole teaching approximation; real solenoid datasheets (pull curves, duty cycle, heating) govern a real choice, as the limits bite states.

## What solenoids and relays are
<!-- bite: 8b70e804-8831-4eb8-8013-0e1ca0900762 -->

Wind current through a coil wrapped around an iron core and the core becomes a magnet: energise it and it pulls a plunger (or another iron piece) toward itself. That is a **solenoid actuator** — electrical in, mechanical pull out, in one moving part. A **relay** is the same physics arranged as a switch: a small coil current pulls an armature, the armature moves electrical contacts, and those contacts switch a separate, larger circuit. One device moves things; the other multiplies your control authority. Both are sized by the same three questions: how hard does it pull, how much current must the coil draw, and can the contacts/mechanism carry the job?

## Think of it like this
<!-- bite: 21710e3a-1ed2-412b-aae4-fe80cf2f2d33 -->

Think of a doorbell. Press the button (a small signal) and an electromagnet inside yanks a hammer into the bell — the solenoid doing a job movement from a whisper of intention. A relay is the same bell hammer rewired: instead of hitting a bell, it throws a switchblade that connects a big wire carrying power for a heater or motor. In both cases a modest coil current commands a much larger effect, and the linkage — plunger or armature — is what the rest of the machine feels.

**Where the analogy stops working.** A doorbell hammer is happy with any supply that rings it. Real solenoids pull catastrophically weaker across a gap (force falls with gap squared, worked example 2), heat up under continuous energising, and relays arc at their contacts under inductive loads. The arithmetic below exists because “it clicked on the bench” is not a rating.

## Terms used with solenoids and relays
<!-- bite: 0546426f-f374-4535-97bc-46bc40884e21 -->

1. **Solenoid**: this is a coil of wire around a core that produces a magnetic field when current flows, used to pull a plunger or armature linearly.
2. **Ampere-turns, $NI$**: this is turns $N$ times current $I$, the coil's magnetising strength. Doubling either doubles $NI$ — and quadruples the pull in the teaching formula.
3. **Air gap**: this is the remaining space between pole face and plunger. Pull is fiercest at zero gap and falls as the square of the gap.
4. **Relay**: this is an electromagnetic switch: coil current moves an armature that opens/closes contacts in a separate circuit.
5. **Coil resistance**: this is the resistance of the relay/solenoid coil winding. Coil current is supply voltage divided by it (Ohm's law).

## More terms used with solenoids and relays
<!-- bite: c1f7ed8f-f8b8-40f6-acd7-357ebf94da8d -->

6. **Pull-in voltage**: this is the supply voltage at which the armature reliably pulls in, typically a stated fraction (often 75 %) of nominal coil voltage.
7. **Contact rating**: this is the maximum voltage × current (volt-amperes) the contacts may switch, stated per contact type (resistive/inductive ratings differ).
8. **Pull force**: this is the axial force at a stated gap and current, from the datasheet pull curve — the number every solenoid choice is checked against.

## Worked example 1: solenoid pull from NI, area and gap
<!-- bite: 6eb3798a-ef8f-4668-85b3-2556efdfde50 -->

**Formula.** Teaching flat-pole pull: $F = \dfrac{\mu_0 A (NI)^2}{2g^2}$, with $\mu_0 = 4\pi \times 10^{-7}$, pole area $A$, gap $g$.

**Knowns:** pole diameter $20\ \text{mm}$ ($A = \pi d^2/4 = 3.14 \times 10^{-4}\ \text{m}^2$), $NI = 800$ ampere-turns, $g = 2\ \text{mm}$. **Want:** $F = ?$

**Put in the values:** $F = (4\pi \times 10^{-7} \times 3.14 \times 10^{-4} \times 800^2) / (2 \times (2 \times 10^{-3})^2) = \mathbf{31.6\ \text{N}}$. That is a firm tug — enough for a latch or small valve — from a coil you can hold. The formula is the flat-face approximation: real pull curves (limits) replace it for a chosen part.

![Worked example 1: solenoid coil of 800 ampere-turns pulling a plunger across a 2 mm gap with about 31.6 N](images/logic-sol-force.svg)

## Worked example 2: double the gap, quarter the force (slip case)
<!-- bite: 2c44ec0b-e776-4267-9fcf-26d3e1cc953d -->

**Formula.** Same formula; only $g$ changes, and $F \propto 1/g^2$.

**Knowns:** worked example 1's coil and pole, gap now $4\ \text{mm}$. **Want:** $F = ?$

**Put in the values:** doubling $g$ divides $F$ by $2^2 = 4$: $31.6 / 4 = \mathbf{7.9\ \text{N}}$. This is why solenoids are sized at the *working* gap, not the closed gap, and why a sticking plunger one millimetre proud can fail a design that “worked” closed on the bench. Most solenoid failures in prototypes are gap failures wearing a current disguise.

![Worked example 2: doubling the gap from 2 mm to 4 mm quarters the pull, from 31.6 N to 7.9 N](images/logic-sol-gap.svg)

## Worked example 3: relay coil current, power and pull-in
<!-- bite: 55080b31-87e3-45e4-a1c2-c4be6d43aafb -->

**Formula.** $I_{coil} = V/R_{coil}$; $P = V I$; pull-in (teaching spec) at 75 % of nominal.

**Knowns:** coil $24\ \text{V}$, $R_{coil} = 480\ \Omega$. **Want:** current, power, pull-in voltage $= ?$

**Put in the values:** $I = 24/480 = 0.050\ \text{A} = \mathbf{50\ \text{mA}}$; $P = 24 \times 0.050 = \mathbf{1.2\ \text{W}}$; pull-in $= 0.75 \times 24 = \mathbf{18\ \text{V}}$. So a logic output must deliver $50\ \text{mA}$ at $24\ \text{V}$ to hold this relay (or a transistor must switch it), and the control supply must stay above $18\ \text{V}$ under load. Coil arithmetic is Ohm's law with consequences.

![Worked example 3: relay coil 24 V, 480 ohms draws 50 mA, dissipates 1.2 W, pulls in at 18 V](images/logic-relay-coil.svg)

## Worked example 4: checking the load against the contact rating
<!-- bite: 05d51807-049e-4b4a-9017-3bb5e5542e18 -->

**Formula.** Load volt-amperes $= V \times I$; compare with the contact rating $V_{rated} \times I_{rated}$ — both voltage *and* current must fit.

**Knowns:** load $230\ \text{V}$, $3\ \text{A}$ (resistive heater); contacts rated $250\ \text{V}$, $5\ \text{A}$. **Want:** pass or fail $= ?$

**Put in the values:** load $= 230 \times 3 = \mathbf{690\ \text{VA}}$; rating $= 250 \times 5 = \mathbf{1250\ \text{VA}}$; and $230 < 250$, $3 < 5$ individually. **Passes** with margin. The slip: checking VA alone. A $24\ \text{V}$ $10\ \text{A}$ load is only $240\ \text{VA}$ yet exceeds a $5\ \text{A}$ contact's current rating outright.

![Worked example 4: load 690 VA against a 1250 VA contact rating passes, with both voltage and current inside their limits](images/logic-relay-contact.svg)

## Runnable check
<!-- bite: 59587d95-a667-4bd9-ba4b-9f79904eb4f1 -->

The sizing arithmetic in one program. Save it as `relay_check.py` and run `python3 relay_check.py`:

```python
# relay_check.py — run: python3 relay_check.py
import math

def solenoid_force_n(ni, gap_m, area_m2=math.pi * 0.02 ** 2 / 4):
    return 4 * math.pi * 1e-7 * area_m2 * ni ** 2 / (2 * gap_m ** 2)


print(round(solenoid_force_n(800, 0.002), 1))   # 31.6 N
print(round(solenoid_force_n(800, 0.004), 1))   # 7.9 N: double gap, quarter force
print(round(24 / 480 * 1000))                   # 50 mA coil current
print(230 * 3, 250 * 5)                         # 690 VA load vs 1250 VA rating
```

You should see `31.6`, `7.9`, `50`, then `690 1250` — worked examples 1–4 recomputed.

## Common pitfalls and traps
<!-- bite: 6612d2bf-8062-4190-bc9a-66da15c2836d -->

1. **Sizing pull at zero gap.** Force lives at the working gap; $1/g^2$ punishes optimism (worked example 2).
2. **Confusing $NI$ with $I$.** Pull follows $(NI)^2$: halving turns quarters force at the same current. Count turns, not just amps.
3. **Driving a relay coil from a logic pin directly.** $50\ \text{mA}$ at $24\ \text{V}$ is beyond most logic outputs; switch coils with a transistor/driver and check pull-in under load.
4. **VA-only contact checks.** Voltage and current ratings bind separately, and inductive loads need the inductive rating (arcing).
5. **Continuous energising of intermittent solenoids.** Many are rated for short duty; held-open coils cook. Duty cycle is a datasheet line, not a detail.
6. **Forgetting the flyback path.** Switching off an inductive coil kicks a voltage spike back into the driver. Real circuits include a flyback diode; paper designs must at least name it.

## Limits: teaching formulas, rated parts
<!-- bite: 9408df6b-ef1b-4426-967c-02454500ad75 -->

- **The pull formula is an approximation** (flat pole face, uniform field). Real choice uses the manufacturer's pull-vs-gap curve at your voltage and duty cycle.
- **Heat is the silent rating.** Coil power ($VI$) warms the winding, resistance rises, current and pull fall. Continuous-duty parts are built and rated for it; intermittent ones are not.
- **Contacts arc.** Breaking inductive current (motors, solenoids themselves) strikes arcs that erode contacts. Ratings distinguish resistive from inductive loads for this reason.
- **Life is in operations.** Relay and solenoid mechanical/electrical life are finite (often $10^5$–$10^7$ operations); fast-cycling jobs on relays fail by wear, not by arithmetic.

## Check your understanding
<!-- bite: b223ad41-6f9a-40d5-88da-c736c3af0a74 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1405a207" -->
   A solenoid that pulled $32\ \text{N}$ at a $2\ \text{mm}$ gap is re-mounted with a $4\ \text{mm}$ working gap, same coil. Pull is now approximately:

   - [x] $8\ \text{N}$ (force falls with gap squared)
   - [ ] $16\ \text{N}$ (halved with the gap)
   - [ ] $32\ \text{N}$ (the coil is unchanged)

   <details><summary>Answer</summary>

   $F \propto 1/g^2$: doubling the gap quarters the force, $32/4 = 8\ \text{N}$. Worked example 2 is this slip with numbers.

   </details>

2. <!-- q: gap id="244cb577" answers="voltage;resistance" -->
   Relay coil current is the supply ___ divided by the coil ___, by Ohm's law.

   <details><summary>Answer</summary>

   Voltage, resistance. $I = V/R$ — worked example 3's $24/480 = 50\ \text{mA}$.

   </details>

3. <!-- q: mcq id="e2c01224" -->
   A contact is rated $250\ \text{V}$, $5\ \text{A}$. Which load can it switch (resistive)?

   - [x] $230\ \text{V}$ at $3\ \text{A}$
   - [ ] $24\ \text{V}$ at $10\ \text{A}$ (only $240\ \text{VA}$)
   - [ ] $400\ \text{V}$ at $1\ \text{A}$

   <details><summary>Answer</summary>

   Only the first: both voltage ($230 < 250$) and current ($3 < 5$) fit. The $24\ \text{V}$ load fails on current despite fewer VA; the $400\ \text{V}$ load fails on voltage despite fewer amps.

   </details>

4. <!-- q: open id="114be93f" -->
   A prototype solenoid “worked on the bench” but fails to pull its latch in the machine. Using this lesson’s physics, give the two most likely causes and the check for each.

   <details><summary>Answer</summary>

   (1) Working gap larger in the machine (mounting tolerance, paint, misalignment): pull falls as $1/g^2$ — measure the actual working gap and compare pull at *that* gap. (2) Coil voltage sagging under load below pull-in (supply resistance, long wires): pull follows $(NI)^2$ — measure coil voltage/current at the terminals while energised, not at the supply. Both are arithmetic failures wearing mechanical disguises.

   </details>

5. <!-- q: mcq id="ead89272" -->
   Why must a transistor driving a relay coil usually have a flyback diode across the coil?

   - [x] At switch-off the collapsing field kicks a voltage spike back into the transistor
   - [ ] To make the coil pull in faster
   - [ ] Relays do not need decoupling

   <details><summary>Answer</summary>

   The coil's inductance resists sudden current change with a spike that can exceed the transistor's rating. The diode gives the current a safe circulating path at switch-off. (It slightly delays release — a named trade-off, outside this lesson's arithmetic.)

   </details>

## Check your understanding: worked problems
<!-- bite: 01383886-2bbe-4632-9b8b-5501d3156927 -->

Fresh numbers, paper sizing only.

1. <!-- q: exact id="3b2e63da" answer="50" tolerance="0.01" -->
   A relay coil is $12\ \text{V}$ with resistance $240\ \Omega$. What current, in milliamps, does it draw?

   <details><summary>Answer</summary>

   $I = 12/240 = 0.05\ \text{A} = \mathbf{50\ \text{mA}}$.

   </details>

2. <!-- q: exact id="2a234611" answer="7.9" tolerance="0.01" -->
   Using the teaching formula $F = \mu_0 A (NI)^2 / (2g^2)$ with a $20\ \text{mm}$ pole ($A = 3.14 \times 10^{-4}\ \text{m}^2$), $NI = 600$ ampere-turns and gap $g = 3\ \text{mm}$, what pull, in newtons (one decimal), results?

   <details><summary>Answer</summary>

   $F = (4\pi \times 10^{-7} \times 3.14 \times 10^{-4} \times 600^2) / (2 \times (3 \times 10^{-3})^2) = \mathbf{7.9\ \text{N}}$.

   </details>

3. <!-- q: exact id="00c7295d" answer="4.8" tolerance="0.01" -->
   A $12\ \text{V}$, $30\ \Omega$ solenoid coil (teaching values) is energised continuously. What power, in watts, does it dissipate as heat?

   <details><summary>Answer</summary>

   $I = 12/30 = 0.4\ \text{A}$, so $P = VI = 12 \times 0.4 = \mathbf{4.8\ \text{W}}$ (equivalently $V^2/R$). That heat is why duty rating matters.

   </details>

4. <!-- q: exact id="b1be1fe5" answer="800" tolerance="0.01" -->
   A resistive load is $200\ \text{V}$ at $4\ \text{A}$. Contacts are rated $250\ \text{V}$, $5\ \text{A}$. What is the load in volt-amperes?

   <details><summary>Answer</summary>

   $200 \times 4 = \mathbf{800\ \text{VA}}$ against a $1250\ \text{VA}$ rating — and $200 < 250$, $4 < 5$, so it passes both halves of the check.

   </details>

## Practice — independent task
<!-- bite: 7132847c-95ac-4f5b-9a60-639b37a605f4 -->

Paper sizing only — nothing is energised.

1. **Latch solenoid.** A latch needs $15\ \text{N}$ at a $3\ \text{mm}$ working gap. Using the teaching formula with a $20\ \text{mm}$ pole, find the $NI$ required, then choose a coil (turns × current) meeting it at $24\ \text{V}$ with coil resistance giving that current.
2. **Relay selection.** A $230\ \text{V}$ heater draws $6\ \text{A}$. State the minimum contact ratings (V and A separately) you would specify, and the coil current if the relay coil is $24\ \text{V}$, $600\ \Omega$.
3. **Duty warning.** Your latch solenoid from task 1 must hold for $10$ minutes. Using its coil power, state in one or two sentences what extra datasheet rating you must check before accepting it.

**Done when** $NI$ is solved from the formula with the gap in metres, contact ratings are two numbers (V and A, not VA alone), and the duty check names a datasheet line to verify.

## Before moving on
<!-- bite: d9eb63c5-fafc-467f-a7c8-0160e6bac4f3 -->

You are done when you can estimate pull at a working gap (and its $1/g^2$ fall), size a coil by $V/R$ with pull-in margin, and pass or fail a load against both halves of a contact rating.

Recap: $F \approx \mu_0 A (NI)^2 / 2g^2$ (teaching form); double gap → quarter force; coil $I = V/R$, $P = VI$, pull-in ≈ 75 % nominal; contacts need V *and* A inside rating.

**Next:** [[mechatronics/25-hydraulic-and-pneumatic-actuators|Hydraulic and Pneumatic Actuators]] swaps electromagnetic pull for fluid power: pressure times area for force, flow over area for speed, pressure times flow for power.

## Related
<!-- bite: 1876eb6e-d826-46c7-a08c-b46b53f18dcc -->

- Previous: [[mechatronics/23-labview-for-prototyping|23 — LabVIEW for Prototyping]] — the prototypes these switches serve.
- [[mechatronics/28-supervisory-and-sequential-control|Supervisory and Sequential Control]]: relays and solenoids as sequence outputs.
- [[mechatronics/27-designing-an-actuator-system|Designing an Actuator System]]: sizing actuators for a load, this lesson’s parts included.

## About this lesson
<!-- bite: 23515ad7-1249-4271-b84a-539e5b545c7f -->

**Level:** introductory, Ohm's law and circle area. It covers solenoid pull (teaching formula, gap-squared fall), relay coil sizing and pull-in, and contact rating checks, each with worked examples, a runnable check, and paper-only practice. It is in section F, after [[mechatronics/23-labview-for-prototyping|LabVIEW for Prototyping]].

**Source:** planned from the SSG 415 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide (electromagnetic actuators and switches). Teaching values and the flat-pole formula are stated as such; every pictured number is asserted in `scripts/diagrams/mechatronics_logic.py`.
