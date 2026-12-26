---
id: 7888ae48-47ef-415f-869f-94f04dcfdf01
---

# Human Operator Dynamics

**When a person steers a robot, the slowest part of the loop is often the person.**

## Before you start
<!-- bite: 224f1eba-fed5-4765-8dd0-cda11a05f720 -->

- You know how a robot's joint is driven by loops inside loops: [[robotics/11-robot-control|Robot Control]].
- You know the crossover frequency and the phase margin: [[control-theory/45-frequency-response-3|Loop Shaping, Bandwidth and Margins]].
- You have met a virtual spring and damper: the part on force and impedance control in [[robotics/09-dynamics|Dynamics]].

**After this lesson you will be able to:**

1. Draw a control loop with a person in it, and say what is inside the person's block.
2. Use the crossover model to find the margin of a person and a machine together.
3. Work out how much a slow network costs, and how slowly the operator must then steer.
4. Model an arm as a mass, a spring and a damper, and predict how long a reach takes.

## What human operator dynamics is
<!-- bite: 0dca229e-d88d-44bc-92d2-376fa99af8eb -->

Up to now, a computer closed every loop. But a robot that inspects the inside of an oil pipe is steered by Ngozi, who sits in an office with a joystick and a screen. She sees the robot drift to the left, and pushes the stick to the right. She is measuring, comparing and correcting. She is the controller.

So can we write her down as a transfer function? It sounds rude, but yes, and it is very useful. Then we can tell, before anybody drives, whether the robot will be easy to steer or impossible.

> **Human operator dynamics is the study of how a person's actions follow from what they see and feel while they control a machine, written as a mathematical model, so that the person can be treated as one part of the control loop.**

Don't worry, nobody is putting equations on her soul. We model only one thing: the stick against the screen, while she is steering. The words:

1. **Operator**: the person who controls the machine.
2. **Dynamics**: here it means how the response unfolds in time. How late is it? How fast? How strong?

![A loop with a person in it. The screen shows the error to the operator, the operator moves the stick, the robot moves, and the camera sends its place back to the screen.](images/ho-loop.svg)

## Think of it like this
<!-- bite: afe6c9cf-9136-42c6-9130-2001151f0011 -->

You are in a strange bathroom, and the heater is far from the shower. The water is cold, so you turn the hot tap. Nothing. You turn it more. Still nothing. Then suddenly the water is boiling, and you jump out and turn it all the way back. Now you wait for the ice.

Your hand was fine, and so was the tap. The **delay** made you overdo it. The cure is not to be stronger or cleverer. It is to turn the tap a little, and wait.

Where it stops matching: after a week with that shower, you know it, and you turn the tap once to the right place. A person learns and looks ahead. Our simple model doesn't.

## Terms used in human operator dynamics
<!-- bite: 252aad8f-cbf0-481a-8e24-ebef992eddfb -->

1. **Reaction delay**: This is also called the **effective time delay**, and written $\tau$. It is the time from seeing something to moving the hand. For steering it is about 0.2 s.
2. **Crossover frequency**: This is also written $\omega_c$. It says how quickly the person and the machine together correct an error.
3. **Teleoperation**: This is controlling a robot from far away.
4. **Leader and follower**: The leader is the device in the operator's hand, and the follower is the robot that copies it. Older books say **master** and **slave**.
5. **Impedance**: This is how strongly something pushes back when you move it.
6. **Remnant**: This is the part of a person's movement that no model explains.

## What is inside the person?
<!-- bite: f0d499c4-cd97-4941-8ab4-153560855e2c -->

From many tests with pilots and drivers, a person who is steering looks like this:

$$H(s) = K_h\,\dfrac{1 + T_L s}{1 + T_I s}\,e^{-\tau s}$$

| Part | What it means | Can she change it? |
| :-- | :-- | :-- |
| $K_h$ | how hard she reacts to an error | yes |
| $1 + T_L s$ | she looks ahead: "it is still moving, so I must stop pushing now" | yes, but it is tiring |
| $1 + T_I s$ | she smooths, and ignores the small quick shakes | yes |
| $e^{-\tau s}$ | she reacts late, by $\tau$ seconds | hardly |

You know the first three from [[control-theory/117-compensator-design|compensators]]. The person is a compensator that tunes itself. The last part, $e^{-\tau s}$, only means "the same thing, $\tau$ seconds later". It doesn't change the gain at all. It only takes away phase.

## People change to suit the machine
<!-- bite: 3e30752b-35b3-4b2d-af69-93f06bb95d14 -->

Give the same person three different machines, and three different people seem to be steering:

| The machine | The person does | How it feels |
| :-- | :-- | :-- |
| The stick sets the **place**: $G = K$ | smooths | easy |
| The stick sets the **speed**: $G = \dfrac{K}{s}$ | only reacts to the error | easy and natural |
| The stick sets the **push**: $G = \dfrac{K}{s^2}$ | must look ahead all the time | hard work, many mistakes |

But the person and the machine **together** come out almost the same each time, near the crossover:

$$H(s)\,G(s) = \dfrac{\omega_c}{s}\,e^{-\tau s}$$

This is called the **crossover model**. It says that a person does whatever the machine needs, so that the whole loop acts like one simple integrator with a delay.

So design the machine to be like the middle row. Let the stick set a speed, and let the inner loops of the robot deal with mass and friction. Then the person has nothing left to do but steer.

![Three step pictures, one for each machine. The stick is held to one side. The place machine jumps and stays, the speed machine moves in a straight line, and the push machine moves faster and faster.](images/ho-machines.svg)

## The margin on one page
<!-- bite: a4cc777f-0840-432a-88aa-30f93c03dc14 -->

1. Add up the delays: $\tau = $ person $+$ network $+$ camera $+$ computer.
2. The integrator takes 90° of the 180°. The delay takes $\omega_c\,\tau$ radians, which is $\omega_c\,\tau \times 57.3°$.
3. What is left is the phase margin:

$$PM = 90° - \omega_c\,\tau \times 57.3°$$

4. **Read it.** 45° or more is comfortable. Under 30° the robot swings. At 0° or below, the operator and the robot shake each other, and it gets worse with every swing.

**Traps:**

- Every delay goes into $\tau$, there **and** back.
- An operator who tries harder raises $\omega_c$, and that makes the margin **smaller**.

## Worked example 1: Ngozi beside the robot
<!-- bite: 2d83a00d-68ba-44ba-9167-fae7cd54dc7b -->

First she steers with the robot in front of her.

**What we know:** $\omega_c = 3$ rad/s, $\tau = 0.2$ s. **What we want:** $PM = ?$

$$\begin{aligned}
PM &= 90° - \omega_c\,\tau \times 57.3° &&\text{put the values in} \\
PM &= 90° - 3 \times 0.2 \times 57.3° &&\text{multiply 3 by 0.2} \\
PM &= 90° - 0.6 \times 57.3° &&\text{multiply} \\
PM &= 90° - 34.4° &&\text{subtract} \\
PM &= \mathbf{55.6°}
\end{aligned}$$

That is comfortable. The robot passes its target by about 13% and settles in under a second.

## Worked example 2: the same Ngozi, on a slow network
<!-- bite: 4ee8dd73-a553-4bcf-a861-c95c1f4cc1d0 -->

Now the robot is in a pipe far away. The picture and the command together take 0.3 s more. She steers as she always did.

**What we know:** $\omega_c = 3$ rad/s, her 0.2 s and the network's 0.3 s make $\tau = 0.5$ s. **What we want:** $PM = ?$, and the $\omega_c$ that gives a margin of 45° $= ?$

$$\begin{aligned}
PM &= 90° - \omega_c\,\tau \times 57.3° &&\text{put the values in} \\
PM &= 90° - 3 \times 0.5 \times 57.3° &&\text{multiply 3 by 0.5} \\
PM &= 90° - 1.5 \times 57.3° &&\text{multiply} \\
PM &= 90° - 86° &&\text{subtract} \\
PM &= \mathbf{4°}
\end{aligned}$$

Almost nothing is left. How gently must she steer to get 45° back?

$$\begin{aligned}
PM &= 90° - \omega_c\,\tau \times 57.3° &&\text{put the values in} \\
45° &= 90° - \omega_c \times 0.5 \times 57.3° &&\text{multiply 0.5 by 57.3°} \\
45° &= 90° - \omega_c \times 28.65° &&\text{add $\omega_c \times 28.65°$ to both sides} \\
45° + \omega_c \times 28.65° &= 90° &&\text{take 45° from both sides} \\
\omega_c \times 28.65° &= 45° &&\text{divide both sides by 28.65°} \\
\omega_c &= \mathbf{1.57 \text{ rad/s}}
\end{aligned}$$

She must correct about half as fast as before. That isn't because she is worse. It is the network.

**Your turn.** The network improves, and the total delay is now 0.35 s. What is the margin at $\omega_c = 2$ rad/s?

<details><summary>Check</summary>

$$\begin{aligned}
PM &= 90° - \omega_c\,\tau \times 57.3° &&\text{put the values in} \\
PM &= 90° - 2 \times 0.35 \times 57.3° &&\text{multiply 2 by 0.35} \\
PM &= 90° - 0.7 \times 57.3° &&\text{multiply} \\
PM &= 90° - 40.1° &&\text{subtract} \\
PM &= \mathbf{49.9°}
\end{aligned}$$

</details>

## Seeing the three drives
<!-- bite: 0b04583b-b1ae-4118-9279-2a446aafd3ef -->

![Three responses to a step. With a delay of 0.2 seconds the robot settles in under a second. With 0.5 seconds and the same steering it swings from 0 to 2 again and again. With 0.5 seconds and gentle steering it passes by 29 percent and settles in 3 seconds.](images/ho-steps.svg)

The red line is not a bad driver. It is the shower. She sees the robot half a second ago, so she keeps pushing after it has already arrived.

Pilots have a name for this. When the pilot and the aircraft shake each other like this, it is called a **pilot-induced oscillation**, and the first advice is to let go of the stick.

## Worked example 3: the robot gets heavier
<!-- bite: 781f4b1e-dc1c-456d-a77b-1faf1bf8ab81 -->

The crossover model says that a person changes their own gain to keep $\omega_c$ the same. For a machine $G = \dfrac{K}{s}$ this means $\omega_c = K_h K$.

**What we know:** $\omega_c = 3$ rad/s; the machine's gain is $K = 4$, and with a load it falls to $K = 2$. **What we want:** $K_h = ?$ in each case

$$\begin{aligned}
\omega_c &= K_h K &&\text{put the values in} \\
3 &= K_h \times 4 &&\text{divide both sides by 4} \\
\mathbf{0.75} &= K_h
\end{aligned}$$

$$\begin{aligned}
\omega_c &= K_h K &&\text{put the values in} \\
3 &= K_h \times 2 &&\text{divide both sides by 2} \\
\mathbf{1.5} &= K_h
\end{aligned}$$

She pushes the stick twice as far for the same error, and after a minute she doesn't even notice. A fixed controller would just have become slow. This is what people are good at, and it is the reason we still keep them in the loop.

## The same loop in code
<!-- bite: 6fb35594-70a4-4f4d-8c79-270286e8058d -->

Save this as `steer.py`, and run it with `python3 steer.py`:

```python
def drive(wc, delay, dt=0.01):
    past = [0.0] * (round(delay / dt) + 1)       # what the operator still has to see
    y, path = 0.0, []
    for _ in range(1001):
        path.append(y)
        seen = past.pop(0)
        y += wc * (1 - seen) * dt                # the target is 1
        past.append(y)
    return path


for wc, delay in ((3, 0.2), (3, 0.5), (1.57, 0.5)):
    path = drive(wc, delay)
    print(f"wc {wc}, delay {delay}: passes by {100 * (max(path) - 1):.0f}%")
```

It should print:

```text
wc 3, delay 0.2: passes by 13%
wc 3, delay 0.5: passes by 102%
wc 1.57, delay 0.5: passes by 29%
```

Try a delay of 0.55 s with $\omega_c = 3$. The margin is now below zero, and each swing is bigger than the last.

## The arm that holds the stick
<!-- bite: 207a38a9-6965-4c1a-ba4c-64816203605a -->

The person is not only eyes and a brain. The arm itself has a mass, and it pushes back like a spring and a damper. If a robot pushes the hand, or shakes the stick, this is what it feels:

$$F = M\ddot x + B\dot x + Kx$$

- $M$ is the mass that moves, $B$ is the damping, and $K$ is the stiffness.

It is the same equation as the virtual spring in impedance control. There we chose the numbers. Here the person chooses them, by gripping harder or softer.

From the time response lessons, such a system swings at $\omega_n$ with the damping ratio $\zeta$:

$$\omega_n = \sqrt{\dfrac{K}{M}}, \qquad \zeta = \dfrac{B}{2\sqrt{KM}}$$

![An arm drawn as a mass on a wall, with a spring K and a damper B between them. A force F pushes the mass.](images/ho-arm.svg)

## Worked example 4: a relaxed grip and a tight one
<!-- bite: d023ab62-acbd-4e8d-81ee-21c4c6aae6ce -->

**What we know:** the hand and forearm move like $M = 1$ kg. Relaxed: $K = 100$ N/m, $B = 12$ N·s/m. Tight: $K = 900$ N/m. The robot pushes with 9 N. **What we want:** relaxed $\omega_n = ?$ and $\zeta = ?$; how far each hand moves $= ?$

$$\begin{aligned}
\omega_n &= \sqrt{\dfrac{K}{M}} &&\text{put the values in} \\
\omega_n &= \sqrt{\dfrac{100}{1}} &&\text{divide} \\
\omega_n &= \sqrt{100} &&\text{take the square root} \\
\omega_n &= \mathbf{10 \text{ rad/s}}
\end{aligned}$$

$$\begin{aligned}
\zeta &= \dfrac{B}{2\sqrt{KM}} &&\text{put the values in} \\
\zeta &= \dfrac{12}{2\sqrt{100 \times 1}} &&\text{multiply under the root} \\
\zeta &= \dfrac{12}{2\sqrt{100}} &&\text{take the square root} \\
\zeta &= \dfrac{12}{2 \times 10} &&\text{multiply below} \\
\zeta &= \dfrac{12}{20} &&\text{divide} \\
\zeta &= \mathbf{0.6}
\end{aligned}$$

When the hand has come to rest, only the spring is left, so $F = Kx$. Relaxed:

$$\begin{aligned}
x &= \dfrac{F}{K} &&\text{put the values in} \\
x &= \dfrac{9}{100} &&\text{divide} \\
x &= \mathbf{0.09 \text{ m}}
\end{aligned}$$

Tight:

$$\begin{aligned}
x &= \dfrac{F}{K} &&\text{put the values in} \\
x &= \dfrac{9}{900} &&\text{divide} \\
x &= \mathbf{0.01 \text{ m}}
\end{aligned}$$

The same push moves a relaxed hand 9 cm and a tight one only 1 cm. So a robot that works with people must be steady with **both** hands, the soft one and the stiff one. A robot tuned with one calm engineer can start to shake when a nervous beginner grips it.

## How long does a reach take?
<!-- bite: 75456e90-72d1-4745-b2fc-e7cd60f66cf8 -->

Ngozi must also put the gripper on a valve. A far target takes longer, and so does a small one. **Fitts's law** says by how much:

$$MT = a + b\,\log_2\left(\dfrac{2D}{W}\right)$$

- $MT$ is the movement time, $D$ is the distance, and $W$ is the width of the target.
- $a$ and $b$ are found by testing the person with the device.
- $\log_2$ asks "2 to what power?" So $\log_2 16 = 4$, because $2^4 = 16$. This part is called the **index of difficulty**, in bits.

![A hand moves a distance D to a target of width W. Below, the time grows by the same step each time the difficulty goes up by one bit.](images/ho-fitts.svg)

## Worked example 5: a valve and a small switch
<!-- bite: b94e77c9-42ab-49df-9643-04790f6f9abb -->

**What we know:** $a = 0.1$ s, $b = 0.15$ s a bit, $D = 160$ mm. The valve is 20 mm wide, and the switch is 10 mm wide. **What we want:** $MT = ?$ for each

**The valve:**

$$\begin{aligned}
MT &= a + b\,\log_2\left(\dfrac{2D}{W}\right) &&\text{put the values in} \\
MT &= 0.1 + 0.15\,\log_2\left(\dfrac{2 \times 160}{20}\right) &&\text{multiply on top} \\
MT &= 0.1 + 0.15\,\log_2\left(\dfrac{320}{20}\right) &&\text{divide} \\
MT &= 0.1 + 0.15\,\log_2 16 &&\text{find the power of 2} \\
MT &= 0.1 + 0.15 \times 4 &&\text{multiply} \\
MT &= 0.1 + 0.6 &&\text{add} \\
MT &= \mathbf{0.7 \text{ s}}
\end{aligned}$$

**The switch:**

$$\begin{aligned}
MT &= a + b\,\log_2\left(\dfrac{2D}{W}\right) &&\text{put the values in} \\
MT &= 0.1 + 0.15\,\log_2\left(\dfrac{2 \times 160}{10}\right) &&\text{multiply on top} \\
MT &= 0.1 + 0.15\,\log_2\left(\dfrac{320}{10}\right) &&\text{divide} \\
MT &= 0.1 + 0.15\,\log_2 32 &&\text{find the power of 2} \\
MT &= 0.1 + 0.15 \times 5 &&\text{multiply} \\
MT &= 0.1 + 0.75 &&\text{add} \\
MT &= \mathbf{0.85 \text{ s}}
\end{aligned}$$

Half the width costs one more bit, and so does twice the distance. On a control panel, make the emergency button big and near.

## Helping the operator
<!-- bite: 2f151475-c5cb-4ca6-bf51-ef26f6988c8c -->

Once you see the person as a part of the loop, you can design for them:

1. **Cut the delay first.** Every tenth of a second counts.
2. **Move and wait.** With a long delay, make a small move, stop, look, and move again. It is slow, but always stable. People do it without being told.
3. **Show the future.** A **predictive display** draws a ghost of the robot where it will be when the command arrives.
4. **Share the work.** The operator points, and the robot keeps away from walls by itself. This is called **shared control**.
5. **Scale the movement.** In surgery, 10 mm of the hand becomes 2 mm of the tool, and the natural shaking of the hand (about 8 to 12 times a second) is filtered out.
6. **Let them feel.** Sending the contact force back to the hand is called **force feedback**. It helps greatly, but with a delay in the loop it can make the hand and the robot shake each other, so it is damped or turned down.

## What the model leaves out
<!-- bite: 1693215c-a651-410b-abaf-5f6be17b7e26 -->

- **People are noisy.** Part of every movement is the remnant, which follows no equation.
- **People get tired and bored.** After an hour, $\tau$ grows, and small errors are ignored.
- **People learn.** On a road that they know, they act before the error appears. That is feedforward, and it has no delay at all.
- **People differ.** Test with many operators, beginners too, and not only with the engineer who built the machine.

So the crossover model is for one job: a person following a target that they can't predict. For that job it is surprisingly good.

## Common pitfalls
<!-- bite: 2dbe6f64-7667-43cd-affd-e1976c72b11b -->

1. **Forgetting one half of the delay.** The command goes out **and** the picture comes back.
2. **Telling the operator to react faster.** With a delay that makes the swinging worse.
3. **Giving the stick control of the push.** People are poor at steering a double integrator. Close an inner speed loop first.
4. **Using degrees for $\omega_c\,\tau$.** It is in radians. Multiply by 57.3 to get degrees.
5. **Testing with one person.** You then have a robot for one person.

## Check your understanding
<!-- bite: 1c060e4e-deb2-4f0f-adab-ced8aec49690 -->

1. <!-- q: mcq id="fa4eb105" -->
   A stick can set a robot's place, its speed or its push. Which one is the hardest for a person to steer?

   - [ ] The place
   - [ ] The speed
   - [x] The push

   <details><summary>Answer</summary>

   The push. The robot goes on moving after the push stops, so the person must look ahead all the time.

   </details>

2. <!-- q: gap id="120e37d2" answers="delay;phase" -->
   In the person's transfer function, $e^{-\tau s}$ is the reaction ___. It leaves the gain alone and takes away ___.

   <details><summary>Answer</summary>

   Delay, phase.

   </details>

3. <!-- q: mcq id="8164c0fe" -->
   A drone pilot flies through a slow video link, and the drone begins to swing. What should the pilot do?

   - [ ] Correct harder and faster
   - [x] Correct more gently and more slowly
   - [ ] Nothing can help, because the delay is in the network

   <details><summary>Answer</summary>

   More gently. A lower crossover frequency loses less phase to the same delay, so some margin comes back.

   </details>

4. <!-- q: mcq id="61430d63" -->
   What does the crossover model say?

   - [ ] Every person has the same gain on every machine
   - [x] A person adapts so that the person and the machine together act like an integrator with a delay
   - [ ] A person has no delay after enough practice

   <details><summary>Answer</summary>

   The person changes to suit the machine, and the pair comes out almost the same.

   </details>

5. <!-- q: open id="821d7691" -->
   Why must a robot that is held by hand be tested with both a loose grip and a tight grip?

   <details><summary>Answer</summary>

   The arm is part of the loop, and the grip changes its stiffness and damping many times over. A loop that is steady with a soft arm can shake with a stiff one. Both must be safe, because we don't choose how the user grips.

   </details>

## Check your understanding: worked problems
<!-- bite: 072f2a51-9cc1-4519-a9a2-9a704a08ab0f -->

1. <!-- q: exact id="cb0baf1b" answer="55.6" sigfigs="3" -->
   An operator steers with $\omega_c = 2$ rad/s and a total delay of 0.3 s. Find the phase margin in degrees. One radian is 57.3°.

   <details><summary>Answer</summary>

   **What we know:** $\omega_c = 2$ rad/s, $\tau = 0.3$ s. **What we want:** $PM = ?$

   $$\begin{aligned}
   PM &= 90° - \omega_c\,\tau \times 57.3° &&\text{put the values in} \\
   PM &= 90° - 2 \times 0.3 \times 57.3° &&\text{multiply 2 by 0.3} \\
   PM &= 90° - 0.6 \times 57.3° &&\text{multiply} \\
   PM &= 90° - 34.4° &&\text{subtract} \\
   PM &= \mathbf{55.6°}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="4a9bd8d8" answer="0.8" -->
   A person keeps $\omega_c = 4$ rad/s with a machine $G = \dfrac{5}{s}$. What is the person's gain $K_h$?

   <details><summary>Answer</summary>

   **What we know:** $\omega_c = 4$ rad/s, $K = 5$. **What we want:** $K_h = ?$

   $$\begin{aligned}
   \omega_c &= K_h K &&\text{put the values in} \\
   4 &= K_h \times 5 &&\text{divide both sides by 5} \\
   \mathbf{0.8} &= K_h
   \end{aligned}$$

   </details>

3. <!-- q: exact id="00e2e621" answer="0.6" -->
   A hand moves 100 mm to a button 25 mm wide. For this device $a = 0$ and $b = 0.2$ s a bit. How long does it take, in seconds, by Fitts's law?

   <details><summary>Answer</summary>

   **What we know:** $D = 100$ mm, $W = 25$ mm, $a = 0$, $b = 0.2$ s. **What we want:** $MT = ?$

   $$\begin{aligned}
   MT &= a + b\,\log_2\left(\dfrac{2D}{W}\right) &&\text{put the values in} \\
   MT &= 0 + 0.2\,\log_2\left(\dfrac{2 \times 100}{25}\right) &&\text{multiply on top} \\
   MT &= 0 + 0.2\,\log_2\left(\dfrac{200}{25}\right) &&\text{divide} \\
   MT &= 0 + 0.2\,\log_2 8 &&\text{find the power of 2} \\
   MT &= 0 + 0.2 \times 3 &&\text{multiply} \\
   MT &= 0 + 0.6 &&\text{add} \\
   MT &= \mathbf{0.6 \text{ s}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="77505fce" answer="0.02" -->
   An arm has a stiffness of 250 N/m. A robot pushes the hand with a steady 5 N. How far does the hand move, in metres?

   <details><summary>Answer</summary>

   **What we know:** $K = 250$ N/m, $F = 5$ N. **What we want:** $x = ?$

   $$\begin{aligned}
   x &= \dfrac{F}{K} &&\text{put the values in} \\
   x &= \dfrac{5}{250} &&\text{divide} \\
   x &= \mathbf{0.02 \text{ m}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 4c7ea997-656a-4e62-afb1-7c99cf2fdf8a -->

1. <!-- card: id="2174d848" --> What is human operator dynamics?

   <details><summary>Answer</summary>

   The study of how a person's actions follow from what they see and feel while controlling a machine, written as a model so that the person can be treated as part of the loop.

   </details>

2. <!-- card: id="56398e3f" --> Write the crossover model.

   <details><summary>Answer</summary>

   $H(s)\,G(s) = \dfrac{\omega_c}{s}\,e^{-\tau s}$, near the crossover.

   </details>

3. <!-- card: id="668ea34b" --> What phase margin does a person with a delay $\tau$ have?

   <details><summary>Answer</summary>

   $PM = 90° - \omega_c\,\tau \times 57.3°$.

   </details>

4. <!-- card: id="07db04bf" --> State Fitts's law in words.

   <details><summary>Answer</summary>

   A reach takes longer when the target is far or small, and each doubling of $\dfrac{2D}{W}$ adds the same extra time.

   </details>

5. <!-- card: id="0770f0e0" --> Give three ways to help an operator who has a long delay.

   <details><summary>Answer</summary>

   Move and wait, a predictive display, and shared control.

   </details>

## Practice — independent task
<!-- bite: 01d200ad-b561-4d34-b561-777aa02d4582 -->

Measure yourself. You need a ruler of 30 cm and a friend.

1. Your friend holds the ruler from the top, with its zero between your open fingers, and lets go without a warning. Catch it, and read the distance $d$ in metres. Do it ten times.
2. Your reaction time is $\tau = \sqrt{\dfrac{2d}{g}}$, with $g = 9.81$ m/s². Use the mean of your ten catches.
3. Find the biggest $\omega_c$ that leaves you 45° of margin when you steer something beside you.
4. Do it again for a video link that adds 0.4 s.

**Done when:** you have your own $\tau$, two values of $\omega_c$, and one sentence that tells a new operator how to steer over that link.

## Before moving on
<!-- bite: 65ad0a47-6769-4cac-9d57-27362ff92e3e -->

You are done when you can, with the lesson closed:

- [ ] Draw the loop with the operator in it, and name the four parts of the person's block.
- [ ] Find a margin from $\omega_c$ and a total delay, and turn it round to find a safe $\omega_c$.
- [ ] Explain why trying harder can make things worse.
- [ ] Use Fitts's law, and say what a tight grip does.

Ngozi chose every turn of the robot by herself. Can the robot find a way through the pipe on its own, and only ask her when it is stuck? **Next:** [[robotics/13-motion-planning|Motion Planning]], which finds a path that hits nothing.

## Related
<!-- bite: bf7e9cf7-05df-46c8-a65f-7682fc8d36e3 -->

- [[control-theory/52-nyquist-4|Nyquist 4]]: the delay margin, for a loop without a person
- [[robotics/25-human-robot-interaction|Human-Robot Interaction]]: shared control, touch and motion capture

## About this lesson
<!-- bite: 9de3694c-933c-4c38-97be-6d5dd214d9ad -->

- **Not run yet:** `steer.py` hasn't been run, so its output here is what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".

**Level:** Intermediate. **Covers:** the person as a transfer function, the crossover model, delays in teleoperation, the arm's impedance, Fitts's law, and ways to help an operator. Part of the SSG 527 (Control of Robots and Human Arms) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. The crossover model is from the work of Duane McRuer and his colleagues with pilots in the 1960s, and Fitts's law is from Paul Fitts, 1954. The operator's numbers are typical, rounded ones. Every worked number is checked, and every picture drawn, by `scripts/diagrams/human_operator.py`.
