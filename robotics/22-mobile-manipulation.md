---
id: ecba4334-5621-4ef7-9e00-8850a1ef1194
---

# Mobile Manipulation

**A robot arm on wheels can work in a whole building, but it must first choose a good place to stand.**

## Before you start
<!-- bite: 08e6a1b6-08f0-4f7d-9a50-1e58dd9975fb -->

- You know how a point in one frame is written in another: [[robotics/05-rigid-body-transforms|Rigid Body Transforms]].
- You know how a robot finds its place on a map: [[robotics/15-localisation-and-slam|Localisation and SLAM]].
- You know how it finds a way round things: [[robotics/13-motion-planning|Motion Planning]].
- You know how an arm steers by its camera: [[robotics/21-robot-vision-and-visual-servoing|Robot Vision and Visual Servoing]].

From school you need Pythagoras, and the balance of a seesaw. Both are worked again here.

**After this lesson you will be able to:**

1. Find where the hand is when the base has moved and turned.
2. Choose where the base should park so that the arm can reach.
3. Say how wrong the hand will be when the base is a little wrong.
4. Check that the robot won't fall over, and share one movement between the wheels and the arm.

## What mobile manipulation is
<!-- bite: bc7b9191-426e-4067-a263-5784f3731853 -->

An arm that is bolted to a table is strong and exact, but it only owns one metre of the world. A robot on wheels owns the whole building, but it can't pick anything up. In the university library at Nsukka, 200 books come back every day, and each one must go to its own shelf. Neither robot can do that job. So we put the arm on the wheels.

> **A mobile manipulator is a robot arm mounted on a base that can move. Mobile manipulation is the control of the base and the arm together, so that the robot can handle objects anywhere in its surroundings.**

"Manipulation" sounds like something that your cunning uncle does. Here it only means handling things: picking, placing, opening, turning. The two halves:

1. **The base** brings the arm to the right place.
2. **The arm** does the work there.

The interesting part is that each one changes the job of the other.

![A robot in a library. The base has wheels, and an arm on top of it holds a book in front of a shelf. The base is marked: brings the arm. The arm is marked: does the work.](images/mm-robot.svg)

## Think of it like this
<!-- bite: 073085ca-8864-445b-bf8e-c76fca40af00 -->

You are sitting at a table, and the salt is far away. If it is near, you stretch your arm. If it is a bit further, you lean your whole body. If it is at the other end, you get up, walk round, and stop **where your arm can reach it**. You don't stop with your nose on the salt, and you don't stop two metres away.

You also never lean so far that you fall into the soup.

Where it stops matching: you do all of this without thinking, and your feet don't slip. The robot must work out each part, and it is never quite sure where its wheels have brought it.

## Terms used in mobile manipulation
<!-- bite: b9c5dd2e-c7ca-4116-a7ee-228e7a88cbac -->

1. **Base**: This is the part that drives. We write its place as $(x_b, y_b)$ and the direction that it faces as $\theta$.
2. **Reach**: This is how far the arm can stretch from its shoulder.
3. **Base placement**: This is choosing where the base should stand for a job.
4. **Redundancy**: This is having more freedoms than the job needs, so that the same job can be done in many ways.
5. **Stowed**: The arm is folded close to the body for driving.
6. **Omnidirectional base**: This is a base that can also slide sideways, on special wheels.

## Counting the freedoms
<!-- bite: 5e942f93-0de4-48d4-bc47-4806406ec939 -->

A base on a flat floor has 3 freedoms: forward and back, left and right, and turning. An arm has one for each joint. To put a book anywhere, at any angle, the hand needs 6.

$$\text{spare} = \text{base} + \text{arm} - \text{needed}$$

**What we know:** base 3, arm 6, needed 6. **What we want:** $\text{spare} = ?$

$$\begin{aligned}
\text{spare} &= \text{base} + \text{arm} - \text{needed} &&\text{put the values in} \\
\text{spare} &= 3 + 6 - 6 &&\text{add} \\
\text{spare} &= 9 - 6 &&\text{subtract} \\
\text{spare} &= \mathbf{3}
\end{aligned}$$

Three spare freedoms. That is a gift, because the robot can put the same book on the same shelf from many places, and choose the one that is safest. It is also the difficulty, because now somebody has to choose.

A base with two driven wheels can't slide sideways. It still reaches every place and direction, but it has to drive and turn to get there, like a car that parks.

## Where is the hand?
<!-- bite: dc4e265e-17f2-4664-830a-a246f1888235 -->

The arm only knows where the hand is **from the base**: $a$ metres in front, and $b$ metres to the left. The shelf is written on the **map**. To go from one to the other, turn the arm's numbers by the direction of the base, and then add the place of the base:

$$x = x_b + a\cos\theta - b\sin\theta, \qquad y = y_b + a\sin\theta + b\cos\theta$$

- $(x_b, y_b)$ is the base on the map, and $\theta$ is where it faces, counted from the $x$ direction towards the $y$ direction.
- $(x, y)$ is the hand on the map.

![A map with a robot base at x b, y b that faces a direction theta. The hand is a metres in front of it and b metres to its left.](images/mm-frames.svg)

## Worked example 1: facing the shelf
<!-- bite: 9131856e-b82c-4b2f-9563-9201b906fb95 -->

The base stands at $(4, 2)$ and faces $90°$, straight up the map. The hand is 0.6 m in front of it and 0.2 m to its left.

**What we know:** $x_b = 4$, $y_b = 2$, $a = 0.6$, $b = 0.2$, $\cos 90° = 0$, $\sin 90° = 1$. **What we want:** $x = ?$, $y = ?$

$$\begin{aligned}
x &= x_b + a\cos\theta - b\sin\theta &&\text{put the values in} \\
x &= 4 + 0.6 \times 0 - 0.2 \times 1 &&\text{multiply the first pair} \\
x &= 4 + 0 - 0.2 \times 1 &&\text{multiply the second pair} \\
x &= 4 + 0 - 0.2 &&\text{add the first two} \\
x &= 4 - 0.2 &&\text{subtract} \\
x &= \mathbf{3.8 \text{ m}}
\end{aligned}$$

$$\begin{aligned}
y &= y_b + a\sin\theta + b\cos\theta &&\text{put the values in} \\
y &= 2 + 0.6 \times 1 + 0.2 \times 0 &&\text{multiply the first pair} \\
y &= 2 + 0.6 + 0.2 \times 0 &&\text{multiply the second pair} \\
y &= 2 + 0.6 + 0 &&\text{add} \\
y &= \mathbf{2.6 \text{ m}}
\end{aligned}$$

Check it with your body. Face up the map. Your left hand points to smaller $x$, and yes, $3.8$ is smaller than $4$.

![The base at 4, 2 faces up the map. The hand is at 3.8, 2.6.](images/mm-ex1.svg)

## Worked example 2: facing at an angle
<!-- bite: 897e4ac9-663e-4053-a38e-e42aa87bc46e -->

Now the base stands at $(2, 1)$ and is turned by $36.87°$. The hand is 0.5 m in front and 0.1 m to the left.

**What we know:** $x_b = 2$, $y_b = 1$, $a = 0.5$, $b = 0.1$, $\cos\theta = 0.8$, $\sin\theta = 0.6$. **What we want:** $x = ?$, $y = ?$

$$\begin{aligned}
x &= x_b + a\cos\theta - b\sin\theta &&\text{put the values in} \\
x &= 2 + 0.5 \times 0.8 - 0.1 \times 0.6 &&\text{multiply the first pair} \\
x &= 2 + 0.4 - 0.1 \times 0.6 &&\text{multiply the second pair} \\
x &= 2 + 0.4 - 0.06 &&\text{add the first two} \\
x &= 2.4 - 0.06 &&\text{subtract} \\
x &= \mathbf{2.34 \text{ m}}
\end{aligned}$$

$$\begin{aligned}
y &= y_b + a\sin\theta + b\cos\theta &&\text{put the values in} \\
y &= 1 + 0.5 \times 0.6 + 0.1 \times 0.8 &&\text{multiply the first pair} \\
y &= 1 + 0.3 + 0.1 \times 0.8 &&\text{multiply the second pair} \\
y &= 1 + 0.3 + 0.08 &&\text{add} \\
y &= \mathbf{1.38 \text{ m}}
\end{aligned}$$

![The base at 2, 1 is turned by 36.87 degrees. The hand is at 2.34, 1.38.](images/mm-ex2.svg)

## Where should it park?
<!-- bite: efa3484a-835c-4cf5-936d-fd582d14fea7 -->

This is the question that a bolted arm never has. Too near, and the elbow has no room. Too far, and the hand can't arrive. And the shelf has a **height**, which eats some of the reach:

$$d_{\max} = \sqrt{R^2 - (h - h_s)^2}$$

- $R$ is the reach of the arm, $h$ is the height of the shelf, and $h_s$ is the height of the shoulder.
- $d_{\max}$ is how far the shoulder may stand from the shelf, measured along the floor.

It is only Pythagoras: the stretched arm is the long side. And don't park at $d_{\max}$. A fully stretched arm is at a singularity, and it has nothing left for correcting. Aim for about 80% of it.

![A right-angled triangle between the shoulder of a robot and a book on a shelf. The long side is the reach R, the upright side is the height difference, and the side along the floor is d max.](images/mm-park.svg)

## Worked example 3: the top shelf
<!-- bite: 55133683-15ed-430d-b5fe-104aeb89dcef -->

**What we know:** $R = 1.0$ m, $h = 1.5$ m, $h_s = 0.9$ m. **What we want:** $d_{\max} = ?$, and a good distance $d = ?$

$$\begin{aligned}
d_{\max} &= \sqrt{R^2 - (h - h_s)^2} &&\text{put the values in} \\
d_{\max} &= \sqrt{1.0^2 - (1.5 - 0.9)^2} &&\text{subtract in the bracket} \\
d_{\max} &= \sqrt{1.0^2 - 0.6^2} &&\text{square the first} \\
d_{\max} &= \sqrt{1 - 0.6^2} &&\text{square the second} \\
d_{\max} &= \sqrt{1 - 0.36} &&\text{subtract} \\
d_{\max} &= \sqrt{0.64} &&\text{take the square root} \\
d_{\max} &= \mathbf{0.8 \text{ m}}
\end{aligned}$$

$$\begin{aligned}
d &= 0.8\,d_{\max} &&\text{put the value in} \\
d &= 0.8 \times 0.8 &&\text{multiply} \\
d &= \mathbf{0.64 \text{ m}}
\end{aligned}$$

The arm is 1 metre long, but for this shelf only 0.8 m of it counts along the floor.

**Your turn.** The bottom shelf is at $h = 0.1$ m. How far may the shoulder be?

<details><summary>Check</summary>

**What we know:** $R = 1.0$ m, $h = 0.1$ m, $h_s = 0.9$ m. **What we want:** $d_{\max} = ?$

$$\begin{aligned}
d_{\max} &= \sqrt{R^2 - (h - h_s)^2} &&\text{put the values in} \\
d_{\max} &= \sqrt{1.0^2 - (0.1 - 0.9)^2} &&\text{subtract in the bracket} \\
d_{\max} &= \sqrt{1.0^2 - (-0.8)^2} &&\text{square the first} \\
d_{\max} &= \sqrt{1 - (-0.8)^2} &&\text{square the second} \\
d_{\max} &= \sqrt{1 - 0.64} &&\text{subtract} \\
d_{\max} &= \sqrt{0.36} &&\text{take the square root} \\
d_{\max} &= \mathbf{0.6 \text{ m}}
\end{aligned}$$

</details>

![The top shelf at 1.5 metres leaves 0.8 metres along the floor, and the bottom shelf at 0.1 metres leaves only 0.6 metres.](images/mm-shelves.svg)

## A small error at the wheels
<!-- bite: c5a718d8-2098-4940-8e05-f724fb3e0f97 -->

The base says that it is parked. It isn't, not exactly. Localisation is often wrong by a few centimetres and a degree or two. What does that do to the hand?

A wrong **place** moves the hand by the same amount. A wrong **direction** swings it, and a longer arm swings further. In the worst case the two add up:

$$E = e + r\,\delta$$

- $e$ is the error in the place of the base, and $r$ is how far the hand is from the middle of the base.
- $\delta$ is the error in direction, in **radians**. Degrees become radians when you multiply by $0.01745$.

![Two copies of one robot seen from above. The second is turned by a small angle delta, and its hand has moved sideways by r times delta.](images/mm-error.svg)

## Worked example 4: will the hand miss the book?
<!-- bite: 32895285-6dd7-4fab-afb4-a3b47008534d -->

**What we know:** $e = 0.02$ m, $\delta = 2°$, $r = 0.8$ m. The open gripper forgives 0.01 m. **What we want:** $\delta = ?$ in radians, $E = ?$

$$\begin{aligned}
\delta &= \text{degrees} \times 0.01745 &&\text{put the value in} \\
\delta &= 2 \times 0.01745 &&\text{multiply} \\
\delta &= \mathbf{0.0349 \text{ rad}}
\end{aligned}$$

$$\begin{aligned}
E &= e + r\,\delta &&\text{put the values in} \\
E &= 0.02 + 0.8 \times 0.0349 &&\text{multiply} \\
E &= 0.02 + 0.0279 &&\text{add} \\
E &= \mathbf{0.0479 \text{ m}}
\end{aligned}$$

Nearly 5 cm, and the gripper forgives 1 cm. It will miss, or push the book off the shelf.

So this is the golden rule of the whole lesson: **drive with the map, and finish with the eyes.** The map brings the robot near. Then the camera on the hand finds the book, and visual servoing takes away the last 5 cm. A better map would cost far more than one more look.

![A bar for each part of the error, 2 centimetres from the place and 2.8 centimetres from the direction, next to the 1 centimetre that the gripper forgives.](images/mm-ex4.svg)

## Will it fall over?
<!-- bite: c0860c28-1f51-4a10-a0f2-3e08d6ea304f -->

A bolted arm can't fall. This one can. When the arm stretches forward, the front wheels become the middle of a seesaw. The heavy base sits on one side, and the arm and the load on the other. The robot stays up as long as the base wins:

$$m_b\,d_b \ge m_a\,d_a + m\,d$$

- $m_b$ is the mass of the base, and $d_b$ is how far its centre is **behind** the front wheels.
- $m_a$ and $d_a$ are the mass of the arm, and how far its centre is **in front** of them.
- $m$ and $d$ are the same for the load.

Every weight has the same $g$ in it, so $g$ cancels, and masses are enough.

![A robot whose front wheel is the balance point. The mass of the base acts behind it, and the masses of the arm and the load act in front of it.](images/mm-tip.svg)

## Worked example 5: the heaviest load
<!-- bite: 97543df9-a444-42a7-bf60-407e09005430 -->

**What we know:** $m_b = 30$ kg, $d_b = 0.25$ m; $m_a = 10$ kg, $d_a = 0.3$ m; $d = 0.75$ m. **What we want:** the biggest $m = ?$

$$\begin{aligned}
m_b\,d_b &= m_a\,d_a + m\,d &&\text{put the values in} \\
30 \times 0.25 &= 10 \times 0.3 + m \times 0.75 &&\text{multiply on the left} \\
7.5 &= 10 \times 0.3 + m \times 0.75 &&\text{multiply the first pair on the right} \\
7.5 &= 3 + m \times 0.75 &&\text{take 3 from both sides} \\
4.5 &= m \times 0.75 &&\text{divide both sides by 0.75} \\
\mathbf{6 \text{ kg}} &= m
\end{aligned}$$

With 6 kg it is just about to tip, so we would never allow so much. Take half, 3 kg, because the robot also brakes and rolls over small bumps.

And that is why the robot folds its arm before it drives: a small $d_a$ and a small $d$. It is not to look neat.

![A seesaw. On the left 7.5, from the base. On the right 3 from the arm and 4.5 from a load of 6 kilograms.](images/mm-ex5.svg)

## Who moves, the wheels or the arm?
<!-- bite: 086b4b1c-7414-477a-8fa0-ca791daf7ade -->

The hand must move forward at a speed $v$. The wheels can do it, or the arm, or both, since the speeds add:

$$v = v_b + v_a$$

One equation, and two unknowns. This is redundancy again. So we choose. Give each one a **cost**: $w_b$ for moving the heavy base, and $w_a$ for moving the arm. The cheapest way to share is

$$v_b = v\,\dfrac{w_a}{w_b + w_a}, \qquad v_a = v\,\dfrac{w_b}{w_b + w_a}$$

Look carefully: each one gets the **other** one's cost on top. The expensive one moves less, and that is what we want. (It comes from making $w_b v_b^2 + w_a v_a^2$ as small as possible.)

![An arrow for the speed of the hand is made of a short arrow for the base and a long one for the arm.](images/mm-share.svg)

## Worked example 6: sharing half a metre a second
<!-- bite: c290e19f-00b5-494d-ad0a-2ec7e961ba98 -->

The base is four times as costly to move as the arm.

**What we know:** $v = 0.5$ m/s, $w_b = 4$, $w_a = 1$. **What we want:** $v_b = ?$, $v_a = ?$

$$\begin{aligned}
v_b &= v\,\dfrac{w_a}{w_b + w_a} &&\text{put the values in} \\
v_b &= 0.5 \times \dfrac{1}{4 + 1} &&\text{add below} \\
v_b &= 0.5 \times \dfrac{1}{5} &&\text{divide} \\
v_b &= 0.5 \times 0.2 &&\text{multiply} \\
v_b &= \mathbf{0.1 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
v &= v_b + v_a &&\text{put the values in} \\
0.5 &= 0.1 + v_a &&\text{take 0.1 from both sides} \\
\mathbf{0.4 \text{ m/s}} &= v_a
\end{aligned}$$

When the arm is nearly stretched out, we raise $w_a$, and the wheels take over. That is you, getting up from the table when leaning is no longer enough.

![Bars for the two shares. With costs 4 and 1 the base moves at 0.1 and the arm at 0.4. With costs 1 and 4 it is the other way round.](images/mm-ex6.svg)

## One book, from start to finish
<!-- bite: 95099fe5-fba6-465e-80dc-6653574c6280 -->

1. **Plan.** Which shelf? Choose a parking place that can reach it, and that isn't blocked.
2. **Drive**, with the arm stowed, by the map.
3. **Stop**, and wait until it stands still.
4. **Look.** Find the shelf and the gap with the camera, and correct.
5. **Reach**, slowly near the end, softly, and by what the camera sees.
6. **Check.** Is the hand really empty? Is the book really standing?
7. **Stow** the arm, and only then drive on.

Each step can fail, so each step needs an answer to "and if not?". If the shelf isn't seen, move 20 cm and look again. If the book slips, stop and call the librarian.

This way is called **drive, then reach**. It is the simplest, and most robots start with it. The quicker way is **whole-body control**, where the wheels and the arm move at the same time and share the work as in example 6. It saves time, but every mistake of the wheels goes straight to the hand.

## Common pitfalls
<!-- bite: e7c61940-772f-4946-9cf8-ba26dd5505a2 -->

1. **Parking at full stretch.** There is nothing left for correcting.
2. **Forgetting the height.** A reach of 1 m is not 1 m along the floor.
3. **Using degrees in $r\,\delta$.** Two degrees is $0.0349$, not $2$.
4. **Measuring the seesaw from the middle of the robot.** Measure from the front wheels, because that is where it turns over.
5. **Driving with the arm out.** It hits door frames, and it tips.
6. **Trusting the map for the last 5 cm.** That is the camera's work.

## Check your understanding
<!-- bite: b7111acf-b090-4e99-99a2-fa7639ee154f -->

1. <!-- q: mcq id="b901d201" -->
   A robot with a stretched arm is parked so that the shelf is exactly at the end of its reach. What is wrong with that?

   - [ ] Nothing, it saves battery
   - [x] The arm has no room left to correct a small error
   - [ ] The base will slide sideways

   <details><summary>Answer</summary>

   The arm has no room left. A fully stretched arm is at a singularity, and it can't move any further out when the camera says "2 cm more".

   </details>

2. <!-- q: gap id="c2a5d6a3" answers="map;camera|eyes" -->
   A mobile manipulator drives with the ___, and finishes the last few centimetres with its ___.

   <details><summary>Answer</summary>

   Map, camera.

   </details>

3. <!-- q: mcq id="799f985a" -->
   A base has 3 freedoms, and the arm on it has 7. Placing a box anywhere at any angle needs 6. How many are spare?

   - [ ] 1
   - [ ] 3
   - [x] 4

   <details><summary>Answer</summary>

   4, because 3 and 7 make 10, and 10 take away 6 is 4.

   </details>

4. <!-- q: mcq id="af23136a" -->
   Which change makes a robot **less** likely to fall forward?

   - [x] Moving the battery further back in the base
   - [ ] Holding the load further from the body
   - [ ] Taking weight out of the base

   <details><summary>Answer</summary>

   Moving the battery back. It makes the arm of the seesaw on the base's side longer.

   </details>

5. <!-- q: open id="de312c23" -->
   Why is a small error in the direction of the base often worse than a small error in its place?

   <details><summary>Answer</summary>

   An error in place moves the hand by the same small amount. An error in direction swings the hand round the base, and the further out the hand is, the more it moves. With a hand 1 m away, each degree costs about 1.7 cm.

   </details>

## Check your understanding: worked problems
<!-- bite: c6e83841-b032-475c-a38f-b85575d3483f -->

1. <!-- q: exact id="1a48e8f4" answer="3.1" -->
   A robot stands at $(3, 5)$ on a map and faces $90°$, so $\cos\theta = 0$ and $\sin\theta = 1$. Its hand is 0.7 m in front of it and 0.1 m to its **right**, so $b = -0.1$. What is the $x$ of the hand, in metres?

   <details><summary>Answer</summary>

   **What we know:** $x_b = 3$, $a = 0.7$, $b = -0.1$, $\cos\theta = 0$, $\sin\theta = 1$. **What we want:** $x = ?$

   $$\begin{aligned}
   x &= x_b + a\cos\theta - b\sin\theta &&\text{put the values in} \\
   x &= 3 + 0.7 \times 0 - (-0.1) \times 1 &&\text{multiply the first pair} \\
   x &= 3 + 0 - (-0.1) \times 1 &&\text{multiply the second pair} \\
   x &= 3 + 0 - (-0.1) &&\text{taking away a minus is adding} \\
   x &= 3 + 0 + 0.1 &&\text{add} \\
   x &= \mathbf{3.1 \text{ m}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="cb712970" answer="1.2" -->
   An arm reaches 1.3 m, and its shoulder is 0.7 m above the floor. A cup stands at a height of 1.2 m. How far from the cup may the shoulder be, along the floor, in metres?

   <details><summary>Answer</summary>

   **What we know:** $R = 1.3$ m, $h = 1.2$ m, $h_s = 0.7$ m. **What we want:** $d_{\max} = ?$

   $$\begin{aligned}
   d_{\max} &= \sqrt{R^2 - (h - h_s)^2} &&\text{put the values in} \\
   d_{\max} &= \sqrt{1.3^2 - (1.2 - 0.7)^2} &&\text{subtract in the bracket} \\
   d_{\max} &= \sqrt{1.3^2 - 0.5^2} &&\text{square the first} \\
   d_{\max} &= \sqrt{1.69 - 0.5^2} &&\text{square the second} \\
   d_{\max} &= \sqrt{1.69 - 0.25} &&\text{subtract} \\
   d_{\max} &= \sqrt{1.44} &&\text{take the square root} \\
   d_{\max} &= \mathbf{1.2 \text{ m}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="a94734c6" answer="0.045" -->
   The base of a robot may be wrong by 0.01 m in place and by 0.05 rad in direction. Its hand is 0.7 m from the middle of the base. What is the worst error of the hand, in metres?

   <details><summary>Answer</summary>

   **What we know:** $e = 0.01$ m, $r = 0.7$ m, $\delta = 0.05$ rad. **What we want:** $E = ?$

   $$\begin{aligned}
   E &= e + r\,\delta &&\text{put the values in} \\
   E &= 0.01 + 0.7 \times 0.05 &&\text{multiply} \\
   E &= 0.01 + 0.035 &&\text{add} \\
   E &= \mathbf{0.045 \text{ m}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="5a14c5a0" answer="8" -->
   A base of 50 kg has its centre 0.2 m behind the front wheels. The arm is 12 kg, with its centre 0.3 m in front of them. What load, held 0.8 m in front of the wheels, would just tip the robot, in kg?

   <details><summary>Answer</summary>

   **What we know:** $m_b = 50$ kg, $d_b = 0.2$ m, $m_a = 12$ kg, $d_a = 0.3$ m, $d = 0.8$ m. **What we want:** $m = ?$

   $$\begin{aligned}
   m_b\,d_b &= m_a\,d_a + m\,d &&\text{put the values in} \\
   50 \times 0.2 &= 12 \times 0.3 + m \times 0.8 &&\text{multiply on the left} \\
   10 &= 12 \times 0.3 + m \times 0.8 &&\text{multiply the first pair on the right} \\
   10 &= 3.6 + m \times 0.8 &&\text{take 3.6 from both sides} \\
   6.4 &= m \times 0.8 &&\text{divide both sides by 0.8} \\
   \mathbf{8 \text{ kg}} &= m
   \end{aligned}$$

   </details>

5. <!-- q: exact id="60c76f6c" answer="0.45" -->
   A hand must move at 0.6 m/s. Moving the base costs 1, and moving the arm costs 3, because the arm is nearly stretched out. How fast should the base move, in m/s?

   <details><summary>Answer</summary>

   **What we know:** $v = 0.6$ m/s, $w_b = 1$, $w_a = 3$. **What we want:** $v_b = ?$

   $$\begin{aligned}
   v_b &= v\,\dfrac{w_a}{w_b + w_a} &&\text{put the values in} \\
   v_b &= 0.6 \times \dfrac{3}{1 + 3} &&\text{add below} \\
   v_b &= 0.6 \times \dfrac{3}{4} &&\text{divide} \\
   v_b &= 0.6 \times 0.75 &&\text{multiply} \\
   v_b &= \mathbf{0.45 \text{ m/s}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: e3d026e1-106d-4fca-a7b7-3df878dcedd6 -->

1. <!-- card: id="925f923d" --> What is a mobile manipulator?

   <details><summary>Answer</summary>

   A robot arm mounted on a base that can move, with the two controlled together.

   </details>

2. <!-- card: id="300fb696" --> How do you turn the hand's place from the base's frame into the map's frame?

   <details><summary>Answer</summary>

   Turn by $\theta$, then add the base: $x = x_b + a\cos\theta - b\sin\theta$ and $y = y_b + a\sin\theta + b\cos\theta$.

   </details>

3. <!-- card: id="7734184c" --> How far may the shoulder stand from a shelf?

   <details><summary>Answer</summary>

   $d_{\max} = \sqrt{R^2 - (h - h_s)^2}$. Park at about 80% of it.

   </details>

4. <!-- card: id="1e96e9c6" --> What is the worst error of the hand when the base is a little wrong?

   <details><summary>Answer</summary>

   $E = e + r\,\delta$, with $\delta$ in radians.

   </details>

5. <!-- card: id="44360b2d" --> When does a mobile manipulator tip forward?

   <details><summary>Answer</summary>

   When the arm and the load turn it about the front wheels more than the base holds it back: $m_a d_a + m d > m_b d_b$.

   </details>

6. <!-- card: id="317fa4d5" --> What is whole-body control?

   <details><summary>Answer</summary>

   The wheels and the arm move at the same time and share one movement, and the one that costs more moves less.

   </details>

## Practice — independent task
<!-- bite: 51ffa1ef-8cc3-4af3-bbd7-fec4f9e6fd07 -->

Be the robot. You need a tape measure and a book.

1. Measure your reach $R$ from shoulder to fist, and the height of your shoulder $h_s$.
2. Choose a high shelf and a low one. Work out $d_{\max}$ for each.
3. Stand at $d_{\max}$ with your back straight, and try to place the book. Then stand at 80% of it, and try again.
4. Now close your eyes, turn round once, and try to face the shelf again before you reach. How far did your fist miss, and how many degrees was that?

**Done when:** you have two distances that agree with what your arm could really do, and one sentence about step 4 that uses $r\,\delta$.

## Before moving on
<!-- bite: 0838ab92-7bf6-46c8-8945-2ffdd7a97cc2 -->

You are done when you can, with the lesson closed:

- [ ] Put a hand on the map from the base's place and direction.
- [ ] Choose a parking place for a shelf, and say why it isn't at full stretch.
- [ ] Work out the hand's worst error, and say what repairs it.
- [ ] Find the load that tips a robot.
- [ ] Share one speed between the wheels and the arm.

Our robot can go wherever there is a floor. But some clinics have no road at all in the rainy season. **Next:** [[robotics/23-unmanned-aerial-vehicles|Unmanned Aerial Vehicles]], robots that fly.

## Related
<!-- bite: 6367e257-5714-4464-81b1-f527d72df175 -->

- [[robotics/08-inverse-kinematics|Inverse Kinematics]]: which joint angles put the hand on the book
- [[robotics/07-jacobians-and-singularities|Jacobians and Singularities]]: why full stretch is a bad place to be
- [[robotics/16-ros-and-robot-software|ROS and Robot Software]]: the software that runs the base and the arm together

## About this lesson
<!-- bite: 3345ecea-520f-4902-9b6f-e1fc37dae186 -->

**Level:** Intermediate. **Covers:** counting freedoms, the hand's place on the map, base placement, how the base's error reaches the hand, tipping, sharing motion between the base and the arm, and the steps of one job. Part of the LAG-SSG 561 (Advanced Robotic Systems) outline in the [[unilag-ccmas-systems-engineering/index|UNILAG CCMAS Systems Engineering]] course guide. The library robot and its numbers are made up. The tipping check is for a robot that stands still on a flat floor; a moving one needs more room. Every worked number is checked, and every picture drawn, by `scripts/diagrams/mobile_manipulation.py`.
