---
id: 0183034a-7348-41ad-8b4f-48089ee7124f
---

# Kinematic Calibration

**A robot can go to the wrong place a thousand times, and be wrong by exactly the same amount every time.**

## Before you start
<!-- bite: 0a43ce88-9c34-4066-98a1-d5bc772019a2 -->

- You can find where a two-link arm's hand is from its joint angles: [[robotics/06-forward-kinematics-and-dh-parameters|Forward Kinematics]].
- You know why small joint errors grow on the way to the hand: [[mechatronics/29-serial-and-parallel-manipulators|Serial and Parallel Manipulators]].
- It helps to know how a robot's weights are found from measurements: [[robotics/09-dynamics|Dynamics]].

**After this lesson you will be able to:**

1. Tell accuracy from repeatability, and say which one calibration can fix.
2. Carry out the four steps of kinematic calibration.
3. Find a joint offset and link lengths from measurements, by hand and by least squares.
4. Choose good poses to measure, and check the result honestly.

## What kinematic calibration is
<!-- bite: 9d3eb253-5529-43fc-aff4-71b44322ee04 -->

A robot arm in a pharmacy drops tablets into bottles. The programmer gave it the drawing of the arm: the upper link is 400 mm, and the forearm is 300 mm. Every sum is right, and still the tablets land beside the bottle. They land 3 mm to the left, again and again, all day.

The robot isn't stupid. It believes a drawing, and the workshop cut the forearm 2 mm too long.

> **Kinematic calibration is the process of finding the true values of a robot's kinematic parameters, such as its link lengths and joint offsets, by measuring where its hand really goes, and putting those values into its model so that it becomes more accurate.**

Long, but every piece is something you already know:

1. **Kinematic** means about shape and position, not about force or weight.
2. **Parameter**: a number in the model that stays the same while the robot moves.
3. **Joint offset**: how far a joint really is from zero when its sensor says zero.

Nothing on the robot is bent or cut again. We only correct the numbers in its head.

## Think of it like this
<!-- bite: d99833ba-d5ff-4534-b06d-da45af0511e5 -->

You buy a wall clock, and it is always 5 minutes fast. You don't open it with a screwdriver. After checking it a few times against your phone, you know the 5 minutes, and from then on you take it away in your head. The clock is still "wrong", but you are never late again.

The arm is the clock, the measuring tool is your phone, and the 5 minutes are the parameters.

Where it stops matching: the clock is wrong by the same 5 minutes all day. An arm's error changes with its pose. That is why we look for the few wrong numbers behind all the errors, and not for the errors one by one.

## Terms used in kinematic calibration
<!-- bite: a24b1796-59c7-436c-81f4-af7495491815 -->

1. **Accuracy**: This is how close the hand comes to the place that you asked for.
2. **Repeatability**: This is how close the hand comes to its own earlier places when you send it to the same point again.
3. **Nominal value**: This is the value on the drawing.
4. **Pose**: This is one set of joint angles, and the place that the hand has there.
5. **Residual**: This is what is left between the measurement and the model after the best fit.
6. **Least squares**: This is the way to choose parameters that makes the sum of the squared residuals as small as possible.

## Accurate or only repeatable?
<!-- bite: 1c1d3021-6437-4252-a133-8c106fb815c1 -->

![Three targets. In the first the dots are far from the middle but close together: repeatable, not accurate. In the second they are spread around the middle: accurate on average, not repeatable. In the third they are close together in the middle: both.](images/kc-targets.svg)

- The first robot is **repeatable but not accurate**. It has a fixed error, and calibration removes it.
- The second one is **not repeatable**. Its error is different every time, from loose gears or a tired sensor. No number in the model can fix that.
- The third one is what we want.

So repeatability is the floor. After a perfect calibration, a robot can be as accurate as it is repeatable, and no better. That is why a data sheet that says only "repeatability 0.05 mm" has not told you how accurate the arm is.

## Worked example 1: what can calibration fix?
<!-- bite: 14793bdf-28a6-43f1-be32-1b29f423bb30 -->

The hand is sent to $x = 500$ mm five times. It lands at 503, 504, 503, 502 and 503 mm.

**What we know:** target 500 mm, five results. **What we want:** mean $= ?$, accuracy error $= ?$, repeatability $= ?$

$$\begin{aligned}
\text{mean} &= \dfrac{\text{sum of the results}}{\text{number of results}} &&\text{put the values in} \\
\text{mean} &= \dfrac{503 + 504 + 503 + 502 + 503}{5} &&\text{add on top} \\
\text{mean} &= \dfrac{2515}{5} &&\text{divide} \\
\text{mean} &= \mathbf{503 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
\text{accuracy error} &= \text{mean} - \text{target} &&\text{put the values in} \\
\text{accuracy error} &= 503 - 500 &&\text{subtract} \\
\text{accuracy error} &= \mathbf{3 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
\text{repeatability} &= \text{biggest distance from the mean} &&\text{put the values in} \\
\text{repeatability} &= 504 - 503 &&\text{subtract} \\
\text{repeatability} &= \mathbf{1 \text{ mm}}
\end{aligned}$$

Calibration can take away the 3 mm. The 1 mm stays.

(In a factory test there are 30 results, and the repeatability also counts their spread. The idea is the same.)

## Where do the errors come from?
<!-- bite: 3f2bdd61-7f76-4dfb-bdcd-5ee11b66ea85 -->

![A two-link arm drawn twice. The dashed one follows the drawing. The solid one has a longer forearm and a shoulder that starts a little above zero, so its hand is in another place.](images/kc-two-arms.svg)

| Error | Can calibration fix it? |
| :-- | :-- |
| A link is a little longer or shorter than drawn | yes |
| A joint isn't really at zero when its sensor says zero | yes |
| The base stands a little to one side, or the tool is a little longer | yes |
| Two joint axes that should be parallel are not | yes, with a fuller model |
| Loose gears (backlash) | no, it changes from time to time |
| The arm sags under a load, or grows when it is hot | not by kinematics alone |

Joint offsets are usually the biggest. A small angle at the shoulder is multiplied by the whole reach of the arm.

## Calibration on one page
<!-- bite: a6d17784-ce3d-4df6-a92a-db493826c7ec -->

1. **Model.** Write the hand's position with the parameters as letters. For a flat two-link arm:

$$x = l_1\cos\theta_1 + l_2\cos(\theta_1 + \theta_2), \qquad y = l_1\sin\theta_1 + l_2\sin(\theta_1 + \theta_2)$$

2. **Measure.** Send the arm to many poses, and measure where the hand really is.
3. **Identify.** Find the parameters that make the model agree with the measurements.
4. **Correct.** Put them in the controller. Then check with poses that you did **not** use in step 3.

**Traps:**

- You need at least as many measurements as unknowns. Take many more.
- The measuring tool must be better than the error you are chasing, by about ten times if you can.
- The robot must be repeatable first. Tighten the gears before you calibrate.

## How do we measure the hand?
<!-- bite: b40f0254-ff11-49c6-99c2-5a19de5a695b -->

- **A laser tracker** follows a small mirror on the hand. It is accurate to a few hundredths of a millimetre over many metres, and it costs more than most robots.
- **A camera** looks at a printed pattern on the hand. It is cheap, and good enough for many jobs.
- **A touch probe** on the hand touches a ball whose place is known.
- **Nothing at all.** Push the hand into the same fixed hole from many different poses. We may not know where the hole is, but we know that it is always the same place, and that is enough to find most of the parameters. This is called **closed-loop calibration**, because the arm, the hole and the table form a ring.

![Two ways to calibrate. On the left, a laser tracker watches a mirror on the hand. On the right, the hand sits in one fixed hole in two different poses.](images/kc-measure.svg)

## Worked example 2: one link, two unknowns
<!-- bite: ce6ec665-5c01-435e-ad9b-fb42dd65b6f3 -->

A single link should be 400 mm long. We send its joint to 0°. The hand should be at $(400, 0)$, and we measure $(403.75, 14.10)$ mm.

**What we know:** $x = 403.75$ mm, $y = 14.10$ mm. **What we want:** true length $l = ?$, joint offset $\delta = ?$

$$\begin{aligned}
l &= \sqrt{x^2 + y^2} &&\text{put the values in} \\
l &= \sqrt{403.75^2 + 14.10^2} &&\text{square the first} \\
l &= \sqrt{163{,}014 + 14.10^2} &&\text{square the second} \\
l &= \sqrt{163{,}014 + 199} &&\text{add} \\
l &= \sqrt{163{,}213} &&\text{take the square root} \\
l &= \mathbf{404.0 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
\tan\delta &= \dfrac{y}{x} &&\text{put the values in} \\
\tan\delta &= \dfrac{14.10}{403.75} &&\text{divide} \\
\tan\delta &= 0.0349 &&\text{take the inverse tangent} \\
\delta &= \mathbf{2.0°}
\end{aligned}$$

The link is 4 mm too long, and the joint sits 2° above its zero. From now on, when we want 30°, the controller must ask for 28°.

Which of the two did more harm? The length moved the hand 4 mm, and the 2° moved it 14 mm.

## Worked example 3: two links, two poses
<!-- bite: 505dfc62-b327-4034-af24-87dc9af17dda -->

Our pharmacy arm has $l_1 = 400$ and $l_2 = 300$ mm on its drawing. Its joints are good. We measure it in the pose where the shoulder is at 0° and the elbow at 90°, and find the hand at $(400.9,\ 302.0)$ mm.

**What we know:** $\theta_1 = 0°$, $\theta_2 = 90°$, $x = 400.9$ mm, $y = 302.0$ mm. **What we want:** $l_1 = ?$, $l_2 = ?$

$$\begin{aligned}
x &= l_1\cos\theta_1 + l_2\cos(\theta_1 + \theta_2) &&\text{put the angles in} \\
400.9 &= l_1\cos 0° + l_2\cos 90° &&\text{use cos 0° = 1 and cos 90° = 0} \\
\mathbf{400.9} &= l_1
\end{aligned}$$

$$\begin{aligned}
y &= l_1\sin\theta_1 + l_2\sin(\theta_1 + \theta_2) &&\text{put the angles in} \\
302.0 &= l_1\sin 0° + l_2\sin 90° &&\text{use sin 0° = 0 and sin 90° = 1} \\
\mathbf{302.0} &= l_2
\end{aligned}$$

At this pose each length has its own direction, so we can simply read them. Now a check with the arm stretched out, both joints at 0°. With these two lengths the model says 702.9 mm.

![The arm with its elbow at 90 degrees. The upper link points along x and gives 400.9 millimetres, and the forearm points along y and gives 302.0.](images/kc-elbow.svg)

But we measure 703.2 mm. So who is lying, the first pose or the second? Neither. Every measurement carries a little noise. We need a way to listen to all of them at once.

## Listening to every measurement
<!-- bite: 0889acdd-e5ef-4e99-830c-781fdd69a04a -->

Don't look for the parameters themselves. Look for the small **corrections** to the drawing, $\Delta$. For small corrections, the error of the hand is a straight-line sum of them, whatever the pose:

$$e = a\,\Delta$$

- $e$ is the measured place minus the place that the drawing gives.
- $a$ says how strongly this correction shows at this pose. For a shoulder offset it is the reach. For a length it is a cosine or a sine.

With one unknown and many measurements, the least-squares answer is:

$$\Delta = \dfrac{\sum a\,e}{\sum a^2}$$

It is an average in which a pose that shows the error strongly gets a louder voice. It is the same idea that gives the arm's weights in the dynamics lesson: there $\boldsymbol\tau = Y\boldsymbol\pi$, and here $\mathbf{e} = A\boldsymbol\Delta$.

## Worked example 4: a shoulder that isn't at zero
<!-- bite: 1056a70e-b630-4196-bb0f-97305cf83361 -->

The hand is always a little too high. We stretch the arm to three different reaches, and measure the error in height each time.

| Reach $a$ (m) | Error $e$ (mm) | $a \times e$ | $a^2$ |
| --: | --: | --: | --: |
| 0.3 | 3.2 | 0.96 | 0.09 |
| 0.4 | 3.9 | 1.56 | 0.16 |
| 0.5 | 5.1 | 2.55 | 0.25 |
| **Sum** | | **5.07** | **0.50** |

**What we know:** the two sums. **What we want:** the offset $\delta = ?$

$$\begin{aligned}
\delta &= \dfrac{\sum a\,e}{\sum a^2} &&\text{put the sums in} \\
\delta &= \dfrac{5.07}{0.50} &&\text{divide} \\
\delta &= \mathbf{10.1 \text{ mm per m}}
\end{aligned}$$

A millimetre in a metre is a thousandth of a radian, so this is 0.0101 rad. In degrees:

$$\begin{aligned}
\delta &= \text{radians} \times 57.3° &&\text{put the value in} \\
\delta &= 0.0101 \times 57.3° &&\text{multiply} \\
\delta &= \mathbf{0.58°}
\end{aligned}$$

![Three measured points of error against reach, and the line through zero that fits them best, with a slope of 10.1 millimetres per metre.](images/kc-fit.svg)

## Worked example 5: two unknowns at once
<!-- bite: 500492c0-3577-4af2-bde0-d236836cd5a3 -->

Back to the pharmacy arm and its three measurements. The errors from the drawing (400 and 300 mm) are:

| Pose | Measured error $e$ | It should equal |
| :-- | --: | :-- |
| 1: stretched out, along $x$ | $e_1 = 3.2$ mm | $\Delta l_1 + \Delta l_2$ |
| 2: elbow at 90°, along $x$ | $e_2 = 0.9$ mm | $\Delta l_1$ |
| 3: elbow at 90°, along $y$ | $e_3 = 2.0$ mm | $\Delta l_2$ |

**What we know:** three errors for two unknowns. **What we want:** $\Delta l_1 = ?$, $\Delta l_2 = ?$

Least squares makes one equation for each unknown. To get the equation of $\Delta l_1$, add up the rows that contain it, and do the same for $\Delta l_2$:

$$\begin{aligned}
(\Delta l_1 + \Delta l_2) + \Delta l_1 &= e_1 + e_2 &&\text{collect on the left} \\
2\Delta l_1 + \Delta l_2 &= e_1 + e_2 &&\text{put the values in} \\
2\Delta l_1 + \Delta l_2 &= 3.2 + 0.9 &&\text{add} \\
2\Delta l_1 + \Delta l_2 &= 4.1
\end{aligned}$$

$$\begin{aligned}
(\Delta l_1 + \Delta l_2) + \Delta l_2 &= e_1 + e_3 &&\text{collect on the left} \\
\Delta l_1 + 2\Delta l_2 &= e_1 + e_3 &&\text{put the values in} \\
\Delta l_1 + 2\Delta l_2 &= 3.2 + 2.0 &&\text{add} \\
\Delta l_1 + 2\Delta l_2 &= 5.2
\end{aligned}$$

Double the first one, then take the second one away from it:

$$\begin{aligned}
2\Delta l_1 + \Delta l_2 &= 4.1 &&\text{double every term} \\
4\Delta l_1 + 2\Delta l_2 &= 8.2 &&\text{take the second equation away} \\
3\Delta l_1 &= 8.2 - 5.2 &&\text{subtract} \\
3\Delta l_1 &= 3.0 &&\text{divide both sides by 3} \\
\Delta l_1 &= \mathbf{1.0 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
2\Delta l_1 + \Delta l_2 &= 4.1 &&\text{put 1.0 in} \\
2(1.0) + \Delta l_2 &= 4.1 &&\text{multiply} \\
2 + \Delta l_2 &= 4.1 &&\text{take 2 from both sides} \\
\Delta l_2 &= \mathbf{2.1 \text{ mm}}
\end{aligned}$$

So $l_1 = 401.0$ mm and $l_2 = 302.1$ mm. No measurement got exactly what it asked for, and each residual is only 0.1 mm.

(Adding up the rows works here because every number in front of a $\Delta$ is 1 or 0. In general, multiply each row by the number in front of that unknown, then add. That is $A^TA\boldsymbol\Delta = A^T\mathbf{e}$.)

## Did it work?
<!-- bite: b37301cb-4ca2-4348-8fb0-3b6567634619 -->

Don't check with the poses that you used. The fit was made to please them. Take a new one, with the shoulder at 0° and the elbow at 60°. There we measure $(552.1,\ 261.5)$ mm.

| | $x$ (mm) | $y$ (mm) | Distance from the measured place |
| :-- | --: | --: | --: |
| Drawing: 400, 300 | 550.0 | 259.8 | **2.7 mm** |
| Calibrated: 401.0, 302.1 | 552.05 | 261.6 | **0.1 mm** |

![Two bars for the error at the new pose. With the drawing it is 2.7 millimetres, and after calibration it is 0.1.](images/kc-before-after.svg)

The tablets now fall into the bottle, and nobody touched the arm.

## Which poses should we measure?
<!-- bite: 1938049f-cad7-4b88-894a-564f633f3c44 -->

Suppose that we had only measured with the arm stretched out, a hundred times. We would know that $\Delta l_1 + \Delta l_2$ is 3.1 mm, and we would never find out how to share it. Is the upper link too long, or the forearm? Both stories fit perfectly.

This is the same trouble as in the dynamics lesson: some parameters can't be told apart from some measurements. So:

1. **Bend every joint** through a wide range.
2. **Use many different poses**, and not many copies of one.
3. **Reach far** when you look for joint offsets, because a long reach shows them strongly.
4. **Measure where the robot will work.** The fit is best near the poses that it was given.

If two parameters can never be told apart, keep only one of them in the model.

## The same sums in code
<!-- bite: 294a4a58-e64a-403b-8397-bf5412940794 -->

A real arm has six joints and more than 20 parameters, so a computer does it. Here it is for our two lengths. Save it as `calib.py`, and run it with `python3 calib.py`:

```python
from math import cos, sin, radians

# shoulder and elbow (degrees), then the measured hand (mm)
poses = [(0, 0, 703.2, 0.0), (0, 90, 400.9, 302.0)]
l1, l2 = 400.0, 300.0                            # from the drawing

rows = []                                        # (a1, a2, error)
for t1, t2, x, y in poses:
    a, b = radians(t1), radians(t1 + t2)
    rows.append((cos(a), cos(b), x - l1 * cos(a) - l2 * cos(b)))
    rows.append((sin(a), sin(b), y - l1 * sin(a) - l2 * sin(b)))

p = sum(a * a for a, b, e in rows)
q = sum(a * b for a, b, e in rows)
r = sum(b * b for a, b, e in rows)
u = sum(a * e for a, b, e in rows)
v = sum(b * e for a, b, e in rows)
d = p * r - q * q                                # 0 means: these poses can't tell them apart
l1 += (r * u - q * v) / d
l2 += (p * v - q * u) / d
print(f"l1 = {l1:.1f} mm, l2 = {l2:.1f} mm")
```

It should print:

```text
l1 = 401.0 mm, l2 = 302.1 mm
```

Lengths enter the model in straight lines, so one round is enough. Joint offsets sit inside a sine, so there you repeat the round with the corrected values until nothing changes any more.

## Common pitfalls
<!-- bite: 40e88290-4cb6-4a71-ab26-f5863fa97c1a -->

1. **Calibrating a loose robot.** If it isn't repeatable, you are fitting noise.
2. **Checking with the same poses.** The error always looks small there.
3. **Mixing degrees and radians.** $e = a\,\delta$ needs $\delta$ in radians.
4. **Too many unknowns.** With as many unknowns as measurements, the residuals are zero and prove nothing.
5. **Calibrating once and for ever.** After a crash, a new motor or a new tool, do it again.

## Check your understanding
<!-- bite: 2f67095e-963a-4baf-95fe-61c619ad2209 -->

1. <!-- q: mcq id="d77941e5" -->
   A robot misses its target by 4 mm, and always by the same 4 mm to the right. What does it have?

   - [x] Good repeatability and poor accuracy
   - [ ] Poor repeatability and good accuracy
   - [ ] Poor repeatability and poor accuracy

   <details><summary>Answer</summary>

   Good repeatability, poor accuracy. A fixed error is the kind that calibration removes.

   </details>

2. <!-- q: mcq id="b1bb0703" -->
   Which of these can kinematic calibration **not** remove?

   - [ ] A link that is 1 mm too long
   - [ ] A joint that is 0.5° away from zero
   - [x] Loose gears that move the hand differently each time

   <details><summary>Answer</summary>

   Loose gears. Their error changes, so no fixed number in the model can describe it.

   </details>

3. <!-- q: gap id="bff1ad68" answers="model|modelling;measure|measurement;identify|identification;correct|correction|compensate|compensation" -->
   The four steps of kinematic calibration are: ___, ___, ___ and ___.

   <details><summary>Answer</summary>

   Model, measure, identify, correct.

   </details>

4. <!-- q: mcq id="46ab6a65" -->
   You measure a two-link arm only when it is stretched straight. What can you find?

   - [ ] Both lengths
   - [x] Only the sum of the two lengths
   - [ ] Nothing at all

   <details><summary>Answer</summary>

   Only the sum. Stretched out, one more millimetre in either link looks exactly the same.

   </details>

5. <!-- q: open id="2011cca7" -->
   Why must the check after a calibration use poses that were not used to find the parameters?

   <details><summary>Answer</summary>

   The parameters were chosen to make the error small at the poses that were used, so the error there looks good even when the model is wrong. New poses show whether the robot will be right in places it has not seen.

   </details>

## Check your understanding: worked problems
<!-- bite: 12328b1b-bd89-4e9e-87a3-e6b4de288a96 -->

1. <!-- q: exact id="a7b710f4" answer="2" -->
   A hand is sent to 250 mm four times, and lands at 252, 253, 251 and 252 mm. What is the accuracy error, in mm?

   <details><summary>Answer</summary>

   **What we know:** target 250 mm, four results. **What we want:** mean $= ?$, error $= ?$

   $$\begin{aligned}
   \text{mean} &= \dfrac{\text{sum of the results}}{\text{number of results}} &&\text{put the values in} \\
   \text{mean} &= \dfrac{252 + 253 + 251 + 252}{4} &&\text{add on top} \\
   \text{mean} &= \dfrac{1008}{4} &&\text{divide} \\
   \text{mean} &= 252 \text{ mm}
   \end{aligned}$$

   $$\begin{aligned}
   \text{error} &= \text{mean} - \text{target} &&\text{put the values in} \\
   \text{error} &= 252 - 250 &&\text{subtract} \\
   \text{error} &= \mathbf{2 \text{ mm}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="dd8cb24d" answer="6" -->
   The shoulder of an arm is 0.01 rad away from zero. The hand is 0.6 m from the shoulder. How far does the hand move from its right place, in mm?

   <details><summary>Answer</summary>

   **What we know:** $a = 0.6$ m, which is 600 mm; $\delta = 0.01$ rad. **What we want:** $e = ?$

   $$\begin{aligned}
   e &= a\,\delta &&\text{put the values in} \\
   e &= 600 \times 0.01 &&\text{multiply} \\
   e &= \mathbf{6 \text{ mm}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="13723fcf" answer="251" -->
   A two-link arm has its shoulder at 0° and its elbow at 90°. The hand is measured at $(251, 198)$ mm. What is the true length of the first link, in mm?

   <details><summary>Answer</summary>

   **What we know:** $\theta_1 = 0°$, $\theta_2 = 90°$, $x = 251$ mm. **What we want:** $l_1 = ?$

   $$\begin{aligned}
   x &= l_1\cos\theta_1 + l_2\cos(\theta_1 + \theta_2) &&\text{put the angles in} \\
   251 &= l_1\cos 0° + l_2\cos 90° &&\text{use cos 0° = 1 and cos 90° = 0} \\
   \mathbf{251} &= l_1
   \end{aligned}$$

   </details>

4. <!-- q: exact id="140f876c" answer="4" -->
   A shoulder offset is measured at two reaches: at 1 m the error is 4.4 mm, and at 2 m it is 7.8 mm. Find the offset by least squares, in mm per metre.

   <details><summary>Answer</summary>

   **What we know:** $a = 1$ and $2$ m, $e = 4.4$ and $7.8$ mm. **What we want:** $\delta = ?$

   $$\begin{aligned}
   \delta &= \dfrac{\sum a\,e}{\sum a^2} &&\text{put the values in} \\
   \delta &= \dfrac{1(4.4) + 2(7.8)}{1^2 + 2^2} &&\text{multiply the first pair} \\
   \delta &= \dfrac{4.4 + 2(7.8)}{1^2 + 2^2} &&\text{multiply the second pair} \\
   \delta &= \dfrac{4.4 + 15.6}{1^2 + 2^2} &&\text{add on top} \\
   \delta &= \dfrac{20}{1^2 + 2^2} &&\text{square 1} \\
   \delta &= \dfrac{20}{1 + 2^2} &&\text{square 2} \\
   \delta &= \dfrac{20}{1 + 4} &&\text{add below} \\
   \delta &= \dfrac{20}{5} &&\text{divide} \\
   \delta &= \mathbf{4 \text{ mm per m}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 26af0bed-c431-4e5c-b9dd-a8774f388f25 -->

1. <!-- card: id="916cb2ec" --> What is kinematic calibration?

   <details><summary>Answer</summary>

   Finding the true values of a robot's kinematic parameters by measuring where its hand really goes, and putting them into its model so that it becomes more accurate.

   </details>

2. <!-- card: id="0a7f022a" --> What is the difference between accuracy and repeatability?

   <details><summary>Answer</summary>

   Accuracy is how close the hand comes to the place you asked for. Repeatability is how close it comes to its own earlier places.

   </details>

3. <!-- card: id="03e2be84" --> Name the four steps of kinematic calibration.

   <details><summary>Answer</summary>

   Model, measure, identify, correct.

   </details>

4. <!-- card: id="77e4abd4" --> Give the least-squares answer for one correction $\Delta$, when $e = a\,\Delta$.

   <details><summary>Answer</summary>

   $\Delta = \dfrac{\sum a\,e}{\sum a^2}$.

   </details>

5. <!-- card: id="bf6a8708" --> What is closed-loop calibration?

   <details><summary>Answer</summary>

   Calibration without a measuring tool: the hand is put into the same fixed place from many different poses, and the parameters are chosen so that the model agrees that it is one place.

   </details>

## Practice — independent task
<!-- bite: e316866a-2e7d-48a8-a7c1-0242f077532d -->

Make an arm from two strips of cardboard, joined with a pin, and pin one end to a sheet of paper. Draw the angles with a protractor.

1. Decide on two "drawing" lengths, then cut the strips a few millimetres wrong, or ask a friend to do it.
2. Set four poses with the protractor, and measure where the end is with a ruler.
3. Find the two corrections by least squares.
4. Check with a fifth pose.

**Done when:** the calibrated model beats the drawing at the fifth pose, and you can say how repeatable your own hand was.

## Before moving on
<!-- bite: 8da7e940-218b-4a3a-a9a9-2f30ea4e6e63 -->

You are done when you can, with the lesson closed:

- [ ] Explain accuracy and repeatability with a target.
- [ ] List the four steps, and one trap in each.
- [ ] Find an offset or a length by least squares.
- [ ] Say why a stretched arm alone can't give both lengths.

Now the model tells the truth about the arm. But knowing where the hand is does not hold it there. **Next:** [[robotics/11-robot-control|Robot Control]], which drives each joint along its path.

## Related
<!-- bite: cf026c96-537a-4449-a950-83f4aa09219f -->

- [[robotics/09-dynamics|Dynamics]]: the same least squares, used to find weights and friction
- [[mechatronics/08-measurement-uncertainty|Measurement Uncertainty]]: how far you can trust the measuring tool

## About this lesson
<!-- bite: 0b159e33-da63-4400-8cde-97beee95edf7 -->

- **Not run yet:** `calib.py` hasn't been run, so its output here is what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".

**Level:** Intermediate. **Covers:** accuracy and repeatability, the sources of kinematic error, the four steps of calibration, least squares for offsets and link lengths, and the choice of poses. Part of the SSG 527 (Control of Robots and Human Arms) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. The measurements are made up, with easy numbers. Every worked number is checked, and every picture drawn, by `scripts/diagrams/arm_calibration.py`.
