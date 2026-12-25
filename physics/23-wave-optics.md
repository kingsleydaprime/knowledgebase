---
id: bde58748-59fc-4341-905f-2096b78c6e91
---

# Wave Optics

**Where rays fail, waves explain: the colours of a rainbow, a soap bubble and the back of a CD.**

## Before you start
<!-- bite: 57e5cbc9-67a8-4eae-99a3-c6ed2d2eda49 -->

- You know path difference, coherence and diffraction: [[physics/17-superposition-interference-and-diffraction|Superposition, Interference and Diffraction]].
- You know Snell's law and the refractive index: [[physics/21-light-reflection-and-refraction|Light, Reflection and Refraction]].

**What you will be able to do after this lesson:**

1. Say why a prism makes colours.
2. Use Huygens' principle.
3. Find the wavelength of light from its fringes.
4. Use a diffraction grating.

## What wave optics is
<!-- bite: cc4a58de-c37c-4149-96ba-abb22397e006 -->

> **Wave optics is the study of light as a wave: its dispersion, interference, diffraction and polarisation.**

Ray optics works when everything is much bigger than the wavelength: windows, mirrors, lenses. When gaps and layers get as small as light's own waves, less than a thousandth of a millimetre, the waves show themselves.

![Large things: rays. Tiny things: waves.](images/wop-what.svg)

## Dispersion: why a prism makes colours
<!-- bite: 6ab41e32-1701-44c8-af14-317f632effba -->

Light that looks white is a mix of all colours. In glass, each colour has its own speed. So $n$ is a little different for each one: violet is slowest and bends the most, and red bends the least.

> **Dispersion is the splitting of white light into its colours, because the refractive index depends on the wavelength.**

The colours in order: red, orange, yellow, green, blue, indigo, violet. (Remember **ROY G BIV**.) In a rainbow, every raindrop is the prism.

![White light enters a prism and leaves as a fan from red to violet.](images/wop-prism.svg)

## Bending by a prism
<!-- bite: 195d79c3-5dba-48c2-aab2-739791cad3b9 -->

A prism with the angle $A$ at its top turns a ray by the angle $D$, the **deviation**. $D$ is smallest when the ray goes through evenly, the same on both sides. Then

$$n = \frac{\sin\frac{A + D}{2}}{\sin\frac A2}$$

This is the best way to measure $n$. For a thin prism (a small $A$), it becomes the easy $D = (n - 1)A$.

![A ray through a prism with the angles A and D.](images/wop-deviation.svg)

## Worked example 1: measure the glass
<!-- bite: 77cf919b-68c7-428a-8c7a-2af9b4728676 -->

**A prism with $A = 60°$ turns yellow light by at least 40°. Find $n$.**

$A = 60°$, $D = 40°$, $n = ?$.

$$\begin{aligned}
n &= \frac{\sin\frac{A + D}{2}}{\sin\frac A2} &&\text{put the values in} \\
&= \frac{\sin\left(\frac{60° + 40°}{2}\right)}{\sin\left(\frac{60°}{2}\right)} &&\text{add on top} \\
&= \frac{\sin\left(\frac{100°}{2}\right)}{\sin\left(\frac{60°}{2}\right)} &&\text{divide 100° by 2} \\
&= \frac{\sin 50°}{\sin\left(\frac{60°}{2}\right)} &&\text{find sin 50°} \\
&= \frac{0.7660}{\sin\left(\frac{60°}{2}\right)} &&\text{divide 60° by 2} \\
&= \frac{0.7660}{\sin 30°} &&\text{find sin 30°} \\
&= \frac{0.7660}{0.5} &&\text{divide} \\
&= \mathbf{1.53}
\end{aligned}$$

![The prism of 60° with a deviation of 40°.](images/wop-ex1.svg)

## Worked example 2: how wide is the fan?
<!-- bite: 8ea818d9-156f-45e5-b3cb-44fb8ab4dabc -->

**A thin prism has $A = 10°$. Its glass has $n = 1.514$ for red and 1.532 for blue. By how much does it split them?**

$n = 1.514$, $A = 10°$, $D = ?$.

$$\begin{aligned}
D &= (n - 1)A &&\text{put the values in} \\
&= (1.514 - 1) \times 10° &&\text{subtract in the bracket} \\
&= 0.514 \times 10° &&\text{multiply} \\
&= 5.14°
\end{aligned}$$

$n = 1.532$, $A = 10°$, $D = ?$.

$$\begin{aligned}
D &= (n - 1)A &&\text{put the values in} \\
&= (1.532 - 1) \times 10° &&\text{subtract in the bracket} \\
&= 0.532 \times 10° &&\text{multiply} \\
&= 5.32°
\end{aligned}$$

The fan is $5.32° - 5.14° = \mathbf{0.18°}$ wide.

![Red leaves at 5.14° and blue at 5.32°.](images/wop-ex2.svg)

## Huygens' principle
<!-- bite: 47a6e76e-54cf-4fb5-b84b-3c9f6fd0eff9 -->

How does a wave know where to go next? In 1678 Huygens gave a simple answer. Draw a line along a crest: that is a **wavefront**. Now let every point on it make a small new wave.

> **Huygens' principle: every point on a wavefront is a source of small secondary waves, which spread out at the speed of the wave. The new wavefront is the line that touches them all in front.**

- **In the open:** the small waves join into a new straight front.
- **At a narrow gap:** only one or two points are left, so the wave comes out **round**. That is diffraction.
- **Into glass at a slant:** the small waves on the glass side are slower, so the front turns. That is refraction, and it gives Snell's law.

![A flat front with its small waves, and a round wave behind a gap.](images/wop-huygens.svg)

## Young's two slits
<!-- bite: de1ab993-eeae-4ae9-b006-89a40b876b16 -->

In 1801 Thomas Young let light from **one** source go through two very narrow slits. Both slits get the same wave, so they are coherent. On the screen he saw bright and dark lines: **fringes**. Particles can't do that. Light is a wave!

A fringe is bright where the path difference is a whole number of wavelengths:

$$d\sin\theta = n\lambda$$

On the screen, the distance from one bright fringe to the next is

$$y = \frac{\lambda D}{d}$$

- $d$ is the distance between the slits, less than a millimetre.
- $D$ is the distance from the slits to the screen, some metres.

![Two slits, a screen with fringes, and d, D and y.](images/wop-young.svg)

## Where the fringe formula comes from
<!-- bite: 9839a18f-6990-4c63-b747-2b33004f3690 -->

Look at a bright fringe at a height $y$ on the screen. The angle is tiny, so $\sin\theta$ and $\tan\theta$ are almost equal, and $\tan\theta = \dfrac yD$.

$$\begin{aligned}
d\sin\theta &= \lambda &&\text{for the first bright fringe; put y/D in for sin θ} \\
\frac{dy}{D} &= \lambda &&\text{multiply both sides by D, and divide by d} \\
y &= \mathbf{\frac{\lambda D}{d}}
\end{aligned}$$

A longer wavelength or slits that are closer together make the fringes wider.

![The small triangle at the slits and the big triangle to the screen have the same angle.](images/wop-derive.svg)

## Worked example 3: how far apart are the fringes?
<!-- bite: 1052b9f6-517b-41ad-ba83-419c7f455eeb -->

**Light of 600 nm goes through slits 0.50 mm apart. The screen is 2.0 m away. Find the fringe spacing.**

$\lambda = 600 \times 10^{-9}$ m, $D = 2.0$ m, $d = 0.50 \times 10^{-3}$ m, $y = ?$.

$$\begin{aligned}
y &= \frac{\lambda D}{d} &&\text{put the values in, in metres} \\
&= \frac{600 \times 10^{-9} \times 2.0}{0.50 \times 10^{-3}} &&\text{multiply on top} \\
&= \frac{1.2 \times 10^{-6}}{0.50 \times 10^{-3}} &&\text{divide} \\
&= 2.4 \times 10^{-3} \text{ m} &&\text{change to mm} \\
&= \mathbf{2.4 \text{ mm}}
\end{aligned}$$

![Fringes 2.4 mm apart.](images/wop-ex3.svg)

## Worked example 4: what colour is it?
<!-- bite: bed60cc9-f203-4e64-8311-829614b0eb16 -->

**Slits 0.40 mm apart make fringes on a screen 1.5 m away. From the first to the eleventh bright fringe is 22.1 mm. Find the wavelength.**

From the 1st to the 11th there are **10** gaps.

$\text{whole distance} = 22.1$ mm, $\text{gaps} = 10$, $y = ?$.

$$\begin{aligned}
y &= \frac{\text{whole distance}}{\text{gaps}} &&\text{put the values in} \\
&= \frac{22.1}{10} &&\text{divide} \\
&= 2.21 \text{ mm}
\end{aligned}$$

$y = 2.21 \times 10^{-3}$ m, $d = 0.40 \times 10^{-3}$ m, $D = 1.5$ m, $\lambda = ?$.

$$\begin{aligned}
y &= \frac{\lambda D}{d} &&\text{multiply both sides by d} \\
yd &= \lambda D &&\text{divide both sides by D} \\
\lambda &= \frac{yd}{D} &&\text{put the values in, in metres} \\
&= \frac{2.21 \times 10^{-3} \times 0.40 \times 10^{-3}}{1.5} &&\text{multiply on top} \\
&= \frac{8.84 \times 10^{-7}}{1.5} &&\text{divide} \\
&= 5.89 \times 10^{-7} \text{ m} &&\text{change to nm} \\
&= \mathbf{589 \text{ nm}}
\end{aligned}$$

That is yellow: a sodium lamp, like the old street lights.

![Eleven fringes with ten gaps.](images/wop-ex4.svg)

## Colours of thin films
<!-- bite: 9b17b060-7202-478f-a36d-812fa0e49fc9 -->

A soap bubble has no paint. Light is reflected from the front of the thin soap skin, and again from its back. These two waves interfere. For one thickness red is strong and blue cancels, and a little lower down it is the other way round. So you see colours that move as the soap runs down.

A drop of oil on a wet road does the same. The purple coat on camera lenses uses it to **kill** reflections: its thickness is a quarter of a wavelength, so the two waves cancel.

![Two reflections from a thin film: one from the top and one from the bottom.](images/wop-film.svg)

## Diffraction at one slit
<!-- bite: d7a7f0ef-d5d3-417a-8f07-416d6fb9052d -->

Light through one narrow slit of width $a$ spreads out. In the middle is a wide bright band, with dark lines on each side, and weaker bands beyond them. The first dark line is at

$$a\sin\theta = \lambda$$

A **narrower** slit makes a **wider** band. Strange, but true: squeeze light, and it spreads.

This puts a limit on every instrument. The light through a lens or an eye spreads a little, so two points that are very close melt into one. That's why no light microscope can show an atom.

![The brightness behind one slit: a wide bright middle and small bands beside it.](images/wop-slit.svg)

## Worked example 5: one narrow slit
<!-- bite: 2fdbf7b6-7d00-4aac-8ba8-1b9ac869ede0 -->

**Light of 500 nm goes through a slit 0.10 mm wide. How wide is the bright middle on a screen 2.0 m away?**

$\lambda = 500 \times 10^{-9}$ m, $a = 0.10 \times 10^{-3}$ m, $\sin\theta = ?$.

$$\begin{aligned}
a\sin\theta &= \lambda &&\text{divide both sides by a} \\
\sin\theta &= \frac\lambda a &&\text{put the values in} \\
&= \frac{500 \times 10^{-9}}{0.10 \times 10^{-3}} &&\text{divide} \\
&= 5.0 \times 10^{-3}
\end{aligned}$$

The angle is tiny, so the first dark line is $2.0 \times 5.0 \times 10^{-3} = 0.010$ m from the middle. There is one on each side, so the bright middle is $2 \times 0.010 = 0.020$ m, or **20 mm** wide.

![The middle band from −10 mm to +10 mm.](images/wop-ex5.svg)

## The diffraction grating
<!-- bite: b51967cd-c714-4809-acc4-6afcd0a437ef -->

Now take not two slits but thousands, side by side. That is a **diffraction grating**. The bright lines are at the same angles as for two slits, but they become very thin and sharp:

$$d\sin\theta = n\lambda$$

- $n$ is the **order**: 0 is the middle, 1 is the first line on each side, and so on.
- A grating with $N$ lines per metre has $d = \dfrac1N$.

Each colour has its own angle, so a grating splits light even better than a prism. The back of a CD is one. Scientists read the light of the stars with it, and know what they are made of.

![Light through a grating: orders 0, 1 and 2 on each side.](images/wop-grating.svg)

## Worked example 6: 500 lines in each millimetre
<!-- bite: b8e439da-0cc5-45ad-8bad-10ffacd83b86 -->

**A grating has 500 lines per mm. Light of 600 nm falls on it. Find the angles of the first and second orders. How many orders are there?**

$N = 500\,000$ lines per metre, $d = ?$.

$$\begin{aligned}
d &= \frac1N &&\text{put N = 500,000 lines per metre in} \\
&= \frac{1}{500\,000} &&\text{divide} \\
&= 2.0 \times 10^{-6} \text{ m}
\end{aligned}$$

$n = 1$, $\lambda = 600 \times 10^{-9}$ m, $d = 2.0 \times 10^{-6}$ m, $\theta_1 = ?$.

$$\begin{aligned}
\sin\theta &= \frac{n\lambda}{d} &&\text{put the values in} \\
&= \frac{1 \times 600 \times 10^{-9}}{2.0 \times 10^{-6}} &&\text{multiply on top} \\
&= \frac{6 \times 10^{-7}}{2.0 \times 10^{-6}} &&\text{divide} \\
&= 0.3 &&\text{take the inverse sine} \\
\theta_1 &= \mathbf{17.5°}
\end{aligned}$$

$n = 2$, $\lambda = 600 \times 10^{-9}$ m, $d = 2.0 \times 10^{-6}$ m, $\theta_2 = ?$.

$$\begin{aligned}
\sin\theta &= \frac{n\lambda}{d} &&\text{put the values in} \\
&= \frac{2 \times 600 \times 10^{-9}}{2.0 \times 10^{-6}} &&\text{multiply on top} \\
&= \frac{1.2 \times 10^{-6}}{2.0 \times 10^{-6}} &&\text{divide} \\
&= 0.6 &&\text{take the inverse sine} \\
\theta_2 &= \mathbf{36.9°}
\end{aligned}$$

A sine can't be more than 1. $n = 3$ gives 0.90, and $n = 4$ gives 1.20. So the highest order is **3**.

![Orders at 0°, 17.5°, 36.9° and 64.2°.](images/wop-ex6.svg)

## Common pitfalls
<!-- bite: 88fe7ae5-55c6-487e-b2f9-dd22fe88627c -->

- **Eleven fringes, eleven gaps.** No: ten gaps.
- **Mixing mm, nm and m.** Change everything to metres first.
- **"Red bends the most in a prism."** Violet does. But in a **grating** red goes out the farthest, because its $\lambda$ is the longest.
- **Calling $a\sin\theta = \lambda$ a bright line.** For one slit it is the first **dark** one.
- **Using the number of lines as $d$.** $d$ is one divided by it.

## Check your understanding
<!-- bite: 5fb93fc1-d77f-41ff-9ac8-d92dbb239d73 -->

1. <!-- q: mcq id="119e3b4f" -->
   In a glass prism, which colour is turned the most?

   - [ ] red
   - [ ] yellow
   - [ ] green
   - [x] violet

   <details><summary>Answer</summary>

   Violet has the biggest refractive index.

   </details>

2. <!-- q: mcq id="4e940bdf" -->
   You move Young's two slits closer together. The fringes

   - [x] get farther apart
   - [ ] get closer together
   - [ ] stay as they are
   - [ ] disappear

   <details><summary>Answer</summary>

   $y = \frac{\lambda D}{d}$: a smaller $d$ gives a bigger $y$.

   </details>

3. <!-- q: gap id="7eed44d6" answers="secondary;wavefront" -->
   Huygens said that every point on a ___ makes small ___ waves.

   <details><summary>Answer</summary>

   The new front is the line that touches all these small waves.

   </details>

4. <!-- q: open id="4e6075ef" -->
   Why did Young use one lamp behind two slits, and not two lamps?

   <details><summary>Answer</summary>

   Two lamps aren't coherent, so their pattern would change too quickly to see. Both slits get the light of the same source, so they are always in step.

   </details>

## Check your understanding: worked problems
<!-- bite: 7b38a363-1787-4c72-b0cf-3b380b83700c -->

1. <!-- q: exact id="92a2f4af" answer="1.5" -->
   A prism with $A = 60°$ has a smallest deviation of 37.2°. Find $n$, to 2 significant figures.

   <details><summary>Answer</summary>

   $A = 60°$, $D = 37.2°$, $n = ?$.

   $$\begin{aligned}
   n &= \frac{\sin\frac{A + D}{2}}{\sin\frac A2} &&\text{put the values in} \\
   &= \frac{\sin\left(\frac{60° + 37.2°}{2}\right)}{\sin\left(\frac{60°}{2}\right)} &&\text{add on top} \\
   &= \frac{\sin\left(\frac{97.2°}{2}\right)}{\sin\left(\frac{60°}{2}\right)} &&\text{divide 97.2° by 2} \\
   &= \frac{\sin 48.6°}{\sin\left(\frac{60°}{2}\right)} &&\text{find sin 48.6°} \\
   &= \frac{0.7501}{\sin\left(\frac{60°}{2}\right)} &&\text{divide 60° by 2} \\
   &= \frac{0.7501}{\sin 30°} &&\text{find sin 30°} \\
   &= \frac{0.7501}{0.5} &&\text{divide} \\
   &= \mathbf{1.50}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="2cd5fdb0" answer="1.8" -->
   Light of 450 nm goes through two slits 0.25 mm apart. The screen is 1.0 m away. Find the fringe spacing in mm.

   <details><summary>Answer</summary>

   $\lambda = 450 \times 10^{-9}$ m, $D = 1.0$ m, $d = 0.25 \times 10^{-3}$ m, $y = ?$.

   $$\begin{aligned}
y &= \frac{\lambda D}{d} &&\text{put the values in, in metres} \\
&= \frac{450 \times 10^{-9} \times 1.0}{0.25 \times 10^{-3}} &&\text{multiply on top} \\
&= \frac{4.5 \times 10^{-7}}{0.25 \times 10^{-3}} &&\text{divide} \\
&= \mathbf{1.8 \times 10^{-3} \text{ m}}
\end{aligned}$$

   That is 1.8 mm.

   </details>

3. <!-- q: open id="7694362b" -->
   Light of 640 nm falls on a grating with 400 lines per mm. Find the angle of the second order.

   <details><summary>Answer</summary>

   $N = 400\,000$ lines per metre, $d = ?$.

   $$\begin{aligned}
   d &= \frac1N &&\text{put the values in} \\
   &= \frac{1}{400\,000} &&\text{divide} \\
   &= 2.5 \times 10^{-6} \text{ m}
   \end{aligned}$$

   $n = 2$, $\lambda = 640 \times 10^{-9}$ m, $d = 2.5 \times 10^{-6}$ m, $\theta_2 = ?$.

   $$\begin{aligned}
\sin\theta &= \frac{n\lambda}{d} &&\text{put the values in} \\
&= \frac{2 \times 640 \times 10^{-9}}{2.5 \times 10^{-6}} &&\text{multiply on top} \\
&= \frac{1.28 \times 10^{-6}}{2.5 \times 10^{-6}} &&\text{divide} \\
&= 0.512 &&\text{take the inverse sine} \\
\theta_2 &= \mathbf{30.8°}
\end{aligned}$$

   </details>

4. <!-- q: open id="a4525a8e" -->
   Light falls on a slit 0.20 mm wide. On a screen 3.0 m away, the first dark line is 9.0 mm from the middle. Find the wavelength.

   <details><summary>Answer</summary>

   The angle is tiny, so $\sin\theta$ is nearly $\dfrac yD$.

   $y = 9.0 \times 10^{-3}$ m, $D = 3.0$ m, $\sin\theta = ?$.

   $$\begin{aligned}
   \sin\theta &= \frac yD &&\text{put the values in} \\
   &= \frac{9.0 \times 10^{-3}}{3.0} &&\text{divide} \\
   &= 3.0 \times 10^{-3}
   \end{aligned}$$

   $a = 0.20 \times 10^{-3}$ m, $\sin\theta = 3.0 \times 10^{-3}$, $\lambda = ?$.

   $$\begin{aligned}
   \lambda &= a\sin\theta &&\text{put the values in} \\
   &= 0.20 \times 10^{-3} \times 3.0 \times 10^{-3} &&\text{multiply} \\
   &= \mathbf{6.0 \times 10^{-7} \text{ m}}
   \end{aligned}$$

   That is 600 nm.

   </details>

5. <!-- q: exact id="03c3f6fd" answer="2" -->
   A grating has $d = 1.6 \times 10^{-6}$ m. What is the highest order that you see for light of 700 nm?

   <details><summary>Answer</summary>

   $\sin\theta$ can't be more than 1, so put 1 in for it.

   $\sin\theta = 1$, $d = 1.6 \times 10^{-6}$ m, $\lambda = 700 \times 10^{-9}$ m, $n = ?$.

   $$\begin{aligned}
   n &= \frac{d\sin\theta}{\lambda} &&\text{put the values in} \\
   &= \frac{1.6 \times 10^{-6} \times 1}{700 \times 10^{-9}} &&\text{multiply on top} \\
   &= \frac{1.6 \times 10^{-6}}{700 \times 10^{-9}} &&\text{divide} \\
   &= 2.29
   \end{aligned}$$

   The highest whole number is **2**.

   </details>

## Flashcards
<!-- bite: 3f8354ec-30b6-480e-9cad-7e675123c337 -->

1. <!-- card: id="66d228bd" --> What is dispersion of light?

   <details><summary>Answer</summary>

   The splitting of white light into colours, because $n$ depends on the wavelength.

   </details>

2. <!-- card: id="ec783381" --> State Huygens' principle.

   <details><summary>Answer</summary>

   Every point on a wavefront makes small secondary waves, and the new wavefront is the line that touches them all.

   </details>

3. <!-- card: id="c56a8504" --> What is the fringe spacing of two slits?

   <details><summary>Answer</summary>

   $y = \frac{\lambda D}{d}$.

   </details>

4. <!-- card: id="765816f8" --> Where is the first dark line behind one slit?

   <details><summary>Answer</summary>

   At $a\sin\theta = \lambda$.

   </details>

5. <!-- card: id="b2716f5b" --> What is the grating formula?

   <details><summary>Answer</summary>

   $d\sin\theta = n\lambda$, with $d = \frac1N$.

   </details>

6. <!-- card: id="d31d0a63" --> Why does a soap bubble have colours?

   <details><summary>Answer</summary>

   Light from the front and the back of the thin skin interferes, and each thickness makes another colour strong.

   </details>

7. <!-- card: id="f416115e" --> How do you find $n$ from a prism?

   <details><summary>Answer</summary>

   $n = \frac{\sin\frac{A + D}{2}}{\sin\frac A2}$ at the smallest deviation.

   </details>

## Before moving on
<!-- bite: 611179bf-3f9c-4914-abb1-cfcb7ce6d06d -->

You are done when you can, with the lesson closed:

- [ ] Explain diffraction with Huygens' small waves.
- [ ] Derive the fringe spacing from two triangles.
- [ ] Find the angles and the number of orders of a grating.

That closes waves and light. All of it began with one weight on one spring. Now go into the lab and touch it. **Next:** [[physics/24-lab-work-1-meters-and-the-oscilloscope|Lab Work 1: Meters and the Oscilloscope]].

## Related
<!-- bite: e0707771-4aa0-4fd1-9dc9-8ab10b03ef2e -->

- [[physics/22-thin-lenses-and-optical-instruments|Thin Lenses and Optical Instruments]]: light as rays
- [[physics/19-phase-and-group-velocity-beats-and-the-doppler-effect|Phase and Group Velocity, Beats and the Doppler Effect]]: dispersion of water waves

## About this lesson
<!-- bite: 2386b11d-5eff-49e9-95b0-4f77fe9ab166 -->

**Level:** Foundation. **Covers:** dispersion, deviation by a prism, Huygens' principle, Young's double slit, thin films, diffraction at a single slit, resolution, and the diffraction grating. Every answer is checked, and every picture drawn, by `scripts/diagrams/light_104.py`.
