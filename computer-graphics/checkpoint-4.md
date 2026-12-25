---
id: 38ed836a-cdee-48ac-8099-bd1fe7901ea1
kind: checkpoint
minutes: 60
---

# SSG 511 Checkpoint 4: Modern Computer Graphics

A 1-hour test on [[computer-graphics/25-how-rendering-works|lesson 25]] to [[computer-graphics/34-animation-and-simulation|lesson 34]], the whole of Part 2, leaning on the newest lessons. Take it when you've finished [[computer-graphics/34-animation-and-simulation|lesson 34]], before the exam support notes or the mock exams.

**Instructions:** answer **all 20 questions**. The paper is out of 51 marks. Time allowed: **1 hour**; you can pause it. Have paper, a pen and a calculator ready. The short questions are marked for you; for the longer ones, write your answer on paper, then mark yourself against the worked answer after you submit. All the questions use fresh examples, so you apply what you learned rather than remember the lessons' own examples.

## Question 1
<!-- q: exact id="2a91f332" marks="3" answer="1.3" -->

The rendering equation at one point: $L_e = 0.3$, $f_r = 0.4$. Two incoming directions: $L_i = 2$ at $\cos\theta = 1$, and $L_i = 1$ at $\cos\theta = 0.5$. Work out $L_o$. (3 marks)

<details><summary>Solution</summary>

$L_o = L_e + \sum f_r L_i \cos\theta = 0.3 + 0.4 \times 2 \times 1 + 0.4 \times 1 \times 0.5 = 0.3 + 0.8 + 0.2 = \mathbf{1.3}$.

**Revise:** [[computer-graphics/25-how-rendering-works|How Rendering Works]].

</details>

## Question 2
<!-- q: exact id="4a819790" marks="2" answer="0.3" -->

One pixel $[0,1] \times [0,1]$ is split by an edge from $(0,0)$ to $(1, 0.6)$, white below the edge, black above. What is the pixel's true average colour? (2 marks)

<details><summary>Solution</summary>

The white region is a triangle of base $1$ and height $0.6$: area $= \frac{1}{2} \times 1 \times 0.6 = \mathbf{0.3}$. For a black-and-white pixel the true average is the white fraction.

**Revise:** [[computer-graphics/25-how-rendering-works|How Rendering Works]] (rendering as sampling).

</details>

## Question 3
<!-- q: exact id="11fe16a3" marks="3" answer="300" -->

A flat grid mesh has $4 \times 4$ vertices ($3 \times 3$ squares, each split into 2 triangles), stored indexed with positions only ($12$ bytes per vertex) and $16$-bit indices ($2$ bytes each). How many bytes in total? (3 marks)

<details><summary>Solution</summary>

Vertices: $16 \times 12 = 192$ bytes. Triangles: $3 \times 3 \times 2 = 18$, indices $= 54$, at $2$ bytes $= 108$ bytes. Total $192 + 108 = \mathbf{300}$ bytes.

**Revise:** [[computer-graphics/26-geometry-and-meshes|Geometry and Meshes]].

</details>

## Question 4
<!-- q: exact id="f43a0b70" marks="2" answer="1.5" -->

At one point, shape $A$ has signed distance field $-0.5$ and shape $B$ has field $1.5$. What is the *intersection's* field there? (2 marks)

<details><summary>Solution</summary>

Intersection is the maximum: $\max(-0.5, 1.5) = \mathbf{1.5}$. Positive, so the point is outside the intersection — it is outside $B$, and intersection needs both.

**Revise:** [[computer-graphics/26-geometry-and-meshes|Geometry and Meshes]] (implicit surfaces).

</details>

## Question 5
<!-- q: exact id="9ced2beb" marks="3" answer="0.484375" sigfigs="3" -->

Value noise with smoothstep easing. Lattice values: $(0,0) = 0.1$, $(1,0) = 0.9$, $(0,1) = 0.5$, $(1,1) = 0.3$. Evaluate at $(0.5, 0.25)$. (3 marks)

<details><summary>Solution</summary>

Eased offsets: $s_x = s(0.5) = 0.5$; $s_y = s(0.25) = 0.15625$.

Bottom row: $0.1 + 0.5 \times (0.9 - 0.1) = 0.5$. Top row: $0.5 + 0.5 \times (0.3 - 0.5) = 0.4$.

Result: $0.5 + 0.15625 \times (0.4 - 0.5) = 0.5 - 0.015625 = \mathbf{0.484375}$.

**Revise:** [[computer-graphics/27-procedural-modelling|Procedural Modelling]].

</details>

## Question 6
<!-- q: exact id="567466bd" marks="2" answer="17" -->

An L-system has axiom $X$ and rules $X \to XXY$, $Y \to X$. How long (in symbols) is generation 3? (2 marks)

<details><summary>Solution</summary>

Generation 1: $XXY$ (3). Generation 2: $XXY\,XXY\,X$ (7). Generation 3 replaces its $5$ $X$'s (3 symbols each) and $2$ $Y$'s (1 each): $5 \times 3 + 2 = \mathbf{17}$ symbols.

**Revise:** [[computer-graphics/27-procedural-modelling|Procedural Modelling]] (L-systems).

</details>

## Question 7
<!-- q: exact id="e4e81efd" marks="3" answer="375" -->

A clip-space point is $(-1, 2, 0.5, 4)$ and the window is $1000$ pixels wide. After the perspective divide and the viewport transform, what is its pixel $x$? (3 marks)

<details><summary>Solution</summary>

Divide by $w = 4$: NDC $x = -1/4 = -0.25$. Viewport: $x_{\text{px}} = \frac{-0.25 + 1}{2} \times 1000 = 0.375 \times 1000 = \mathbf{375}$.

**Revise:** [[computer-graphics/28-the-transform-pipeline|The Transform Pipeline]].

</details>

## Question 8
<!-- q: exact id="15755084" marks="2" answer="0.970143" sigfigs="2" -->

A normal $(1, 1)$ is transformed by the inverse transpose of $\text{diag}(4, 1)$ to $(0.25, 1)$, then renormalised. What is the $y$ component of the unit normal? (2 marks)

<details><summary>Solution</summary>

Length $= \sqrt{0.25^2 + 1^2} = \sqrt{1.0625} \approx 1.0308$. Unit $y = 1 / 1.0308 \approx \mathbf{0.970}$ (the $x$ component is $\approx 0.243$).

**Revise:** [[computer-graphics/28-the-transform-pipeline|The Transform Pipeline]] (normals).

</details>

## Question 9
<!-- q: sketch id="1ecfeff0" marks="4" -->

Rasterise the triangle $A(0,0)$, $B(8,0)$, $C(0,4)$: mark every covered pixel centre $(i + 0.5,\ j + 0.5)$ on the $8 \times 4$ grid beneath it. Use the edge-function test. Sketch the triangle, the grid, and the covered centres. (4 marks)

<details><summary>Solution</summary>

The hypotenuse $BC$ is the line $x + 2y = 8$. A centre is inside when $(i + 0.5) + 2(j + 0.5) \le 8$, i.e. $i + 2j \le 6$ (the other two edges pass everywhere in the grid's first rows).

- $j = 0$: $i = 0$ to $6$ — **7 centres**
- $j = 1$: $i = 0$ to $4$ — **5 centres**
- $j = 2$: $i = 0$ to $2$ — **3 centres**
- $j = 3$: $i = 0$ — **1 centre**

Total **16 centres**, equal to the triangle's area $\frac{1}{2} \times 8 \times 4 = 16$.

![Covered pixel centres for the triangle (0, 0), (8, 0), (0, 4). The hypotenuse runs from (8, 0) to (0, 4): line x + 2y = 8. Centres (i+0.5, j+0.5) pass when i + 2j <= 6: rows of 7, 5, 3 and 1 centres, 16 in all, equal to the triangle area of 16](images/part2-checkpoint-edgefill.svg)

**What to check in your drawing:**

- The hypotenuse drawn from $(8, 0)$ to $(0, 4)$, cutting the grid diagonally.
- Rows of centres $7, 5, 3, 1$ from the bottom up — every marked centre at half-integer coordinates, inside or on the hypotenuse side.
- No centres marked above the hypotenuse or at $(7.5, 0.5)$ and beyond.

**Revise:** [[computer-graphics/29-rasterisation|Rasterisation]].

</details>

## Question 10
<!-- q: exact id="23ce5943" marks="2" answer="0.4" -->

A z-buffer is cleared to $1.0$ (smaller depth is nearer). Three fragments arrive at one pixel in this order: depths $0.7$, $0.4$, $0.55$. What depth ends stored? (2 marks)

<details><summary>Solution</summary>

$0.7 < 1.0$: stored. $0.4 < 0.7$: nearer, replaces. $0.55 < 0.4$ is false: discarded. Stored depth: **0.4**.

**Revise:** [[computer-graphics/29-rasterisation|Rasterisation]] (the z-buffer).

</details>

## Question 11
<!-- q: exact id="74fd5c5f" marks="2" answer="0.24" -->

Lambertian shading: $\mathbf{n} = (0,0,1)$, $\mathbf{l} = (0, 0.6, 0.8)$, white light $L_i = \pi$, albedo $(0.9, 0.3, 0.6)$. What is the green channel of $L_o$? (2 marks)

<details><summary>Solution</summary>

Dot $= 0.8$. Green $= \frac{0.3}{\pi} \times \pi \times 0.8 = 0.3 \times 0.8 = \mathbf{0.24}$. (Full colour: $(0.72, 0.24, 0.48)$.)

**Revise:** [[computer-graphics/30-shading-and-lighting|Shading and Lighting]].

</details>

## Question 12
<!-- q: exact id="b6f7d656" marks="2" answer="0.45" -->

Blinn–Phong specular: $\mathbf{n} = (0,0,1)$, $\mathbf{l} = (0,0,1)$, $\mathbf{v} = (0.6, 0, 0.8)$, $k_s = 0.5$, shininess $\alpha = 2$. Compute the specular term. (2 marks)

<details><summary>Solution</summary>

$\mathbf{h} = \frac{\mathbf{l} + \mathbf{v}}{\|\mathbf{l} + \mathbf{v}\|} = \frac{(0.6, 0, 1.8)}{\sqrt{3.6}}$, so $\mathbf{n} \cdot \mathbf{h} = 1.8 / \sqrt{3.6} \approx 0.949$, and $(\mathbf{n} \cdot \mathbf{h})^2 = 0.9$ exactly. Specular $= 0.5 \times 0.9 = \mathbf{0.45}$.

**Revise:** [[computer-graphics/30-shading-and-lighting|Shading and Lighting]] (Blinn–Phong).

</details>

## Question 13
<!-- q: exact id="3477ef16" marks="3" answer="117.5" sigfigs="3" -->

Bilinear filtering: texel centres $(0,0) = 40$, $(1,0) = 120$, $(0,1) = 80$, $(1,1) = 200$. Sample at $(0.75, 0.25)$. What is the value? (3 marks)

<details><summary>Solution</summary>

Bottom row: $40 + 0.75 \times (120 - 40) = 40 + 60 = 100$. Top row: $80 + 0.75 \times (200 - 80) = 80 + 90 = 170$.

Result: $100 + 0.25 \times (170 - 100) = 100 + 17.5 = \mathbf{117.5}$.

**Revise:** [[computer-graphics/31-textures-and-sampling|Textures and Sampling]].

</details>

## Question 14
<!-- q: exact id="f480f2b6" marks="2" answer="0.6" -->

Under mirror wrapping, what coordinate does $u = -0.6$ sample? (2 marks)

<details><summary>Solution</summary>

Reduce modulo $2$: $-0.6 \bmod 2 = 1.4$, which is past the fold at $1$, so mirror folds it back: $2 - 1.4 = \mathbf{0.6}$.

**Revise:** [[computer-graphics/31-textures-and-sampling|Textures and Sampling]] (wrap modes).

</details>

## Question 15
<!-- q: exact id="400e425f" marks="3" answer="2400" -->

An indexed mesh has $60$ stored vertices and $30$ triangles. Every triangle covers $80$ fragments, and all pass clipping. How many times does the fragment shader run? (3 marks)

<details><summary>Solution</summary>

Fragments $= 30 \times 80 = \mathbf{2400}$, and the fragment shader runs once per fragment. (The vertex shader would run $60$ times — once per stored vertex.)

**Revise:** [[computer-graphics/32-the-gpu-graphics-pipeline|The GPU Graphics Pipeline]].

</details>

## Question 16
<!-- q: mcq id="0675bdc2" marks="2" -->

A scene renders at $60$ fps. You halve the resolution (a quarter of the pixels) and the frame rate stays at $60$ fps. What do you conclude? (2 marks)

- [ ] You are fragment-bound; optimise the fragment shader
- [x] You are CPU-bound; look at draw calls and submission, not shaders
- [ ] The resolution test is inconclusive when fps is above $50$
- [ ] The GPU clocks are throttled

<details><summary>Solution</summary>

Fragment work quartered and nothing sped up, so fragments were never the bottleneck: the CPU-bound side (draw-call submission, state changes) is limiting the frame rate. Optimising shaders would be wasted effort until submission is fixed.

**Revise:** [[computer-graphics/32-the-gpu-graphics-pipeline|The GPU Graphics Pipeline]] (debugging and profiling).

</details>

## Question 17
<!-- q: sketch id="e969673e" marks="4" -->

A ray has origin $\mathbf{o} = (0,0)$ and unit direction $\mathbf{d} = (1,0)$. It meets a circle (a slice through a sphere) of radius $2$ centred at $(6,0)$. Solve for the intersections, identify the hit, and sketch the ray, circle, hit point and the surface normal at the hit. (4 marks)

<details><summary>Solution</summary>

$\mathbf{L} = (6,0)$, $\mathbf{d} \cdot \mathbf{L} = 6$, $\Delta = 36 - (36 - 4) = 4$. Roots: $t = 6 \pm 2 = \mathbf{4}$ and $\mathbf{8}$.

The hit is the smallest positive root, $t = 4$, at $\mathbf{(4, 0)}$ — the leftmost point of the circle. Its outward normal is $\frac{(4,0) - (6,0)}{2} = \mathbf{(-1, 0)}$, pointing back along the incoming ray. The $t = 8$ root is the exit point on the far side, not shaded.

![Ray sphere sketch answer. Ray from origin along +x meets circle centre (6, 0) radius 2. Roots t = 4 and t = 8. Hit at (4, 0), the leftmost point, with outward normal (-1, 0) pointing back along the ray. The exit root is not shaded](images/part2-checkpoint-ray.svg)

**What to check in your drawing:**

- The ray drawn from the origin to the circle's near side, stopping at the hit (not passing through).
- The hit marked at $(4, 0)$ with the normal arrow pointing in $-x$, back toward the origin.
- The far root ($t = 8$, exit point) marked or noted as not the hit — smallest positive root wins.

**Revise:** [[computer-graphics/33-ray-tracing-and-path-tracing|Ray Tracing and Path Tracing]].

</details>

## Question 18
<!-- q: exact id="2b30227e" marks="2" answer="60" -->

SAH: a BVH node has surface area $80$. A candidate split gives left area $20$ with $30$ objects, right area $60$ with $70$ objects. What is the split's cost? (2 marks)

<details><summary>Solution</summary>

$\text{cost} = \frac{20}{80} \times 30 + \frac{60}{80} \times 70 = 7.5 + 52.5 = \mathbf{60}$.

**Revise:** [[computer-graphics/33-ray-tracing-and-path-tracing|Ray Tracing and Path Tracing]] (acceleration structures).

</details>

## Question 19
<!-- q: exact id="efb3576d" marks="3" answer="3" -->

Fixed physics step $h = 0.02$ s, accumulator starting empty. Frame times arrive: $0.05$ s, then $0.015$ s. How many physics steps run in total across the two frames? (3 marks)

<details><summary>Solution</summary>

Frame 1: accumulator $0.05$ → $2$ steps of $0.02$, leftover $0.01$. Frame 2: $0.01 + 0.015 = 0.025$ → $1$ step, leftover $0.005$.

Total: $2 + 1 = \mathbf{3}$ steps, with $0.005$ s still banked for render interpolation.

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]] (fixed timestep).

</details>

## Question 20
<!-- q: exact id="d62c0c9e" marks="2" answer="-0.981" sigfigs="2" -->

Semi-implicit Euler: a body at rest under gravity $9.81$ takes a first step of $h = 0.1$ s (velocity updated first). What is its velocity after the step? (2 marks)

<details><summary>Solution</summary>

$v = 0 - 9.81 \times 0.1 = \mathbf{-0.981}$ m/s (downward). Position would then move with this new velocity in the same step — the one-line difference from explicit Euler.

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]] (integrators).

</details>

## About this checkpoint

New questions on [[computer-graphics/25-how-rendering-works|lesson 25]] to [[computer-graphics/34-animation-and-simulation|lesson 34]], two per lesson, leaning on the newest material, with fresh numbers rather than the lessons' own. Every number is asserted by `checkpoint_asserts()` in `scripts/diagrams/cg_part2.py`, and the two sketch answer pictures are drawn by `checkpoint_edgefill_29()` and `checkpoint_ray_33()` in the same script.
