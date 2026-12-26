# Computer Graphics

## What computer graphics is

Computer graphics is the field of making a computer create, store, change and display pictures on a screen, using programming.

Underneath, a screen is just a grid of tiny dots called pixels. Every picture you’ve ever seen on a computer, whether a photo, a game, an app button or a 3D model, is the computer deciding which pixels to light up and in what colour. Computer graphics is the set of methods for making that decision correctly and quickly.

## What you'll be able to do

By the end you will be able to:
- explain how a screen shows a picture, and how much memory one screen's worth takes;
- draw lines, circles and filled shapes by hand, pixel by pixel, the way a computer does;
- cut away the parts of a drawing that fall outside a window;
- move, turn and resize shapes using matrices (grids of numbers);
- draw smooth curves from a handful of points;
- work out which objects in a 3D scene are hidden behind others;
- explain how games draw 3D worlds in real time, and how films get their lighting realistic.

## Where to start

The course has two parts. **Part 1 is classical computer graphics**: the methods for drawing lines, circles, filled shapes and curves on a screen, worked out by hand, one small step at a time from the screen itself. **Part 2 is modern computer graphics**: how today's games and films make 3D pictures on a graphics card. Modern graphics doesn't replace the classical methods; it is built on them, so **start with Part 1** if this subject is new to you.

If you're revising for the SSG 511 exam, Part 1 plus the three exam notes at the end cover the whole exam.

### Part 1: Classical computer graphics (start here)

Read Part 1 in order. Each lesson uses only what came before it, and ends by saying why the next one is needed:

- **The screen** (01–02): what a picture is made of.
- **Drawing shapes pixel by pixel** (03–10): lines in six parts, then circles, which reuse the line's midpoint test, then filling shapes in.
- **Vectors and matrices** (11–14): storing a shape's corners as vectors, then moving, turning and resizing whole shapes at once.
- **Clipping** (15–16): cutting away what a move pushed outside the window. Clipping 2 ends in 3D, which leads to 3D transformations (17).
- **Curves** (18–23): from cutting corners off a polygon to Bézier curves and B-splines, all built on the line formula.
- **Visible surfaces** (24): with many shapes in 3D, which ones are hidden.

1. [[computer-graphics/01-introduction-to-computer-graphics|01 — Introduction to Computer Graphics]]: what computer graphics is, why it is about interaction, and visual problem solving.
2. [[computer-graphics/02-graphics-systems-and-display-hardware|02 — Graphics Systems and Display Hardware]]: how a screen draws a picture line by line, and how much memory a picture needs.
3. [[computer-graphics/03-line-drawing-and-antialiasing-1|03 — Line Drawing and Antialiasing 1: Slopes and the DDA Algorithm]]: how a computer draws a straight line out of square pixels, the simplest way.
4. [[computer-graphics/04-line-drawing-and-antialiasing-2|04 — Line Drawing and Antialiasing 2: Where DDA Goes Wrong]]: why that simple way drifts off the line on big screens, and why it is slow.
5. [[computer-graphics/05-line-drawing-and-antialiasing-3|05 — Line Drawing and Antialiasing 3: Bresenham for Gentle Slopes]]: the same line drawn with whole numbers only, so nothing drifts.
6. [[computer-graphics/06-line-drawing-and-antialiasing-4|06 — Line Drawing and Antialiasing 4: Bresenham for Steep Slopes and Every Direction]]: the exam derivation, and one program for every line.
7. [[computer-graphics/07-line-drawing-and-antialiasing-5|07 — Line Drawing and Antialiasing 5: The Midpoint View and Drawing Shapes]]: the same algorithm seen another way, then polygons and dashed lines.
8. [[computer-graphics/08-line-drawing-and-antialiasing-6|08 — Line Drawing and Antialiasing 6: Antialiasing]]: making the staircase edges of lines look smooth.
- [[computer-graphics/checkpoint-1|Checkpoint 1: Screens and Lines]]: a 1-hour test on everything in lessons 01 to 08.
9. [[computer-graphics/09-circle-drawing|09 — Circle Drawing]]: drawing circles and ellipses on the pixel grid with whole numbers.
10. [[computer-graphics/10-polygon-filling|10 — Polygon Filling]]: colouring in the inside of a shape, row by row or by letting paint spread.
11. [[computer-graphics/11-vectors-in-graphics-1|11 — Vectors in Graphics 1: Points, Directions and w]]: what vectors hold in a picture, and the fourth number $w$ that keeps points and directions apart. Vectors themselves are maths: [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|maths Vectors 1]]–[[mathematics/04-linear-algebra/02-vectors/03-vectors-3|3]] come first.
12. [[computer-graphics/12-vectors-in-graphics-2|12 — Vectors in Graphics 2: Lerp, Rays and Triangles]]: the line formula at work: drawing part of a stroke, blending colours, aiming rays and filling triangles.
13. [[computer-graphics/13-vectors-in-graphics-3|13 — Vectors in Graphics 3: Lighting, Normals and the Camera]]: the dot product lights surfaces and culls hidden triangles; the cross product finds which way triangles and the camera face.
14. [[computer-graphics/14-2d-and-3d-transformations-1|14 — 2D and 3D Transformations 1: Matrices in 2D]]: moving, turning and resizing flat shapes with matrices.
15. [[computer-graphics/15-clipping-1|15 — Clipping 1: Region Codes and Cohen–Sutherland]]: cutting off the parts of a drawing that fall outside the window you're looking through.
16. [[computer-graphics/16-clipping-2|16 — Clipping 2: Cyrus–Beck and Liang–Barsky]]: finding the visible part of a line in one pass, as a range of $t$, and clipping in 3D and curves.
17. [[computer-graphics/17-2d-and-3d-transformations-2|17 — 2D and 3D Transformations 2: Matrices in 3D]]: the same in 3D, with three rotation axes and the feature-matching method.
- [[computer-graphics/checkpoint-2|Checkpoint 2: Circles, Clipping, Vectors and Transformations]]: a 1-hour test on everything in lessons 01 to 17.
18. [[computer-graphics/18-chaikins-algorithm|18 — Chaikin's Algorithm: Corner Cutting]]: turning a jagged polygon into a smooth curve by repeatedly cutting off every corner at the quarter and three-quarter marks.
19. [[computer-graphics/19-curves-1|19 — Curves 1: Bézier Curves from Straight Lines]]: how three points and the line formula, used three times, make a smooth curve.
20. [[computer-graphics/20-curves-2|20 — Curves 2: The Bézier Formula and Pascal's Triangle]]: turning those steps into one formula, and where its numbers come from.
21. [[computer-graphics/21-curves-3|21 — Curves 3: The Cubic Bézier: Velocity and End Conditions]]: the 4-point curve, how fast it moves, and control points from velocities.
22. [[computer-graphics/22-curves-4|22 — Curves 4: de Casteljau, Splitting and Drawing with Lines]]: how a computer actually draws a curve on the screen.
23. [[computer-graphics/23-curves-5|23 — Curves 5: B-splines and Other Curve Families]]: long curves with local control, and curves that pass through every point.
24. [[computer-graphics/24-visible-surface-detection|24 — Visible Surface Detection]]: working out which objects are in front, so hidden ones aren't drawn.
- [[computer-graphics/checkpoint-3|Checkpoint 3: Curves and Visible Surfaces]]: a 1-hour test on all of Part 1, lessons 01 to 24.

### Part 2: Modern computer graphics

Read Part 2 in order too. 25 gives the map: the two ways to draw a 3D scene. 26 is what the scene is made of, carrying on from the curves in Part 1. 27 to 31 are the steps a graphics card goes through, one per lesson: place the corners, fill the triangles, light them, texture them, then run it all on the card. 32 is the other way to draw, following light, and 33 makes everything move.

25. [[computer-graphics/25-how-rendering-works|25 — How Rendering Works]]: the two ways to turn a 3D scene into a flat picture, and the one equation both are trying to solve.
26. [[computer-graphics/26-geometry-and-meshes|26 — Geometry and Meshes]]: how 3D shapes are stored as many small triangles, and other ways to describe them.
27. [[computer-graphics/27-procedural-modelling|27 — Procedural Modelling]]: building shapes, terrain and motion from rules and noise instead of by hand.
28. [[computer-graphics/28-the-transform-pipeline|28 — The Transform Pipeline]]: the steps that carry a 3D object from where it sits in the world to a spot on your screen.
29. [[computer-graphics/29-rasterisation|29 — Rasterisation]]: how a graphics card fills in triangles pixel by pixel, and keeps track of what's in front.
30. [[computer-graphics/30-shading-and-lighting|30 — Shading and Lighting]]: how light and materials decide each pixel's colour, so metal looks like metal and wood like wood.
31. [[computer-graphics/31-textures-and-sampling|31 — Textures and Sampling]]: wrapping images around 3D shapes, and keeping them sharp but not shimmering.
32. [[computer-graphics/32-the-gpu-graphics-pipeline|32 — The GPU Graphics Pipeline]]: how a graphics card is programmed, and which tools to learn it with.
33. [[computer-graphics/33-ray-tracing-and-path-tracing|33 — Ray Tracing and Path Tracing]]: following rays of light around a scene, the way films get realistic lighting.
34. [[computer-graphics/34-animation-and-simulation|34 — Animation and Simulation]]: making things move: turning smoothly, bending characters, and simple physics.
- [[computer-graphics/checkpoint-4|Checkpoint 4: Modern Computer Graphics]]: a 1-hour test on everything in Part 2, lessons 25 to 34.

### Graphics packages

35. [[computer-graphics/39-adobe-graphics-packages|39 — Adobe Graphics Packages]]: the Adobe tools used for engineering graphics and their file types.
36. [[computer-graphics/40-maya|40 — Maya]]: 3D modelling and animation in Autodesk Maya.

### Exam support (SSG 511)

37. [[computer-graphics/37-ssg-511-question-bank|37 — SSG 511 Question Bank]]: the exam paper and every assignment question, without answers, each pointing to the note that teaches it.
38. [[computer-graphics/38-comsol-ink-jet-breakup|38 — COMSOL: Modelling Ink Jet Breakup]]: the model answer to exam question 3. It's about fluids, not graphics, so skip it unless you need it.
39. [[computer-graphics/41-ssg-511-formula-sheet|41 — SSG 511 Formula Sheet]]: every Part 1 formula on one page.

### Animation and graphics programming

40. [[computer-graphics/42-what-animation-is|42 — What Animation Is]]: the definition and history of animation, and the 12 principles. *Coming soon.*
41. [[computer-graphics/43-storyboarding-and-concept-development|43 — Storyboarding and Concept Development]]: planning an animation before making it. *Coming soon.*
42. [[computer-graphics/44-keyframes-and-motion-capture|44 — Keyframes and Motion Capture]]: keyframe animation and motion capture. *Coming soon.*
43. [[computer-graphics/45-physics-simulation|45 — Physics Simulation]]: simulating water, hair and other dynamics. *Coming soon.*
44. [[computer-graphics/46-character-modelling-and-animation|46 — Character Modelling and Animation]]: building a character and making it move. *Coming soon.*
45. [[computer-graphics/47-data-visualisation-and-animation|47 — Data Visualisation and Animation]]: animating data so it tells a story. *Coming soon.*
46. [[computer-graphics/48-graphics-api-programming|48 — Graphics API Programming]]: drawing a coloured sign with OpenGL from Python, with the same calls in C++, and turning stresses into colours.
47. [[computer-graphics/49-object-oriented-graphics-apis|49 — Object-Oriented Graphics APIs]]: a car park built from classes: one mesh shared by many cars, wheels that follow their car, a renderer that can be swapped, and a solid part made from code.


## Practice

- [[computer-graphics/35-practice-exercises|35 — Practice Exercises]]: twelve exercises, from colouring a shape by hand to writing a small program that draws a picture.
- [[computer-graphics/36-practice-exercises-solutions|36 — Solutions]]: worked answers. Try first.
- [[computer-graphics/37-ssg-511-question-bank|37 — SSG 511 Question Bank]]: Part 1's practice. Notes 03, 06, 16 and 22 have small programs to check your answers.
- [[build-your-own-shit/22-your-own-ray-tracer|Build your own ray tracer]]: a step-by-step project. You write a program that draws a 3D scene with realistic light, from scratch.

## Test yourself

- [[computer-graphics/question-bank|Computer Graphics Question Bank]]: the SSG 511 assignment and supplementary questions solved, plus new ones for each topic. No timer, no points.
- **Checkpoint exams**: 1-hour papers after lessons 08, 17, 24 and 34, each covering everything so far. Each sits in the lesson list above at the end of its lessons: [[computer-graphics/checkpoint-1|Checkpoint 1]], [[computer-graphics/checkpoint-2|Checkpoint 2]], [[computer-graphics/checkpoint-3|Checkpoint 3]] and [[computer-graphics/checkpoint-4|Checkpoint 4]].

The 5 mock exams (three real papers and two of our own) are on the course page, [[old-unilag-systems-engineering/500l/ssg-511-computer-graphics|SSG 511 Computer Graphics]], because they follow that course's paper.

Three more, on procedural modelling and animation, are on the page of [[old-unilag-systems-engineering/500l/ssg-529-systems-animation|SSG 529 Systems Animation]].

## Key ideas to remember

Once you've read the notes, these are the points worth keeping. Each links to where it's explained.

1. **Drawing a line is a choice between two pixels at every step:** which one is closer to the true line? A computer answers that using only whole numbers, which is fast. → [[computer-graphics/05-line-drawing-and-antialiasing-3|05]]
2. **Always step along the longer direction of a line,** or it comes out with gaps. → [[computer-graphics/03-line-drawing-and-antialiasing-1|03]]
3. **A tiny error that is never corrected keeps growing.** DDA rounds its step to a few digits: on an 8-pixel line nobody can see it, but across a 4K screen the line ends 5 pixels off. → [[computer-graphics/04-line-drawing-and-antialiasing-2|04]]
4. **Subtract to find the journey, add to apply it.** B − A is how far and which way; A + t(B − A) is where you are after a fraction t of the trip. Lines, animation, colour blends and rays are all this one formula. → [[mathematics/04-linear-algebra/02-vectors/02-vectors-2|maths Vectors 2]], [[computer-graphics/12-vectors-in-graphics-2|12]]
5. **Moving a shape can't be done by multiplying with a 2 × 2 grid.** That's why graphics adds an extra coordinate, so moving, turning and resizing all become one multiplication. → [[computer-graphics/14-2d-and-3d-transformations-1|14]]
6. **In clipping, a "maybe" isn't a "yes".** When a line's codes don't rule it out, you still have to cut it and check again. → [[computer-graphics/15-clipping-1|15]]
7. **A Bézier curve is the line formula used on lines of lines.** Find a point on each control-polygon line, then a point between those, all at the same t. It bends because the helper points move in different directions. → [[computer-graphics/19-curves-1|19]]
8. **A smooth curve can be split in half at any point** using a simple averaging trick, which is how computers draw curves. → [[computer-graphics/22-curves-4|22]]
9. **There are two ways to draw a 3D scene.** Fill in triangles one at a time (fast; used by games), or follow rays of light (slow but realistic; used by films). → [[computer-graphics/25-how-rendering-works|25]]
10. **The depth buffer won because it needs no sorting.** Each pixel remembers how far away its colour came from, and a nearer object simply replaces it. → [[computer-graphics/29-rasterisation|29]]
11. **Do lighting maths before converting colours for the screen,** or the picture comes out too dark with washed-out highlights. → [[computer-graphics/30-shading-and-lighting|30]]
12. **To find out what's slowing a game down, lower the resolution.** If it doesn't get faster, the graphics card isn't the problem. → [[computer-graphics/32-the-gpu-graphics-pipeline|32]]
13. **Move physics forward in fixed steps,** not "however long the last frame took", or the simulation behaves differently on fast and slow machines. → [[computer-graphics/34-animation-and-simulation|34]]

## Where to go next

- **[*Ray Tracing in One Weekend*](https://raytracing.github.io)**: free, short, and you finish with a real picture made by your own program. The best first project in graphics.
- **[LearnOpenGL](https://learnopengl.com)**: free lessons on drawing 3D scenes with a graphics card.
- **[Shadertoy](https://shadertoy.com)**: write a small program in your browser and see the picture change instantly.
- **Books:** *Fundamentals of Computer Graphics* (Marschner and Shirley) for the basics. After that, *Physically Based Rendering* (Pharr, Jakob and Humphreys), which is free online.

## Related

- [[gpu-and-parallel-computing/index|GPU and Parallel Computing]]: graphics cards were invented for this work.
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical Methods]]: the maths behind curves and light calculations.
- [[machine-learning/09-computer-vision/index|Computer Vision]]: the reverse problem, getting a scene back from a picture.

---

## About this course

- **Size:** 35 notes, about 54,000 words, including practice, solutions, a question bank and a formula sheet.
- **History:** Part 2 (modern 3D, notes 22–31, with practice notes 32–33) was written in August 2026. Part 1 (drawing on the screen, notes 01–21) and the exam notes (33–35) were added in November 2026 from the SSG 511 course notes, and the notes were renumbered so the beginner part comes first. Later in November 2026 the one line drawing note was split into six parts (03–08), with more pictures, and the notes after it moved up by five. Then, still in November 2026, vectors were added in three parts (11–13) from a study conversation on vectors and Bézier curves, and the one curves note was split into five parts (16–20), with the conversation's step-by-step Bézier explanation as Curves 1 and 2; the notes after it moved up by seven. Finally, Chaikin's corner-cutting algorithm was promoted to its own lesson (note 15) right before Bézier curves to match the lecture sequence, moving notes 15–35 up by one. On 2026-12-01 the lessons were put in strict building order, so that no lesson uses an idea before it is taught: vectors and 2D transformations (now 11–14) come before clipping (now 15–16), because Clipping 2 uses the dot product and the line formula; meshes (now 26) open Part 2 right after the rendering overview; and every Part 2 lesson now ends with a hand-off to the next. The lesson text was not changed.
- **Not covered yet:** colour science in depth, smoke and fog, light passing through skin, generating content procedurally, VR and AR, video compression, and drawing text and fonts.
