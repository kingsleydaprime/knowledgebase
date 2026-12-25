---
id: 89c7433c-1bd2-4fd9-8351-452879bc1774
---

# Choosing and Classifying Sensors

**Sensors are classified by four criteria — the character of their signal, their power supply, their mode of operation and the subject they measure — and chosen against six selection criteria, using the datasheet to check each one.**

When you buy a phone charger you check the plug, the voltage and the price before you pay. Choosing a sensor is the same habit, done carefully, with the datasheet as the label on the box.

## Before you start
<!-- bite: 8c823d1b-3113-4ccb-a5cc-d950a949a62d -->

You should know the performance characteristics ([[mechatronics/06-sensor-performance-characteristics|Sensor Performance Characteristics]]), because selection is mostly checking them. No maths.

After this lesson you will be able to:

1. outline the four criteria used to classify sensors, with an example each;
2. list the six criteria for selecting a sensor;
3. explain the role of the sensor datasheet, for example when choosing sensors for a drone.

## What classifying and choosing mean
<!-- bite: ba373939-193c-451e-8c43-7d22aa167f29 -->

There are thousands of sensors. **Classifying** them puts them into groups so you can talk about them sensibly — "it's an active, analogue, deflection-type thermal sensor" tells an engineer a lot in one breath. **Choosing** one is matching a sensor to a job. The two go together: the class tells you how a sensor will fit into your system, and the selection criteria tell you whether it is good enough.

We keep the **drone** from [[mechatronics/05-sensors-and-transducers|lesson 5]] as the running example, and add the exam's other case, a **wearable health monitor** (a smartwatch reading heart rate and temperature).

## Seeing the four classifications
<!-- bite: 10553bdb-73d1-421c-a96a-5ec2b9cd4d27 -->

Each row is one question you can ask about any sensor, with the lesson's examples. A full description answers all four: "a passive, analogue, deflection-type thermal sensor".

![Four ways to classify a sensor, each with the lesson's examples. Signal character: analogue, like a thermistor, or digital, like an encoder. Power supply: active, like a strain gauge that needs a supply, or passive, like a thermocouple that makes its own voltage. Mode of operation: deflection, like a spring pressure gauge, or null, like a beam balance. Subject measured: for example optical, like a heart-rate sensor, or thermal, like a skin-temperature sensor](images/sweep-sensor-classes.svg)

## Think of it like this
<!-- bite: 8cb31ed0-f163-4c05-b596-011d85fcf6de -->

Think of sorting a big box of toys. You can sort them by colour, by size, by whether they need batteries, or by what they are for. A single toy fits into one group in *each* sorting — a red, small, battery-powered car. Sensors are sorted the same way, four different ways at once. Then, when you need one toy for a particular game, you read the label on its box to check it will do the job.

**Where the analogy stops working.** A toy's label is a few words; a sensor's datasheet is pages of tested numbers, and those numbers only hold under the conditions the datasheet states.

## 1. By signal character: analogue or digital
<!-- bite: f5cd8c1f-469a-4dff-9a33-5d82141e3078 -->

The first classification is about **what kind of output** the sensor gives.

An **analogue** sensor gives a continuous, uninterrupted output — a voltage that can take any value in its range, like a thermistor's. A **digital** sensor gives discrete steps or events — counts or a binary number, like an encoder's pulses.

Digital sensors have an advantage: high accuracy and precision, and **no analogue-to-digital converter is needed** to connect them to a computer, because the signal is already digital.

*Wearable:* the heart-rate sensor's light signal is analogue; a step counter's output is digital.

## 2. By power supply: active or passive
<!-- bite: af5a888c-2d06-4c60-83bc-3e46bee4c401 -->

The second classification is about **where the energy for the output comes from**. This course defines it this way:

An **active** sensor needs an external power supply — an auxiliary energy source — to work. A **strain gauge** and a **resistance thermometer** are active: their resistance changes, but you must drive a current through them to get a voltage out.

A **passive** sensor produces its output directly from the stimulus, with no external supply. A **piezoelectric** crystal makes a voltage when squeezed; a **thermocouple** (thermoelectric) makes a voltage from a temperature difference; radioactive detectors also count here.

Be careful: some textbooks use the two words the other way round. In this course, use the definitions above, and say which convention you are using if in doubt.

## 3. By mode of operation: deflection or null
<!-- bite: 007e77a5-e41f-4ff8-87ab-1aaf4825da89 -->

The third classification is about **how the reading is taken**.

A **deflection-type** sensor gives an output that is directly proportional to the measured quantity, and you read that deflection. A pressure gauge where a piston pushes against a spring and moves a dial needle is deflection-type.

A **null-type** sensor works by a **balance act**: you adjust a known opposing effect until it exactly cancels the measured one, and the reading is how much you had to apply. A beam balance and a Wheatstone bridge are null-type. Null methods are usually more accurate, because at balance the sensor carries no load, but they are slower.

## 4. By subject of measurement
<!-- bite: ad26acec-8719-4fab-952a-cb30817d6eee -->

The fourth classification is simply **what the sensor measures**: acoustic, biological, chemical, electric, mechanical, optical, radiation, thermal, and so on.

*Wearable:* the heart-rate sensor is optical (it shines light into the skin), the skin-temperature sensor is thermal, and a sweat sensor would be chemical.

So one sensor sits in all four groups at once. A smartwatch heart-rate sensor is analogue, active (its LED needs power), deflection-type and optical.

## How each classification affects performance
<!-- bite: ef30802e-e2cf-4f1f-b72c-0d45531fe416 -->

The 2025/26 exam asks how each criterion **influences performance**. One line each:

1. **Signal character**: digital output avoids conversion error and noise on the wire, so it is easier to keep accurate; analogue needs conditioning and an ADC, which add error.
2. **Power supply**: an active sensor drains the battery — important in a wearable — while a passive sensor needs no supply but often gives a tiny signal that needs amplifying.
3. **Mode of operation**: null-type is more accurate but slower; deflection-type is quick enough to follow a fast-changing heartbeat.
4. **Subject of measurement**: decides what physics the sensor relies on, and so what disturbs it — an optical sensor is fooled by sunlight and movement.

## The six selection criteria
<!-- bite: 4179ae67-d86c-42db-beaa-42814b3824ed -->

Classifying tells you what kind of sensor something is. Choosing one for a job comes down to six criteria:

1. **The variable to be measured and the application** — what exactly, and where.
2. **The nature of precision and sensitivity required** — how good the reading must be.
3. **The dynamic range** — the smallest to the largest value it must handle.
4. **The level and type of primary transducers required** — what the front-end element must be.
5. **The complexity of the control system** — how the signal must fit the controller.
6. **Cost, size, and ease of maintenance** — what you can afford, fit and look after.

## The role of the datasheet
<!-- bite: 930f2507-650b-4067-b720-bf868d23d3b6 -->

A **datasheet** is the document from the manufacturer that states a sensor's tested characteristics: range, sensitivity, resolution, accuracy, linearity, repeatability, response time, supply voltage, output type, operating temperature, size and interface.

Its role in a mechatronic system is to let you **check, before you buy or build, that the sensor meets the system's requirements**. You write down what the system needs (from the functional specification in the design process), then read each number off the datasheet and compare. It also tells you how to connect, power and calibrate the sensor correctly.

## Worked example 1: the range coverage check
<!-- bite: 2badd5bc-9c15-433b-87ac-e9956b335260 -->

Most datasheet checks are one division: the sensor's number divided by the number the job needs. Above $1.0$ passes; below $1.0$ fails, however good the other numbers look.

**Formula.** $\text{coverage} = \dfrac{\text{sensor reach}}{\text{required reach}}$

**Knowns:** the job needs heights up to $50\ \text{m}$; the candidate sensor reaches $60\ \text{m}$. **Want:** coverage $= ?$

**Put in the values:** $60 / 50 = \mathbf{1.2}$ — passes, with $10\ \text{m}$ to spare. The slip this guards against is admiring the accuracy figure on a sensor whose range never reaches the job: coverage below $1.0$ ends the conversation before accuracy is even discussed, as the quiz below shows.

## Seeing worked example 1
<!-- bite: 50b10415-04f1-4ca1-bdb7-cbb67bbd6aff -->

![Worked example 1: the job needs heights up to 50 m and the sensor reaches 60 m, so coverage is 60 / 50 = 1.2 and the range passes](images/model-choice-we1.svg)

## Worked example 2: the accuracy margin check
<!-- bite: 3b0a353e-0adb-45df-9b81-1792a0404292 -->

**Formula.** $\text{margin} = \dfrac{\text{required tolerance}}{\text{datasheet accuracy}}$

**Knowns:** landing must be within $\pm 10\ \text{cm}$; the datasheet accuracy is $\pm 3\ \text{cm}$. **Want:** margin $= ?$

**Put in the values:** $10 / 3 = \mathbf{3.33}$ — passes with room to spare. Note the direction: a *smaller* datasheet error gives a *bigger* margin. The common slip is comparing the two numbers and picking the bigger one as "better" without dividing — $10$ is the requirement, not the sensor's achievement.

![Worked example 2: landing needs plus or minus 10 cm and the datasheet promises plus or minus 3 cm, so the margin is 10 / 3 = 3.33 and it passes](images/model-choice-we2.svg)

## Worked example 3: the update-rate check, a fail case
<!-- bite: f7372703-a409-4b4b-a4a6-41f93d4d19a4 -->

**Formula.** $\text{rate ratio} = \dfrac{\text{sensor rate}}{\text{controller rate}}$

**Knowns:** the flight controller runs its loop $400$ times a second; the candidate sensor delivers $200$ readings a second. **Want:** rate ratio $= ?$

**Put in the values:** $200 / 400 = \mathbf{0.5}$ — fails. The sensor is not "half as good"; it is too slow for the loop, so every second cycle the controller acts on a stale reading. A ratio below $1.0$ on *any* must-have check rules the sensor out for that job, however excellent its other numbers are.

![Worked example 3: the controller wants 400 readings per second and the sensor gives 200, a ratio of 0.5, so it cannot feed every control cycle](images/model-choice-we3.svg)

## Worked example: a drone's position and speed sensors
<!-- bite: 22476363-683a-4eac-8a70-bad4569baade -->

The exam asks how you would use datasheets to choose a drone's position and speed sensors. Go requirement by requirement:

1. **Range.** The drone flies up to 100 m, so a rangefinder with a 0.2–8 m range is only good for landing; height above that needs a barometer or GPS.
2. **Accuracy and resolution.** To land within 10 cm, the rangefinder's datasheet accuracy must be well under 10 cm.
3. **Response time / update rate.** The flight controller updates 400 times a second, so the motion sensor must deliver at least that fast.
4. **Environment.** Check the operating temperature and vibration ratings — a drone shakes.
5. **Power, size, weight and interface.** Every gram costs flight time; the output must match the flight controller's bus.

If any number fails, that sensor is out. The datasheet is how you *know* the system will meet its requirements, rather than hoping.

## Terms used in choosing sensors
<!-- bite: f2d2e0a3-4a35-40ca-851c-249d224e8c28 -->

1. **Analogue sensor**: this is a sensor whose output is continuous, able to take any value in its range.
2. **Digital sensor**: this is a sensor whose output is in discrete steps or counts, ready for a computer without conversion.
3. **Active sensor (as defined above)**: this is a sensor that needs an external, auxiliary power supply to produce its output.
4. **Passive sensor (as defined above)**: this is a sensor that produces its output directly from the stimulus, with no external supply.
5. **Null-type sensor**: this is a sensor that measures by balancing the quantity against a known opposing effect until the result is zero.
6. **Datasheet**: this is the manufacturer's document listing a sensor's tested characteristics and how to connect and use it.

## Common pitfalls and traps
<!-- bite: d501fe52-755f-4057-a94a-07b8c042f0b1 -->

- **Mixing up classification and selection.** The four classification criteria (signal, power, mode, subject) say what a sensor *is*; the six selection criteria say whether it *suits the job*. Exams ask for them separately.
- **Using the opposite active/passive convention.** Follow the definitions above: active needs external power (strain gauge), passive generates its own output (thermocouple, piezoelectric).
- **Reading a datasheet number without its conditions.** "±0.5 °C" may only hold from 0 to 50 °C.
- **Choosing on one number.** A sensor with superb accuracy that is too slow, too heavy or too power-hungry still fails.
- **Never dividing.** "Range 60 m, needs 40 m" is not yet a check. Coverage $60/40 = 1.5$ is. Every must-have gets its ratio, and any ratio below $1.0$ fails that requirement outright.
- **Treating "meets it exactly" as safe.** Coverage or margin of exactly $1.0$ leaves no room for temperature, ageing or a slightly bigger job next term. Prefer a margin comfortably above $1.0$ on the numbers that matter.

## Limits: a datasheet is a promise under stated conditions
<!-- bite: 1795759f-31c7-41b4-899a-ca9191c23c93 -->

- **Conditions attached.** Accuracy, range and rate figures hold at the stated temperature, supply and mounting. Outside those conditions the same sensor is a different sensor. Read the conditions line before the headline number.
- **Typical is not guaranteed.** "Typical" figures describe the average unit; the minimum and maximum columns describe every unit you might receive. Design to the guaranteed column.
- **The check is only as good as the requirement.** Ratios against a vague requirement ("reasonably accurate") prove nothing. Write each requirement as a number first — that is what the functional specification is for.

## Check your understanding
<!-- bite: ae15854f-8d68-4870-91c4-672da0c992f0 -->

Try each one before you open the answer.

1. <!-- q: mcq id="51843892" -->
   Which four criteria are used to classify sensors? (choose all that apply)

   - [x] Character of the signal (analogue or digital)
   - [x] Power supply (active or passive)
   - [x] Mode of operation (deflection or null)
   - [x] Subject of measurement (thermal, optical, …)
   - [ ] Price

   <details><summary>Answer</summary>

   Signal character, power supply, mode of operation and subject of measurement. Price is a selection criterion, not a classification.

   </details>

2. <!-- q: mcq id="8182ef3b" -->
   Using the course's definitions, which of these is a **passive** sensor?

   - [ ] A strain gauge
   - [ ] A resistance thermometer
   - [x] A thermocouple
   - [ ] A potentiometer

   <details><summary>Answer</summary>

   The thermocouple produces a voltage directly from a temperature difference, with no external supply. The strain gauge, resistance thermometer and potentiometer all need a supply to give an output, so they are active.

   </details>

3. <!-- q: gap id="d9fdb231" answers="null;deflection" -->
   A Wheatstone bridge adjusted until its meter reads zero is a ___-type measurement, while a spring-loaded pressure gauge whose needle moves in proportion to the pressure is a ___-type measurement.

   <details><summary>Answer</summary>

   Null-type (balance), then deflection-type.

   </details>

4. <!-- q: open id="f3cb119e" -->
   Describe the role of the sensor datasheet in a mechatronic system.

   <details><summary>Answer</summary>

   The datasheet is the manufacturer's statement of the sensor's tested characteristics — range, sensitivity, resolution, accuracy, linearity, response time, supply, output type, operating conditions, size. Its role is to let the designer check, before selecting the sensor, that each of those meets the system's requirements, and to show how to connect, power and calibrate it correctly. It turns sensor selection from guessing into checking.

   </details>

5. <!-- q: open id="a83145fb" -->
   A wearable health monitor must measure heart rate and skin temperature for a week on a small battery. Pick two of the four classification criteria and explain how each would influence which sensors you choose.

   <details><summary>Answer</summary>

   Power supply: active sensors drain the battery, so you would prefer low-power active sensors or passive ones (a thermocouple-type temperature sensor) and duty-cycle the optical heart-rate LED. Signal character: a digital-output sensor plugs straight into the microcontroller with no ADC, saving power and avoiding conversion noise. (Mode of operation — fast deflection-type to follow a heartbeat — and subject of measurement — optical heart-rate sensors being disturbed by movement and sunlight — are equally good answers.)

   </details>

6. <!-- q: mcq id="18b8469e" -->
   A drone's flight controller needs height readings from ground level to 120 m. The candidate rangefinder's datasheet says range 0.2–8 m, accuracy ±1 cm, update rate 500 Hz. What is the right conclusion?

   - [ ] Use it: the accuracy and update rate are excellent.
   - [x] It cannot cover the required range on its own; pair it with a barometer or GPS for height above 8 m.
   - [ ] Reject it because ±1 cm is not accurate enough.
   - [ ] The datasheet does not matter if the sensor is cheap.

   <details><summary>Answer</summary>

   The dynamic range fails: 8 m is far below 120 m. It is still excellent for landing, so pair it with a sensor that covers the rest of the range. One failed requirement rules out using it alone.

   </details>

## Check your understanding: worked problems
<!-- bite: f71826e7-08b1-400a-95ec-bca2d4479f0f -->

Work each ratio out before you type it — pass or fail is decided by whether it clears $1.0$.

1. <!-- q: exact id="09661cf2" answer="0.75" tolerance="0.01" -->
   A job needs measurement up to $40\ \text{m}$. A candidate sensor's datasheet range ends at $30\ \text{m}$. What is its range coverage (sensor reach / required reach)?

   <details><summary>Answer</summary>

   $30 / 40 = \mathbf{0.75}$ — below $1.0$, so it fails the range check outright, whatever its accuracy is.

   </details>

2. <!-- q: exact id="58f8ee1c" answer="2.5" tolerance="0.01" -->
   A weighing job must be accurate to $\pm 5\ \text{g}$. The candidate load cell's datasheet accuracy is $\pm 2\ \text{g}$. What is its accuracy margin (required tolerance / datasheet accuracy)?

   <details><summary>Answer</summary>

   $5 / 2 = \mathbf{2.5}$ — comfortably above $1.0$, so it passes with room to spare.

   </details>

3. <!-- q: mcq id="337fe3a4" -->
   A controller loop runs at $400\ \text{Hz}$. A motion sensor's datasheet update rate is $250\ \text{Hz}$. What is the right conclusion?

   - [x] Rate ratio $250/400 = 0.625$: too slow to feed every cycle, so reject it for this loop (or slow the loop)
   - [ ] Use it: $250\ \text{Hz}$ is a fast sensor in absolute terms
   - [ ] Use it, and let the controller reuse stale readings silently
   - [ ] Reject it because $250$ is not a round number

   <details><summary>Answer</summary>

   The ratio is $0.625$, below $1.0$: the sensor cannot supply a fresh reading each cycle. "Fast" only means something against the loop it must feed — that is why the check is a ratio, not an adjective.

   </details>

## Before moving on
<!-- bite: 215ecfbd-8787-4b51-b5c7-4f6251de4856 -->

You are done when you can classify any sensor four ways, list the six selection criteria, and explain how a datasheet is used to check a sensor against requirements.

Recap: classify by signal (analogue/digital), power (active/passive), mode (deflection/null) and subject; select on variable and application, precision and sensitivity, dynamic range, primary transducer, control complexity, and cost/size/maintenance; the datasheet is where you check every one.

**Next:** [[mechatronics/08-measurement-uncertainty|Measurement Uncertainty and Error Propagation]] asks what happens when you calculate a result from several imperfect sensor readings: how big is the uncertainty in the answer?

## Related
<!-- bite: 488b2d4f-9bd5-44c6-8511-3d375a81a1fa -->

- [[mechatronics/03-the-mechatronic-design-process|The Mechatronic Design Process]]: where sensor selection sits in the design.
- [[mechatronics/06-sensor-performance-characteristics|Sensor Performance Characteristics]]: the numbers you check on the datasheet.

## About this lesson
<!-- bite: 2da7ad56-d16d-4131-b3c1-15ba3be9d099 -->

**Level:** introductory, no maths. It covers the four classification criteria, how each affects performance, the six selection criteria and the role of the datasheet, with a drone and a wearable monitor as running examples. It is in section B.

**Source:** University of Lagos SSG 415 "Sensors and Transducers" notes (sensor selection criteria and classification) and the SSG 415 exam question banks (Question 1f "role of sensor data sheet", 1h "four criteria used to classify sensors"; 2025/26 Question 1d on drone sensor datasheets and 1f on wearable health monitoring).
