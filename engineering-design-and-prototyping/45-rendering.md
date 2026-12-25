---
id: 38f64bbc-9c5f-43f9-a9ea-6b98a2cf4ce2
---

# Rendering

**Rendering turns a grey computer model into a picture that looks like a photo of something that doesn't exist yet.**

## Before you start
<!-- bite: c9310599-5702-4d75-88e9-4452b1ebac17 -->

- You know what a CAD model and a workspace are: [[engineering-design-and-prototyping/21-cad-packages|CAD Packages]].
- You can multiply and divide. The cosine of an angle comes from your calculator.

**What you will be able to do after this lesson:**

1. Name the four things that a render needs.
2. Tell a physical material from an appearance.
3. Work out how bright a surface is.
4. Choose the number of pixels for a print.
5. Estimate how long a render takes.

## What rendering is
<!-- bite: 1ed0a240-9d8d-4f4c-8310-c34c4cded171 -->

You want to sell a chair that you haven't built. Nobody pays for a grey shape on a screen. But show it in a sitting room, with wood grain and sunlight from the window, and they ask for the price.

> **Rendering is making a two-dimensional picture from a three-dimensional model by working out how light would fall on it.**

A finished picture is called a **render**. The program works like a photographer, so it needs four things:

1. **a model:** the shape;
2. **materials:** what each part is made of, or looks like;
3. **lights:** the sun, a lamp, or a picture of a sky;
4. **a camera:** where you stand, and what you look at.

![A model, its materials, the lights and a camera go in, and a picture comes out.](images/ren-four.svg)

## Two kinds of material
<!-- bite: c04ce142-8c53-41a3-a780-1a10062abb8d -->

This catches every beginner. In a CAD package one part has **two** materials:

1. **The physical material** gives it its density, strength and stiffness. It changes the **mass** and the **simulation**.
2. **The appearance** gives it its colour, shine and pattern. It changes only the **picture**.

![A steel bracket and the same bracket painted to look like wood: a different picture, and the same mass.](images/ren-two.svg)

So you can paint a steel gate to look like mahogany. It will still weigh as much as steel, and it will still rust.

## Worked example 1: the paint that weighs nothing
<!-- bite: 1aff9bc1-742e-4f58-9c0f-28394301a8c6 -->

**A bracket has a volume of 20 cm³. Its physical material is steel, 7.85 g/cm³. A designer gives it the appearance of oak, whose density is 0.75 g/cm³. What mass does the package report?**

Only the physical material counts:

$$\begin{aligned}
m &= \rho V &&\text{put the steel's values in} \\
&= 7.85 \times 20 &&\text{multiply} \\
&= \mathbf{157 \text{ g}}
\end{aligned}$$

Real oak would be only $0.75 \times 20 = \mathbf{15}$ g. If you want that, change the **physical** material.

![Two bars: 157 g for the steel bracket that looks like oak, and 15 g for real oak.](images/ren-ex1.svg)

## What an appearance is made of
<!-- bite: fdc95fc7-2db4-462d-984e-07d720bec69b -->

1. **Base colour:** the colour under white light.
2. **Roughness:** a rough surface, such as a brick, looks dull. A smooth one, such as chrome, shows reflections.
3. **Metal or not:** a metal's reflections take its own colour. Gold's reflections are golden.
4. **Transparency:** glass lets light through and bends it.
5. **Texture:** a picture wrapped round the part, such as wood grain or cloth.

![Five balls: plain, rough, shiny, clear and wooden.](images/ren-look.svg)

A real appearance has small faults: fine scratches, dust, slightly round edges. A perfectly clean picture looks false.

## How bright is a surface?
<!-- bite: bba5c211-fb2d-4181-a10c-6d653dd3f482 -->

Hold a book flat under the sun: bright. Tilt it, and the same light is spread over more of the page: darker.

> **Lambert's cosine law: the brightness of a dull surface grows with the cosine of the angle between the light and the line that stands straight up from the surface.**

$$B = B_0\cos\theta$$

- $B_0$ is the brightness when the light comes straight down.
- $\theta$ is how far the light is tilted from straight.
- The line that stands straight up from the surface is called the **normal**.

![Light straight down on a page, and light at 60 degrees that covers twice the length.](images/ren-lambert.svg)

## Worked example 2: a tilted roof
<!-- bite: 9fdbff97-5487-4932-93a5-9ed87e7c477e -->

**A roof has a brightness of 200 units when the light comes straight onto it. How bright is it when the light comes in at (i) 30°, (ii) 60°, (iii) 90° to the normal?**

(i)

$$\begin{aligned}
B &= B_0\cos\theta &&\text{put the values in} \\
&= 200 \times \cos30° &&\text{work out the cosine} \\
&= 200 \times 0.866 &&\text{multiply} \\
&= \mathbf{173} \text{ units}
\end{aligned}$$

(ii)

$$\begin{aligned}
B &= B_0\cos\theta &&\text{put the values in} \\
&= 200 \times \cos60° &&\text{work out the cosine} \\
&= 200 \times 0.5 &&\text{multiply} \\
&= \mathbf{100} \text{ units}
\end{aligned}$$

(iii) $\cos90° = 0$, so $B = \mathbf{0}$. The light only slides along the roof.

![The roof at three angles, getting darker: 173, 100 and 0.](images/ren-ex2.svg)

That is why the three sides of a cube never look equally bright. And that is what makes it look solid.

## Two ways to work out the light
<!-- bite: 2cae74d8-8b96-4c0c-abca-8d443e0f83da -->

1. **Rasterising** colours the triangles of the model one after another, and guesses the shadows and reflections with tricks. It is fast enough to follow your mouse. The normal modelling window does this.
2. **Ray tracing** follows single rays of light as they bounce round the scene. It is slow, but shadows, glass and mirrors come out right. The render workspace does this.

![A ray leaves the camera, hits a ball, bounces to the floor, and goes on to the lamp.](images/ren-ray.svg)

The rays are followed **backwards**, from the camera to the lamp. Most of the light from a lamp never reaches your eye, so following it from the lamp would be wasted work.

## Pixels: how big must the picture be?
<!-- bite: 2f2b3d84-878e-40f6-a982-fd12c3b52811 -->

A picture is made of small coloured squares called **pixels**. Printers count them in **dots per inch** (**dpi**), and one inch is 25.4 mm. Good prints use about 300 dpi.

$$\text{pixels} = \frac{\text{size in mm}}{25.4} \times \text{dpi}$$

![A strip one inch long with few pixels looks like stairs, and with many pixels looks smooth.](images/ren-dpi.svg)

## Worked example 3: a poster
<!-- bite: 0325a85f-439c-4535-a6a8-93bb54e4d5a8 -->

**A picture will be printed 254 mm wide and 190.5 mm high at 300 dpi. How many pixels does it need?**

$$\begin{aligned}
\text{pixels across} &= \frac{\text{size in mm}}{25.4} \times \text{dpi} &&\text{put the values in} \\
&= \frac{254}{25.4} \times 300 &&\text{divide} \\
&= 10 \times 300 &&\text{multiply} \\
&= \mathbf{3000}
\end{aligned}$$

$$\begin{aligned}
\text{pixels up} &= \frac{\text{size in mm}}{25.4} \times \text{dpi} &&\text{put the values in} \\
&= \frac{190.5}{25.4} \times 300 &&\text{divide} \\
&= 7.5 \times 300 &&\text{multiply} \\
&= \mathbf{2250}
\end{aligned}$$

That is $3000 \times 2250 = 6.75$ million pixels.

![A picture 10 inches by 7.5 inches, with 3000 by 2250 pixels.](images/ren-ex3.svg)

## Noise, and how long it takes
<!-- bite: 9d24bc5e-ebe3-49bd-b11e-650bc59167c2 -->

A ray tracer sends many rays through each pixel, in slightly different directions, and takes the average. Too few rays, and the picture is covered in grains, like sand. This is called **noise**.

- The **time** grows with pixels × rays.
- The noise shrinks only with the **square root** of the rays. To **halve** the noise you need **4 times** the rays.

$$\text{time} = \frac{\text{pixels} \times \text{rays per pixel}}{\text{rays per second}}$$

![Noise against rays per pixel: 4 times the rays, half the noise.](images/ren-noise.svg)

## Worked example 4: tea, or bed?
<!-- bite: 3af88234-193a-482e-a42d-508329ff2032 -->

**A computer follows 5 million rays per second. A picture has 1.5 million pixels. How long does it take with (i) 100 rays per pixel, (ii) half the noise of that?**

(i)

$$\begin{aligned}
\text{time} &= \frac{\text{pixels} \times \text{rays per pixel}}{\text{rays per second}} &&\text{put the values in} \\
&= \frac{1.5 \times 10^6 \times 100}{5 \times 10^6} &&\text{work it out} \\
&= \mathbf{30 \text{ seconds}}
\end{aligned}$$

(ii) Half the noise needs 4 times the rays, so it takes 4 times as long:

$$\begin{aligned}
\text{time} &= 4 \times 30 &&\text{multiply} \\
&= \mathbf{120 \text{ seconds}}
\end{aligned}$$

![Two bars: 30 seconds, and 120 seconds for half the noise.](images/ren-ex4.svg)

So make small, noisy test pictures while you move the lights. Do the big one at the end.

## Do it now: a photo of your bracket
<!-- bite: 2effbc9f-5609-4fe7-9d53-0f389448edc1 -->

1. Open the L bracket from [[engineering-design-and-prototyping/21-cad-packages|CAD Packages]], and go to the render workspace.
2. Set the **physical** material to steel. Note the mass.
3. Drag a painted, slightly rough **appearance** onto it. Check that the mass hasn't changed.
4. Choose a sky or a room as the light.
5. Place the camera a little above the part, so that you see three faces.
6. Make a small test picture. Fix the light. Then make the final one.

**Done when:** a friend asks, "Where did you buy it?"

![Three pictures of the bracket: the grey model, a noisy test and the final picture.](images/ren-steps.svg)

## Common pitfalls
<!-- bite: 091680a9-176e-42e7-a21a-378b3b3ec399 -->

- **Changing the appearance and expecting a new mass.** Change the physical material.
- **Light from the camera only.** Everything looks flat. Put the main light to one side.
- **Perfectly sharp edges.** Real edges are a little round, and catch the light. Add small fillets.
- **Making the final size first.** Test small.
- **Forgetting that it isn't a test.** A beautiful render says nothing about strength.

## Check your understanding
<!-- bite: 5cdede85-50b5-442a-8b51-5de65761774e -->

1. <!-- q: mcq id="56d65349" -->
   You change only the **appearance** of a part from steel to plastic. What happens to its mass in the package?

   - [ ] it falls
   - [ ] it rises
   - [x] it stays the same
   - [ ] it becomes zero

   <details><summary>Answer</summary>

   The appearance changes only the picture. The mass comes from the physical material.

   </details>

2. <!-- q: mcq id="437905b3" -->
   Which method gives correct reflections and shadows by following light?

   - [ ] rasterising
   - [x] ray tracing
   - [ ] extruding
   - [ ] hatching

   <details><summary>Answer</summary>

   It follows each ray as it bounces.

   </details>

3. <!-- q: gap id="5be51158" answers="model;materials;lights;camera" -->
   A render needs four things: a ___, its ___, some ___ and a ___.

   <details><summary>Answer</summary>

   Shape, look, light, and a place to look from.

   </details>

4. <!-- q: mcq id="4a752921" -->
   A surface looks dull and shows no reflections. Its roughness is

   - [x] high
   - [ ] low
   - [ ] zero
   - [ ] negative

   <details><summary>Answer</summary>

   A rough surface throws the light in all directions.

   </details>

5. <!-- q: open id="da11fa93" -->
   Why does a ray tracer follow the light backwards, from the camera?

   <details><summary>Answer</summary>

   Most rays that leave a lamp never reach the camera, so following them would waste work. Every ray that starts at the camera belongs to a pixel of the picture.

   </details>

## Check your understanding: worked problems
<!-- bite: 23cca849-833a-4a45-b566-e3c9df63ab58 -->

1. <!-- q: exact id="8731a90c" answer="1200" -->
   A picture will be printed 101.6 mm wide at 300 dpi. How many pixels wide must it be?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{pixels} &= \frac{\text{size in mm}}{25.4} \times \text{dpi} &&\text{put the values in} \\
   &= \frac{101.6}{25.4} \times 300 &&\text{divide} \\
   &= 4 \times 300 &&\text{multiply} \\
   &= \mathbf{1200}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="47ca7871" answer="75" -->
   A wall has a brightness of 150 units when the light comes straight onto it. How bright is it when the light comes in at 60° to the normal?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   B &= B_0\cos\theta &&\text{put the values in} \\
   &= 150 \times \cos60° &&\text{work out the cosine} \\
   &= 150 \times 0.5 &&\text{multiply} \\
   &= \mathbf{75} \text{ units}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="43060cd4" answer="80" -->
   A picture has 2 million pixels. The computer follows 10 million rays per second, and you want 400 rays per pixel. How long does it take, in seconds?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{time} &= \frac{\text{pixels} \times \text{rays per pixel}}{\text{rays per second}} &&\text{put the values in} \\
   &= \frac{2 \times 10^6 \times 400}{10 \times 10^6} &&\text{work it out} \\
   &= \mathbf{80 \text{ seconds}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="d5b81c57" answer="180" -->
   A test picture takes 20 seconds. How long does the same picture take with a **third** of the noise, in seconds?

   <details><summary>Answer</summary>

   A third of the noise needs $3^2 = 9$ times the rays.

   $$\begin{aligned}
   \text{time} &= 9 \times 20 &&\text{multiply} \\
   &= \mathbf{180 \text{ seconds}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 6b20afc9-d237-4d04-b44e-bf22faef1af2 -->

1. <!-- card: id="7edb4259" --> What is rendering?

   <details><summary>Answer</summary>

   Making a two-dimensional picture from a three-dimensional model by working out how light would fall on it.

   </details>

2. <!-- card: id="f6b7c7c9" --> What four things does a render need?

   <details><summary>Answer</summary>

   A model, materials, lights and a camera.

   </details>

3. <!-- card: id="0bdcb82c" --> Physical material or appearance: which one changes the mass?

   <details><summary>Answer</summary>

   The physical material.

   </details>

4. <!-- card: id="5e4750e9" --> State Lambert's cosine law.

   <details><summary>Answer</summary>

   $B = B_0\cos\theta$: a dull surface is brightest when the light comes straight onto it.

   </details>

5. <!-- card: id="bc779375" --> What is ray tracing?

   <details><summary>Answer</summary>

   Working out a picture by following rays of light as they bounce round the scene.

   </details>

6. <!-- card: id="63254b81" --> How do you halve the noise?

   <details><summary>Answer</summary>

   Use 4 times as many rays per pixel.

   </details>

7. <!-- card: id="ef69498b" --> How many pixels for a print?

   <details><summary>Answer</summary>

   Size in mm ÷ 25.4 × dpi.

   </details>

## Before moving on
<!-- bite: 012564b2-7a94-4037-a786-f892a36db933 -->

You are done when you can, with the lesson closed:

- [ ] Say what each of the two materials of a part changes.
- [ ] Work out the pixels for an A4 picture at 300 dpi.
- [ ] Make one render that you would show to a customer.

A program lets you choose oak, steel or glass with one click. A real part must be **made** of something, and that choice costs money and sometimes lives. **Next:** [[engineering-materials-and-the-environment/08-materials-selection-1|Materials Selection 1]].

## Related
<!-- bite: 099dc733-e0f1-4aab-92e2-e98f1d0a1dd8 -->

- [[computer-graphics/index|Computer Graphics]]: how the picture is worked out, in full

## About this lesson
<!-- bite: 5b0d5ced-0af2-4596-8767-1512e0f6a4a6 -->

**Level:** Foundation. **Covers:** model, materials, lights and camera; physical material and appearance; Lambert's cosine law; rasterising and ray tracing; pixels, noise and render time. Not run yet: the steps in "Do it now" weren't tried in a package while writing. Numbers and pictures: `scripts/diagrams/cad_and_materials.py`.
