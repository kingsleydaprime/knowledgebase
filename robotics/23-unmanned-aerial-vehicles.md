---
id: b1bb7df1-7b3e-4f79-acd3-05059a28d3e8
---

# Unmanned Aerial Vehicles

**A drone with four propellers steers itself with nothing but the speeds of those four propellers.**

## Before you start
<!-- bite: 37f28eba-6cd2-47fa-be4e-4319508595e8 -->

- You know how loops sit inside loops: [[robotics/11-robot-control|Robot Control]].
- You know what a gyroscope and an accelerometer measure: [[robotics/02-sensors-and-perception|Sensors and Perception]].
- You know why a robot is never sure where it is: [[robotics/14-state-estimation-and-filtering|State Estimation and Filtering]].

From school you need force = mass × acceleration, and sine, cosine and tangent.

**After this lesson you will be able to:**

1. Say how a drone goes up, leans, turns and moves forward.
2. Find the force and the speed of its propellers in a hover.
3. Work out what a parcel or a lean does to it.
4. Share four commands among four motors, and find how far it can go on one battery.

## What an unmanned aerial vehicle is
<!-- bite: 25d52bf0-4d1b-49b3-ab60-4beb797bee3f -->

It is August. The river has covered the road, and a clinic outside Birnin Kebbi needs two bags of blood. A lorry needs a day. A wheeled robot would swim. But the sky has no potholes.

> **An unmanned aerial vehicle, or UAV, also known as a drone, is an aircraft that flies without a pilot on board. It is controlled by a person on the ground, by its own computer, or by both.**

"Unmanned" doesn't mean that nobody is responsible. It only means that nobody is sitting inside. The aircraft, the ground station and the radio link between them are together called an **unmanned aircraft system**, or **UAS**.

In this lesson we follow one drone, which carries blood to Halima, the nurse in that clinic. We will ask: what keeps it up? How does it move? And can it come back?

![A drone with four propellers carries a small box over a flooded road, from a hospital to a clinic.](images/uav-story.svg)

## Think of it like this
<!-- bite: 6fbabcda-d15d-4f0b-a580-7c8e27d21dc4 -->

Four friends carry a table on their heads, one at each corner. They can't talk about it, so they only push up harder or softer. All push harder, and the table rises. The two at the back push harder, and it leans forward, and everything on it begins to slide forward.

That is a four-propeller drone. It has no hands that push it forward. It leans, and it slides the way that it leans.

Where it stops matching: friends stand on the ground, and a table that leans for a moment is still held up. A drone has nothing under it. If it stops correcting for even half a second, it falls over.

## Terms used in drones
<!-- bite: 57713390-8eff-41d6-97ce-a5d089d48af2 -->

1. **Rotor**: This is one propeller with its motor.
2. **Quadrotor**: This is also known as a **quadcopter**. It is a drone with four rotors.
3. **Thrust**: This is the force with which a rotor pushes the drone away from the air that it blows down.
4. **Hover**: This is staying still in the air.
5. **Payload**: This is what the drone carries.
6. **Attitude**: This is how the drone is leaning and which way it faces. **Roll** is leaning to the side, **pitch** is leaning forward or back, and **yaw** is turning like a person who looks round.
7. **Airspeed**: This is the speed through the air. **Ground speed** is the speed over the land.

## Three kinds of drone
<!-- bite: fa4d3ca2-3244-4cfe-b03b-b50a732fec4b -->

| Kind | How it stays up | Good at | Weak at |
| :-- | :-- | :-- | :-- |
| **Multirotor** | rotors blow air down | hovering, small places | short flights |
| **Fixed wing** | wings, as long as it moves | long distances | it can't stop in the air |
| **Hybrid** | rotors to take off, then wings | distance without a runway | heavy and complicated |

A multirotor has to hold up its whole weight with its motors, every second. A wing gets most of that from moving forward. So a wing goes much further on the same battery, but it can't stand still over Halima's roof. For very long deliveries people use wings and drop the parcel with a small parachute.

Ours is a multirotor. It is the one that you will meet most, and the one that teaches the most about control.

![Three drones: one with four rotors, one with wings like an aeroplane, and one with both.](images/uav-kinds.svg)

## Four rotors, four movements
<!-- bite: 9d33738e-819a-4f77-86f5-de14290cd757 -->

Two rotors turn clockwise, and two turn the other way. Each one tries to twist the body against its own turning. With two each way, the twists cancel. That is why there are four, and why **neighbours** turn in opposite directions.

| To do this | Speed up | Slow down |
| :-- | :-- | :-- |
| Rise | all four | |
| Lean forward (pitch) | the back | the front |
| Lean right (roll) | the left | the right |
| Turn (yaw) | the two that turn one way | the two that turn the other way |

So we have 4 things to command, and a drone has 6 freedoms. The missing two are "move forward" and "move sideways". It has to **lean** to get them. A machine with fewer commands than freedoms is called **underactuated**.

![A quadrotor from above with rotors at the front, right, back and left. The front and back turn one way and the left and right turn the other way.](images/uav-top.svg)

## The force of a rotor
<!-- bite: 39a30c53-2a1a-4c38-854a-7a28c1ba03b1 -->

Spin a rotor twice as fast, and it pushes four times as hard:

$$T = k\,\omega^2$$

- $T$ is the thrust in newtons, and $\omega$ is the speed in radians per second.
- $k$ depends on the propeller. You measure it on a kitchen scale.

In a hover nothing accelerates, so the four thrusts together are exactly the weight:

$$4T = m g$$

![A drone in a hover. Four equal arrows T point up, and one long arrow m g points down.](images/uav-hover.svg)

## Worked example 1: holding still
<!-- bite: 3bef34e1-6327-4bb1-bffe-d51682ec763f -->

The drone and its battery weigh as much as 2 kg does.

**What we know:** $m = 2$ kg, $g = 9.81$ m/s², $k = 0.000012$ N·s². **What we want:** $T = ?$, $\omega = ?$

$$\begin{aligned}
4T &= m g &&\text{put the values in} \\
4T &= 2 \times 9.81 &&\text{multiply} \\
4T &= 19.62 &&\text{divide both sides by 4} \\
T &= \mathbf{4.905 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
T &= k\,\omega^2 &&\text{put the values in} \\
4.905 &= 0.000012\,\omega^2 &&\text{divide both sides by 0.000012} \\
408{,}750 &= \omega^2 &&\text{take the square root of both sides} \\
\mathbf{639 \text{ rad/s}} &= \omega
\end{aligned}$$

That is about 100 turns every second, only to stay where it is.

![A curve of thrust against speed. It bends upwards. At 639 radians per second the thrust is 4.905 newtons, and at twice the speed it is four times as much.](images/uav-ex1.svg)

## Worked example 2: what does the blood do?
<!-- bite: 5ae93053-20f7-4b88-ad71-32877eb83aac -->

Going up needs more than the weight. What is left over makes it accelerate:

$$F - m g = m a$$

All four rotors at full power give $F = 36$ N. The box with the blood is 0.8 kg.

**What we know:** $F = 36$ N, $g = 9.81$ m/s², $m = 2$ kg without the box and $2.8$ kg with it. **What we want:** $a = ?$ for each

$$\begin{aligned}
F - m g &= m a &&\text{put in the empty drone} \\
36 - 2 \times 9.81 &= 2a &&\text{multiply} \\
36 - 19.62 &= 2a &&\text{subtract} \\
16.38 &= 2a &&\text{divide both sides by 2} \\
\mathbf{8.19 \text{ m/s}^2} &= a
\end{aligned}$$

$$\begin{aligned}
F - m g &= m a &&\text{put in the loaded drone} \\
36 - 2.8 \times 9.81 &= 2.8a &&\text{multiply} \\
36 - 27.468 &= 2.8a &&\text{subtract} \\
8.532 &= 2.8a &&\text{divide both sides by 2.8} \\
\mathbf{3.05 \text{ m/s}^2} &= a
\end{aligned}$$

The box took away more than half of its strength for climbing. What is left is not only for climbing. It is also what the drone uses to fight a gust of wind. So designers like full power to be about **twice** the weight. With the box, ours has only $\dfrac{36}{27.468} = 1.31$ times. Halima's blood should fly on a calm day, or on a bigger drone.

![Two bars of 36 newtons. In the empty drone 19.6 holds the weight and 16.4 is left. In the loaded one 27.5 holds the weight and 8.5 is left.](images/uav-ex2.svg)

## Leaning to move
<!-- bite: 449d0294-0c4e-4045-8af3-a8d325a93c73 -->

Now lean the drone by an angle $\varphi$. The thrust leans with it, and splits into two parts. The upright part must still carry the weight. The sideways part is what moves it:

$$F\cos\varphi = m g, \qquad a = g\tan\varphi$$

The second one comes from the first: the sideways part is $F\sin\varphi = m a$, and when you divide it by $F\cos\varphi = m g$, the $F$ and the $m$ disappear. So a heavy drone and a light one that lean the same amount speed up the same.

![A drone leaning at an angle. The thrust F splits into an upright part that holds m g and a sideways part that gives the acceleration.](images/uav-lean.svg)

## Worked example 3: a lean of 20 degrees
<!-- bite: cfa44fb1-c10f-4290-a4c8-0c43fdbfbdab -->

**What we know:** $m = 2$ kg, $g = 9.81$ m/s², $\varphi = 20°$, $\cos 20° = 0.940$, $\tan 20° = 0.364$. **What we want:** $F = ?$, $a = ?$

$$\begin{aligned}
F\cos\varphi &= m g &&\text{put the values in} \\
F \times 0.940 &= 2 \times 9.81 &&\text{multiply on the right} \\
F \times 0.940 &= 19.62 &&\text{divide both sides by 0.940} \\
F &= \mathbf{20.9 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
a &= g\tan\varphi &&\text{put the values in} \\
a &= 9.81 \times 0.364 &&\text{multiply} \\
a &= \mathbf{3.57 \text{ m/s}^2}
\end{aligned}$$

Notice that $F$ grew from 19.6 to 20.9. If you lean and forget to give more power, you also sink.

**Your turn.** The same drone leans by $45°$, where $\cos 45° = 0.707$. How much thrust does it need, and can it do it with 36 N?

<details><summary>Check</summary>

**What we know:** $m g = 19.62$ N, $\cos 45° = 0.707$. **What we want:** $F = ?$

$$\begin{aligned}
F\cos\varphi &= m g &&\text{put the values in} \\
F \times 0.707 &= 19.62 &&\text{divide both sides by 0.707} \\
F &= \mathbf{27.8 \text{ N}}
\end{aligned}$$

Yes, but most of its power is gone. That is why the software limits the lean, often to about 30°.

</details>

![A curve of the thrust needed against the lean. It starts at 19.6 newtons, is 20.9 at 20 degrees and 27.8 at 45 degrees, and passes the limit of 36 near 57 degrees.](images/uav-ex3.svg)

## Who gives how much? Motor mixing
<!-- bite: 7a8e4a58-fa3a-49bc-88ed-7aa69e10d7e6 -->

The controller thinks in four commands: the total lift $F$, and three twists. The motors only understand thrust. Turning the first into the second is called **motor mixing**. For rotors at the front, back, left and right:

$$T_{\text{front}} = \dfrac{F}{4} + \dfrac{\tau_p}{2l} + \dfrac{\tau_y}{4c}, \qquad T_{\text{back}} = \dfrac{F}{4} - \dfrac{\tau_p}{2l} + \dfrac{\tau_y}{4c}$$

$$T_{\text{left}} = \dfrac{F}{4} + \dfrac{\tau_r}{2l} - \dfrac{\tau_y}{4c}, \qquad T_{\text{right}} = \dfrac{F}{4} - \dfrac{\tau_r}{2l} - \dfrac{\tau_y}{4c}$$

Wait, don't close the page. It is only the table of the four movements, written with symbols:

- $\dfrac{F}{4}$ is everybody's equal share of the lift.
- $\tau_p$ is the twist that lifts the nose. The front adds, and the back takes away. $l$ is the arm, from the middle to a rotor.
- $\tau_r$ is the twist that leans it to the right. The left adds, and the right takes away.
- $\tau_y$ is the twist for turning. One pair adds, and the other pair takes away. $c$ says how much twist a rotor gives for each newton of thrust.

![A quadrotor from above. Each rotor is labelled with its share: F over 4, plus or minus the pitch part or the roll part, plus or minus the yaw part.](images/uav-mix.svg)

## Worked example 4: lift the nose and turn
<!-- bite: a0f8beaa-9bad-48a7-a1a9-7062bb75f138 -->

**What we know:** $F = 20$ N, $l = 0.25$ m, $c = 0.02$ m, $\tau_p = 0.5$ N·m, $\tau_r = 0$, $\tau_y = 0.04$ N·m. **What we want:** the three parts $= ?$, and the four thrusts $= ?$

First, each part once:

$$\begin{aligned}
\text{lift part} &= \dfrac{F}{4} &&\text{put the value in} \\
\text{lift part} &= \dfrac{20}{4} &&\text{divide} \\
\text{lift part} &= \mathbf{5 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
\text{pitch part} &= \dfrac{\tau_p}{2l} &&\text{put the values in} \\
\text{pitch part} &= \dfrac{0.5}{2 \times 0.25} &&\text{multiply below} \\
\text{pitch part} &= \dfrac{0.5}{0.5} &&\text{divide} \\
\text{pitch part} &= \mathbf{1 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
\text{yaw part} &= \dfrac{\tau_y}{4c} &&\text{put the values in} \\
\text{yaw part} &= \dfrac{0.04}{4 \times 0.02} &&\text{multiply below} \\
\text{yaw part} &= \dfrac{0.04}{0.08} &&\text{divide} \\
\text{yaw part} &= \mathbf{0.5 \text{ N}}
\end{aligned}$$

Then share them out, with the signs from the mixing rule. The roll part is 0:

| Rotor | lift | pitch | yaw | thrust |
| :-- | --: | --: | --: | --: |
| front | 5 | +1 | +0.5 | **6.5 N** |
| back | 5 | −1 | +0.5 | **4.5 N** |
| left | 5 | 0 | −0.5 | **4.5 N** |
| right | 5 | 0 | −0.5 | **4.5 N** |

Add the last column: 20 N. The drone tilts and turns, and it doesn't rise or sink. Always do this check.

![The four rotors with 6.5 newtons at the front and 4.5 at the back, left and right. They add to 20.](images/uav-ex4.svg)

## The loops that keep it up
<!-- bite: 82ba728b-2235-4f96-92e6-e69b14322144 -->

Each loop gives the next one its target, and each inner loop is faster:

1. **Position** (about 10 to 50 times a second): "I should be 3 m further north, so lean forward by 5°."
2. **Attitude** (about 250 times a second): "I lean by 2° and not 5°, so turn faster."
3. **Rate**, the speed of turning (about 1,000 times a second): "Not fast enough, so more twist."
4. **Mixing**, and then the motors.

The gyroscope feeds the fastest loop, because it is quick and never waits for a satellite. The accelerometer shows which way is down. A pressure sensor or a small laser gives the height, GPS gives the place outdoors, and a camera helps where there is no GPS.

If GPS goes away, the drone drifts, but it doesn't fall. If the gyroscope goes away, it falls at once. Now you know which loop is the heart.

![Four boxes in a row: position, attitude, rate and mixing, and then the motors. The gyroscope feeds the rate loop, and GPS feeds the position loop.](images/uav-loops.svg)

## Worked example 5: holding a height
<!-- bite: 60a2f62c-3122-4004-851e-7c56340c6cd9 -->

For the height, a simple rule works: give the weight, add more when it is too low, and take some away when it is already climbing.

$$F = m\,(g + k_p e - k_d v)$$

- $e$ is the target height minus the real one, and $v$ is the speed upwards.

**What we know:** $m = 2$ kg, target 10 m, height 8 m, $v = 1$ m/s, $k_p = 2$, $k_d = 2.5$. **What we want:** $e = ?$, $F = ?$

$$\begin{aligned}
e &= \text{target} - \text{height} &&\text{put the values in} \\
e &= 10 - 8 &&\text{subtract} \\
e &= \mathbf{2 \text{ m}}
\end{aligned}$$

$$\begin{aligned}
F &= m\,(g + k_p e - k_d v) &&\text{put the values in} \\
F &= 2 \times (9.81 + 2 \times 2 - 2.5 \times 1) &&\text{multiply the first pair} \\
F &= 2 \times (9.81 + 4 - 2.5 \times 1) &&\text{multiply the second pair} \\
F &= 2 \times (9.81 + 4 - 2.5) &&\text{add} \\
F &= 2 \times (13.81 - 2.5) &&\text{subtract} \\
F &= 2 \times 11.31 &&\text{multiply} \\
F &= \mathbf{22.6 \text{ N}}
\end{aligned}$$

A little more than its weight of 19.6 N, so it keeps climbing, but gently. Without the $g$ in the formula it would hang below its target for ever, because it would need an error just to hold itself up.

![The height against time. With the damping part it rises to 10 metres and stays. Without it, it swings above and below 10 again and again.](images/uav-ex5.svg)

## How long, and how far?
<!-- bite: 9cf0882a-267e-4bb5-9183-355b228bf27e -->

A battery holds energy, and the motors drink it:

$$t = \dfrac{E}{P}$$

- $E$ is the energy that we allow ourselves, in watt-hours, and $P$ is the power in watts. Then $t$ is in hours.
- $E$ is volts × amp-hours. But never plan with all of it. Keep at least 20% for a surprise.

And wind is never free. With an airspeed $s$ and a wind $w$, the drone goes at $s + w$ one way and $s - w$ the other way. You would think that the two cancel. They don't, because it spends **more time** on the slow way:

$$t = \dfrac{D}{s + w} + \dfrac{D}{s - w}$$

## Worked example 6: can it come back?
<!-- bite: 29815d88-487f-43ef-8091-1f2d61235dac -->

**What we know:** battery 22.2 V and 5 Ah, 80% allowed, $P = 333$ W; $s = 12$ m/s, $w = 4$ m/s along the way. **What we want:** $t = ?$, and the furthest clinic $D = ?$

$$\begin{aligned}
E &= \text{volts} \times \text{amp-hours} \times \text{part allowed} &&\text{put the values in} \\
E &= 22.2 \times 5 \times 0.8 &&\text{multiply the first two} \\
E &= 111 \times 0.8 &&\text{multiply} \\
E &= \mathbf{88.8 \text{ Wh}}
\end{aligned}$$

$$\begin{aligned}
t &= \dfrac{E}{P} &&\text{put the values in} \\
t &= \dfrac{88.8}{333} &&\text{divide} \\
t &= 0.2667 \text{ hours} &&\text{multiply by 3,600 to get seconds} \\
t &= \mathbf{960 \text{ s}}
\end{aligned}$$

$$\begin{aligned}
t &= \dfrac{D}{s + w} + \dfrac{D}{s - w} &&\text{put the values in} \\
960 &= \dfrac{D}{12 + 4} + \dfrac{D}{12 - 4} &&\text{add in the first} \\
960 &= \dfrac{D}{16} + \dfrac{D}{12 - 4} &&\text{subtract in the second} \\
960 &= \dfrac{D}{16} + \dfrac{D}{8} &&\text{write the second over 16} \\
960 &= \dfrac{D}{16} + \dfrac{2D}{16} &&\text{add} \\
960 &= \dfrac{3D}{16} &&\text{multiply both sides by 16} \\
15{,}360 &= 3D &&\text{divide both sides by 3} \\
\mathbf{5120 \text{ m}} &= D
\end{aligned}$$

With no wind it would be 5,760 m. So a drone that flies out **with** the wind can feel wonderful, and then not come home. Turn back by the battery that the way home needs, not when the battery is half empty.

![The way out at 16 metres a second takes 320 seconds, and the way back at 8 metres a second takes 640 seconds.](images/uav-ex6.svg)

## Flying so that nobody gets hurt
<!-- bite: 7d1517f8-4d35-47bf-897a-fa54bd967076 -->

A propeller cuts, and 2 kg from 50 m is a hammer. So:

- **Decide beforehand** what it does when the radio is lost, GPS is lost, or the battery is low. Usually: hover, then climb, then come home, or land slowly where it is.
- **Draw a fence** in the software round where it may fly. Keep it out of the way of airports and crowds.
- **Test the propellers off first.** Tilt it by hand, and check that the right motors speed up.
- **Ask first.** In Nigeria the civil aviation authority gives the permission to fly, and the office of the National Security Adviser clears the drone. The rules change, so read the present ones before you buy.

**Planning** is the same as for a robot on the ground, with one more direction. The drone needs a path in $x$, $y$ and height that stays away from masts and hills, and a speed that its lean can really give.

## Common pitfalls
<!-- bite: ee96e68e-f601-4a5c-bb5f-ff4171b38477 -->

1. **Dividing the thrust by one rotor.** In a hover each of the four carries only a quarter.
2. **Leaning without more power.** It sinks.
3. **Thinking that thrust grows in step with speed.** It grows with the square.
4. **Thinking that wind cancels** on a trip out and back.
5. **Planning with the whole battery.**
6. **All rotors turning the same way.** The body would spin like a top.

## Check your understanding
<!-- bite: 7d7c7308-93d3-4438-83a7-6f26422179d8 -->

1. <!-- q: mcq id="50884ace" -->
   How does a quadrotor begin to move forward?

   - [ ] Its front rotors pull it forward
   - [x] It leans forward, and its thrust leans with it
   - [ ] It turns its rotors to face forward

   <details><summary>Answer</summary>

   It leans. The rotors are fixed to the body, so the only way to point the thrust forward is to lean the whole body.

   </details>

2. <!-- q: mcq id="d3e875a0" -->
   A rotor turns three times as fast as before. What happens to its thrust?

   - [ ] It is 3 times as big
   - [ ] It is 6 times as big
   - [x] It is 9 times as big

   <details><summary>Answer</summary>

   9 times, because thrust grows with the square of the speed, and 3 squared is 9.

   </details>

3. <!-- q: gap id="f954ec75" answers="six|6;four|4;underactuated" -->
   A drone in the air has ___ freedoms. A quadrotor has only ___ independent commands, so we call it ___.

   <details><summary>Answer</summary>

   Six, four, underactuated.

   </details>

4. <!-- q: mcq id="f1b63725" -->
   Which failure makes a quadrotor fall at once?

   - [ ] It loses GPS
   - [ ] It loses its camera
   - [x] It loses its gyroscope

   <details><summary>Answer</summary>

   The gyroscope. It feeds the fastest loop, the one that stops the drone from turning over. Without GPS it only drifts.

   </details>

5. <!-- q: open id="761bb0df" -->
   Why do two rotors turn clockwise and two turn the other way?

   <details><summary>Answer</summary>

   Each rotor twists the body against its own turning. With two each way the twists cancel, and the body stays still. To turn on purpose, the drone speeds up one pair and slows down the other pair, so the lift stays the same.

   </details>

## Check your understanding: worked problems
<!-- bite: 77d53525-53e9-4cd7-b2aa-9be34ab6ecc5 -->

1. <!-- q: exact id="c6aa0b09" answer="2.943" -->
   A small drone of 1.2 kg hovers on four rotors. What is the thrust of each rotor, in N? Take $g = 9.81$ m/s².

   <details><summary>Answer</summary>

   **What we know:** $m = 1.2$ kg, $g = 9.81$ m/s². **What we want:** $T = ?$

   $$\begin{aligned}
   4T &= m g &&\text{put the values in} \\
   4T &= 1.2 \times 9.81 &&\text{multiply} \\
   4T &= 11.772 &&\text{divide both sides by 4} \\
   T &= \mathbf{2.943 \text{ N}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="0eea6d71" answer="4.19" tolerance="0.01" -->
   A drone of 5 kg has 70 N of thrust at full power. How fast can it accelerate straight up, in m/s²? Take $g = 9.81$ m/s².

   <details><summary>Answer</summary>

   **What we know:** $F = 70$ N, $m = 5$ kg, $g = 9.81$ m/s². **What we want:** $a = ?$

   $$\begin{aligned}
   F - m g &= m a &&\text{put the values in} \\
   70 - 5 \times 9.81 &= 5a &&\text{multiply} \\
   70 - 49.05 &= 5a &&\text{subtract} \\
   20.95 &= 5a &&\text{divide both sides by 5} \\
   \mathbf{4.19 \text{ m/s}^2} &= a
   \end{aligned}$$

   </details>

3. <!-- q: exact id="5bef8317" answer="1.73" tolerance="0.01" -->
   A camera drone leans by $10°$ and keeps its height. What is its sideways acceleration, in m/s²? Take $g = 9.81$ m/s² and $\tan 10° = 0.176$.

   <details><summary>Answer</summary>

   **What we know:** $g = 9.81$ m/s², $\tan\varphi = 0.176$. **What we want:** $a = ?$

   $$\begin{aligned}
   a &= g\tan\varphi &&\text{put the values in} \\
   a &= 9.81 \times 0.176 &&\text{multiply} \\
   a &= \mathbf{1.73 \text{ m/s}^2}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="4377e86e" answer="9.5" -->
   The controller of a quadrotor asks for a lift of 32 N and a roll twist of 0.9 N·m to the right, with no other twist. The arms are 0.3 m long. What is the thrust of the **left** rotor, in N?

   <details><summary>Answer</summary>

   **What we know:** $F = 32$ N, $\tau_r = 0.9$ N·m, $l = 0.3$ m, $\tau_y = 0$. **What we want:** $T_{\text{left}} = ?$

   $$\begin{aligned}
   T_{\text{left}} &= \dfrac{F}{4} + \dfrac{\tau_r}{2l} &&\text{put the values in} \\
   T_{\text{left}} &= \dfrac{32}{4} + \dfrac{0.9}{2 \times 0.3} &&\text{divide the first} \\
   T_{\text{left}} &= 8 + \dfrac{0.9}{2 \times 0.3} &&\text{multiply below} \\
   T_{\text{left}} &= 8 + \dfrac{0.9}{0.6} &&\text{divide} \\
   T_{\text{left}} &= 8 + 1.5 &&\text{add} \\
   T_{\text{left}} &= \mathbf{9.5 \text{ N}}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="e4d92983" answer="4000" -->
   A drone has 500 s of flying time that it is allowed to use. It flies at 18 m/s through the air. The wind blows at 6 m/s along its way, and it must go out and come back. How far away may the clinic be, in metres?

   <details><summary>Answer</summary>

   **What we know:** $t = 500$ s, $s = 18$ m/s, $w = 6$ m/s. **What we want:** $D = ?$

   $$\begin{aligned}
   t &= \dfrac{D}{s + w} + \dfrac{D}{s - w} &&\text{put the values in} \\
   500 &= \dfrac{D}{18 + 6} + \dfrac{D}{18 - 6} &&\text{add in the first} \\
   500 &= \dfrac{D}{24} + \dfrac{D}{18 - 6} &&\text{subtract in the second} \\
   500 &= \dfrac{D}{24} + \dfrac{D}{12} &&\text{write the second over 24} \\
   500 &= \dfrac{D}{24} + \dfrac{2D}{24} &&\text{add} \\
   500 &= \dfrac{3D}{24} &&\text{multiply both sides by 24} \\
   12{,}000 &= 3D &&\text{divide both sides by 3} \\
   \mathbf{4000 \text{ m}} &= D
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 5414cefa-b10b-4bc5-ac91-ccdff9f2edf8 -->

1. <!-- card: id="5b6b3ebc" --> What is a UAV?

   <details><summary>Answer</summary>

   An aircraft that flies without a pilot on board, controlled from the ground, by its own computer, or by both.

   </details>

2. <!-- card: id="50840436" --> What is true about the thrusts in a hover?

   <details><summary>Answer</summary>

   They add up to the weight. With four rotors, $4T = m g$.

   </details>

3. <!-- card: id="12b28077" --> How is a rotor's thrust linked to its speed?

   <details><summary>Answer</summary>

   $T = k\,\omega^2$. Twice the speed gives four times the thrust.

   </details>

4. <!-- card: id="c91be5a0" --> How fast does a leaning drone accelerate sideways?

   <details><summary>Answer</summary>

   $a = g\tan\varphi$, whatever its mass, if it keeps its height.

   </details>

5. <!-- card: id="dd6d4762" --> What is motor mixing?

   <details><summary>Answer</summary>

   Turning the commands (lift, roll, pitch and yaw) into a thrust for each motor.

   </details>

6. <!-- card: id="51bebcf6" --> What are the loops of a drone, from the slowest to the fastest?

   <details><summary>Answer</summary>

   Position, attitude, rate. Then the mixing sends the result to the motors.

   </details>

## Practice — independent task
<!-- bite: 148c6f01-932c-4ccf-bb6f-ae7b912c707c -->

You don't need a drone for this. You need its page in a shop, and a calculator.

1. Find a small camera drone online. Write down its mass, its battery (volts and amp-hours) and the flight time that the shop promises.
2. Work out the thrust of each rotor in a hover.
3. Work out the energy of the battery, and then the power that the promised flight time means.
4. Now use only 80% of the battery, with a wind of 5 m/s. How far away may you send it?

**Done when:** you have the four numbers with their units, and one sentence that says how much smaller your distance is than the one in the advert.

## Before moving on
<!-- bite: 0ba08f8e-dfbd-47ec-9444-9a0de0b8f40a -->

You are done when you can, with the lesson closed:

- [ ] Say which rotors speed up for each of the four movements.
- [ ] Find the thrust and the speed of a rotor in a hover.
- [ ] Say what a payload and a lean cost.
- [ ] Mix four commands into four thrusts, and check the sum.
- [ ] Plan a trip that comes back, with wind.

One drone can bring blood to one clinic. What if there are 200 hectares to search, and only one hour? **Next:** [[robotics/24-swarm-robotics|Swarm Robotics]], many simple robots instead of one clever one.

## Related
<!-- bite: 322dea33-011e-4959-9769-72bb4d07c6ac -->

- [[control-theory/32-pid-control-1|PID Control]]: the rule inside each of the loops
- [[robotics/13-motion-planning|Motion Planning]]: finding a way between the masts
- [[robotics/17-safety-and-real-time|Safety and Real-Time]]: deciding what a robot does when something fails

## About this lesson
<!-- bite: 7262f042-6cc2-4a36-b1be-b71e81722220 -->

**Level:** Intermediate. **Covers:** kinds of drones, the four movements of a quadrotor, thrust in a hover and in a climb, payload, leaning, motor mixing, the nested loops, height control, energy, range with wind, and safe flying. Part of the LAG-SSG 561 (Advanced Robotic Systems) outline in the [[unilag-ccmas-systems-engineering/index|UNILAG CCMAS Systems Engineering]] course guide. The blood drone and its numbers are made up. Air drag is left out, so real drones lean a little even at a steady speed. The loop speeds are typical ones, and each autopilot has its own. Every worked number is checked, and every picture drawn, by `scripts/diagrams/drones.py`.
