---
id: de2efef2-09b5-4a7b-bcb0-a5ebfad22c20
---

# Sensors and Transducers

**A transducer is a device that converts a signal from one physical form into a corresponding signal in a different physical form, and a sensor is the transducer that sits at the front of a measurement system and detects the quantity being measured.**

Your phone is full of them: the microphone turns sound pressure into voltage, the camera turns light into charge, and the tiny accelerometer turns tilt into a number that rotates your screen.

## Before you start
<!-- bite: 420f3373-ef80-4979-96f0-6f3dbf944b0b -->

You should know the five elements of mechatronics ([[mechatronics/02-the-five-elements-of-mechatronics|The Five Elements of Mechatronics]]); sensors are half of element 2. You need only F = Kx from school physics.

After this lesson you will be able to:

1. describe a sensor and a transducer as used in mechatronic systems;
2. draw the mechatronic measurement loop and the instrumentation chain;
3. name the main families of sensors and what each measures.

## What a sensor is
<!-- bite: c36829f1-b8c6-40f4-9f36-ab7ead3c776b -->

Remember the sense → decide → act loop from the car examples? The sensor is the **sense** part. Without it, the controller is blind: it can decide and act, but it has no idea what the world is actually doing.

In one line: a transducer **converts a signal from one physical form to a corresponding signal in a different physical form**. "Corresponding" is the key word. The output must follow the input faithfully, so that reading the output tells you the input.

The running example for this lesson is a **drone holding its height and speed** — the exam asks about choosing its position and speed sensors, so we will keep coming back to it.

## Think of it like this
<!-- bite: 2175e392-a0d4-4e40-b508-7517fac1f1fd -->

Think of a thermometer with red liquid in it. You cannot see "temperature" — it is not a thing you can look at. But the liquid swells when it is hot, and you *can* see how high the liquid goes. The thermometer has changed something you cannot see (heat) into something you can (a length). Every sensor does that trick: it turns the thing you care about into something a person or a computer can read.

**Where the analogy stops working.** A thermometer's output is read by an eye; a mechatronic sensor's output is usually a voltage read by a computer, so it also needs power, conditioning and conversion before it means anything — which is the rest of the measurement system.

## A spring is a transducer
<!-- bite: c26b7725-b5cb-49a5-b938-5288e6a9b2af -->

Here is the simplest transducer of all: a **spring**. Hang a force F on a spring of stiffness K and it stretches by y, where

$$F = K\,y$$

So the spring converts **force** (hard to see) into **displacement** (easy to measure). If K = 400 N/m and the spring stretches 0.05 m, the force is 400 × 0.05 = 20 N.

This is exactly how a kitchen scale or a load cell works: the force bends something springy, and a second transducer reads the bend. Many sensors are a **chain** of transducers like that — force to bend, bend to resistance, resistance to voltage.

## Seeing the spring as a transducer
<!-- bite: bfea2d13-02ef-4d22-9b56-47a0f5fe60f1 -->

The force you can't see goes in at the bottom; the stretch you can measure comes out. The numbers are the worked example's: 400 N/m and 0.05 m give 20 N.

![A spring as a transducer: a spring of stiffness K = 400 N/m hangs from a support; a force F pulls its end down and it stretches by y = 0.05 m. Force in, displacement out: F = K y = 400 times 0.05 = 20 N](images/sweep-spring-transducer.svg)

## Worked example 1: force from a stretch, the plain case
<!-- bite: b7fe21a6-3cf9-43d9-8a63-053aaed76a95 -->

**Formula.** The force in a spring grows in proportion to its stretch:

$$F = K\,y$$

**Knowns:** $K = 250\ \text{N/m}$, $y = 0.12\ \text{m}$. **Want:** $F = ?$

**Put in the values:** $F = 250 \times 0.12 = \mathbf{30\ \text{N}}$. So a stretch you can measure with a ruler tells you a force of 30 N — that is the whole transducer trick, in one line.

![Worked example 1: a spring of stiffness 250 N per metre stretched by 0.12 m, so the force F = K y = 250 times 0.12 = 30 N](images/model-spring-we1.svg)

## Worked example 2: stretch from a force (rearranged)
<!-- bite: bb432e28-515c-471b-a189-5a7a39fa5467 -->

**Formula.** Start from $F = K\,y$ and rearrange for $y$: divide both sides by $K$:

$$y = \frac{F}{K}$$

**Knowns:** $F = 45\ \text{N}$, $K = 300\ \text{N/m}$. **Want:** $y = ?$

**Put in the values:** $y = 45 / 300 = \mathbf{0.15\ \text{m}}$. Rearranging is not a new rule — it is the same rule, asked the other way round, which is what you do when the force is known and the stretch is what the sensor will show.

![Worked example 2: a force of 45 N on a spring of stiffness 300 N per metre stretches it by y = F / K = 45 / 300 = 0.15 m](images/model-spring-we2.svg)

## Worked example 3: stiffness from one calibration point, mm converted first
<!-- bite: 100dd268-4238-4632-900b-1ad7171e129f -->

**Formula.** Rearranged again, for stiffness: $K = F / y$. This time the stretch is given in millimetres, and the formula needs metres.

**Knowns:** $F = 60\ \text{N}$, stretch $= 200\ \text{mm} = 0.20\ \text{m}$. **Want:** $K = ?$

$$K = \frac{F}{y} = \frac{60}{0.20} = \mathbf{300\ \text{N/m}}$$

The slip this guards against: dividing by 200 instead of 0.20 gives $0.3\ \text{N/m}$, a thousand times too soft. Convert first, then calculate — every time the units are not metres and newtons already.

![Worked example 3: 60 N stretches the spring by 200 mm, which is 0.20 m, so stiffness K = F / y = 60 / 0.20 = 300 N per metre; the line through the origin has slope K](images/model-spring-we3.svg)

## Worked example 4: a hanging weight stretches the spring (a two-step chain)
<!-- bite: ad1d983d-5977-4c67-beff-b5deafec602a -->

**Formula.** A hanging mass pulls with its weight, and the spring answers with a stretch. Two formulas in a chain: $F = mg$, then $y = F / K$.

**Knowns:** $m = 5\ \text{kg}$, $g = 9.81\ \text{m/s}^2$, $K = 327\ \text{N/m}$. **Want:** $y = ?$

**Put in the values:** $F = 5 \times 9.81 = 49.05\ \text{N}$, then $y = 49.05 / 327 = \mathbf{0.15\ \text{m}}$. This is a kitchen scale in miniature: weight in, stretch out, and the second transducer (the ruler, or whatever reads the stretch) turns stretch into a reading.

![Worked example 4: a 5 kg mass weighs 49.05 N and stretches a spring of stiffness 327 N per metre by 49.05 / 327 = 0.15 m](images/model-spring-we4.svg)

## Sensor or transducer?
<!-- bite: 84e82bf5-8a84-4413-8644-8e4466d8ad05 -->

The two words are used almost interchangeably, even in exams, but there is a small difference worth knowing.

A **transducer** is any device that changes one form of energy or signal into another — the definition above. A **sensor** is the transducer whose job is to *detect* the measurand at the front of the system. So every sensor is a transducer, but a loudspeaker (electrical to sound) is a transducer that is not a sensor; it is an actuator.

A one-sentence version for an exam: *A sensor is a device that detects a physical quantity (the measurand) and converts it into a corresponding signal, usually electrical, that the mechatronic system can process.*

## The mechatronic measurement loop
<!-- bite: 680409cb-b1e1-483d-8571-d4fd405cffe5 -->

A sensor never works alone. In a mechatronic system it sits in a loop, like this:

![A mechatronic measurement system: the source feeds a sensor, then signal conditioning, then a display, while a feedback sensor and controller act back on the source to correct it](images/mecha-measurement-loop.svg)

The **source** is the thing being measured. The **sensor/detector** picks it up, **signal conditioning** cleans and amplifies it, and the **display** shows it. The **feedback sensor**, powered by an auxiliary energy source, passes the measurement to the **controller**, which acts back on the source. For the drone: the source is its height, the controller is the flight computer, and the action is changing the motor speeds.

## The instrumentation chain
<!-- bite: 4313be3a-41a3-470b-8dc8-d1aabbcc976e -->

The same idea can also be drawn as a straight chain of **instrumentation elements**, which is useful when you want to say what happens to the signal step by step:

![The instrumentation chain: a measurand is picked up by a sensor or transducer, passed through signal processing and an input/output structure, and used by the application](images/mecha-instrumentation-chain.svg)

The **measurand** is the quantity measured: displacement, force, weight, temperature, pressure, sound, or even a digital count. The sensor turns it into a signal, **signal processing** filters and scales it, the **input/output structure** (converters and interfaces) carries it into the computer, and the **application** uses it.

## Families of sensors
<!-- bite: d239130b-3a7b-4747-bfe7-94ef1ff3bbe4 -->

The sensors a mechatronic engineer meets are grouped by what they measure. Here is the list, with one example each:

1. **Motion and position sensors**: measure where something is. The **LVDT** measures straight-line position; a potentiometer measures angle.
2. **Digital motion sensors**: give position as counts. An **encoder** on a motor shaft gives so many pulses per turn.
3. **Force, torque and tactile sensors**: measure push, twist and touch. A **strain gauge** changes resistance as it stretches.
4. **Vibration and acceleration sensors**: an **accelerometer** measures acceleration, so vibration too.
5. **Flow sensors**: measure how much fluid passes per second.
6. **Temperature sensors**: thermocouples, resistance thermometers and thermistors.

For the drone: a barometer or rangefinder for height, GPS for position, an accelerometer and gyroscope for motion, and encoders or back-EMF on the motors for speed.

## Terms used with sensors
<!-- bite: 418a08ff-07c3-4aba-8bc8-98608822030a -->

1. **Measurand**: this is the physical quantity a sensor is trying to measure — the temperature, the force, the position.
2. **Transducer**: this is any device that converts a signal from one physical form into a corresponding signal in another form.
3. **Sensor**: this is the transducer at the front of a measurement system that detects the measurand.
4. **Signal conditioning**: this is amplifying, filtering and shifting a raw sensor signal so it is clean and the right size for the next stage.
5. **LVDT (linear variable differential transformer)**: this is a position sensor in which a movable core inside three coils changes the voltage induced in two of them, in proportion to how far the core has moved.
6. **Encoder**: this is a sensor that turns rotation or movement into digital pulses, so the controller can count position directly.

## Common pitfalls and traps
<!-- bite: 67968b18-9a87-48d3-833d-a7a135670406 -->

- **Saying a sensor "measures" without saying what it converts to.** The exam's "describe a sensor" wants the conversion: physical quantity in, corresponding (usually electrical) signal out.
- **Treating the sensor as the whole measurement.** A raw sensor signal is tiny and noisy. Without conditioning and conversion the computer cannot use it.
- **Forgetting that many sensors are chains.** A load cell is force → strain → resistance → voltage. An error in any link shows up in the reading.
- **Mixing millimetres into a metres formula.** $F = K\,y$ with $K$ in N/m needs $y$ in metres. Worked example 3 shows the thousand-fold error that skipping the conversion makes.
- **Rearranging the wrong way.** Stretch from force is $y = F/K$; stiffness from a test is $K = F/y$. Say what you want first, in words, then pick the rearrangement — multiplying when you should divide is the common slip.
- **Using a mass where its weight belongs.** A hanging $5\ \text{kg}$ mass pulls with $49.05\ \text{N}$, not $5\ \text{N}$. Worked example 4 is the chain: weight first, stretch second.

## Limits: a spring only tells the truth in its straight stretch
<!-- bite: 7e1c0598-1bf6-42ef-9700-8a3f46d7c898 -->

- **Straight line, limited range.** $F = K\,y$ holds while the spring stays elastic. Stretch it past that and it bends permanently — the calibration you measured no longer exists.
- **The spring itself has weight and warm-up.** A real spring's own mass adds to the load, and stiffness drifts slightly with temperature. Neither shows up in the one-line formula.
- **One direction only.** This transducer answers force along its axis; a sideways pull bends it without the clean proportion. Mounting is part of the measurement, as the accelerometer lesson will press again.

## Check your understanding
<!-- bite: 3881d0a0-e23a-42f9-960b-4da3955cb4ed -->

Try each one before you open the answer.

1. <!-- q: open id="bc4c02b8" -->
   Describe a sensor as used in a mechatronic system, in two or three sentences.

   <details><summary>Answer</summary>

   A sensor is a device that detects a physical quantity (the measurand), such as position, force or temperature, and converts it into a corresponding signal — usually electrical — that the system can process. It is the "sense" part of the sense–decide–act loop: it feeds the controller the information it needs to decide what to do.

   </details>

2. <!-- q: exact id="71de3f14" answer="15" tolerance="0.01" -->
   A spring of stiffness K = 300 N/m is used as a force transducer. Under load it stretches 0.05 m. What force, in newtons, is being applied?

   <details><summary>Answer</summary>

   F = K y = 300 × 0.05 = 15 N.

   </details>

3. <!-- q: mcq id="01d1f7d4" -->
   Which device is a transducer but **not** a sensor?

   - [ ] A thermocouple
   - [ ] A strain gauge
   - [x] A loudspeaker
   - [ ] An encoder

   <details><summary>Answer</summary>

   The loudspeaker converts an electrical signal into sound, so it is a transducer, but it acts on the world rather than detecting anything — it is an actuator. The other three detect a measurand.

   </details>

4. <!-- q: gap id="0b9e8cd6" answers="signal conditioning|conditioning;controller" -->
   In the mechatronic measurement loop, the raw output of the sensor is cleaned and amplified by ___ before display, and the feedback sensor passes the measurement to the ___, which acts back on the source.

   <details><summary>Answer</summary>

   Signal conditioning, then the controller. The controller closes the loop by acting on the source.

   </details>

5. <!-- q: mcq id="4e515151" -->
   An autonomous drone must hold its height. Which of these sensors could measure that height? (choose all that apply)

   - [x] A barometric pressure sensor
   - [x] A downward-facing ultrasonic or laser rangefinder
   - [ ] A strain gauge on the frame
   - [ ] A thermocouple on the battery

   <details><summary>Answer</summary>

   A barometer (air pressure falls with height) and a rangefinder (distance to the ground) both measure height. A strain gauge measures strain and a thermocouple measures temperature.

   </details>

## Check your understanding: worked problems
<!-- bite: 9fae7f50-d660-424d-ab7c-52908a3493b9 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="8155510c" answer="14.4" tolerance="0.01" -->
   A spring transducer has $K = 180\ \text{N/m}$ and stretches $0.08\ \text{m}$ under load. What force, in newtons, is applied? Use $F = K\,y$.

   <details><summary>Answer</summary>

   $F = 180 \times 0.08 = \mathbf{14.4\ \text{N}}$.

   </details>

2. <!-- q: exact id="c1a7816d" answer="0.15" tolerance="0.01" -->
   A force of $36\ \text{N}$ acts on a spring of stiffness $K = 240\ \text{N/m}$. By how much, in metres, does it stretch? Rearrange $F = K\,y$ first.

   <details><summary>Answer</summary>

   $y = F/K = 36 / 240 = \mathbf{0.15\ \text{m}}$.

   </details>

3. <!-- q: exact id="a40c1a38" answer="300" tolerance="0.01" -->
   In a calibration test, $90\ \text{N}$ stretches a spring by $0.30\ \text{m}$. What is its stiffness $K$, in N/m?

   <details><summary>Answer</summary>

   $K = F/y = 90 / 0.30 = \mathbf{300\ \text{N/m}}$.

   </details>

4. <!-- q: exact id="76e3939b" answer="0.1" tolerance="0.01" -->
   A $2\ \text{kg}$ mass hangs from a spring of stiffness $K = 196.2\ \text{N/m}$. Taking $g = 9.81\ \text{m/s}^2$, by how much, in metres, does the spring stretch?

   <details><summary>Answer</summary>

   Weight $F = mg = 2 \times 9.81 = 19.62\ \text{N}$, then $y = F/K = 19.62 / 196.2 = \mathbf{0.1\ \text{m}}$.

   </details>

## Before moving on
<!-- bite: 5d69da38-0e70-41ce-a5a5-e375e66ee3ef -->

You are done when you can describe a sensor in exam language, draw the measurement loop and the instrumentation chain, and give an example sensor for each family.

Recap: a transducer converts a signal from one physical form to a corresponding signal in another; a sensor is the transducer that detects the measurand; it sits in a loop of sensor, signal conditioning, display, feedback and controller.

**Next:** [[mechatronics/06-sensor-performance-characteristics|Sensor Performance Characteristics]] answers the question you will ask the moment you have two sensors to choose from: which one is *better*, and by which numbers?

## Related
<!-- bite: 9a9d37df-43b5-4995-a978-3df2176b59f8 -->

- [[robotics/02-sensors-and-perception|Sensors and Perception]]: robot sensors such as lidar and cameras.
- [[mechatronics/07-choosing-and-classifying-sensors|Choosing and Classifying Sensors]]: how to classify and select them.

## About this lesson
<!-- bite: a60e77ee-a3da-439f-9ca0-1691098aaa73 -->

**Level:** introductory; only F = Ky. It covers the definitions of sensor and transducer, the mechatronic measurement loop, the instrumentation chain and the families of sensors, with a drone as the running example. It is the first of section B (sensors and measurement).

**Source:** University of Lagos SSG 415 "Sensors and Transducers" handwritten notes (definitions, measurement-system block diagram, instrumentation elements, topics covered) and the SSG 415 exam question banks (Question 1e "describe sensor as used in mechatronic systems"; 2025/26 Question 1d on drone position and speed sensors).
