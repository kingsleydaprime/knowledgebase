---
id: 95718b87-40ae-4e61-a78b-c83361ec43e2
---

# CAD Packages

**AutoCAD, Inventor, Fusion 360, SolidWorks and Solid Edge look different, but once you can drive one, you can drive them all.**

## Before you start
<!-- bite: bc359197-45fe-4ca9-8759-8a2701246737 -->

- You know what a parametric model, a sketch and a feature are: [[engineering-design-and-prototyping/20-cad-and-simulation|CAD and Simulation]].
- You know what a flat view and a scale are: [[engineering-drawing-and-workshop-practice/16-orthographic-projection|Orthographic Projection]].

**What you will be able to do after this lesson:**

1. Name the parts of a CAD screen.
2. Say what each workspace is for.
3. Compare the five packages, and choose one for a job.
4. Pick the right file type.
5. Set the scale of a viewport on a drawing sheet.

## What a CAD package is
<!-- bite: 81ac700f-6f27-4144-8b3b-e66aff487ac9 -->

> **A CAD package is a program, or a set of programs sold together, for drawing, modelling and documenting a design on a computer. CAD stands for computer-aided design.**

Think of cars. A Corolla and a Camry have their buttons in different places. But both have a steering wheel, a brake and mirrors, so a driver needs only ten minutes. CAD packages are the same.

There are two big families:

1. **2D drafting** programs draw lines on a flat page, like an electronic drawing board.
2. **3D solid modellers** build the object itself. The flat views come out by themselves.

![A 2D drafting program with flat lines, and a 3D modeller with a solid that gives the flat views.](images/cadp-two.svg)

## The screen
<!-- bite: 3d7de76f-030b-4fbe-ab69-ffbfafef3bdc -->

You talk to the program through its **graphical user interface (GUI)**: the pictures, buttons and menus that you click. Almost every package has these six parts:

1. **The graphics window**, also known as the **viewport** or canvas: the big space with your model in it.
2. **The ribbon**, a strip of tools in tabs, such as Sketch and Solid.
3. **The browser**, also known as the **model tree**: a list of the parts, sketches and features.
4. **The view cube:** click its faces to look from the front, the top or a corner.
5. **The property panel:** type sizes and choices here.
6. **The status bar** at the bottom: hints, units and snap settings.

![A CAD screen with six numbered parts.](images/cadp-gui.svg)

Four moves of the mouse do most of the work: **select**, **zoom**, **pan** (slide the view) and **orbit** (turn it round). Moving the view doesn't move the object.

## Workspaces
<!-- bite: ca48e545-3caf-4fd1-b6bf-98471390e940 -->

> **A workspace is a set of tools in a CAD package for one kind of job. When you change the workspace, the model stays the same and the tools change.**

| Workspace | What you do in it |
| --- | --- |
| **Design** | sketch, and make solids, surfaces and sheet metal |
| **Drawing** | make flat views with sizes on a sheet |
| **Animation** | show how the parts come apart or move |
| **Render** | make a picture that looks like a photo |
| **Simulation** | load the part, and see where it bends or breaks |
| **Manufacture** | plan the path of the cutting tool |

![One model in the middle, with six workspaces round it.](images/cadp-work.svg)

These names come from Fusion 360, which has all of them in one program. Other packages put some of them in add-ins, but the jobs are the same.

## AutoCAD
<!-- bite: ba1f2b6d-9c97-41ca-9035-ee6a83686600 -->

**AutoCAD** is made by Autodesk and came out in 1982. It is above all a **2D drafting** program, although it can also draw in 3D.

- **Best for:** building plans, electrical layouts, site plans, any flat drawing.
- **How you work:** draw lines, circles and polylines, put them on **layers**, and type commands such as `LINE` or `TRIM`.
- **File:** `.dwg`.

A **layer** is like a clear plastic sheet. Walls go on one, wires on another, and you can hide the wires when you talk to the bricklayer.

![A house plan as three clear layers: walls, wiring and sizes.](images/cadp-layers.svg)

## Inventor
<!-- bite: 6e3a037e-90e0-422e-8151-fbecf5e7a0e5 -->

**Inventor** is also from Autodesk. It is a **3D parametric** modeller for machines.

- **Best for:** machine parts and big assemblies, sheet metal, pipes and frames.
- **How you work:** sketch → feature → part → assembly → drawing.
- **Files:** `.ipt` for a part, `.iam` for an assembly, `.idw` for a drawing.

A company that has AutoCAD drawings often adds Inventor, because the two read each other's files.

## Fusion 360
<!-- bite: ee84c998-9d89-4af6-b762-41f6d5a5e620 -->

**Fusion 360**, now simply called **Autodesk Fusion**, puts design, simulation and manufacture in **one** program, and keeps the files in the **cloud**, which means on Autodesk's computers.

- **Best for:** small teams, students, products that will be 3D printed or cut by a computer-controlled machine.
- **How you work:** a **timeline** at the bottom shows each step. Drag back, change a size, and the later steps follow.
- **File:** `.f3d`, when you take one out of the cloud.

The price of the cloud: no network and no NEPA can also mean no file. It has an offline mode, so save before you travel.

## SolidWorks
<!-- bite: b37170bf-e546-4544-84a9-72898982c45d -->

**SolidWorks** came out in 1995 and now belongs to Dassault Systèmes. It is one of the best-known 3D packages for machines, so many job adverts ask for it.

- **Best for:** machine and product design, large assemblies.
- **How you work:** features stand in the **FeatureManager design tree**. In an assembly, **mates** hold the parts together.
- **Files:** `.sldprt` for a part, `.sldasm` for an assembly, `.slddrw` for a drawing.

## Solid Edge
<!-- bite: 5713e945-ded4-4b97-b20b-cddf54b3155b -->

**Solid Edge** came out in 1996 and now belongs to Siemens. It does the same jobs as SolidWorks and Inventor, with one speciality: **synchronous technology**, which came in 2008.

Normally a model remembers its **history**, and an early change can break later features. In synchronous mode you just **pull a face**, and the program works out what must move with it, without a history.

- **Best for:** machines, sheet metal, and changing a model that came from somebody else.
- **Files:** `.par` for a part, `.asm` for an assembly, `.dft` for a drawing.

![A block with a hole. In a history model you change an old step; in synchronous mode you pull the face.](images/cadp-sync.svg)

## Side by side
<!-- bite: 07476299-0f52-4230-b967-c48865400892 -->

| Package | Maker | Mainly | Known for |
| --- | --- | --- | --- |
| AutoCAD | Autodesk | 2D | plans and layers |
| Inventor | Autodesk | 3D | machines |
| Fusion 360 | Autodesk | 3D | all in one, in the cloud |
| SolidWorks | Dassault Systèmes | 3D | machine design in industry |
| Solid Edge | Siemens | 3D | synchronous technology |

They all cost money for companies. Many have a free or cheap version for students, but the rules change, so read the maker's own page. **FreeCAD** is always free, and **Onshape** runs inside a web browser.

## File types that travel
<!-- bite: b3c862ed-6c56-43c4-aa69-42f3d4d8ac46 -->

Each package has its own file, and others often can't open it well. To send a model to somebody, use a **neutral** file:

1. **STEP** (`.step`): solid models between any two 3D packages.
2. **IGES** (`.igs`): an older one, mostly for surfaces.
3. **DXF** (`.dxf`): flat drawings, and patterns for laser cutters.
4. **STL** (`.stl`): only the outside skin, as small triangles. 3D printers like it.
5. **PDF:** for people who only need to read or print.

![A model goes out as STEP for another engineer, STL for a printer, DXF for a laser cutter and PDF for a client.](images/cadp-files.svg)

STEP keeps the exact shape, but it usually **loses** the history and the sketches. So always keep your own original file.

## Worked example 1: choose a package
<!-- bite: 94bf6aef-43c5-4ddd-b7c6-aac772050907 -->

**(i) An estate office needs floor plans of 40 flats. (ii) A student with one laptop designs a phone holder and will 3D print it. (iii) A factory gets a foreign company's STEP file and must make one wall thicker.**

1. Ask **2D or 3D?** Ask **what comes out at the end?** Ask **who else must open the file?**
2. (i) Flat plans with layers: **AutoCAD**.
3. (ii) One program from the sketch to the printer, for one person: **Fusion 360**.
4. (iii) A model without history that needs a face pulled: **Solid Edge** in synchronous mode. Most of the others have direct editing tools too.

![Three questions lead to three choices.](images/cadp-ex1.svg)

There can be more than one right answer. In an exam, the **reason** earns the marks.

## Sheets and viewports
<!-- bite: 4a22a745-1705-41da-bb66-16d02aebd657 -->

You model at **full size**, always. A 12 m wall is drawn 12 000 mm long. The sheet of paper comes later.

> **A viewport on a drawing sheet is a window through which you see the model at a chosen scale.**

One sheet can hold several viewports: the whole gate at 1:20, a section at 1:10, and a hinge at 1:2. This is how a **shop drawing**, the drawing that the workshop uses, shows big and small things together.

![A sheet with three viewports: a gate at 1:20, a section at 1:10 and a hinge at 1:2.](images/cadp-view.svg)

$$\text{length on paper} = \frac{\text{real length}}{\text{scale number}}$$

For a scale of $1:20$ the scale number is 20.

## Worked example 2: a gate at 1:20
<!-- bite: ec8328bf-fed7-4f6d-8ac4-39fafd9145a4 -->

**A gate is 3600 mm wide and 2000 mm high. How big is it on the sheet at 1:20?**

$$\begin{aligned}
\text{width on paper} &= \frac{\text{real width}}{\text{scale number}} &&\text{put the values in} \\
&= \frac{3600}{20} &&\text{divide} \\
&= \mathbf{180 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
\text{height on paper} &= \frac{\text{real height}}{\text{scale number}} &&\text{put the values in} \\
&= \frac{2000}{20} &&\text{divide} \\
&= \mathbf{100 \text{ mm}}
\end{aligned}$$

![The gate, 180 by 100 mm, on an A4 sheet.](images/cadp-ex2.svg)

It fits on A4, which is 297 by 210 mm.

## Worked example 3: writing you can read
<!-- bite: 7852b0f3-c44b-4107-b2ad-cb3b183c62ba -->

**Notes must be 3 mm high on paper. In a viewport at 1:50, how high must you draw them in the full-size model?**

$$\begin{aligned}
\text{length on paper} &= \frac{\text{real length}}{\text{scale number}} &&\text{multiply both sides by the scale number} \\
\text{real length} &= \text{length on paper} \times \text{scale number} &&\text{put the values in} \\
&= 3 \times 50 &&\text{multiply} \\
&= \mathbf{150 \text{ mm}}
\end{aligned}$$

![Letters 150 mm high in the model come out 3 mm high on paper.](images/cadp-ex3.svg)

Beginners type 3 mm letters into a full-size house plan, print it, and ask where the writing went. Today you put the notes on the sheet itself, or let the package scale them.

## Do it now: one bracket, any package
<!-- bite: f478175d-22a7-4254-a0e5-d624b3a7cbe4 -->

Use whichever package you have.

1. New part. Set the units to **mm**.
2. Sketch on the front plane: an L, 60 long and 40 high, 5 thick.
3. **Extrude** it 50 mm.
4. **Hole:** 10 mm across, in the middle of the long arm.
5. **Fillet** the inside corner with a radius of 5 mm.
6. Go to the drawing workspace. Put in the front, top and side views and one isometric view.
7. Save your own file, and export a STEP and a PDF.

**Done when:** you change the thickness from 5 to 6 mm, and the solid **and** the drawing both change.

![The finished L bracket with its hole and its rounded corner.](images/cadp-bracket.svg)

## Common pitfalls
<!-- bite: 10c4dfe1-04cf-4df6-b5cb-6cffca6b726a -->

- **Modelling at a scale.** Model at full size. Only the viewport has a scale.
- **Sending your own file type.** Ask what the other person can open. If you don't know, send STEP and PDF.
- **Believing that STL is a model.** It is only triangles. You can't change a hole in it easily.
- **Wrong units.** 50 inches isn't 50 mm. Set the units first.
- **Learning buttons instead of ideas.** Buttons move with every new version. Sketch, constrain and extrude stay.

## Check your understanding
<!-- bite: 56a01be0-5383-4dab-9daf-a44d7a053ff2 -->

1. <!-- q: mcq id="03ef4c00" -->
   Which package is mainly for 2D drafting?

   - [x] AutoCAD
   - [ ] SolidWorks
   - [ ] Solid Edge
   - [ ] Inventor

   <details><summary>Answer</summary>

   AutoCAD can draw in 3D, but flat drawings with layers are its main job.

   </details>

2. <!-- q: mcq id="32da8e81" -->
   Which file do you send to a 3D printer?

   - [ ] `.dwg`
   - [x] `.stl`
   - [ ] `.pdf`
   - [ ] `.slddrw`

   <details><summary>Answer</summary>

   STL holds the outer skin as small triangles.

   </details>

3. <!-- q: mcq id="391a6d7c" -->
   You want to see where a bracket bends under load. Which workspace do you open?

   - [ ] Render
   - [ ] Drawing
   - [x] Simulation
   - [ ] Animation

   <details><summary>Answer</summary>

   Simulation puts loads on the model and shows the stress and the bending.

   </details>

4. <!-- q: gap id="54a5cfc2" answers="viewport;browser" -->
   The window with your model in it is the ___. The list of parts, sketches and features is the ___.

   <details><summary>Answer</summary>

   The browser is also known as the model tree.

   </details>

5. <!-- q: open id="a372eac6" -->
   What is synchronous technology in Solid Edge, and when does it help?

   <details><summary>Answer</summary>

   It is a way of changing a solid by pulling its faces directly. The program works out what must move with them, without a history of steps. It helps with a model from another company, which arrives without its history.

   </details>

6. <!-- q: open id="803f970f" -->
   Give two advantages of Fusion 360 keeping files in the cloud, and one disadvantage.

   <details><summary>Answer</summary>

   You can open the design on any computer, and a team can work on the same version. The files are also backed up. The disadvantage is that you depend on a network connection and on the company.

   </details>

## Check your understanding: worked problems
<!-- bite: db93d93f-28aa-4cea-9230-a8113269d6b3 -->

1. <!-- q: exact id="cae9a45d" answer="150" -->
   A shaft is 1500 mm long. How long is it on paper at 1:10, in mm?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{length on paper} &= \frac{\text{real length}}{\text{scale number}} &&\text{put the values in} \\
   &= \frac{1500}{10} &&\text{divide} \\
   &= \mathbf{150 \text{ mm}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="4e14b51b" answer="500" -->
   Notes must be 5 mm high on paper. The viewport is at 1:100. How high are they in the full-size model, in mm?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{real length} &= \text{length on paper} \times \text{scale number} &&\text{put the values in} \\
   &= 5 \times 100 &&\text{multiply} \\
   &= \mathbf{500 \text{ mm}}
   \end{aligned}$$

   </details>

3. <!-- q: open id="d253cd19" -->
   A room is 9 m long. The space on the sheet is 200 mm. Which is the biggest scale that fits: 1:20, 1:50 or 1:100?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{length on paper} &= \frac{\text{real length}}{\text{scale number}} &&\text{put 1:20 in} \\
   &= \frac{9000}{20} &&\text{divide} \\
   &= 450 \text{ mm}
   \end{aligned}$$

   That is too long. At $1:50$ it is $\frac{9000}{50} = 180$ mm, which fits. So use $\mathbf{1:50}$.

   </details>

4. <!-- q: open id="c52ee03f" -->
   A small company makes steel gates. It needs shop drawings now, and wants to test the gates on screen next year. Recommend a package, with two reasons.

   <details><summary>Answer</summary>

   For example, Fusion 360, because one program covers the model, the drawings and the simulation, and a small company has to buy and learn only one. Inventor, SolidWorks and Solid Edge are also good answers with a reason, such as their tools for frames and sheet metal. AutoCAD alone is weak here, because it won't test the gate.

   </details>

## Flashcards
<!-- bite: 23471095-9f3c-4e7e-b135-5e9de225bbbd -->

1. <!-- card: id="7932eca2" --> What is a CAD package?

   <details><summary>Answer</summary>

   A program, or a set of programs sold together, for drawing, modelling and documenting a design on a computer.

   </details>

2. <!-- card: id="2fd924b3" --> What does GUI stand for?

   <details><summary>Answer</summary>

   Graphical user interface: the pictures, buttons and menus that you click.

   </details>

3. <!-- card: id="eaf97192" --> What is a workspace?

   <details><summary>Answer</summary>

   A set of tools for one kind of job. The model stays the same when you change it.

   </details>

4. <!-- card: id="071954a5" --> What is a layer?

   <details><summary>Answer</summary>

   A group of lines that you can show or hide together, like a clear plastic sheet.

   </details>

5. <!-- card: id="da652f81" --> Who makes AutoCAD, SolidWorks and Solid Edge?

   <details><summary>Answer</summary>

   Autodesk, Dassault Systèmes and Siemens.

   </details>

6. <!-- card: id="46246bab" --> What is a STEP file for?

   <details><summary>Answer</summary>

   Sending a solid model from one 3D package to another.

   </details>

7. <!-- card: id="02ceb7c5" --> What is a viewport on a sheet?

   <details><summary>Answer</summary>

   A window through which you see the model at a chosen scale.

   </details>

8. <!-- card: id="40c81288" --> At which size do you model?

   <details><summary>Answer</summary>

   Full size, always.

   </details>

## Before moving on
<!-- bite: 84522884-f440-484f-af93-bf5fdb7f8988 -->

You are done when you can, with the lesson closed:

- [ ] Name six parts of a CAD screen.
- [ ] Say in one line what each of the five packages is best for.
- [ ] Make the L bracket, its drawing and a STEP file.

Your model is right, but it is grey and lifeless. The client wants to see what it will look like in the kitchen. **Next:** [[engineering-design-and-prototyping/45-rendering|Rendering]].

## Related
<!-- bite: f5a98535-e675-41e2-bb88-18ffa55323e2 -->

- [[engineering-design-and-prototyping/41-assemblies-and-motion-constraints|Assemblies and Motion Constraints]] · [[engineering-design-and-prototyping/42-constrained-motion-and-animation|Constrained Motion and Animation]]: the assembly and animation tools
- [[engineering-drawing-and-workshop-practice/06-sheet-metal-and-surface-modelling|Sheet Metal and Surface Modelling]]: the sheet metal and surface tools

## About this lesson
<!-- bite: efe7d941-1465-434c-b4a5-e022e14aef11 -->

**Level:** Foundation. **Covers:** the CAD screen, workspaces, AutoCAD, Inventor, Fusion 360, SolidWorks and Solid Edge, file types, sheets and viewports. **Sources:** the workspace names are from Autodesk's Fusion help pages, the histories of SolidWorks and Solid Edge from their makers' blogs and Wikipedia. Not run yet: the bracket steps weren't tried in a package while writing. Numbers and pictures: `scripts/diagrams/cad_and_materials.py`.
