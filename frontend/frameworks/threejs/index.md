# Three.js

## What Three.js is

**Three.js is a JavaScript library for drawing 3D graphics in the browser.** You build a scene out of objects, lights and a camera, and Three.js draws it on the page.

**[Beginner → Advanced]** — a JavaScript 3D graphics library wrapping WebGL: scenes, cameras, lights, geometry, and materials rendered onto a canvas. A different domain from [[frontend/frameworks/gsap/index|GSAP]]/[[frontend/frameworks/framer-motion/index|Framer Motion]] (2D DOM/SVG animation) — this is real-time 3D rendering. Part of the [[frontend/index|frontend]] course.

## Lessons

1. [[frontend/frameworks/threejs/01-installing-and-setting-up-threejs|01 — Installing and Setting Up Three.js]]: installing `three` in a Vite project, importing the add-ons, a dev server, and an empty scene that proves the renderer works. *Coming soon.*
2. [[frontend/frameworks/threejs/02-intro|02 — Three.js: Intro]]: WebGL, the scene/camera/renderer trio, the right-handed coordinate system
3. [[frontend/frameworks/threejs/03-geometries-materials-meshes|03 — Geometries, Materials, and Meshes]]: the Mesh = Geometry + Material split, PBR materials
4. [[frontend/frameworks/threejs/04-lighting-and-shadows|04 — Lighting and Shadows]]: light types, why most materials need light, the three shadow flags
5. [[frontend/frameworks/threejs/05-transformations-and-animation-loop|05 — Transformations and the Animation Loop]]: position/rotation/scale, `requestAnimationFrame`, `Clock`
6. [[frontend/frameworks/threejs/06-textures|06 — Textures]]: TextureLoader, PBR texture maps, UV mapping, tiling
7. [[frontend/frameworks/threejs/07-loading-models|07 — Loading Models]]: glTF as the format to use, `GLTFLoader` with Draco compression, playing a model's animations, and a loading screen. *Coming soon.*
8. [[frontend/frameworks/threejs/08-camera-controls-and-raycasting|08 — Camera Controls and Raycasting]]: OrbitControls, mouse-to-3D-object picking
9. [[frontend/frameworks/threejs/09-react-three-fiber|09 — React Three Fiber (R3F)]]: the declarative React renderer for three.js, `useFrame`, drei
10. [[frontend/frameworks/threejs/10-performance-and-gotchas|10 — Performance and Gotchas]]: manual `dispose()`, draw calls, InstancedMesh, LOD

## Related
- [[frontend/index|frontend course map]]
- [[frontend/frameworks/gsap/index|GSAP]] / [[frontend/frameworks/framer-motion/index|Framer Motion]] — 2D animation libraries, different rendering model entirely
- [[frontend/index|frontend concepts]]
