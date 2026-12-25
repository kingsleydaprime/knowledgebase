---
id: 4a997da2-54e7-4640-bac4-e68b7fe66773
---

# How Rendering Works

**Rendering is turning a description of a 3D scene into a flat picture made of pixels.**

## Before you start
<!-- bite: fdd09ad7-6eeb-4afe-a095-421f1ca249a7 -->

You already know what a screen is made of — a grid of pixels, each with a colour ([[computer-graphics/02-graphics-systems-and-display-hardware|lesson 02]]) — and how shapes are filled in pixel by pixel ([[computer-graphics/10-polygon-filling|lesson 10]]). At the end of Part 1 you met the problem of which surface is in front ([[computer-graphics/24-visible-surface-detection|lesson 24]]), and in [[computer-graphics/13-vectors-in-graphics-3|lesson 13]] the dot product that measures how squarely light hits a surface. That is all this lesson needs.

**After this lesson you will be able to:**
1. Say which loop each method runs — over triangles or over pixels — and why that decides what each method is good at.
2. Trace one pixel through both methods and show they answer the same question.
3. Read the rendering equation term by term, and put numbers into a one-point version of it.
4. Explain why a pixel's colour is an average over an area, not a single sample, and what that costs in noise.

## What rendering is
<!-- bite: ea3023a6-63f4-4915-8bfa-aa978f8e81fd -->

How does a 3D scene become a flat picture? There are two ways to do it, and both start and end in the same place.

**The scene:** geometry (triangles, usually), materials, lights, and a camera.

**The image:** a grid of pixels, each with a colour.

**Two fundamentally different ways to bridge that gap**, and the difference is which direction you iterate.

## Think of it like this
<!-- bite: 7eef963c-baab-4ecd-bb04-2685075f24d7 -->

Imagine painting a 3D room onto a flat canvas. One painter walks around the room and, piece by piece, paints each chair and wall where it would land on the canvas, wiping away anything hidden behind something nearer. The other painter stands in one spot and, for every point on the canvas, looks out into the room and paints whatever their eye lands on first. Both finish with the same painting. The first painter starts from the objects; the second starts from the picture.

**Where the analogy stops working.** A painter's eye only sees the first surface along each line of sight. A computer can also follow light bouncing off that surface, around corners and into shadows — and that extra following is exactly where the two methods part company.

## Terms used in rendering
<!-- bite: 7a6e7230-a156-40f5-a866-7c4bf794db9e -->

1. **Rendering**: This is turning a description of a 3D scene — geometry, materials, lights and a camera — into a 2D image of coloured pixels.
2. **Rasterisation**: This is rendering by looping over the geometry. Each triangle is projected onto the screen and fills the pixels it covers, keeping the nearest one. Looping over triangles is called **object-order**.
3. **Ray tracing**: This is rendering by looping over the picture. For each pixel a ray is cast from the camera, and the nearest thing it hits decides the colour. Looping over pixels is called **image-order**.

## Terms used in rendering: the equation words
<!-- bite: 972134f9-c24b-49cb-9aad-2b04afa53249 -->

4. **Radiance**: This is light as a quantity — how much light leaves a point heading in a particular direction. The rendering equation works in radiance.
5. **The rendering equation**: This is the one equation, from Kajiya in 1986, that says exactly how much light leaves every point of every surface. Both methods above are ways of approximating it.
6. **BRDF (bidirectional reflectance distribution function)**: This is how a material reflects light. The letters stand for those three words: bidirectional, because the result depends on both where light came from and where it goes to; reflectance distribution, because it gives, for each pair of directions, how much incoming light becomes light leaving.

## Rasterisation — loop over geometry
<!-- bite: 5dbac92a-a26c-4872-b73f-59bb623dd4d3 -->

```text
for each triangle:
    project to screen space
    for each pixel it covers:
        compute colour, keep if nearest
```

**Object-order.** You ask "where does this triangle land?"

**The killer property: it's embarrassingly parallel over triangles and pixels, and it never needs the whole scene at once** — stream triangles through, and each is independent.

**Which is why it's what GPUs were built for.** The entire fixed-function graphics pipeline is a rasteriser in silicon. → [[computer-graphics/29-rasterisation|Rasterisation]]

**What it's bad at:** anything requiring a triangle to know about *other* triangles. **Shadows, reflections, refraction and indirect light are all global effects, and rasterisation is fundamentally local.** Every real-time technique for those is an approximation bolted on — shadow maps, environment maps, screen-space reflections.

## Ray tracing — loop over pixels
<!-- bite: b34416e5-8364-406b-ab77-87a902a95fda -->

```text
for each pixel:
    cast a ray from the camera
    find the nearest intersection
    compute colour (possibly casting more rays)
```

**Image-order.** You ask "what does this pixel see?"

**The killer property: global effects are natural.** A reflection is just another ray. A shadow is a ray toward the light. Refraction, depth of field and motion blur all fall out of casting the right rays.

## What ray tracing is bad at
<!-- bite: a99b894e-52b5-4d83-bb81-93a689e9b17e -->

**What it's bad at:** you need the whole scene queryable at once, and naive intersection is $O(\text{triangles})$ per ray. **Acceleration structures (BVH) fix the complexity; the memory requirement is inherent.** → [[computer-graphics/33-ray-tracing-and-path-tracing|Ray Tracing]]

> **The honest summary:** rasterisation is fast and local; ray tracing is slow and global. **Real-time rendering spent thirty years finding clever approximations of global effects within a local framework** — and hardware ray tracing (2018 onwards) is the beginning of that pressure easing.
>
> **Modern engines are hybrid:** rasterise primary visibility (fast, and every pixel needs it), ray-trace the effects that need global information.

## Worked example 1: one pixel, two ways
<!-- bite: db51176a-d5dc-4e01-970d-265c006bf1a5 -->

**Formula.** Rasterisation: for each triangle, project it, fill the pixels it covers, keep the nearest depth. Ray tracing: for each pixel, cast one ray, take the nearest hit.

**Knowns:** a camera at depth $0$ looking into a scene with a red triangle at depth $4$ and a blue wall at depth $9$ behind it. One pixel is covered by both shapes, and the ray for that pixel meets the red triangle at $t = 4$ and the blue wall at $t = 9$.

**Unknowns:** the pixel's colour by rasterisation $= ?$; by ray tracing $= ?$

![One pixel drawn two ways. The camera looks along a ray that meets a red triangle at depth 4 and a blue wall at depth 9. Rasterisation projects both shapes onto the pixel and the nearer depth, 4, wins. Ray tracing casts one ray for the pixel; it meets the red triangle first at t = 4, so the pixel is red. Same answer, opposite loop order](images/part2-rendering-one-pixel.svg)

Work the two traces below, then compare with the picture.

## Worked example 1 continued: the same red pixel
<!-- bite: 0eea97df-5969-4377-9d74-01985d747862 -->

**Put in the values.** Rasterisation streams the triangles through. The blue wall projects onto this pixel at depth $9$; the red triangle projects onto it too, at depth $4$. The depth test keeps the smaller depth: $\min(4, 9) = 4$, the red triangle. **Pixel colour: red.**

Ray tracing loops over pixels instead. This pixel casts one ray; along it, the intersections are at $t = 4$ (red) and $t = 9$ (blue). The nearest positive hit is $t = 4$. **Pixel colour: red.**

Same answer, reached by opposite loops — and now the difference in cost is visible. Rasterisation asked where each of the two shapes lands, and would say the same for a million triangles. Ray tracing asked one question per pixel, but to answer it the whole scene had to be there to be queried. That trade — local and fast against global and slow — is everything the next lessons unpack.

## The rendering equation
<!-- bite: 8c9bd3f2-fad0-425e-9ff7-e9b5580a4700 -->

**What both approaches are approximating.** Kajiya, 1986:

$$L_o(\mathbf{x}, \omega_o) = L_e(\mathbf{x},\omega_o) + \int_\Omega f_r(\mathbf{x}, \omega_i, \omega_o)\,L_i(\mathbf{x},\omega_i)\,(\omega_i\cdot\mathbf{n})\,d\omega_i$$

**In words: light leaving a point in a direction = light it emits + all incoming light, weighted by how the surface reflects it and by the angle.**

| Term | Meaning |
|---|---|
| $L_o$ | outgoing radiance — **what you want** |
| $L_e$ | emitted (only for light sources) |
| $f_r$ | **BRDF** — how the material reflects → [[computer-graphics/30-shading-and-lighting\|Shading]] |
| $L_i$ | incoming radiance **from everywhere** |
| $(\omega_i\cdot\mathbf{n})$ | Lambert's cosine — glancing light contributes less |

## Seeing the rendering equation
<!-- bite: 590e7b68-2e9a-4e1f-a807-b762834c2d47 -->

![The rendering equation at one point x on a surface. Light leaving x towards the eye, L_o, is the light x emits, L_e, plus the light arriving from every direction over the hemisphere above it, L_i, each weighted by the material's BRDF and by the cosine of its angle to the normal n. Light straight down the normal counts fully (cos 0 = 1); light 45 degrees off counts 0.71; light 75 degrees off, almost grazing, counts 0.26](images/sweep-rendering-equation.svg)

Every term in one picture: light arrives at $\mathbf{x}$ from all over the hemisphere $\Omega$, each direction weighted by $\omega_i \cdot \mathbf{n} = \cos\theta$ (1 straight down, 0.71 at 45°, 0.26 at 75°) and by the BRDF, and the total leaves towards the eye as $L_o$.

## Worked example 2: the equation at one point
<!-- bite: d536adbb-ea8e-4f0a-b022-61631db804a4 -->

The integral sums over infinitely many directions. To compute by hand, replace it with a finite sum over a few named directions — a teaching simplification, labelled as one: real renderers estimate the whole hemisphere, by samples.

**Formula.** $L_o = L_e + \sum_{\text{directions}} f_r \, L_i \, (\omega_i \cdot \mathbf{n})$, with $\omega_i \cdot \mathbf{n} = \cos\theta$ for an incoming direction at angle $\theta$ to the normal.

**Knowns:** a point that emits nothing, $L_e = 0$, with $f_r = 0.5$. Three incoming directions: straight down the normal ($\theta = 0^\circ$, $L_i = 1.0$), $60^\circ$ off the normal ($L_i = 1.4$), and grazing along the surface ($\theta = 90^\circ$, $L_i = 2.0$ — the strongest light of the three).

**Unknowns:** $L_o = ?$

## Worked example 2 continued: the strongest light contributes nothing
<!-- bite: 38acaaac-a0e3-4bd0-b301-90bcf5ad7862 -->

**Put in the values.** Each direction contributes $f_r \times L_i \times \cos\theta$:

| Direction | $L_i$ | $\cos\theta$ | Contribution $0.5 \times L_i \times \cos\theta$ |
|---|---|---|---|
| $0^\circ$ | $1.0$ | $1$ | $0.5 \times 1.0 \times 1 = \mathbf{0.50}$ |
| $60^\circ$ | $1.4$ | $0.5$ | $0.5 \times 1.4 \times 0.5 = \mathbf{0.35}$ |
| $90^\circ$ (grazing) | $2.0$ | $0$ | $0.5 \times 2.0 \times 0 = \mathbf{0}$ |

**Unknown solved:** $L_o = L_e + 0.50 + 0.35 + 0 = 0 + 0.85 = \mathbf{0.85}$.

The strongest light in the scene contributed nothing, because it arrived along the surface: $\cos 90^\circ = 0$ kills it before its strength matters. Angle first, strength second — that is the cosine term doing its job.

## Seeing worked example 2
<!-- bite: f76ca89e-c249-45ed-86da-c470e25e0482 -->

![The rendering equation at one non-emitting point with BRDF 0.5. Light arrives from straight above (cosine 1, strength 1.0, contributes 0.50), from 60 degrees off the normal (cosine 0.5, strength 1.4, contributes 0.35), and grazing along the surface (cosine 0, strength 2.0, contributes nothing). The total leaving light is 0.85](images/part2-rendering-equation-sum.svg)

Follow the grey dashed grazing arrow: strength $2.0$, contribution $0$. In the real equation there are infinitely many such directions, which is exactly why the integral is hard — the next bite.

## Why the rendering equation is hard
<!-- bite: 2c4f82e3-d540-4686-b73c-fb1cf3a117bf -->

> **The difficulty is that $L_i$ depends on $L_o$ at every other surface.** It's a recursive integral equation over an infinite-dimensional space — **light bounces forever.**
>
> **Every rendering algorithm ever written is a way of approximating this integral.** Rasterised direct lighting truncates it at one bounce with no integral at all. Path tracing estimates it by Monte Carlo. **Knowing the equation tells you exactly what each technique is throwing away.**

**And note the integral is high-dimensional**, which is why Monte Carlo is the method of choice — quadrature dies above ~4 dimensions and Monte Carlo's error is dimension-independent. → [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/index|Monte Carlo]]

## The real-time pipeline
<!-- bite: 830ecbaa-9da9-4f32-a94e-7b16543b3a16 -->

**What happens for each frame at 60 Hz:**

![The real-time pipeline as a column of stages: scene data, vertex processing, clipping and culling, rasterisation, fragment shading, output merging, framebuffer. Programmable stages are blue and fixed-function stages grey.](images/realtime-pipeline.svg)

**Covered in detail across notes 28–32.** The structure to notice: **it's a stream, with each stage massively parallel and no stage needing global scene information.**

## Rendering as sampling
<!-- bite: a0ad3c98-8d95-4fb0-8c74-b76beadc7a14 -->

**A framing that unifies a surprising amount, and connects to [[information-theory/index|information theory]].**

**A pixel is not a point — it's an area.** Its correct colour is the *average* of the image over that area:

$$C_{\text{pixel}} = \int_{\text{pixel}} \text{image}(x,y)\,dx\,dy$$

**Rendering is estimating that integral by sampling.** And sampling theory then explains most visual artefacts:

**Aliasing** — sampling below the Nyquist rate. **Jagged edges, shimmering textures, moiré patterns.** Fixed by supersampling (more samples), mipmapping (pre-filtering), or reconstruction filters. → [[computer-graphics/31-textures-and-sampling|Textures and Sampling]]

## Worked example 3: one pixel is an area, not a point
<!-- bite: 141f158d-a00c-4324-a81a-39e8dd4f32ac -->

**Formula.** The correct pixel colour is the average of the image over the pixel's area. For a black-and-white picture that average is just the fraction of the area that is white; sampling estimates it by counting white samples out of all samples.

**Knowns:** one pixel, $[0,1] \times [0,1]$. A straight edge runs from the bottom-left corner $(0,0)$ to the middle of the right side $(1, 0.5)$ — the line $y = x/2$. Below it is white (value $1$), above it black (value $0$).

**Unknowns:** the true average colour $= ?$; the colour from one centre sample $= ?$; the colour from $2 \times 2$ sub-samples $= ?$

![One pixel split by an edge from its bottom-left corner to the middle of its right side. The white triangle below the edge has area one quarter, so the true average colour is 0.25. The single centre sample lies in the black region and gives 0. Four sub-samples at the quarter points find one white and three black, giving the estimate one quarter = 0.25, matching the true average](images/part2-rendering-pixel-area.svg)

## Worked example 3 continued: one sample misses the white entirely
<!-- bite: 328d8efb-7968-4741-9db2-76859551b16b -->

**Put in the values.** The white region is the triangle $(0,0)$, $(1,0)$, $(1,0.5)$: base $1$, height $0.5$, area $= \frac{1}{2} \times 1 \times 0.5 = \mathbf{0.25}$. So the true average — the integral over the pixel — is **0.25**, a dark grey.

The centre sample is at $(0.5, 0.5)$. The edge there is at height $0.5/2 = 0.25$; the sample sits *above* the edge, in the black. One centre sample gives **0** — pure black for a pixel that is a quarter white. That error, at every edge pixel, is aliasing.

The $2 \times 2$ samples are at $(0.25, 0.25)$, $(0.75, 0.25)$, $(0.25, 0.75)$, $(0.75, 0.75)$. Against the edge $y = x/2$: only $(0.75, 0.25)$ is below it. Count: $1$ white out of $4$, estimate $= \mathbf{0.25}$ — here exactly right, because the one white quarter-sample stands for the quarter of the area that is white. More samples would pin it down on any edge shape; one sample never can.

## Rendering as sampling: noise and other artefacts
<!-- bite: d0b4372b-da2e-4089-a742-07772bc32847 -->

**Noise** — too few Monte Carlo samples. **Path tracing's grainy look**, and it decreases as $O(1/\sqrt{N})$, which is why film renders take hours.

**Banding** — quantisation error from too few bits per channel. Dithering trades it for noise, which the eye tolerates better.

> **Noise and aliasing are the same problem sampled differently.** Regular sampling produces structured error (aliasing — visually objectionable because the eye finds patterns). Random sampling produces unstructured error (noise — less objectionable). **Stratified and blue-noise sampling deliberately sit between them**, which is why blue-noise dithering looks so much better than white noise at the same error level.

## Worked example 4: halving the noise costs four times the samples
<!-- bite: 40e2026d-08f2-4203-9c07-07e33d7b6c4d -->

**Formula.** Monte Carlo error falls as the standard deviation over the square root of the sample count: $\text{noise} \approx \dfrac{\sigma}{\sqrt{N}}$. So $N = \left(\dfrac{\sigma}{\text{noise}}\right)^2$ — rearrange by squaring both sides after isolating $\sqrt{N}$.

**Knowns:** a path-traced pixel with standard deviation $\sigma = 0.4$.

**Unknowns:** the noise at $N = 16$, $64$ and $256$ samples $= ?$; and the $N$ that brings the noise to $0.025 = ?$

![Monte Carlo noise against samples per pixel, for a standard deviation of 0.4: 16 samples give noise 0.10, 64 give 0.05, 256 give 0.025 and 1024 give 0.0125. Quadrupling the samples only halves the noise, because error falls as 1 over the square root of N](images/part2-rendering-noise.svg)

## Worked example 4 continued: the square root always wins
<!-- bite: 9a7bc16e-cb30-40d9-a0a7-60f64d81e386 -->

**Put in the values:**

| $N$ | $\sqrt{N}$ | noise $= 0.4/\sqrt{N}$ |
|---|---|---|
| $16$ | $4$ | $0.4/4 = \mathbf{0.10}$ |
| $64$ | $8$ | $0.4/8 = \mathbf{0.05}$ |
| $256$ | $16$ | $0.4/16 = \mathbf{0.025}$ |
| $1024$ | $32$ | $0.4/32 = \mathbf{0.0125}$ |

Each row multiplies $N$ by $4$ and halves the noise — never quarters it. Going the other way for the unknown: $\sqrt{N} = \sigma / \text{noise} = 0.4 / 0.025 = 16$, so $N = 16^2 = \mathbf{256}$ samples. Ten times less noise than the 16-sample render would take $100\times$ the samples. That square root is why film frames take hours, and why denoising — estimating the clean image from noisy samples — matters so much in [[computer-graphics/33-ray-tracing-and-path-tracing|lesson 33]].

## Where graphics connects
<!-- bite: 4d2d0f7c-1359-49b8-b730-ab9310d6f9cd -->

**The reason this domain earns its place here, given it's the furthest from what you build:**

**GPU programming.** Graphics *is* why GPUs exist, and the [[gpu-and-parallel-computing/index|compute model]] is the graphics model generalised. Understanding the pipeline explains why GPUs are shaped the way they are.

**Linear algebra and transforms.** The [[robotics/05-rigid-body-transforms|same homogeneous transforms]] as robotics — same matrices, different application. Learning one gives you the other.

**Numerical methods.** Monte Carlo integration, interpolation, splines and ODE integration for physics. → [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical Methods]]

**Signal processing.** Sampling, filtering, aliasing, reconstruction.

**Simulation and robotics.** Physics engines, collision detection, and rendering for [[robotics/index|robot simulators]] — MuJoCo, Isaac Sim and Gazebo all need this.

**Machine learning.** Differentiable rendering, NeRFs and Gaussian splatting are graphics and ML fused, and the rendering equation is what they're learning to invert.

## Reading order
<!-- bite: 6b07eca1-e822-4753-b861-5007f7d1ce91 -->

This note opens Part 2. It assumes Part 1 (notes 01–24): how a screen shows pixels, drawing lines and shapes, and moving shapes with matrices. If those are new, start at [[computer-graphics/01-introduction-to-computer-graphics|note 01]].

**26 is what a 3D scene is made of**: meshes of triangles, picking up from the curves at the end of Part 1.

**28–32 are the steps a graphics card goes through** and build in order: placing objects (28), filling in triangles (29), lighting (30), textures (31), then how the card is programmed (32). [[computer-graphics/27-procedural-modelling|Lesson 27]], building shapes from rules instead of by hand, sits between the meshes and the pipeline.

**33 is ray tracing**, the other way to draw from this note, built on everything before it.

**34 is movement**: animation and simulation.

**Prerequisites:** [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/index|linear algebra]] — vectors, matrices, dot and cross products — is essential. Trigonometry. **[[robotics/05-rigid-body-transforms|Rigid body transforms]] covers most of [[computer-graphics/28-the-transform-pipeline|lesson 28]] already** if you've read it.

## Common pitfalls
<!-- bite: 255b3854-ac8a-4bcd-af2c-edc28a5c0c16 -->

1. **Swapping the loops.** Rasterisation loops over triangles (object-order: "where does this triangle land?"); ray tracing loops over pixels (image-order: "what does this pixel see?"). If your description starts from the pixels, it is not rasterisation.
2. **Expecting rasterisation to do global effects exactly.** Shadows, reflections and indirect light need a triangle to know about other triangles. Every real-time version — shadow maps, environment maps — is an approximation bolted on, and the error is the point.
3. **Forgetting that $L_e$ is usually zero.** Only light sources emit. At an ordinary surface $L_e = 0$ and everything the eye sees arrived from somewhere else — that recursion is the whole difficulty.

## Common pitfalls: sampling
<!-- bite: 7dab80d6-693c-4623-a58f-ce5d159a8f88 -->

4. **Reading strength before angle.** In worked example 2 the strongest light ($L_i = 2.0$) contributed $0$, because $\cos 90^\circ = 0$. Multiply by the cosine first in your head: grazing directions are already out.
5. **Treating a pixel as a point.** One centre sample of worked example 3 gave pure black for a quarter-white pixel. A pixel is an area; its colour is an average over that area.
6. **Expecting noise to fall in proportion to samples.** Noise falls as $1/\sqrt{N}$: four times the samples halves it, a hundred times the samples only tenths it (worked example 4). Budget renders accordingly.

## Limits: what each method throws away
<!-- bite: f60db2be-489c-487b-be15-38c92a563c6c -->

- **Rasterisation throws away the bounces.** Direct lighting is computed per fragment with no integral at all — one bounce, no occlusion by other triangles except through bolt-ons. Fast, local, and visibly missing wherever light should arrive from *other* surfaces.
- **Ray tracing throws away time.** The whole scene must be queryable at once, and even with a BVH every pixel, every bounce, every shadow ray is work. Films spend hours per frame buying back the integral the equation demands.
- **Both throw away the area.** A pixel is an area integral; one sample per pixel aliases, few random samples are noisy. Supersampling, mipmaps and denoising are all ways of paying for the missing samples.

## Practice — independent tasks
<!-- bite: ffd59b19-e5cd-4e90-8b3e-e1db6c1505fe -->

1. **One pixel, other way round** — a pixel is covered by a green triangle at depth $7$ and a yellow triangle at depth $3$; its ray meets them at $t = 7$ and $t = 3$. Trace the pixel both ways without looking back. **Done when** both traces give yellow, and you can say which loop each trace ran.
2. **The equation with two directions** — $L_e = 0$, $f_r = 0.4$, one direction with $L_i = 2.5$ at $\cos\theta = 0.5$ and one grazing at $\theta = 90^\circ$ with $L_i = 9$. **Done when** $L_o = 0.5$, with the grazing direction contributing $0$ however strong it is.

## Check your understanding
<!-- bite: a83597b1-22fe-4fef-b2dc-becdde06d6c5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="456c9582" -->
   Which approach asks "what does this pixel see?"

   - [ ] Rasterisation
   - [x] Ray tracing

   <details><summary>Answer</summary>

   Ray tracing, which is image-order. Rasterisation is object-order: it asks "where does this triangle land?"

   </details>

2. <!-- q: mcq id="83a2b44c" -->
   Which effects are hard for rasterisation because they are global? Choose all that apply.

   - [x] Shadows
   - [x] Reflections
   - [x] Indirect light
   - [ ] Filling a triangle's pixels

   <details><summary>Answer</summary>

   Shadows, reflections, refraction and indirect light need a triangle to know about other triangles. Rasterisation is local, so every real-time technique for them is an approximation.

   </details>

3. <!-- q: gap id="f93dba5a" answers="emits|emitted;reflects|reflected" -->
   Fill in the gaps. The rendering equation says: light leaving a point = light it ___ + all incoming light, weighted by how the surface ___ it and by the angle.

   <details><summary>Answer</summary>

   Emits, then reflects. It is hard because the incoming light depends on light leaving every other surface: light bounces forever.

   </details>

4. <!-- q: exact id="63bd397e" answer="4" accept="four|4x|4 times" -->
   Path tracing noise falls as 1/√N. How many times more samples do you need to halve the noise?

   <details><summary>Answer</summary>

   4 times. Halving 1/√N needs √N to double, so N must be 4 times bigger. That is why film renders take hours.

   </details>

5. <!-- q: mcq id="e218c29f" -->
   How do modern game engines combine the two approaches?

   - [x] Rasterise primary visibility, and ray-trace the effects that need global information
   - [ ] Ray-trace everything
   - [ ] Rasterise everything and never ray-trace

   <details><summary>Answer</summary>

   They are hybrid. Every pixel needs primary visibility, so rasterise that fast, then ray-trace reflections, shadows and similar effects.

   </details>

6. <!-- q: open id="12ec7035" -->
   "Noise and aliasing are the same problem sampled differently." What does that mean?

   <details><summary>Answer</summary>

   Both are errors from too few samples. Regular sampling gives structured error (aliasing), which the eye notices as patterns. Random sampling gives unstructured error (noise), which the eye tolerates better.

   </details>

## Check your understanding: worked problems
<!-- bite: 8e94c1af-e843-4673-b582-677ce9917362 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="de5235da" answer="0.5" -->
   The rendering equation at one point: $L_e = 0$, $f_r = 0.4$, and a single incoming direction with $L_i = 2.5$ and $\cos\theta = 0.5$. What is $L_o$?

   <details><summary>Answer</summary>

   $L_o = L_e + f_r L_i \cos\theta = 0 + 0.4 \times 2.5 \times 0.5 = 0.5$. The single direction is the whole sum, so one multiplication chain is the answer.

   </details>

2. <!-- q: exact id="a57e7090" answer="0.375" -->
   A pixel $[0,1] \times [0,1]$ is split by an edge from $(0,0)$ to $(1, 0.75)$, white below the edge and black above. What is the pixel's true average colour?

   <details><summary>Answer</summary>

   The white region is a triangle of base $1$ and height $0.75$: area $= \frac{1}{2} \times 1 \times 0.75 = 0.375$. For a black-and-white pixel the true average is the white fraction, **0.375**.

   </details>

3. <!-- q: exact id="942446c8" answer="144" -->
   A Monte Carlo pixel has $\sigma = 0.6$ and noise $0.1$ at $36$ samples. How many samples bring the noise to $0.05$?

   <details><summary>Answer</summary>

   Halving the noise needs $\sqrt{N}$ to double: $\sqrt{N} = 4 \times 6 = 24$, so $N = 24^2 = 144$ samples. Four times the samples, half the noise — the $1/\sqrt{N}$ rule.

   </details>

4. <!-- q: exact id="28407a05" answer="2" -->
   A pixel's ray meets three triangles at $t = -3$, $t = 7$ and $t = 2$. Which $t$ does the pixel show?

   <details><summary>Answer</summary>

   **2**. The nearest *positive* hit is $t = 2$. The $t = -3$ hit is behind the camera and never considered; between the two hits in front, the nearer one wins.

   </details>

---

## Before moving on
<!-- bite: 1682508b-d548-44ee-88f7-52f367f8af2c -->

Both ways of drawing start from the same thing: the shapes in the scene. **Next:** [[computer-graphics/26-geometry-and-meshes|Geometry and Meshes]], how those shapes are stored as many small triangles, carrying on from the curves at the end of Part 1.

## Related
<!-- bite: 78ae90c2-e9ab-4340-ae5d-793b53580272 -->
- [[computer-graphics/28-the-transform-pipeline|The Transform Pipeline]] — getting from 3D to 2D
- [[computer-graphics/33-ray-tracing-and-path-tracing|Ray Tracing and Path Tracing]] — the other paradigm
- [[gpu-and-parallel-computing/index|GPU and Parallel Computing]] — the hardware this drove
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: c1f619a4-8a5f-44ae-b4c3-d46c24e81bb8 -->

**Level:** Intermediate. **Covers:** The two paradigms, why one won for real-time and the other for film, and what they're both approximating, in four worked examples (one pixel traced both ways; the rendering equation at one point over three directions; a pixel as an area; noise against sample count), each pictured in `scripts/diagrams/cg_part2.py` (`rendering_one_pixel`, `rendering_equation_sum`, `rendering_pixel_area`, `rendering_noise`). Brought to standard: Before you start, an everyday picture, numbered terms, pitfalls and limits, and the quiz taken from 6 to 10 questions with a worked-problems set.

**Source:** `[reference]` — see [[computer-graphics/index|the domain note]].
