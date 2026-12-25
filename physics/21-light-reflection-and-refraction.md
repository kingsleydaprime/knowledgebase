---
id: 0a0b187d-ff89-4f1e-90d7-94717415b5d8
---

# Light, Reflection and Refraction

**Light goes in straight lines, bounces off a mirror, and bends when it goes into water or glass.**

## Before you start
<!-- bite: cfac47d8-4639-4c68-823e-668842f6cafc -->

- You know $v = f\lambda$, and that light is an electromagnetic wave: [[physics/16-waves|Waves]].
- You can use $\sin$ and $\sin^{-1}$: [[mathematics/03-geometry-trigonometry/04-trigonometry/01-ratios-and-right-triangles|Trigonometric Ratios and Right Triangles]].

**What you will be able to do after this lesson:**

1. Say what light is.
2. Use the laws of reflection with flat and curved mirrors.
3. Use Snell's law.
4. Find a critical angle, and say how an optical fibre works.

## What light is
<!-- bite: 5d558a8f-87de-4659-88be-cd5631c14e85 -->

People fought about this for three hundred years. Newton said: light is tiny balls. Huygens said: light is waves. Who was right? Both, small small.

> **Light is an electromagnetic wave that the eye can see. Its energy comes in small packets called photons.**

- **When it travels, it acts like a wave.** It interferes, diffracts and can be polarised.
- **When it hits something, it acts like particles.** One photon gives its whole energy to one electron. That's how a solar panel works.

The energy of one photon is $E = hf$, where $h = 6.63 \times 10^{-34}$ J s is **Planck's constant**. We call this double life the **wave–particle duality**.

![A wave through two slits, and packets that hit a solar panel.](images/lig-what.svg)

## The family of light
<!-- bite: 699122a7-06b8-492c-ae7d-b2de45c40fac -->

Your eye sees only a small window: from about 400 nm (violet) to 700 nm (red). One **nanometre** (nm) is $10^{-9}$ m.

In order, from long to short waves: radio, microwave, infrared, **visible light**, ultraviolet, X-rays, gamma rays. All of them travel at $c = 3.0 \times 10^8$ m/s in a vacuum. Shorter waves have more energy in each photon.

![The electromagnetic spectrum, with the small visible part spread out into its colours.](images/lig-spectrum.svg)

## Worked example 1: one photon
<!-- bite: 907d0d8f-b0a4-4e90-974a-518eb916b5ad -->

**Yellow-orange light has a wavelength of 600 nm. Find its frequency, and the energy of one photon.**

$c = 3.0 \times 10^8$ m/s, $\lambda = 600 \times 10^{-9}$ m, $f = ?$.

$$\begin{aligned}
c &= f\lambda &&\text{divide both sides by λ} \\
f &= \frac c\lambda &&\text{put the values in} \\
&= \frac{3.0 \times 10^8}{600 \times 10^{-9}} &&\text{divide} \\
&= \mathbf{5.0 \times 10^{14} \text{ Hz}}
\end{aligned}$$

$h = 6.63 \times 10^{-34}$ J s, $f = 5.0 \times 10^{14}$ Hz, $E = ?$.

$$\begin{aligned}
E &= hf &&\text{put the values in} \\
&= 6.63 \times 10^{-34} \times 5.0 \times 10^{14} &&\text{multiply} \\
&= \mathbf{3.3 \times 10^{-19} \text{ J}}
\end{aligned}$$

That is very little. A small torch sends out about a million million million of them each second.

![One photon of 600 nm with its frequency and energy.](images/lig-ex1.svg)

## The laws of reflection
<!-- bite: 61dbee33-b32f-4ddc-99a1-fdd68687cfbb -->

A **ray** is a line that shows the way the light goes. The **normal** is a line at 90° to the surface, where the ray hits it.

> **Laws of reflection: (1) the angle of incidence equals the angle of reflection; (2) the incident ray, the reflected ray and the normal all lie in one plane.**

- The **incident ray** is the one that comes in. Its angle $i$ is measured from the **normal**.
- "In one plane" means that you can draw all three on one flat sheet of paper.

A mirror is smooth, so it sends all rays off in order, and you see a picture. A wall is rough. The law holds at every little spot, but the spots point everywhere, so the light scatters.

![A ray hits a mirror: i and r are equal on both sides of the normal.](images/lig-reflect.svg)

## The picture in a flat mirror
<!-- bite: 9b6e3a1b-53a5-4109-968f-be848e37e702 -->

Your image in a flat mirror is:

1. **upright** and the **same size** as you
2. **as far behind** the mirror as you are in front of it
3. **turned sideways**: your left hand looks like a right hand. That's why an ambulance has its name written backwards.
4. **virtual**.

> **A real image is made where rays really meet, and you can catch it on a screen. A virtual image is made where rays only seem to come from.**

![A girl and her image: the same distance on both sides of the mirror.](images/lig-mirror.svg)

## Worked example 2: turn the mirror
<!-- bite: 419a2917-b18b-4f3b-be4e-8ad3fcb9fea7 -->

**A ray hits a flat mirror at 30° to the normal. You turn the mirror by 15°, so that the angle gets bigger. By how much does the reflected ray turn?**

Before: $i = 30°$, so the angle between the two rays is

$i = 30°$, $r = i$, $i + r = ?$.

$$\begin{aligned}
i + r &= 2i &&\text{put i in} \\
&= 2 \times 30° &&\text{multiply} \\
&= 60°
\end{aligned}$$

After the turn:

$i_{\text{before}} = 30°$, $\text{turn of the mirror} = 15°$, $i = ?$.

$$\begin{aligned}
i &= i_{\text{before}} + \text{turn of the mirror} &&\text{put the values in} \\
&= 30° + 15° &&\text{add} \\
&= 45°
\end{aligned}$$

$i = 45°$, $r = i$, $i + r = ?$.

$$\begin{aligned}
i + r &= 2i &&\text{put i in} \\
&= 2 \times 45° &&\text{multiply} \\
&= 90°
\end{aligned}$$

The incoming ray didn't move, so the reflected ray turned by $90° - 60° = \mathbf{30°}$: **twice** the turn of the mirror.

![The mirror turns by 15°, and the reflected ray by 30°.](images/lig-ex2.svg)

## Curved mirrors
<!-- bite: 9378213a-664f-4305-a759-7242b05f7352 -->

A mirror that is hollow like the inside of a spoon is **concave**. It brings parallel rays together at the **focus**, $F$. A mirror that is curved outward, like the back of a spoon, is **convex**. It spreads them out, so it shows a wide view: a car's side mirror.

> **The focal length $f$ is the distance from the mirror to its focus. It is half of the radius of the ball that the mirror is cut from: $f = \frac r2$.**

With the object at a distance $u$ and the image at $v$:

$$\frac1f = \frac1u + \frac1v \qquad m = \frac vu$$

Real distances are plus, and virtual ones are minus. A convex mirror has a minus $f$. The number $m$ is the **magnification**, how many times as tall the image is.

![A concave mirror brings rays together, and a convex one spreads them.](images/lig-curved.svg)

## Worked example 3: a concave mirror
<!-- bite: 0d6474cf-44c1-4a5c-93da-f21a5b780536 -->

**A candle stands 30 cm in front of a concave mirror with $f = 10$ cm. Where is the image, and how big is it?**

$f = 10$ cm, $u = 30$ cm, $v = ?$.

$$\begin{aligned}
\frac1f &= \frac1u + \frac1v &&\text{take 1/u from both sides} \\
\frac1v &= \frac1f - \frac1u &&\text{put the values in} \\
&= \frac{1}{10} - \frac{1}{30} &&\text{divide 1 by 10} \\
&= 0.1 - \frac{1}{30} &&\text{divide} \\
&= 0.1 - 0.03333 &&\text{subtract} \\
&= 0.06667 &&\text{turn both sides over} \\
v &= \mathbf{15 \text{ cm}}
\end{aligned}$$

$v = 15$ cm, $u = 30$ cm, $m = ?$.

$$\begin{aligned}
m &= \frac vu &&\text{put the values in} \\
&= \frac{15}{30} &&\text{divide} \\
&= \mathbf{0.50}
\end{aligned}$$

$v$ is plus, so the image is **real**: you can catch it on paper, 15 cm from the mirror. It is upside down and half as tall.

![The candle, the mirror and the small image.](images/lig-ex3.svg)

## Refraction
<!-- bite: b86d48a8-d44b-43e4-9348-c0cd2ecc0634 -->

Drop a coin into a bucket of water and try to grab it. You miss! It isn't where it seems to be.

> **Refraction is the change of direction of light when it goes from one medium into another, because its speed changes.**

> **The refractive index of a medium is $n = \dfrac cv$: how many times slower light is in it than in a vacuum.**

| Air | Water | Glass | Diamond |
| :-: | :-: | :-: | :-: |
| 1.00 | 1.33 | about 1.5 | 2.42 |

A car that drives at a slant from the road into sand turns, because one front wheel slows down first. Light does the same: into a slower medium, it bends **towards** the normal.

![Light slows down in glass and turns towards the normal, like a car that runs into sand.](images/lig-refract.svg)

## Snell's law
<!-- bite: 30f92360-1fd1-4862-97ec-3f3bc1e378ad -->

> **Snell's law: $n_1\sin\theta_1 = n_2\sin\theta_2$.**

- $n_1$ and $\theta_1$ belong to the first medium, and $n_2$ and $\theta_2$ to the second.
- Both angles are measured from the **normal**.

**The laws of refraction** are: (1) Snell's law, and (2) both rays and the normal lie in one plane.

The frequency stays the same in glass. The speed gets smaller, so the wavelength gets shorter: $\lambda_{\text{glass}} = \dfrac\lambda n$.

![A ray from air into glass, with both angles marked from the normal.](images/lig-snell.svg)

## Worked example 4: into a glass block
<!-- bite: ba311c58-d476-4d4d-a6f6-47a199d20ec1 -->

**Light hits a glass block ($n = 1.50$) at 40° to the normal. Find its angle in the glass, and its speed there.**

$n_1 = 1.00$, $\theta_1 = 40°$, $n_2 = 1.50$, $\theta_2 = ?$.

$$\begin{aligned}
n_1\sin\theta_1 &= n_2\sin\theta_2 &&\text{divide both sides by n₂} \\
\sin\theta_2 &= \frac{n_1\sin\theta_1}{n_2} &&\text{put the values in} \\
&= \frac{1.00 \sin 40°}{1.50} &&\text{find sin 40°} \\
&= \frac{1.00 \times 0.6428}{1.50} &&\text{multiply on top} \\
&= \frac{0.6428}{1.50} &&\text{divide} \\
&= 0.4285 &&\text{take the inverse sine} \\
\theta_2 &= \mathbf{25.4°}
\end{aligned}$$

$c = 3.0 \times 10^8$ m/s, $n = 1.50$, $v = ?$.

$$\begin{aligned}
v &= \frac cn &&\text{put the values in} \\
&= \frac{3.0 \times 10^8}{1.50} &&\text{divide} \\
&= \mathbf{2.0 \times 10^8 \text{ m/s}}
\end{aligned}$$

![40° in the air becomes 25.4° in the glass.](images/lig-ex4.svg)

## Worked example 5: the pool looks shallow
<!-- bite: ae483ea7-ea2d-4744-a627-5e0d0bd54154 -->

**A pool is 2.0 m deep. How deep does it look from straight above? (Water: $n = 1.33$.)**

The rays from the bottom bend away from the normal as they leave the water. Your eye follows them straight back, and sees the bottom higher up.

$\text{real depth} = 2.0$ m, $n = 1.33$, $\text{apparent depth} = ?$.

$$\begin{aligned}
n &= \frac{\text{real depth}}{\text{apparent depth}} &&\text{multiply both sides by the apparent depth} \\
n \times \text{apparent depth} &= \text{real depth} &&\text{divide both sides by n} \\
\text{apparent depth} &= \frac{\text{real depth}}{n} &&\text{put the values in} \\
&= \frac{2.0}{1.33} &&\text{divide} \\
&= \mathbf{1.50 \text{ m}}
\end{aligned}$$

It looks half a metre too shallow. Many children have got into trouble because of that.

![The bottom of the pool seems to be at 1.50 m instead of 2.0 m.](images/lig-ex5.svg)

## Total internal reflection
<!-- bite: ab545c13-6839-406a-b5dc-1a9c97daca7b -->

Now go the other way: from glass into air. The ray bends **away** from the normal. Make the angle bigger and bigger. At one angle, the ray outside lies flat along the surface: 90°. Go past it, and nothing gets out.

> **The critical angle $C$ is the angle of incidence in the denser medium for which the angle of refraction is 90°.**

> **Total internal reflection happens when light in a denser medium hits the boundary at more than the critical angle: all of it is reflected.**

$$\begin{aligned}
n_1\sin\theta_1 &= n_2\sin\theta_2 &&\text{at the critical angle: glass to air, and 90° outside} \\
n\sin C &= 1 \times \sin 90° &&\text{find sin 90°} \\
n\sin C &= 1 \times 1 &&\text{multiply} \\
n\sin C &= 1 &&\text{divide both sides by n} \\
\sin C &= \mathbf{\frac1n}
\end{aligned}$$

This is how an **optical fibre** works. Light runs inside a glass hair and bounces along it for many kilometres. Your internet comes to Nigeria that way, under the sea.

![Three rays in glass: one gets out, one lies flat, and one is reflected. Below: light in a fibre.](images/lig-tir.svg)

## Worked example 6: the critical angle
<!-- bite: 7286dad8-d447-429c-adda-1bbb914a14c2 -->

**Find the critical angle of glass ($n = 1.50$) and of diamond ($n = 2.42$).**

$n = 1.50$, $C = ?$.

$$\begin{aligned}
\sin C &= \frac1n &&\text{put the glass in} \\
&= \frac{1}{1.50} &&\text{take the inverse sine} \\
C &= \mathbf{41.8°}
\end{aligned}$$

$n = 2.42$, $C = ?$.

$$\begin{aligned}
\sin C &= \frac1n &&\text{put the diamond in} \\
&= \frac{1}{2.42} &&\text{take the inverse sine} \\
C &= \mathbf{24.4°}
\end{aligned}$$

A diamond has a very small critical angle. So light that gets in bounces about many times before it finds a way out. That is why it sparkles, and why your ring from the market doesn't.

![41.8° in glass and 24.4° in diamond.](images/lig-ex6.svg)

## Common pitfalls
<!-- bite: 8633cd3f-4a46-4fa5-b773-8fabfb73fd0f -->

- **Measuring angles from the surface.** Always from the normal.
- **"Total internal reflection can happen from air into water."** No. Only from the denser medium into the less dense one.
- **"The frequency changes in glass."** It doesn't. The speed and the wavelength do.
- **Forgetting to turn $\frac1v$ over** at the end of a mirror problem.
- **Forgetting the sign.** A virtual image and a convex mirror take a minus.

## Check your understanding
<!-- bite: 980fc2b2-234c-43ce-9911-e2053003ce25 -->

1. <!-- q: mcq id="c69e9f69" -->
   Light goes from water into air. It bends

   - [ ] towards the normal
   - [x] away from the normal
   - [ ] not at all
   - [ ] back into the water, always

   <details><summary>Answer</summary>

   It speeds up, so it bends away from the normal.

   </details>

2. <!-- q: mcq id="ecd8dc44" -->
   You stand 2 m in front of a flat mirror. How far from you is your image?

   - [ ] 1 m
   - [ ] 2 m
   - [x] 4 m
   - [ ] 0 m

   <details><summary>Answer</summary>

   The image is 2 m behind the mirror, so it is $2 + 2 = 4$ m from you.

   </details>

3. <!-- q: mcq id="688f21df" -->
   Which one shows that light acts like particles?

   - [ ] interference
   - [ ] diffraction
   - [x] one photon knocks out one electron
   - [ ] polarisation

   <details><summary>Answer</summary>

   The other three are what waves do.

   </details>

4. <!-- q: open id="346cd51f" -->
   Why can you see your face in a mirror but not in a white wall, although both reflect light?

   <details><summary>Answer</summary>

   A mirror is smooth, so rays that come in together go out in order and make an image. A wall is rough, so its small spots send the rays in all directions, and no image forms.

   </details>

## Check your understanding: worked problems
<!-- bite: 45db02e3-8a74-42c8-8524-000c80865cfa -->

1. <!-- q: exact id="57ba67a3" answer="48.8" sigfigs="3" -->
   Find the critical angle of water ($n = 1.33$) in degrees.

   <details><summary>Answer</summary>

   $n = 1.33$, $C = ?$.

   $$\begin{aligned}
   \sin C &= \frac1n &&\text{put n in} \\
   &= \frac{1}{1.33} &&\text{take the inverse sine} \\
   C &= \mathbf{48.8°}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="3aec0727" answer="22.1" sigfigs="3" -->
   Light goes from air into water ($n = 1.33$) at 30° to the normal. Find the angle in the water in degrees.

   <details><summary>Answer</summary>

   $\theta_1 = 30°$, $n = 1.33$, $\theta_2 = ?$.

   $$\begin{aligned}
   \sin\theta_2 &= \frac{\sin\theta_1}{n} &&\text{put the values in} \\
   &= \frac{\sin 30°}{1.33} &&\text{find sin 30°} \\
   &= \frac{0.5}{1.33} &&\text{divide} \\
   &= 0.3759 &&\text{take the inverse sine} \\
   \theta_2 &= \mathbf{22.1°}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="ea61d42a" answer="4" -->
   A glass block ($n = 1.50$) is 6.0 cm thick. How thick does it look from straight above, in cm?

   <details><summary>Answer</summary>

   $\text{real depth} = 6.0$ cm, $n = 1.50$, $\text{apparent depth} = ?$.

   $$\begin{aligned}
   \text{apparent depth} &= \frac{\text{real depth}}{n} &&\text{put the values in} \\
   &= \frac{6.0}{1.50} &&\text{divide} \\
   &= \mathbf{4.0 \text{ cm}}
   \end{aligned}$$

   </details>

4. <!-- q: open id="a9f0b827" -->
   An object is 10 cm in front of a concave mirror with $f = 15$ cm. Find the image and its magnification.

   <details><summary>Answer</summary>

   $f = 15$ cm, $u = 10$ cm, $v = ?$.

   $$\begin{aligned}
   \frac1v &= \frac1f - \frac1u &&\text{put the values in} \\
   &= \frac{1}{15} - \frac{1}{10} &&\text{divide 1 by 15} \\
   &= 0.06667 - \frac{1}{10} &&\text{divide} \\
   &= 0.06667 - 0.1 &&\text{subtract} \\
   &= -0.03333 &&\text{turn both sides over} \\
   v &= \mathbf{-30 \text{ cm}}
   \end{aligned}$$

   The minus says that it is **virtual**: 30 cm behind the mirror. Leave the minus out for the size.

   $v = 30$ cm, $u = 10$ cm, $m = ?$.

   $$\begin{aligned}
   m &= \frac vu &&\text{put the values in} \\
   &= \frac{30}{10} &&\text{divide} \\
   &= \mathbf{3}
   \end{aligned}$$

   It is 3 times as big as the object, and it stands upright. This is a shaving mirror.

   </details>

5. <!-- q: exact id="14c178a5" answer="1.25" -->
   Light travels at $2.4 \times 10^8$ m/s in a liquid. Find its refractive index. ($c = 3.0 \times 10^8$ m/s)

   <details><summary>Answer</summary>

   $c = 3.0 \times 10^8$ m/s, $v = 2.4 \times 10^8$ m/s, $n = ?$.

   $$\begin{aligned}
   n &= \frac cv &&\text{put the values in} \\
   &= \frac{3.0 \times 10^8}{2.4 \times 10^8} &&\text{divide} \\
   &= \mathbf{1.25}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: b0b72081-d7d1-4ae0-b4b6-051fc5185194 -->

1. <!-- card: id="ace6f42a" --> What is a photon?

   <details><summary>Answer</summary>

   A packet of light with the energy $E = hf$.

   </details>

2. <!-- card: id="4707f08e" --> State the laws of reflection.

   <details><summary>Answer</summary>

   The angle of incidence equals the angle of reflection. Both rays and the normal lie in one plane.

   </details>

3. <!-- card: id="f03a5f96" --> What is the difference between a real and a virtual image?

   <details><summary>Answer</summary>

   Rays really meet at a real image, so a screen can catch it. They only seem to come from a virtual one.

   </details>

4. <!-- card: id="448f68d8" --> What is refraction?

   <details><summary>Answer</summary>

   The change of direction of light when it enters another medium, because its speed changes.

   </details>

5. <!-- card: id="ede0925a" --> State Snell's law.

   <details><summary>Answer</summary>

   $n_1\sin\theta_1 = n_2\sin\theta_2$.

   </details>

6. <!-- card: id="682c7536" --> What is the refractive index?

   <details><summary>Answer</summary>

   $n = \frac cv$.

   </details>

7. <!-- card: id="a7be67c9" --> When does total internal reflection happen?

   <details><summary>Answer</summary>

   From a denser into a less dense medium, above the critical angle, with $\sin C = \frac1n$.

   </details>

## Before moving on
<!-- bite: 3dceacd9-c4b7-47e0-8ade-5fddf95f6a68 -->

You are done when you can, with the lesson closed:

- [ ] Give one fact for light as a wave, and one for light as particles.
- [ ] Say which way a ray bends, without a formula.
- [ ] Explain why light stays inside a fibre.

One flat surface bends light once. Grind a piece of glass into the shape of a lentil, and it bends all the rays to one point. That small thing gave us glasses, cameras, and a view of the moons of Jupiter. **Next:** [[physics/22-thin-lenses-and-optical-instruments|Thin Lenses and Optical Instruments]].

## Related
<!-- bite: 334d07fb-8d5c-4b1b-afcd-66130c004417 -->

- [[physics/27-lab-work-4-light-and-viscosity|Lab Work 4: Light and Viscosity]]: measure $n$ with pins and a glass block
- [[mathematics/06-calculus/06-pde/04-maxwells-equations|Maxwell's Equations]]: why light is an electromagnetic wave

## About this lesson
<!-- bite: e7d3f1ff-6eb6-4574-add6-1c2161157755 -->

**Level:** Foundation. **Covers:** the nature of light, photons, the electromagnetic spectrum, the laws of reflection, flat and curved mirrors, refraction, Snell's law, apparent depth, the critical angle, total internal reflection and optical fibres. Curved mirrors use the "real is positive" signs. Every answer is checked, and every picture drawn, by `scripts/diagrams/light_104.py`.
