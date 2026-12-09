---
id: 334cfbf8-259d-4263-aa4a-2536fd72d847
---

# Ray Tracing and Path Tracing

Ray tracing follows rays of light from the camera into the scene; path tracing follows them as they bounce.

## What ray tracing and path tracing are
<!-- bite: c97c98a0-57a2-46fd-812e-4ede67609948 -->

Ray tracing is making a picture by following lines of light, called rays, from the camera out into the scene to see what each one hits. Path tracing follows those rays as they bounce around, which gives the very realistic lighting you see in animated films and in newer games.

Next: casting a single ray.

## Casting a ray
<!-- bite: 43135eb1-62e1-4cf1-b0c6-72c616f2dd27 -->

$$\mathbf{p}(t) = \mathbf{o} + t\mathbf{d}, \qquad t > 0$$

**Ray–sphere** is a quadratic. **Ray–triangle** is Möller–Trumbore, which computes the barycentric coordinates and $t$ in one go without needing the plane equation — **the standard, and worth knowing by name.**

**Ray–AABB** is the slab method: intersect against three pairs of parallel planes, keep the overlap. **Branch-free and fast**, which matters because it's the inner loop of every BVH traversal.

## Seeing a ray hit a sphere
<!-- bite: 94431f84-a4b6-48f9-89a3-4d55b83ac7ba -->

![A ray p(t) = o + t d from o (0, 1) in direction d (1, 0), with marks at t = 1, 2, 3 and so on. It meets a circle of radius 2 centred at (6, 2) where (t - 6) squared + 1 = 4, a quadratic with two roots: t = 6 - √3 = 4.27, where it enters, and t = 6 + √3 = 7.73, where it leaves. The nearer positive root is the hit. Points with t below 0 are behind the ray's origin and never count](images/sweep-ray-cast.svg)

The ray from $\mathbf{o} = (0, 1)$ along $\mathbf{d} = (1, 0)$, against a circle (a slice through a sphere) of radius 2 at $(6, 2)$: $(t - 6)^2 + 1 = 4$, so $t = 6 \pm \sqrt3$. The smaller positive root, 4.27, is the hit; at 7.73 the ray leaves.

## Acceleration structures
<!-- bite: efb43d15-264f-4e86-8bac-012f3e8b5b84 -->

**The naive cost is $O(n)$ per ray against $n$ triangles. At 1080p with a few bounces that's astronomically slow.**

**A bounding volume hierarchy fixes it:** a tree of nested bounding boxes, so a ray missing a box skips everything inside.

$$O(n) \longrightarrow O(\log n)$$

> **The BVH is what makes ray tracing possible at all.** It's the difference between billions of intersection tests and thousands.

## Seeing a BVH at work
<!-- bite: 48ec0386-8dff-42ed-bc77-c0e588f29870 -->

The ray is tested against the boxes before any object. It misses the left box, so the three objects inside are never tested at all.

![A ray crosses a scene split into a root box with two child boxes; it misses the left box, so its three objects are skipped, and only the objects in the right box are tested.](images/bvh-ray.svg)

## Building a good acceleration structure
<!-- bite: 728fdce3-29f4-4bbb-91ff-a17163a43f07 -->

**Building a good one matters.** The **surface area heuristic** is the standard: choose the split minimising

$$\text{cost} = \frac{A_L}{A}n_L + \frac{A_R}{A}n_R$$

**Intuition: the probability a random ray hits a box is proportional to its surface area.** So minimise expected traversal cost. **SAH-built BVHs are typically 2× faster to traverse than median-split ones**, and it's worth the build time.

**Alternatives:** kd-trees (better for static scenes, harder to rebuild), grids and octrees (simple, poor with non-uniform density). **BVH won** because it handles dynamic scenes with refitting and maps well to hardware.

**Two-level structures** — a bottom-level BVH per mesh, a top-level BVH over instances. **Move an object and you only update the top level**, which is what makes animation affordable. **This is exactly what the hardware APIs expose** (BLAS/TLAS in DXR and Vulkan RT).

## Whitted ray tracing
<!-- bite: a9477bb3-c570-4162-912c-87915c0998a3 -->

**The 1980 original — recursive, and deterministic.**

```text
trace(ray):
    hit = nearest_intersection(ray)
    colour  = direct_lighting(hit)              # shadow ray per light
    colour += reflectivity * trace(reflect_ray)  # recurse
    colour += transparency * trace(refract_ray)  # recurse
    return colour
```

**Gives you sharp reflections, sharp refractions and hard shadows** — the classic chrome-spheres-and-checkerboard look, and that aesthetic is a direct consequence of the algorithm's limitations.

**What it can't do:** soft shadows, glossy reflections, colour bleeding, caustics — **anything requiring an *integral* rather than a single ray.** It samples one direction where physics integrates over many.

## Path tracing
<!-- bite: 1584279d-bc1c-4530-b390-ddd1753cdd89 -->

**The correct approach: Monte Carlo estimation of the rendering equation.**

```text
trace(ray, depth):
    if depth > max: return 0
    hit = nearest_intersection(ray)
    if not hit: return environment(ray)

    new_dir = sample_BRDF(hit)              # random, weighted by the BRDF
    L_in    = trace(new_dir, depth + 1)     # ONE bounce, randomly chosen
    return emitted(hit) + BRDF * L_in * cos(θ) / pdf(new_dir)
```

**One randomly-chosen path per sample.** Average many samples per pixel.

> **This converges to the true solution of the rendering equation** — Kajiya, 1986. **Every global effect emerges automatically**: soft shadows from sampling area lights, colour bleeding from diffuse bounces, caustics from specular paths, depth of field from sampling the lens aperture.
>
> **You don't implement soft shadows. You implement sampling, and soft shadows happen.** That's the appeal.

## Path tracing's cost: noise
<!-- bite: ad59d35e-66f0-4cb8-9f91-a5ddfcd40aae -->

**The cost is noise, and it converges slowly:**

$$\text{error} \propto \frac{1}{\sqrt{N}}$$

**4× the samples for 2× less noise.** → [[mathematics/07-applied-and-computational/01-numerical-methods/10-numerical-integration/index|Monte Carlo]]

**Which is why film renders take hours per frame at thousands of samples**, and why the noise-reduction techniques below are not optional extras.

## Seeing the noise fall
<!-- bite: fc1a1686-0136-4884-bd57-0c56934631ad -->

![Measured noise of a Monte Carlo estimate against the number of samples per pixel, on log scales. Each dot is the root-mean-square error over 400 runs of estimating how much of a pixel a quarter disc covers. Every 4 times more samples roughly halves the error, following the 1 over √N line: from about 0.42 at 1 sample to about 0.013 at 1024](images/sweep-mc-noise.svg)

Measured, not assumed: 400 runs at each sample count, each estimating how much of a pixel a quarter disc covers. Every 4× more samples roughly halves the error, from 0.42 at 1 sample to 0.013 at 1024, along the $1/\sqrt{N}$ line.

## Variance reduction
<!-- bite: 29295203-f517-4af4-a086-b6b4630c59de -->

**Making path tracing converge faster** — this is where most of the engineering is.

**Importance sampling** — sample directions proportional to where the integrand is large. **Sampling the BRDF lobe rather than the hemisphere uniformly is the single biggest win.**

**Next event estimation (direct light sampling)** — at each bounce, *also* cast a ray directly at a light rather than hoping a random bounce finds one.

> **Without NEE, a small bright light is almost never hit by chance** — you get an extremely noisy image or a black one. **With it, direct lighting converges almost immediately** and only indirect light remains noisy. **Essentially mandatory.**

## Variance reduction: MIS and more
<!-- bite: 16f28de8-2dfe-41e8-98b4-d479ec0a8867 -->

**Multiple importance sampling (MIS)** — combine BRDF sampling and light sampling with weights that favour whichever is better for the current configuration. **Veach's 1995 result**, and it's what makes both glossy surfaces and small lights work in the same renderer.

**Russian roulette** — terminate paths probabilistically instead of at a fixed depth, dividing by the survival probability. **Unbiased, and it stops you wasting samples on paths contributing almost nothing.**

**Low-discrepancy sequences** — Sobol or Halton instead of pure random. **Better-distributed samples converge faster**, approaching $O(1/N)$ for smooth integrands.

## Variance reduction: blue noise and denoising
<!-- bite: c39a8a3f-e7e2-4f74-b97c-cb572ad7e604 -->

**Blue-noise sample distribution across pixels** — the error becomes high-frequency, which denoisers and the eye handle far better than clumped noise. → [[computer-graphics/31-textures-and-sampling|Sampling]]

**Bidirectional path tracing** traces from the camera *and* the light and connects them — **much better for caustics and light through small openings**, which forward paths find by chance almost never.

## Denoising
<!-- bite: 49d67d49-6174-432d-82d0-631caf98c274 -->

**The development that made real-time ray tracing viable.**

> **Instead of tracing until the noise goes away, trace 1–4 samples per pixel and *denoise* aggressively.**

**Modern denoisers use auxiliary buffers** — albedo, normals, depth, motion vectors — **which are cheap and noise-free** because they come from the rasterised G-buffer. **Knowing the surface normal and albedo lets a denoiser separate lighting noise from genuine texture detail.**

**Temporal accumulation** reuses previous frames via motion vectors, which is where most of the effective sample count comes from.

**NVIDIA OptiX Denoiser, Intel Open Image Denoise, ReSTIR** for real-time; **ReSTIR in particular** (spatiotemporal reservoir resampling, 2020) reuses light samples across neighbouring pixels and frames and was a genuine step change.

**The cost is artefacts:** ghosting on fast motion, blurred detail, and temporal lag. **Denoising is why real-time ray tracing works and why it sometimes looks smeary.**

## Hardware ray tracing
<!-- bite: 5b7a07a3-da03-40dc-a92a-5af0cc6cd75f -->

**2018 onwards: dedicated silicon.**

**RT cores accelerate two things:** BVH traversal and ray–triangle intersection. **The rest — shading, sampling — runs on the normal shader cores.**

**The API model** (DXR, Vulkan RT, Metal) introduces new shader stages:

| Stage | Runs when |
|---|---|
| **Ray generation** | once per pixel — you cast the primary ray |
| **Intersection** | custom primitives (spheres, SDFs) |
| **Any-hit** | every candidate hit — alpha testing |
| **Closest-hit** | the nearest hit — shading |
| **Miss** | nothing hit — environment |

## Hardware ray tracing: the shader binding table and more
<!-- bite: e1a9c0d8-1ee7-4b2e-9f06-7587916eaa8c -->

**Plus the shader binding table**, mapping geometry to shaders.

> **The practical reality: games are hybrid, not path-traced.** Rasterise primary visibility (fast, and every pixel needs it), then ray-trace the specific effects where rasterisation's approximations show most — **shadows first, then reflections, then ambient occlusion, then full global illumination.**
>
> **Full path-traced modes exist** (Cyberpunk's Overdrive, Portal RTX) and need aggressive denoising plus upscaling to be playable. **The trend is clear and the transition is gradual.**

## Where ray tracing goes beyond rendering
<!-- bite: 7bc33c7e-cf37-43b9-a5bb-3a5316222a50 -->

**The same machinery, elsewhere:**

**Collision detection and physics** — ray casts and sweeps. → [[computer-graphics/34-animation-and-simulation|Simulation]]

**Robotics** — lidar simulation is literally ray casting, and visibility queries for planning. → [[robotics/15-localisation-and-slam|SLAM]]

**Acoustics** — sound propagation modelled with rays.

**Radio propagation** — coverage prediction for wireless planning.

**Radiation transport** — medical physics and nuclear engineering use the same Monte Carlo transport equations.

**Differentiable rendering and NeRFs** — volumetric ray marching, differentiated to fit a scene to photographs.

## Practical notes
<!-- bite: 6bf1a341-d5bd-48d5-990d-88cc41e62637 -->

**Build a good BVH.** SAH is worth the build cost.

**Implement next event estimation early.** Without it your renders are unusably noisy.

**Use MIS** once you have both BRDF and light sampling.

**Use Russian roulette** rather than a hard depth cap.

**Watch for self-intersection.** A ray starting exactly on a surface re-hits it due to floating-point error — **shadow acne, again.** Offset the ray origin along the normal, or use a minimum $t$. **This is the first bug every ray tracer hits.** → [[mathematics/07-applied-and-computational/01-numerical-methods/02-floating-point-and-error|Floating point]]

## More practical notes on ray tracing
<!-- bite: fc67c5e0-4d48-49cc-8878-72ed8b52ebf2 -->

**Trace in linear colour space** and tone map at the end. → [[computer-graphics/30-shading-and-lighting|Colour]]

**Validate with a furnace test:** a scene with a uniform environment light and a white diffuse object should render the object exactly the same brightness as the background. **Any deviation means your BRDF isn't energy-conserving or your sampling weights are wrong.** It's the manufactured-solution idea applied to rendering, and it catches a whole class of subtle bugs. → [[mathematics/07-applied-and-computational/01-numerical-methods/12-partial-differential-equations|Verification]]

**Start with a CPU path tracer.** *Ray Tracing in One Weekend* is genuinely a weekend, produces a real image, and teaches the whole structure before any API complexity.

## Check your understanding
<!-- bite: 3d04e247-02c6-4111-a54e-6b9812b50875 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4bcb20cb" -->
   What makes ray tracing practical at all, instead of testing every ray against every triangle?

   - [x] A bounding volume hierarchy (BVH)
   - [ ] A z-buffer
   - [ ] Mipmaps

   <details><summary>Answer</summary>

   The BVH: a tree of nested boxes, so a ray that misses a box skips everything inside. It is the difference between billions of intersection tests and thousands.

   </details>

2. <!-- q: mcq id="d8adc23a" -->
   Which effects can't Whitted ray tracing produce? Choose all that apply.

   - [x] Soft shadows
   - [x] Glossy reflections
   - [x] Colour bleeding
   - [ ] Sharp mirror reflections

   <details><summary>Answer</summary>

   Anything that needs an integral rather than a single ray. Sharp reflections, refractions and hard shadows are exactly what it does well.

   </details>

3. <!-- q: gap id="32d75943" answers="next event estimation|nee|direct light sampling" -->
   Fill in the gap. At each bounce, also casting a ray straight at a light, so small bright lights aren't missed, is called ___.

   <details><summary>Answer</summary>

   Next event estimation (direct light sampling). Without it, a small bright light is almost never hit by chance.

   </details>

4. <!-- q: mcq id="b90132da" -->
   A new ray tracer shows speckled dark spots on every surface. What is the classic cause?

   - [x] Self-intersection: rays starting on a surface re-hit it due to floating-point error
   - [ ] Too many samples per pixel
   - [ ] The BVH is too deep

   <details><summary>Answer</summary>

   Self-intersection — shadow acne again. Offset the ray origin along the normal, or use a minimum t.

   </details>

5. <!-- q: open id="604750b4" -->
   How did denoising make real-time ray tracing viable, and what does it cost?

   <details><summary>Answer</summary>

   Instead of tracing until the noise goes away, you trace 1–4 samples per pixel and denoise, using cheap noise-free buffers like albedo, normals, depth and motion vectors, and reusing earlier frames. The cost is artefacts: ghosting on fast motion, blurred detail and temporal lag.

   </details>

---

## Before moving on
<!-- bite: 0b6e8924-6750-4aaf-aa8a-768334b38e8e -->

Every picture so far has been one still frame. **Next:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]], making the scene move from one frame to the next.

## Related
<!-- bite: 61e3517d-bc6d-46ce-9ca0-15c845bbef80 -->
- [[computer-graphics/25-how-rendering-works|How Rendering Works]] — the rendering equation
- [[mathematics/07-applied-and-computational/01-numerical-methods/10-numerical-integration/index|Numerical Integration]] — Monte Carlo and variance reduction
- [[computer-graphics/30-shading-and-lighting|Shading and Lighting]] — the BRDFs being sampled
- [[computer-graphics/index|Computer graphics map]]
- [[build-your-own-shit/22-your-own-ray-tracer|Your Own Ray Tracer]] — **this note as running code**, in a weekend, ending with a BVH and the furnace test

## About this lesson
<!-- bite: de9de8ee-fa49-4299-9c98-8d4708a2e810 -->

**Level:** Advanced. **Covers:** Solving light transport properly. BVHs, Monte Carlo, and why the image is noisy.
