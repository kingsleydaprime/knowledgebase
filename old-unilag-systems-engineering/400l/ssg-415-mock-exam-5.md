---
id: 21363593-d103-4d53-8e3e-680b3718203c
kind: exam
minutes: 120
choose: 4
---

# SSG 415 Mock Exam 5: Actuators and Control

This is a practice paper in the style of the 2025/2026 SSG 415 (Mechatronics and Robotic Systems) exam. It tests the actuator and control half of the course outline, which the past papers leave out: counters, microcontrollers, LabVIEW, solenoids, relays, hydraulics, pneumatics, motors, smart actuators, sequential control and robots. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **Questions 1 and 2, and any two of Questions 3 to 6**, four questions in all. Questions 1 and 2 carry 20 marks each and the others 15 each, so the paper is out of 70 marks. Time allowed: **2 hours**, about 35 minutes for each of the first two questions and 25 minutes for each of the others. The app counts your best four questions, so make sure Questions 1 and 2 are among them. Worked answers open after you submit; mark your answers against them honestly.

## Question 1

### (a) Microprocessor and microcontroller
<!-- q: open id="0a0f2eb1" marks="3" -->

Differentiate between a microprocessor and a microcontroller, and say which you would use to control a washing machine. (3 marks)

<details><summary>Solution</summary>

A **microprocessor** is only the processor. Its memory, storage and input/output parts are separate chips around it **(1 mark)**.

A **microcontroller** has the processor, memory, input/output pins, timers and often a converter on **one chip** **(1 mark)**.

Use a **microcontroller** for the washing machine **(1 mark)**: it runs one fixed job, reads sensors and switches motors directly, and is small, cheap and low in power.

**Revise:** [[hardware/04-microcontrollers|Microcontrollers]].

</details>

### (b) Sequential and supervisory control
<!-- q: open id="1c8f4722" marks="4" -->

Distinguish between sequential control and supervisory control, with an example of each from a water-treatment plant. (4 marks)

<details><summary>Solution</summary>

**Sequential control (2 marks)** takes a machine through steps in a fixed order. It moves to the next step only when a condition is met, such as a level or a timer. Example: a PLC that washes a filter by closing the inlet, running the wash pump for five minutes, then opening the inlet again.

**Supervisory control (2 marks)** sits above the controllers. It watches the whole plant, sets the targets, records data and raises alarms, but it doesn't switch every valve itself. Example: a control-room computer that sets the chlorine level and shows every tank.

If the supervisor's link fails, the PLCs keep the plant safe on their own.

**Revise:** [[mechatronics/28-supervisory-and-sequential-control|Supervisory and Sequential Control]].

</details>

### (c) What makes an actuator smart
<!-- q: open id="74869e95" marks="3" -->

Explain what makes an actuator "smart", and describe how a shape-memory alloy wire works as an actuator. (3 marks)

<details><summary>Solution</summary>

A **smart actuator** has its own sensor and controller built in **(1 mark)**. You send it a target, such as 90°, and it measures its own position and corrects itself. The word is also used for **smart materials**, which move by themselves when heat or a voltage is applied.

A **shape-memory alloy** wire "remembers" a shape. A current heats it past its transition temperature, and it pulls back to that shape **(1 mark)**. When it cools, it can be stretched again, so its speed is limited by how fast it cools **(1 mark)**.

**Revise:** [[mechatronics/26-smart-actuators|Smart Actuators]].

</details>

### (d) The two faces of a LabVIEW program
<!-- q: open id="97e36173" marks="3" -->

Name the two parts of a LabVIEW virtual instrument, say what each is for, and state what decides when a node runs. (3 marks)

<details><summary>Solution</summary>

One mark each **(3 marks)**:

1. The **front panel** is what the user sees: knobs, buttons, graphs and readings.
2. The **block diagram** is the program: nodes joined by wires that carry data.
3. **Dataflow** decides the order: a node runs as soon as all its inputs have arrived, not because of where it sits on the page.

**Revise:** [[mechatronics/23-labview-for-prototyping|LabVIEW for Prototyping]].

</details>

### (e) Industrial and mobile robots
<!-- q: open id="8550cc7b" marks="4" -->

Compare industrial robots and mobile robots, giving two differences and one example of each. (4 marks)

<details><summary>Solution</summary>

**Two differences (2 marks, 1 each):**

| | Industrial robot | Mobile robot |
| --- | --- | --- |
| Base | fixed to the floor, so only the arm moves | drives, walks or flies |
| Surroundings | known and arranged for it, so it repeats the same path | they change, so it must find out where it is and avoid obstacles |

**Examples (2 marks, 1 each):** a welding arm in a car factory; a warehouse robot that carries shelves. A robot vacuum cleaner or a drone also counts as mobile.

**Revise:** [[robotics/01-what-robotics-actually-is|What Robotics Actually Is]].

</details>

### (f) Hydraulic or pneumatic?
<!-- q: open id="4240d985" marks="3" -->

State three differences between hydraulic and pneumatic actuators. (3 marks)

<details><summary>Solution</summary>

Any three, one mark each **(3 marks)**:

| | Hydraulic | Pneumatic |
| --- | --- | --- |
| Fluid | oil, which hardly squeezes | air, which squeezes easily |
| Force | very large, because the pressure is high | smaller, because the pressure is only a few bar |
| Movement | steady, and holds its position well | fast, but springy and harder to stop exactly |
| Leaks | messy and a fire risk | clean, because it is only air |

Use hydraulics for an excavator, and pneumatics for a pick-and-place line.

**Revise:** [[mechatronics/25-hydraulic-and-pneumatic-actuators|Hydraulic and Pneumatic Actuators]].

</details>

## Question 2

A paint factory mixes paint in one tank, with a PLC in control. The steps are **Fill** for 24 s until the level is high, **Mix** for 18 s until a timer ends, **Settle** for 12 s until a second timer ends, and **Drain** for 10 s until the level is low. Then the tank fills again.

### (a) The state diagram
<!-- q: sketch id="00491da8" marks="6" -->

Draw the state diagram for the tank, with the condition for each step written on its arrow. (6 marks)

<details><summary>Solution</summary>

![State diagram: Fill goes to Mix when the level is high, Mix goes to Settle when the mix timer ends, Settle goes to Drain when the settle timer ends, and Drain goes back to Fill when the level is low](../../mechatronics/images/ssg415-m5-states.svg)

Half a mark for each state and one mark for each arrow with its condition **(6 marks)**.

**What to check in your drawing:**

- There are four states, joined in a closed ring.
- Each arrow carries the condition that **ends** the state it leaves.
- The arrow from Drain goes back to Fill, not to a stop.

**Revise:** [[mechatronics/28-supervisory-and-sequential-control|Supervisory and Sequential Control]].

</details>

### (b) Batches in an hour
<!-- q: open id="1a8cff9d" marks="4" -->

Find the cycle time when no steps overlap, and the number of complete batches in one hour. (4 marks)

<details><summary>Solution</summary>

**The cycle time (2 marks):**

$$\begin{aligned}
T &= t_{fill} + t_{mix} + t_{settle} + t_{drain} &&\text{put the values in} \\
T &= 24 + 18 + 12 + 10 &&\text{add} \\
T &= \mathbf{64\ s}
\end{aligned}$$

**The batches (2 marks).** One hour is 3600 s:

$$\begin{aligned}
N &= \frac{3600}{T} &&\text{put the value in} \\
N &= \frac{3600}{64} &&\text{divide} \\
N &= 56.25 &&\text{keep only the whole batches} \\
N &= \mathbf{56}
\end{aligned}$$

**Revise:** [[mechatronics/28-supervisory-and-sequential-control|Supervisory and Sequential Control]].

</details>

### (c) Overlapping two steps
<!-- q: sketch id="50fb146e" marks="6" -->

The mixer may start at 18 s, when the paint covers its blades. It still mixes for 18 s, and the other steps keep their lengths. Draw the timing diagram, and find the new cycle time and the number of complete batches in one hour. (6 marks)

<details><summary>Solution</summary>

**The timing diagram (3 marks):**

![Timing diagram: Fill from 0 to 24 s, Mix from 18 to 36 s, Settle from 36 to 48 s and Drain from 48 to 58 s. Fill and Mix overlap for 6 s](../../mechatronics/images/ssg415-m5-timing.svg)

**What to check in your drawing:**

- Mix starts at 18 s, while Fill is still on, and ends at 36 s.
- Settle runs from 36 to 48 s, and Drain from 48 to 58 s.
- Only Fill and Mix overlap.

**The overlap** is $24 - 18 = 6$ s. **The new cycle time (2 marks):**

$$\begin{aligned}
T_{new} &= T - t_{overlap} &&\text{put the values in} \\
T_{new} &= 64 - 6 &&\text{subtract} \\
T_{new} &= \mathbf{58\ s}
\end{aligned}$$

**The batches (1 mark):** $3600/58 = 62.07$, so **62** complete batches, which is 6 more every hour.

**Revise:** [[mechatronics/28-supervisory-and-sequential-control|Supervisory and Sequential Control]].

</details>

### (d) Is the PLC fast enough for the emergency stop?
<!-- q: open id="bd62ec5d" marks="4" -->

The PLC takes 8 ms for one scan. The emergency stop must act within 10 ms. Decide whether the PLC's program can be trusted to do it, and say what you would do. (4 marks)

<details><summary>Solution</summary>

**The worst case (2 marks).** The button may be pressed just after the PLC has read its inputs. It then waits for a whole scan, and a second scan acts on it:

$$\begin{aligned}
t_{max} &= 2 \times t_{scan} &&\text{put the value in} \\
t_{max} &= 2 \times 8 &&\text{multiply} \\
t_{max} &= \mathbf{16\ ms}
\end{aligned}$$

**The decision (2 marks).** Since 16 ms is more than 10 ms, **no**. Wire the emergency stop directly into the power circuit, so that it cuts the power without waiting for the program. The PLC may also read the button, but only to show an alarm.

**Revise:** [[mechatronics/28-supervisory-and-sequential-control|Supervisory and Sequential Control]].

</details>

## Question 3

### (a) Motor speed from pulses
<!-- q: open id="33fe3218" marks="6" -->

An encoder gives 500 pulses for each turn of a motor shaft. A counter counts 400 pulses in 0.2 s. Find the pulse frequency, and the motor's speed in revolutions per minute. (6 marks)

<details><summary>Solution</summary>

**The pulse frequency (2 marks):**

$$\begin{aligned}
f &= \frac{\text{count}}{t} &&\text{put the values in} \\
f &= \frac{400}{0.2} &&\text{divide} \\
f &= \mathbf{2000\ Hz}
\end{aligned}$$

**Turns in a second (2 marks):**

$$\begin{aligned}
n &= \frac{f}{\text{pulses per turn}} &&\text{put the values in} \\
n &= \frac{2000}{500} &&\text{divide} \\
n &= \mathbf{4\ rev/s}
\end{aligned}$$

**Turns in a minute (2 marks):**

$$\begin{aligned}
N &= n \times 60 &&\text{put the value in} \\
N &= 4 \times 60 &&\text{multiply} \\
N &= \mathbf{240\ rpm}
\end{aligned}$$

**Revise:** [[mechatronics/22-counters-and-timers|Counters and Timers]], [[mechatronics/26-smart-actuators|Smart Actuators]].

</details>

### (b) Dividing a clock
<!-- q: open id="13b55222" marks="3" -->

A 3.2 MHz clock drives a 5-bit binary counter. Find the frequency of its last (most significant) output. (3 marks)

<details><summary>Solution</summary>

**(3 marks)**

$$\begin{aligned}
f_{out} &= \frac{f_{in}}{2^n} &&\text{put the values in} \\
f_{out} &= \frac{3200}{2^5} &&\text{work out the power} \\
f_{out} &= \frac{3200}{32} &&\text{divide} \\
f_{out} &= \mathbf{100\ kHz}
\end{aligned}$$

**Revise:** [[mechatronics/22-counters-and-timers|Counters and Timers]].

</details>

### (c) A timer for a hand dryer
<!-- q: open id="3efe0e16" marks="4" -->

A 555 timer gives one pulse of length $T = 1.1RC$. A hand dryer must run for 22 s, and $C = 100$ µF. Find $R$. (4 marks)

<details><summary>Solution</summary>

**(4 marks)**

$$\begin{aligned}
T &= 1.1RC &&\text{divide both sides by } 1.1C \\
R &= \frac{T}{1.1C} &&\text{put the values in} \\
R &= \frac{22}{1.1 \times 100 \times 10^{-6}} &&\text{multiply} \\
R &= \frac{22}{1.1 \times 10^{-4}} &&\text{divide} \\
R &= \mathbf{200\ k\Omega}
\end{aligned}$$

**Revise:** [[mechatronics/22-counters-and-timers|Counters and Timers]].

</details>

### (d) One pulse or many
<!-- q: open id="7c0234ca" marks="2" -->

State the difference between a monostable timer and an astable timer, with one use of each. (2 marks)

<details><summary>Solution</summary>

A **monostable** gives **one** pulse each time it is triggered, as in the hand dryer **(1 mark)**. An **astable** needs no trigger: it switches on and off **for ever**, as in a flashing warning light **(1 mark)**.

**Revise:** [[mechatronics/22-counters-and-timers|Counters and Timers]].

</details>

## Question 4

A hydraulic cylinder tips the back of a truck. Its bore is 50 mm, its rod is 30 mm thick, the oil pressure is 12 MPa and the pump delivers 12 L/min. The stroke is 400 mm.

### (a) The push
<!-- q: open id="1bd16606" marks="4" -->

Find the force when the cylinder pushes. (4 marks)

<details><summary>Solution</summary>

**The piston's area (2 marks):**

$$\begin{aligned}
A &= \frac{\pi D^2}{4} &&\text{put the value in, in metres} \\
A &= \frac{\pi(0.050)^2}{4} &&\text{work it out} \\
A &= \mathbf{1.963 \times 10^{-3}\ m^2}
\end{aligned}$$

**The force (2 marks):**

$$\begin{aligned}
F &= pA &&\text{put the values in} \\
F &= 12 \times 10^6 \times 1.963 \times 10^{-3} &&\text{multiply} \\
F &= \mathbf{23.6\ kN}
\end{aligned}$$

**Revise:** [[mechatronics/25-hydraulic-and-pneumatic-actuators|Hydraulic and Pneumatic Actuators]].

</details>

### (b) The pull
<!-- q: open id="71bc7846" marks="4" -->

Find the force when the cylinder pulls back at the same pressure, and explain why it is different. (4 marks)

<details><summary>Solution</summary>

**The ring's area (2 marks).** The rod covers part of the piston, so the oil pushes only on the ring around it:

$$\begin{aligned}
A_r &= \frac{\pi(D^2 - d^2)}{4} &&\text{put the values in} \\
A_r &= \frac{\pi(0.050^2 - 0.030^2)}{4} &&\text{square, then subtract} \\
A_r &= \frac{\pi(0.0016)}{4} &&\text{multiply and divide} \\
A_r &= \mathbf{1.257 \times 10^{-3}\ m^2}
\end{aligned}$$

**The force (1 mark):**

$$\begin{aligned}
F &= pA_r &&\text{put the values in} \\
F &= 12 \times 10^6 \times 1.257 \times 10^{-3} &&\text{multiply} \\
F &= \mathbf{15.1\ kN}
\end{aligned}$$

**Why (1 mark):** the pressure is the same but the area is smaller, so the pull is weaker than the push.

![The cylinder pushing and pulling. Pushing, the oil acts on the whole 50 mm piston and gives 23.6 kN. Pulling, it acts only on the ring around the 30 mm rod and gives 15.1 kN](../../mechatronics/images/ssg415-m5-cylinder.svg)

**Revise:** [[mechatronics/25-hydraulic-and-pneumatic-actuators|Hydraulic and Pneumatic Actuators]].

</details>

### (c) The time to push out
<!-- q: open id="6ffe73a0" marks="4" -->

Find the speed of the piston when it pushes out, and the time for the full stroke. (4 marks)

<details><summary>Solution</summary>

**The flow in m³/s (1 mark):** $12$ L/min $= 12 \times 10^{-3}/60 = 2 \times 10^{-4}$ m³/s.

**The speed (2 marks):**

$$\begin{aligned}
v &= \frac{Q}{A} &&\text{put the values in} \\
v &= \frac{2 \times 10^{-4}}{1.963 \times 10^{-3}} &&\text{divide} \\
v &= \mathbf{0.102\ m/s}
\end{aligned}$$

**The time (1 mark):**

$$\begin{aligned}
t &= \frac{\text{stroke}}{v} &&\text{put the values in} \\
t &= \frac{0.4}{0.102} &&\text{divide} \\
t &= \mathbf{3.9\ s}
\end{aligned}$$

**Revise:** [[mechatronics/25-hydraulic-and-pneumatic-actuators|Hydraulic and Pneumatic Actuators]].

</details>

### (d) The pump's power
<!-- q: open id="128e4928" marks="3" -->

Find the hydraulic power that the pump delivers. (3 marks)

<details><summary>Solution</summary>

**(3 marks)**

$$\begin{aligned}
P &= \Delta p \times Q &&\text{put the values in} \\
P &= 12 \times 10^6 \times 2 \times 10^{-4} &&\text{multiply} \\
P &= 2400\ \text{W} &&\text{divide by 1000} \\
P &= \mathbf{2.4\ kW}
\end{aligned}$$

The motor that drives the pump must give more than this, because the pump loses some.

**Revise:** [[mechatronics/25-hydraulic-and-pneumatic-actuators|Hydraulic and Pneumatic Actuators]].

</details>

## Question 5

An electric motor turns a security gate through a gearbox. At the gate's shaft, the moment of inertia is 0.5 kg·m², the starting acceleration is 12 rad/s², friction takes 2 N·m and the wind load takes 10 N·m. The motor runs at 1500 rpm, and the gate's shaft must turn at 75 rpm.

### (a) The torque needed
<!-- q: open id="8da05e1f" marks="4" -->

Find the torque needed at the gate's shaft while it is starting. (4 marks)

<details><summary>Solution</summary>

**(4 marks)**

$$\begin{aligned}
T &= J\alpha + T_{friction} + T_{load} &&\text{put the values in} \\
T &= 0.5 \times 12 + 2 + 10 &&\text{multiply} \\
T &= 6 + 2 + 10 &&\text{add} \\
T &= \mathbf{18\ N{\cdot}m}
\end{aligned}$$

Size the motor for starting, because once the gate is moving steadily the 6 N·m for the inertia is no longer needed.

**Revise:** [[mechatronics/27-designing-an-actuator-system|Designing an Actuator System]].

</details>

### (b) The gear ratio
<!-- q: open id="3ef65436" marks="3" -->

Find the gear ratio. (3 marks)

<details><summary>Solution</summary>

**(3 marks)**

$$\begin{aligned}
n &= \frac{N_{motor}}{N_{load}} &&\text{put the values in} \\
n &= \frac{1500}{75} &&\text{divide} \\
n &= \mathbf{20}
\end{aligned}$$

The motor turns 20 times for each turn of the gate's shaft.

**Revise:** [[mechatronics/27-designing-an-actuator-system|Designing an Actuator System]].

</details>

### (c) The motor's torque
<!-- q: open id="53d79e86" marks="4" -->

The gearbox has an efficiency of 75%. Find the torque the motor must give. (4 marks)

<details><summary>Solution</summary>

**(4 marks)**

$$\begin{aligned}
T_m &= \frac{T}{n\eta} &&\text{put the values in} \\
T_m &= \frac{18}{20 \times 0.75} &&\text{multiply} \\
T_m &= \frac{18}{15} &&\text{divide} \\
T_m &= \mathbf{1.2\ N{\cdot}m}
\end{aligned}$$

A perfect gearbox would need only $18/20 = 0.9$ N·m. The loss makes the motor work harder, so you divide by the efficiency.

![The torque chain: 1.2 N m at the motor and 1500 rpm goes through a 20 to 1 gearbox of 75 percent efficiency and becomes 18 N m at 75 rpm on the gate's shaft](../../mechatronics/images/ssg415-m5-gate.svg)

**Revise:** [[mechatronics/27-designing-an-actuator-system|Designing an Actuator System]].

</details>

### (d) The motor's current
<!-- q: open id="760895b8" marks="4" -->

The motor is a brushed DC motor with $K_t = 0.12$ N·m/A and a winding resistance of 1.5 Ω, on a 24 V supply. Find the current that gives the torque in part (c), taken as 1.2 N·m, and the current if the gate jams and the motor stops. (4 marks)

<details><summary>Solution</summary>

**The working current (2 marks).** Torque is proportional to current:

$$\begin{aligned}
\tau &= K_ti &&\text{divide both sides by } K_t \\
i &= \frac{\tau}{K_t} &&\text{put the values in} \\
i &= \frac{1.2}{0.12} &&\text{divide} \\
i &= \mathbf{10\ A}
\end{aligned}$$

**The stall current (2 marks).** When the motor is stopped, $\omega = 0$, so there is no back-EMF:

$$\begin{aligned}
V &= iR + K_e\omega &&\text{put in } \omega = 0 \\
V &= iR &&\text{divide both sides by } R \\
i &= \frac{V}{R} &&\text{put the values in} \\
i &= \frac{24}{1.5} &&\text{divide} \\
i &= \mathbf{16\ A}
\end{aligned}$$

A jammed motor takes 16 A and soon overheats, so the controller must limit the current.

**Revise:** [[robotics/03-actuators-and-motion|Actuators and Motion]].

</details>

## Question 6

### (a) A solenoid closer to its target
<!-- q: open id="e2606ad6" marks="3" -->

A solenoid pulls with 9 N when the gap is 4 mm. Its force is proportional to $1/g^2$, where $g$ is the gap. Find the force when the gap is 2 mm. (3 marks)

<details><summary>Solution</summary>

**(3 marks)**

$$\begin{aligned}
F_2 &= F_1\left(\frac{g_1}{g_2}\right)^2 &&\text{put the values in} \\
F_2 &= 9\left(\frac{4}{2}\right)^2 &&\text{divide} \\
F_2 &= 9(2)^2 &&\text{square, then multiply} \\
F_2 &= \mathbf{36\ N}
\end{aligned}$$

Half the gap gives four times the force. So choose a solenoid by its force at the **widest** gap, where it is weakest.

**Revise:** [[mechatronics/24-solenoids-and-relays|Solenoids and Relays]].

</details>

### (b) Can the microcontroller drive the relay?
<!-- q: open id="25e22c5b" marks="4" -->

A relay has a 12 V coil with a resistance of 240 Ω. A microcontroller pin can give at most 20 mA. Find the coil's current and power, and decide whether the pin can drive the coil directly. (4 marks)

<details><summary>Solution</summary>

**The current (1 mark):**

$$\begin{aligned}
I &= \frac{V}{R} &&\text{put the values in} \\
I &= \frac{12}{240} &&\text{divide} \\
I &= 0.05\ \text{A} &&\text{multiply by 1000} \\
I &= \mathbf{50\ mA}
\end{aligned}$$

**The power (1 mark):**

$$\begin{aligned}
P &= VI &&\text{put the values in} \\
P &= 12 \times 0.05 &&\text{multiply} \\
P &= \mathbf{0.6\ W}
\end{aligned}$$

**The decision (2 marks).** **No.** The coil needs 50 mA and 12 V, and the pin gives at most 20 mA at a lower voltage. Use the pin to switch a **transistor**, which carries the coil's current, and put a diode across the coil to absorb the voltage kick when it switches off.

**Revise:** [[mechatronics/24-solenoids-and-relays|Solenoids and Relays]].

</details>

### (c) Are the contacts strong enough?
<!-- q: open id="eada0150" marks="3" -->

The relay's contacts are rated 250 V and 5 A. Can they switch a 48 V load that takes 15 A? (3 marks)

<details><summary>Solution</summary>

Check the voltage and the current **separately**:

- **Voltage (1 mark):** 48 V is less than 250 V, so it passes.
- **Current (1 mark):** 15 A is more than 5 A, so it **fails**.

The answer is **no (1 mark)**. Multiplying first would mislead you: the load is $48 \times 15 = 720$ VA and the rating is $250 \times 5 = 1250$ VA, so it seems to fit, but 15 A would overheat the contacts.

**Revise:** [[mechatronics/24-solenoids-and-relays|Solenoids and Relays]].

</details>

### (d) The robot's loop
<!-- q: sketch id="5515594e" marks="5" -->

A warehouse robot carries boxes between shelves. Draw the loop that every robot runs, and say what the robot does at each stage. (5 marks)

<details><summary>Solution</summary>

**The drawing (2 marks):**

![The robot's loop: sense, then plan, then act, and the result in the world goes back to sense](../../mechatronics/images/ssg415-m5-robot-loop.svg)

**The stages (3 marks, 1 each):**

1. **Sense:** a laser scanner and wheel encoders tell it where it is and what is in the way.
2. **Plan:** it chooses a path to the next shelf that avoids people and other robots.
3. **Act:** the wheel motors drive it, and the lift raises the box.

Then it senses again, many times a second, because the world changes and the last movement was never perfect.

**What to check in your drawing:**

- There are three stages in the order sense, plan, act.
- An arrow goes from act back to sense, through the world.

**Revise:** [[robotics/01-what-robotics-actually-is|What Robotics Actually Is]].

</details>

## About this mock exam

This paper is ours. It follows the 2025/2026 paper's format: two compulsory questions of 20 marks, then any two of four questions of 15 marks, in 2 hours. It covers topics in the course outline that the four past papers don't ask. Every number is checked in `scripts/diagrams/ssg415_mocks.py`, which also draws the new pictures.
