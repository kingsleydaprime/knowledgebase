---
id: 48d51794-ad68-45a6-b80e-483c713577ac
---

# The GPU Graphics Pipeline

**The GPU graphics pipeline is the series of stages a graphics card runs to turn 3D shapes into a finished picture.**

## Before you start
<!-- bite: e60d4fdf-2220-4f74-8120-569857dd8f85 -->

You go through the stages in order across the last four lessons: transforms producing clip space ([[computer-graphics/28-the-transform-pipeline|lesson 28]]), rasterisation producing fragments ([[computer-graphics/29-rasterisation|lesson 29]]), shading and texturing colouring them ([[computer-graphics/30-shading-and-lighting|lesson 30]], [[computer-graphics/31-textures-and-sampling|lesson 31]]). The hardware underneath — warps, occupancy, memory — is [[gpu-and-parallel-computing/02-gpu-architecture|GPU Architecture]], and compute shaders reuse the model from [[gpu-and-parallel-computing/03-the-programming-model|The Compute Programming Model]].

**After this lesson you will be able to:**
1. Trace one mesh through every stage, stating the invocation count at the programmable stages.
2. Decide, from a resolution-halving test with numbers, whether a frame is CPU-bound or GPU-bound.
3. Cost a divergent warp and a badly-staged calculation in lost instructions and extra invocations.
4. Show, frame by frame, how many buffer copies a given GPU lag requires.

## What the GPU graphics pipeline is
<!-- bite: 1914452a-0726-4100-a446-97c6eabaf7b4 -->

[[computer-graphics/28-the-transform-pipeline|Lesson 28]] to [[computer-graphics/31-textures-and-sampling|lesson 31]] ran the steps one at a time. How does a graphics card run them all at once? It gives each stage its own place in a line, so they all work at the same time on different triangles. Some stages are fixed, and some are written by programmers. Every game on a phone, console or PC goes through this pipeline for every frame it shows.

Next: the stages, in order.

## Think of it like this
<!-- bite: ea56eae9-849a-46df-89c4-3fcecd3bdc31 -->

A restaurant kitchen on a Friday night: a prep cook portions ingredients (vertex stage), pass-throughs move plates along (fixed-function stages), and the grill station finishes each plate to order (fragment stage). Thousands of plates flow at once, each station working on different plates in parallel, and the order ticket — the draw call — is what the front of house hands over. The pipeline is that kitchen: stages in a fixed order, each stage massively parallel, plates (vertices, then fragments) streaming through.

**Where the analogy stops working.** A kitchen's stations are synchronous — a plate moves only when the next station is free. The GPU pipeline is not: the CPU writes orders several frames ahead while the card is still cooking earlier ones, which is why buffering and fences (worked example 4) exist at all.

## Terms used in the GPU pipeline
<!-- bite: f73cdbfc-47da-4861-80ce-f23887838910 -->

1. **Pipeline stage**: This is one step every vertex or fragment passes through, in a fixed order. Some stages are programmable (shaders you write); the rest are fixed-function (stages you only configure).
2. **Vertex shader**: This is the programmable stage running once per vertex, transforming it to clip space and passing attributes onward.
3. **Fragment shader**: This is the programmable stage running once per covered fragment, computing its colour — where shading and texturing happen, and usually where the time goes.
4. **Draw call**: This is one instruction from the CPU telling the GPU to render a batch of primitives with a bound pipeline state. Thousands per frame usually means CPU-bound.

## Terms used in the GPU pipeline: concurrency
<!-- bite: 4c5da082-ba0c-4a62-9d2a-4916a65c8d2d -->

5. **Warp**: This is the group of threads (32 lanes on NVIDIA hardware) executing one instruction together. Divergent branches serialise both paths through the warp.
6. **Fence**: This is a CPU–GPU synchronisation point: the CPU waits, via a fence, until the GPU has finished work touching a resource.
7. **Barrier**: This is a GPU-side ordering declaration that a resource's layout or access pattern is changing, so caches flush and prior writes complete before the new use.
8. **Compute shader**: This is a general-purpose GPU kernel with no graphics pipeline around it — the CUDA-style model inside the same API, used for post-processing, particles, culling and physics.

## The stages
<!-- bite: 338491f5-8387-468a-a890-1aeac19d8053 -->

![GPU pipeline stages from vertex buffer to framebuffer: vertex shader, optional tessellation and geometry shader, fixed-function clip, cull and rasterise, fragment shader, and fixed-function depth, stencil and blend. Blue stages are programmable, grey are fixed function.](images/gpu-pipeline-stages.svg)

**Programmable stages you write; fixed-function stages you configure.**

**Vertex shader** — runs once per vertex. **Transform to clip space**, pass through attributes. → [[computer-graphics/28-the-transform-pipeline|Transforms]]

## The later stages: fragment shader to output
<!-- bite: e2ca5f34-cdb0-4d1c-b076-9d1611c4f2ee -->

**Fragment (pixel) shader** — runs once per covered fragment. **Compute colour.** This is where shading and texturing happen, and **it's usually where the time goes.** → [[computer-graphics/30-shading-and-lighting|Shading]]

**Geometry shader** — can emit new primitives. **Flexible and slow on most hardware** — it serialises output ordering. **Compute shaders are almost always the better answer**, and GS is essentially deprecated in practice.

**Tessellation** — subdivide patches on-GPU. Useful for displacement and terrain; largely superseded by mesh shaders and by Nanite-style approaches.

## Worked example 1: one cube through every stage
<!-- bite: 2b5d8aec-2b28-4ef0-aa98-9fae99f4dbaf -->

**Formula.** Vertex-shader invocations $=$ stored vertices (indexed sharing means a shared vertex transforms once). Fragment-shader invocations $=$ covered fragments $=$ triangles $\times$ fragments per triangle, after clipping and culling.

**Knowns:** the cube of [[computer-graphics/26-geometry-and-meshes|lesson 26]], worked example 3: stored with attributes split, $24$ vertices, $12$ triangles. Suppose it projects small: every triangle covers $21$ pixel centres (the count from [[computer-graphics/29-rasterisation|lesson 29]]'s filled triangle). Assume every triangle passes clipping and back-face culling.

**Unknowns:** vertex-shader invocations $= ?$; fragments produced $= ?$; fragment-shader invocations $= ?$

## Worked example 1 continued: 24 into the front, 252 out of the back
<!-- bite: b7211515-01c0-4228-b3fe-9c19d6f9185d -->

**Put in the values.** Vertex shader: once per stored vertex $= \mathbf{24}$ invocations. (Non-indexed storage would have made it $36$ before the vertex cache — [[computer-graphics/26-geometry-and-meshes|lesson 26]]'s counts again.)

Fixed-function clip/cull: $12$ triangles in, $12$ out by assumption. Rasteriser: $12 \times 21 = \mathbf{252}$ fragments.

Fragment shader: once per fragment $= \mathbf{252}$ invocations, each then facing the fixed-function depth test.

The expansion is the pipeline's character in miniature: $24$ units of vertex work become $252$ units of fragment work, a $10.5\times$ growth for this small cube — and for a screen-filling triangle the growth is $50000$ fragments from $3$ vertices (worked example 3). Where a calculation belongs in the pipeline is decided by which side of that expansion it sits on.

## Seeing worked example 1
<!-- bite: 182c967a-5ad5-4dbd-83df-0ece8dd36527 -->

![One indexed cube traced through the pipeline stages. The vertex shader runs once per stored vertex: 24 invocations for the 24 attribute-split corners. Clipping passes all 12 triangles (assumed). The rasteriser produces 21 fragments per triangle, 252 in all, and the fragment shader runs once per fragment: 252 invocations](images/part2-gpu-stage-trace.svg)

Blue and orange boxes are stages you program; grey ones you configure. The fixed-function middle is where $12$ triangles become $252$ fragments — the expansion no shader code controls, only feeds.

## Compute shaders
<!-- bite: f28768c8-6824-4087-a809-558e49da71dc -->

**The stage that broke the pipeline open.**

**A compute shader is a general-purpose kernel with no fixed-function graphics around it** — the same model as [[gpu-and-parallel-computing/03-the-programming-model|CUDA]]: workgroups, shared memory, barriers.

**What it enabled:**

- **Post-processing** — bloom, tone mapping, blur, TAA resolve
- **Particle systems** entirely on-GPU
- **Culling and draw-call generation** on-GPU → GPU-driven rendering
- **Physics, cloth, fluids**
- **Light binning** for clustered forward shading
- **Building acceleration structures**

## GPU-driven rendering and mesh shaders
<!-- bite: 1f45bf7a-8e67-410d-9d43-469498c58d54 -->

> **"GPU-driven rendering" is the current direction**: the GPU culls, decides what to draw, and generates its own draw calls via indirect dispatch — **with the CPU barely involved.** The CPU submitting draw calls was the bottleneck, and compute shaders removed it.

**Mesh shaders** (2018+) replace the vertex/geometry/tessellation front end with a compute-like model that emits small "meshlets" directly. **More flexible, better culling granularity**, and it's how Nanite works.

## The APIs
<!-- bite: b4f8451b-559b-4981-9fb8-fa703d6b3e67 -->

| API | Character |
|---|---|
| **OpenGL** | old, high-level, global state machine. **Easiest to learn**, effectively legacy |
| **Vulkan** | explicit, verbose, low overhead. **~1000 lines for a triangle** |
| **Direct3D 12** | Windows/Xbox equivalent of Vulkan |
| **Metal** | Apple. **Nicer ergonomics than Vulkan**, same explicitness |
| **WebGPU** | **the modern portable one.** Vulkan-like concepts, sane defaults |

> **The explicit APIs exist because the drivers were guessing.** OpenGL drivers did shader recompilation, state validation and memory management behind your back — **unpredictable hitches, and vendor-specific behaviour.** Vulkan and D3D12 move those decisions to you: explicit memory allocation, explicit synchronisation, pre-compiled pipeline state objects.
>
> **The cost is enormous verbosity.** The benefits are predictable performance and multi-threaded command recording — **which matter for a shipping engine and are pure overhead for learning.**

## Which graphics API to learn
<!-- bite: e72583ff-8ba2-41a7-9554-b6d462b5ec87 -->

**The practical recommendation: learn on WebGPU or OpenGL, not Vulkan.** WebGPU has the modern concepts (explicit pipelines, bind groups, command buffers) without the 1000-line triangle, and it runs in a browser. **You'll learn the ideas faster and can move to Vulkan later if you need to.**

## Shading languages
<!-- bite: 32dd7c0a-5311-4079-a7ec-22bba1905cb0 -->

**GLSL** (OpenGL/Vulkan), **HLSL** (D3D, and increasingly everywhere), **WGSL** (WebGPU), **MSL** (Metal). **All C-like, and mutually translatable** via `SPIR-V` and tools like `SPIRV-Cross`.

```glsl
// vertex
layout(location=0) in vec3 pos;
uniform mat4 mvp;
void main() { gl_Position = mvp * vec4(pos, 1.0); }

// fragment
layout(location=0) out vec4 colour;
void main() { colour = vec4(1.0, 0.5, 0.2, 1.0); }
```

## Shader performance rules
<!-- bite: 928870ba-2c98-41fe-8704-b2d2d5b21016 -->

**Shader performance rules, and they're the [[gpu-and-parallel-computing/02-gpu-architecture|warp]] rules restated:**

**Avoid divergent branches.** Threads in a warp execute both paths. **Uniform branches (same for the whole draw) are free.**

**Minimise texture fetches**, and keep them cache-coherent.

**Watch register pressure.** Complex shaders reduce occupancy.

**Avoid `discard`** — it disables early-Z. → [[computer-graphics/29-rasterisation|Early-Z]]

## Worked example 2: what a divergent warp costs
<!-- bite: 98ae6cbb-f66b-48e1-86b2-6290d78c355d -->

**Formula.** A warp executes an instruction for the whole warp. If any lane takes path B, the warp executes path A *and* path B serially, with inactive lanes masked off: cost $=$ instructions$_A +$ instructions$_B$, however few lanes take B.

**Knowns:** a branch where path A is $10$ instructions and path B is $6$. Case 1: all $32$ lanes take A. Case 2: $31$ lanes take A, $1$ takes B.

**Unknowns:** warp cost in each case $= ?$; lane efficiency on path B in case 2 $= ?$

![Warp divergence costs. All 32 threads take path A: 10 instructions per warp. One thread takes path B as well: the warp executes A then B, 16 instructions, with one thread active on B: 1 of 32 lanes useful there. Uniform branches cost only the taken path](images/part2-gpu-warp-divergence.svg)

## Worked example 2 continued: one lane spends sixteen instructions
<!-- bite: f7efe516-b478-4eb0-bec7-5fd35d1210ae -->

**Put in the values.** Case 1: all lanes agree, only path A executes: $\mathbf{10}$ instructions per warp.

Case 2: path A runs with $31$ lanes active, then path B runs with $1$ lane active: $10 + 6 = \mathbf{16}$ instructions — $60\%$ more time to serve one lane's branch. On path B itself, lane efficiency is $1/32 = \mathbf{3.125\%}$: thirty-one lanes masked off, idle.

Worst case is a checkerboard branch (half the lanes each way): both paths run in full, every time, for a branch that a uniform condition — same for the whole draw — would cost at the taken path alone. That is the whole content of "avoid divergent branches": not that branches are expensive, but that disagreement inside a warp serialises.

## More shader performance rules
<!-- bite: 48166ad0-ccd6-4a8d-b124-5c8d09e3e6ae -->

**Prefer built-ins** (`dot`, `mix`, `clamp`, `fma`) — they map to single instructions.

**Do work at the coarsest useful stage.** Per-object uniform > per-vertex > per-fragment. **Moving a calculation from the fragment shader to the vertex shader can be a 100× reduction in how often it runs.**

## Worked example 3: the same work, three stages
<!-- bite: 2376e45a-e438-4762-9d8b-4a3313b535fc -->

**Formula.** Invocations: per-object uniform $= 1$ per draw; vertex shader $=$ vertices; fragment shader $=$ covered fragments. Ratio between stages is the invocation count ratio.

**Knowns:** one large triangle with $3$ vertices, rasterising to $50000$ fragments.

**Unknowns:** invocations if a calculation runs per-object, per-vertex, per-fragment $= ?$; the fragment-to-vertex ratio $= ?$

![Invocation counts for one big triangle covering 50000 fragments. Work moved to the vertex shader runs 3 times, once per vertex. The same work in the fragment shader runs 50000 times, once per fragment: over sixteen thousand times as often](images/part2-gpu-stage-work.svg)

## Worked example 3 continued: 3 against 50000
<!-- bite: c50ea7d3-45d0-4142-a252-a9e545168671 -->

**Put in the values.** Per-object: $\mathbf{1}$ invocation. Per-vertex: $\mathbf{3}$. Per-fragment: $\mathbf{50000}$.

Ratio, fragment against vertex: $50000 / 3 \approx \mathbf{16667\times}$ more invocations — the "100× reduction" of the rule above is the modest version, for a triangle covering a few hundred fragments. The catch is in the saying: per-vertex work is then *interpolated* across the triangle, exact only for quantities linear in screen space ([[computer-graphics/29-rasterisation|lesson 29]]'s perspective correction aside). Moving work upstream buys the ratio and sells exactness; the art is knowing which calculations survive interpolation.

## Resource binding
<!-- bite: 3e86aa0a-a7a5-4591-86e1-fda7a1ac1198 -->

**Getting data to shaders**, and it's where the APIs differ most.

**Uniform buffers (UBO/constant buffers)** — small, read-only, frequently updated. Matrices, material parameters.

**Storage buffers (SSBO)** — large, read-write. Particle data, instance data, compute output.

**Textures and samplers** — the sampler (filtering, wrap mode) is separate from the texture in modern APIs, so one texture can be sampled several ways.

## Resource binding: push constants and more
<!-- bite: f81bf3af-4781-4cd7-8f55-a23a1b039e57 -->

**Push constants** — tiny, fast, no buffer needed. Per-draw indices.

**Descriptor sets / bind groups** — group resources by update frequency. **The standard organisation:**

```text
 set 0:  per-frame     (camera, time, lights)
 set 1:  per-material  (textures, parameters)
 set 2:  per-object    (model matrix)
```

**Bind rarely-changing sets once and leave them.** This organisation directly minimises state changes, which is why the APIs expose it.

**Bindless** — put everything in one large array and index it. **Removes most binding overhead** and is required for GPU-driven rendering.

## Synchronisation
<!-- bite: 5ebdbd35-e39b-41b4-8bf6-f342865103bc -->

**The hardest part of the explicit APIs, and where the bugs are.**

**The CPU and GPU run asynchronously.** The GPU is typically 1–3 frames behind.

**What you must handle:**

**Don't write a buffer the GPU is reading.** Use **double or triple buffering** — $N$ copies of per-frame resources, cycled.

**Fences** — CPU waits for GPU completion. Use them to know when a frame's resources are reusable.

## Worked example 4: how many buffer copies does the lag need?
<!-- bite: 31979031-71a5-4625-939f-18dbc7ffd31a -->

**Formula.** With $N$ copies cycled, frame $f$ writes copy $f \bmod N$ — the copy last used by frame $f - N$. The GPU, lagging $L$ frames behind, is still reading frame $f - L$. Safe exactly when $f - N < f - L$, i.e. $N > L$: copies needed $= L + 1$.

**Knowns:** GPU lag $L = 2$ frames (it is working on frame $f - 2$ while the CPU records frame $f$). Try $N = 3$ copies, then $N = 2$.

**Unknowns:** safe or not for each $N$, frame by frame $= ?$

![Buffer cycling with the GPU two frames behind. With three copies, frames 0 to 5 cycle copies A, B, C, A, B, C while the GPU still reads the frame two back: every write lands on a copy whose frame is finished. With two copies, frame 4 would overwrite copy A while the GPU still reads frame 2 from it](images/part2-gpu-buffering.svg)

## Worked example 4 continued: frame 4 is where double buffering breaks
<!-- bite: c5dd9ba1-5c1d-485e-b0ab-f9d28c9dabe8 -->

**Put in the values.** $N = 3$: frames $0,1,2,3,4,5$ write copies $A,B,C,A,B,C$. At frame $4$ the CPU reuses copy $A$, last holding frame $1$ — long finished (the GPU is on frame $2$). Every reuse is at distance $3 > L = 2$: **safe**.

$N = 2$: copies cycle $A,B,A,B,A$. At frame $4$ the CPU writes copy $A$ again — which held frame $2$, the very frame the lagging GPU is still reading. **Corrupt frame**, intermittently, under load: the worst kind of bug to chase without this arithmetic.

Rule: $N = L + 1$. The fences from the bite above are how the CPU *knows* the lagged frame has finished; the copy count is how far ahead it is allowed to run without waiting.

## Synchronisation: semaphores and more
<!-- bite: 11b71dd3-0863-4a4b-ba56-64ec922b7a94 -->

**Semaphores** — GPU-to-GPU ordering between queues.

**Barriers** — the subtle one. **Declare that a resource's *layout* and *access pattern* are changing** (e.g. render target → shader-readable). **The GPU needs this for cache flushes and layout transitions**, and a missing barrier gives you a race that works on one vendor and corrupts on another.

> **Vulkan's validation layers are essential, not optional.** They catch missing barriers, wrong layouts, incorrect usage flags and synchronisation hazards. **Develop with them on.** The equivalent in D3D12 is the debug layer.

## Debugging and profiling
<!-- bite: 03622ddb-29eb-4a04-ad77-dfcc970515a0 -->

**RenderDoc** — capture a frame, inspect **every draw call, every bound resource, every intermediate buffer, and step through shader execution.** Free, excellent, and the single most valuable graphics tool.

**Nsight Graphics / PIX / Xcode Frame Debugger** — vendor tools with hardware counters.

**What to look for:**

**Draw call count.** Thousands per frame means CPU-bound; batch and instance.

**Overdraw.** Visualise it — RenderDoc can. **Heavy overdraw means poor sorting or too much transparency.**

**Are you CPU- or GPU-bound?** Reduce resolution: **if the frame rate doesn't change, you're CPU-bound** and optimising shaders is wasted effort. **A ten-second test that saves days.**

**Shader complexity vs bandwidth.** Same roofline reasoning as compute. → [[gpu-and-parallel-computing/06-performance-and-the-roofline|Roofline]]

**Pipeline stalls** from synchronisation — visible on a timeline as GPU gaps.

## Worked example 5: halving the resolution, reading the answer
<!-- bite: 4888b0dc-e027-4f53-b05f-255ff68befcb -->

**Formula.** Pixels scale with both dimensions: halving width *and* height quarters the fragment count. If fragments were the bottleneck, frame time falls with them; if the frame rate does not move, fragments were never the bottleneck.

**Knowns:** a scene renders at $30$ fps at $1920 \times 1080$. You drop to $960 \times 540$ and measure $31$ fps.

**Unknowns:** the pixel-count ratio $= ?$; CPU-bound or GPU-bound $= ?$

![The resolution test. At 1920 by 1080 the frame rate is 30 fps over 2073600 pixels. Halving each dimension quarters the pixels to 518400, but the frame rate stays 30 fps. Fragment work quartered and nothing sped up, so the bottleneck is not the GPU fragments: it is the CPU submitting work](images/part2-gpu-resolution-test.svg)

## Worked example 5 continued: quarter the pixels, same frame rate
<!-- bite: 6fc726cd-ce43-4567-98c7-c6ef29dce7b7 -->

**Put in the values.** Full: $1920 \times 1080 = 2073600$ pixels. Halved: $960 \times 540 = 518400$. Ratio: $2073600 / 518400 = \mathbf{4}$ — fragment work quartered.

Frame rate: $30 \to 31$ fps, i.e. frame time $33.3 \to 32.3$ ms. If fragments were the bottleneck, frame time would have fallen toward a quarter ($120$ fps, or as far as the non-fragment remainder allows). It fell by $3\%$. Conclusion: **CPU-bound** — the bottleneck is ahead of the fragment shader entirely: draw-call count, state changes, driver submission. Optimising shaders here is wasted effort; batching, instancing and sorting draws by state (the practical notes) is the fix that moves the needle.

Caveat, honestly: the test separates CPU-submission from fragment throughput. It does not split vertex-bound or bandwidth-bound GPU time from fragment time — only that the quartered quantity was innocent.

## Practical notes
<!-- bite: e0d77281-fbc3-4619-bddd-9e2763a17615 -->

**Start with WebGPU or OpenGL.** Vulkan's explicitness is a distraction while learning the concepts.

**Batch and instance.** Draw call overhead is often the real limit. One instanced draw of 10,000 objects beats 10,000 draws.

**Sort draws by state** — pipeline, then material, then object. **State changes are expensive.**

**Compile pipelines at load time**, not during rendering. **Shader compilation hitches are the classic modern stutter**, and precompilation or a pipeline cache is the fix.

**Test the resolution trick** before optimising anything.

**Use compute shaders** for anything that isn't literally rasterising triangles.

**Read the validation layer output.** It is telling you about real bugs.

## Common pitfalls
<!-- bite: 53724a8c-25bf-498c-ac8c-e29346681601 -->

1. **Optimising shaders while CPU-bound.** Worked example 5: if halving resolution does not move the frame rate, fragment work was innocent. Batch draws first; shader tuning second.
2. **Per-fragment everything.** A calculation that could run per-object or per-vertex runs $50000$ times instead of $3$ on one big triangle (worked example 3). Stage placement is the cheapest optimisation there is.
3. **Divergent branches on data.** A branch taken differently inside a warp serialises both paths (worked example 2). Uniform conditions are free; per-thread conditions are priced by the worse path plus the better one.

## Common pitfalls: synchronisation
<!-- bite: 50b63301-553b-4890-a1f6-e6809c36d2db -->

4. **Writing a buffer the GPU is still reading.** With $N$ copies and lag $L$, safety needs $N > L$ (worked example 4). Double buffering under a 2-frame lag corrupts intermittently — exactly when the scene gets busy.
5. **Skipping barriers and validation.** A missing barrier is a race that can pass on one vendor and corrupt on another. Validation layers on in development, always.
6. **Reaching for `discard` casually.** It disables early-Z ([[computer-graphics/29-rasterisation|lesson 29]]), so hidden fragments run the full shader. Alpha testing is sometimes worth it; it is never free.

## Limits: what the pipeline cannot hide
<!-- bite: ce82fe65-6368-4386-91e7-c5c780983bd8 -->

- **The stages are a one-way stream.** A fragment cannot feed back into the vertex stage of the same draw; feedback needs a new pass, which is why compute shaders and multi-pass designs exist around the pipeline's edges.
- **Explicit APIs charge their verbosity upfront.** Vulkan's $\sim$1000-line triangle buys predictable performance and multi-threaded recording; for learning, that overhead teaches the API, not the graphics.
- **The resolution test has one bit of information.** It separates submission-bound from fragment-bound and nothing finer: vertex-bound, bandwidth-bound and stall-bound frames all answer "unchanged" to halved pixels and need their own measurements.

## Practice — independent tasks
<!-- bite: 7b3d0120-3134-459e-9f54-85fe97267aa1 -->

1. **Trace a fresh mesh** — an indexed mesh with $50$ stored vertices and $40$ triangles, every triangle covering $100$ fragments, all passing clipping. **Done when** vertex-shader invocations are $50$, fragments are $4000$, and fragment-shader invocations are $4000$.
2. **Copies for a deeper lag** — the GPU lags $3$ frames behind. **Done when** your copy count is $4$ ($N = L + 1$), with frame $f$ reusing the copy of frame $f - 4$, already finished while the GPU reads $f - 3$.

## Check your understanding
<!-- bite: 3196ecd1-0868-4bc0-81b8-fe53a881f529 -->

Try each one before you open the answer.

1. <!-- q: gap id="5e28f899" answers="vertex;fragment|pixel" -->
   Fill in the gaps. The ___ shader runs once per vertex and transforms it to clip space. The ___ shader runs once per covered fragment and computes its colour.

   <details><summary>Answer</summary>

   Vertex, then fragment (pixel). The fragment shader is usually where the time goes.

   </details>

2. <!-- q: mcq id="7f16f870" -->
   You halve the resolution and the frame rate doesn't change. What does that tell you?

   - [x] You are CPU-bound, so optimising shaders is wasted effort
   - [ ] You are GPU-bound
   - [ ] The shaders have divergent branches

   <details><summary>Answer</summary>

   You're CPU-bound. A ten-second test that saves days. Look at draw call count, then batch and instance.

   </details>

3. <!-- q: mcq id="324e7030" -->
   You are learning graphics concepts for the first time. Which API is the better place to start?

   - [ ] Vulkan
   - [x] WebGPU or OpenGL
   - [ ] Direct3D 12

   <details><summary>Answer</summary>

   WebGPU or OpenGL. Vulkan's explicitness gives predictable performance for a shipping engine, but it is pure overhead while learning the concepts.

   </details>

4. <!-- q: mcq id="03e20921" -->
   Which shader habits cost performance? Choose all that apply.

   - [x] Divergent branches within a warp
   - [x] Using `discard`
   - [x] Doing per-object work in the fragment shader
   - [ ] Using built-ins like `dot` and `mix`

   <details><summary>Answer</summary>

   The first three. Built-ins map to single instructions. Moving a calculation from the fragment shader to the vertex shader can cut how often it runs by 100×.

   </details>

5. <!-- q: open id="4acd5408" -->
   The CPU and GPU run asynchronously. Why do you need double or triple buffering of per-frame resources?

   <details><summary>Answer</summary>

   The GPU is typically 1–3 frames behind the CPU. If the CPU writes a buffer the GPU is still reading for an earlier frame, the frame gets corrupted. With N copies cycled, and fences to know when a copy is free, the CPU always writes one the GPU has finished with.

   </details>

## Check your understanding: worked problems
<!-- bite: e73d266e-f070-41ac-9299-9bf1674e245c -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="bedd71a3" answer="4" -->
   Resolution drops from $1920 \times 1080$ to $960 \times 540$. By what factor does the pixel count fall?

   <details><summary>Answer</summary>

   $2073600 / 518400 = 4$. Halving both dimensions quarters the area — $(1/2) \times (1/2) = 1/4$ of the fragments.

   </details>

2. <!-- q: exact id="bd56ea89" answer="6666.7" sigfigs="2" -->
   One triangle covers $20000$ fragments. A calculation moved from the fragment shader to the vertex shader runs $3$ times instead of $20000$. What is the invocation ratio, fragment over vertex?

   <details><summary>Answer</summary>

   $20000 / 3 \approx 6666.7$ — over six thousand times fewer invocations, bought with interpolation.

   </details>

3. <!-- q: exact id="4c7cd171" answer="12" -->
   A warp branch has path A at $8$ instructions and path B at $4$. One lane takes B, the rest take A. How many instructions does the warp execute for the branch?

   <details><summary>Answer</summary>

   Both paths run serially: $8 + 4 = 12$ instructions per warp, however many lanes take B.

   </details>

4. <!-- q: exact id="c2fbba65" answer="3" -->
   The GPU lags $2$ frames behind the CPU. How many copies of the per-frame buffer are needed for safe cycling?

   <details><summary>Answer</summary>

   $N = L + 1 = 3$. Frame $f$ reuses frame $f - 3$'s copy, already finished while the GPU reads $f - 2$.

   </details>

5. <!-- q: exact id="f8458c3c" answer="1000" -->
   A mesh has $36$ stored vertices and $20$ triangles, each covering $50$ fragments, all passing clipping. How many fragment-shader invocations?

   <details><summary>Answer</summary>

   Fragments $= 20 \times 50 = 1000$, and the fragment shader runs once per fragment: **1000** invocations. (The vertex shader would run $36$ times.)

   </details>

---

## Before moving on
<!-- bite: cc6e5482-6a31-4894-bd1e-f99245dabee6 -->

That is the first way of drawing from [[computer-graphics/25-how-rendering-works|note 25]]: loop over the triangles. **Next:** [[computer-graphics/33-ray-tracing-and-path-tracing|Ray Tracing and Path Tracing]], the second way: loop over the pixels and follow light back into the scene.

## Related
<!-- bite: fc3a291f-0535-424b-9dd0-fc598bcc8717 -->
- [[gpu-and-parallel-computing/02-gpu-architecture|GPU Architecture]] — the hardware underneath
- [[computer-graphics/29-rasterisation|Rasterisation]] — the fixed-function stage
- [[gpu-and-parallel-computing/03-the-programming-model|The Compute Programming Model]] — the sibling model
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: e64ed263-fad7-4807-9832-729accb33302 -->

**Level:** Intermediate → Advanced. **Covers:** Shader stages, the modern APIs, and how the graphics pipeline relates to the compute model, in five worked examples (one cube traced stage by stage, $24$ vertex into $252$ fragment invocations; a divergent warp costing $10 + 6 = 16$ instructions; per-object/per-vertex/per-fragment counts $1/3/50000$ on one triangle; buffer copies for a 2-frame GPU lag, frame by frame; the resolution-halving test quartering pixels with the frame rate flat), each pictured in `scripts/diagrams/cg_part2.py` (`gpu_stage_trace`, `gpu_warp_divergence`, `gpu_stage_work`, `gpu_buffering_trace`, `gpu_resolution_test`). Brought to standard: Before you start, an everyday picture, numbered terms, pitfalls and limits, and the quiz taken from 5 to 10 questions with a worked-problems set.

**[[gpu-and-parallel-computing/02-gpu-architecture|GPU Architecture]] covers the hardware** — SMs, warps, memory. **This note is the graphics-specific programming model built on it.**
