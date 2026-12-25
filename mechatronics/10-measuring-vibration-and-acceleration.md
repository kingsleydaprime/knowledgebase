---
id: ab90fbfd-8e91-428f-bc1c-54c8c925bf7d
---

# Measuring Vibration and Acceleration

**An accelerometer turns acceleration into charge or voltage in proportion — so many picocoulombs, or so many millivolts, per $g$ — and measuring vibration is reading that proportion without letting the mounting or the resonance lie to you.**

[[mechatronics/09-measuring-temperature|Lesson 9]] measured temperature on paper. This lesson measures shake, also on paper: no accelerometer is in your hand, no machine is running, and every number below is a datasheet-style calculation. What is real here is the arithmetic chain — acceleration to charge to voltage to $g$ again — and the one physical trap, resonance, that decides whether the numbers mean anything.

## Before you start
<!-- bite: ba15ca36-32ff-4ab4-b834-f92124d23f65 -->

You should know what a sensor converts ([[mechatronics/05-sensors-and-transducers|Sensors and Transducers]]), sensitivity's units and sign ([[mechatronics/06-sensor-performance-characteristics|Sensor Performance Characteristics]]) and passive sensors ([[mechatronics/07-choosing-and-classifying-sensors|Choosing and Classifying Sensors]], where the piezoelectric crystal already appeared). You need fractions and one square root.

After this lesson you will be able to:

1. calculate charge from acceleration using a picocoulombs-per-$g$ sensitivity, and voltage using a millivolts-per-$g$ sensitivity;
2. work backwards from an output voltage to the acceleration in $g$;
3. say whether a vibration frequency sits safely below a mounted resonance, and convert a sine peak to RMS.

**Honesty box:** paper calculations only. A real accelerometer would be stud-mounted, cabled, and watched on an analyser; here the mounting and resonance are judged from datasheet numbers, and the limits bite names what the paper cannot do.

## What measuring vibration is
<!-- bite: 8627e9df-474f-4eff-b28a-6967533f820a -->

Vibration is acceleration going back and forth, thousands of times a minute, too fast to watch and too small to feel reliably. An accelerometer feels it for you: inside, a small mass sits on a crystal (in the piezoelectric kind) or on springs (in the capacitive kind), and when the case shakes, the mass pushes on the crystal, which answers with charge in exact proportion to the push. Shake twice as hard, get twice the charge. That proportionality is the whole measurement — everything else in this lesson is reading it carefully.

## Two kinds of accelerometer
<!-- bite: ae639243-91e0-4b68-be1e-c93cdb19eddf -->

The phone in [[mechatronics/05-sensors-and-transducers|lesson 5]] used the capacitive kind to notice tilt, including gravity's steady $1\ g$. This lesson's worked examples use the piezoelectric kind, the workshop standard for vibration, because its datasheet speaks in picocoulombs per $g$ — and converting charge to voltage is a calculation worth practising.

## Think of it like this
<!-- bite: 947af998-64ec-495b-9dc9-e1bc74ba507b -->

Think of a traveller sitting in a moving car with a tray of cups on their lap. Every jolt tips the cups, and the harder the jolt, the more drink sloshes to one side. The traveller's lap is the accelerometer: the case (the car) shakes, the mass (the drink) sloshes against it, and the slosh amount reports the jolt. Strap the tray down loosely and the tray itself rattles — your reading then measures the tray, not the road.

**Where the analogy stops working.** Drink sloshes at its own favourite frequency, and so does every accelerometer: shake it there and the reading explodes in size without the machine shaking any harder. Resonance has no everyday-cup limit, and it is the trap this lesson spends the most words on.

## Terms used in vibration measuring
<!-- bite: 4333a35d-ca70-470c-a7ca-e2e25f582603 -->

1. **Acceleration unit, $g$**: this is $9.81\ \text{m/s}^2$, the acceleration of gravity. Vibration is usually quoted in $g$ (or $\text{m/s}^2$); $1\ g$ of vibration here means an acceleration of $9.81\ \text{m/s}^2$, on top of whatever gravity the mounting feels.
2. **Piezoelectric accelerometer**: this is an accelerometer whose crystal makes charge when the seismic mass squeezes it. It is passive — the shake supplies the energy — and it cannot hold a steady (DC) reading, because charge leaks away.
3. **Charge sensitivity**: this is the charge produced per unit acceleration, in picocoulombs per $g$ ($\text{pC}/g$). It is sensitivity in [[mechatronics/06-sensor-performance-characteristics|lesson 6]]'s sense, with charge as the output.

## More terms used in vibration measuring
<!-- bite: c021a49c-63a2-44e3-8055-fb80771fa668 -->

Three more terms the conditioning stage needs:

4. **Charge amplifier**: this is the conditioner that turns the crystal's tiny charge into a usable voltage, quoting an overall sensitivity in millivolts per $g$. Long cables behave themselves after this stage, which is why it exists.
5. **Mounted resonance**: this is also called the mounted natural frequency. This is the frequency where the mass-on-crystal (and its mounting) shakes most easily; near it, sensitivity multiplies spuriously, so measurements keep well below it.
6. **RMS**: this is root-mean-square, the standard way to quote a wiggling signal's size. For a sine wave, $\text{RMS} = \text{peak} / \sqrt{2}$.

## How a piezoelectric accelerometer works
<!-- bite: 92b6cf47-1f42-4d77-98bd-008b392b6818 -->

Bolt the case to the machine. Inside, a heavy seismic mass rests on a piezoelectric crystal. When the case accelerates, inertia holds the mass back for an instant, so the mass squeezes the crystal harder or softer than its resting squeeze. Squeezed crystal produces charge on its faces, in proportion to the squeeze, and the squeeze is in proportion to acceleration. Two proportions in a chain — acceleration to force on the crystal, force to charge — which is the chain [[mechatronics/05-sensors-and-transducers|lesson 5]] warned about, working for you.

Because the output is charge, the first calculation is always charge equals sensitivity times acceleration. The voltage you eventually read comes from the charge amplifier next in the chain, and its sensitivity already includes that conversion.

## Mounting is part of the measurement
<!-- bite: 8e19f91c-5e58-4a9a-b316-6f905cf2c2da -->

The sensor only knows the motion at its own feet. A loose or soft mount adds a wobble of its own between machine and crystal, and lowers the mounted resonance, shrinking the safe range. Studded tight to a flat, clean face is stiffest; adhesive on a clean face is next; a magnetic mount is quick and kind to paint, and softest of all.

![Three accelerometer mountings on a machine surface: a studded mount screwed tight, an adhesive mount, and a magnetic mount; the studded mount is stiffest and the magnetic softest, so the mount is part of the measurement](images/model-accel-mount.svg)

Read the sub-labels as a warning order: the easier the mount, the lower the frequencies you can trust. The resonance arithmetic in worked example 4 uses the *mounted* resonance for exactly this reason — the bare sensor's datasheet resonance assumes the studded mount.

## Worked example 1: charge from acceleration
<!-- bite: aafe4ec5-1e31-4e2d-ab21-55464ce8794f -->

**Formula.** Charge follows acceleration in proportion, with the charge sensitivity $S_q$:

$$Q = S_q \times a$$

**Knowns:** $S_q = 10\ \text{pC}/g$, $a = 2.5\ g$. **Want:** $Q = ?$

**Put in the values:** $Q = 10 \times 2.5 = \mathbf{25\ \text{pC}}$. Picocoulombs — trillionths of a coulomb. That tininess is normal, and it is why the next stage exists: nobody reads picocoulombs off a cable.

![Worked example 1: a piezoelectric accelerometer of charge sensitivity 10 picocoulombs per g at 2.5 g produces 25 picocoulombs](images/model-accel-we1.svg)

## Worked example 2: voltage after the charge amplifier
<!-- bite: bfa57cbc-cd95-4b2e-9ffd-ee6d35de24ff -->

**Formula.** With a conditioner in the chain, quote overall sensitivity in volts per $g$: $V = S \times a$, the same proportion, new units.

**Knowns:** overall sensitivity $S = 100\ \text{mV}/g$, vibration $a = 0.8\ g$. **Want:** $V = ?$

**Put in the values:** $V = 100 \times 0.8 = \mathbf{80\ \text{mV}}$. The amplifier has turned $0.8 \times S_q$ of charge into a voltage a meter can show, without changing the proportion — conditioning scales the answer, it must never bend it.

![Worked example 2: an accelerometer and charge amplifier together give 100 millivolts per g, so 0.8 g of vibration gives 80 millivolts](images/model-accel-we2.svg)

## Worked example 3: work backwards to $g$
<!-- bite: ba8219b2-ba86-4ef5-a97e-194b8e805fbf -->

**Formula.** Rearranged: $a = V / S$.

**Knowns:** output $V = 1.5\ \text{V} = 1500\ \text{mV}$, sensitivity $S = 500\ \text{mV}/g$. **Want:** $a = ?$

**Put in the values:** $a = 1500 / 500 = \mathbf{3\ g}$. Convert millivolts first — $1.5\ \text{V}$ into $1500\ \text{mV}$ — or the division answers in the wrong decade. Three $g$ of vibration on a bearing housing is a machine asking for attention, which is the whole point of measuring it.

![Worked example 3: a sensor chain rated 500 millivolts per g outputs 1.5 volts, so the acceleration is 1500 / 500 = 3 g](images/model-accel-we3.svg)

## Resonance: the trap that sizes lie about
<!-- bite: 12a1c438-f4cd-4d9a-a7e3-7add9ce62b6c -->

Every mass on a spring has a favourite frequency where it moves most easily — its resonance. For an accelerometer that is the seismic mass on its crystal, stiffened by the mount. Shake the sensor near that frequency and the mass travels far more than the case does, so the sensitivity multiplies: the machine is not shaking harder, the sensor is singing along. The standard teaching rule is to keep measurements below about one fifth of the mounted resonance, where sensitivity is still flat.

That rule is a proportion to check, like [[mechatronics/07-choosing-and-classifying-sensors|lesson 7]]'s ratios: signal frequency divided by mounted resonance, kept at or below about $0.2$.

## Worked example 4: is 1 kHz safely below a 20 kHz resonance?
<!-- bite: d0763c9b-468c-4d47-85c2-57943239f1a1 -->

**Formula.** Usable ceiling $\approx$ mounted resonance $/ 5$, then compare the signal frequency with it.

**Knowns:** mounted resonance $20\ \text{kHz}$, signal $1\ \text{kHz}$. **Want:** usable or not $= ?$

**Put in the values:** ceiling $= 20 / 5 = 4\ \text{kHz}$, and $1\ \text{kHz} < 4\ \text{kHz}$, so the signal sits in the flat region and the millivolt readings mean what they claim. Had the mount been magnetic and the resonance dropped to $4\ \text{kHz}$, the same $1\ \text{kHz}$ signal would sit at the ceiling — the mounting section's warning, with numbers on it.

## Seeing worked example 4
<!-- bite: d371f3f9-d9af-4362-87a1-eaf8f741df22 -->

![Worked example 4: a mounted resonance of 20 kilohertz gives a usable ceiling near 4 kilohertz by the one-fifth rule, and a 1 kilohertz signal sits in the flat region well below it](images/model-accel-we4.svg)

## Worked example 5: peak is not RMS
<!-- bite: 734be5f9-193c-4436-95a8-12cbd3ef35a4 -->

**Formula.** For a sine wave, $\text{RMS} = \text{peak} / \sqrt{2}$.

**Knowns:** a vibration peaks at $2\ g$. **Want:** its RMS value $= ?$

**Put in the values:** $\text{RMS} = 2 / 1.414 = \mathbf{1.41\ g}$. Vibration standards and most analyser readings quote RMS, while an oscilloscope shows the peak. Reporting the peak as RMS overstates the vibration by $41\ \%$ — the slip this example guards against, and a purely numerical one: the machine did nothing different.

![Worked example 5: a sine vibration peaking at 2 g has RMS value 2 / root 2 = 1.41 g, the dashed level; peak and RMS must not be swapped](images/model-accel-we5.svg)

## Runnable check
<!-- bite: c9fcb95f-83a5-47f6-aced-e604c0561fa4 -->

The three proportions and the RMS conversion, in one program. Save it as `accel_check.py` and run `python3 accel_check.py`:

```python
# accel_check.py — run: python3 accel_check.py
import math

def charge_pc(accel_g, sensitivity_pc_per_g=10):
    return sensitivity_pc_per_g * accel_g


def volts_out(accel_g, sensitivity_mv_per_g=100):
    return sensitivity_mv_per_g * accel_g / 1000


def rms_g(peak_g):
    return peak_g / math.sqrt(2)


print(charge_pc(2.5))                  # 25.0 pC at 2.5 g
print(round(volts_out(0.8), 3))        # 0.08 V at 0.8 g
print(round(rms_g(2.0), 2))            # 1.41 g RMS for a 2 g sine peak
for accel in (0.2, 0.5, 1.0, 2.0):
    print(accel, charge_pc(accel), round(volts_out(accel), 3))
```

You should see `25.0`, `0.08`, `1.41`, then rows pairing $0.2\ g$ with $2.0\ \text{pC}$ and $0.02\ \text{V}$, $0.5\ g$ with $5.0\ \text{pC}$ and $0.05\ \text{V}$, $1.0\ g$ with $10.0\ \text{pC}$ and $0.1\ \text{V}$, and $2.0\ g$ with $20.0\ \text{pC}$ and $0.2\ \text{V}$ — doubling in, doubling out, exactly as a proportion should.

## Common pitfalls and traps
<!-- bite: d1b1e6cd-6573-42d6-8bb3-f067c27505ca -->

1. **Reading near resonance as if it were machine motion.** Sensitivity multiplies there. Check signal frequency against one fifth of the *mounted* resonance before trusting any amplitude.
2. **Mixing charge and voltage sensitivities.** $10\ \text{pC}/g$ and $100\ \text{mV}/g$ describe different points in the chain. State which stage's number you are holding.
3. **Forgetting the unit conversion in the backwards step.** Worked example 3 converts $1.5\ \text{V}$ to $1500\ \text{mV}$ before dividing by a $\text{mV}/g$ sensitivity.
4. **Quoting peak where RMS is meant.** A $2\ g$ peak is $1.41\ g$ RMS. Name which one every reported number is.
5. **Expecting a piezoelectric accelerometer to hold DC.** Charge leaks away, so it cannot weigh gravity steadily; that job belongs to the capacitive kind in your phone.
6. **Blaming the machine for a loose mount's reading.** A soft mount lowers resonance and adds its own motion. Mount first, measure second.

## Limits: what paper vibration cannot feel
<!-- bite: 823cfa42-c1a9-490e-afa3-bf884dcb0c94 -->

- **No real signal was measured.** These are datasheet proportions on paper. A live setup adds cable noise, analyser settings and a machine whose faults change the waveform shape — RMS of a spiky, non-sine vibration is not peak$/\sqrt{2}$, and the paper formula assumes a sine.
- **Transverse sensitivity.** Real crystals answer a little to sideways shake too. The proportion here is for the sensitive axis only.
- **Temperature and cable effects.** Charge sensitivities drift with temperature, and a wagging cable can generate spurious charge. Both are laboratory realities the arithmetic cannot see.
- **The one-fifth rule is a teaching rule.** Manufacturers state usable ranges per model; $1/5$ of mounted resonance is the safe habit this lesson teaches, not a law of nature.

## Check your understanding
<!-- bite: a76b39f9-36da-4fe1-8269-6f94d2e77388 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ae5a60a4" -->
   A piezoelectric accelerometer's charge output is zero with the machine perfectly still and horizontal, then grows with shaking. Why can it not measure a steady tilt like a phone does?

   - [x] Charge leaks away, so it cannot hold a DC reading; tilt sensing needs the capacitive kind
   - [ ] It is too heavy for a phone
   - [ ] Gravity does not accelerate anything

   <details><summary>Answer</summary>

   The crystal's charge bleeds off through the electronics, so a steady squeeze soon reads as zero. Steady tilt (DC $1\ g$) needs a sensor that holds its answer at rest — the capacitive accelerometer.

   </details>

2. <!-- q: gap id="77e545fc" answers="charge;proportion|directly" -->
   In a piezoelectric accelerometer, shaking squeezes the crystal, the squeeze makes ___, and that charge is in ___ to the acceleration.

   <details><summary>Answer</summary>

   Charge, in proportion (directly) to acceleration. Two proportions in a chain — acceleration to squeeze, squeeze to charge — give the straight sensitivity arithmetic of this lesson.

   </details>

3. <!-- q: mcq id="6b05106d" -->
   A sensor is mounted resonance $30\ \text{kHz}$, magnetically mounted so the *mounted* resonance falls to $6\ \text{kHz}$. A $2\ \text{kHz}$ vibration is measured. Best judgement?

   - [ ] Fine: $2\ \text{kHz}$ is below $30\ \text{kHz}$
   - [x] Unsafe: the one-fifth ceiling is about $1.2\ \text{kHz}$, so $2\ \text{kHz}$ is inside the resonance rise
   - [ ] Unsafe, because magnetic mounts are always wrong

   <details><summary>Answer</summary>

   The mounted resonance is the one that counts: $6/5 = 1.2\ \text{kHz}$ ceiling, and the $2\ \text{kHz}$ signal is above it. The bare-sensor $30\ \text{kHz}$ figure assumed a stiff studded mount the magnetic base does not provide.

   </details>

4. <!-- q: open id="15af287c" -->
   A datasheet routine reports a bearing vibration as "2.0 $g$" from an oscilloscope peak. What do you ask before filing the report, and what is the RMS figure if the wave is a clean sine?

   <details><summary>Answer</summary>

   Ask whether the number is peak or RMS (and whether the frequency sits below one fifth of the mounted resonance). For a sine, RMS $= 2/\sqrt2 = 1.41\ g$ — quoting the peak as the vibration size overstates it by $41\ \%$.

   </details>

5. <!-- q: mcq id="32b0d097" -->
   Which mounting keeps the mounted resonance highest?

   - [x] Studded tight on a flat, clean face
   - [ ] Magnetic base on painted steel
   - [ ] Adhesive blob on a curved housing

   <details><summary>Answer</summary>

   The studded mount is stiffest, so the mass-on-crystal resonance stays highest and the flat, trustworthy range widest. Adhesive is next on a clean flat face; the magnetic base is quickest and softest.

   </details>

## Check your understanding: worked problems
<!-- bite: 8edd4aae-24e1-42cc-af77-b593244799ed -->

Fresh numbers, paper only.

1. <!-- q: exact id="98cb31bd" answer="7" tolerance="0.01" -->
   An accelerometer has charge sensitivity $5\ \text{pC}/g$. What charge, in picocoulombs, does a $1.4\ g$ vibration produce?

   <details><summary>Answer</summary>

   $Q = 5 \times 1.4 = \mathbf{7\ \text{pC}}$.

   </details>

2. <!-- q: exact id="d03561fa" answer="2" tolerance="0.01" -->
   A sensor chain rated $120\ \text{mV}/g$ outputs $240\ \text{mV}$. What acceleration, in $g$, is that?

   <details><summary>Answer</summary>

   $a = 240 / 120 = \mathbf{2\ g}$.

   </details>

3. <!-- q: exact id="81527878" answer="2.1213" sigfigs="3" -->
   A sine vibration peaks at $3\ g$. What is its RMS value, in $g$?

   <details><summary>Answer</summary>

   $\text{RMS} = 3 / \sqrt2 = \mathbf{2.12\ g}$.

   </details>

4. <!-- q: exact id="8728cfe2" answer="4" tolerance="0.01" -->
   A mounted resonance is $20\ \text{kHz}$. Using the one-fifth teaching rule, what usable ceiling, in kilohertz, do you keep signals below?

   <details><summary>Answer</summary>

   $20 / 5 = \mathbf{4\ \text{kHz}}$.

   </details>

## Practice — independent task
<!-- bite: 665da458-2473-41aa-9b67-bac17296d5e4 -->

All paper, as in the examples — no machine is running for this.

1. **Chain it end to end.** A crystal rates $8\ \text{pC}/g$ into a charge amplifier whose overall sensitivity is $250\ \text{mV}/g$. A housing vibrates at $0.6\ g$. Compute the charge at the crystal and the voltage at the amplifier output, stating which sensitivity you used at each stage.
2. **Judge two mounts.** One sensor, bare resonance $25\ \text{kHz}$ studded but only $5\ \text{kHz}$ on the magnetic base you actually used. A $1.5\ \text{kHz}$ fault frequency must be measured. Decide, with the one-fifth rule in numbers, whether the magnetic reading can be trusted, and what you would change.
3. **Peak or RMS audit.** Your scope shows a clean sine peaking at $4\ g$; the maintenance limit is written as $2.5\ g$ RMS. Convert, compare, and state pass or fail.

**Done when** each stage used its own sensitivity with units, the mount judgement is a ratio against a ceiling in kilohertz, and the audit states peak, RMS and verdict separately.

## Before moving on
<!-- bite: 11f6ca7a-e12b-4683-8620-6efd28f99158 -->

You are done when you can go acceleration to charge to voltage and back, judge a frequency against a mounted resonance with the one-fifth rule, and never confuse a sine's peak with its RMS.

Recap: $Q = S_q\,a$ in picocoulombs; $V = S\,a$ after conditioning; $a = V/S$ backwards, units converted first; stay below about resonance$/5$; $\text{RMS} = \text{peak}/\sqrt2$ for a sine.

**Next:** [[mechatronics/11-measuring-pressure-and-flow|Measuring Pressure and Flow]] keeps the same chain discipline — a diaphragm, a bridge, an orifice — and turns pressure drops into flow rates with a square root.

## Related
<!-- bite: f756a9d6-76e1-43df-ab90-4f14e2d59464 -->

- [[mechatronics/05-sensors-and-transducers|Sensors and Transducers]]: the chain of conversions this lesson computes link by link.
- [[mechatronics/06-sensor-performance-characteristics|Sensor Performance Characteristics]]: sensitivity with units and sign, applied to charge.
- [[mechatronics/12-designing-a-sensor-system|Designing a Sensor System]]: sampling and budgeting a vibration channel end to end.

## About this lesson
<!-- bite: 4a7192af-04cf-4b98-a906-5fefbe627960 -->

**Level:** introductory, fractions and one square root. It covers piezoelectric accelerometers and charge amplifiers, mounting and mounted resonance, and vibration RMS, each with worked examples, a runnable check, and paper-only practice — no real sensor or machine is used or claimed. It is in section B (sensors and measurement), after [[mechatronics/09-measuring-temperature|Measuring Temperature]].

**Source:** planned from the SSG 415 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide (accelerometers and vibration sensors). Teaching values (charge and voltage sensitivities, resonances, the one-fifth rule) are stated as teaching values; every pictured number is asserted in `scripts/diagrams/mechatronics_models.py`.
