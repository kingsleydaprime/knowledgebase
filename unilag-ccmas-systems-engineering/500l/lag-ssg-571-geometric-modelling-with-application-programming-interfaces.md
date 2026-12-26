---
id: 1bd8184f-b898-4b7e-84ae-5677e2958b5a
kind: guide
---

# LAG-SSG 571: Geometric Modelling with Application Programming Interfaces

**This page is the contents of LAG-SSG 571: every topic in the course content, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 500 Level, first semester
- **Units:** 3
- **Status:** Elective
- **Option:** Option 1: Multiphysical Systems

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[computer-graphics/25-how-rendering-works|The graphics process]]**
   - [[computer-graphics/25-how-rendering-works#What rendering is|What rendering is]]
   - [[computer-graphics/25-how-rendering-works#Rasterisation — loop over geometry|Rasterisation — loop over geometry]]
   - [[computer-graphics/25-how-rendering-works#Ray tracing — loop over pixels|Ray tracing — loop over pixels]]
   - [[computer-graphics/25-how-rendering-works#What ray tracing is bad at|What ray tracing is bad at]]
   - [[computer-graphics/25-how-rendering-works#Worked example 1: one pixel, two ways|Worked examples]] (2)
   - [[computer-graphics/25-how-rendering-works#The rendering equation|The rendering equation]]
   - [[computer-graphics/25-how-rendering-works#Worked example 2: the equation at one point|Worked examples]] (2)
   - [[computer-graphics/25-how-rendering-works#Why the rendering equation is hard|Why the rendering equation is hard]]
   - [[computer-graphics/25-how-rendering-works#The real-time pipeline|The real-time pipeline]]
   - [[computer-graphics/25-how-rendering-works#Rendering as sampling|Rendering as sampling]]
   - [[computer-graphics/25-how-rendering-works#Worked example 3: one pixel is an area, not a point|Worked examples]] (2)
   - [[computer-graphics/25-how-rendering-works#Rendering as sampling: noise and other artefacts|Rendering as sampling: noise and other artefacts]]
   - [[computer-graphics/25-how-rendering-works#Worked example 4: halving the noise costs four times the samples|Worked examples]] (2)
   - [[computer-graphics/25-how-rendering-works#Where graphics connects|Where graphics connects]]
   - [[computer-graphics/25-how-rendering-works#Reading order|Reading order]]
2. **[[computer-graphics/03-line-drawing-and-antialiasing-1|Line drawing]]**
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#What line drawing and antialiasing are|What line drawing and antialiasing are]]
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#The six parts of line drawing|The six parts of line drawing]]
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#Why line and curve algorithms matter|Why line and curve algorithms matter]]
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#Two end points give a line|Two end points give a line]]
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#Three types of slope|Three types of slope]]
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#The straight way: work out y = mx + b at every x|The straight way: work out y = mx + b at every x]]
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#DDA: the basis is approximation|DDA: the basis is approximation]]
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#What a step is|What a step is]]
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#Why the bigger change is our steps|Why the bigger change is our steps]]
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#DDA: the increments|DDA: the increments]]
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#DDA: the table for (1, 1) to (8, 5)|DDA: the table for (1, 1) to (8, 5)]]
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#DDA: the three slope types again|DDA: the three slope types again]]
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#DDA: a second example, (0, 1) to (5, 5)|DDA worked examples]] (4)
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#DDA program|DDA program]]
3. **[[computer-graphics/14-2d-and-3d-transformations-1|Homogeneous coordinates and projective transformations]]**
   - [[computer-graphics/14-2d-and-3d-transformations-1#What a transformation is|What a transformation is]]
   - [[computer-graphics/14-2d-and-3d-transformations-1#The basic transforms, in words|The basic transforms, in words]]
   - [[computer-graphics/14-2d-and-3d-transformations-1#1. Why homogeneous coordinates|1. Why homogeneous coordinates]]
   - [[computer-graphics/14-2d-and-3d-transformations-1#1. Why homogeneous coordinates: points move, directions turn|1. Why homogeneous coordinates: points move, directions turn]]
   - [[computer-graphics/14-2d-and-3d-transformations-1#2. The 2D matrices (column-vector convention)|2. The 2D matrices (column-vector convention)]]
   - [[computer-graphics/14-2d-and-3d-transformations-1#Worked example 1: one square, translated then scaled|Worked examples]] (3)
   - [[computer-graphics/14-2d-and-3d-transformations-1#The 2D rotation matrix|The 2D rotation matrix]]
   - [[computer-graphics/14-2d-and-3d-transformations-1#Worked example 2: rotating one point by 30°|Worked example 2: rotating one point by 30°]]
   - [[computer-graphics/14-2d-and-3d-transformations-1#Shear, reflection and the row-vector form|Shear, reflection and the row-vector form]]
   - [[computer-graphics/14-2d-and-3d-transformations-1#Worked example 3: a shear|Worked examples]] (2)
   - [[computer-graphics/14-2d-and-3d-transformations-1#3. Recognising a matrix by its pattern|3. Recognising a matrix by its pattern]]
   - [[computer-graphics/14-2d-and-3d-transformations-1#Worked example 4: recognising a shear with a scaling (row vectors)|Worked examples]] (2)
   - [[computer-graphics/14-2d-and-3d-transformations-1#4. Composing transformations|4. Composing transformations]]
   - [[computer-graphics/14-2d-and-3d-transformations-1#Worked example 5: rotate, then scale, then translate (row vectors)|Worked examples]] (5)
   - [[computer-graphics/14-2d-and-3d-transformations-1#Keep the question's labels|Keep the question's labels]]
4. **[[computer-graphics/19-curves-1|Curves]]**
   - [[computer-graphics/19-curves-1#What Bézier curves are|What Bézier curves are]]
   - [[computer-graphics/19-curves-1#The five parts of curves|The five parts of curves]]
   - [[computer-graphics/19-curves-1#From a line to a curve|From a line to a curve]]
   - [[computer-graphics/19-curves-1#A nice way to see it: three line steps|A nice way to see it: three line steps]]
   - [[computer-graphics/19-curves-1#The three steps, with numbers|The three steps, with numbers]]
   - [[computer-graphics/19-curves-1#Which points are the end points?|Which points are the end points?]]
   - [[computer-graphics/19-curves-1#Fixed points and temporary points|Fixed points and temporary points]]
   - [[computer-graphics/19-curves-1#Freeze t, one value at a time|Freeze t, one value at a time]]
   - [[computer-graphics/19-curves-1#Freezing t: the numbers|Freezing t: the numbers]]
   - [[computer-graphics/19-curves-1#Is C always between Q and R?|Is C always between Q and R?]]
   - [[computer-graphics/19-curves-1#Why do we even need the last step?|Why do we even need the last step?]]
   - [[computer-graphics/19-curves-1#Why it bends: three walkers|Why it bends: three walkers]]
   - [[computer-graphics/19-curves-1#Why it bends: the rounded corner|Why it bends: the rounded corner]]
   - [[computer-graphics/19-curves-1#So what does C(t) signify?|So what does C(t) signify?]]
   - [[computer-graphics/19-curves-1#Worked example 1: a plain case at $t = \frac{1}{4}$|Worked examples]] (5)
5. **[[computer-graphics/26-geometry-and-meshes|Faces, meshes and polyhedral representations]]**
   - [[computer-graphics/26-geometry-and-meshes#What a mesh is|What a mesh is]]
   - [[computer-graphics/26-geometry-and-meshes#Meshes|Meshes]]
   - [[computer-graphics/26-geometry-and-meshes#Worked example 1: counting a square|Worked examples]] (4)
   - [[computer-graphics/26-geometry-and-meshes#A vertex is a bundle of attributes|A vertex is a bundle of attributes]]
   - [[computer-graphics/26-geometry-and-meshes#Worked example 3: the 24-vertex cube|Worked examples]] (2)
   - [[computer-graphics/26-geometry-and-meshes#Querying topology: half-edge structures|Querying topology: half-edge structures]]
   - [[computer-graphics/26-geometry-and-meshes#Worked example 4: Euler's formula counts a mesh shut|Worked examples]] (2)
   - [[computer-graphics/26-geometry-and-meshes#Curves and surfaces|Curves and surfaces]]
   - [[computer-graphics/26-geometry-and-meshes#De Casteljau, and B-splines|De Casteljau, and B-splines]]
   - [[computer-graphics/26-geometry-and-meshes#NURBS and subdivision surfaces|NURBS and subdivision surfaces]]
   - [[computer-graphics/26-geometry-and-meshes#Implicit surfaces|Implicit surfaces]]
   - [[computer-graphics/26-geometry-and-meshes#Worked example 5: reading a signed distance field|Worked examples]] (2)
   - [[computer-graphics/26-geometry-and-meshes#Rendering implicit surfaces: sphere tracing|Rendering implicit surfaces: sphere tracing]]
   - [[computer-graphics/26-geometry-and-meshes#Where SDFs are used|Where SDFs are used]]
   - [[computer-graphics/26-geometry-and-meshes#Point clouds and volumes|Point clouds and volumes]]
   - [[computer-graphics/26-geometry-and-meshes#Level of detail and simplification|Level of detail and simplification]]
   - [[computer-graphics/26-geometry-and-meshes#Mesh processing|Mesh processing]]
   - [[computer-graphics/26-geometry-and-meshes#Mesh processing: remeshing and more|Mesh processing: remeshing and more]]
   - [[computer-graphics/26-geometry-and-meshes#Practical notes|Practical notes]]
6. **[[computer-graphics/27-procedural-modelling|Procedural modelling]]**
   - [[computer-graphics/27-procedural-modelling#What procedural modelling is|What procedural modelling is]]
   - [[computer-graphics/27-procedural-modelling#Value noise: random values, interpolated|Value noise: random values, interpolated]]
   - [[computer-graphics/27-procedural-modelling#Worked example 1: value noise at one point|Worked examples]] (4)
   - [[computer-graphics/27-procedural-modelling#Midpoint displacement: terrain from averages and offsets|Midpoint displacement: terrain from averages and offsets]]
   - [[computer-graphics/27-procedural-modelling#Worked example 3: two generations of a ridge line|Worked examples]] (2)
   - [[computer-graphics/27-procedural-modelling#L-systems: shapes from rewriting strings|L-systems: shapes from rewriting strings]]
   - [[computer-graphics/27-procedural-modelling#Worked example 4: three generations by hand|Worked examples]] (2)
   - [[computer-graphics/27-procedural-modelling#Fractal Brownian motion: octaves of noise|Fractal Brownian motion: octaves of noise]]
   - [[computer-graphics/27-procedural-modelling#Worked example 5: three octaves at one point|Worked examples]] (2)
   - [[computer-graphics/27-procedural-modelling#Runnable check|Runnable check]]
7. **[[computer-graphics/30-shading-and-lighting|Reflectance models and rendering]]**
   - [[computer-graphics/30-shading-and-lighting#What shading is|What shading is]]
   - [[computer-graphics/30-shading-and-lighting#The question|The question]]
   - [[computer-graphics/30-shading-and-lighting#The classical models|The classical models]]
   - [[computer-graphics/30-shading-and-lighting#Worked example 1: Lambertian colour, channel by channel|Worked examples]] (4)
   - [[computer-graphics/30-shading-and-lighting#Blinn–Phong|Blinn–Phong]]
   - [[computer-graphics/30-shading-and-lighting#Worked example 3: one highlight, computed both ways|Worked examples]] (2)
   - [[computer-graphics/30-shading-and-lighting#Physically based rendering|Physically based rendering]]
   - [[computer-graphics/30-shading-and-lighting#Metals and dielectrics|Metals and dielectrics]]
   - [[computer-graphics/30-shading-and-lighting#The Cook–Torrance BRDF|The Cook–Torrance BRDF]]
   - [[computer-graphics/30-shading-and-lighting#Cook–Torrance: the Fresnel and geometry terms|Cook–Torrance: the Fresnel and geometry terms]]
   - [[computer-graphics/30-shading-and-lighting#Worked example 4: Schlick's Fresnel at three angles|Worked examples]] (2)
   - [[computer-graphics/30-shading-and-lighting#Image-based lighting|Image-based lighting]]
   - [[computer-graphics/30-shading-and-lighting#Shadows|Shadows]]
   - [[computer-graphics/30-shading-and-lighting#Shadow problems: acne and peter-panning|Shadow problems: acne and peter-panning]]
   - [[computer-graphics/30-shading-and-lighting#Shadows from point lights, and softer shadows|Shadows from point lights, and softer shadows]]
   - [[computer-graphics/30-shading-and-lighting#Tone mapping and colour|Tone mapping and colour]]
   - [[computer-graphics/30-shading-and-lighting#Worked example 5: mid-grey, converted and not|Worked examples]] (2)
   - [[computer-graphics/30-shading-and-lighting#Normal and other maps|Normal and other maps]]
   - [[computer-graphics/30-shading-and-lighting#Practical notes|Practical notes]]
8. **[[computer-graphics/31-textures-and-sampling|Texture mapping]]**
   - [[computer-graphics/31-textures-and-sampling#What textures and sampling are|What textures and sampling are]]
   - [[computer-graphics/31-textures-and-sampling#Texture mapping|Texture mapping]]
   - [[computer-graphics/31-textures-and-sampling#Worked example 1: wrap modes on out-of-range coordinates|Worked examples]] (2)
   - [[computer-graphics/31-textures-and-sampling#Sampling and aliasing|Sampling and aliasing]]
   - [[computer-graphics/31-textures-and-sampling#Texture filtering options|Texture filtering options]]
   - [[computer-graphics/31-textures-and-sampling#Worked example 2: bilinear interpolation of four texels|Worked examples]] (2)
   - [[computer-graphics/31-textures-and-sampling#Mipmaps|Mipmaps]]
   - [[computer-graphics/31-textures-and-sampling#Worked example 3: choosing the level from the footprint|Worked examples]] (4)
   - [[computer-graphics/31-textures-and-sampling#Making and using mipmaps|Making and using mipmaps]]
   - [[computer-graphics/31-textures-and-sampling#Anisotropic filtering|Anisotropic filtering]]
   - [[computer-graphics/31-textures-and-sampling#Compression|Compression]]
   - [[computer-graphics/31-textures-and-sampling#Worked example 5: costing compression, level 0|Worked examples]] (2)
   - [[computer-graphics/31-textures-and-sampling#Which compression format to use|Which compression format to use]]
   - [[computer-graphics/31-textures-and-sampling#Texture memory and streaming|Texture memory and streaming]]
   - [[computer-graphics/31-textures-and-sampling#Procedural texturing|Procedural texturing]]
   - [[computer-graphics/31-textures-and-sampling#Procedural textures: advantages and costs|Procedural textures: advantages and costs]]
   - [[computer-graphics/31-textures-and-sampling#Sampling beyond textures|Sampling beyond textures]]
   - [[computer-graphics/31-textures-and-sampling#Practical notes|Practical notes]]
9. **[[computer-graphics/49-object-oriented-graphics-apis|Object-oriented graphics APIs in C++ or Python]]**
   - [[computer-graphics/49-object-oriented-graphics-apis#What an object-oriented graphics API is|What an object-oriented graphics API is]]
   - [[computer-graphics/49-object-oriented-graphics-apis#From loose calls to objects|From loose calls to objects]]
   - [[computer-graphics/49-object-oriented-graphics-apis#A mesh that looks after itself|A mesh that looks after itself]]
   - [[computer-graphics/49-object-oriented-graphics-apis#The method on one page|The method on one page]]
   - [[computer-graphics/49-object-oriented-graphics-apis#Worked example 1: ten cars, one mesh|Worked example 1: ten cars, one mesh]]
   - [[computer-graphics/49-object-oriented-graphics-apis#One question, many answers|One question, many answers]]
   - [[computer-graphics/49-object-oriented-graphics-apis#Things that hang on other things|Things that hang on other things]]
   - [[computer-graphics/49-object-oriented-graphics-apis#Worked example 2: the front wheel|Worked examples]] (2)
   - [[computer-graphics/49-object-oriented-graphics-apis#The whole car park|The whole car park]]
   - [[computer-graphics/49-object-oriented-graphics-apis#Run it, then guess|Run it, then guess]]
   - [[computer-graphics/49-object-oriented-graphics-apis#Worked example 4: fewer changes of material|Worked example 4: fewer changes of material]]
   - [[computer-graphics/49-object-oriented-graphics-apis#In C++, who throws it away?|In C++, who throws it away?]]
   - [[computer-graphics/49-object-oriented-graphics-apis#APIs that are already made of objects|APIs that are already made of objects]]
   - [[computer-graphics/49-object-oriented-graphics-apis#Worked example 5: check the part by hand|Worked example 5: check the part by hand]]
10. **[[engineering-design-and-prototyping/20-cad-and-simulation|3D solid modelling and numerical simulation in design]]**
   - [[engineering-design-and-prototyping/20-cad-and-simulation#What CAD and simulation are|What CAD and simulation are]]
   - [[engineering-design-and-prototyping/20-cad-and-simulation#Parametric, feature-based modelling|Parametric, feature-based modelling]]
   - [[engineering-design-and-prototyping/20-cad-and-simulation#Assemblies and outputs|Assemblies and outputs]]
   - [[engineering-design-and-prototyping/20-cad-and-simulation#Simulation: which tool for which question|Simulation: which tool for which question]]
   - [[engineering-design-and-prototyping/20-cad-and-simulation#How finite element analysis works|How finite element analysis works]]
   - [[engineering-design-and-prototyping/20-cad-and-simulation#From stress to a factor of safety|From stress to a factor of safety]]
   - [[engineering-design-and-prototyping/20-cad-and-simulation#Trusting a simulation|Trusting a simulation]]

## Whole papers and mock exams

For timed practice, sit a whole paper closed-book, then mark it with the worked answers.

- [[unilag-ccmas-systems-engineering/500l/lag-ssg-571-mock-exam-1|Mock Exam 1: a line of pixels, seats in a stadium, and light on a wall]]
- [[unilag-ccmas-systems-engineering/500l/lag-ssg-571-mock-exam-2|Mock Exam 2: a pyramid, a line of hills, and a tube that came out solid]]
- [[unilag-ccmas-systems-engineering/500l/lag-ssg-571-mock-exam-3|Mock Exam 3: the edge of a chair, three lamps, and a wheel that ran away]]

## About this page

The details come from the University of Lagos Department of Systems Engineering student handbook for the B.Eng. Systems Engineering programme (2024–2026), which follows the CCMAS curriculum. Where one line of the course content named several topics, they are split or grouped so each line stands alone, and the topics are listed in the order you learn them. A topic whose lesson isn't written yet opens its Coming soon page.

Back to [[unilag-ccmas-systems-engineering/index|all courses]].
