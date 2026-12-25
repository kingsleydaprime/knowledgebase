---
id: 27db874b-8a0b-4d28-9b3f-7b2a6c162fb7
---

# Geometry and Meshes

**A mesh is a 3D shape made of many small flat pieces, usually triangles, joined along their edges.**

## Before you start
<!-- bite: 3466f2ec-9d5b-49a6-8683-ab71d30f8ae3 -->

You can store a corner as a position vector ([[mathematics/04-linear-algebra/02-vectors/01-vectors-1|maths Vectors 1]]) and you have filled triangles pixel by pixel ([[computer-graphics/10-polygon-filling|lesson 10]]). The smooth-shapes half of this lesson picks up the curves from Part 1 — Chaikin ([[computer-graphics/18-chaikins-algorithm|lesson 18]]) and Bézier curves ([[computer-graphics/19-curves-1|lesson 19]]) — and [[computer-graphics/25-how-rendering-works|lesson 25]]'s question, how the scene becomes a picture, is the reason the storage counts below matter.

**After this lesson you will be able to:**
1. Count the vertices, triangles and indices of a small indexed mesh, and work out its storage in bytes by hand.
2. Explain why a renderer needs more vertices than the shape has corners, and count the copies.
3. Choose between a mesh, a curve surface, an implicit surface and a point cloud for a given job.
4. Evaluate a signed distance field at a point, and combine two fields with min and max.

## What a mesh is
<!-- bite: 3116db61-fdcb-4fbd-8c0a-d3d4c7c0650f -->

[[computer-graphics/25-how-rendering-works|Lesson 25]] asked how a scene becomes pixels. But what is the scene made of? Mostly meshes. Think of a football stitched from panels. Almost every 3D object in games and films is stored as a mesh, and this lesson also looks at other ways of describing shape.

Next: meshes in detail, then other ways of describing shape.

## Think of it like this
<!-- bite: 3fa9f0fc-2787-4c5c-9de2-b1ca5da6d2e8 -->

Build a ball out of flat cardboard panels, each panel a triangle, stitched to its neighbours along every edge. From a distance nobody can tell it is not round; up close you see the facets. That stitched-together set of panels is a mesh: the stitches are shared corners, and each panel is flat even when the ball is not.

**Where the analogy stops working.** Cardboard panels share a corner completely — same place, same everything. In a real mesh a corner carries more than its position (which way it faces, where it sits in a texture), and the copies at one corner can disagree on those extra facts. That disagreement is worked example 3.

## Terms used in meshes
<!-- bite: bee93244-4b6b-43ad-bc03-e0fff6f71a7d -->

1. **Mesh**: This is a 3D shape made of many small flat faces, usually triangles, joined along shared edges, vertices and faces.
2. **Vertex**: This is one stored point of the mesh, carrying a bundle of attributes — at least a position, often a normal and texture coordinates as well.
3. **Attribute**: This is one fact stored per vertex beside the position, such as a normal (which way the surface faces) or UV coordinates (where the vertex sits in a texture).
4. **Index buffer**: This is the list of vertex numbers, three per triangle, saying which stored vertices each triangle uses. Storing shared corners once and naming them this way is an **indexed mesh**.

## Terms used in meshes: topology and fields
<!-- bite: b3a81be3-8fa7-451f-8892-b1ce0b8c89eb -->

5. **Winding**: This is the order a triangle's vertices are listed in. Counter-clockwise is front-facing by the usual convention, so winding decides which side of a face the renderer draws.
6. **Manifold**: This is a mesh that behaves like a real surface everywhere: every edge shared by exactly two faces, and every vertex surrounded by a single fan of faces. Half-edge structures need this.
7. **Signed distance field (SDF)**: This is a function that returns the signed distance from a point to a surface — negative inside, zero on it, positive outside. A shape defined by the zero level set of such a function is an **implicit surface**.

## Meshes
<!-- bite: dc32b244-fe8b-4e64-bdc7-8f5edd452f3a -->

**The dominant representation: vertices, edges, faces.**

**Storage — indexed triangles, essentially always:**

```text
 vertices: [v0, v1, v2, v3, ...]           position, normal, UV, tangent
 indices:  [0,1,2,  0,2,3,  ...]           three per triangle
```

**Indexing avoids duplicating shared vertices** — a cube has 8 vertices, not 36. **And it lets the GPU cache transformed vertices**, so a vertex shared by six triangles is transformed once rather than six times.

## Seeing an indexed mesh
<!-- bite: d8e0c188-a1e3-401a-b1ae-6a54677117b9 -->

A square from two triangles. The four corners are stored once in the vertex buffer, and the index buffer says which three make each triangle, in counter-clockwise order.

![A square made of two triangles sharing four vertices v0 to v3; the vertex buffer lists the four positions and the index buffer lists 0, 1, 2 and 0, 2, 3.](images/indexed-mesh.svg)

## Worked example 1: counting a square
<!-- bite: 79c69eb8-0601-4768-b7d5-5a0571177889 -->

**Formula.** Indexed storage $=$ (vertices $\times$ bytes per vertex) $+$ (indices $\times$ bytes per index), where indices $= 3 \times$ triangles. A position is 3 floats at 4 bytes each $= 12$ bytes.

**Knowns:** the square above, positions only: 4 shared corners $v_0, v_1, v_2, v_3$, 2 triangles $(0,1,2)$ and $(0,2,3)$, 16-bit indices (2 bytes each).

**Unknowns:** vertex count $= ?$; triangle count $= ?$; total storage $= ?$

![A square counted two ways. Indexed: four shared vertices v0 to v3 (48 bytes of positions) plus six indices (12 bytes in 16-bit) = 60 bytes, triangles 0 1 2 and 0 2 3. Non-indexed: six vertex copies = 72 bytes and no indices](images/part2-mesh-square-count.svg)

## Worked example 1 continued: 60 bytes against 72
<!-- bite: 53a9f109-2b37-4a07-83bc-0d42348ace25 -->

**Put in the values.** Vertices: **4** (the diagonal corners $v_0$ and $v_2$ are shared by both triangles). Triangles: **2**. Indices: $3 \times 2 = 6$.

Indexed storage: positions $4 \times 12 = 48$ bytes, plus indices $6 \times 2 = 12$ bytes: $\mathbf{60\ bytes}$ total.

Non-indexed, every triangle stores its own three corners: $2 \times 3 = 6$ vertex copies, $6 \times 12 = \mathbf{72\ bytes}$, no indices. Indexing already saves a fifth on a two-triangle square — on a real mesh, where a vertex may be shared by six triangles, it saves far more, and the shared vertex is transformed once, not six times.

## Worked example 2: the cube, three ways
<!-- bite: 5041071c-792f-442c-a6d5-c67c13089c53 -->

**Formula.** The same storage formula, with the triangle count now the thing to get right: a cube has 6 square faces, and each square splits into 2 triangles.

**Knowns:** a cube, positions only, so its 8 corners can be shared. 16-bit indices in the first case, 32-bit in the second, non-indexed in the third. Each position $= 12$ bytes.

**Unknowns:** triangles $= ?$; storage in each of the three layouts $= ?$

## Worked example 2 continued: 168, 240 or 432 bytes
<!-- bite: b5b5cd44-8510-44a9-8c65-d473f80dab89 -->

**Put in the values.** Triangles: $6 \text{ faces} \times 2 = \mathbf{12}$ triangles, so indices $= 3 \times 12 = 36$.

| Layout | Vertices | Indices | Storage |
|---|---|---|---|
| Indexed, 16-bit | $8 \times 12 = 96$ B | $36 \times 2 = 72$ B | $\mathbf{168\ B}$ |
| Indexed, 32-bit | $96$ B | $36 \times 4 = 144$ B | $\mathbf{240\ B}$ |
| Non-indexed | $36 \times 12 = 432$ B | none | $\mathbf{432\ B}$ |

The same cube costs 168, 240 or 432 bytes depending only on layout. Two lessons in one table: indexing beats duplicating ($432 \to 168$), and index width is a real choice — 16-bit indices hold at most $65{,}535$ vertices, so a mesh with more than that *must* use 32-bit, and pays 4 bytes a number for the privilege.

## Seeing worked example 2
<!-- bite: 7d6c8fde-69e2-4c94-9ef3-711f70c0bb6e -->

![A cube with positions only, counted three ways. Indexed with 16-bit indices: 8 vertices (96 bytes) plus 36 indices (72 bytes) = 168 bytes. Indexed with 32-bit indices: 96 + 144 = 240 bytes. Non-indexed: 36 vertex copies = 432 bytes](images/part2-mesh-cube-bytes.svg)

Positions only is the friendly case — one corner, one stored vertex. Add the attributes a renderer actually needs and the sharing breaks, which is the next example.

## A vertex is a bundle of attributes
<!-- bite: 3f8dce29-a2c0-4f67-a739-fb5da4858ab4 -->

**The subtlety: a vertex is a bundle of attributes, not just a position.** A cube corner has three different normals (one per face) and usually different UVs, **so it must be duplicated** — you can't share it. **This is why a "8-vertex cube" is actually 24 vertices in a renderer**, and it surprises people.

**Winding order** determines facing. Counter-clockwise is front-facing by convention in OpenGL. **A mirrored transform flips winding**, which is why negatively-scaled objects render inside-out. → [[computer-graphics/28-the-transform-pipeline|Coordinate systems]]

## Worked example 3: the 24-vertex cube
<!-- bite: 276603dd-c9ba-4063-b1f2-fb4305295efd -->

**Formula.** Storage $=$ (vertices $\times$ bytes per vertex) $+$ (indices $\times$ bytes per index), where now the vertex count itself has to be worked out: vertices $=$ faces $\times$ corners per face, when no corner can be shared.

**Knowns:** the same cube, but each vertex now bundles position (3 floats, 12 B), normal (3 floats, 12 B) and UVs (2 floats, 8 B): $32$ bytes per vertex. At each corner, three faces meet, each wanting its own normal and UVs. 16-bit indices.

**Unknowns:** vertex count $= ?$; total storage $= ?$

![One corner of a cube belongs to three faces, each needing its own normal and UVs, so the corner is stored three times with the same position and different attributes. Six faces times four corners gives 24 vertices. At 32 bytes per vertex (position 12, normal 12, UV 8) that is 768 bytes, plus 72 bytes of 16-bit indices = 840 bytes](images/part2-mesh-cube-attributes.svg)

## Worked example 3 continued: one position, three copies
<!-- bite: 659f46bd-b70c-4215-8cfc-36b7d0a3de97 -->

**Put in the values.** A corner's position is one fact, but its normal is three different facts — one per face — so the corner is stored **three times**, same position, different attributes. No face can share a corner with another face: $6 \text{ faces} \times 4 \text{ corners} = \mathbf{24\ vertices}$.

Storage: vertices $24 \times 32 = 768$ bytes, plus indices $36 \times 2 = 72$ bytes: $\mathbf{840\ bytes}$ total — five times the positions-only cube of worked example 2, for the same shape. That is the "8-vertex cube that is actually 24 vertices" from the bite above, with the bill itemised: the extra 672 bytes bought the normals and UVs, and cost the sharing.

## Querying topology: half-edge structures
<!-- bite: 91a36d28-35dc-4eb6-ba28-8fa64350da58 -->

**When you need to *query* topology — "which faces share this edge?" — the index buffer is inadequate.**

**Half-edge (doubly connected edge list)** — each edge stored as two directed halves, each knowing its face, its next half-edge, and its twin.

> **Gives you $O(1)$ adjacency queries**, which is what mesh *editing* needs — subdivision, simplification, smoothing, and anything walking the surface. **Blender, CGAL and OpenMesh all use a variant.**
>
> **The constraint: it requires a manifold mesh.** Non-manifold geometry — an edge shared by three faces, or a vertex joining two cones at a point — **breaks the invariants.** Real-world scanned and modelled meshes are frequently non-manifold, which is why repair tools exist.

**Winged-edge** is the older equivalent; **simplicial complexes** and sparse matrices for more general cases.

## Worked example 4: Euler's formula counts a mesh shut
<!-- bite: 19399673-3e48-4433-b7ed-47648a430f73 -->

**Formula.** For a closed mesh that is topologically a sphere, $V - E + F = 2$: vertices minus edges (counting each shared edge once) plus faces. An open mesh — a surface with a hole or an edge — gives $1$ instead of $2$ for a disk-like patch. It is a check you can run on any mesh you are handed.

**Knowns:** two small meshes. (a) A tetrahedron: 4 triangular faces, every pair of vertices joined. (b) The open square from worked example 1: 4 corners, 2 triangles, 1 diagonal.

**Unknowns:** $V - E + F$ for each $= ?$

![Euler's formula V minus E plus F. A closed tetrahedron has 4 vertices, 6 edges and 4 triangular faces: 4 - 6 + 4 = 2. An open square made of two triangles has 4 vertices, 5 edges (four sides and one diagonal) and 2 faces: 4 - 5 + 2 = 1, not 2, because it is not closed](images/part2-mesh-euler.svg)

## Worked example 4 continued: 2 means closed, 1 means open
<!-- bite: c58f15b7-78ac-460a-8637-2a3032e71281 -->

**Put in the values.** (a) Tetrahedron: $V = 4$; edges — 3 around the base and 3 up to the apex — $E = 6$; faces $F = 4$. So $V - E + F = 4 - 6 + 4 = \mathbf{2}$: closed, as a solid's surface must be.

(b) Open square: $V = 4$; edges — 4 sides plus the diagonal — $E = 5$; faces $F = 2$. So $V - E + F = 4 - 5 + 2 = \mathbf{1}$: the missing $1$ is exactly the missing lid. If a mesh that should be a closed solid gives $1$, a face is missing or an edge is not shared — Euler finds the hole by counting, before any renderer trips over it.

## Curves and surfaces
<!-- bite: 78482f24-8b65-4de2-9323-7452b5c3341e -->

**Smooth shapes, defined by control points.**

**Bézier curves:**

$$\mathbf{B}(t) = \sum_{i=0}^{n}\binom{n}{i}(1-t)^{n-i}t^i\,\mathbf{P}_i$$

**Cubic ($n=3$) is the workhorse.** Passes through the first and last control points, tangent to the control polygon at the ends.

**Every vector graphics tool and font format is cubic Béziers** — SVG, PostScript, TrueType (quadratic), OpenType.

## Seeing a cubic Bézier
<!-- bite: 21fc7445-a323-4c66-a0dc-d5e1e5d40b25 -->

![Cubic Bezier curve in red with its dashed control polygon P0 to P3, the orange and green de Casteljau midpoint levels, and the point B one half where they meet the curve.](images/bezier-de-casteljau.svg)

A cubic with four control points. It starts at $P_0$ and ends at $P_3$, leaving along $P_0P_1$ and arriving along $P_2P_3$, and repeated interpolation at $t = \tfrac12$ finds the point $(5.125, 7)$.

## De Casteljau, and B-splines
<!-- bite: 2b412bfb-4aea-41b9-bc4f-006de04f8ee5 -->

**De Casteljau's algorithm** evaluates them by repeated linear interpolation. **Numerically stable, geometrically obvious, and it splits the curve for free** — which is how curves get subdivided for rendering.

**Worked by hand** — control points from velocities, de Casteljau tables, splitting, the derivative, flattening to a tolerance, and Chaikin corner cutting — in [[computer-graphics/18-chaikins-algorithm|note 18]] and [[computer-graphics/19-curves-1|notes 19]]–[[computer-graphics/23-curves-5|23]].

**B-splines** — local control. **Moving one control point affects only a local region**, unlike a Bézier where every point influences the whole curve. Essential for editing complex shapes.

## NURBS and subdivision surfaces
<!-- bite: 97e4fb31-a1cf-45b4-a09b-8d087b7901ae -->

**NURBS** — rational B-splines. **Can represent conic sections exactly** — a true circle, not an approximation. **The CAD standard**, because engineering needs exact circles and cylinders.

> **This is the CAD/graphics divide.** **CAD uses NURBS** because manufacturing needs exact analytic surfaces. **Real-time graphics tessellates everything to triangles** because that's what GPUs rasterise. **Importing CAD into a renderer means tessellating**, and the tessellation tolerance is a real quality/performance knob.

→ [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-2|Splines]]

**Subdivision surfaces** — start with a coarse control mesh, repeatedly refine.

**Catmull–Clark** is the standard (and Ed Catmull went on to found Pixar). **Converges to a smooth limit surface, handles arbitrary topology**, and gives artists a low-poly cage to manipulate. **The film industry's standard representation.**

## Implicit surfaces
<!-- bite: 4f671faa-49e1-452d-bc31-cc8a0830b9b1 -->

**Define the surface as a level set: $f(\mathbf{x}) = 0$.**

**Signed distance fields** are the useful case — $f$ returns the distance to the surface, negative inside.

```text
sphere(p, r)  = length(p) - r
box(p, b)     = length(max(abs(p) - b, 0))
union(a, b)   = min(a, b)
intersect(a,b)= max(a, b)
subtract(a,b) = max(a, -b)
```

> **Boolean operations are `min` and `max`.** Constructive solid geometry becomes trivial, where doing the same on meshes requires robust and notoriously fiddly boolean algorithms. **Smooth blending is a softened `min`**, which is why SDF shapes blob together so naturally.

## Worked example 5: reading a signed distance field
<!-- bite: e0d7891c-954e-417d-a31b-146f4fae47c5 -->

**Formula.** For a sphere of radius $r$ at the origin, $\text{sphere}(\mathbf{p}) = |\mathbf{p}| - r$: the length of $\mathbf{p}$ minus the radius. Negative is inside, zero is on the surface, positive is outside — and the value is a true distance, usable as a safe step length. Combinations: union $= \min(a, b)$, intersection $= \max(a, b)$, subtract $= \max(a, -b)$.

**Knowns:** a sphere with $r = 2$. Three points: $(1, 0)$, $(0, 2)$ and $(3, 0)$. Then two shapes $A$ and $B$ whose fields at one point are $a = -1$ and $b = 0.6$.

**Unknowns:** the field at each point $= ?$; union, intersection and $A - B$ at that point $= ?$

## Worked example 5 continued: the sign tells you where you are
<!-- bite: 9f6998c5-b53b-4823-a30b-1fb6af5407eb -->

**Put in the values.** $|\mathbf{p}|$ for each point (all on axes, so the length is the one coordinate):

| Point | $|\mathbf{p}| - 2$ | Where |
|---|---|---|
| $(1, 0)$ | $1 - 2 = \mathbf{-1}$ | inside, 1 unit from the surface |
| $(0, 2)$ | $2 - 2 = \mathbf{0}$ | exactly on the surface |
| $(3, 0)$ | $3 - 2 = \mathbf{+1}$ | outside, 1 unit away |

Now the combinations at the point where $a = -1$, $b = 0.6$ (inside $A$, outside $B$): union $= \min(-1, 0.6) = \mathbf{-1}$ (inside the union, via $A$); intersection $= \max(-1, 0.6) = \mathbf{0.6}$ (outside the intersection — it must be inside *both*); $A - B = \max(a, -b) = \max(-1, -0.6) = \mathbf{-0.6}$ (inside $A$ and outside $B$, so the subtraction keeps it). Three lines of `min`/`max`, no mesh surgery — that is the whole appeal of this representation.

## Seeing worked example 5
<!-- bite: 6f55843e-2c65-4335-ae2b-c02b9dd59df7 -->

![A sphere as a signed distance field, radius 2 at the origin. The point (1, 0) inside has distance -1. The point (0, 2) on the surface has distance 0. The point (3, 0) outside has distance +1. For two shapes with distances -1 and 0.6 at a point: union is min = -1, intersection is max = 0.6, subtract is max(a, -b) = -0.6](images/part2-mesh-sdf-points.svg)

Negative inside, zero on, positive outside — and the magnitude is the distance to the surface, which the next bite spends as a safe step length.

## Rendering implicit surfaces: sphere tracing
<!-- bite: 0732bc98-984e-4d9d-b69c-e1bcd79ab20a -->

**Rendered by sphere tracing** — step along the ray by the distance value, which is guaranteed safe:

```text
t = 0
repeat:
    d = sdf(origin + t*dir)
    if d < epsilon: hit
    t += d
```

**The distance property is what makes it efficient** — you take the largest safe step every time.

## Where SDFs are used
<!-- bite: fcfb505f-d721-4e4b-b5d3-41fc279998ad -->

**Where SDFs are used:** demoscene and Shadertoy (an entire scene in one fragment shader), **font rendering** (Valve's 2007 paper — scale to any size with sharp edges from a low-resolution texture), soft shadows and ambient occlusion (cheap from the distance field), collision queries, and **3D printing / voxel modelling**.

**The costs:** hard to texture (no natural UV), hard to author by hand, and expensive for complex scenes.

**Marching cubes** converts an implicit surface to a mesh by classifying each grid cell against the isosurface. **The standard for medical imaging (CT/MRI to a surface), terrain from voxels, and metaballs.** Dual contouring handles sharp features better.

## Point clouds and volumes
<!-- bite: c31b0f83-9400-4ed8-ab8d-90203b5eaa4d -->

**Point clouds** — just positions, from lidar or photogrammetry. **No connectivity**, so rendering means splatting or surface reconstruction (Poisson, ball-pivoting).

**Directly relevant to [[robotics/15-localisation-and-slam|SLAM]]**, where the map often *is* a point cloud.

**Gaussian splatting** (2023) represents a scene as millions of anisotropic 3D Gaussians, rasterised with alpha blending. **Photorealistic novel views at real-time rates**, trained from photos. **A genuinely significant recent development** — it's faster than NeRF at both training and rendering, and it revived splatting as a technique.

**Voxels** — a 3D grid. **Simple, memory-hungry** ($O(n^3)$). Sparse voxel octrees and bricks make it viable; used for volumetric effects, destructible terrain, and medical data.

**NeRF** — a neural network mapping position and view direction to colour and density, rendered by volumetric ray marching. **Impressive quality, slow to train and render**, and largely superseded by Gaussian splatting for practical use.

## Level of detail and simplification
<!-- bite: fc4c0579-00d1-49c7-ac05-d85e8250c483 -->

**Fewer triangles when it doesn't matter.**

**Discrete LOD** — several pre-built versions, swapped by distance. **Simple, and "popping" is visible** at the switch.

**Continuous LOD / progressive meshes** — collapse edges incrementally.

**Quadric error metrics** (Garland–Heckbert) is the standard simplification algorithm: **for each vertex, accumulate a quadric measuring squared distance to its incident planes, and collapse the edge with the lowest error.** Fast, high quality, and what every mesh-decimation tool implements.

**Nanite** (Unreal 5) — cluster-based, GPU-driven, **effectively continuous LOD with software rasterisation for sub-pixel triangles.** Removes the LOD authoring problem, which was a large chunk of art-pipeline effort.

**Impostors and billboards** — replace distant geometry with a textured quad. **Still the right answer for forests and crowds.**

## Mesh processing
<!-- bite: f1c413e7-ce0d-44b0-9a56-3394e3ef5389 -->

**The operations you'll meet:**

**Normal computation** — average the face normals around each vertex, **weighted by face area or angle.** Unweighted averaging biases toward regions with many small triangles.

**Smoothing** — Laplacian smoothing moves each vertex toward its neighbours' centroid. **Simple, and it shrinks the mesh**; Taubin smoothing alternates positive and negative steps to preserve volume.

**Parameterisation (UV unwrapping)** — minimise distortion, cut into charts, pack. **Genuinely hard**, and Gauss's *Theorema Egregium* says perfect flattening is impossible for curved surfaces. → [[computer-graphics/31-textures-and-sampling|UV mapping]]

## Mesh processing: remeshing and more
<!-- bite: 7ae98c13-d3a0-49c1-9a55-8173084794b0 -->

**Remeshing** — improve triangle quality. **Sliver triangles cause numerical problems** in both rendering and simulation. → [[continuum-mechanics/19-computational-methods-and-fem|FEM mesh quality]]

**Repair** — fill holes, fix non-manifold edges, correct inconsistent winding. **Necessary before almost any serious processing**, and before 3D printing.

**Boolean operations** — union, intersection, difference on meshes. **Notoriously fragile** because of floating-point issues at coincident faces. **Exact predicates or SDF conversion are the robust approaches.**

## Practical notes
<!-- bite: 294fe33f-a94c-4de5-82b7-acea99dd9806 -->

**Use indexed triangles**, and optimise the index order for the vertex cache (Forsyth's algorithm, or `meshoptimizer`). **A cache-optimised index buffer is a free 10–20%** on vertex-bound scenes.

**Choose the representation for the operation.** Meshes for rendering, half-edge for editing, SDFs for booleans and blending, NURBS for CAD, point clouds for capture.

**Check for degenerate triangles** — zero area, duplicate vertices. **They produce NaN normals** that propagate silently. → [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-2|NaN]]

**Validate manifoldness** before running anything topological.

**Use a library.** `meshoptimizer` (optimisation and simplification), CGAL (robust computational geometry), libigl (research-friendly), Open3D (point clouds), Assimp (loading).

**Watch triangle count *and* draw calls.** A million triangles in one draw is usually fine; a thousand draws of a thousand triangles usually isn't. → [[computer-graphics/32-the-gpu-graphics-pipeline|Batching]]

## Common pitfalls
<!-- bite: 0dd12f61-0c26-4b88-80ee-94fcd0427e95 -->

1. **Counting corners instead of stored vertices.** An 8-corner cube needs 24 stored vertices once normals and UVs differ per face (worked example 3). The vertex count is a count of *attribute bundles*, not of positions.
2. **Indexing everything anyway.** Sharing a vertex only works when every attribute agrees. Splitting at UV seams and hard normal edges is not waste — it is forced, and un-sharing wrongly smears textures across seams.
3. **Overflowing 16-bit indices.** 16-bit indices cap at $65{,}535$ vertices. A bigger mesh silently wraps its indices unless it switches to 32-bit (worked example 2) — check the count before choosing the width.

## Common pitfalls: topology and fields
<!-- bite: 6a524652-a1b8-4331-9e2e-01c4139606d5 -->

4. **Running half-edge queries on a non-manifold mesh.** An edge shared by three faces breaks the twin invariant the structure is built on. Validate manifoldness first; repair, or fall back to the index buffer.
5. **Forgetting the diagonal when counting edges.** The open square has 5 edges, not 4 — the shared diagonal is an edge too (worked example 4). Euler checks fail by one when it is dropped.
6. **Reading an SDF value as a yes/no.** The sign tells inside/outside, but the magnitude is a distance — throwing it away loses the safe step that makes sphere tracing work, and the soft shadows SDFs give cheaply.

## Limits: what each representation cannot do
<!-- bite: 2ae5e156-00e8-4972-a58e-74b21db45c9c -->

- **A mesh is flat where the shape is round.** Smoothness is an approximation bought with triangle count; spheres show facets up close however the normals are averaged.
- **Half-edge buys queries with assumptions.** $O(1)$ adjacency needs a manifold mesh, and scanned or modelled meshes are frequently not one until repaired.
- **An implicit surface has no natural UVs and no easy authoring.** You can evaluate or blend an SDF anywhere, but texturing it and sculpting it by hand are both fights — the mirror image of the mesh's problems.

## Practice — independent tasks
<!-- bite: db01c988-540b-4057-8aa3-d5dfbd3b8b0d -->

1. **Count a ground plane** — a $3 \times 3$ grid of vertices (2 by 2 squares), positions only, indexed. **Done when** your counts are 9 vertices, 8 triangles, 24 indices, and storage $9 \times 12 + 24 \times 2 = 156$ bytes at 16-bit.
2. **Read a field** — sphere $r = 3$ at the origin, point $(0, 0, 4)$, and a second shape with field $-0.5$ there. **Done when** the sphere's field is $4 - 3 = 1$ (outside), the union there is $\min(1, -0.5) = -0.5$, and the intersection is $\max(1, -0.5) = 1$.

## Check your understanding
<!-- bite: 9daa1e41-d042-4738-9cef-5ccc6a63215b -->

Try each one before you open the answer.

1. <!-- q: exact id="bc668e6d" answer="8" accept="eight" -->
   An indexed cube with positions only shares its corners. How many vertices does it need?

   <details><summary>Answer</summary>

   8, not 36. But once each face needs its own normal and UVs, every corner must be duplicated, because a vertex is a bundle of attributes, not just a position.

   </details>

2. <!-- q: mcq id="a09a9a10" -->
   An object with a negative scale renders inside-out. Why?

   - [x] A mirrored transform flips the winding order, so back-face culling hides the front
   - [ ] Its normals point at the camera
   - [ ] Its texture coordinates are flipped

   <details><summary>Answer</summary>

   Mirroring flips the winding, and counter-clockwise is front-facing by convention.

   </details>

3. <!-- q: mcq id="6b12e7ce" -->
   Which representation does CAD use, because manufacturing needs exact circles and cylinders?

   - [ ] Triangle meshes
   - [x] NURBS
   - [ ] Point clouds
   - [ ] Voxels

   <details><summary>Answer</summary>

   NURBS. They can represent conic sections exactly. Real-time graphics tessellates everything to triangles, because that is what GPUs rasterise.

   </details>

4. <!-- q: gap id="ede6d980" answers="min;max" -->
   Fill in the gaps. With signed distance fields, the union of two shapes is the ___ of their distances, and the intersection is the ___.

   <details><summary>Answer</summary>

   Min, then max. Boolean operations become trivial, where on meshes they are notoriously fragile.

   </details>

5. <!-- q: open id="8a2566a0" -->
   When would you use a half-edge structure instead of a plain index buffer, and what does it require of the mesh?

   <details><summary>Answer</summary>

   When you need to query or edit the topology, such as "which faces share this edge?" for subdivision, simplification or smoothing. It gives O(1) adjacency queries, but it requires a manifold mesh.

   </details>

## Check your understanding: worked problems
<!-- bite: 47fa90d0-6a2f-45e6-952d-2a929779abf7 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="f3f4a0e6" answer="54" -->
   A flat grid has $4 \times 4$ vertices, making $3 \times 3$ squares, each split into 2 triangles, indexed. How many indices does it store?

   <details><summary>Answer</summary>

   Squares: $3 \times 3 = 9$; triangles: $9 \times 2 = 18$; indices: $3 \times 18 = 54$. Three indices per triangle, always.

   </details>

2. <!-- q: exact id="fb0fbcfe" answer="912" -->
   The 24-vertex cube of worked example 3 (32 bytes per vertex) is stored with 32-bit indices instead of 16-bit. How many bytes in total?

   <details><summary>Answer</summary>

   Vertices: $24 \times 32 = 768$ bytes. Indices: $36 \times 4 = 144$ bytes. Total $768 + 144 = 912$ bytes — the same cube as worked example 3, 72 bytes dearer for the wider indices.

   </details>

3. <!-- q: exact id="02918ea8" answer="0" -->
   A sphere field is $f(\mathbf{p}) = |\mathbf{p}| - 5$. What is $f$ at $\mathbf{p} = (0, 3, 4)$?

   <details><summary>Answer</summary>

   $|\mathbf{p}| = \sqrt{0 + 9 + 16} = 5$, so $f = 5 - 5 = 0$: the point is exactly on the surface.

   </details>

4. <!-- q: exact id="cc50897d" answer="16" -->
   A closed mesh has $V = 10$ vertices and $E = 24$ edges, counted once each. How many faces $F$ does Euler's formula $V - E + F = 2$ give?

   <details><summary>Answer</summary>

   $10 - 24 + F = 2$, so $F = 2 + 24 - 10 = 16$ faces.

   </details>

5. <!-- q: exact id="0bd66447" answer="-0.4" -->
   At one point, shape $A$ has field $2.5$ and shape $B$ has field $-0.4$. What is the union's field there?

   <details><summary>Answer</summary>

   Union is the minimum: $\min(2.5, -0.4) = -0.4$. Negative, so the point is inside the union — inside $B$ is enough.

   </details>

---

## Before moving on
<!-- bite: 854e04da-247d-40ab-8a1e-9580a91fad88 -->

A mesh stores its corners in the object's own coordinates, not where they sit on the screen. **Next:** [[computer-graphics/28-the-transform-pipeline|The Transform Pipeline]], the chain of matrices that carries every corner from there to its spot on the screen.

## Related
<!-- bite: 20a44886-99c2-463d-9ad5-48d011ed4eee -->
- [[computer-graphics/19-curves-1|Curves 1–5]] — the hand calculations, and the Cox–de Boor recursion
- [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-1|Interpolation]] — the spline mathematics
- [[computer-graphics/34-animation-and-simulation|Animation and Simulation]] — deforming these
- [[continuum-mechanics/19-computational-methods-and-fem|FEM]] — meshes for simulation rather than rendering
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: d8255a5b-df8f-42cb-9649-99680d3376a2 -->

**Level:** Intermediate → Advanced. **Covers:** Representing shape. Meshes, curves, implicit surfaces, and the trade-offs between them, in five worked examples (counting and costing a square; the cube indexed three ways; the 24-vertex cube with attributes; Euler's formula on a tetrahedron and an open square; an SDF evaluated and combined), each pictured in `scripts/diagrams/cg_part2.py` (`mesh_square_count`, `mesh_cube_bytes`, `mesh_cube_attributes`, `mesh_euler`, `mesh_sdf_points`). Brought to standard: Before you start, an everyday picture, numbered terms, pitfalls and limits, and the quiz taken from 5 to 10 questions with a worked-problems set.
