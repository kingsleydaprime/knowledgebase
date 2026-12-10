---
id: 68bdbdcd-a06f-4df1-8217-bfc69417e830
kind: guide
---

# SSG 511: Computer Graphics

**This page lists every topic in SSG 511's course outline, and each topic links to the lesson that teaches it.**

Below the list, each topic has its own section: the sub-topics it is made of, each linked straight to the part of the lesson that teaches it, and the past exam questions on it with worked answers.

- **Level:** 500 Level, first semester
- **Units:** 2
- **Status:** Compulsory

## Topics

1. [[computer-graphics/01-introduction-to-computer-graphics|The graphics process]]
2. [[computer-graphics/03-line-drawing-and-antialiasing-1|Line drawing]]
3. [[computer-graphics/11-vectors-in-graphics-1|Homogeneous coordinates]]
4. [[computer-graphics/14-2d-and-3d-transformations-1|Projective geometry]]
5. [[computer-graphics/25-how-rendering-works|Rendering]]
6. [[computer-graphics/26-geometry-and-meshes|Object modelling]]
7. [[computer-graphics/26-geometry-and-meshes|Polyhedral representations]]
8. [[computer-graphics/26-geometry-and-meshes|Surface modelling]]
9. [[computer-graphics/27-procedural-modelling|Procedural modelling]]
10. [[computer-graphics/28-the-transform-pipeline|Projective transformations]]
11. [[computer-graphics/30-shading-and-lighting|Reflectance models]]
12. [[computer-graphics/31-textures-and-sampling|Texture mapping]]
13. [[computer-graphics/38-comsol-ink-jet-breakup|Visualisation and simulation of engineering systems]]
14. [[computer-graphics/38-comsol-ink-jet-breakup|COMSOL Multiphysics]]
15. [[computer-graphics/39-adobe-graphics-packages|Adobe packages]]
16. [[engineering-design-and-prototyping/20-cad-and-simulation|3D solid modelling and design]]
17. [[engineering-design-and-prototyping/20-cad-and-simulation|Numerical simulation in engineering design]]
18. [[engineering-design-and-prototyping/21-cad-packages|Autodesk packages]]
19. [[finite-element-method/09-nastran|NASTRAN]]

## The graphics process

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[computer-graphics/01-introduction-to-computer-graphics#What computer graphics is|What computer graphics is]]** *(asked in past papers)*: Computer graphics is making and changing pictures with a computer, and working with the computer through those pictures.
- **[[computer-graphics/01-introduction-to-computer-graphics#Command based computing and interactive computing|Command-based and interactive computing]]**: In command-based computing you type instructions; in interactive computing you act on pictures and see the result straight away.
- **[[computer-graphics/01-introduction-to-computer-graphics#Five areas of improvement in GUI operations|The GUI and where it can improve]]**: A graphical user interface lets you work through windows, icons and pointing, and the notes list five ways it can still get better.
- **[[computer-graphics/01-introduction-to-computer-graphics#Applications|Applications]]** *(asked in past papers)*: Graphics is used in design, films and games, medicine, science and training.
- **[[computer-graphics/02-graphics-systems-and-display-hardware#Raster scan vs random scan|Display hardware: raster and random scan]]**: A raster screen draws every pixel row by row; a random-scan screen draws only the lines of the picture.
- **[[computer-graphics/02-graphics-systems-and-display-hardware#Double buffering and tearing|Refresh rate and double buffering]]**: The screen redraws many times a second, and drawing into a hidden second buffer stops a half-drawn picture from showing.

Past questions, with worked answers:

- [[computer-graphics/question-bank#Computer graphics and its applications (SSG 511 Assignment B-11(a))|Assignment B-11(a): computer graphics and its applications]]

Practice questions written from the lessons, with worked answers:

- [[computer-graphics/question-bank#A frame buffer at full HD|A frame buffer at full HD]]

Quick checks at the end of each lesson: [[computer-graphics/01-introduction-to-computer-graphics#Check your understanding|Introduction to Computer Graphics]], [[computer-graphics/02-graphics-systems-and-display-hardware#Check your understanding|Graphics Systems and Display Hardware]].

## Line drawing

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[computer-graphics/03-line-drawing-and-antialiasing-1#Why line and curve algorithms matter|Why line algorithms matter]]** *(asked in past papers)*: Every shape on a screen is drawn from lines and curves, so they must be fast and accurate.
- **[[computer-graphics/03-line-drawing-and-antialiasing-1#Three types of slope|The three types of slope]]** *(asked in past papers)*: Gentle ($|m| < 1$), steep ($|m| > 1$) and exactly 45° lines are stepped differently.
- **[[computer-graphics/03-line-drawing-and-antialiasing-1#DDA: the basis is approximation|DDA]]** *(asked in past papers)*: DDA steps along the longer direction and adds the slope each step, rounding to the nearest pixel.
- **[[computer-graphics/04-line-drawing-and-antialiasing-2#Disadvantage 1: cumulative rounding error|DDA's disadvantages]]** *(asked in past papers)*: DDA uses floating point, so rounding errors add up and it is slower than an integer method.
- **[[computer-graphics/05-line-drawing-and-antialiasing-3#Deriving Bresenham for 0 < m < 1: the six steps|Bresenham for 0 < m < 1]]** *(asked in past papers)*: Bresenham picks between two pixels using an integer decision parameter, with no rounding.
- **[[computer-graphics/06-line-drawing-and-antialiasing-4#Deriving Bresenham for m > 1: the same six steps|Bresenham for m > 1]]** *(asked in past papers)*: For steep lines x and y swap roles: step in y and decide in x.
- **[[computer-graphics/06-line-drawing-and-antialiasing-4#Writing it in the exam|Writing Bresenham in the exam]]** *(asked in past papers)*: How to lay out the derivation and the table so every mark is visible.
- **[[computer-graphics/07-line-drawing-and-antialiasing-5#DDA vs Bresenham vs midpoint|DDA, Bresenham and midpoint compared]]** *(asked in past papers)*: The midpoint method gives the same pixels as Bresenham; DDA needs floating point.
- **[[computer-graphics/07-line-drawing-and-antialiasing-5#Dashed (styled) lines|Dashed lines]]** *(asked in past papers)*: A dash pattern is a mask that turns pixels on and off as the line is stepped.
- **[[computer-graphics/08-line-drawing-and-antialiasing-6#Antialiasing|Antialiasing]]** *(asked in past papers)*: Antialiasing shades edge pixels partly, so lines look smooth instead of jagged.
- **[[computer-graphics/09-circle-drawing#3. The midpoint circle algorithm|Circle drawing]]** *(asked in past papers)*: The midpoint circle algorithm draws one eighth of the circle and mirrors it eight ways.
- **[[computer-graphics/10-polygon-filling#2. The scan-line algorithm|Polygon filling]]** *(asked in past papers)*: Scan-line fill colours between edge crossings row by row; flood and boundary fill spread from a seed pixel.
- **[[computer-graphics/15-clipping-1#3. Cohen–Sutherland|Clipping: Cohen–Sutherland]]** *(asked in past papers)*: Each end point gets a four-bit region code; the codes accept or reject most lines before any intersection is worked out.
- **[[computer-graphics/16-clipping-2#2. Liang–Barsky|Clipping: Liang–Barsky]]** *(asked in past papers)*: Liang–Barsky clips using the line's parametric form, finding where it enters and leaves the window.

Past questions, with worked answers:

- [[computer-graphics/mock-exam-1#(a) Why line algorithms matter, and why Bresenham|2025/26 exam Q1(a): why line algorithms matter, and why Bresenham]]
- [[computer-graphics/mock-exam-1#(b) Bresenham for slopes greater than one|2025/26 exam Q1(b): Bresenham for slopes greater than one]]
- [[computer-graphics/mock-exam-1#(a) Cohen–Sutherland|2025/26 exam Q5(a): Cohen–Sutherland]]
- [[computer-graphics/mock-exam-1#(b) Five lines against a window|2025/26 exam Q5(b): five lines against a window]]
- [[computer-graphics/mock-exam-1#Question 6|2025/26 exam Q6: a Bresenham program]]
- [[computer-graphics/question-bank#Programming tasks (SSG 511 Assignment A-1 to A-5)|Assignment A-1 to A-5: programming tasks]]
- [[computer-graphics/question-bank#DDA and Bresenham by hand, (20,10) to (30,18) (SSG 511 Assignment A-6)|Assignment A-6: DDA and Bresenham by hand]]
- [[computer-graphics/question-bank#The cross (SSG 511 Assignment A-7)|Assignment A-7: the cross]]
- [[computer-graphics/question-bank#A hexagon (SSG 511 Assignment A-8)|Assignment A-8: a hexagon]]
- [[computer-graphics/question-bank#A dashed rectangle (SSG 511 Assignment A-9)|Assignment A-9: a dashed rectangle]]
- [[computer-graphics/question-bank#The two axes swapped (SSG 511 Assignment B-11(b))|Assignment B-11(b): the two axes swapped]]
- [[computer-graphics/question-bank#Clipping algorithms (SSG 511 Assignment B-7, parts 1 to 4)|Assignment B-7: clipping algorithms]]
- [[computer-graphics/question-bank#Two lines against a window (SSG 511 Assignment B-7, part 5)|Assignment B-7 part 5: two lines against a window]]
- [[computer-graphics/question-bank#Antialiasing (SSG 511 Supplementary 1)|Supplementary 1: antialiasing]]
- [[computer-graphics/question-bank#How much work DDA and Bresenham do (SSG 511 Supplementary 3)|Supplementary 3: how much work DDA and Bresenham do]]

Practice questions written from the lessons, with worked answers:

- [[computer-graphics/question-bank#A midpoint circle of radius 7|A midpoint circle of radius 7]]
- [[computer-graphics/question-bank#Flood fill and boundary fill|Flood fill and boundary fill]]

Quick checks at the end of each lesson: [[computer-graphics/03-line-drawing-and-antialiasing-1#Check your understanding|Line Drawing and Antialiasing 1: Slopes and the DDA Algorithm]], [[computer-graphics/04-line-drawing-and-antialiasing-2#Check your understanding|Line Drawing and Antialiasing 2: Where DDA Goes Wrong]], [[computer-graphics/05-line-drawing-and-antialiasing-3#Check your understanding|Line Drawing and Antialiasing 3: Bresenham for Gentle Slopes]], [[computer-graphics/06-line-drawing-and-antialiasing-4#Check your understanding|Line Drawing and Antialiasing 4: Bresenham for Steep Slopes and Every Direction]], [[computer-graphics/07-line-drawing-and-antialiasing-5#Check your understanding|Line Drawing and Antialiasing 5: The Midpoint View and Drawing Shapes]], [[computer-graphics/08-line-drawing-and-antialiasing-6#Check your understanding|Line Drawing and Antialiasing 6: Antialiasing]], [[computer-graphics/09-circle-drawing#Check your understanding|Circle Drawing]], [[computer-graphics/10-polygon-filling#Check your understanding|Polygon Filling]], [[computer-graphics/15-clipping-1#Check your understanding|Clipping 1: Region Codes and Cohen–Sutherland]], [[computer-graphics/16-clipping-2#Check your understanding|Clipping 2: Cyrus–Beck and Liang–Barsky]].

## Homogeneous coordinates

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[computer-graphics/14-2d-and-3d-transformations-1#1. Why homogeneous coordinates|Why homogeneous coordinates]]** *(asked in past papers)*: Adding one extra coordinate lets translation be a matrix multiplication like the others.
- **[[computer-graphics/11-vectors-in-graphics-1#Points and directions in the computer: w|Points and directions: w]]** *(asked in past papers)*: A point has w = 1 and moves when translated; a direction has w = 0 and does not.
- **[[computer-graphics/17-2d-and-3d-transformations-2#Homogeneous coordinates in 3D|Homogeneous coordinates in 3D]]** *(asked in past papers)*: A 3D point (x, y, z) becomes (x, y, z, 1), so 4 × 4 matrices can move it.
- **[[computer-graphics/12-vectors-in-graphics-2#Rays: the line formula, aimed|Lerp and rays]]**: A ray is a start point plus a direction times t, the same line formula used for blending.
- **[[computer-graphics/13-vectors-in-graphics-3#Back-face culling|Normals, lighting and back-face culling]]**: The cross product gives a surface's normal, which says how lit it is and whether it faces the camera.

Past questions, with worked answers:

- [[computer-graphics/question-bank#Homogeneous coordinates in 3D (SSG 511 Assignment B-4, parts (i) and (ii))|Assignment B-4: homogeneous coordinates in 3D]]

Practice questions written from the lessons, with worked answers:

- [[computer-graphics/question-bank#A triangle's normal and its lighting|A triangle's normal and its lighting]]

Quick checks at the end of each lesson: [[computer-graphics/14-2d-and-3d-transformations-1#Check your understanding|2D and 3D Transformations 1: Matrices in 2D]], [[computer-graphics/11-vectors-in-graphics-1#Check your understanding|Vectors in Graphics 1: Points, Directions and w]], [[computer-graphics/17-2d-and-3d-transformations-2#Check your understanding|2D and 3D Transformations 2: Matrices in 3D]], [[computer-graphics/12-vectors-in-graphics-2#Check your understanding|Vectors in Graphics 2: Lerp, Rays and Triangles]], [[computer-graphics/13-vectors-in-graphics-3#Check your understanding|Vectors in Graphics 3: Lighting, Normals and the Camera]].

## Projective geometry

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[computer-graphics/14-2d-and-3d-transformations-1#2. The 2D matrices (column-vector convention)|The 2D transformation matrices]]** *(asked in past papers)*: Translation, scaling, rotation, shear and reflection are each one 3 × 3 matrix.
- **[[computer-graphics/14-2d-and-3d-transformations-1#Shear, reflection and the row-vector form|Row-vector and column-vector forms]]** *(asked in past papers)*: The same transformation is written transposed when points are rows instead of columns, so decide the convention first.
- **[[computer-graphics/14-2d-and-3d-transformations-1#3. Recognising a matrix by its pattern|Recognising a matrix by its pattern]]** *(asked in past papers)*: Where the numbers sit in a matrix tells you whether it rotates, scales, shears or translates.
- **[[computer-graphics/14-2d-and-3d-transformations-1#4. Composing transformations|Composing transformations]]** *(asked in past papers)*: Several transformations are joined by multiplying their matrices, and the order matters.
- **[[computer-graphics/17-2d-and-3d-transformations-2#1. 3D transformations (4 × 4)|3D transformations]]** *(asked in past papers)*: In 3D every transformation is a 4 × 4 matrix.
- **[[computer-graphics/17-2d-and-3d-transformations-2#Worked: rotation about an arbitrary axis|Rotation about an arbitrary axis]]**: Move the axis to the origin, line it up with a main axis, rotate, then undo the first moves.
- **[[computer-graphics/17-2d-and-3d-transformations-2#2. The "make these features end up there" method|Making features end up where you want]]** *(asked in past papers)*: To move a shape so given points land in given places, build the matrix from where each feature must go.

Past questions, with worked answers:

- [[computer-graphics/mock-exam-1#(a) The first matrix|2025/26 exam Q2(a): the first matrix]]
- [[computer-graphics/mock-exam-1#(b) The second matrix|2025/26 exam Q2(b): the second matrix]]
- [[computer-graphics/mock-exam-1#(c) The third matrix|2025/26 exam Q2(c): the third matrix]]
- [[computer-graphics/mock-exam-1#Question 4|2025/26 exam Q4: moving and resizing a cone]]
- [[computer-graphics/question-bank#A square under two matrices (SSG 511 Assignment B-1)|Assignment B-1: a square under two matrices]]
- [[computer-graphics/question-bank#A triangle under column-vector matrices (SSG 511 Assignment B-3)|Assignment B-3: a triangle under column-vector matrices]]

Quick checks at the end of each lesson: [[computer-graphics/14-2d-and-3d-transformations-1#Check your understanding|2D and 3D Transformations 1: Matrices in 2D]], [[computer-graphics/17-2d-and-3d-transformations-2#Check your understanding|2D and 3D Transformations 2: Matrices in 3D]].

## Rendering

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[computer-graphics/25-how-rendering-works#Rasterisation — loop over geometry|Rasterisation]]**: Rasterisation goes through each triangle and fills the pixels it covers.
- **[[computer-graphics/25-how-rendering-works#Ray tracing — loop over pixels|Ray tracing]]**: Ray tracing sends a ray through each pixel and finds what it hits.
- **[[computer-graphics/25-how-rendering-works#The rendering equation|The rendering equation]]**: The light leaving a point is the light it gives off plus all the light it reflects from every direction.
- **[[computer-graphics/25-how-rendering-works#The real-time pipeline|The real-time pipeline]]**: Games run vertex processing, rasterisation and pixel shading on the GPU many times a second.
- **[[computer-graphics/24-visible-surface-detection#2. The depth-buffer (z-buffer) method|The depth buffer (z-buffer)]]** *(asked in past papers)*: The depth buffer keeps the nearest depth at each pixel, so only the closest surface is drawn.
- **[[computer-graphics/24-visible-surface-detection#3. Back-face detection|Back-face detection]]**: Faces pointing away from the camera are skipped before drawing.

Practice questions written from the lessons, with worked answers:

- [[computer-graphics/question-bank#A depth buffer in the OpenGL convention|A depth buffer in the OpenGL convention]]

Quick checks at the end of each lesson: [[computer-graphics/25-how-rendering-works#Check your understanding|How Rendering Works]], [[computer-graphics/24-visible-surface-detection#Check your understanding|Visible Surface Detection]].

## Object modelling

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[computer-graphics/26-geometry-and-meshes#Meshes|Meshes]]**: Most 3D objects are stored as a mesh: vertices joined into triangles.
- **[[computer-graphics/26-geometry-and-meshes#A vertex is a bundle of attributes|A vertex is a bundle of attributes]]**: Each vertex carries its position plus a normal, texture coordinates and sometimes a colour.
- **[[computer-graphics/26-geometry-and-meshes#Point clouds and volumes|Point clouds and volumes]]**: Scanned objects often come as loose points or as a 3D grid of values instead of a mesh.
- **[[computer-graphics/26-geometry-and-meshes#Level of detail and simplification|Level of detail]]**: Far-away objects are drawn with simpler meshes to save work.

Quick checks at the end of each lesson: [[computer-graphics/26-geometry-and-meshes#Check your understanding|Geometry and Meshes]].

## Polyhedral representations

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[computer-graphics/26-geometry-and-meshes#Meshes|Polygon meshes]]**: A polyhedron is stored as vertices, edges and faces.
- **[[computer-graphics/26-geometry-and-meshes#Querying topology: half-edge structures|Half-edge structures]]**: A half-edge structure stores each edge twice, once per face, so neighbours can be found quickly.
- **[[computer-graphics/26-geometry-and-meshes#Mesh processing|Mesh processing]]**: Meshes are smoothed, simplified and repaired before use.

Quick checks at the end of each lesson: [[computer-graphics/26-geometry-and-meshes#Check your understanding|Geometry and Meshes]].

## Surface modelling

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[computer-graphics/19-curves-1#What Bézier curves are|Bézier curves]]** *(asked in past papers)*: A Bézier curve is pulled toward its control points and built from repeated straight-line blends.
- **[[computer-graphics/20-curves-2#4. Bézier curves|The Bézier formula]]** *(asked in past papers)*: The weights on the control points come from Pascal's triangle and always add up to 1.
- **[[computer-graphics/21-curves-3#The cubic Bézier in detail|The cubic Bézier and its velocity]]** *(asked in past papers)*: A cubic Bézier has four control points, and its end slopes are set by the inner two.
- **[[computer-graphics/22-curves-4#Splitting a Bézier curve with de Casteljau|de Casteljau and splitting a curve]]** *(asked in past papers)*: de Casteljau finds a point on the curve by repeated blending, and the same steps split it into two halves.
- **[[computer-graphics/22-curves-4#8. Drawing a curve with straight lines|Drawing a curve with straight lines]]** *(asked in past papers)*: A curve is drawn as many short lines, more of them where it bends.
- **[[computer-graphics/23-curves-5#6. B-spline curves|B-splines and NURBS]]**: B-splines join many low-degree pieces smoothly; NURBS add a weight to each control point.
- **[[computer-graphics/26-geometry-and-meshes#Curves and surfaces|Surfaces from curves]]**: Surfaces are built the same way as curves, with a grid of control points instead of a row.
- **[[computer-graphics/26-geometry-and-meshes#NURBS and subdivision surfaces|NURBS and subdivision surfaces]]**: Design tools use NURBS surfaces; films and games use subdivision, which smooths a mesh by cutting it repeatedly.
- **[[computer-graphics/26-geometry-and-meshes#Implicit surfaces|Implicit surfaces]]**: An implicit surface is every point where a function equals zero, such as a sphere's equation.

Past questions, with worked answers:

- [[computer-graphics/mock-exam-1#(c)(i) The particle: equations and control points|2025/26 exam Q1(c)(i): the particle, its equations and control points]]
- [[computer-graphics/mock-exam-1#(c)(ii) The position at t = ½|2025/26 exam Q1(c)(ii): the position at t = ½]]
- [[computer-graphics/mock-exam-1#(c)(iii) The first half as a Bézier curve|2025/26 exam Q1(c)(iii): the first half as a Bézier curve]]
- [[computer-graphics/question-bank#A particle in 3D (SSG 511 Assignment B-8)|Assignment B-8: a particle in 3D]]
- [[computer-graphics/question-bank#de Casteljau by hand (SSG 511 Assignment B-9)|Assignment B-9: de Casteljau by hand]]
- [[computer-graphics/question-bank#A particle that turns back (SSG 511 Assignment B-10)|Assignment B-10: a particle that turns back]]
- [[computer-graphics/question-bank#A curve through two points with given slopes (SSG 511 Supplementary 6)|Supplementary 6: a curve through two points with given slopes]]
- [[computer-graphics/question-bank#Distance from a point to a segment, and drawing a curve with lines (SSG 511 Supplementary 4 and 5)|Supplementary 4 and 5: distance to a segment, drawing a curve with lines]]

Quick checks at the end of each lesson: [[computer-graphics/19-curves-1#Check your understanding|Curves 1: Bézier Curves from Straight Lines]], [[computer-graphics/20-curves-2#Check your understanding|Curves 2: The Bézier Formula and Pascal's Triangle]], [[computer-graphics/21-curves-3#Check your understanding|Curves 3: The Cubic Bézier: Velocity and End Conditions]], [[computer-graphics/22-curves-4#Check your understanding|Curves 4: de Casteljau, Splitting and Drawing with Lines]], [[computer-graphics/23-curves-5#Check your understanding|Curves 5: B-splines and Other Curve Families]], [[computer-graphics/26-geometry-and-meshes#Check your understanding|Geometry and Meshes]].

## Projective transformations

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[computer-graphics/28-the-transform-pipeline#The chain|The transform chain]]**: A vertex goes from model space to world, camera, clip space and finally screen pixels, one matrix at a time.
- **[[computer-graphics/28-the-transform-pipeline#Projection|Projection]]**: Perspective projection makes far things smaller by dividing by depth; orthographic projection does not.
- **[[computer-graphics/28-the-transform-pipeline#Clip space and NDC|Clip space and NDC]]**: After projection, points inside the view sit in a fixed box, and anything outside it is clipped.
- **[[computer-graphics/28-the-transform-pipeline#Depth precision|Depth precision]]**: Depth values are packed close together far from the camera, which causes flickering surfaces.
- **[[computer-graphics/28-the-transform-pipeline#Normals need a different matrix|Normals need a different matrix]]**: Normals are transformed by the inverse transpose of the model matrix, or they stop being perpendicular.

Practice questions written from the lessons, with worked answers:

- [[computer-graphics/question-bank#A point outside the view volume|A point outside the view volume]]

Quick checks at the end of each lesson: [[computer-graphics/28-the-transform-pipeline#Check your understanding|The Transform Pipeline]].

## Reflectance models

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[computer-graphics/30-shading-and-lighting#The classical models|The classical models]]**: Ambient, diffuse and specular light added together give a surface's brightness.
- **[[computer-graphics/30-shading-and-lighting#Blinn–Phong|Blinn–Phong]]**: Blinn–Phong works out the shiny highlight from the halfway vector between the light and the eye.
- **[[computer-graphics/30-shading-and-lighting#Physically based rendering|Physically based rendering]]**: PBR models how real materials reflect light, so they look right under any lighting.
- **[[computer-graphics/30-shading-and-lighting#The Cook–Torrance BRDF|The Cook–Torrance BRDF]]**: Cook–Torrance treats a surface as tiny mirrors facing different ways.
- **[[computer-graphics/30-shading-and-lighting#Shadows|Shadows]]**: Shadow maps record what the light can see, and anything hidden from it is in shadow.

Practice questions written from the lessons, with worked answers:

- [[computer-graphics/question-bank#A triangle's normal and its lighting|A triangle's normal and its lighting]]

Quick checks at the end of each lesson: [[computer-graphics/30-shading-and-lighting#Check your understanding|Shading and Lighting]].

## Texture mapping

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[computer-graphics/31-textures-and-sampling#Texture mapping|Texture mapping]]**: Texture coordinates on each vertex say which part of an image is painted onto the surface.
- **[[computer-graphics/31-textures-and-sampling#Sampling and aliasing|Sampling and aliasing]]**: When a texture has more detail than the pixels can show, it shimmers unless it is filtered.
- **[[computer-graphics/31-textures-and-sampling#Texture filtering options|Texture filtering]]**: Nearest, bilinear and trilinear filtering blend nearby texels in different amounts.
- **[[computer-graphics/31-textures-and-sampling#Mipmaps|Mipmaps]]**: A mipmap stores the texture at half, quarter and smaller sizes, and the right size is picked by distance.
- **[[computer-graphics/31-textures-and-sampling#Procedural texturing|Procedural texturing]]**: A procedural texture is worked out by a formula instead of being stored as an image.

Practice questions written from the lessons, with worked answers:

- [[computer-graphics/question-bank#Mipmap levels|Mipmap levels]]

Quick checks at the end of each lesson: [[computer-graphics/31-textures-and-sampling#Check your understanding|Textures and Sampling]].

## Visualisation and simulation of engineering systems

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[computer-graphics/38-comsol-ink-jet-breakup#What this model is|What the ink-jet model is]]** *(asked in past papers)*: A COMSOL model of a liquid jet breaking into droplets, the worked example for multiphysics software.
- **[[computer-graphics/38-comsol-ink-jet-breakup#2. The step-by-step model build (the answer to write)|The step-by-step model build]]** *(asked in past papers)*: Geometry, physics, equations, materials, boundary and initial conditions, mesh, study, then checking the results.
- **[[computer-graphics/38-comsol-ink-jet-breakup#The model build, step 4: the governing equations|The governing equations]]** *(asked in past papers)*: The flow is described by the Navier–Stokes equations plus an equation that tracks where the liquid ends and the air begins.
- **[[computer-graphics/38-comsol-ink-jet-breakup#The model build, steps 10–12: calibrate, post-process and validate|Mesh, study and validation]]** *(asked in past papers)*: The model is calibrated, its results plotted, and then compared with real measurements.

Past questions, with worked answers:

- [[computer-graphics/mock-exam-1#Question 3|2025/26 exam Q3: numerical modelling of ink-jet printing]]

Quick checks at the end of each lesson: [[computer-graphics/38-comsol-ink-jet-breakup#Check your understanding|COMSOL: Modelling Ink Jet Breakup]].

## COMSOL Multiphysics

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[computer-graphics/38-comsol-ink-jet-breakup#What this model is|What the ink-jet model is]]** *(asked in past papers)*: A COMSOL model of a liquid jet breaking into droplets, the worked example for multiphysics software.
- **[[computer-graphics/38-comsol-ink-jet-breakup#2. The step-by-step model build (the answer to write)|The step-by-step model build]]** *(asked in past papers)*: Geometry, physics, equations, materials, boundary and initial conditions, mesh, study, then checking the results.
- **[[computer-graphics/38-comsol-ink-jet-breakup#The model build, step 4: the governing equations|The governing equations]]** *(asked in past papers)*: The flow is described by the Navier–Stokes equations plus an equation that tracks where the liquid ends and the air begins.
- **[[computer-graphics/38-comsol-ink-jet-breakup#The model build, steps 10–12: calibrate, post-process and validate|Mesh, study and validation]]** *(asked in past papers)*: The model is calibrated, its results plotted, and then compared with real measurements.

Past questions, with worked answers:

- [[computer-graphics/mock-exam-1#Question 3|2025/26 exam Q3: numerical modelling of ink-jet printing]]

Quick checks at the end of each lesson: [[computer-graphics/38-comsol-ink-jet-breakup#Check your understanding|COMSOL: Modelling Ink Jet Breakup]].

## 3D solid modelling and design

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[engineering-design-and-prototyping/20-cad-and-simulation#Parametric, feature-based modelling|Parametric, feature-based modelling]]**: A part is built from features such as extrudes and holes, each driven by dimensions you can change later.
- **[[engineering-design-and-prototyping/20-cad-and-simulation#Assemblies and outputs|Assemblies and outputs]]**: Parts are joined into assemblies, and the model gives drawings, files for making the part and inputs for simulation.

Quick checks at the end of each lesson: [[engineering-design-and-prototyping/20-cad-and-simulation#Check your understanding|CAD and Simulation]].

## Numerical simulation in engineering design

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[engineering-design-and-prototyping/20-cad-and-simulation#Simulation: which tool for which question|Which simulation tool for which question]]**: Stress, heat, flow and motion each need a different kind of simulation.
- **[[engineering-design-and-prototyping/20-cad-and-simulation#How finite element analysis works|How finite element analysis works]]**: FEA cuts the part into small elements, solves simple equations on each and joins the answers.
- **[[engineering-design-and-prototyping/20-cad-and-simulation#From stress to a factor of safety|From stress to a factor of safety]]**: The factor of safety is the material's strength divided by the highest stress the simulation finds.
- **[[engineering-design-and-prototyping/20-cad-and-simulation#Trusting a simulation|Trusting a simulation]]**: A simulation is only believed after its mesh, loads and results are checked against hand calculations or tests.

Quick checks at the end of each lesson: [[engineering-design-and-prototyping/20-cad-and-simulation#Check your understanding|CAD and Simulation]].

## Whole papers and mock exams

For timed practice, sit a whole paper closed-book, then mark it with the worked answers.

- [[computer-graphics/mock-exam-1|Mock Exam 1: the real SSG 511 2025/26 paper]]
- [[computer-graphics/37-ssg-511-question-bank|The SSG 511 question bank: exam, assignments and supplementary questions]]
- [[computer-graphics/mock-exam-2|Mock Exam 2]]
- [[computer-graphics/mock-exam-3|Mock Exam 3]]
- [[computer-graphics/checkpoint-1|Checkpoint 1: screens and lines]]
- [[computer-graphics/checkpoint-2|Checkpoint 2: circles, clipping, vectors and transformations]]
- [[computer-graphics/checkpoint-3|Checkpoint 3: curves and visible surfaces]]

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic marked *not written yet* has no lesson in the vault yet. The sub-topics under each topic come from its lessons; a topic whose lesson is still *Coming soon* gets its sub-topics once the lesson is written. *(Asked in past papers)* is only shown where a question bank has a question on it.

Back to [[old-unilag-systems-engineering/index|all courses]].
