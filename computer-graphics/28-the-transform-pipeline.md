---
id: 3ac56f69-3947-4168-8544-ec62cc238f4f
---

# The Transform Pipeline

How does every corner travel from model coordinates to a pixel? The transform pipeline is that chain of steps.

## Before you start
<!-- bite: 15c6ba89-8fef-45af-b0b4-c9d09eb19fd3 -->

You can multiply points by 4×4 matrices — translate, rotate, scale — from [[computer-graphics/17-2d-and-3d-transformations-2|lesson 17]], and you know that a point carries a fourth number $w$ that a direction does not ([[computer-graphics/11-vectors-in-graphics-1|lesson 11]]). That $w$ is about to do the heavy lifting. Clipping against a window ([[computer-graphics/15-clipping-1|lesson 15]]) returns here in 3D, where it has to happen before a division instead of after.

**After this lesson you will be able to:**
1. Carry one point through model, view, projection, the perspective divide and the viewport, with numbers at every stage.
2. State what each stage's space is called, and which test decides visibility in clip space.
3. Explain why composition order matters, and compute both orders on a point.
4. Transform a normal correctly under non-uniform scale, and say why the near plane dominates depth precision.

## What the transform pipeline is
<!-- bite: 487198e1-a17c-4e35-8c3c-612bfc53991c -->

The transform pipeline is the chain of steps every point of a 3D object goes through to end up at the right spot on a flat screen. It takes the object from its own space, to its place in the scene, to what the camera sees, to the screen, which is what happens to every character and building in a 3D game.

Next: the whole chain at a glance.

## Think of it like this
<!-- bite: bbe8c4a9-2c38-424e-a96b-a8036873bad8 -->

Think of a stage play. A prop is built at the size the workshop made it (model space). Stagehands place it where the scene needs it (world space). Then the audience's viewpoint takes over: everything is described from the best seat in the house, and finally projected onto the flat backdrop the audience actually sees. The transform pipeline is those four relabellings in order — the point never changes, only the coordinates describing it, until the projection, which genuinely squashes depth away.

**Where the analogy stops working.** A backdrop would squash everything equally, but perspective does not: it divides by depth, so the same chair far away is drawn smaller. That division is done by no matrix — it is a separate hardware step the matrices merely set up, as the worked example shows.

## Terms used in the transform pipeline
<!-- bite: 4d180d97-acc5-4c97-b0cb-72c39a064036 -->

1. **Model space**: This is the object's own coordinates, as stored in its mesh, centred wherever the modeller left the origin.
2. **World space**: This is the scene's shared coordinates, after the model matrix has placed the object among the others.
3. **View space (camera space)**: This is the world re-described from the camera, which sits at the origin looking down $-z$. Moving the world instead of the camera is the view matrix's whole job.
4. **Clip space**: This is the space just after projection, before the divide by $w$. A vertex is visible here exactly when $-w \le x, y, z \le w$, and clipping happens in this space.

## Terms used in the transform pipeline: screen spaces
<!-- bite: c529c623-d43d-48eb-a15f-d832e0a83933 -->

5. **Normalised device coordinates (NDC)**: This is clip space divided by $w$, so visible points land in a $1 \times 1 \times 1$ box — $[-1, 1]$ in each axis for OpenGL.
6. **Viewport transform**: This is the final mapping from NDC to actual pixels, stretching the box over the width and height of the window.
7. **Normal matrix**: This is the inverse transpose $(M^{-1})^T$ of a model's matrix, used to transform normals. It differs from $M$ itself only when the scale is non-uniform.
8. **Scene graph**: This is a tree of nested transforms — a wheel's transform relative to its car, the car's relative to the world — composed down the tree to give every part its world matrix.

## The chain
<!-- bite: d9124fd6-167c-4036-ad5a-8eb4f4120426 -->

$$\mathbf{v}_{\text{clip}} = P \cdot V \cdot M \cdot \mathbf{v}_{\text{model}}$$

![The transform chain: model space to world space by the model matrix M, to view space by the view matrix V, to clip space by the projection matrix P, to NDC by dividing by w, and to screen pixels by the viewport transform.](images/transform-chain.svg)

**Every vertex in every frame goes through this.** It's the single most-executed calculation in graphics, which is why the vertex shader stage exists in hardware.

## The chain: the three matrices
<!-- bite: 0571107a-64ac-45b5-9ff1-c2bde698863d -->

**Model matrix $M$** — places an object in the world. Scale, rotate, translate. **One per object.**

**View matrix $V$** — moves the world so the camera sits at the origin looking down $-z$. **It's the inverse of the camera's world transform** — you don't move the camera, you move everything else.

**Projection matrix $P$** — the interesting one.

## Worked example 1: one point, end to end
<!-- bite: 932c5772-d8f7-453e-b9f5-4460dd3b4243 -->

**Formula.** $\mathbf{v}_{\text{clip}} = P \cdot V \cdot M \cdot \mathbf{v}_{\text{model}}$, then divide $x, y, z$ by $w$ for NDC, then the viewport map $x_{\text{px}} = \frac{\text{ndc}_x + 1}{2} \times \text{width}$ (and likewise for $y$, measured from the bottom).

**Knowns:** model point $(1, 1, 0, 1)$. $M$ translates by $(1, 0, -2)$. $V$ translates by $(0, 0, -2)$. $P$ has field of view $90^\circ$ ($\tan 45^\circ = 1$), aspect ratio $a = 2$, near $n = 1$, far $f = 11$: so its entries are $\frac{1}{a \tan(\theta/2)} = 0.5$, $\frac{1}{\tan(\theta/2)} = 1$, $\frac{-(n+f)}{f-n} = -1.2$, $\frac{-2fn}{f-n} = -2.2$, with $-1$ in the last row. Window $800 \times 600$.

**Unknowns:** world $= ?$; view $= ?$; clip $= ?$; NDC $= ?$; pixel $= ?$

## Worked example 1 continued: multiply through, then divide
<!-- bite: fe82608f-02ee-4f45-afba-cb88dcd3d058 -->

**Put in the values.** Model matrix first: $(1, 1, 0) + (1, 0, -2) = \mathbf{(2, 1, -2)}$ in world space — the $w = 1$ means the translation column applies.

View matrix: $(2, 1, -2) + (0, 0, -2) = \mathbf{(2, 1, -4)}$ in view space. Note $z = -4$: in front of the camera, four units ahead, exactly what $-z$ looking direction means.

Projection, row by row: $x_{\text{clip}} = 0.5 \times 2 = \mathbf{1}$; $y_{\text{clip}} = 1 \times 1 = \mathbf{1}$; $z_{\text{clip}} = -1.2 \times (-4) + (-2.2) = 4.8 - 2.2 = \mathbf{2.6}$; and the last row puts $-z$ into $w$: $w = -(-4) = \mathbf{4}$. Clip space point: $(1, 1, 2.6, 4)$. Clip test: $1 \le 4$, $1 \le 4$, $2.6 \le 4$ — visible.

Divide by $w = 4$: NDC $= (\frac{1}{4}, \frac{1}{4}, \frac{2.6}{4}) = \mathbf{(0.25,\ 0.25,\ 0.65)}$.

Viewport: $x_{\text{px}} = \frac{0.25 + 1}{2} \times 800 = \mathbf{500}$; $y_{\text{px}} = \frac{0.25 + 1}{2} \times 600 = \mathbf{375}$ from the bottom. One model point, five spaces, and the division by $4$ — the depth — is what shrank $x$ from $2$ in view space to $0.25$ in NDC.

## Seeing worked example 1
<!-- bite: e868e979-90db-4d84-a8c0-ab7bd573e934 -->

![One point through the whole transform pipeline. Model point (1, 1, 0) by M translated (1, 0, -2) gives world (2, 1, -2). By V translated (0, 0, -2) gives view (2, 1, -4). Projection with 90 degree field of view, aspect 2, near 1, far 11 gives clip (1, 1, 2.6, 4). Dividing by w = 4 gives NDC (0.25, 0.25, 0.65). The 800 by 600 viewport maps that to pixel (500, 375) from the bottom-left](images/part2-transform-chain-point.svg)

Read the boxes left to right, top row then down: every stage's coordinates are the previous stage's output, and only the $P$ box changes $w$ away from $1$.

## Worked example 2: the order of $T$ and $R$ changes the answer
<!-- bite: 3b7e6adb-973a-4a6e-b666-c6ecd1d13dcf -->

**Formula.** Column vectors: in $M = T \cdot R$, the rightmost matrix acts first, so $M\mathbf{v} = T(R\mathbf{v})$ — rotate, then translate. Swap the product and both the result and the meaning change.

**Knowns:** a point $(1, 0, 0, 1)$; $R$ rotates $90^\circ$ about $z$ ($x \to y$); $T$ translates by $(2, 0, 0)$.

**Unknowns:** $T \cdot R$ applied to the point $= ?$; $R \cdot T$ applied to the point $= ?$

## Worked example 2 continued: rightmost acts first
<!-- bite: 0b70f3dd-5d8a-4774-a8ec-70ef4000711e -->

**Put in the values.** $T \cdot R$: rotate first, $(1, 0) \to (0, 1)$; then translate: $(0 + 2, 1) = \mathbf{(2, 1)}$. The point orbits the origin, then shifts right.

$R \cdot T$: translate first, $(1, 0) \to (3, 0)$; then rotate: $(3, 0) \to \mathbf{(0, 3)}$. Same matrices, same point — a different answer, $(2, 1)$ against $(0, 3)$, because translating first moves the point *farther from the centre it then rotates about*. Every scene-graph composition in this lesson, and the whole chain $P \cdot V \cdot M$, inherits this: read a product right to left, or the transforms silently describe a different scene.

## Seeing worked example 2
<!-- bite: 293fb62a-3b67-4e1a-a728-c1190405442c -->

![Composition order matters. Starting from (1, 0): rotate 90 degrees first, (1, 0) to (0, 1), then translate by (2, 0) gives (2, 1). Translate first, (1, 0) to (3, 0), then rotate gives (0, 3). Same two matrices, opposite order, different points](images/part2-transform-order.svg)

The blue path rotates about the origin first, close in; the red path translates out to $(3, 0)$ *before* rotating, so its arc lands at $(0, 3)$. Distance from the centre of rotation is what order spends.

## Projection
<!-- bite: c02c1c04-a4f5-4b37-971c-c9d85adfd5ad -->

**Perspective** — distant things are smaller. What a real camera does.

$$P = \begin{bmatrix}
\frac{1}{a\tan(\theta/2)} & 0 & 0 & 0\\
0 & \frac{1}{\tan(\theta/2)} & 0 & 0\\
0 & 0 & \frac{-(n+f)}{f-n} & \frac{-2fn}{f-n}\\
0 & 0 & -1 & 0
\end{bmatrix}$$

with field of view $\theta$, aspect ratio $a$, near plane $n$ and far plane $f$ — the angle $\theta$ is written out here because the far plane already owns the letter $f$.

> **The critical row is the last one: it puts $-z$ into the $w$ component.** After the matrix multiply you divide $x, y, z$ by $w$ — **and dividing by depth is exactly what makes distant things smaller.**
>
> **That's the whole trick, and it's why homogeneous coordinates are used.** A $4\times4$ matrix can't perform division, but it *can* set up a division that happens afterwards. **The perspective divide is a separate hardware step precisely because no matrix can do it.**

## Projection: orthographic, and choosing the planes
<!-- bite: 55dde0d4-1cd0-4c87-9e9e-687d36d8b059 -->

**Orthographic** — no perspective, parallel lines stay parallel. **CAD, 2D games, isometric views, and shadow maps for directional lights.**

**Choosing near and far planes matters more than people expect** — see the depth precision section below.

## Clip space and NDC
<!-- bite: 9211bebf-09df-4f15-acbd-ea53ee5b5d8a -->

**After $P$, before the divide, vertices are in *clip space*.** The visible region is:

$$-w \leq x,y,z \leq w$$

**Clipping happens here**, before the divide (the algorithms — Cohen–Sutherland extended to six planes, Cyrus–Beck — are in [[computer-graphics/15-clipping-1|notes 15]]–[[computer-graphics/16-clipping-2|16]]), because the divide breaks for $w \leq 0$ — points behind the camera. **A triangle straddling the near plane must be clipped or the maths produces garbage.**

**After dividing by $w$ you're in normalised device coordinates**, and then a viewport transform maps to pixels.

## Seeing clip space
<!-- bite: ff0a53a1-9d60-46ae-be09-c7782d4edff8 -->

![Clip space for the x coordinate. A vertex is visible when -w ≤ x ≤ w, the green wedge. A (w = 4, x = 2) is inside, and dividing gives x = 0.5 in normalised device coordinates. B (w = 4, x = 5) is outside, and gives 1.25, past the edge at 1. C (w = -2, x = 1) is behind the camera; dividing gives -0.5, which looks inside, so clipping must happen before the divide](images/sweep-clip-space.svg)

The visible region $-w \le x \le w$ is the green wedge. A divides to 0.5, inside; B to 1.25, outside. C has $w < 0$, so it is behind the camera, yet $1 / -2 = -0.5$ looks inside. That is why clipping happens before the divide.

## Worked example 3: a point behind the camera, with numbers
<!-- bite: 056f9d98-5576-47f5-872b-7d810b33c0dd -->

**Formula.** The same $P$ as worked example 1, applied to a view-space point behind the camera. Clip test first: visible only if $-w \le x, y, z \le w$.

**Knowns:** view point $(1, 1, 2)$ — positive $z$, so *behind* a camera looking down $-z$. Same $P$: $0.5$ and $1$ on the diagonal, $-1.2$ and $-2.2$ in the $z$ row, $-1$ putting $-z$ into $w$.

**Unknowns:** clip coordinates $= ?$; does the clip test pass $= ?$; what would dividing give $= ?$

![A point behind the camera. View point (1, 1, 2) has positive z, behind a camera looking down -z. Projection gives clip (0.5, 1, -4.6, -2) with w = -2. The clip test -w <= x <= w reads 2 <= 0.5 <= -2, which is false, so it is clipped. Dividing anyway would give x -0.25 in NDC, looking safely inside](images/part2-transform-behind.svg)

## Worked example 3 continued: the test that divide-first would fail
<!-- bite: a73b9caf-ef30-4e36-bf75-e868b14cea62 -->

**Put in the values.** Clip: $x = 0.5 \times 1 = \mathbf{0.5}$; $y = 1$; $z_{\text{clip}} = -1.2 \times 2 - 2.2 = \mathbf{-4.6}$; $w = -z = \mathbf{-2}$.

Clip test on $x$: $-w \le x \le w$ reads $2 \le 0.5 \le -2$ — **false**. The interval itself has inverted, because $w$ is negative. The point is clipped away, correctly.

Divide anyway and $x/w = 0.5 / -2 = -0.25$: squarely inside NDC $[-1, 1]$, looking for all the world like a visible point. That mirage is why clipping happens here, before the divide, in clip space where the test still means something: the divide flips signs for behind-camera points, and a flipped sign looks exactly like a good point.

## Clip space conventions that cause real bugs
<!-- bite: ac2c7ff6-5c62-464f-90d8-2e6316ce6f4f -->

**The convention differences that cause real bugs:**

| | OpenGL | Direct3D / Vulkan / Metal |
|---|---|---|
| NDC depth range | **$[-1, 1]$** | **$[0, 1]$** |
| $y$ axis | **up** | **down** (D3D, Vulkan framebuffer) |
| Texture origin | bottom-left | top-left |
| Matrix convention | column-major | row-major (D3D) |

> **These are the classic "my image is upside down" and "everything is invisible" bugs**, and every graphics programmer hits them. **A projection matrix from an OpenGL tutorial used in Vulkan gives you a depth range half wrong.** GLM's `GLM_FORCE_DEPTH_ZERO_TO_ONE` exists for exactly this.

## Depth precision
<!-- bite: 771ca9cd-1144-4d43-ae5c-24fe98209ab8 -->

**The most common source of visual artefacts in a first 3D renderer.**

**Z-fighting** — two surfaces at nearly the same depth flicker between frames as the depth test flips.

**The cause: depth precision is not uniform.** After the perspective divide, depth is distributed as $1/z$ — **enormously more precision near the camera than far away.**

$$\text{precision} \propto \frac{n}{z^2}$$

> **The near plane dominates.** With $n = 0.01$ and $f = 1000$, most of your depth buffer resolves the first metre and almost nothing resolves the last hundred.
>
> **The fix is almost always "push the near plane out."** Going from $n=0.01$ to $n=0.1$ buys you 10× the far-field precision, and costs you only the ability to get within 10 cm of geometry. **Increasing the far plane barely matters by comparison** — which is the opposite of what people try first.

## Seeing where the depth precision goes
<!-- bite: e7836d7c-05d1-4d78-b1f5-411670336c65 -->

![Stored depth against distance, with the far plane at 1000. With the near plane at 0.01 (orange), 99 percent of the depth range is used up by the first metre, and the last 100 metres, from 900 to 1000, get about 19 of the 16.7 million levels of a 24-bit depth buffer. Moving the near plane out to 0.1 (blue) leaves 90 percent for the first metre and gives the last 100 metres 186 levels, ten times as many](images/sweep-depth-precision.svg)

Stored depth against distance, with the far plane at 1000. With $n = 0.01$ the first metre already uses 99% of the range, leaving the last 100 m about 19 of the 16.7 million levels of a 24-bit buffer. With $n = 0.1$ the first metre uses 90%, and the last 100 m get 186 levels: ten times as many.

## Worked example 4: precision is $n/z^2$, in ratios
<!-- bite: 21d2817e-ad48-41d4-8c1e-24cdb60e4c20 -->

**Formula.** $\text{precision} \propto \dfrac{n}{z^2}$ at distance $z$. To compare two setups, form the ratio: the proportionality cancels, leaving $\dfrac{n_1}{n_2} \cdot \dfrac{z_2^2}{z_1^2}$.

**Knowns:** compare, at the same distance $z = 100$, near planes $n = 0.01$ against $n = 0.1$; and compare, at the same $n = 0.01$, distances $z = 10$ against $z = 100$.

**Unknowns:** precision ratio, $n = 0.1$ against $0.01$ at $z = 100$ $= ?$; precision ratio, $z = 10$ against $z = 100$ at $n = 0.01$ $= ?$

![Depth precision proportional to near plane over distance squared. At distance 100, moving the near plane from 0.01 to 0.1 gives ten times the precision. At near 0.01, distance 10 has one hundred times the precision of distance 100. Precision falls with the square of distance](images/part2-transform-depth.svg)

## Worked example 4 continued: ten times nearer, a hundred times finer
<!-- bite: 90bd3cec-7859-4e50-839f-d6274bb376b2 -->

**Put in the values.** Absolute values first: at $z = 100$, $n = 0.01$: $0.01 / 100^2 = 10^{-6}$. At $z = 100$, $n = 0.1$: $0.1 / 100^2 = 10^{-5}$. Ratio: $10^{-5} / 10^{-6} = \mathbf{10}$ — ten times the near plane, exactly ten times the precision, everywhere.

Now distance, fixed $n = 0.01$: at $z = 10$, $0.01 / 10^2 = 10^{-4}$; at $z = 100$, $10^{-6}$ as above. Ratio: $10^{-4} / 10^{-6} = \mathbf{100}$ — ten times farther, one hundredth the precision, because $z$ is squared.

So the levers, ranked: distance is squared against you (unfixable, it is where the geometry is), and the near plane is a straight multiplier in your hand. Pushing $n$ from $0.01$ to $0.1$ buys a clean $10\times$ at every distance — which is why "push the near plane out" is step one for z-fighting, and "extend the far plane" barely registers.

## Reversed-Z, the better depth fix
<!-- bite: 56db0c3d-d732-472a-b31a-0092b2d5ec76 -->

**The better fix: reversed-Z.** Map near to 1.0 and far to 0.0, use a floating-point depth buffer, and flip the comparison to `GREATER`.

**Floating point has more precision near zero, and $1/z$ concentrates values near zero for distant geometry — so the two non-uniformities cancel.** Nearly uniform precision across the whole range, for free. **This is standard practice in modern engines** and there's no reason not to do it.

## Normals need a different matrix
<!-- bite: d5e302d7-9875-4b67-925b-1082fc2e177f -->

**A subtle and commonly-wrong detail.**

**Transforming a normal by $M$ is wrong when $M$ has non-uniform scale.** Squash a sphere along $x$ and the surface normals should tilt *outward*, not squash with the geometry.

$$\mathbf{n}' = (M^{-1})^T\,\mathbf{n}$$

**The inverse transpose — the normal matrix.**

**For a rotation-only matrix, $(M^{-1})^T = M$** (since rotations are orthogonal), so it doesn't matter. **The moment you add non-uniform scaling, lighting goes visibly wrong** — and the symptom is subtle enough that people chase it in the shading code.

**And renormalise after transforming**, since scaling changes the length.

## Seeing why normals need the inverse transpose
<!-- bite: 97188132-6b79-4bc6-86c3-772416f41811 -->

![Why normals need the inverse transpose. Left: a surface along (1, -1) with normal (1, 1), at right angles. Right: after stretching x by 2 the surface runs along (2, -1). Multiplying the normal by the same matrix gives (2, 1), which is no longer at right angles (their dot product is 3). The inverse transpose gives (0.5, 1), whose dot product with the surface is 0: still a true normal](images/sweep-normal-matrix.svg)

Stretch $x$ by 2 and the surface direction $(1, -1)$ becomes $(2, -1)$. The normal $(1, 1)$ multiplied by $M$ gives $(2, 1)$, no longer at right angles: $(2, -1) \cdot (2, 1) = 3$. Multiplied by $(M^{-1})^T$ it gives $(0.5, 1)$, and $(2, -1) \cdot (0.5, 1) = 0$.

## Worked example 5: transforming a normal under a stretch
<!-- bite: 039f03c5-cd55-4966-a9d5-ffaa7e18ebdc -->

**Formula.** Wrong way: $\mathbf{n}' = M\mathbf{n}$. Right way: $\mathbf{n}' = (M^{-1})^T \mathbf{n}$, then renormalise. Check either way by the dot product with the transformed surface direction: a true normal gives $0$.

**Knowns:** a surface running along $(1, 1)$ with normal $(-1, 1)$ (dot $= -1 + 1 = 0$, perpendicular as it should be). $M$ stretches $x$ by $3$: $M = \text{diag}(3, 1)$ in the plane, so $(M^{-1})^T = \text{diag}(\frac{1}{3}, 1)$.

**Unknowns:** transformed surface direction $= ?$; wrong normal and its dot product $= ?$; right normal, its dot product, and its renormalised form $= ?$

![Normals under non-uniform scale. A surface direction (1, 1) has normal (-1, 1) at right angles. Stretching x by 3 makes the surface direction (3, 1). Using the same scale on the normal gives (-3, 1), dot product -8 with the surface: not perpendicular. The inverse transpose gives (-0.33, 1), dot 0, which renormalised is (-0.32, 0.95)](images/part2-transform-normal.svg)

## Worked example 5 continued: perpendicular is the test
<!-- bite: 3993f0cd-238f-45a3-a978-9164914c8e32 -->

**Put in the values.** Surface direction: $M(1, 1) = \mathbf{(3, 1)}$.

Wrong normal: $M(-1, 1) = (-3, 1)$. Dot with the surface: $(3, 1) \cdot (-3, 1) = -9 + 1 = \mathbf{-8} \neq 0$. Not perpendicular — the "normal" now leans into the surface, and lighting computed from it is wrong in a way that looks like a shading bug, not a transform bug.

Right normal: $(M^{-1})^T(-1, 1) = (\frac{1}{3} \times -1,\ 1 \times 1) = \mathbf{(-\frac{1}{3}, 1)}$. Dot: $(3, 1) \cdot (-\frac{1}{3}, 1) = -1 + 1 = \mathbf{0}$. Perpendicular again.

Renormalise: length $= \sqrt{\frac{1}{9} + 1} = \frac{\sqrt{10}}{3} \approx 1.054$, so the unit normal is $(-\frac{1}{3} / 1.054,\ 1 / 1.054) \approx \mathbf{(-0.32,\ 0.95)}$ — tilted *away* from the stretched axis, the opposite lean to the wrong answer. That tilt is the visible symptom: squash a sphere and its highlights should slide outward, not squash with it.

## Coordinate systems
<!-- bite: 80ce62f2-a7a1-4526-bc65-786a77d0bddf -->

**Handedness is a convention you must pin down and stick to.**

**Right-handed** — OpenGL, and most maths. Camera looks down $-z$.

**Left-handed** — Direct3D traditionally, and Unity's world space.

**Up axis:** $+y$ up in most graphics; $+z$ up in CAD, Blender and [[robotics/05-rigid-body-transforms|robotics]].

> **Importing an asset from a tool with different conventions gives you a model that's rotated, mirrored, or both** — and a mirrored model has inverted winding order, so backface culling hides the front and shows the back. **The symptom ("my model is inside-out") looks like a rendering bug and is a coordinate convention bug.**

**Write the conventions down in your project README.** Same advice as the robotics note, same reason.

## The scene graph
<!-- bite: 6298ffe5-55b9-47cd-baac-ed46abf8d8da -->

**A tree of transforms.** A wheel's transform is relative to the car; the car's is relative to the world.

$$M_{\text{wheel→world}} = M_{\text{car→world}} \cdot M_{\text{wheel→car}}$$

**Compose down the tree.** Move the car and the wheels follow.

**This is exactly [[robotics/05-rigid-body-transforms|the transform tree]]** — and `tf2` in ROS solves the same problem with the same maths. **Graphics calls it a scene graph; robotics calls it a kinematic chain.**

**Practical notes:** cache world transforms and mark dirty on change rather than recomputing every frame; flatten the hierarchy for rendering (GPUs want flat arrays, not tree traversal); and **watch for accumulated floating-point error in deep hierarchies** — renormalise rotation matrices periodically. → [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1|Error accumulation]]

## Seeing a scene graph
<!-- bite: 9273acc0-4a84-4a98-a73d-b08f9c5f4651 -->

![A scene graph. The world holds the car; the car holds two wheels. Each wheel's position is stored relative to the car: the front wheel at (1.5, -1). Its world position is the car's matrix times the wheel's: with the car at (10, 2), the front wheel is at (11.5, 1). Move the car to (14, 2) and, without touching the wheels, the front wheel is at (15.5, 1) and the back wheel at (12.5, 1)](images/sweep-scene-graph.svg)

The wheel stores only "$(1.5, -1)$ from the car"; its world position comes from multiplying down the tree. Move the car from $(10, 2)$ to $(14, 2)$ and the front wheel goes from $(11.5, 1)$ to $(15.5, 1)$ without anyone touching it.

## Culling
<!-- bite: f344778e-7f72-475c-bbb2-ed54f533158c -->

**The cheapest optimisation in graphics: don't draw what isn't visible.**

**Frustum culling** — test each object's bounding volume against the six planes of the view frustum. **Discards most of a large scene immediately.**

**Backface culling** — a triangle facing away from the camera is discarded, tested by the sign of its screen-space winding. **Roughly halves the fragment work on closed meshes**, for one cross product.

**Occlusion culling** — objects hidden behind others. **Harder**, needs a depth pre-pass or hardware occlusion queries, and it's where the "hierarchical Z-buffer" and GPU-driven rendering techniques live.

**Level of detail (LOD)** — swap in simpler meshes with distance. **Nanite (Unreal 5) is a continuous, GPU-driven version** of this idea.

**Do culling before the vertex shader where possible.** The cheapest triangle is the one never submitted.

## Practical notes
<!-- bite: e9c59c2b-7b19-4d43-9dbb-c4bcca841849 -->

**Use a library for matrices.** GLM (C++), `glam`/`nalgebra` (Rust), `numpy` for prototyping. **Hand-rolled matrix code is a classic source of transposition bugs.**

**Know your library's convention.** Row vs column vectors changes multiplication order — $Mv$ or $vM$ — and getting it backwards produces transposed transforms that *almost* work.

**Push the near plane out** before anything else when you see z-fighting.

**Use reversed-Z** in new projects.

**Use the normal matrix** if you have non-uniform scale.

**Debug by visualising.** Render normals as colours, render depth as greyscale, draw the coordinate axes at the origin. **A transform bug is obvious visually and invisible numerically** — the same advice as the robotics note.

## Common pitfalls
<!-- bite: 7cb4aa08-5352-4d41-8ee0-3e116a908e08 -->

1. **Reading a matrix product left to right.** In $P \cdot V \cdot M \cdot \mathbf{v}$ the rightmost matrix acts first (worked example 2). Reading it the other way applies projection before placement and produces a scene that is wrong in a way that almost looks deliberate.
2. **Moving the camera instead of the world.** The view matrix is the inverse of the camera's world transform. Building it directly from a camera position without inverting is the classic first-renderer bug: the scene moves, but mirrored.
3. **Dividing by $w$ before clipping.** Behind-camera points have $w < 0$ and divide into plausible-looking NDC (worked example 3). Clip in clip space, where $-w \le x \le w$ still means something.

## Common pitfalls: precision and normals
<!-- bite: ab32b981-55be-4f0d-9323-f5970f0b3631 -->

4. **Extending the far plane to fix z-fighting.** Precision goes as $n/z^2$: the near plane is the linear lever, the far plane barely registers (worked example 4). Push near out first, or use reversed-Z.
5. **Transforming normals by $M$.** Under non-uniform scale the result is not even perpendicular to the surface (worked example 5: dot $-8$). Use $(M^{-1})^T$, then renormalise.
6. **Mixing up NDC conventions.** OpenGL depth is $[-1, 1]$, Direct3D/Vulkan $[0, 1]$; $y$ points up in one, down in the other. Porting a projection matrix between them gives upside-down or invisible scenes that look like three other bugs at once.

## Limits: where the chain cannot go
<!-- bite: 7cb24aed-9db4-4e8c-9d6b-53eeaf8545b0 -->

- **No matrix performs the divide.** $w$ can be zero (a point on the camera plane) and the perspective divide there is a singularity every implementation works around by clipping first — the chain is a convention with a guarded edge, not pure algebra.
- **Precision is spent where you may not want it.** The $1/z$ depth distribution is fixed by the projection; reversed-Z and floating-point buffers reshuffle it, but no choice puts precision uniformly everywhere.
- **Errors accumulate down the tree.** Deep scene graphs multiply many matrices; floating-point drift in rotations builds up until hierarchies visibly skew, which is why renormalising periodically is standard practice.

## Practice — independent tasks
<!-- bite: 73b51791-9fcc-424d-bcfa-acf3fbfbdbe7 -->

1. **Divide and map** — a clip point $(-2, 3, 1.5, 5)$ in a $1000 \times 500$ window. **Done when** NDC is $(-0.4, 0.6, 0.3)$ and the pixel is $(300, 400)$ measured from the bottom-left, with the clip test passed ($5 \ge |-2|, 3, 1.5$).
2. **A normal under a stronger stretch** — surface direction $(1, 1)$, normal $(-1, 1)$, $M = \text{diag}(4, 1)$. **Done when** the stretched surface is $(4, 1)$, the wrong normal $(-4, 1)$ dots to $-15$ with it, the right normal $(-\frac{1}{4}, 1)$ dots to $0$, and its unit form is about $(-0.24, 0.97)$.

## Check your understanding
<!-- bite: a94c7776-7a17-49e4-99ef-b624a4ac96ae -->

Try each one before you open the answer.

1. <!-- q: gap id="76702e08" answers="model;view;projection" -->
   Fill in the gaps. Every vertex goes through three matrices: the ___ matrix places the object in the world, the ___ matrix moves the world so the camera sits at the origin, and the ___ matrix sets up perspective.

   <details><summary>Answer</summary>

   Model, view, projection. The view matrix is the inverse of the camera's world transform: you move everything else, not the camera.

   </details>

2. <!-- q: mcq id="ad512168" -->
   What makes distant things smaller in a perspective projection?

   - [ ] The model matrix scales them down
   - [x] The last row puts −z into w, and dividing x, y, z by w divides by depth
   - [ ] The viewport transform

   <details><summary>Answer</summary>

   The perspective divide. A matrix can't divide, but it can set up a division that happens afterwards, which is why homogeneous coordinates are used.

   </details>

3. <!-- q: mcq id="871cd843" -->
   Your scene has z-fighting, with near = 0.01 and far = 1000. What is the first fix to try?

   - [x] Push the near plane out (for example to 0.1)
   - [ ] Push the far plane further out
   - [ ] Use more triangles

   <details><summary>Answer</summary>

   Push the near plane out. Depth precision is distributed as 1/z, so the near plane dominates. Going from 0.01 to 0.1 buys 10× the far-field precision. Reversed-Z is the better long-term fix.

   </details>

4. <!-- q: mcq id="64f4f970" -->
   A model has non-uniform scale and its lighting looks wrong. What should you transform the normals with?

   - [ ] The model matrix M
   - [x] The inverse transpose of M (the normal matrix), then renormalise
   - [ ] The projection matrix

   <details><summary>Answer</summary>

   The normal matrix, (M⁻¹)ᵀ. For a rotation-only matrix it equals M, so the bug only shows up with non-uniform scale.

   </details>

5. <!-- q: open id="072f433a" -->
   An imported model looks "inside-out". What is the likely cause?

   <details><summary>Answer</summary>

   It came from a tool with different handedness or up-axis conventions, so it is mirrored. Mirroring inverts the winding order, so back-face culling hides the front faces and shows the back ones.

   </details>

## Check your understanding: worked problems
<!-- bite: b3e4d455-3279-4fbf-aee3-cc6f93263e54 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="2f228dab" answer="600" -->
   An NDC point has $x = 0.5$. The window is $800$ pixels wide. What is its pixel $x$?

   <details><summary>Answer</summary>

   $x_{\text{px}} = \frac{0.5 + 1}{2} \times 800 = 0.75 \times 800 = 600$.

   </details>

2. <!-- q: exact id="9e1f954b" answer="(2,1)" -->
   Point $(1, 0)$ is rotated $90^\circ$ about $z$ and then translated by $(2, 0, 0)$ — that is, $T \cdot R$ applied, rightmost first. What point results? Type it as $(x,y)$.

   <details><summary>Answer</summary>

   Rotate first: $(1, 0) \to (0, 1)$. Translate: $(0 + 2, 1) = (2, 1)$. The reverse order would give $(0, 3)$.

   </details>

3. <!-- q: exact id="08b22d67" answer="0.894427" sigfigs="2" -->
   A normal $(1, 1)$ is transformed by the inverse transpose of $\text{diag}(2, 3)$, giving $(\frac{1}{2}, \frac{1}{3})$, then renormalised. What is the $y$ component of the unit normal?

   <details><summary>Answer</summary>

   Length $= \sqrt{\frac{1}{4} + \frac{1}{9}} = \sqrt{0.3611} \approx 0.6009$. Unit $y = \frac{1}{3} / 0.6009 \approx 0.894$ (the $x$ component is $\approx 0.447$).

   </details>

4. <!-- q: exact id="19f1762a" answer="100" -->
   At a fixed near plane, how many times more depth precision is there at distance $5$ than at distance $50$? Precision goes as $1/z^2$.

   <details><summary>Answer</summary>

   Ratio $= (50/5)^2 = 10^2 = 100$. Ten times nearer, a hundred times finer — the square does it.

   </details>

5. <!-- q: exact id="af66b718" answer="-3" -->
   The projection's last row puts $-z$ into $w$. A view-space point has $z = 3$ (behind the camera). What is its clip-space $w$?

   <details><summary>Answer</summary>

   $w = -z = -3$. Negative $w$ is the signature of a behind-camera point, and it is why clipping must happen before the divide.

   </details>

---

## Before moving on
<!-- bite: 240e8cd7-e20e-47d3-8048-a0548186c247 -->

At the end of the chain, every triangle's corners have screen positions. **Next:** [[computer-graphics/29-rasterisation|Rasterisation]], filling in the pixels between those corners and keeping only the nearest surface at each one.

## Related
<!-- bite: 44849c26-bcfb-4f44-9833-342d747b462c -->
- [[robotics/05-rigid-body-transforms|Rigid Body Transforms]] — the same maths, more depth on rotations
- [[computer-graphics/29-rasterisation|Rasterisation]] — what happens after this
- [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]] and [[computer-graphics/17-2d-and-3d-transformations-2|17]] — the basic matrices, by hand
- [[computer-graphics/15-clipping-1|Clipping 1]] and [[computer-graphics/16-clipping-2|Clipping 2]] — the clipping algorithms
- [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/index|Linear Algebra]] — the prerequisite
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 25bccd34-cd42-4dc0-89bb-7c9de2ab3e46 -->

**Level:** Intermediate. **Covers:** Model to world to camera to screen. The matrix chain every vertex goes through, in five worked examples (one point end to end through $M$, $V$, $P$, the $w$-divide and the viewport; composition order $T \cdot R$ against $R \cdot T$; a behind-camera point and why clipping precedes the divide; depth precision ratios $n/z^2$; a normal under non-uniform scale checked by its dot product), each pictured in `scripts/diagrams/cg_part2.py` (`transform_chain_point`, `transform_order`, `transform_behind_camera`, `transform_depth_precision`, `transform_normal`). Brought to standard: Before you start, an everyday picture, numbered terms, pitfalls and limits, and the quiz taken from 5 to 10 questions with a worked-problems set. The projection matrix's field-of-view letter was renamed to $\theta$, since the far plane already used $f$.

**[[robotics/05-rigid-body-transforms|Rigid Body Transforms]] covers rotations, quaternions and homogeneous matrices** — the same mathematics, in a different field's vocabulary. **This note is the graphics-specific part**: the projection matrices and the clip-space conventions. **For the basic 2D and 3D matrices worked by hand** — shear, reflection, recognising a matrix by its pattern, rotating about a pivot, row- versus column-vector conventions — see [[computer-graphics/14-2d-and-3d-transformations-1|note 14]].
