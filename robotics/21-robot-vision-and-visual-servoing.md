---
id: 82713b94-694e-4fc3-857c-18ac4ef9c8d9
---

# Robot Vision and Visual Servoing

**A robot that keeps looking while it moves can reach the right place even when its measurements are a little wrong.**

## Before you start
<!-- bite: da942de4-6d35-40f3-951b-e307d806d62f -->

- You know what a camera gives a robot, and why it must be calibrated: [[robotics/02-sensors-and-perception|Sensors and Perception]].
- You know how a point in the camera's frame is moved into the robot's frame: [[robotics/05-rigid-body-transforms|Rigid Body Transforms]].
- You know how a hand speed becomes joint speeds: [[robotics/07-jacobians-and-singularities|Jacobians and Singularities]].
- You know what a delay does to a loop: [[robotics/12-human-operator-dynamics|Human Operator Dynamics]].

**After this lesson you will be able to:**

1. Go from a point in the world to a pixel, and back again.
2. Find how far away a thing is with two cameras.
3. Find the middle of an object in a small picture by hand.
4. Close a loop on the picture itself, choose its gain, and say when it will shake.

## What robot vision is
<!-- bite: 43d44fe4-6b1a-402a-9d44-5bed2fe6b362 -->

Until now, somebody always told the robot where to go. But in a mango packing house nobody can type in the place of every mango. They roll along the belt in any way they like. So how does the arm know where to put its hand?

It looks.

> **Robot vision is the use of cameras and computing to give a robot the information about its surroundings that it needs to act. Visual servoing is the use of that information, inside the control loop, to steer the robot's motion.**

Relax, "servoing" is only a fancy word for steering with feedback. The two halves:

1. **Vision** turns a picture into a few useful numbers, such as "ripe mango, 12 cm to the right, 50 cm away".
2. **Servoing** uses those numbers again and again while the arm moves, until the mango is where we want it in the picture.

![A robot arm with a camera on its hand looks at a mango on a belt. The picture goes to a block that finds the mango, and then to a block that steers the arm.](images/rv-loop.svg)

## Think of it like this
<!-- bite: 1db5939f-5407-4b3c-be55-37d91517d0e7 -->

A driver is reversing into a tight space, and a man stands behind the car. "Come, come, come... cut your hand... come... stop!" The driver doesn't know that the wall is 1.40 m away. Nobody measured anything. The man keeps looking at the gap, and keeps correcting, and the car goes in.

The other way is to get out, measure the space with a tape, get back in, close your eyes and drive exactly 1.40 m. If your tape is wrong, or your foot is heavy, you will meet the wall.

The first way is visual servoing. The second is called **look, then move**.

Where it stops matching: the man understands what a wall is. The camera only gives numbers, and somebody has to teach the robot which of them are the wall.

## Terms used in robot vision
<!-- bite: 1b457757-286c-4947-85ec-d1e3fb2cd785 -->

1. **Pixel**: This is one small square of the picture. Its place is $(u, v)$: $u$ counts to the right, and $v$ counts **down**.
2. **Focal length**: This is written $f$. It says how strongly the camera enlarges. We give it in pixels.
3. **Depth**: This is written $Z$. It is how far a thing is in front of the camera.
4. **Feature**: This is something in the picture that we can find again and again, such as a corner, a sticker, or the middle of a mango.
5. **Eye-in-hand**: The camera sits on the robot's hand and moves with it.
6. **Eye-to-hand**: The camera stands still, and watches the robot and the work.

## From the world to a pixel
<!-- bite: 0de59865-34bf-47fc-a678-fe6e2cca6ce1 -->

A thing looks bigger when it is near, and smaller when it is far. The whole camera is in that sentence:

$$u = u_0 + \dfrac{f X}{Z}, \qquad v = v_0 + \dfrac{f Y}{Z}$$

- $X$ is how far the thing is to the right of the camera's middle line, and $Y$ is how far below it.
- $Z$ is its depth.
- $(u_0, v_0)$ is the pixel in the middle of the picture.

This is called the **pinhole camera model**. We only divide by the depth, enlarge by $f$, and count from the middle pixel.

![The pinhole camera. A mango at a distance X to the right and Z ahead sends a line through the camera's centre, which meets the picture f X over Z pixels from the middle.](images/rv-pinhole.svg)

## Worked example 1: where does the mango appear?
<!-- bite: e1351a52-15aa-424f-a7fb-0b3073c4f16f -->

**What we know:** $f = 800$ pixels, middle pixel $u_0 = 320$; the mango is at $X = 0.10$ m and $Z = 0.5$ m. **What we want:** $u = ?$

$$\begin{aligned}
u &= u_0 + \dfrac{f X}{Z} &&\text{put the values in} \\
u &= 320 + \dfrac{800 \times 0.10}{0.5} &&\text{multiply on top} \\
u &= 320 + \dfrac{80}{0.5} &&\text{divide} \\
u &= 320 + 160 &&\text{add} \\
u &= \mathbf{480}
\end{aligned}$$

The mango is 160 pixels to the right of the middle. Now let the hand go up until the mango is 1 m away. The same 10 cm becomes only 80 pixels. The mango didn't move. The picture changed because the camera did.

## Worked example 2: from the pixel back to metres
<!-- bite: 7a51a57f-5865-4e83-bbbe-74dcc77198ad -->

The robot needs the other direction. The camera sees a mango at $u = 260$, and it is 0.6 m away.

**What we know:** $f = 800$, $u_0 = 320$, $u = 260$, $Z = 0.6$ m. **What we want:** $X = ?$

$$\begin{aligned}
u &= u_0 + \dfrac{f X}{Z} &&\text{put the values in} \\
260 &= 320 + \dfrac{800 X}{0.6} &&\text{take 320 from both sides} \\
-60 &= \dfrac{800 X}{0.6} &&\text{multiply both sides by 0.6} \\
-36 &= 800 X &&\text{divide both sides by 800} \\
\mathbf{-0.045 \text{ m}} &= X
\end{aligned}$$

The minus sign means to the left, by 4.5 cm.

But notice what we had to be given: the depth. One pixel only tells you a **direction**. A small mango nearby and a big one far away can fill the same pixels. So where do we get $Z$?

![Two mangoes, a small one near the camera and a big one far away, on the same two lines from the camera. They fill the same part of the picture.](images/rv-depth.svg)

## How far away is it?
<!-- bite: eb80dd9c-e4b9-4800-8116-0ee1f7fb0cdd -->

- **The table is known.** The belt is always 0.6 m below the camera, so $Z = 0.6$. This is the cheapest answer, and many factories stop here.
- **The size is known.** A printed square of 5 cm shows its depth by how small it looks.
- **A depth camera** measures it for every pixel.
- **Two cameras**, side by side, as with your two eyes. Hold up a finger, and close one eye and then the other. The finger jumps. The nearer it is, the more it jumps:

$$Z = \dfrac{f B}{d}$$

- $B$ is the distance between the two cameras, called the **baseline**.
- $d$ is the jump in pixels, called the **disparity**: $d = u_{\text{left}} - u_{\text{right}}$.

![Two cameras a distance B apart look at one mango. It is at pixel 400 in the left picture and at 304 in the right one, so it jumps 96 pixels.](images/rv-stereo.svg)

## Worked example 3: depth from two cameras
<!-- bite: bc437ca1-d2e1-4849-94b4-867d3fce61d7 -->

**What we know:** $f = 800$, $B = 0.06$ m, $u_{\text{left}} = 400$, $u_{\text{right}} = 304$. **What we want:** $d = ?$, $Z = ?$

$$\begin{aligned}
d &= u_{\text{left}} - u_{\text{right}} &&\text{put the values in} \\
d &= 400 - 304 &&\text{subtract} \\
d &= \mathbf{96 \text{ pixels}}
\end{aligned}$$

$$\begin{aligned}
Z &= \dfrac{f B}{d} &&\text{put the values in} \\
Z &= \dfrac{800 \times 0.06}{96} &&\text{multiply on top} \\
Z &= \dfrac{48}{96} &&\text{divide} \\
Z &= \mathbf{0.5 \text{ m}}
\end{aligned}$$

**Your turn.** Another mango jumps by only 40 pixels. How far is it?

<details><summary>Check</summary>

**What we know:** $f = 800$, $B = 0.06$ m, $d = 40$. **What we want:** $Z = ?$

$$\begin{aligned}
Z &= \dfrac{f B}{d} &&\text{put the values in} \\
Z &= \dfrac{800 \times 0.06}{40} &&\text{multiply on top} \\
Z &= \dfrac{48}{40} &&\text{divide} \\
Z &= \mathbf{1.2 \text{ m}}
\end{aligned}$$

</details>

For something very far the jump is less than one pixel, and then two cameras can't tell 50 m from 80 m. Your eyes can't either.

## Finding the mango in the picture
<!-- bite: 3a27b59e-2901-41dc-b792-f03b5890025f -->

If the mango is yellow and the belt is black, it is easy:

1. **Threshold.** Mark every pixel that is yellow enough with 1, and every other pixel with 0.
2. **Group** the ones that touch each other. Each group is called a **blob**.
3. **Take the middle** of the blob. It is the average of its pixels:

$$\bar u = \dfrac{\sum u}{n}, \qquad \bar v = \dfrac{\sum v}{n}$$

- $n$ is the number of pixels in the blob. It also tells you the size, so throw away the tiny blobs, because they are only noise.

## Worked example 4: the middle of a blob
<!-- bite: b2765504-8508-4ec9-bcd7-a1f543c4099c -->

![A small grid of pixels. Row 2 has pixels 3 and 4 lit, row 3 has pixels 2, 3, 4 and 5, and row 4 has pixels 3 and 4. A cross marks the middle at 3.5 and 3.](images/rv-blob.svg)

**What we know:** 8 lit pixels: row 2 has $u = 3, 4$; row 3 has $u = 2, 3, 4, 5$; row 4 has $u = 3, 4$. **What we want:** $\bar u = ?$, $\bar v = ?$

$$\begin{aligned}
\bar u &= \dfrac{\sum u}{n} &&\text{put the values in} \\
\bar u &= \dfrac{3 + 4 + 2 + 3 + 4 + 5 + 3 + 4}{8} &&\text{add on top} \\
\bar u &= \dfrac{28}{8} &&\text{divide} \\
\bar u &= \mathbf{3.5}
\end{aligned}$$

$$\begin{aligned}
\bar v &= \dfrac{\sum v}{n} &&\text{put the values in} \\
\bar v &= \dfrac{2 + 2 + 3 + 3 + 3 + 3 + 4 + 4}{8} &&\text{add on top} \\
\bar v &= \dfrac{24}{8} &&\text{divide} \\
\bar v &= \mathbf{3}
\end{aligned}$$

The middle is between two pixels, and that is fine. An average over many pixels is finer than one pixel.

## When colour is not enough: learning to see
<!-- bite: be46295f-918f-4798-8253-16ba6493fff3 -->

Then comes a green mango on green leaves, with the evening sun in the lens. What is the rule now? Nobody can write it down. So we don't write it. We show the computer thousands of pictures in which people have drawn a box round each mango, and it finds the rule by itself. This is **machine learning**, and for pictures it is usually a **convolutional neural network**.

A robot uses it for three questions:

1. **What is it, and where?** A **detector** gives a box and a name, such as "mango, 93% sure".
2. **Which pixels belong to it?** This is **segmentation**. It gives the exact shape.
3. **Where should I hold it?** A **grasp network** looks at the picture and gives a score to many ways of gripping. The robot tries the best one. If it drops the mango, that is one more example to learn from.

Learning finds the thing. The geometry that you have just done still says where it is, and the control loop still moves the arm. And test it with pictures it has never seen, at your place, in your light. A network that was trained on clean pictures from a shop gets a shock in a dusty packing house.

## Look once, or keep looking?
<!-- bite: b80e585b-385b-4d19-b40e-c775fd5f84b3 -->

| | Look, then move | Visual servoing |
| :-- | :-- | :-- |
| How | one picture, work out the place, go there | a new picture many times a second |
| If the mango rolls | it misses | it follows |
| If the calibration is a bit wrong | it misses by that much | it still arrives |
| What it needs | a well-calibrated arm and camera | quick vision with little delay |

And when we servo, what do we call "the error"? There are two answers:

- **Position-based (PBVS)**: from the picture, work out where the mango is in metres, and make the error in **metres** zero. The hand moves in a nice straight line, but a bad calibration sends it to a slightly wrong place.
- **Image-based (IBVS)**: say where the mango should be in the **picture**, and make the error in **pixels** zero. A bad calibration only bends the way there. But the hand may take a strange path, and the mango can leave the picture.

## Servoing on one page
<!-- bite: 039143c0-4586-42f7-bb84-1e657406a8d6 -->

For a camera on the hand that slides sideways over a flat belt:

1. **Error**, in pixels: $e = u - u^*$, where $u^*$ is where the mango should be.
2. **How the picture moves.** When the camera moves to the right at a speed $v_x$, everything in the picture moves to the **left**:

$$\dot u = -\dfrac{f}{Z}\,v_x$$

3. **The law.** Move towards the mango, faster when the error is bigger:

$$v_x = \lambda\,\dfrac{Z}{f}\,e$$

4. **The result.** Put 3 into 2, and $\dot e = -\lambda e$. The error melts away, like the charge of a capacitor.
5. **In steps.** With a new picture every $T$ seconds, $e_{\text{next}} = (1 - \lambda T)\,e$.

**Traps:**

- $\lambda$ is a gain, in 1/s. Too big, and with the camera's delay the hand shakes.
- $Z$ in step 3 may be a guess. If it is wrong by 20%, the hand is only 20% too quick or too slow.
- The number $-\dfrac{f}{Z}$ is the smallest **image Jacobian**. It turns the camera's speed into the feature's speed.

## Worked example 5: one step of the loop
<!-- bite: 8e2f733a-eb07-4c5f-83a5-89f57503c605 -->

The mango is at pixel 400, and it should be at 320, right under the hand.

**What we know:** $u = 400$, $u^* = 320$, $f = 800$, $Z = 0.5$ m, $\lambda = 2$ per second. **What we want:** $e = ?$, $v_x = ?$

$$\begin{aligned}
e &= u - u^* &&\text{put the values in} \\
e &= 400 - 320 &&\text{subtract} \\
e &= \mathbf{80 \text{ pixels}}
\end{aligned}$$

$$\begin{aligned}
v_x &= \lambda\,\dfrac{Z}{f}\,e &&\text{put the values in} \\
v_x &= 2 \times \dfrac{0.5}{800} \times 80 &&\text{divide} \\
v_x &= 2 \times 0.000625 \times 80 &&\text{multiply 2 by 0.000625} \\
v_x &= 0.00125 \times 80 &&\text{multiply} \\
v_x &= \mathbf{0.10 \text{ m/s}}
\end{aligned}$$

The hand moves to the right at 10 cm a second. The next picture will show a smaller error, and then it will slow down by itself.

## Worked example 6: how many pictures does it need?
<!-- bite: ad1c8c8f-b871-440e-acd8-86da547f85e5 -->

**What we know:** $e = 80$ pixels, $\lambda = 2$ per second, $T = 0.1$ s. **What we want:** the error after 3 pictures $= ?$

First, what is left after each picture:

$$\begin{aligned}
\text{left} &= 1 - \lambda T &&\text{put the values in} \\
\text{left} &= 1 - 2 \times 0.1 &&\text{multiply} \\
\text{left} &= 1 - 0.2 &&\text{subtract} \\
\text{left} &= \mathbf{0.8}
\end{aligned}$$

$$\begin{aligned}
e_{\text{next}} &= 0.8 e &&\text{put 80 in, for the first picture} \\
e_1 &= 0.8 \times 80 &&\text{multiply} \\
e_1 &= 64 &&\text{multiply by 0.8 again} \\
e_2 &= 51.2 &&\text{multiply by 0.8 again} \\
e_3 &= \mathbf{41 \text{ pixels}}
\end{aligned}$$

After 10 pictures, which is one second, 9 pixels are left. With $\lambda = 5$ the arm keeps only half each time, and it is there in under a second. So why not take $\lambda = 50$? Look at the picture.

![Three curves of the error against time. With a gain of 2 it falls smoothly. With 5 and no delay it falls quicker. With 5 and a picture that is three frames late, it swings to the other side and back, and the swings grow.](images/rv-gains.svg)

## The same loop in code
<!-- bite: 241b4aad-968b-4568-8946-7cd751f491f3 -->

Cameras are late. The picture must be taken, sent and understood, and that is often 0.1 s or more. Save this as `servo.py`, and run it with `python3 servo.py`:

```python
f, Z, T = 800, 0.5, 0.1                  # pixels, metres, seconds for each picture

def servo(gain, late, Z_guess=0.5, steps=30):
    e, seen = 80.0, [80.0] * (late + 1)  # pixels; the pictures still on their way
    path = [e]
    for _ in range(steps):
        v = gain * Z_guess / f * seen[0]  # act on the oldest picture
        e -= f / Z * v * T                # the picture moves
        seen = seen[1:] + [e]
        path.append(e)
    return path

for gain, late, guess in ((2, 0, 0.5), (2, 0, 0.6), (5, 0, 0.5), (2, 3, 0.5), (5, 3, 0.5)):
    p = servo(gain, late, guess)
    print(f"gain {gain}, late {late}, Z guess {guess}: after 1 s {p[10]:.0f}, after 3 s {p[30]:.0f} pixels")
```

It should print:

```text
gain 2, late 0, Z guess 0.5: after 1 s 9, after 3 s 0 pixels
gain 2, late 0, Z guess 0.6: after 1 s 5, after 3 s 0 pixels
gain 5, late 0, Z guess 0.5: after 1 s 0, after 3 s 0 pixels
gain 2, late 3, Z guess 0.5: after 1 s -15, after 3 s -1 pixels
gain 5, late 3, Z guess 0.5: after 1 s 60, after 3 s -71 pixels
```

The second line has a wrong depth, and it still arrives. That is the beauty of closing the loop. The last line has the same quick gain as the third one, but the picture is late. It never settles: each swing past the mango is bigger than the one before. It is Ngozi's slow network again, and the cure is the same: lower the gain, or make the picture arrive earlier.

## What goes wrong
<!-- bite: a42ebeae-28f7-44ea-97cc-cefd84bda106 -->

- **The mango leaves the picture.** Then there is no error to steer by. Stop, move back and look again.
- **The hand covers the mango** in the last few centimetres. Finish with touch, or with a blind move of a known length.
- **The light changes.** Bring your own lamp, and shade the sun.
- **Too few features.** One point fixes two numbers, right-left and up-down. To place a hand in all 6 freedoms, you need at least 3 points, and people use 4 or more, because 3 can fool you.
- **The picture is slower than the arm.** Let the joints run their own fast loops, and let the camera only correct the target.

## Common pitfalls
<!-- bite: c860abb5-c624-499d-bebc-0da5efab3967 -->

1. **Forgetting the depth.** A pixel alone is a direction, not a place.
2. **Counting $v$ upwards.** In a picture it grows downwards.
3. **Subtracting $u_0$ too late.** Take the middle pixel away before you divide by $f$.
4. **Mixing the two errors.** PBVS uses metres, and IBVS uses pixels.
5. **Tuning the gain on a computer with no delay.** The real camera is late.

## Check your understanding
<!-- bite: 2a0eb412-deb7-4a45-9bf1-d8de2c0ec4dd -->

1. <!-- q: mcq id="7f1e7296" -->
   One camera sees an orange in the middle of its picture. What can the robot know for certain?

   - [ ] Its place in metres
   - [x] Its direction from the camera
   - [ ] Its real size

   <details><summary>Answer</summary>

   Its direction. A small orange nearby and a big one far away can fill the same pixels, so depth and size need something more.

   </details>

2. <!-- q: gap id="5b3f9d45" answers="pixels;metres|meters" -->
   Image-based servoing makes an error in ___ zero, and position-based servoing makes an error in ___ zero.

   <details><summary>Answer</summary>

   Pixels, metres.

   </details>

3. <!-- q: mcq id="2d3e5c34" -->
   A camera on a robot's hand moves to the right. Which way does a cup on the table move in the picture?

   - [x] To the left
   - [ ] To the right
   - [ ] It stays

   <details><summary>Answer</summary>

   To the left. That is the minus sign in the image Jacobian. Turn your head to the right, and see it for yourself.

   </details>

4. <!-- q: mcq id="935f2dee" -->
   A visual servo loop works well at first. Then a slower computer is put in, and the hand begins to swing. What is the first thing to try?

   - [ ] Raise the gain
   - [x] Lower the gain
   - [ ] Calibrate the camera again

   <details><summary>Answer</summary>

   Lower the gain. The slower computer adds delay, and a loop with more delay can only bear a smaller gain.

   </details>

5. <!-- q: open id="161b33b7" -->
   The robot thinks that a box is 0.6 m away, but it is 0.5 m away. Why does "look, then move" miss it, while image-based servoing still arrives?

   <details><summary>Answer</summary>

   Look, then move uses the wrong depth once to work out a place, and goes to that wrong place with nothing to correct it. In servoing the depth only changes the speed of the hand. The hand keeps moving until the error in the picture is zero, and that is the right place whatever the depth was.

   </details>

## Check your understanding: worked problems
<!-- bite: 906cf03f-cea7-40e0-9ecb-fe868d99737f -->

1. <!-- q: exact id="d8b9f73f" answer="450" -->
   A camera has $f = 600$ pixels and its middle pixel is $u_0 = 300$. A bottle is 0.2 m to the right and 0.8 m ahead. At which $u$ does it appear?

   <details><summary>Answer</summary>

   **What we know:** $f = 600$, $u_0 = 300$, $X = 0.2$ m, $Z = 0.8$ m. **What we want:** $u = ?$

   $$\begin{aligned}
   u &= u_0 + \dfrac{f X}{Z} &&\text{put the values in} \\
   u &= 300 + \dfrac{600 \times 0.2}{0.8} &&\text{multiply on top} \\
   u &= 300 + \dfrac{120}{0.8} &&\text{divide} \\
   u &= 300 + 150 &&\text{add} \\
   u &= \mathbf{450}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="28367983" answer="1.5" -->
   Two cameras are 0.1 m apart, with $f = 750$ pixels. A box is at $u = 420$ in the left picture and at $u = 370$ in the right one. How far away is it, in metres?

   <details><summary>Answer</summary>

   **What we know:** $f = 750$, $B = 0.1$ m, $u_{\text{left}} = 420$, $u_{\text{right}} = 370$. **What we want:** $Z = ?$

   $$\begin{aligned}
   d &= u_{\text{left}} - u_{\text{right}} &&\text{put the values in} \\
   d &= 420 - 370 &&\text{subtract} \\
   d &= 50
   \end{aligned}$$

   $$\begin{aligned}
   Z &= \dfrac{f B}{d} &&\text{put the values in} \\
   Z &= \dfrac{750 \times 0.1}{50} &&\text{multiply on top} \\
   Z &= \dfrac{75}{50} &&\text{divide} \\
   Z &= \mathbf{1.5 \text{ m}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="daf8c6d4" answer="0.15" -->
   A camera on a hand has $f = 500$ pixels and is 0.5 m above a table. A nut appears 50 pixels to the right of where it should be. With $\lambda = 3$ per second, how fast should the hand move, in m/s?

   <details><summary>Answer</summary>

   **What we know:** $f = 500$, $Z = 0.5$ m, $e = 50$ pixels, $\lambda = 3$ per second. **What we want:** $v_x = ?$

   $$\begin{aligned}
   v_x &= \lambda\,\dfrac{Z}{f}\,e &&\text{put the values in} \\
   v_x &= 3 \times \dfrac{0.5}{500} \times 50 &&\text{divide} \\
   v_x &= 3 \times 0.001 \times 50 &&\text{multiply 3 by 0.001} \\
   v_x &= 0.003 \times 50 &&\text{multiply} \\
   v_x &= \mathbf{0.15 \text{ m/s}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="86333cac" answer="0.4" -->
   A servo loop has $\lambda = 4$ per second and takes a picture every 0.15 s, with no delay. What part of the error is left after each picture?

   <details><summary>Answer</summary>

   **What we know:** $\lambda = 4$ per second, $T = 0.15$ s. **What we want:** $\text{left} = ?$

   $$\begin{aligned}
   \text{left} &= 1 - \lambda T &&\text{put the values in} \\
   \text{left} &= 1 - 4 \times 0.15 &&\text{multiply} \\
   \text{left} &= 1 - 0.6 &&\text{subtract} \\
   \text{left} &= \mathbf{0.4}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 53860f7a-a5ae-4d40-b15c-8b4286b54959 -->

1. <!-- card: id="c32cbb0b" --> Write the pinhole model for $u$.

   <details><summary>Answer</summary>

   $u = u_0 + \dfrac{f X}{Z}$, with $f$ in pixels.

   </details>

2. <!-- card: id="31879620" --> How does the jump between two cameras give the depth?

   <details><summary>Answer</summary>

   $Z = \dfrac{f B}{d}$. A big jump means that the thing is near.

   </details>

3. <!-- card: id="e470605b" --> What is visual servoing?

   <details><summary>Answer</summary>

   Steering a robot with what its camera sees, inside the control loop, again and again while it moves.

   </details>

4. <!-- card: id="12623be8" --> What is the difference between eye-in-hand and eye-to-hand?

   <details><summary>Answer</summary>

   In eye-in-hand the camera rides on the robot's hand. In eye-to-hand it stands still and watches.

   </details>

5. <!-- card: id="49a852f2" --> What does an image Jacobian do?

   <details><summary>Answer</summary>

   It turns the camera's speed into the speed of a feature in the picture. For sideways motion it is $-\dfrac{f}{Z}$.

   </details>

## Practice — independent task
<!-- bite: 1a61f665-c8bd-4575-af81-3c9593050c19 -->

You need a phone, a ruler and a coin.

1. **Find $f$.** Put the ruler exactly 0.50 m from the phone and photograph it. Count how many pixels 0.10 m takes. Then $f = \dfrac{\text{pixels} \times 0.50}{0.10}$.
2. Photograph the coin at a distance that a friend knows and you don't. Measure its width in the picture, and work out the depth from its real width.
3. Compare with your friend's tape measure.
4. In `servo.py`, set `late` to 3 and find the biggest gain that still brings the error under 5 pixels in 3 seconds.

**Done when:** you have $f$ for your phone, a depth that is right within 10%, and the gain from step 4.

## Before moving on
<!-- bite: 0738256c-f816-4886-9340-06a8529a6bb7 -->

You are done when you can, with the lesson closed:

- [ ] Go from metres to pixels and back, and say why you need the depth.
- [ ] Find a depth from two cameras, and a middle from a small grid.
- [ ] Write the servoing law, and work out one step.
- [ ] Explain PBVS and IBVS to somebody, with one weakness of each.

The arm can now follow what it sees, but it is still bolted to the floor. What if the mango is in the next room? **Next:** [[robotics/22-mobile-manipulation|Mobile Manipulation]], an arm on wheels.

## Related
<!-- bite: 5eb8c5ad-0c9f-4093-bad9-353cb0a91454 -->

- [[machine-learning/09-computer-vision/index|Computer Vision]]: how a network learns to find things in pictures
- [[robotics/26-machine-learning-in-robotics|Machine Learning in Robotics]]: learning to grasp and to move
- [[robotics/11-robot-control|Robot Control]]: the fast loops under the servo loop

## About this lesson
<!-- bite: 845881b4-c998-4f2c-b63c-5e3df41a2515 -->

- **Not run yet:** `servo.py` hasn't been run, so its output here is what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".

**Level:** Intermediate. **Covers:** the pinhole camera, depth from two cameras, blobs, learned detectors and grasps, look-then-move against servoing, position-based and image-based servoing, the image Jacobian for sideways motion, and the effect of delay. Part of the LAG-SSG 556 (Control of Robots and Human Arms) outline in the [[unilag-ccmas-systems-engineering/index|UNILAG CCMAS Systems Engineering]] course guide. The servoing law follows the usual form in the tutorial by François Chaumette and Seth Hutchinson (2006). Every worked number is checked, and every picture drawn, by `scripts/diagrams/robot_vision.py`.
