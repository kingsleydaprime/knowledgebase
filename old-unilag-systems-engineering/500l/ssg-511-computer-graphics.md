---
id: 68bdbdcd-a06f-4df1-8217-bfc69417e830
kind: guide
---

# SSG 511: Computer Graphics

**This page is the contents of SSG 511: every topic in the course outline, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 500 Level, first semester
- **Units:** 2
- **Status:** Compulsory

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[computer-graphics/01-introduction-to-computer-graphics|The graphics process]]**
   - [[computer-graphics/01-introduction-to-computer-graphics#What computer graphics is|What computer graphics is]] *(asked in past papers)*
   - [[computer-graphics/01-introduction-to-computer-graphics#Computer graphics is about interaction|Computer graphics is about interaction]]
   - [[computer-graphics/01-introduction-to-computer-graphics#Visual problem solving|Visual problem solving]]
   - [[computer-graphics/01-introduction-to-computer-graphics#Visual problem solving: the architect example|Visual problem solving: the architect example]]
   - [[computer-graphics/01-introduction-to-computer-graphics#Command based computing and interactive computing|Command-based and interactive computing]]
   - [[computer-graphics/01-introduction-to-computer-graphics#Interactive computing (the way graphics works)|Interactive computing (the way graphics works)]]
   - [[computer-graphics/01-introduction-to-computer-graphics#Why graphics belongs to the interactive side|Why graphics belongs to the interactive side]]
   - [[computer-graphics/01-introduction-to-computer-graphics#Augmentation|Augmentation]]
   - [[computer-graphics/01-introduction-to-computer-graphics#GUI (Graphical User Interface)|GUI (Graphical User Interface)]]
   - [[computer-graphics/01-introduction-to-computer-graphics#Where GUIs can still be improved|Where GUIs can still be improved]]
   - [[computer-graphics/01-introduction-to-computer-graphics#Example: scrolling (speed-dependent automatic zooming)|Example: scrolling (speed-dependent automatic zooming)]]
   - [[computer-graphics/01-introduction-to-computer-graphics#Five areas of improvement in GUI operations|The GUI and where it can improve]]
   - [[computer-graphics/01-introduction-to-computer-graphics#Scroll interface: speed dependent automatic zooming|Scroll interface: speed dependent automatic zooming]]
   - [[computer-graphics/01-introduction-to-computer-graphics#Applications|Applications]] *(asked in past papers)*
   - [[computer-graphics/02-graphics-systems-and-display-hardware#Raster scan vs random scan|Display hardware: raster and random scan]]
   - [[computer-graphics/02-graphics-systems-and-display-hardware#RASTER BASICS|Raster basics]]
   - [[computer-graphics/02-graphics-systems-and-display-hardware#Refresh rate|Refresh rate]]
   - [[computer-graphics/02-graphics-systems-and-display-hardware#Interlaced scan, and modern screens|Interlaced scan, and modern screens]]
   - [[computer-graphics/02-graphics-systems-and-display-hardware#Refresh rate is not frame rate|Refresh rate is not frame rate]]
   - [[computer-graphics/02-graphics-systems-and-display-hardware#Double buffering and tearing|Refresh rate and double buffering]]
2. **[[computer-graphics/03-line-drawing-and-antialiasing-1|Line drawing]]**
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#Why line and curve algorithms matter|Why line algorithms matter]] *(asked in past papers)*
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#Two end points give a line|Two end points give a line]]
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#Three types of slope|The three types of slope]] *(asked in past papers)*
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#The straight way: work out y = mx + b at every x|The straight way: work out y = mx + b at every x]]
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#DDA: the basis is approximation|DDA]] *(asked in past papers)*
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#Why the bigger change is our steps|Why the bigger change is our steps]]
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#DDA: the increments|DDA: the increments]]
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#DDA: the table for (1, 1) to (8, 5)|DDA: the table for (1, 1) to (8, 5)]]
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#DDA: the three slope types again|DDA: the three slope types again]]
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#DDA: a second example, (0, 1) to (5, 5)|DDA worked examples]] (4)
   - [[computer-graphics/03-line-drawing-and-antialiasing-1#DDA program|DDA program]]
   - [[computer-graphics/04-line-drawing-and-antialiasing-2#Disadvantage 1: cumulative rounding error|DDA's disadvantages]] *(asked in past papers)*
   - [[computer-graphics/04-line-drawing-and-antialiasing-2#How fast the error grows|How fast the error grows]]
   - [[computer-graphics/04-line-drawing-and-antialiasing-2#Working out the drift: four steps|Working out the drift: four steps]]
   - [[computer-graphics/04-line-drawing-and-antialiasing-2#Drift example 2: rounded up, (0, 0) to (600, 400)|Drift worked examples]] (4)
   - [[computer-graphics/04-line-drawing-and-antialiasing-2#How much real computers drift|How much real computers drift]]
   - [[computer-graphics/04-line-drawing-and-antialiasing-2#Disadvantage 2: computationally expensive|Disadvantage 2: computationally expensive]]
   - [[computer-graphics/05-line-drawing-and-antialiasing-3#Deriving Bresenham for 0 < m < 1: step by step|Bresenham for 0 < m < 1]] *(asked in past papers)*
   - [[computer-graphics/05-line-drawing-and-antialiasing-3#Steps 1 to 5: the true line height and the two candidates|Steps 1 to 5: the true line height and the two candidates]]
   - [[computer-graphics/05-line-drawing-and-antialiasing-3#Steps 6 and 7: the two gaps|Steps 6 and 7: the two gaps]]
   - [[computer-graphics/05-line-drawing-and-antialiasing-3#Step 8: the difference|Step 8: the difference]]
   - [[computer-graphics/05-line-drawing-and-antialiasing-3#Step 9: clear the fraction to get the decision parameter|Step 9: clear the fraction to get the decision parameter]]
   - [[computer-graphics/05-line-drawing-and-antialiasing-3#Step 11: how $p$ changes|Step 11: how $p$ changes]]
   - [[computer-graphics/05-line-drawing-and-antialiasing-3#Step 12: the two updates|Step 12: the two updates]]
   - [[computer-graphics/05-line-drawing-and-antialiasing-3#Step 13: the start value|Step 13: the start value]]
   - [[computer-graphics/05-line-drawing-and-antialiasing-3#Step 13 continued: $b$ cancels|Step 13 continued: $b$ cancels]]
   - [[computer-graphics/05-line-drawing-and-antialiasing-3#Check it with numbers|Check it with numbers]]
   - [[computer-graphics/05-line-drawing-and-antialiasing-3#Bresenham worked: the table for (1, 1) to (8, 5)|Bresenham worked examples]] (2)
   - [[computer-graphics/05-line-drawing-and-antialiasing-3#Complexity of the line algorithms|Complexity of the line algorithms]]
   - [[computer-graphics/06-line-drawing-and-antialiasing-4#Deriving Bresenham for m > 1: step by step|Bresenham for m > 1]] *(asked in past papers)*
   - [[computer-graphics/06-line-drawing-and-antialiasing-4#Steps 1 to 5: the true line position and the two candidates|Steps 1 to 5: the true line position and the two candidates]]
   - [[computer-graphics/06-line-drawing-and-antialiasing-4#Steps 6 and 7: the two gaps (steep slope)|Steps 6 and 7: the two gaps]]
   - [[computer-graphics/06-line-drawing-and-antialiasing-4#Step 8: the difference|Step 8: the difference]]
   - [[computer-graphics/06-line-drawing-and-antialiasing-4#Step 9: clear the fraction to get the decision parameter|Step 9: clear the fraction to get the decision parameter]]
   - [[computer-graphics/06-line-drawing-and-antialiasing-4#Step 11: how $p$ changes|Step 11: how $p$ changes]]
   - [[computer-graphics/06-line-drawing-and-antialiasing-4#Step 12: the two updates|Step 12: the two updates]]
   - [[computer-graphics/06-line-drawing-and-antialiasing-4#Step 13: the start value|Step 13: the start value]]
   - [[computer-graphics/06-line-drawing-and-antialiasing-4#Step 13 continued: $b$ cancels|Step 13 continued: $b$ cancels]]
   - [[computer-graphics/06-line-drawing-and-antialiasing-4#Check it with numbers|Check it with numbers]]
   - [[computer-graphics/06-line-drawing-and-antialiasing-4#The two cases side by side|The two cases side by side]]
   - [[computer-graphics/06-line-drawing-and-antialiasing-4#Writing it in the exam|Writing Bresenham in the exam]] *(asked in past papers)*
   - [[computer-graphics/06-line-drawing-and-antialiasing-4#Bresenham worked: steep line (2, 1) to (5, 8)|Bresenham worked: steep line (2, 1) to (5, 8)]]
   - [[computer-graphics/06-line-drawing-and-antialiasing-4#Every direction: the signs sx and sy|Every direction: the signs sx and sy]]
   - [[computer-graphics/06-line-drawing-and-antialiasing-4#Bresenham worked: steep, going left, (12, 3) to (5, 19)|Bresenham worked: steep, going left, (12, 3) to (5, 19)]]
   - [[computer-graphics/06-line-drawing-and-antialiasing-4#The program: integer-only Bresenham for every slope|The program: integer-only Bresenham for every slope]]
   - [[computer-graphics/06-line-drawing-and-antialiasing-4#Bresenham program: test cases|Bresenham program: test cases]]
   - [[computer-graphics/07-line-drawing-and-antialiasing-5#DDA vs Bresenham vs midpoint|DDA, Bresenham and midpoint compared]] *(asked in past papers)*
   - [[computer-graphics/07-line-drawing-and-antialiasing-5#From lines to shapes|From lines to shapes]]
   - [[computer-graphics/07-line-drawing-and-antialiasing-5#Dashed (styled) lines|Dashed lines]] *(asked in past papers)*
   - [[computer-graphics/08-line-drawing-and-antialiasing-6#Antialiasing|Antialiasing]] *(asked in past papers)*
   - [[computer-graphics/08-line-drawing-and-antialiasing-6#Four antialiasing methods|Four antialiasing methods]]
   - [[computer-graphics/09-circle-drawing#3. The midpoint circle algorithm|Circle drawing]] *(asked in past papers)*
   - [[computer-graphics/09-circle-drawing#Midpoint circle: the start value and updates|Midpoint circle: the start value and updates]]
   - [[computer-graphics/09-circle-drawing#Midpoint circle: the steps|Midpoint circle: the steps]]
   - [[computer-graphics/09-circle-drawing#Midpoint circle worked: r = 10, centre at the origin|Midpoint circle worked examples]] (2)
   - [[computer-graphics/09-circle-drawing#Midpoint circle: runnable check|Midpoint circle: runnable check]]
   - [[computer-graphics/10-polygon-filling#2. The scan-line algorithm|Polygon filling]] *(asked in past papers)*
   - [[computer-graphics/10-polygon-filling#Scan-line algorithm: details that matter|Scan-line algorithm: details that matter]]
   - [[computer-graphics/10-polygon-filling#Scan-line worked: a triangle|Scan-line worked: a triangle]]
   - [[computer-graphics/15-clipping-1#3. Cohen–Sutherland|Clipping: Cohen–Sutherland]] *(asked in past papers)*
   - [[computer-graphics/15-clipping-1#Cohen–Sutherland step 1: region codes|Cohen–Sutherland step 1: region codes]]
   - [[computer-graphics/15-clipping-1#Worked example 1: coding points, including past a corner|Worked example: region codes]]
   - [[computer-graphics/15-clipping-1#Cohen–Sutherland step 2: the loop|Cohen–Sutherland step 2: the loop]]
   - [[computer-graphics/15-clipping-1#Cohen–Sutherland: intersection formulas|Cohen–Sutherland: intersection formulas]]
   - [[computer-graphics/15-clipping-1#Worked example 2: accept and reject without cutting|Cohen–Sutherland worked examples]] (4)
   - [[computer-graphics/16-clipping-2#2. Liang–Barsky|Clipping: Liang–Barsky]] *(asked in past papers)*
   - [[computer-graphics/16-clipping-2#Liang–Barsky: what $p_k$ tells you|Liang–Barsky: what $p_k$ tells you]]
   - [[computer-graphics/16-clipping-2#Liang–Barsky: the steps|Liang–Barsky: the steps]]
   - [[computer-graphics/16-clipping-2#Worked example 3: Liang–Barsky on the line from Clipping 1|Liang–Barsky worked examples]] (4)
   - [[computer-graphics/16-clipping-2#Why Liang–Barsky is faster, and how it relates to Cyrus–Beck|Why Liang–Barsky is faster, and how it relates to Cyrus–Beck]]
3. **[[computer-graphics/14-2d-and-3d-transformations-1|Homogeneous coordinates]]**
   - [[computer-graphics/14-2d-and-3d-transformations-1#1. Why homogeneous coordinates|Why homogeneous coordinates]] *(asked in past papers)*
   - [[computer-graphics/11-vectors-in-graphics-1#Points and directions in the computer: w|Points and directions: w]] *(asked in past papers)*
   - [[computer-graphics/11-vectors-in-graphics-1#Worked: what moves and what doesn't|Worked: what moves and what doesn't]]
   - [[computer-graphics/17-2d-and-3d-transformations-2#3. Homogeneous coordinates in 3D|Homogeneous coordinates in 3D]] *(asked in past papers)*
   - [[computer-graphics/12-vectors-in-graphics-2#Rays: the line formula, aimed|Lerp and rays]]
   - [[computer-graphics/13-vectors-in-graphics-3#Back-face culling|Normals, lighting and back-face culling]]
   - [[computer-graphics/13-vectors-in-graphics-3#Which side is the front|Which side is the front]]
4. **[[computer-graphics/14-2d-and-3d-transformations-1|Projective geometry]]**
   - [[computer-graphics/14-2d-and-3d-transformations-1#2. The 2D matrices (column-vector convention)|The 2D transformation matrices]] *(asked in past papers)*
   - [[computer-graphics/14-2d-and-3d-transformations-1#The 2D rotation matrix|The 2D rotation matrix]]
   - [[computer-graphics/14-2d-and-3d-transformations-1#Shear, reflection and the row-vector form|Row-vector and column-vector forms]] *(asked in past papers)*
   - [[computer-graphics/14-2d-and-3d-transformations-1#3. Recognising a matrix by its pattern|Recognising a matrix by its pattern]] *(asked in past papers)*
   - [[computer-graphics/14-2d-and-3d-transformations-1#4. Composing transformations|Composing transformations]] *(asked in past papers)*
   - [[computer-graphics/14-2d-and-3d-transformations-1#Worked example 5: rotate, then scale, then translate (row vectors)|Worked examples]] (2)
   - [[computer-graphics/14-2d-and-3d-transformations-1#Keep the question's labels|Keep the question's labels]]
   - [[computer-graphics/17-2d-and-3d-transformations-2#1. Translation and scaling in 3D (4 × 4)|3D transformations]] *(asked in past papers)*
   - [[computer-graphics/17-2d-and-3d-transformations-2#4. Rotation about an axis that misses the origin|Rotation about an arbitrary axis]]
   - [[computer-graphics/17-2d-and-3d-transformations-2#5. The "make these features end up there" method|Making features end up where you want]] *(asked in past papers)*
   - [[computer-graphics/17-2d-and-3d-transformations-2#The method, step 3: compare old and new|The method, step 3: compare old and new]]
5. **[[computer-graphics/25-how-rendering-works|Rendering]]**
   - [[computer-graphics/25-how-rendering-works#Rasterisation — loop over geometry|Rasterisation]]
   - [[computer-graphics/25-how-rendering-works#Ray tracing — loop over pixels|Ray tracing]]
   - [[computer-graphics/25-how-rendering-works#What ray tracing is bad at|What ray tracing is bad at]]
   - [[computer-graphics/25-how-rendering-works#The rendering equation|The rendering equation]]
   - [[computer-graphics/25-how-rendering-works#Why the rendering equation is hard|Why the rendering equation is hard]]
   - [[computer-graphics/25-how-rendering-works#The real-time pipeline|The real-time pipeline]]
   - [[computer-graphics/24-visible-surface-detection#2. The depth-buffer (z-buffer) method|The depth buffer (z-buffer)]] *(asked in past papers)*
   - [[computer-graphics/24-visible-surface-detection#The depth-buffer algorithm|The depth-buffer algorithm]]
   - [[computer-graphics/24-visible-surface-detection#Getting z cheaply|Getting z cheaply]]
   - [[computer-graphics/24-visible-surface-detection#Worked: two polygons at one pixel|Worked: two polygons at one pixel]]
   - [[computer-graphics/24-visible-surface-detection#Depth buffer: advantages and disadvantages|Depth buffer: advantages and disadvantages]]
   - [[computer-graphics/24-visible-surface-detection#3. Back-face detection|Back-face detection]]
6. **[[computer-graphics/26-geometry-and-meshes|Object modelling]]**
   - [[computer-graphics/26-geometry-and-meshes#Meshes|Meshes]]
   - [[computer-graphics/26-geometry-and-meshes#A vertex is a bundle of attributes|A vertex is a bundle of attributes]]
   - [[computer-graphics/26-geometry-and-meshes#Querying topology: half-edge structures|Half-edge structures]]
   - [[computer-graphics/26-geometry-and-meshes#Point clouds and volumes|Point clouds and volumes]]
   - [[computer-graphics/26-geometry-and-meshes#Level of detail and simplification|Level of detail]]
7. **[[computer-graphics/26-geometry-and-meshes|Polyhedral representations]]**
   - [[computer-graphics/26-geometry-and-meshes#Meshes|Polygon meshes]]
   - [[computer-graphics/26-geometry-and-meshes#Querying topology: half-edge structures|Half-edge structures]]
   - [[computer-graphics/26-geometry-and-meshes#Mesh processing|Mesh processing]]
   - [[computer-graphics/26-geometry-and-meshes#Mesh processing: remeshing and more|Mesh processing: remeshing and more]]
8. **[[computer-graphics/19-curves-1|Surface modelling]]**
   - [[computer-graphics/19-curves-1#What Bézier curves are|Bézier curves]] *(asked in past papers)*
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
   - [[computer-graphics/20-curves-2#4. Bézier curves|The Bézier formula]] *(asked in past papers)*
   - [[computer-graphics/20-curves-2#Bézier curves: what the formula tells you|Bézier curves: what the formula tells you]]
   - [[computer-graphics/20-curves-2#A cubic, built in layers|A cubic, built in layers]]
   - [[computer-graphics/20-curves-2#The pattern|The pattern]]
   - [[computer-graphics/20-curves-2#A function of straight lines|A function of straight lines]]
   - [[computer-graphics/20-curves-2#Must t run from 0 to 1?|Must t run from 0 to 1?]]
   - [[computer-graphics/20-curves-2#Using part of the range|Using part of the range]]
   - [[computer-graphics/20-curves-2#Why it's called Bézier|Why it's called Bézier]]
   - [[computer-graphics/20-curves-2#Where Béziers are used|Where Béziers are used]]
   - [[computer-graphics/21-curves-3#The cubic Bézier in detail|The cubic Bézier and its velocity]] *(asked in past papers)*
   - [[computer-graphics/21-curves-3#The cubic's velocity|The cubic's velocity]]
   - [[computer-graphics/21-curves-3#Bézier derivatives and end conditions|Bézier derivatives and end conditions]]
   - [[computer-graphics/21-curves-3#5. Worked examples|Worked examples]] (2)
   - [[computer-graphics/21-curves-3#Properties of Bézier curves|Properties of Bézier curves]]
   - [[computer-graphics/22-curves-4#Splitting a Bézier curve with de Casteljau|de Casteljau and splitting a curve]] *(asked in past papers)*
   - [[computer-graphics/22-curves-4#Worked (b): de Casteljau at t = 1/2|Worked (b): de Casteljau at t = 1/2]]
   - [[computer-graphics/22-curves-4#Bézier runnable check|Bézier runnable check]]
   - [[computer-graphics/22-curves-4#8. Drawing a curve with straight lines|Drawing a curve with straight lines]] *(asked in past papers)*
   - [[computer-graphics/22-curves-4#Distance from a point to a segment|Distance from a point to a segment]]
   - [[computer-graphics/22-curves-4#Worked: distance to the segment A(1,1) to B(9,5)|Worked: distance to the segment A(1,1) to B(9,5)]]
   - [[computer-graphics/22-curves-4#Flattening a quadratic Bézier to a tolerance|Flattening a quadratic Bézier to a tolerance]]
   - [[computer-graphics/22-curves-4#Flatness, and a worked flattening|Flatness, and a worked flattening]]
   - [[computer-graphics/23-curves-5#6. B-spline curves|B-splines and NURBS]]
   - [[computer-graphics/23-curves-5#The B-spline basis functions (Cox–de Boor)|The B-spline basis functions (Cox–de Boor)]]
   - [[computer-graphics/23-curves-5#Properties of B-splines|Properties of B-splines]]
   - [[computer-graphics/23-curves-5#Bézier vs B-spline|Bézier vs B-spline]]
   - [[computer-graphics/23-curves-5#Chaikin's corner cutting and B-splines|Chaikin's corner cutting and B-splines]]
   - [[computer-graphics/23-curves-5#NURBS: weights on the control points|NURBS: weights on the control points]]
   - [[computer-graphics/26-geometry-and-meshes#Curves and surfaces|Surfaces from curves]]
   - [[computer-graphics/26-geometry-and-meshes#De Casteljau, and B-splines|De Casteljau, and B-splines]]
   - [[computer-graphics/26-geometry-and-meshes#NURBS and subdivision surfaces|NURBS and subdivision surfaces]]
   - [[computer-graphics/26-geometry-and-meshes#Implicit surfaces|Implicit surfaces]]
   - [[computer-graphics/26-geometry-and-meshes#Rendering implicit surfaces: sphere tracing|Rendering implicit surfaces: sphere tracing]]
   - [[computer-graphics/26-geometry-and-meshes#Where SDFs are used|Where SDFs are used]]
9. **Procedural modelling**
   - [[computer-graphics/27-procedural-modelling|Procedural Modelling]]
10. **[[computer-graphics/28-the-transform-pipeline|Projective transformations]]**
    - [[computer-graphics/28-the-transform-pipeline#The chain|The transform chain]]
    - [[computer-graphics/28-the-transform-pipeline#Projection|Projection]]
    - [[computer-graphics/28-the-transform-pipeline#Clip space and NDC|Clip space and NDC]]
    - [[computer-graphics/28-the-transform-pipeline#Clip space conventions that cause real bugs|Clip space conventions that cause real bugs]]
    - [[computer-graphics/28-the-transform-pipeline#Depth precision|Depth precision]]
    - [[computer-graphics/28-the-transform-pipeline#Reversed-Z, the better depth fix|Reversed-Z, the better depth fix]]
    - [[computer-graphics/28-the-transform-pipeline#Normals need a different matrix|Normals need a different matrix]]
    - [[computer-graphics/28-the-transform-pipeline#Coordinate systems|Coordinate systems]]
11. **[[computer-graphics/30-shading-and-lighting|Reflectance models]]**
    - [[computer-graphics/30-shading-and-lighting#The classical models|The classical models]]
    - [[computer-graphics/30-shading-and-lighting#Blinn–Phong|Blinn–Phong]]
    - [[computer-graphics/30-shading-and-lighting#Physically based rendering|Physically based rendering]]
    - [[computer-graphics/30-shading-and-lighting#Metals and dielectrics|Metals and dielectrics]]
    - [[computer-graphics/30-shading-and-lighting#The Cook–Torrance BRDF|The Cook–Torrance BRDF]]
    - [[computer-graphics/30-shading-and-lighting#Cook–Torrance: the Fresnel and geometry terms|Cook–Torrance: the Fresnel and geometry terms]]
    - [[computer-graphics/30-shading-and-lighting#Image-based lighting|Image-based lighting]]
    - [[computer-graphics/30-shading-and-lighting#Shadows|Shadows]]
    - [[computer-graphics/30-shading-and-lighting#Shadow problems: acne and peter-panning|Shadow problems: acne and peter-panning]]
    - [[computer-graphics/30-shading-and-lighting#Shadows from point lights, and softer shadows|Shadows from point lights, and softer shadows]]
12. **[[computer-graphics/31-textures-and-sampling|Texture mapping]]**
    - [[computer-graphics/31-textures-and-sampling#Texture mapping|Texture mapping]]
    - [[computer-graphics/31-textures-and-sampling#Sampling and aliasing|Sampling and aliasing]]
    - [[computer-graphics/31-textures-and-sampling#Texture filtering options|Texture filtering]]
    - [[computer-graphics/31-textures-and-sampling#Mipmaps|Mipmaps]]
    - [[computer-graphics/31-textures-and-sampling#Making and using mipmaps|Making and using mipmaps]]
    - [[computer-graphics/31-textures-and-sampling#Anisotropic filtering|Anisotropic filtering]]
    - [[computer-graphics/31-textures-and-sampling#Compression|Compression]]
    - [[computer-graphics/31-textures-and-sampling#Which compression format to use|Which compression format to use]]
    - [[computer-graphics/31-textures-and-sampling#Texture memory and streaming|Texture memory and streaming]]
    - [[computer-graphics/31-textures-and-sampling#Procedural texturing|Procedural texturing]]
    - [[computer-graphics/31-textures-and-sampling#Procedural textures: advantages and costs|Procedural textures: advantages and costs]]
13. **[[computer-graphics/38-comsol-ink-jet-breakup|Visualisation and simulation of engineering systems]]**
    - [[computer-graphics/38-comsol-ink-jet-breakup#What this model is|What the ink-jet model is]] *(asked in past papers)*
    - [[computer-graphics/38-comsol-ink-jet-breakup#Terms used in the model|Terms used in the model]]
    - [[computer-graphics/38-comsol-ink-jet-breakup#More terms used in the model|More terms used in the model]]
    - [[computer-graphics/38-comsol-ink-jet-breakup#1. Background to state first|Background to state first]]
    - [[computer-graphics/38-comsol-ink-jet-breakup#2. The step-by-step model build (the answer to write)|The step-by-step model build]] *(asked in past papers)*
    - [[computer-graphics/38-comsol-ink-jet-breakup#The model build, step 4: the governing equations|The governing equations]] *(asked in past papers)*
    - [[computer-graphics/38-comsol-ink-jet-breakup#The model build, steps 5–6: materials and boundary conditions|The model build, steps 5–6: materials and boundary conditions]]
    - [[computer-graphics/38-comsol-ink-jet-breakup#The model build, steps 7–9: initial conditions, mesh and study|The model build, steps 7–9: initial conditions, mesh and study]]
    - [[computer-graphics/38-comsol-ink-jet-breakup#The model build, steps 10–12: calibrate, post-process and validate|Mesh, study and validation]] *(asked in past papers)*
14. **[[computer-graphics/38-comsol-ink-jet-breakup|COMSOL Multiphysics]]**
    - [[computer-graphics/38-comsol-ink-jet-breakup#What this model is|What the ink-jet model is]] *(asked in past papers)*
    - [[computer-graphics/38-comsol-ink-jet-breakup#Terms used in the model|Terms used in the model]]
    - [[computer-graphics/38-comsol-ink-jet-breakup#More terms used in the model|More terms used in the model]]
    - [[computer-graphics/38-comsol-ink-jet-breakup#1. Background to state first|Background to state first]]
    - [[computer-graphics/38-comsol-ink-jet-breakup#2. The step-by-step model build (the answer to write)|The step-by-step model build]] *(asked in past papers)*
    - [[computer-graphics/38-comsol-ink-jet-breakup#The model build, step 4: the governing equations|The governing equations]] *(asked in past papers)*
    - [[computer-graphics/38-comsol-ink-jet-breakup#The model build, steps 5–6: materials and boundary conditions|The model build, steps 5–6: materials and boundary conditions]]
    - [[computer-graphics/38-comsol-ink-jet-breakup#The model build, steps 7–9: initial conditions, mesh and study|The model build, steps 7–9: initial conditions, mesh and study]]
    - [[computer-graphics/38-comsol-ink-jet-breakup#The model build, steps 10–12: calibrate, post-process and validate|Mesh, study and validation]] *(asked in past papers)*
15. **Adobe packages**
    - [[computer-graphics/39-adobe-graphics-packages|Adobe Graphics Packages]]
16. **[[engineering-design-and-prototyping/20-cad-and-simulation|3D solid modelling and design]]**
    - [[engineering-design-and-prototyping/20-cad-and-simulation#Parametric, feature-based modelling|Parametric, feature-based modelling]]
    - [[engineering-design-and-prototyping/20-cad-and-simulation#Assemblies and outputs|Assemblies and outputs]]
17. **[[engineering-design-and-prototyping/20-cad-and-simulation|Numerical simulation in engineering design]]**
    - [[engineering-design-and-prototyping/20-cad-and-simulation#Simulation: which tool for which question|Which simulation tool for which question]]
    - [[engineering-design-and-prototyping/20-cad-and-simulation#How finite element analysis works|How finite element analysis works]]
    - [[engineering-design-and-prototyping/20-cad-and-simulation#From stress to a factor of safety|From stress to a factor of safety]]
    - [[engineering-design-and-prototyping/20-cad-and-simulation#Trusting a simulation|Trusting a simulation]]
18. **Autodesk packages**
    - [[engineering-design-and-prototyping/21-cad-packages|CAD Packages]]
19. **[[finite-element-method/09-nastran|NASTRAN]]**
    - [[finite-element-method/09-nastran#What NASTRAN is|What NASTRAN is]]
    - [[finite-element-method/09-nastran#Which NASTRAN?|Which NASTRAN?]]
    - [[finite-element-method/09-nastran#The three parts of a deck|The three parts of a deck]]
    - [[finite-element-method/09-nastran#The cards on one page|The cards on one page]]
    - [[finite-element-method/09-nastran#How the cards point at each other|How the cards point at each other]]
    - [[finite-element-method/09-nastran#Directions 1 to 6|Directions 1 to 6]]
    - [[finite-element-method/09-nastran#Reading the deck line by line|Reading the deck line by line]]
    - [[finite-element-method/09-nastran#Running it|Running it]]
    - [[finite-element-method/09-nastran#Reading the results|Reading the results]]
    - [[finite-element-method/09-nastran#Three checks before you believe it|Three checks before you believe it]]
    - [[finite-element-method/09-nastran#Worked example 1: the wall bracket|Worked examples]] (3)

## Whole papers and mock exams

For timed practice, sit a whole paper closed-book, then mark it with the worked answers.

- [[old-unilag-systems-engineering/500l/ssg-511-mock-exam-1|Mock Exam 1: the real 2025/26 paper]]
- [[old-unilag-systems-engineering/500l/ssg-511-mock-exam-2|Mock Exam 2: the real 2024/25 paper]]
- [[old-unilag-systems-engineering/500l/ssg-511-mock-exam-3|Mock Exam 3: the real 2023/24 paper]]
- [[old-unilag-systems-engineering/500l/ssg-511-mock-exam-4|Mock Exam 4]]
- [[old-unilag-systems-engineering/500l/ssg-511-mock-exam-5|Mock Exam 5]]
- [[computer-graphics/37-ssg-511-question-bank|The SSG 511 question bank: exam, assignments and supplementary questions]]
- [[computer-graphics/checkpoint-1|Checkpoint 1: screens and lines]]
- [[computer-graphics/checkpoint-2|Checkpoint 2: circles, clipping, vectors and transformations]]
- [[computer-graphics/checkpoint-3|Checkpoint 3: curves and visible surfaces]]

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic whose lesson isn't written yet opens its Coming soon page. A topic marked *coming soon* gets its parts listed once its lesson is written. *(Asked in past papers)* is only shown where a question bank has a question on it.

Back to [[old-unilag-systems-engineering/index|all courses]].
