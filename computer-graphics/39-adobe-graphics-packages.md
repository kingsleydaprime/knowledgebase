---
id: 4b9f4b4d-2efe-4f1a-9178-2824d25498fb
---

# Adobe Graphics Packages

**Adobe graphics packages are a family of programs from Adobe for making and preparing pictures and pages.**

## Before you start
<!-- bite: 5e93793f-0f64-4168-987e-07ef2b291005 -->

You already know the two ways graphics can be stored. The curves of [[computer-graphics/19-curves-1|lesson 19]]–[[computer-graphics/23-curves-5|lesson 23]] ([[computer-graphics/19-curves-1|lesson 19]]) are *paths*: a handful of control points and a rule. The sampled images of [[computer-graphics/31-textures-and-sampling|lesson 31]] ([[computer-graphics/31-textures-and-sampling|lesson 31]]) are *grids of values*. This lesson is those two ideas wearing product names, plus the file formats that carry them between people and machines. No Adobe software is needed to learn it: the calculations are paper exercises, and the free viewers named in Practice open the same files.

**After this lesson you will be able to:**
1. Say which Adobe tool is for raster images, which for vector drawing, which for page layout, and which for PDF — and why one letterhead needs three of them.
2. Cost an uncompressed raster image in bytes from its width, height and colour depth.
3. Explain, with numbers, why a vector logo scales for free and a raster logo does not.
4. Choose a file format for a stated job — print, workshop, web, archive, editable master — and defend the choice by size and editability.

## What Adobe graphics packages are
<!-- bite: 0c1613fa-7b0a-45d1-8710-6b5cbe3eed94 -->

A logo, a report figure and a workshop drawing arrive as files. Which tool makes each, and which format carries it? Four programs matter here: **Photoshop** for raster images (photos and painted artwork, pixel by pixel), **Illustrator** for vector drawing (logos, diagrams and line art built from paths), **InDesign** for laying out pages (reports, manuals, books from text and pictures), and **Acrobat** for reading and producing **PDF**, the interchange format everything else exports to. Engineering graphics uses all four roles: a diagram drawn as vectors, a photograph of the prototype, both laid out in a report, and the finished report sent as PDF.

That division — raster editor, vector editor, layout, interchange — is the whole lesson. The products change names and versions; the file-format consequences (size, scaling, editability) do not.

Next: an everyday picture, the words, then the three calculations that decide format choices.

## Think of it like this
<!-- bite: 3035681d-49a5-42fb-a189-a13c5ce12016 -->

A photograph of a logo and a sewing pattern for the same logo are different kinds of thing. The photograph is good at exactly one size: print it billboard-big and the weave shows. The pattern is instructions — cut here, curve there — and a tailor can sew it at any size, sharp every time. Raster files are photographs; vector files are patterns. Everything in this lesson — memory, scaling, format choice — follows from which kind of thing you are holding.

**Where the analogy stops working.** Real files hybridise: a PDF page can hold a vector diagram, a raster photo and text together, and a layered working file holds many photographs stacked for editing. The pure cases still decide the costs — pixels scale with area, instructions do not — and hybrids inherit both bills.

## Terms used in graphics packages
<!-- bite: a49bcec1-fe39-420a-9c91-000138d9ba89 -->

1. **Raster image**: This is a picture stored as a grid of pixels — width × height samples, each with a colour value. Photoshop edits this kind; [[computer-graphics/31-textures-and-sampling|lesson 31]]'s textures are this kind.
2. **Vector graphic**: This is a picture stored as drawing instructions — paths, shapes and text with exact coordinates. Illustrator edits this kind; [[computer-graphics/19-curves-1|lesson 19]]'s Bézier B(t) is the curve inside every path.
3. **Resolution**: This is how many pixels an image has, usually stated as width × height or as pixels per inch (ppi) at a given print size. Doubling both dimensions quadruples the pixel count.
4. **Lossless / lossy**: This is whether compression discards information. Lossless (PNG, TIFF) can rebuild the exact pixels; lossy (JPEG) throws some away permanently for size.

## Terms used in graphics packages: files that travel
<!-- bite: 40cdbb3c-239f-486f-86e3-f332e9896f94 -->

5. **Native (working) format**: This is a program's own editable file — layers, paths and history intact. Photoshop's is PSD; Illustrator's is AI. Native files are masters for editing, not gifts for other people.
6. **Interchange format**: This is a format designed to be opened elsewhere: PDF for documents, SVG for web vectors, DXF for CAD drawings. Interchange trades editability for portability.
7. **Layer**: This is one transparent sheet in a stacked image. Editing a layer changes only that sheet — which is why layered masters are large (worked example 3) and why flattening is a one-way door.
8. **Colour depth**: This is bits stored per pixel — 8 for greyscale, 24 for RGB colour, 32 for RGBA with alpha. Bytes per pixel is colour depth divided by 8.

## Raster editors: Photoshop's job
<!-- bite: f00e0e37-bcab-426a-83c7-2727708f2219 -->

Photoshop works on raster images: photographs, scans, painted artwork, and every pixel-level correction (crop, exposure, retouch) an engineering report figure needs. Its native PSD keeps the image as layers — the photo, a correction layer, annotations — so the edit stays reversible until flattening.

The cost of raster is arithmetic, and it is exact:

## Worked example 1: costing a raster image
<!-- bite: d0e313c2-ae7d-4d57-b62d-92ee309d85fb -->

**Formula.** Uncompressed bytes $=$ width $\times$ height $\times$ (colour depth $/ 8$). Compression and mipmaps ([[computer-graphics/31-textures-and-sampling|lesson 31]]) change the stored size; this is the raw pixel store every format starts from.

**Knowns:** (a) $1000 \times 1000$ greyscale, $8$ bits/pixel. (b) $800 \times 600$ colour, $24$ bits/pixel ($3$ bytes). (c) $1920 \times 1080$ RGBA, $32$ bits/pixel ($4$ bytes).

**Unknowns:** bytes for each $= ?$

![Uncompressed raster memory. A 1000 by 1000 greyscale image at 1 byte per pixel is 1000000 bytes. An 800 by 600 colour image at 3 bytes per pixel is 1440000 bytes. A 1920 by 1080 RGBA image at 4 bytes per pixel is 8294400 bytes. Memory is width times height times bytes per pixel, before any compression](images/part2-adobe-raster-memory.svg)

## Worked example 1 continued: pixels times bytes
<!-- bite: d89b20ea-90ca-4a1c-8daa-de94f9a6db80 -->

**Put in the values.** (a) $1{,}000{,}000$ pixels $\times 1$ byte $= \mathbf{1{,}000{,}000}$ bytes.

(b) $800 \times 600 = 480{,}000$ pixels $\times 3$ bytes $= \mathbf{1{,}440{,}000}$ bytes.

(c) $1920 \times 1080 = 2{,}073{,}600$ pixels $\times 4$ bytes $= \mathbf{8{,}294{,}400}$ bytes ($\approx 8.3$ MB).

Three lessons in one multiplication. Memory grows with *area*, so doubling both dimensions quadruples the bill. Colour depth is a straight multiplier. And these are the *floors* a format compresses from: JPEG below buys its size by discarding, PNG by predicting — neither changes the pixel count the display must eventually hold ([[computer-graphics/31-textures-and-sampling|lesson 31]]'s texture costing is this same arithmetic, plus mipmaps).

## Vector editors: Illustrator's job
<!-- bite: dea8c447-310e-42b1-aed4-6e7d1056bbdf -->

Illustrator works on vector graphics: logos, diagrams, charts, letterheads — anything that must survive being printed at any size. A path is anchor points joined by curves, the Bézier machinery of [[computer-graphics/19-curves-1|lesson 19]]–[[computer-graphics/22-curves-4|lesson 22]] with handles you drag. The file stores the instructions, not the pixels.

## Worked example 2: the logo at ten times the size
<!-- bite: 3147b5be-53ec-4475-984c-248b11caf85a -->

**Formula.** Raster bytes scale with area: linear size $\times k$ means pixels $\times k^2$. Vector bytes are the instruction list, independent of display size.

**Knowns:** a raster logo stored at $200 \times 200$ colour pixels ($3$ bytes/pixel). Shown $10\times$ wider. A vector version of the same logo: suppose its path description is $200$ bytes (an assumption for scale, labelled as one).

**Unknowns:** raster bytes at stored size $= ?$; raster bytes if saved at the $10\times$ display size $= ?$; vector bytes at either size $= ?$

![Scaling a logo. A raster logo stored at 200 by 200 colour pixels is 120000 bytes. Displayed ten times bigger each pixel becomes a 10 by 10 block, and saving that display size as raster is 12000000 bytes, one hundred times more for ten times wider. A vector logo stores path commands such as centre and radius, a few hundred bytes at any display size, redrawn sharp at every size](images/part2-adobe-scaling.svg)

## Worked example 2 continued: blocks against instructions
<!-- bite: 291d0939-d7c9-418e-aca0-942398215c31 -->

**Put in the values.** Raster at $200 \times 200$: $40{,}000$ pixels $\times 3 = \mathbf{120{,}000}$ bytes. At $10\times$ wider ($2000 \times 2000$): $4{,}000{,}000$ pixels $\times 3 = \mathbf{12{,}000{,}000}$ bytes — **$100\times$ the bytes for $10\times$ the width**, because both dimensions grew.

And still blurry: those $12$ million bytes are $40{,}000$ real pixels each repeated into a $10 \times 10$ block. The vector file at either size: $\mathbf{200}$ bytes, redrawn from the path instructions at display resolution, sharp at both. That is the whole reason logos and diagrams live in Illustrator (or in SVG/PDF interchange) and photographs — which have no instructions to store — live in Photoshop.

## Page layout and PDF: InDesign and Acrobat's job
<!-- bite: 4e444441-12ac-46a1-abce-331c93c4d567 -->

InDesign lays out pages: text, vector diagrams and raster photos placed on a page with margins, styles and numbering — the report or manual an engineer submits. Its output is rarely the deliverable; the deliverable is **PDF**, produced for exchange and reading in Acrobat (or any PDF viewer, free). PDF is a container: one file can carry vector paths, raster images and text at their native resolutions, which is why it became the default way to send a finished document to a workshop, a client or an examiner — and why "send the PDF" and "send the editable master" are different gifts entirely.

For CAD drawings specifically, the workshop's interchange is usually **DXF** (the Drawing Exchange Format from the CAD world) rather than PDF: machine-readable geometry instead of a page picture. Same lesson as SVG below — pick the format by what the *receiver* must do with it.

## The format shelf
<!-- bite: e720a49a-aee7-4f56-b6d8-0de931fe8da1 -->

The formats an engineering student actually meets, grouped by what they store:

| Format | Stores | Typical job |
|---|---|---|
| **PNG** | Raster, lossless | Screen figures, screenshots, transparency; archival raster |
| **JPEG** | Raster, lossy | Photographs for reports and web — small, no transparency |
| **TIFF** | Raster, lossless (often) | Print and archive masters; large because lossless |
| **PSD** | Raster, layered (native) | Photoshop working file — editable master, never the send-out copy |
| **SVG** | Vector, XML text | Web logos/diagrams; human-readable, scales forever |
| **PDF** | Mixed page container | The send-out document: vectors + rasters + text, fixed layout |
| **DXF** | Vector CAD geometry | Drawings exchanged with CAD/CAM and workshops |

Choosing is worked, not memorised:

## Worked example 3: three files, three bills
<!-- bite: 207a978b-912c-45b2-b9c3-1a4d4f635609 -->

**Formula.** Raw raster bytes as in worked example 1; compressed size $=$ raw $/$ ratio, with the ratio *stated as the example's assumption* where used. Layered raw bytes $=$ layers $\times$ per-layer bytes.

**Knowns:** a $4000 \times 3000$ colour photo. Assume a JPEG store at $12{:}1$ (an assumption for arithmetic, not a product claim). A layered working file with $3$ full-size RGBA layers of the same dimensions.

**Unknowns:** raw photo bytes $= ?$; JPEG bytes at the assumed ratio $= ?$; layered raw bytes $= ?$

![Format choice costs, with stated assumptions. A 4000 by 3000 colour photo is 36000000 bytes uncompressed. At an assumed 12 to 1 JPEG ratio it is 3000000 bytes. A layered working file storing three full-size RGBA layers holds 144000000 bytes before compression: layers are editing power paid for in megabytes](images/part2-adobe-formats.svg)

## Worked example 3 continued: masters are expensive, send-outs are not
<!-- bite: dc698e3c-6d18-42bf-8338-2fd06fd40b00 -->

**Put in the values.** Raw photo: $4000 \times 3000 \times 3 = \mathbf{36{,}000{,}000}$ bytes. At the assumed $12{:}1$: $36{,}000{,}000 / 12 = \mathbf{3{,}000{,}000}$ bytes — the JPEG you attach to a report.

Layered model: one RGBA layer is $4000 \times 3000 \times 4 = 48{,}000{,}000$ bytes; three layers $= \mathbf{144{,}000{,}000}$ bytes raw, before PSD's own compression. That is the price of reversibility, and why the layered master stays on your disk while the flattened JPEG (or the PDF page containing it) travels.

The decision rule the three examples price out: **edit in native, send in interchange.** PSD/AI while you are still changing your mind; JPEG/PNG for the photo as-received; SVG/PDF/DXF for anything that must scale, print exactly, or be re-cut by someone else's machine.

## Choosing for engineering jobs
<!-- bite: 770fb912-8aca-4973-9dcf-fe380e3c0b82 -->

Four recurring asks, decided by receiver and reuse:

- **A figure for your report, read on screen:** PNG if it has sharp lines or transparency (screenshots, diagrams-as-raster), JPEG if it is a photograph.
- **A logo or diagram that must print at any size:** vector — SVG for the web, PDF for print, the AI master kept for edits.
- **A drawing for the workshop or a CAD-to-CAM handoff:** DXF (geometry the machine can cut) or PDF (geometry a human reads exactly) — present both beats either alone when unsure.
- **Your own editable master:** the native file (PSD/AI/InDesign package), kept privately; send the interchange export, never the only copy of the master.

## Common pitfalls
<!-- bite: 04f9befc-2aaa-4bb5-95a4-2d0f515f2caa -->

1. **Saving the only copy as JPEG.** Lossy compression discards pixels permanently; re-saving compounds it. Edit from the master, export copies — never overwrite the original with a compressed export.
2. **Sending a raster logo for large print.** Worked example 2: the pixels block out. If it must scale, it must be vector (or a raster stored at the largest needed size).
3. **Flattening the master to "tidy up".** Flattening merges layers irreversibly. Keep the layered file; flatten only an export copy.

## Common pitfalls: interchange
<!-- bite: 647fb1fd-155e-42c1-97d2-4b569fde46cf -->

4. **Emailing the native file as the deliverable.** PSD/AI/InDesign files demand the same program to open well; send PDF/SVG/DXF exports and keep masters.
5. **Upscaling a small raster and calling it high-resolution.** Interpolating a $200$-pixel image to $2000$ adds bytes, not detail (worked example 2's blocks). Resolution is information, not dimensions.
6. **Wrong format for transparency.** JPEG has no alpha channel; a logo on transparency must be PNG (raster) or SVG/PDF (vector).

## Limits: what packages cannot fix
<!-- bite: c2db443d-2454-4d85-b308-aa442e3a88fe -->

- **Native formats lock you to the program.** PSD/AI/InDesign masters are editable only where the package (or a compatible importer) lives; interchange exports are the insurance, taken before the subscription lapses, not after.
- **Lossy is forever.** JPEG's discarded detail cannot be un-discarded by any editor; archival masters belong in lossless stores (PNG/TIFF/native) even when send-outs are JPEG.
- **Vector is not magic for photographs.** Paths describe edges and flat fills well and continuous-tone detail badly; a photo traced as vectors either balloons or simplifies. Raster and vector are complements, which is why PDF carries both.

## Practice — independent tasks
<!-- bite: 7ea270b3-6192-463a-b734-8ac9f4baf78e -->

These need no Adobe installation: the arithmetic is the skill, and free viewers (your operating system's image viewer, a web browser for SVG/PDF) open the exports named.

1. **Cost two images on paper** — a $3000 \times 2000$ RGBA photo and a $1024 \times 1024$ greyscale scan. **Done when** the RGBA is $24{,}000{,}000$ bytes uncompressed and the grey scan is $1{,}048{,}576$ bytes, each shown as pixels × bytes-per-pixel.
2. **Pick and defend formats** — for (a) a workshop-cut logo plate, (b) a scanned signature for a form, (c) the editable master of a report, state the format for the *send-out* copy and the *master* copy, with one line of cost or scaling reasoning each. **Done when** (a) is vector (SVG/PDF/DXF by receiver), (b) is PNG (lossless), and (c) keeps the native file private with a PDF export sent.

Adobe's own applications need a licence/install to run; nothing above requires them. If a lab machine has equivalents (a free raster editor, a free vector editor), the same choices apply unchanged.

## Check your understanding
<!-- bite: 6c27bdd8-3dd1-4109-bf2f-06121a646e86 -->

Try each one before you open the answer.

1. <!-- q: mcq id="cda7433d" -->
   Which Adobe tool is the raster editor, and which the vector editor?

   - [ ] Illustrator raster, Photoshop vector
   - [x] Photoshop raster, Illustrator vector
   - [ ] InDesign raster, Acrobat vector

   <details><summary>Answer</summary>

   Photoshop edits pixels; Illustrator edits paths. InDesign lays out pages from both, and Acrobat reads/produces PDF.

   </details>

2. <!-- q: mcq id="91a38b42" -->
   A logo must print at billboard size. It exists only as a 200×200 raster. What is the honest fix?

   - [ ] Upscale it to 2000×2000 and save — now it is high-resolution
   - [x] Redraw it as vector paths (or obtain a vector original)
   - [ ] Save it as TIFF — lossless makes it sharp

   <details><summary>Answer</summary>

   Upscaling adds bytes, not detail: each source pixel becomes a 10×10 block. Vector paths redraw sharp at any size (worked example 2).

   </details>

3. <!-- q: gap id="2dedf116" answers="interchange;native|master" -->
   Fill in the gaps. You edit in the ___ format and send out the ___ format.

   <details><summary>Answer</summary>

   Native (working/master) for editing, interchange (PDF/SVG/DXF/JPEG/PNG export) for sending. The layered master stays private; receivers get exports they can open.

   </details>

4. <!-- q: mcq id="1c003e7b" -->
   Why can't JPEG hold a transparent logo background?

   - [x] JPEG has no alpha channel
   - [ ] JPEG is vector-only
   - [ ] JPEG files are always lossless

   <details><summary>Answer</summary>

   JPEG stores no transparency. Use PNG for a raster with alpha, or SVG/PDF for a vector original.

   </details>

5. <!-- q: open id="3137088b" -->
   A workshop needs your bracket drawing to cut metal, and your supervisor needs the same drawing in the report PDF. What do you send each, and why are they different files?

   <details><summary>Answer</summary>

   Workshop: DXF (or the CAD-native export its CAM accepts) — machine-readable geometry it can cut from. Supervisor/report: PDF — the fixed page picture with dimensions and title block as printed. Same geometry, two receivers, two formats: interchange follows the receiver's job.

   </details>

## Check your understanding: worked problems
<!-- bite: 59123dce-08ea-4b17-833a-9acaecf259f4 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="0f980ae7" answer="2359296" -->
   An uncompressed colour image is $1024 \times 768$ at $24$ bits per pixel. How many bytes?

   <details><summary>Answer</summary>

   Pixels $= 1024 \times 768 = 786432$; at $3$ bytes each: $786432 \times 3 = 2359296$ bytes.

   </details>

2. <!-- q: exact id="e4355d14" answer="25" -->
   A raster image is displayed $5\times$ wider and $5\times$ taller, and saved at that display size. By what factor do its raw bytes grow?

   <details><summary>Answer</summary>

   Both dimensions scale: pixels $\times 5 \times 5 = \mathbf{25}$. Area scaling, not width scaling — the gain worked example 2 priced at $100\times$ for $10\times$.

   </details>

3. <!-- q: exact id="ce246e2b" answer="72000000" -->
   A $6000 \times 4000$ RGB photo is stored uncompressed. How many bytes?

   <details><summary>Answer</summary>

   $6000 \times 4000 = 24000000$ pixels $\times 3$ bytes $= 72000000$ bytes ($72$ MB) before any compression.

   </details>

4. <!-- q: exact id="f05be8da" answer="1" -->
   A vector logo file is $4$ KB. It is printed $10\times$ wider. Its file size in bytes is now multiplied by what factor? (The file is unchanged; only the print grew.)

   <details><summary>Answer</summary>

   Factor **1**: the instructions are the same at every display size. The raster version of the same move costs $100\times$ the pixels (worked example 2).

   </details>

5. <!-- q: exact id="8086d082" answer="32000000" -->
   A layered file holds $2$ full-size RGBA layers of $2000 \times 2000$. What is their combined raw size in bytes, before the native format's own compression?

   <details><summary>Answer</summary>

   Per layer: $2000 \times 2000 \times 4 = 16000000$ bytes. Two layers: $32000000$ bytes — the layered-master bill of worked example 3, at half the size.

   </details>

## Before moving on
<!-- bite: df60da6f-9738-4a74-b3ef-d94e5cb3876e -->

You can now cost an image, explain the vector–raster scaling difference in bytes, and choose a format by receiver instead of habit — stating plainly that the Adobe applications themselves are licensed software, while every decision here is checkable on paper. **Next:** [[computer-graphics/40-maya|Maya]]. The same distinction returns in 3D: a scene stored as editable primitives and animation curves in Maya, exported as flat meshes and baked frames for a renderer or game.

## Related
<!-- bite: c141ed28-9609-4c1e-808a-fa2bfdcd3037 -->

- [[computer-graphics/19-curves-1|Curves 1]] — the Bézier paths inside every vector file
- [[computer-graphics/31-textures-and-sampling|Textures and Sampling]] — raster memory, mipmaps and compression in the GPU
- [[computer-graphics/26-geometry-and-meshes|Geometry and Meshes]] — the mesh a 3D export carries
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 517a4d55-ccb2-4340-9c1c-d71d7b033059 -->

**Level:** Intermediate. **Covers:** The Adobe tools used for engineering graphics and their file types — Photoshop (raster), Illustrator (vector), InDesign (layout) and Acrobat/PDF (interchange), with DXF for CAD handoff — in three worked examples (uncompressed raster memory at three sizes; a logo scaled $10\times$ as raster $100\times$ the bytes against a size-free vector; a photo and a layered master costed at a stated ratio), each pictured in `scripts/diagrams/cg_part2.py` (`adobe_raster_memory`, `adobe_scaling`, `adobe_formats`).

Planned from the SSG 511 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Written to the standard as a paper-and-viewer lesson: no Adobe installation is assumed, and product details are kept to roles and formats, with no prices or version claims.
