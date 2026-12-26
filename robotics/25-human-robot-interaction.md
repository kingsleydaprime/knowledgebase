---
id: 10f35342-1928-45d0-9b2e-0dd4a3258681
---

# Human-Robot Interaction

**Two people can carry a table through a door without saying one word, because each of them feels what the other wants.**

## Before you start
<!-- bite: 5be34874-ed90-4677-8199-648396618ef0 -->

- You know how a person behaves inside a control loop: [[robotics/12-human-operator-dynamics|Human Operator Dynamics]].
- You know the four ways of keeping people safe near a robot: [[robotics/17-safety-and-real-time|Safety and Real-Time]].
- You know the bones and joints of the arm: [[biomechanics/08-the-human-arm|The Human Arm]].
- It helps to know how a robot sees: [[robotics/21-robot-vision-and-visual-servoing|Robot Vision and Visual Servoing]].

**After this lesson you will be able to:**

1. Work out how far a robot must stay from a person, and how fast it may move if they can touch.
2. Mix a person's command with a robot's, and see when mixing is dangerous.
3. Find the force of a wall that isn't there, and how stiff it may be.
4. Turn three dots on an arm into a joint angle.

## What human-robot interaction is
<!-- bite: 3a2c75d1-be3c-4429-b557-650ea9ce6904 -->

For fifty years the rule was simple: the robot is inside the fence, and the people are outside. But Amina makes shoes in Aba. A robot can press a sole with the same force a thousand times. It can't feel that this piece of leather is a little too soft, and she can. The best shoe needs both of them, at one table. So how do they work together without fear and without injury?

> **Human-robot interaction, or HRI, is the study and design of robots that work with, for or near people: how the two share space, share control, and pass information to each other.**

Look at the three things that are shared, because they are the plan of this lesson:

1. **Space**: how close, and how fast?
2. **Control**: when they disagree, who wins?
3. **Information**: how does the person feel what the robot feels (**haptics**), and how does the robot know what the person does (**motion capture**)?

![Amina and a robot arm at one table with a shoe between them. Arrows between them are marked space, control and information.](images/hri-three.svg)

## Think of it like this
<!-- bite: 10f07f4c-d8bf-48fa-9099-b62a0d85d271 -->

You are teaching a child to ride a bicycle. You run beside it with one hand on the seat. When the child rides well, your hand does nothing. When the bicycle leans, you push a little. When a car comes, you hold it hard, whatever the child wants. And through the seat you feel every wobble before you see it.

That hand is shared control, and what it feels is haptic feedback.

Where it stops matching: you love the child, and you understand roads. A robot has only the rules that we gave it. If we forgot the car, then it has never heard of cars.

## Terms used in human-robot interaction
<!-- bite: e7d0cee8-e5b2-442e-89e2-613c2f62dbb6 -->

1. **Cobot**: This is short for **collaborative robot**. It is a robot made to work beside people, with limited force and round corners.
2. **Shared control**: The person and the computer steer the same robot at the same time.
3. **Haptic**: This means "about touch". A haptic device pushes back on your hand.
4. **Motion capture**: This is also called **mocap**. It is measuring how a body moves, many times a second.
5. **Intent**: This is what the person is about to do.
6. **Autonomy**: This is how much the robot decides by itself.

## How close is close?
<!-- bite: 590ee8f6-dc7d-4e9e-bada-4fd89aeace53 -->

| Level | What happens | Example |
| :-- | :-- | :-- |
| **Fenced** | they never meet | a welding cell |
| **Coexistence** | near each other, each with their own work | a robot that carries boxes past the desks |
| **Cooperation** | the same table, one after the other | the robot puts down a sole, and Amina picks it up |
| **Collaboration** | the same piece, at the same time | the robot holds the shoe while she stitches it |

Each step down needs more from the robot: first eyes, then soft contact, and in the end some idea of what she will do next. Don't go lower than the job needs. For cooperation, a line on the table and a good sensor are often enough.

## Keeping apart: the protective distance
<!-- bite: 5bdc3553-b5f9-41a5-870d-3e1ccef4ad52 -->

A scanner sees Amina walk towards the arm. The robot needs a moment to notice, and another to stop, and all that time she keeps walking. So it must start to stop while she is still far away:

$$S = v_h\,(T_r + T_s) + v_r T_r + B + C$$

- $v_h$ is how fast she walks. Take 1.6 m/s, unless you measured it.
- $T_r$ is the time to notice, and $T_s$ is the time to stop.
- $v_r$ is the robot's speed towards her. While it is still noticing, it doesn't slow down.
- $B$ is how far the robot moves while it brakes.
- $C$ is extra, for what the scanner can't see well, such as a hand stretched out.

If she comes nearer than $S$, the robot stops. This is **speed and separation monitoring**, and $S$ is the **protective separation distance**.

![A person on the left and a robot on the right. The distance between them is divided into her walk of 0.64 metres, the robot's 0.05 and 0.08, and the extra 0.10, which add to 0.87.](images/hri-distance.svg)

## Worked example 1: how far must they stay apart?
<!-- bite: a3130313-9717-4723-a954-e092750985a9 -->

**What we know:** $v_h = 1.6$ m/s, $T_r = 0.1$ s, $T_s = 0.3$ s, $v_r = 0.5$ m/s, $B = 0.08$ m, $C = 0.10$ m. **What we want:** $S = ?$

$$\begin{aligned}
S &= v_h\,(T_r + T_s) + v_r T_r + B + C &&\text{put the values in} \\
S &= 1.6 \times (0.1 + 0.3) + 0.5 \times 0.1 + 0.08 + 0.10 &&\text{add in the bracket} \\
S &= 1.6 \times 0.4 + 0.5 \times 0.1 + 0.08 + 0.10 &&\text{multiply the first pair} \\
S &= 0.64 + 0.5 \times 0.1 + 0.08 + 0.10 &&\text{multiply the second pair} \\
S &= 0.64 + 0.05 + 0.08 + 0.10 &&\text{add} \\
S &= \mathbf{0.87 \text{ m}}
\end{aligned}$$

Look at which number is the biggest. It is her walk, not the robot's. So a slower robot helps mostly because it can **stop** sooner.

**Your turn.** The robot now moves at only 0.25 m/s. It stops in 0.15 s and brakes over 0.02 m. The rest is the same. Find $S$.

<details><summary>Check</summary>

**What we know:** $v_h = 1.6$ m/s, $T_r = 0.1$ s, $T_s = 0.15$ s, $v_r = 0.25$ m/s, $B = 0.02$ m, $C = 0.10$ m. **What we want:** $S = ?$

$$\begin{aligned}
S &= v_h\,(T_r + T_s) + v_r T_r + B + C &&\text{put the values in} \\
S &= 1.6 \times (0.1 + 0.15) + 0.25 \times 0.1 + 0.02 + 0.10 &&\text{add in the bracket} \\
S &= 1.6 \times 0.25 + 0.25 \times 0.1 + 0.02 + 0.10 &&\text{multiply the first pair} \\
S &= 0.40 + 0.25 \times 0.1 + 0.02 + 0.10 &&\text{multiply the second pair} \\
S &= 0.40 + 0.025 + 0.02 + 0.10 &&\text{add} \\
S &= \mathbf{0.545 \text{ m}}
\end{aligned}$$

</details>

## When they touch: the force of a knock
<!-- bite: 0866fe6f-e207-4fbf-be2d-b0ff19429aac -->

In collaboration, she and the robot will touch. So we allow it, but we limit how hard. When a moving arm knocks a hand, the flesh acts like a spring, and it stops the arm:

$$F = v\sqrt{k\mu}, \qquad \mu = \dfrac{m_h m_r}{m_h + m_r}$$

- $v$ is the speed at the knock, and $k$ is the stiffness of the body part.
- $\mu$ is the **reduced mass** of the two. It is always smaller than the smaller one.

It comes from energy. The energy of the movement, $\f12\mu v^2$, goes into the spring, $\dfrac{F^2}{2k}$.

The safety guide ISO/TS 15066 has a table with the largest force for each part of the body. For the hand it is 280 N for a short knock, and 140 N when the hand is trapped and squeezed. For the face it is far less, and nobody should plan to touch a face at all.

![A robot arm of 3 kilograms moves at speed v towards a hand of 0.6 kilograms. Between them the flesh is drawn as a spring.](images/hri-knock.svg)

## Worked example 2: how fast may it move?
<!-- bite: f701c42a-c732-48fa-8924-782ce94760e8 -->

**What we know:** moving part of the robot $m_r = 3$ kg; hand $m_h = 0.6$ kg and $k = 75{,}000$ N/m. **What we want:** $\mu = ?$, $F = ?$ at 1 m/s, and $v = ?$ for 140 N

$$\begin{aligned}
\mu &= \dfrac{m_h m_r}{m_h + m_r} &&\text{put the values in} \\
\mu &= \dfrac{0.6 \times 3}{0.6 + 3} &&\text{multiply on top} \\
\mu &= \dfrac{1.8}{0.6 + 3} &&\text{add below} \\
\mu &= \dfrac{1.8}{3.6} &&\text{divide} \\
\mu &= \mathbf{0.5 \text{ kg}}
\end{aligned}$$

$$\begin{aligned}
F &= v\sqrt{k\mu} &&\text{put the values in} \\
F &= 1 \times \sqrt{75{,}000 \times 0.5} &&\text{multiply under the root} \\
F &= 1 \times \sqrt{37{,}500} &&\text{take the square root} \\
F &= 1 \times 193.6 &&\text{multiply} \\
F &= \mathbf{193.6 \text{ N}}
\end{aligned}$$

That is under 280 N, so a knock at 1 m/s is allowed for the hand. It will still annoy her. And where a hand could be trapped, we keep to 140 N:

$$\begin{aligned}
F &= v\sqrt{k\mu} &&\text{put the values in} \\
140 &= v \times 193.6 &&\text{divide both sides by 193.6} \\
\mathbf{0.72 \text{ m/s}} &= v
\end{aligned}$$

Now you see why cobots look the way they do. They are light (a small $\mu$), wear soft covers (a small $k$), and are slow (a small $v$). There is no fourth way.

## Sharing the control
<!-- bite: e8118945-7eaa-4a04-8e64-929d1764f101 -->

Mama Kemi drives an electric wheelchair. Her hand shakes, and the doors are narrow. The chair has a scanner, and it can find the middle of a door by itself. Who should steer?

| Who decides | Example |
| :-- | :-- |
| The person, alone | an ordinary joystick |
| The person, and the robot corrects | the chair refuses to hit a wall |
| Both, mixed | each one gives a part of the steering |
| The robot, and the person says where | "take me to the kitchen" |
| The robot, alone | she sleeps, and the chair drives |

The mixed one is called **blending**:

$$u = \alpha\,u_h + (1 - \alpha)\,u_r$$

- $u_h$ is her command, and $u_r$ is the robot's.
- $\alpha$ is her share, from 0 to 1. With $\alpha = 1$ she is alone, and with $\alpha = 0$ the robot is.

The share doesn't have to stay the same. In an open room she gets everything. Near a wall, the robot gets more.

![A person's command goes through a gain alpha, and the robot's through one minus alpha. The two are added and go to the wheelchair. The distance to the wall sets alpha.](images/hri-blend.svg)

## Worked example 3: a wheelchair at a door
<!-- bite: 3099abc6-259a-4f04-a33d-ee31377c6990 -->

The chair gives her the share $\alpha = \dfrac{d}{d_0}$, where $d$ is the distance to the door frame and $d_0 = 1$ m. Now $d = 0.6$ m. She steers 10° to the left. The scanner says 40° to the left.

**What we know:** $d = 0.6$ m, $d_0 = 1$ m, $u_h = 10°$, $u_r = 40°$. **What we want:** $\alpha = ?$, $u = ?$

$$\begin{aligned}
\alpha &= \dfrac{d}{d_0} &&\text{put the values in} \\
\alpha &= \dfrac{0.6}{1} &&\text{divide} \\
\alpha &= \mathbf{0.6}
\end{aligned}$$

$$\begin{aligned}
u &= \alpha\,u_h + (1 - \alpha)\,u_r &&\text{put the values in} \\
u &= 0.6 \times 10° + (1 - 0.6) \times 40° &&\text{subtract in the bracket} \\
u &= 0.6 \times 10° + 0.4 \times 40° &&\text{multiply the first pair} \\
u &= 6° + 0.4 \times 40° &&\text{multiply the second pair} \\
u &= 6° + 16° &&\text{add} \\
u &= \mathbf{22°}
\end{aligned}$$

She feels that the chair turns a little more than she asked for, and it goes through. Closer to the frame, the scanner's part grows.

## Worked example 4: when the average is the worst answer
<!-- bite: 04acb2bf-09fc-4fc0-8f6f-79e2eb60813a -->

There is a pillar straight ahead. She wants to pass on the left, at $+30°$. The robot has planned to pass on the right, at $-30°$. Both plans are good.

**What we know:** $\alpha = 0.5$, $u_h = 30°$, $u_r = -30°$. **What we want:** $u = ?$

$$\begin{aligned}
u &= \alpha\,u_h + (1 - \alpha)\,u_r &&\text{put the values in} \\
u &= 0.5 \times 30° + (1 - 0.5) \times (-30°) &&\text{subtract in the bracket} \\
u &= 0.5 \times 30° + 0.5 \times (-30°) &&\text{multiply the first pair} \\
u &= 15° + 0.5 \times (-30°) &&\text{multiply the second pair} \\
u &= 15° - 15° &&\text{subtract} \\
u &= \mathbf{0°}
\end{aligned}$$

Straight into the pillar! Two good ideas made one terrible one. So before you mix, make sure that both want the same thing. The robot must first guess her **intent** (she is turning left), plan again on her side, and only then help.

![A chair in front of a pillar, seen from above. The person's path goes round the left, the robot's round the right, and the average of the two runs straight into the pillar.](images/hri-pillar.svg)

## Haptics: feeling what isn't there
<!-- bite: 4e7dbb79-565e-421a-b58b-e3a01e7e5967 -->

Your hand has two kinds of touch. In the **skin** you feel texture, heat and shaking, like a phone that buzzes. In the **muscles and joints** you feel weight and push. The second kind is called **kinesthetic**, and it is what a force-feedback joystick gives you.

Now a nice trick. A student dentist pushes a pen that is held by small motors. On the screen there is a tooth. In the air there is nothing. But when the tip enters the place where the tooth should be, the motors push back:

$$F = K x$$

- $x$ is how deep the tip is inside the virtual tooth.
- $K$ is how hard we want the tooth to feel. Outside the tooth, $F = 0$.

She feels a wall. This is called a **virtual wall**. If we put such walls beside the right path, they guide her hand along it, like a ruler guides a pencil. Then they are called **virtual fixtures**, and they are shared control that you can feel.

![A pen tip that has gone a distance x into a virtual wall, and a graph of the force: zero outside the wall, and then rising in a straight line with the slope K.](images/hri-wall.svg)

## Worked example 5: why a virtual wall can buzz
<!-- bite: bc2e12d7-4680-4078-b1e6-bda99bd4cfe6 -->

Make $K$ very big, and the tooth should feel like stone. Instead the pen begins to buzz in her hand like an angry bee. Why?

The computer looks only once in every $T$ seconds. Between two looks, the force stays as it was. When she pulls the tip out, the computer is a little late, and it still pushes with the force of a moment ago. So on every way out the wall gives back more energy than it took on the way in. A real wall never does that. Only the friction $b$ of the device can eat the extra energy, and it can manage as long as

$$K \le \dfrac{2b}{T}$$

So a hard wall needs a **fast** computer. That is why haptic loops run about 1,000 times a second, while a film needs only 24 pictures.

This is the same story as force feedback over a slow network in the operator lesson. Touch forgives a delay much less than the eyes do.

**What we know:** the tip is $x = 0.002$ m deep, $K = 1{,}500$ N/m; the device has $b = 1$ N·s/m. **What we want:** $F = ?$; the biggest $K = ?$ at $T = 0.001$ s and at $T = 0.01$ s

$$\begin{aligned}
F &= K x &&\text{put the values in} \\
F &= 1500 \times 0.002 &&\text{multiply} \\
F &= \mathbf{3 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
K_{\max} &= \dfrac{2b}{T} &&\text{put in the fast loop} \\
K_{\max} &= \dfrac{2 \times 1}{0.001} &&\text{multiply on top} \\
K_{\max} &= \dfrac{2}{0.001} &&\text{divide} \\
K_{\max} &= \mathbf{2000 \text{ N/m}}
\end{aligned}$$

$$\begin{aligned}
K_{\max} &= \dfrac{2b}{T} &&\text{put in the slow loop} \\
K_{\max} &= \dfrac{2 \times 1}{0.01} &&\text{multiply on top} \\
K_{\max} &= \dfrac{2}{0.01} &&\text{divide} \\
K_{\max} &= \mathbf{200 \text{ N/m}}
\end{aligned}$$

At 1,000 looks a second, our wall of 1,500 is safe. At 100 looks a second it would buzz, and the hardest thing that we could make is a sponge.

## Motion capture: how the robot knows what you do
<!-- bite: bd7bffc5-a43a-4679-87e0-4de20115e145 -->

- **Shiny dots.** You wear small balls, and many cameras round the room find each one to less than a millimetre. This is the most exact, and it needs a special room.
- **A plain camera.** A trained network finds your shoulder, elbow and wrist in the picture. It is cheap, and wrong by a few centimetres.
- **Sensors on the body.** A small motion sensor on each limb measures how it turns. It works outdoors, but it slowly drifts.
- **A glove** measures the bending of each finger.

The cameras lose a dot when something hides it. So put on more dots than you need.

Dots are not yet a movement. We want joint angles. For the elbow, draw two arrows from it: $\mathbf{a}$ to the shoulder, and $\mathbf{b}$ to the wrist. Then

$$\cos\beta = \dfrac{\mathbf{a}\cdot\mathbf{b}}{|\mathbf{a}|\,|\mathbf{b}|}, \qquad \mathbf{a}\cdot\mathbf{b} = a_x b_x + a_y b_y$$

- $\beta$ is the angle between the upper arm and the forearm. It is 180° when the arm is straight.
- $|\mathbf{a}|$ is the length of the arrow, by Pythagoras.

## Worked example 6: three dots make an angle
<!-- bite: ee50f949-3c00-4625-9dff-72827787e390 -->

The cameras see the shoulder at $(20, 140)$, the elbow at $(20, 110)$ and the wrist at $(44, 128)$, in centimetres.

**What we know:** the three places. **What we want:** $\beta = ?$

**The arrows** go from the elbow, so take the elbow away from each: $\mathbf{a} = (0, 30)$ and $\mathbf{b} = (24, 18)$. The first one is 30 cm long. The second:

$$\begin{aligned}
|\mathbf{b}| &= \sqrt{b_x^2 + b_y^2} &&\text{put the values in} \\
|\mathbf{b}| &= \sqrt{24^2 + 18^2} &&\text{square the first} \\
|\mathbf{b}| &= \sqrt{576 + 18^2} &&\text{square the second} \\
|\mathbf{b}| &= \sqrt{576 + 324} &&\text{add} \\
|\mathbf{b}| &= \sqrt{900} &&\text{take the square root} \\
|\mathbf{b}| &= \mathbf{30 \text{ cm}}
\end{aligned}$$

$$\begin{aligned}
\mathbf{a}\cdot\mathbf{b} &= a_x b_x + a_y b_y &&\text{put the values in} \\
\mathbf{a}\cdot\mathbf{b} &= 0 \times 24 + 30 \times 18 &&\text{multiply the first pair} \\
\mathbf{a}\cdot\mathbf{b} &= 0 + 30 \times 18 &&\text{multiply the second pair} \\
\mathbf{a}\cdot\mathbf{b} &= 0 + 540 &&\text{add} \\
\mathbf{a}\cdot\mathbf{b} &= \mathbf{540}
\end{aligned}$$

$$\begin{aligned}
\cos\beta &= \dfrac{\mathbf{a}\cdot\mathbf{b}}{|\mathbf{a}|\,|\mathbf{b}|} &&\text{put the values in} \\
\cos\beta &= \dfrac{540}{30 \times 30} &&\text{multiply below} \\
\cos\beta &= \dfrac{540}{900} &&\text{divide} \\
\cos\beta &= 0.6 &&\text{take the inverse cosine} \\
\beta &= \mathbf{53.1°}
\end{aligned}$$

A straight arm has 180°, so her elbow is bent by 126.9° from straight.

![Three dots for the shoulder, the elbow and the wrist, joined by two arrows from the elbow. The angle between them is 53.1 degrees.](images/hri-elbow.svg)

## From your arm to the robot's arm
<!-- bite: ddc2b16a-1141-4686-9a1c-9eeed69c4b76 -->

Now the robot can copy you. But its arm isn't yours. If you simply send it the places of your hand, it will try to reach where it can't. So:

- **Send angles** when the shape of the movement matters, as in dancing or waving.
- **Send the hand's place, scaled**, when the job matters. If your arm is 60 cm and the robot's is 90 cm, multiply by 1.5.
- **Check the limits.** The joints, the speed and the table are still there.

This is called **retargeting**. Show the same task ten times, and the robot can also learn from it. The parts where your ten movements agree are important, and the parts where they differ are free. This is **learning from demonstration**, and it is how somebody who can't write a program teaches a robot.

Mocap also gives the robot a warning. When Amina's elbow begins to straighten towards the glue, the robot can move out of the way before her hand arrives.

## What people need from a robot
<!-- bite: 32f3426e-a171-48b9-99c1-33fc97193307 -->

A robot can be safe on paper, and nobody will want to stand next to it. People need:

1. **To know what it will do next.** It looks, or shines a light, in the direction in which it is going to move.
2. **To see that it has noticed them.** It slows down when they come, or says so.
3. **Movements that look natural.** Smooth, not too quick, and never straight at the face.
4. **A way to say stop**, that always works, and that anybody can reach.
5. **The right amount of trust.** With too little, they switch it off. With too much, they stop watching it. So a robot should also show when it isn't sure.

Test with the people who will really use it, and count: the time, the mistakes, the number of times that somebody had to step in, and how tired they were.

## Common pitfalls
<!-- bite: f96ae0e1-2b52-4fac-8168-824a39bb31a1 -->

1. **Calling a robot safe because it is a cobot.** With a knife in its hand it isn't. The whole job must be judged, with the tool and the part.
2. **Forgetting the time to notice** in the protective distance.
3. **Mixing two different plans.** Agree on the goal first.
4. **A hard virtual wall on a slow computer.** It buzzes.
5. **Taking the arrows from the wrong dot.** For the elbow, both start at the elbow.

## Check your understanding
<!-- bite: 25501bd5-becc-4099-af21-d0c200d1b256 -->

1. <!-- q: mcq id="1fcf0c0f" -->
   A robot puts parts on a table. A worker takes each one after the robot's arm has gone. Which level is this?

   - [ ] Coexistence
   - [x] Cooperation
   - [ ] Collaboration

   <details><summary>Answer</summary>

   Cooperation: the same table, but one after the other. In collaboration they would hold the same part at the same time.

   </details>

2. <!-- q: gap id="6223b3ab" answers="touch;force|push" -->
   Haptic feedback is feedback through ___. A virtual wall is made by motors that give a ___ when the tip goes past it.

   <details><summary>Answer</summary>

   Touch, force.

   </details>

3. <!-- q: mcq id="df5eabcf" -->
   Which change makes a knock from a robot arm gentler?

   - [ ] A heavier arm
   - [x] A soft cover on the arm
   - [ ] A faster arm

   <details><summary>Answer</summary>

   A soft cover. It lowers the stiffness $k$ in $F = v\sqrt{k\mu}$. The other two raise the force.

   </details>

4. <!-- q: mcq id="751f70e0" -->
   In blending, $\alpha$ is the person's share. What does $\alpha = 0$ mean?

   - [ ] The person steers alone
   - [ ] They share equally
   - [x] The robot steers alone

   <details><summary>Answer</summary>

   The robot steers alone, because $u = u_r$.

   </details>

5. <!-- q: open id="4d67d85b" -->
   A virtual wall feels fine at first. The programmer adds a beautiful 3D picture to the same loop, and now the wall buzzes. Explain why, and suggest a cure.

   <details><summary>Answer</summary>

   The picture takes time, so the loop now runs more slowly and $T$ is bigger. The computer holds an old force for longer, and the wall gives out more energy than it took, so the hand shakes. The biggest safe stiffness is $\dfrac{2b}{T}$, and it fell. Put the force in a fast loop of its own at about 1,000 times a second, and draw the picture in a slower one. If that isn't possible, make the wall softer or add damping.

   </details>

## Check your understanding: worked problems
<!-- bite: 10779cdd-1ee1-4456-9fa1-2f6b59b489af -->

1. <!-- q: exact id="66cfda58" answer="1.05" -->
   A person walks at 1.6 m/s towards a robot. The robot needs 0.1 s to notice and 0.4 s to stop. It moves at 1 m/s, brakes over 0.1 m, and 0.05 m is added as extra. Find the protective distance in metres.

   <details><summary>Answer</summary>

   **What we know:** $v_h = 1.6$ m/s, $T_r = 0.1$ s, $T_s = 0.4$ s, $v_r = 1$ m/s, $B = 0.1$ m, $C = 0.05$ m. **What we want:** $S = ?$

   $$\begin{aligned}
   S &= v_h\,(T_r + T_s) + v_r T_r + B + C &&\text{put the values in} \\
   S &= 1.6 \times (0.1 + 0.4) + 1 \times 0.1 + 0.1 + 0.05 &&\text{add in the bracket} \\
   S &= 1.6 \times 0.5 + 1 \times 0.1 + 0.1 + 0.05 &&\text{multiply the first pair} \\
   S &= 0.8 + 1 \times 0.1 + 0.1 + 0.05 &&\text{multiply the second pair} \\
   S &= 0.8 + 0.1 + 0.1 + 0.05 &&\text{add} \\
   S &= \mathbf{1.05 \text{ m}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="0f41f50b" answer="100" -->
   An arm knocks a body part with a stiffness of 40,000 N/m at 0.5 m/s. The reduced mass is 1 kg. Find the force in newtons.

   <details><summary>Answer</summary>

   **What we know:** $v = 0.5$ m/s, $k = 40{,}000$ N/m, $\mu = 1$ kg. **What we want:** $F = ?$

   $$\begin{aligned}
   F &= v\sqrt{k\mu} &&\text{put the values in} \\
   F &= 0.5 \times \sqrt{40{,}000 \times 1} &&\text{multiply under the root} \\
   F &= 0.5 \times \sqrt{40{,}000} &&\text{take the square root} \\
   F &= 0.5 \times 200 &&\text{multiply} \\
   F &= \mathbf{100 \text{ N}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="19b63279" answer="17" -->
   A driver steers 20° and the car's computer wants 5°. The driver's share is 0.8. What angle do the wheels get, in degrees?

   <details><summary>Answer</summary>

   **What we know:** $\alpha = 0.8$, $u_h = 20°$, $u_r = 5°$. **What we want:** $u = ?$

   $$\begin{aligned}
   u &= \alpha\,u_h + (1 - \alpha)\,u_r &&\text{put the values in} \\
   u &= 0.8 \times 20° + (1 - 0.8) \times 5° &&\text{subtract in the bracket} \\
   u &= 0.8 \times 20° + 0.2 \times 5° &&\text{multiply the first pair} \\
   u &= 16° + 0.2 \times 5° &&\text{multiply the second pair} \\
   u &= 16° + 1° &&\text{add} \\
   u &= \mathbf{17°}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="1cffdb4d" answer="1600" -->
   A haptic device has a damping of 0.4 N·s/m, and its loop runs every 0.0005 s. What is the stiffest wall that it can show without buzzing, in N/m?

   <details><summary>Answer</summary>

   **What we know:** $b = 0.4$ N·s/m, $T = 0.0005$ s. **What we want:** $K_{\max} = ?$

   $$\begin{aligned}
   K_{\max} &= \dfrac{2b}{T} &&\text{put the values in} \\
   K_{\max} &= \dfrac{2 \times 0.4}{0.0005} &&\text{multiply on top} \\
   K_{\max} &= \dfrac{0.8}{0.0005} &&\text{divide} \\
   K_{\max} &= \mathbf{1600 \text{ N/m}}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="4b9a5684" answer="60" tolerance="0.1" -->
   From the elbow, the arrow to the shoulder is $(0, 2)$ and the arrow to the wrist is $(1.732, 1)$. Find the angle between them, in degrees.

   <details><summary>Answer</summary>

   **What we know:** $\mathbf{a} = (0, 2)$, $\mathbf{b} = (1.732, 1)$. **What we want:** $\beta = ?$

   $$\begin{aligned}
   \mathbf{a}\cdot\mathbf{b} &= a_x b_x + a_y b_y &&\text{put the values in} \\
   \mathbf{a}\cdot\mathbf{b} &= 0 \times 1.732 + 2 \times 1 &&\text{multiply the first pair} \\
   \mathbf{a}\cdot\mathbf{b} &= 0 + 2 \times 1 &&\text{multiply the second pair} \\
   \mathbf{a}\cdot\mathbf{b} &= 0 + 2 &&\text{add} \\
   \mathbf{a}\cdot\mathbf{b} &= 2
   \end{aligned}$$

   $$\begin{aligned}
   |\mathbf{b}| &= \sqrt{b_x^2 + b_y^2} &&\text{put the values in} \\
   |\mathbf{b}| &= \sqrt{1.732^2 + 1^2} &&\text{square the first} \\
   |\mathbf{b}| &= \sqrt{3 + 1^2} &&\text{square the second} \\
   |\mathbf{b}| &= \sqrt{3 + 1} &&\text{add} \\
   |\mathbf{b}| &= \sqrt{4} &&\text{take the square root} \\
   |\mathbf{b}| &= 2
   \end{aligned}$$

   $$\begin{aligned}
   \cos\beta &= \dfrac{\mathbf{a}\cdot\mathbf{b}}{|\mathbf{a}|\,|\mathbf{b}|} &&\text{put the values in} \\
   \cos\beta &= \dfrac{2}{2 \times 2} &&\text{multiply below} \\
   \cos\beta &= \dfrac{2}{4} &&\text{divide} \\
   \cos\beta &= 0.5 &&\text{take the inverse cosine} \\
   \beta &= \mathbf{60°}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 6478b3c3-22da-4b21-93b8-9f12f70a0b43 -->

1. <!-- card: id="c8c73aa7" --> What is human-robot interaction?

   <details><summary>Answer</summary>

   The study and design of robots that work with, for or near people: how they share space, control and information.

   </details>

2. <!-- card: id="48aaee8f" --> Name the three things that make a knock gentle.

   <details><summary>Answer</summary>

   A light arm, a soft cover and a low speed: $F = v\sqrt{k\mu}$.

   </details>

3. <!-- card: id="7ab31d13" --> Write the blending law of shared control.

   <details><summary>Answer</summary>

   $u = \alpha\,u_h + (1 - \alpha)\,u_r$, where $\alpha$ is the person's share.

   </details>

4. <!-- card: id="a67d4ff8" --> Why do haptic loops run about 1,000 times a second?

   <details><summary>Answer</summary>

   The stiffest steady wall is $K = \dfrac{2b}{T}$, so a hard wall needs a very short $T$.

   </details>

5. <!-- card: id="2d000b62" --> How do three dots give the angle of an elbow?

   <details><summary>Answer</summary>

   Draw arrows from the elbow to the shoulder and to the wrist. The cosine of the angle is their dot product divided by both lengths.

   </details>

## Practice — independent task
<!-- bite: 612eb95e-5494-4a01-b184-19eafb293806 -->

Be the motion capture yourself. You need a phone and a friend.

1. Stick three coloured dots on your friend: shoulder, elbow and wrist. Film from the side while the friend lifts a cup to the mouth.
2. Take five pictures from the film. In each one, read the pixel of each dot. (Remember that $v$ counts downwards. It doesn't matter here, as long as you do it the same way every time.)
3. Work out the elbow angle in each picture, and draw a graph of angle against time.
4. A robot must hand over the cup in the last picture. Write down which joint moves first, and how early the robot could have known.

**Done when:** you have a graph with five points, and one sentence that says when the robot could tell where the hand was going.

## Before moving on
<!-- bite: 5ecc5c2b-d3a4-4ee5-a46a-384ec06ea549 -->

You are done when you can, with the lesson closed:

- [ ] Work out a protective distance, and say which part of it is the biggest.
- [ ] Find the force of a knock, and give three ways to lower it.
- [ ] Mix two commands, and give an example where mixing is wrong.
- [ ] Explain why a virtual wall buzzes.
- [ ] Turn three dots into an angle.

We have written every rule by hand so far. What if the robot worked some of them out by itself? **Next:** [[robotics/26-machine-learning-in-robotics|Machine Learning in Robotics]].

## Related
<!-- bite: 43368dcb-03a6-4184-9f71-7b918dd88e6a -->

- [[robotics/09-dynamics|Dynamics]]: impedance control, which makes an arm soft to the touch
- [[human-factors-and-ergonomics/index|Human Factors and Ergonomics]]: fitting the work to the person

## About this lesson
<!-- bite: e8b881b3-8f0a-466b-b0cd-8344a22c887b -->

**Level:** Intermediate. **Covers:** levels of working together, the protective separation distance, the force of a contact, shared control and blending, haptic feedback and virtual walls, motion capture, joint angles from markers, retargeting, and what people need from a robot. Part of the LAG-SSG 556 (Control of Robots and Human Arms) outline in the [[unilag-ccmas-systems-engineering/index|UNILAG CCMAS Systems Engineering]] course guide. The protective distance is a shorter form of the one in ISO/TS 15066, and the hand's stiffness, mass and force limits are from the same guide. For a real robot, read the standard itself. The wall's limit is the one that Colgate and his colleagues found for a wall without damping of its own. Every worked number is checked, and every picture drawn, by `scripts/diagrams/human_robot.py`.
