---
id: f8357a28-18fd-45b5-9429-62b8c0ab6ab2
---

# Plane Motion of a Rigid Body

**A rolling wheel, a sliding ladder and a thrown plank all do the same two things: they move along, and they turn.**

## Before you start
<!-- bite: dbbdad21-f36e-41cc-b712-7f02bfb69b3d -->

- You can use $v = r\omega$, $M = I\alpha$ and $\frac12I\omega^2$: [[rigid-body-dynamics/12-rotation-about-a-fixed-axis-and-plane-motion/01-rotation-about-a-fixed-axis|Rotation About a Fixed Axis]].
- You know the two laws for a rigid body: [[rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies|Systems of Particles and Rigid Bodies]].
- You know relative velocity: [[rigid-body-dynamics/01-kinematics-of-a-particle/02-kinematics-of-a-particle-2|Kinematics of a Particle 2]].

**What you will be able to do after this lesson:**

1. Find the velocity of any point of a body that moves and turns.
2. Find the instantaneous centre, and use it as a shortcut.
3. Write the three equations of plane motion.
4. Solve rolling, with energy or with forces, and say when a wheel slips.

## What plane motion is
<!-- bite: e2c3ca33-928d-4520-ab02-791f9cbff449 -->

> **A rigid body has plane motion when every point of it moves parallel to one fixed plane. Any plane motion is a translation of one point plus a rotation about that point.**

**Translation** means that the whole body moves without turning: every point has the same velocity. Slide a book across a table without turning it. That's translation. Now spin it while you slide it, and you have general plane motion.

![Translation, plus rotation about G, makes a rolling wheel.](../images/rot-plane.svg)

## Which point to choose
<!-- bite: 422c85d9-81fc-40f0-8fce-0e7e759d3c2f -->

A translation of one point, plus a rotation about it. But which point? Any point works. For forces, $G$ is the best choice, because of the two laws.

## The velocity of any point
<!-- bite: a992af04-6dcb-4102-8c4e-d76795c9f2d6 -->

You know relative velocity: what the bank sees is the boat in the water, plus the water. It is the same here. The velocity of $B$ is the velocity of $A$, plus the velocity of $B$ going round $A$.

> **For two points $A$ and $B$ of a rigid body, $\mathbf v_B = \mathbf v_A + \mathbf v_{B/A}$. The size of $\mathbf v_{B/A}$ is $\omega \times AB$, and its direction is at right angles to $AB$.**

$B$ can't come nearer to $A$ or go farther away, because the body is rigid. So, seen from $A$, all it can do is go round.

## Worked example 1: a rolling wheel
<!-- bite: d4c6c826-aa17-4392-983a-743b8c5d4fef -->

**A wheel of radius 0.3 m rolls along a road without slipping. Its centre moves at 6 m/s. Find $\omega$, and the velocity of the top point and of the point that touches the road.**

"Without slipping" means that the point on the road is not moving at that moment. So $v_G = r\omega$.

$$\begin{aligned}
v_G &= r\omega &&\text{put the values in} \\
6 &= 0.3\omega &&\text{divide both sides by 0.3} \\
\omega &= \mathbf{20 \text{ rad/s}}
\end{aligned}$$

Going round $G$, each point on the rim has a speed of $r\omega = 6$ m/s.

- Top: forwards both times, $6 + 6 = \mathbf{12 \text{ m/s}}$.
- Bottom: forwards with $G$ and backwards round $G$, $6 - 6 = \mathbf{0}$.

![A rolling wheel: 12 m/s at the top, 6 m/s at the centre and 0 at the road.](../images/rot-roll.svg)

In a photo of a moving bicycle, the spokes near the road look sharp and the ones at the top are a blur. Now you know why.

## The point that stands still
<!-- bite: 159c3e46-edc1-4e17-a4da-a310a351501f -->

At each moment, some point of the plane has no velocity, and the whole body is simply turning about it.

> **The instantaneous centre of rotation, $C$, is the point about which a body in plane motion is turning at that moment. Every point $P$ of the body has speed $v_P = \omega \times CP$, at right angles to $CP$.**

"Instantaneous" means "at this moment only". A moment later, $C$ is somewhere else.

## Finding the instantaneous centre
<!-- bite: 416d889f-bb9e-4f44-89de-65464394d42d -->

**How to find it:** the velocity is always at right angles to the line from $C$. So draw a line at right angles to the velocity at two points. They cross at $C$. For a rolling wheel, $C$ is the point on the road.

![Lines at right angles to the velocities at A and at B meet at the instantaneous centre C.](../images/rot-ic.svg)

## Worked example 2: a ladder slides down
<!-- bite: d08c80ea-3c57-4b45-a3d6-825da01f249c -->

**A ladder 5 m long leans on a wall. Its foot is 3 m from the wall and slides away at 2 m/s. Find the angular velocity of the ladder and the speed of its top.**

By Pythagoras, the top is $\sqrt{25 - 9} = 4$ m up. The foot moves along the floor, so $C$ is straight above the foot. The top moves down the wall, so $C$ is level with the top.

![The ladder, with C at the corner above the foot: 4 m from the foot and 3 m from the top.](../images/rot-ladder.svg)

So $C$ is 4 m from the foot and 3 m from the top.

$$\begin{aligned}
v_{\text{foot}} &= \omega \times 4 &&\text{put } v_{\text{foot}} = 2 \text{ in} \\
2 &= 4\omega &&\text{divide both sides by 4} \\
\omega &= \mathbf{0.5 \text{ rad/s}}
\end{aligned}$$

$$\begin{aligned}
v_{\text{top}} &= \omega \times 3 &&\text{put } \omega = 0.5 \text{ in} \\
&= \mathbf{1.5 \text{ m/s}} \text{, downwards}
\end{aligned}$$

## The acceleration of any point
<!-- bite: 1139ce0d-cf75-41f7-b6c3-669f1db4abce -->

The same idea works for accelerations. Going round $A$, the point $B$ has the two accelerations of circular motion:

> **$\mathbf a_B = \mathbf a_A + \mathbf a_{B/A}$, where $\mathbf a_{B/A}$ has a part $\alpha \times AB$ at right angles to $AB$, and a part $\omega^2 \times AB$ from $B$ towards $A$.**

**Careful:** the instantaneous centre works for velocities only. $C$ has no velocity, but it does have an acceleration.

## Worked example 3: the point on the road
<!-- bite: 0d184254-4b07-4520-a2e0-5788a70478ac -->

**A wheel of radius 0.3 m rolls without slipping at a steady 6 m/s, so $\omega = 20$ rad/s. Find the acceleration of the point that touches the road.**

The centre moves at a steady speed, so $\mathbf a_G = 0$, and $\alpha = 0$. Only one part is left:

$$\begin{aligned}
a &= \omega^2r &&\text{put the values in} \\
&= 400 \times 0.3 &&\text{multiply} \\
&= \mathbf{120 \text{ m/s}^2}
\end{aligned}$$

It points from the road up to the centre of the wheel. So the point is at rest, but only for an instant: it is already being pulled up.

![The point on the road has no velocity but has an acceleration of 120, straight up to the centre.](../images/rot-ex8.svg)

## The three equations
<!-- bite: a3b21cb8-9f9d-4181-8d13-1fb757002da8 -->

> **The equations of plane motion are $\sum F_x = Ma_x$, $\;\sum F_y = Ma_y$, $\;\sum M_G = I_G\alpha$, where $a_x$ and $a_y$ are the parts of the acceleration of $G$.**

The first two move $G$ and the third turns the body about $G$. If it rolls without slipping, there is a fourth: $a = r\alpha$.

And the energy has two parts:

> **The kinetic energy in plane motion is $\frac12Mv_G^2 + \frac12I_G\omega^2$.**

## Worked example 4: a disc rolls down a slope
<!-- bite: 449bc784-0b61-4c4e-accc-03c94571f6db -->

**A 6 kg disc rolls from rest without slipping down a slope with $\sin\theta = 0.6$ and $\cos\theta = 0.8$. Find its acceleration, the friction, and the least $\mu$ that stops it slipping.**

![A disc on a slope. The weight splits into 36 N down the slope and 48 N into it. Friction F points up the slope and turns the disc.](../images/rot-ex9.svg)

Down the slope: $mg\sin\theta - F = ma$, so $36 - F = 6a$.

About $G$, only the friction has a moment. For a disc, $I_G = \frac12mr^2$, and rolling gives $\alpha = \dfrac ar$:

$$\begin{aligned}
Fr &= I_G\alpha &&\text{put both in} \\
Fr &= \tfrac12mr^2 \times \frac ar &&\text{cancel } r \text{ on both sides} \\
F &= \tfrac12ma &&\text{put } m = 6 \text{ in} \\
F &= 3a
\end{aligned}$$

$$\begin{aligned}
36 - 3a &= 6a &&\text{add } 3a \text{ to both sides} \\
36 &= 9a &&\text{divide both sides by 9} \\
a &= \mathbf{4 \text{ m/s}^2}
\end{aligned}$$

So $F = 3 \times 4 = \mathbf{12 \text{ N}}$. The normal reaction is $N = 60 \times 0.8 = 48$ N. Friction can't be more than $\mu N$, so $\mu$ must be at least $\dfrac{12}{48} = \mathbf{0.25}$.

A block with no friction would have $a = g\sin\theta = 6$. The disc is slower, because some of the energy goes into turning.

## Worked example 5: a reel of thread
<!-- bite: 4e419419-0d00-4ebe-989b-abf5135a7846 -->

**A reel is a disc of mass 0.6 kg with thread wound on it. You hold the end of the thread and let the reel fall, unwinding. Find its acceleration and the tension.**

$$\begin{aligned}
mg - T &= ma &&\text{this is the first equation, for } G \\
Tr &= \tfrac12mr^2 \times \frac ar &&\text{this one is the turning. Cancel } r \\
T &= \tfrac12ma
\end{aligned}$$

$$\begin{aligned}
mg - \tfrac12ma &= ma &&\text{divide by } m \text{, and add } \tfrac12a \text{ to both sides} \\
g &= \tfrac32a &&\text{multiply both sides by } \tfrac23 \\
a &= \tfrac23g &&\text{put } g = 10 \text{ in} \\
&= \mathbf{6.67 \text{ m/s}^2}
\end{aligned}$$

$T = \frac12(0.6)(6.667) = \mathbf{2 \text{ N}}$, which is a third of the weight.

![A reel falling from a thread. The weight 6 N acts at G and the tension 2 N acts at the edge.](../images/rot-ex10.svg)

## Worked example 6: the great race
<!-- bite: 494f8a21-a1f4-4eab-93b0-1e7b133a13af -->

**A solid ball, a disc and a hoop roll from rest, without slipping, down the same slope with a drop of 0.7 m. Find their speeds at the bottom. Who wins?**

Write $I = kmr^2$: $k = \frac25$ for the ball, $\frac12$ for the disc, and $1$ for the hoop. Friction does no work, because the point on the slope doesn't slide.

$$\begin{aligned}
mgh &= \tfrac12mv^2 + \tfrac12I\omega^2 &&\text{put } I = kmr^2 \text{ and } \omega = \tfrac vr \text{ in} \\
mgh &= \tfrac12mv^2 + \tfrac12kmv^2 &&\text{divide by } m \text{, and multiply by 2} \\
2gh &= v^2(1 + k) &&\text{divide both sides by } 1 + k \\
v &= \sqrt{\frac{2gh}{1 + k}}
\end{aligned}$$

$2gh = 2 \times 10 \times 0.7 = 14$.

| Body | $1 + k$ | $v^2$ | $v$ |
| :--- | :-: | :-: | :-: |
| Ball | 1.4 | 10 | **3.16 m/s** |
| Disc | 1.5 | 9.33 | **3.06 m/s** |
| Hoop | 2 | 7 | **2.65 m/s** |

**The ball wins.** The mass and the radius don't matter, only how the mass is spread out. Try it with a marble and a ring at home.

![Three bodies on the slope: the ball in front, then the disc, then the hoop.](../images/rot-ex11.svg)

## Worked example 7: a ball that skids first
<!-- bite: 4916ae63-6c2d-4d12-b8f4-98ca2d2e5f93 -->

**A solid ball is thrown along a floor at 7 m/s without any spin. The coefficient of friction is 0.2. When does it start to roll without slipping, and how fast is it then?**

While it skids, friction $\mu mg$ slows it and also makes it spin.

- Slowing: $a = -\mu g = -2$, so $v = 7 - 2t$.
- Spinning: $\mu mgr = \frac25mr^2\alpha$, so $r\alpha = \frac52\mu g = 5$, and $r\omega = 5t$.

It rolls when $v = r\omega$:

$$\begin{aligned}
7 - 2t &= 5t &&\text{add } 2t \text{ to both sides} \\
7 &= 7t &&\text{divide both sides by 7} \\
t &= \mathbf{1 \text{ s}}
\end{aligned}$$

Then $v = 7 - 2(1) = \mathbf{5 \text{ m/s}}$.

![The forward speed falls from 7 and the rim speed climbs from 0. They meet at 5 m/s after 1 s.](../images/rot-ex12.svg)

From then on, the friction is 0 and it rolls on at 5 m/s. The answer is always $\frac57$ of the starting speed, whatever $\mu$ is.

## Plane motion on one page
<!-- bite: 771146fb-02fe-4c31-a56c-1ff9144f384c -->

1. **Velocities:** $\mathbf v_B = \mathbf v_A + \omega \times AB$, at right angles to $AB$. Or find $C$, and use $v = \omega \times CP$.
2. **Rolling without slipping:** $v = r\omega$ and $a = r\alpha$. The point of contact is at rest.
3. **Forces:** $\sum F = Ma_G$ in two directions, and $\sum M_G = I_G\alpha$.
4. **Speeds after a drop:** $mgh = \frac12mv^2 + \frac12I\omega^2$, so $v = \sqrt{\dfrac{2gh}{1 + k}}$ with $I = kmr^2$.
5. **Rolling down a slope:** $a = \dfrac{g\sin\theta}{1 + k}$.
6. **Will it slip?** Find the $F$ that rolling needs. If $F > \mu N$, it slips. Then $F = \mu N$, and $a = r\alpha$ is **not** true.

**Traps:** don't write $F = \mu N$ for a wheel that rolls without slipping. Don't use $C$ for accelerations.

## Check your understanding
<!-- bite: 636d4e8b-21f9-4837-934d-079ca4f4e66c -->

1. <!-- q: mcq id="02611df1" -->
   A car moves at a steady 20 m/s and its wheels don't slip. How fast is the top of each wheel moving over the road?

   - [ ] 0
   - [ ] 20 m/s
   - [x] 40 m/s
   - [ ] 10 m/s

   <details><summary>Answer</summary>

   The centre has 20, and the top goes round the centre at another 20 in the same direction.

   </details>

2. <!-- q: gap id="f968c9dc" answers="translation;rotation" -->
   Any plane motion of a rigid body is a ___ of one point plus a ___ about that point.

   <details><summary>Answer</summary>

   Translation, then rotation.

   </details>

3. <!-- q: mcq id="beb8d15b" -->
   A solid ball and a hoop roll down the same slope from rest. Why does the ball get there first?

   - [ ] It is heavier
   - [ ] It has less friction
   - [x] A smaller part of its energy goes into turning
   - [ ] Its radius is smaller

   <details><summary>Answer</summary>

   The ball's mass is closer to its centre, so for the same speed it needs less energy to turn. The mass and the radius cancel.

   </details>

4. <!-- q: open id="45cdfc2d" -->
   A wheel rolls down a slope without slipping. Friction acts on it, but it does no work. How is that possible?

   <details><summary>Answer</summary>

   Work needs movement of the point where the force acts. The point that touches the slope has no velocity at that moment, so friction does no work on it. It only turns some of the energy into spin.

   </details>

## Check your understanding: worked problems
<!-- bite: a8f1063d-67e7-4ce3-b3d5-515c3c8b299a -->

1. <!-- q: exact id="632efe7c" answer="8" accept="8 rad/s" -->
   A wheel of radius 0.5 m rolls without slipping, and its centre moves at 4 m/s. Find its angular velocity in rad/s.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   v &= r\omega &&\text{put the values in} \\
   4 &= 0.5\omega &&\text{divide both sides by 0.5} \\
   \omega &= \mathbf{8 \text{ rad/s}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="f46be74a" answer="4.5" accept="4.5 m/s" -->
   A ladder 10 m long leans on a wall. Its foot is 6 m from the wall and slides out at 6 m/s. Find the speed of its top in m/s.

   <details><summary>Answer</summary>

   The top is $\sqrt{100 - 36} = 8$ m up. The instantaneous centre is 8 m from the foot and 6 m from the top.

   $$\begin{aligned}
   v_{\text{foot}} &= \omega \times 8 &&\text{put } v_{\text{foot}} = 6 \text{ in, and divide by 8} \\
   \omega &= 0.75 \text{ rad/s}
   \end{aligned}$$

   $$\begin{aligned}
   v_{\text{top}} &= \omega \times 6 &&\text{put } \omega = 0.75 \text{ in} \\
   &= \mathbf{4.5 \text{ m/s}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="8ea6d950" answer="2.5" accept="2.5 m/s²|2.5 m/s^2" -->
   A hoop rolls without slipping down a slope with $\sin\theta = 0.5$. Take $g = 10$ m/s². Its acceleration is $\dfrac{g\sin\theta}{1 + k}$. Find it in m/s².

   <details><summary>Answer</summary>

   A hoop has $I = mr^2$, so $k = 1$.

   $$\begin{aligned}
   a &= \frac{g\sin\theta}{1 + k} &&\text{put the values in} \\
   &= \frac{10 \times 0.5}{2} &&\text{divide} \\
   &= \mathbf{2.5 \text{ m/s}^2}
   \end{aligned}$$

   </details>

4. <!-- q: open id="0a69e374" -->
   A 4 kg disc rolls without slipping at 3 m/s. Find its total kinetic energy, and how high up a slope it can roll. Take $g = 10$ m/s².

   <details><summary>Answer</summary>

   For a disc, $\frac12I\omega^2 = \frac12 \times \frac12mr^2 \times \dfrac{v^2}{r^2} = \frac14mv^2$.

   $$\begin{aligned}
   \text{KE} &= \tfrac12mv^2 + \tfrac14mv^2 &&\text{put the values in} \\
   &= 18 + 9 &&\text{add} \\
   &= \mathbf{27 \text{ J}}
   \end{aligned}$$

   $$\begin{aligned}
   mgh &= 27 &&\text{put } m = 4 \text{ and } g = 10 \text{ in} \\
   40h &= 27 &&\text{divide both sides by 40} \\
   h &= \mathbf{0.675 \text{ m}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 2321f345-42d7-416d-a38d-6ff868873922 -->

1. <!-- card: id="49385c7e" --> What is plane motion of a rigid body made of?

   <details><summary>Answer</summary>

   A translation of one point plus a rotation about that point.

   </details>

2. <!-- card: id="15ec0c4a" --> What does "rolls without slipping" tell you?

   <details><summary>Answer</summary>

   The point of contact is at rest, so $v = r\omega$ and $a = r\alpha$.

   </details>

3. <!-- card: id="f61e8ce4" --> How do you find the instantaneous centre?

   <details><summary>Answer</summary>

   Draw lines at right angles to the velocities of two points. They cross there.

   </details>

4. <!-- card: id="4f6eed49" --> State the three equations of plane motion.

   <details><summary>Answer</summary>

   $\sum F_x = Ma_x$, $\sum F_y = Ma_y$ and $\sum M_G = I_G\alpha$.

   </details>

5. <!-- card: id="3f8d6165" --> What is the kinetic energy in plane motion?

   <details><summary>Answer</summary>

   $\frac12Mv_G^2 + \frac12I_G\omega^2$.

   </details>

6. <!-- card: id="334b3df6" --> How do you test whether a wheel slips?

   <details><summary>Answer</summary>

   Find the friction that rolling needs. If it is more than $\mu N$, the wheel slips.

   </details>

## Before moving on
<!-- bite: 551ee79e-be60-41ae-a0dc-aa1e47373dfa -->

You are done when you can, with the lesson closed:

- [ ] Show why the bottom of a rolling wheel is at rest.
- [ ] Find the speed of the top of a sliding ladder with the instantaneous centre.
- [ ] Get $a = \frac23g\sin\theta$ for a disc on a slope.

You can now handle anything that moves in a plane. **Next:** [[rigid-body-dynamics/13-rolling|Rolling]], which looks harder at wheels, balls and cylinders.

## Related
<!-- bite: 7ee6c1d1-d530-42ff-aa93-50f479d4c27d -->

- [[rigid-body-dynamics/12-rotation-about-a-fixed-axis-and-plane-motion/01-rotation-about-a-fixed-axis|Rotation About a Fixed Axis]]: when one point stays fixed
- [[statics/07-moments-of-inertia|Moments of Inertia]]: the values of $I$

## About this lesson
<!-- bite: 85019749-83ec-4639-88ca-543201359f6f -->

**Level:** Foundation. Part 2 of 2 on rotation and plane motion. **Covers:** translation plus rotation, relative velocity and acceleration in a rigid body, the instantaneous centre, the equations of plane motion, rolling, slipping, and energy in plane motion. $g$ is taken as 10 m/s². Every answer is checked, and every picture drawn, by `scripts/diagrams/mechanics_124.py`.
