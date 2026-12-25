---
id: 8128022b-a1a7-46b2-8f2a-63414a93853c
---

# Maya

**Maya is Autodesk's 3D program for modelling shapes, animating them, and preparing scenes for rendering.**

## Before you start
<!-- bite: e3f3dc33-43bf-4a86-b332-96e8e32d91a3 -->

The mesh you will build with is [[computer-graphics/26-geometry-and-meshes|lesson 26]]'s ([[computer-graphics/26-geometry-and-meshes|lesson 26]]): vertices, edges, faces, normals, UVs, and the $24$-vertex cube it costed. Moving objects inside Maya is [[computer-graphics/28-the-transform-pipeline|lesson 28]]'s scene graph ([[computer-graphics/28-the-transform-pipeline|lesson 28]]) — parent transforms composing down the outliner tree. Animation comes from [[computer-graphics/34-animation-and-simulation|lesson 34]] ([[computer-graphics/34-animation-and-simulation|lesson 34]]): keyframes, easing, and the skeleton the keys drive. This lesson adds only the workshop vocabulary and its file consequences; no Maya installation is assumed or needed, and every number below is paper-checkable.

**After this lesson you will be able to:**
1. Name the four first-session panels — viewport, outliner, channel box/attribute editor, timeline/graph editor — and the question each answers.
2. Count the vertices, faces and exported triangles of a polygon primitive and a subdivided plane.
3. Read a keyframed value at any frame between two keys, and convert frames to seconds at a stated frame rate.
4. Choose between `.ma` and `.mb` for storage, and say what an export to a renderer or game gives up.

## What Maya is
<!-- bite: 58c1d4aa-c804-4354-89d3-466efe04bfe5 -->

What does the modeller's actual 3D workshop look like? For an engineering graphics student, Maya is the 3D counterpart of [[computer-graphics/39-adobe-graphics-packages|lesson 39]]'s packages: where Illustrator stores paths and Photoshop stores pixels, Maya stores a *scene graph* — objects with transforms, shapes, materials and animation curves — and exports flat meshes onward. A first session needs four ideas: what the viewport shows, what exists in the outliner, what values the channel box holds, and when things move on the timeline.

Panel names and placement vary by version and workspace; the four jobs — see, list, edit values, set time — are the constant part, and the only part this lesson teaches.

## Seeing the workspace
<!-- bite: 7c235090-ba7f-4e4b-8aaa-d18c69f9a7f2 -->

![Maya workspace concepts, schematically: not a screenshot. The viewport shows the scene in perspective and orthographic views. The outliner lists the scene hierarchy of objects and transforms. The channel box and attribute editor show and edit an object’s transform values. The timeline and graph editor hold animation keys over frames](images/part2-maya-workspace.svg)

Next: the everyday picture, the words, then modelling counts, the timeline, and the files.

## Think of it like this
<!-- bite: 31a91f52-3706-4713-a8fe-87080a4375fe -->

Maya is a theatre workshop. The stage floor is the viewport, where the set stands in three dimensions and you walk around it. The stage manager's list pinned by the door is the outliner: every flat, prop and actor, and what is lashed to what. The measurements clipboard is the channel box: this flat stands $2$ metres left, turned $30^\circ$, waiting for its cue. And the cue sheet is the timeline: at frame $1$ the curtain is down, at frame $25$ it is up, and the graph editor is how smoothly the rope is pulled between cues.

**Where the analogy stops working.** A real flat has one position; a Maya object has a transform node computed from its parents, and its mesh (the shape) is a separate node it can swap, instance or export without the stage. That split — transform versus shape — is why the same cube can be moved by its parent, re-meshed, and exported, three independent edits.

## Terms used in Maya
<!-- bite: ae74f673-6906-4197-bb4f-f9c72ad3c7bd -->

1. **Viewport**: This is a camera view of the 3D scene — perspective for judging form, orthographic front/top/side for measuring. Several viewports can show the same scene from several cameras at once.
2. **Outliner**: This is the scene hierarchy as a list — every transform and shape, nested parent to child. It is [[computer-graphics/28-the-transform-pipeline|lesson 28]]'s scene graph, wearing Maya's name.
3. **Transform**: This is a node's placement — translate, rotate, scale — relative to its parent. A shape hangs under a transform; moving the transform moves the shape, exactly as in [[computer-graphics/28-the-transform-pipeline|lesson 28]].
4. **Channel box / attribute editor**: This is where the selected object's attribute values are shown and typed: its translate/rotate/scale numbers first of all. If a value matters, it is a number here, not a drag in the viewport.

## Terms used in Maya: making and moving
<!-- bite: 54c55ea6-9b49-43cd-b543-c1c018ae19d9 -->

5. **Polygon primitive**: This is a ready-made starting mesh — cube, plane, sphere, cylinder — created with a size and subdivision counts. Modelling then edits its vertices, edges and faces ([[computer-graphics/26-geometry-and-meshes|lesson 26]]'s vocabulary, unchanged).
6. **Keyframe / graph editor**: This is a stored value at a frame, and the editor plotting those values against time. Between keys, tangents decide the motion: stepped holds then jumps, linear runs straight, smooth tangents ease.
7. **`.ma` / `.mb`**: These are Maya's native scene files: `.ma` is ASCII text (readable, larger, version-control friendly), `.mb` is binary (compact, faster to load, opaque). Both reopen in Maya; neither is what a game engine eats.
8. **Export**: This is writing the scene out as flat data for another program — mesh triangles, materials, and animation as sampled transforms or transferred curves, depending on format and target. Export is a one-way simplification, like [[computer-graphics/39-adobe-graphics-packages|lesson 39]]'s interchange files.

## Modelling: primitives, counts, and what export does
<!-- bite: 2c922be3-ee7a-4aea-9023-194ed769ea6a -->

Modelling in Maya starts from primitives and reshapes them: move vertices, slide edges, subdivide faces. The counts are [[computer-graphics/26-geometry-and-meshes|lesson 26]]'s, in workshop dress. Subdivision counts on a primitive decide its vertex grid before you touch anything, and export triangulates whatever quads remain, splitting attributes at seams — the $24$-vertex cube again.

## Worked example 1: counting a plane and a cube
<!-- bite: 1d4fbac8-1bc7-4ded-9881-876dc6ec6b92 -->

**Formula.** Grid verts $= (\text{subdivisions}_x + 1)(\text{subdivisions}_y + 1)$; quad faces $=$ subdivisions $\times$ subdivisions; exported triangles $= 2 \times$ quads. A cube primitive: $8$ corners, $12$ edges, $6$ quad faces.

**Knowns:** a plane primitive with $2 \times 2$ subdivisions. A cube primitive, exported with per-face normals and UVs ([[computer-graphics/26-geometry-and-meshes|lesson 26]], worked example 3).

**Unknowns:** plane vertices, quad faces, exported triangles $= ?$; cube exported vertices and triangles $= ?$

![Polygon counts a modeller meets first. A plane with 2 by 2 subdivisions has 9 vertices in a 3 by 3 grid, 4 quad faces, and 8 triangles when triangulated for export. A cube primitive has 8 corners, 12 edges and 6 quad faces; exported with normals and UVs it stores 24 vertices and 12 triangles, as in lesson 26](images/part2-maya-poly-count.svg)

## Worked example 1 continued: subdivisions make the grid
<!-- bite: e263339e-cf8d-4e16-bb94-691d65139ad7 -->

**Put in the values.** Plane: $(2+1)(2+1) = \mathbf{9}$ vertices; $2 \times 2 = \mathbf{4}$ quads; triangulated for export, $4 \times 2 = \mathbf{8}$ triangles. Each subdivision step is [[computer-graphics/18-chaikins-algorithm|lesson 18]]'s refinement rhythm again, on a grid: more subdivisions, more verts, same outline.

Cube: $8$ corners and $6$ faces as created, but exported with worn normals and UV seams the renderer needs $6 \times 4 = \mathbf{24}$ stored vertices and $6 \times 2 = \mathbf{12}$ triangles — [[computer-graphics/26-geometry-and-meshes|lesson 26]]'s bill, arrived at from the primitive menu instead of from a table.

## Animation: keys on a timeline
<!-- bite: 2aa30c04-069c-4bf4-afde-2136fb955a45 -->

Animation in Maya is keyframes on attributes: set a value at a frame (a **key**), move in time, set the next. The graph editor plots value against frame; the tangent type at each key shapes the curve between. The arithmetic is [[computer-graphics/34-animation-and-simulation|lesson 34]]'s interpolation with a frame clock attached: at $24$ frames per second (a common film/game rate), $24$ frames span one second, and a linear segment between keys is the line formula of [[computer-graphics/12-vectors-in-graphics-2|lesson 12]].

## Worked example 2: reading a value off the graph editor
<!-- bite: 614e9729-363a-4b48-83b4-7424e2b37bd0 -->

**Formula.** Linear between keys: $v(f) = v_0 + \dfrac{f - f_0}{f_1 - f_0}(v_1 - v_0)$. Seconds between frames: $\dfrac{\Delta f}{\text{fps}}$.

**Knowns:** keys at frame $1$ (value $0$) and frame $25$ (value $100$), project rate $24$ fps, linear tangents.

**Unknowns:** value at frame $13 = ?$; seconds from frame $1$ to frame $25 = ?$; value at frame $13$ with stepped tangents $= ?$

![Graph editor idea. Keys at frame 1 value 0 and frame 25 value 100. At 24 frames per second the keys are one second apart. With linear tangents frame 13, halfway in time, has value 50. Stepped tangents would hold 0 until frame 25 and jump](images/part2-maya-timeline.svg)

## Worked example 2 continued: halfway in time, halfway in value
<!-- bite: 310d2b51-b862-4cbd-b3dd-0463da766f27 -->

**Put in the values.** Frame $13$ is $\frac{13 - 1}{25 - 1} = \frac{12}{24} = 0.5$ of the way: $v = 0 + 0.5 \times 100 = \mathbf{50}$.

Time: $(25 - 1)$ frames $/ 24$ fps $= \mathbf{1}$ **second** between the keys — the frame count and the rate are the whole conversion.

Stepped tangents: the value holds the frame-$1$ key, $\mathbf{0}$, for every frame up to $24$, then jumps to $100$ at frame $25$. Same keys, unrecognisable motion: tangent choice *is* the animation between keys, which is why the graph editor, not the timeline strip, is where animators spend their hours ([[computer-graphics/34-animation-and-simulation|lesson 34]]'s easing and SLERP ride on exactly these curves).

## Files: .ma, .mb, and the export out
<!-- bite: 437797d6-fe0b-4eb0-94af-c89046619044 -->

Save in Maya and you choose a dialect. **`.ma`** is the scene as ASCII text: commands and numbers you can read, diff and merge in version control, at the price of size and parse time. **`.mb`** is the same scene as packed binary: smaller and faster to load, opaque to every text tool. Neither is an interchange: a renderer or game engine is fed an **export** — flat triangle meshes with materials, and animation sampled or transferred in a format the target reads (FBX and OBJ are the usual names for such exports). Export is [[computer-graphics/39-adobe-graphics-packages|lesson 39]]'s rule again in 3D: keep the native master (` .ma`/`.mb`) for editing, send the flattened export for use.

## Worked example 3: text numbers against binary numbers
<!-- bite: 34cf6572-aa72-4fdd-abe0-c2dfb20f4c67 -->

**Formula.** Binary data for $N$ numbers at $4$ bytes each $= 4N$ bytes. Text at an *assumed* $8$ characters per number $= 8N$ characters (the assumption is stated; real `.ma` files also carry command words, node names and structure).

**Knowns:** the exported cube's position data: $24$ stored vertices $\times 3$ coordinates $= 72$ numbers.

**Unknowns:** the numbers' binary size $= ?$; their text size at the assumed width $= ?$

![Maya file formats, schematically. A .ma file is ASCII text: human-readable commands and numbers, larger and slower to parse, friendly to version control. A .mb file is binary: compact and fast to load, opaque to a text editor. For the cube’s 72 position numbers alone, binary data is 288 bytes; at an assumed 8 characters per number in text, 576 characters before any command words](images/part2-maya-formats.svg)

## Worked example 3 continued: twice the size before a single command
<!-- bite: ed2739b8-b9d1-4ab6-bd88-14b02ca06a9b -->

**Put in the values.** Binary: $72 \times 4 = \mathbf{288}$ bytes for the position numbers. Text at $8$ characters each: $72 \times 8 = \mathbf{576}$ characters — exactly double, *before* the command words, node names and hierarchy lines that make a `.ma` file a scene description rather than a number dump.

That factor-two-on-numbers-alone is the whole `.ma`/`.mb` trade in miniature: pay bytes and parse time for a file a human (and a diff tool) can read, or pay opacity for compact, fast loading. Team scenes under version control lean `.ma`; shipped assets lean binary and exported. The export onward (FBX/OBJ-style) drops the scene graph entirely: triangles, materials, and baked or transferred animation only — the lesson-39 interchange bargain, one dimension up.

## First-session workflow, end to end
<!-- bite: 54592e24-e824-4908-955a-73d1e457c601 -->

1. **Create** a primitive in the viewport; it appears in the outliner under the world, values in the channel box.
2. **Place** it by typing translate/rotate/scale numbers (exact) or dragging (approximate) — parents composed as in [[computer-graphics/28-the-transform-pipeline|lesson 28]].
3. **Reshape** vertices/edges/faces; watch counts change (worked example 1).
4. **Key** the values that move: set at frame $1$, advance, change, set again; shape the graph editor tangents (worked example 2).
5. **Save native** (`.ma` if the scene will be diffed, `.mb` for compact loading), then **export** flat meshes for the renderer or engine.

## Common pitfalls
<!-- bite: 6dcedb31-52e7-41d2-9f72-71d66d58607d -->

1. **Dragging instead of typing transforms.** Viewport drags are approximate; the channel box holds exact numbers. Production placement is typed, then verified in the outliner hierarchy.
2. **Forgetting the frame rate.** Keys spaced for $24$ fps played at $30$ fps run fast by a quarter (worked example 2's conversion, inverted). Set the project rate before keying, not after.
3. **Editing the shape when you meant the transform.** Moving a transform moves the object and its children; dragging vertices reshapes it for everything downstream (skin bind poses included, [[computer-graphics/34-animation-and-simulation|lesson 34]]). Know which node you selected — the outliner says.

## Common pitfalls: files and export
<!-- bite: ed852634-1d75-457d-8970-b09c2700269b -->

4. **Sending `.ma`/`.mb` to a game engine.** Native files reopen in Maya; engines take exports. The deliverable is the exported mesh/animation, the master stays native.
5. **Exporting quads and n-gons unexamined.** Renderers and engines triangulate; surprise diagonals ([[computer-graphics/26-geometry-and-meshes|lesson 26]]) become shading seams. Triangulate deliberately and check normals at the seams.
6. **Losing the master to the export.** Export is one-way simplification (worked example 3). Keep the `.ma`/`.mb` scene; re-export from it whenever the target changes.

## Limits: what Maya files cannot do for you
<!-- bite: d5d53eb7-8a06-40fd-8159-ced5813105fc -->

- **Native formats are hostage to the host.** `.ma`/`.mb` scenes are editable where Maya (or a compatible importer) runs and opaque or absent elsewhere; exports taken early are insurance, [[computer-graphics/39-adobe-graphics-packages|lesson 39]]'s rule verbatim.
- **Export throws the graph away.** Hierarchy, history and curve editability do not survive a flat mesh export; what was adjustable becomes baked. Choose what to keep adjustable *before* exporting.
- **This lesson teaches concepts, not the current menus.** Panel placement, names and defaults vary across versions and workspaces (the workspace picture is schematic). The transferable skill is the four questions — see, list, values, time — asked of whatever version is in front of you.

## Practice — independent tasks
<!-- bite: 01ec3807-5c87-4a43-bb55-f43c4f6f7097 -->

Paper exercises: Maya itself is commercial licensed software, and nothing here needs it installed. If a lab machine has Maya, each task has a five-minute hands-on twin (create the primitive, read the channel box; set the two keys, scrub the timeline).

1. **Count a finer plane** — a plane primitive with $3 \times 3$ subdivisions. **Done when** vertices $= 16$, quad faces $= 9$, exported triangles $= 18$.
2. **Read a fresh graph** — keys at frame $1$ (value $20$) and frame $21$ (value $120$), $24$ fps, linear tangents. **Done when** frame $11$ reads $70$ (halfway: $\frac{11-1}{21-1} = 0.5$), and the keys span $20/24 \approx 0.83$ s.

## Check your understanding
<!-- bite: 56971016-8489-40e6-809d-50b21aca234e -->

Try each one before you open the answer.

1. <!-- q: mcq id="08c67516" -->
   What does the outliner show?

   - [ ] Only the selected object's numbers
   - [x] The scene hierarchy: objects and transforms, nested parent to child
   - [ ] The animation curves over time

   <details><summary>Answer</summary>

   The outliner is the scene list — [[computer-graphics/28-the-transform-pipeline|lesson 28]]'s scene graph as a tree. Values live in the channel box; curves live in the graph editor.

   </details>

2. <!-- q: mcq id="8b8d1742" -->
   A team wants its Maya scenes diffable in version control. Which native format, and why?

   - [ ] `.mb`, because binary diffs cleanly
   - [x] `.ma`, because ASCII text diffs line by line
   - [ ] Neither — export everything to OBJ first

   <details><summary>Answer</summary>

   `.ma` is readable ASCII: changes show as text diffs. `.mb` is opaque binary, and exports drop the editable scene.

   </details>

3. <!-- q: gap id="3a2b84ff" answers="transform;shape" -->
   Fill in the gaps. In Maya's hierarchy an object is typically a ___ node (its placement) carrying a ___ node (its geometry).

   <details><summary>Answer</summary>

   Transform (translate/rotate/scale relative to its parent) carrying a shape (the actual mesh). Moving the transform moves the shape and its children.

   </details>

4. <!-- q: mcq id="ed8f9fbb" -->
   What does an export to a game engine typically replace the Maya scene with?

   - [ ] The `.ma` file, unchanged
   - [x] Flat triangle meshes with materials, and animation as sampled transforms or transferred curves
   - [ ] The full editable scene graph and history

   <details><summary>Answer</summary>

   Engines consume flat exported data (FBX/OBJ-style), not editable Maya scenes. The native `.ma`/`.mb` stays behind as the master.

   </details>

5. <!-- q: open id="3c2653c0" -->
   Why does the lesson teach Maya's panels schematically instead of by screenshot?

   <details><summary>Answer</summary>

   Panel placement and names vary by version and workspace, so a screenshot ages immediately and an install is not assumed. The four jobs — viewport sees, outliner lists, channel box holds values, graph editor shapes time — transfer to any version.

   </details>

## Check your understanding: worked problems
<!-- bite: e2df8dd5-9062-4bae-88a5-b9537906a89d -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="af6f40a6" answer="16" -->
   A plane primitive has $3 \times 3$ subdivisions. How many vertices does it have before any editing?

   <details><summary>Answer</summary>

   $(3 + 1) \times (3 + 1) = 16$ vertices in a $4 \times 4$ grid — subdivisions plus one per axis.

   </details>

2. <!-- q: exact id="bdd0a7e3" answer="12" -->
   A cube primitive is exported (triangulated) for a renderer. How many triangles?

   <details><summary>Answer</summary>

   $6$ quad faces $\times 2$ triangles $= 12$ (stored as $24$ vertices once normals/UVs split the corners, [[computer-graphics/26-geometry-and-meshes|lesson 26]]).

   </details>

3. <!-- q: exact id="720c5873" answer="70" -->
   Keys at frame $1$ (value $20$) and frame $21$ (value $120$), linear tangents. What is the value at frame $11$?

   <details><summary>Answer</summary>

   Fraction $= \frac{11 - 1}{21 - 1} = 0.5$; value $= 20 + 0.5 \times 100 = 70$.

   </details>

4. <!-- q: exact id="77e3000e" answer="2" -->
   At $24$ fps, how many seconds span frames $1$ to $49$?

   <details><summary>Answer</summary>

   $(49 - 1) / 24 = 2$ seconds. Frames-to-seconds is always $\Delta f / \text{fps}$.

   </details>

5. <!-- q: exact id="d3f77c59" answer="400" -->
   Under worked example 3's model, $100$ numbers stored as binary floats ($4$ bytes each) take how many bytes?

   <details><summary>Answer</summary>

   $100 \times 4 = 400$ bytes — half the $800$ characters the same numbers would take as text at $8$ characters each, before command words.

   </details>

## Before moving on
<!-- bite: 668fd6bd-a2b2-49fa-961f-05d986cc1684 -->

You can name the four first-session panels and their questions, count what a primitive becomes on export, read a value off the graph editor at any frame, and choose `.ma`, `.mb` or an export by who must open the result — stated plainly: Maya itself is licensed Autodesk software, and this lesson needed none of it installed. **Next:** the exam support that follows in the subject list, starting with [[computer-graphics/37-ssg-511-question-bank|37 — SSG 511 Question Bank]], then the remaining exam notes and the practice exercises — Part 1's paper, now with Part 2 behind you.

## Related
<!-- bite: 221c4969-045d-48c9-8444-bf0d946b5a9f -->

- [[computer-graphics/26-geometry-and-meshes|Geometry and Meshes]] — the vertices, faces, normals and UVs every export carries
- [[computer-graphics/28-the-transform-pipeline|The Transform Pipeline]] — parent transforms composing down the outliner
- [[computer-graphics/34-animation-and-simulation|Animation and Simulation]] — keyframes, easing, skinning: what the timeline drives
- [[computer-graphics/32-the-gpu-graphics-pipeline|The GPU Graphics Pipeline]] — where exported meshes go to be drawn
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: ae35c9d5-4e6c-4d3e-aaa9-fd232ad61ddf -->

**Level:** Intermediate. **Covers:** 3D modelling and animation in Autodesk Maya for a first session — viewport, outliner, channel box/attribute editor and timeline/graph editor as concepts (schematic, version-independent); polygon primitives and their counts; keyframes and graph-editor tangents read as numbers; `.ma` (ASCII) versus `.mb` (binary) native files; and export to renderers/games as flat meshes — in three worked examples (plane/cube primitive counts to exported triangles and the 24-vertex cube; a graph-editor value at frame 13 with frames-to-seconds at 24 fps; text-vs-binary size for 72 numbers at a stated text width), each pictured in `scripts/diagrams/cg_part2.py` (`maya_workspace`, `maya_poly_count`, `maya_timeline`, `maya_formats`).

Planned from the SSG 227 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Written to the standard as a concepts lesson: no Maya installation is assumed, exact menu paths are deliberately not taught, and product claims are kept to roles and file formats.
