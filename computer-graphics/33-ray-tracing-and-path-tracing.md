---
id: 334cfbf8-259d-4263-aa4a-2536fd72d847
---

# Ray Tracing and Path Tracing

**Ray tracing makes realistic pictures by copying the way light travels.**

## Before you start
<!-- bite: 8ad64726-6933-4ddf-b83f-99acfa56f4e2 -->

[[computer-graphics/25-how-rendering-works|Lesson 25]] set up the image-order loop and the rendering equation it approximates ([[computer-graphics/25-how-rendering-works|lesson 25]]). A ray itself is [[computer-graphics/12-vectors-in-graphics-2|lesson 12]]'s $\mathbf{p}(t) = \mathbf{o} + t\mathbf{d}$ ([[computer-graphics/12-vectors-in-graphics-2|lesson 12]]). When a ray hits, what happens next is [[computer-graphics/30-shading-and-lighting|lesson 30]]'s shading ([[computer-graphics/30-shading-and-lighting|lesson 30]]) plus a shadow ray — and path tracing samples that shading's BRDF instead of evaluating it once.

**After this lesson you will be able to:**
1. Solve a ray–sphere intersection by quadratic, and read hit, miss and behind from the roots.
2. Shade a hit point (normal, Lambert term) and test its shadow ray, with the numbers at each step.
3. Price a BVH split with the surface area heuristic and pick the cheaper split.
4. Count the trace calls in a Whitted recursion tree under a depth cap.

## What ray tracing and path tracing are
<!-- bite: c97c98a0-57a2-46fd-812e-4ede67609948 -->

Ray tracing is making a picture by following lines of light, called rays, from the camera out into the scene to see what each one hits. Path tracing follows those rays as they bounce around, which gives the very realistic lighting you see in animated films and in newer games.

Next: casting a single ray.

## Think of it like this
<!-- bite: 81a6f246-b9e3-44e0-ba31-f3598abc97bf -->

Stand in a dark room with a torch and trace, in your mind, the straight line from your eye to whatever it lands on. That traced line is a ray, and asking "what does it hit, and what colour is that spot?" for every point your eye sees is ray tracing. Path tracing extends the trick: from the first hit, the light itself came from somewhere, so trace *that* line backwards too, and again, until the trail of bounces explains the colour.

**Where the analogy stops working.** Your eye receives light spread over a whole cone from glowing surfaces, not one perfect line. A single ray is a sample of that spread — exact for a mirror, a guess for a rough wall — which is why path tracing needs many samples and averages them.

## Terms used in ray tracing
<!-- bite: d5d5a59a-9fb4-4059-a6d7-75db627fb3c4 -->

1. **Ray**: This is the half-line $\mathbf{p}(t) = \mathbf{o} + t\mathbf{d}$ for $t > 0$, from an origin $\mathbf{o}$ in direction $\mathbf{d}$ ([[computer-graphics/12-vectors-in-graphics-2|lesson 12]]). Only $t > 0$ counts: behind the origin is behind the camera.
2. **Hit (intersection)**: This is the nearest point along a ray that lies on a surface — the smallest positive $t$. A miss is a ray with no positive intersection.
3. **BVH (bounding volume hierarchy)**: This is a tree of nested bounding boxes over the scene. A ray missing a box skips everything inside it, turning $O(n)$ tests per ray into about $O(\log n)$.
4. **Whitted ray tracing**: This is the 1980 recursive algorithm: shade the nearest hit, cast a shadow ray per light, and recurse on the reflected and refracted rays to a depth cap.

## Terms used in ray tracing: path tracing
<!-- bite: 7b5d6f8e-2c25-4d35-9602-367b1a86ee6e -->

5. **Path tracing**: This is Monte Carlo estimation of the rendering equation: one randomly chosen bounce per step, averaged over many samples per pixel, converging to the true solution.
6. **Acceleration structure**: This is any spatial structure — BVH, kd-tree, grid — that lets a ray skip geometry it cannot hit. The BVH is the standard because it refits for moving objects and maps to hardware.
7. **SAH (surface area heuristic)**: This is the BVH split rule pricing a split as $\frac{A_L}{A} n_L + \frac{A_R}{A} n_R$: surface-area share times object count, on each side.
8. **Russian roulette**: This is terminating a path probabilistically (survive with probability $p$, divide by $p$) instead of at a fixed depth — unbiased, and it stops wasting samples on dim paths.

## Casting a ray
<!-- bite: 43135eb1-62e1-4cf1-b0c6-72c616f2dd27 -->

$$\mathbf{p}(t) = \mathbf{o} + t\mathbf{d}, \qquad t > 0$$

**Ray–sphere** is a quadratic. **Ray–triangle** is Möller–Trumbore, which computes the barycentric coordinates and $t$ in one go without needing the plane equation — **the standard, and worth knowing by name.**

**Ray–AABB** is the slab method: intersect against three pairs of parallel planes, keep the overlap. **Branch-free and fast**, which matters because it's the inner loop of every BVH traversal.

## Seeing a ray hit a sphere
<!-- bite: 94431f84-a4b6-48f9-89a3-4d55b83ac7ba -->

![A ray p(t) = o + t d from o (0, 1) in direction d (1, 0), with marks at t = 1, 2, 3 and so on. It meets a circle of radius 2 centred at (6, 2) where (t - 6) squared + 1 = 4, a quadratic with two roots: t = 6 - √3 = 4.27, where it enters, and t = 6 + √3 = 7.73, where it leaves. The nearer positive root is the hit. Points with t below 0 are behind the ray's origin and never count](images/sweep-ray-cast.svg)

The ray from $\mathbf{o} = (0, 1)$ along $\mathbf{d} = (1, 0)$, against a circle (a slice through a sphere) of radius 2 at $(6, 2)$: $(t - 6)^2 + 1 = 4$, so $t = 6 \pm \sqrt3$. The smaller positive root, 4.27, is the hit; at 7.73 the ray leaves.

A sphere directly ahead is the cleanest case — run it in 3D with fresh numbers.

## Worked example 1: a ray–sphere hit, in 3D
<!-- bite: 592b212d-bfc4-43c7-9ab4-d146c480a78e -->

**Formula.** $|\mathbf{o} + t\mathbf{d} - \mathbf{c}|^2 = r^2$. With $\mathbf{L} = \mathbf{c} - \mathbf{o}$ and unit $\mathbf{d}$: $t^2 - 2(\mathbf{d} \cdot \mathbf{L})t + (|\mathbf{L}|^2 - r^2) = 0$. Discriminant (quarter form): $\Delta = (\mathbf{d} \cdot \mathbf{L})^2 - (|\mathbf{L}|^2 - r^2)$; roots $t = (\mathbf{d} \cdot \mathbf{L}) \pm \sqrt{\Delta}$. The hit is the smallest positive root.

**Knowns:** $\mathbf{o} = (0, 1, 2)$, $\mathbf{d} = (0, 0, 1)$, centre $\mathbf{c} = (0, 1, 7)$, radius $r = 2$.

**Unknowns:** $\mathbf{L}$, $\mathbf{d} \cdot \mathbf{L}$ and $\Delta = ?$; both roots $= ?$; the hit point $= ?$

## Worked example 1 continued: two roots, one hit
<!-- bite: c0bb4a71-1e47-4776-a1ba-7ebd7e7cbc17 -->

**Put in the values.** $\mathbf{L} = (0, 1, 7) - (0, 1, 2) = (0, 0, 5)$. $\mathbf{d} \cdot \mathbf{L} = 5$ — the centre is $5$ units ahead along the ray. $|\mathbf{L}|^2 = 25$, so $\Delta = 25 - (25 - 4) = \mathbf{4}$, $\sqrt{\Delta} = 2$.

Roots: $t = 5 \pm 2 = \mathbf{3}$ and $\mathbf{7}$. In the substituted equation along the ray's own axis this is $(t - 5)^2 = 4$ — the centre's distance ahead, minus-or-plus the radius, since the ray passes through the centre line here.

Hit at $t = 3$: $\mathbf{p} = \mathbf{o} + 3\mathbf{d} = \mathbf{(0, 1, 5)}$, the near surface. The $t = 7$ root is where the ray would leave the far side — computed, and discarded: the smallest positive root is the visible hit.

## Seeing worked example 1
<!-- bite: ed96289e-0d54-4f2c-b52c-650a7ae81695 -->

![Ray sphere hit in the z-y plane. Ray from o (0, 1, 2) along +z meets sphere centre (0, 1, 7) radius 2. The quadratic (t-5) squared = 4 gives t = 3 and t = 7; the nearer positive root t = 3 is the hit at (0, 1, 5), the second root is the exit](images/part2-ray-sphere-hit.svg)

The orange ray stops at the red hit dot; the dashed continuation to the exit root is the ray the quadratic still describes but the renderer never shades.

## Worked example 2: miss, behind, and inside
<!-- bite: 6a17cd74-be51-4737-aad0-d1feea10f8f0 -->

**Formula.** The same quadratic. Read the answer off the discriminant and the signs: $\Delta < 0$ is a miss; both roots negative is behind; the smallest positive root (if any) is the hit — even when the ray starts inside, where that root is the exit surface.

**Knowns:** $\mathbf{o} = (0, 0, 0)$, $\mathbf{d} = (1, 0, 0)$ for all three. (a) Centre $(6, 3, 0)$, $r = 2$. (b) Centre $(-4, 0, 0)$, $r = 1$. (c) Centre $(0, 0, 0)$, $r = 2$ — the ray starts at the centre.

**Unknowns:** $\Delta$ and roots, and the verdict, for each case $= ?$

![Three ray sphere cases with ray from origin along +x. Miss: centre (6, 3, 0) radius 2, closest approach 3, discriminant negative. Behind: centre (-4, 0, 0) radius 1, roots -5 and -3, both behind the origin. Inside: origin at the centre of a radius 2 sphere, roots -2 and 2, hit at the exit t = 2](images/part2-ray-sphere-cases.svg)

## Worked example 2 continued: the signs are the answer
<!-- bite: 0d9904da-b043-4e7f-ae94-83b576b4e8e1 -->

**Put in the values.** (a) $\mathbf{L} = (6, 3, 0)$, $\mathbf{d} \cdot \mathbf{L} = 6$, $|\mathbf{L}|^2 = 45$, $\Delta = 36 - (45 - 4) = -5 < 0$. **Miss** — the ray passes $3$ units from the centre, outside radius $2$; no roots exist.

(b) $\mathbf{L} = (-4, 0, 0)$, $\mathbf{d} \cdot \mathbf{L} = -4$, $|\mathbf{L}|^2 = 16$, $\Delta = 16 - (16 - 1) = 1$. Roots: $-4 \pm 1 = \mathbf{-5, -3}$. Both negative: the sphere is entirely behind the ray's origin. **Miss** (for this ray), whatever the geometry ahead of the camera might do.

(c) $\mathbf{L} = \mathbf{0}$, $\Delta = 0 - (0 - 4) = 4$. Roots: $\pm 2$. The smallest *positive* root is $\mathbf{t = 2}$ — the exit surface. Starting inside does not break the test; the rule "smallest positive root" already handles it, and the shading normal there points inward-facing (flagged by the sign of the hit, [[computer-graphics/30-shading-and-lighting|lesson 30]]'s two-sided handling).

Three verdicts from one quadratic, before any picture is drawn: negative discriminant, negative roots, positive root. Most ray-tracer bugs in this code are sign bugs in exactly these three branches.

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

## Worked example 3: pricing three BVH splits
<!-- bite: cf2df33e-9de6-442a-9757-c095870ec05b -->

**Formula.** $\text{cost} = \dfrac{A_L}{A} n_L + \dfrac{A_R}{A} n_R$ for a split into left/right children of a parent box with surface area $A$.

**Knowns:** parent area $A = 100$, holding $100$ objects. Split 1: $A_L = 20$, $n_L = 10$; $A_R = 80$, $n_R = 90$. Split 2: $A_L = A_R = 50$, $n_L = n_R = 50$. Split 3: $A_L = 10$, $n_L = 40$; $A_R = 90$, $n_R = 60$.

**Unknowns:** the cost of each split $= ?$; which split SAH chooses $= ?$

![Surface area heuristic costs for splitting a box of area 100. Split 1 areas 20 and 80 with 10 and 90 objects costs 74. Split 2 areas 50 and 50 with 50 objects each costs 50 and wins. Split 3 areas 10 and 90 costs 58](images/part2-ray-sah.svg)

## Worked example 3 continued: the even split wins here
<!-- bite: 4f80e2c6-c109-4bbe-bad8-6489e34e5db7 -->

**Put in the values.** Split 1: $\frac{20}{100} \times 10 + \frac{80}{100} \times 90 = 2 + 72 = \mathbf{74}$.

Split 2: $\frac{50}{100} \times 50 + \frac{50}{100} \times 50 = 25 + 25 = \mathbf{50}$.

Split 3: $\frac{10}{100} \times 40 + \frac{90}{100} \times 60 = 4 + 54 = \mathbf{58}$.

SAH chooses **split 2** (cost $50$). Note split 1's trap: its small child is cheap, but a random ray is four times likelier to enter the big child, where $90$ objects wait — the area weighting is the probability a ray ever pays the count. Where objects cluster, SAH's winner is usually the unequal split that isolates the cluster into a small-area box; here the objects are spread evenly, so the even split prices best.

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

## Worked example 4: shading the hit, then its shadow ray
<!-- bite: 94f279f6-6faa-45cb-bb1b-544f8cb4b00d -->

**Formula.** Hit normal $\mathbf{n} = \frac{\mathbf{p} - \mathbf{c}}{r}$ for a sphere; diffuse from [[computer-graphics/30-shading-and-lighting|lesson 30]], $L_o = \frac{\rho}{\pi} L_i \max(0, \mathbf{n} \cdot \mathbf{l})$; then the shadow test — any hit with $t > 0$ on the ray from $\mathbf{p}$ toward the light zeroes the direct term.

**Knowns:** worked example 1's hit, $\mathbf{p} = (0, 1, 5)$ on centre $(0, 1, 7)$, $r = 2$. A light straight back along $-z$: $\mathbf{l} = (0, 0, -1)$, $L_i = \pi$ white. Albedo $\rho = (0.5, 0.25, 0)$. A blocker sphere centred $(0, 1, 1)$, $r = 0.5$, sits between the point and the light.

**Unknowns:** $\mathbf{n}$ and $\mathbf{n} \cdot \mathbf{l} = ?$; unshadowed diffuse $= ?$; shadow-ray roots $= ?$; final direct light $= ?$

## Worked example 4 continued: perfect diffuse, zeroed by one ray
<!-- bite: a737e4ae-ce1e-42ad-932b-2f3952fc85d0 -->

**Put in the values.** Normal: $\mathbf{n} = \frac{(0,1,5) - (0,1,7)}{2} = \mathbf{(0, 0, -1)}$. Dot with the light direction: $(0,0,-1) \cdot (0,0,-1) = \mathbf{1}$ — head-on, the brightest possible Lambert term: $\frac{\rho}{\pi} \times \pi \times 1 = \rho = (0.5, 0.25, 0)$ if unshadowed.

Shadow ray: origin $\mathbf{p}$, direction $(0, 0, -1)$, against the blocker $\mathbf{L} = (0,1,1) - (0,1,5) = (0, 0, -4)$. $\mathbf{d} \cdot \mathbf{L} = 4$, $|\mathbf{L}|^2 = 16$, $\Delta = 16 - (16 - 0.25) = 0.25$. Roots: $4 \pm 0.5 = \mathbf{3.5,\ 4.5}$. A positive root exists: **blocked**.

Final direct light: $\mathbf{0}$. The most favourable diffuse geometry in the scene, erased by one $0.5$-radius sphere that a rasteriser's fragment could not have known about — [[computer-graphics/25-how-rendering-works|lesson 25]]'s global-versus-local trade, in one hit point.

## Seeing worked example 4
<!-- bite: b9286af0-fb60-4135-9bce-4283c16a5634 -->

![Shading a hit point and testing its shadow. The ray hits (0, 1, 5) with normal (0, 0, -1) facing the light head-on: dot 1, diffuse would be the full albedo. But a blocker sphere at (0, 1, 1) radius 0.5 sits on the shadow ray at t = 3.5, so the point is in shadow and direct light contributes 0](images/part2-ray-shading-hit.svg)

The green normal and the orange shadow ray are the same line here — head-on light — which is why the blocker, sitting on that line, zeroes a dot product of exactly $1$.

## Worked example 5: counting the Whitted recursion tree
<!-- bite: 990b1c1f-c422-46de-932a-eafc33619cd0 -->

**Formula.** Each `trace` call on a hit spawns two recursive calls (reflected, refracted) until the depth cap: calls at depth $d$ are $2^d$ (one surface type assumed throughout, for counting).

**Knowns:** the pseudocode above with a depth cap where `depth > max` returns $0$; take $\text{max} = 2$. Every hit is both reflective and transparent, so every call spawns both children.

**Unknowns:** calls at depths $0, 1, 2 = ?$; total calls $= ?$; calls if the cap rose to $3 = ?$

![Whitted recursion counted with a depth cap of 2. Depth 0: the primary ray, 1 call. Depth 1: reflected and refracted rays from the mirror hit, 2 calls. Depth 2: each spawns two more, 4 calls, then the cap stops recursion. 7 trace calls in all, shadow rays excluded](images/part2-ray-recursion.svg)

## Worked example 5 continued: seven calls at cap two
<!-- bite: b6daf988-9676-4113-ac78-aa6b4f0aaba2 -->

**Put in the values.** Depth $0$: the camera ray: $\mathbf{1}$ call. Depth $1$: reflect + refract: $\mathbf{2}$. Depth $2$: each of those spawns two: $\mathbf{4}$. Total: $1 + 2 + 4 = \mathbf{7}$ trace calls (shadow rays per light are *inside* each call and not counted here).

Raise the cap to $3$ and depth $3$ adds $8$: $15$ calls. The tree doubles per level, which is why Whitted renderers needed the depth cap at all — and why path tracing's one-random-child-per-bounce (next bite) replaced the doubling tree with a single path, paying in noise instead of in calls.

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

**4× the samples for 2× less noise.** → [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/index|Monte Carlo]]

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

**Watch for self-intersection.** A ray starting exactly on a surface re-hits it due to floating-point error — **shadow acne, again.** Offset the ray origin along the normal, or use a minimum $t$. **This is the first bug every ray tracer hits.** → [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1|Floating point]]

## More practical notes on ray tracing
<!-- bite: fc67c5e0-4d48-49cc-8878-72ed8b52ebf2 -->

**Trace in linear colour space** and tone map at the end. → [[computer-graphics/30-shading-and-lighting|Colour]]

**Validate with a furnace test:** a scene with a uniform environment light and a white diffuse object should render the object exactly the same brightness as the background. **Any deviation means your BRDF isn't energy-conserving or your sampling weights are wrong.** It's the manufactured-solution idea applied to rendering, and it catches a whole class of subtle bugs. → [[mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-2|Verification]]

**Start with a CPU path tracer.** *Ray Tracing in One Weekend* is genuinely a weekend, produces a real image, and teaches the whole structure before any API complexity.

## Common pitfalls
<!-- bite: 940f9df2-b761-4483-abd9-93dbf532ca62 -->

1. **Taking the larger root as the hit.** The visible hit is the smallest *positive* root (worked example 1: $t = 3$, not $7$). The far root is the exit — shading it puts the surface on the inside of the sphere.
2. **Forgetting $t > 0$.** A sphere behind the camera still has roots (worked example 2b: $-5, -3$). Accepting negative $t$ draws geometry behind you into the image.
3. **Self-intersection acne.** A shadow ray starting exactly on its surface re-hits it through floating-point error — speckled dark spots everywhere. Offset the origin along the normal, or use a minimum $t$.

## Common pitfalls: sampling
<!-- bite: 1f32220c-fdf3-4680-ba3d-1d0b9ca23be2 -->

4. **Hard depth caps in path tracing.** A fixed cap biases the result dark (long paths truncated, not terminated fairly). Russian roulette terminates probabilistically and stays unbiased.
5. **Skipping next event estimation.** Without it, a small bright light is hit by chance almost never, and the image is black or uselessly noisy no matter the sample count nearby.
6. **Tracing in display space.** Work in linear HDR and tone map at the end ([[computer-graphics/30-shading-and-lighting|lesson 30]]). Averaging sRGB values through bounces compounds the gamma error worked example 5 of [[computer-graphics/30-shading-and-lighting|lesson 30]] priced at $2.3\times$.

## Limits: one ray against an integral
<!-- bite: 7c1ff27a-615b-407a-b6ed-2426579e1fd8 -->

- **Whitted samples one direction where physics integrates.** Soft shadows, glossy transport and colour bleeding are integrals over direction; a single reflected ray cannot represent them, only sharp mirror answers.
- **Path tracing converges as $1/\sqrt{N}$.** Halving noise costs $4\times$ the samples ([[computer-graphics/25-how-rendering-works|lesson 25]]); denoising buys the rest back at the price of ghosting and blurred detail.
- **Acceleration is not free either.** BVHs cost build time and memory, and dynamic scenes pay refit or rebuild per frame — the log factor is bought with engineering, not given.

## Practice — independent tasks
<!-- bite: d4c22c1d-8b52-434c-ace1-22d4ea43f179 -->

1. **A sphere dead ahead** — $\mathbf{o} = (0,0,0)$, $\mathbf{d} = (1,0,0)$, centre $(5,0,0)$, $r = 1$. **Done when** $\Delta = 25 - (25 - 1) = 1$ and the hit is $t = 4$ at $(4,0,0)$, the far root $6$ discarded.
2. **Price two more splits** — parent area $200$. Split X: areas $40/160$, objects $20/180$. Split Y: areas $100/100$, objects $100/100$. **Done when** X costs $0.2 \times 20 + 0.8 \times 180 = 148$, Y costs $100$, and Y wins.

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

## Check your understanding: worked problems
<!-- bite: 9eea71d4-d20e-4e21-a437-e554150c5654 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="79b32ca5" answer="7" -->
   Ray $\mathbf{o} = (0,0,0)$, $\mathbf{d} = (1,0,0)$ against a sphere centre $(10,0,0)$, $r = 3$. What is the hit $t$?

   <details><summary>Answer</summary>

   $\mathbf{L} = (10,0,0)$, $\Delta = 100 - (100 - 9) = 9$, roots $10 \pm 3 = 7, 13$. Smallest positive: **7**.

   </details>

2. <!-- q: exact id="17bcd0b4" answer="-21" -->
   Same ray against centre $(4,5,0)$, $r = 2$. What is the discriminant $\Delta = (\mathbf{d} \cdot \mathbf{L})^2 - (|\mathbf{L}|^2 - r^2)$, and hence the verdict?

   <details><summary>Answer</summary>

   $\mathbf{d} \cdot \mathbf{L} = 4$, $|\mathbf{L}|^2 = 41$: $\Delta = 16 - (41 - 4) = \mathbf{-21}$. Negative — a miss; the ray passes $5$ units from the centre, outside $r = 2$.

   </details>

3. <!-- q: exact id="40b129d9" answer="0.6" -->
   A hit has normal $\mathbf{n} = (0,0,-1)$ and light direction $\mathbf{l} = (0,0,-1)$. Albedo red channel $0.6$, $L_i = \pi$ white, no blocker. What is the red diffuse term?

   <details><summary>Answer</summary>

   Dot $= 1$, so red $= \frac{0.6}{\pi} \times \pi \times 1 = 0.6$ — full albedo, head-on.

   </details>

4. <!-- q: exact id="a7e6afa9" answer="65" -->
   SAH: parent area $100$. A split gives $A_L = 25$, $n_L = 20$; $A_R = 75$, $n_R = 80$. What is the cost?

   <details><summary>Answer</summary>

   $\frac{25}{100} \times 20 + \frac{75}{100} \times 80 = 5 + 60 = 65$.

   </details>

5. <!-- q: exact id="f75e4f68" answer="15" -->
   A Whitted tree spawns reflect and refract children per call, capped at depth $3$ (depths $0$–$3$). How many trace calls in total?

   <details><summary>Answer</summary>

   Per depth: $1, 2, 4, 8$. Total $1 + 2 + 4 + 8 = 15$ calls — the doubling tree the cap exists to stop.

   </details>

---

## Before moving on
<!-- bite: 0b6e8924-6750-4aaf-aa8a-768334b38e8e -->

Every picture so far has been one still frame. **Next:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]], making the scene move from one frame to the next.

## Related
<!-- bite: 61e3517d-bc6d-46ce-9ca0-15c845bbef80 -->
- [[computer-graphics/25-how-rendering-works|How Rendering Works]] — the rendering equation
- [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/index|Numerical Integration]] — Monte Carlo and variance reduction
- [[computer-graphics/30-shading-and-lighting|Shading and Lighting]] — the BRDFs being sampled
- [[computer-graphics/index|Computer graphics map]]
- [[build-your-own-shit/22-your-own-ray-tracer|Your Own Ray Tracer]] — **this note as running code**, in a weekend, ending with a BVH and the furnace test

## About this lesson
<!-- bite: de9de8ee-fa49-4299-9c98-8d4708a2e810 -->

**Level:** Advanced. **Covers:** Solving light transport properly. BVHs, Monte Carlo, and why the image is noisy, in five worked examples (a 3D ray–sphere hit at $t = 3$; miss, behind-camera and inside-origin cases read off the discriminant and root signs; three SAH splits priced at $74$, $50$ and $58$; a hit point shaded head-on then shadowed by a blocker at $t = 3.5$ on its shadow ray; the Whitted recursion tree counted at $7$ calls under a depth cap of $2$), each pictured in `scripts/diagrams/cg_part2.py` (`ray_sphere_hit`, `ray_sphere_cases`, `ray_sah_cost`, `ray_shading_hit`, `ray_recursion_count`). Brought to standard: Before you start, an everyday picture, numbered terms, pitfalls and limits, and the quiz taken from 5 to 10 questions with a worked-problems set.
