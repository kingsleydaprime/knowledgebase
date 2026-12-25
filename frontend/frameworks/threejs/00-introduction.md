---
id: ecf3ea26-9676-4be9-b51a-ca923727a358
---

# Introduction to Three.js

**Three.js is a JavaScript library for drawing three-dimensional graphics in the browser, by building a scene of objects, lights and a camera and having the library draw it on the page.**

## Before you start
<!-- bite: c1557e4e-1b29-4861-b522-2643b9a7e6f4 -->

The next lesson, 01 — Installing and Setting Up Three.js, is planned around installing `three` in a Vite project, importing the add-ons, a dev server, and an empty scene that proves the renderer works.

By the end of this lesson you can:

- say what Three.js is for, in your own words;
- name the route through this subject, from setting up to performance;
- say what you will build: a drawn three-dimensional scene in the browser;
- know what to ready before [[frontend/frameworks/threejs/01-installing-and-setting-up-threejs|lesson 01]].

## What Three.js is
<!-- bite: a392ef93-084a-46e8-8738-7f740a07e682 -->

Underneath, Three.js wraps WebGL, the browser's low-level graphics interface: scenes, cameras, lights, geometry and materials are rendered onto a canvas.

It exists because drawing three-dimensional graphics with the browser's lower-level drawing tools directly would mean rebuilding the ideas of scenes, cameras, lighting and materials for every project. Three.js supplies those ideas as objects you assemble, and leaves the actual drawing to the browser's graphics hardware path.

It is a different domain from the two-dimensional animation libraries in this folder: real-time three-dimensional rendering, rather than moving page elements around. It is chosen when the page needs a scene that can be orbited, lit, textured, loaded with models and drawn continuously — not when it needs a menu to slide in. The subject ends by meeting React, through a declarative renderer for Three.js, once the plain library form is understood.

## Think of it like this
<!-- bite: e9b8b40a-acad-4913-9ddd-b5ef303d824d -->

Think of a theatre stage. Objects sit on the stage, lights shine on them, and a camera in the audience decides what the audience sees. Move a chair, swing a spotlight, or move the camera, and the picture changes even though the room itself has not. Three.js builds that stage in the browser: scene, lights and camera first, pictures second.

**Where the analogy stops working.** A real stage is lit by real lamps whether anyone watches or not. A Three.js scene exists only as the drawing happens, frame by frame, on a canvas — stop drawing, and there is no picture left at all.

## The key ideas, before you start
<!-- bite: c8995b8a-7c44-4fcb-a75a-e42da135bd09 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **A scene, a camera and a renderer.** You place objects in a scene, and the renderer draws what the camera sees onto the page ([[frontend/frameworks/threejs/02-intro|lesson 02]]).
2. **A mesh is a shape plus a material.** The shape says where the surface is; the material says how it looks ([[frontend/frameworks/threejs/03-geometries-materials-meshes|lesson 03]]).
3. **Most materials need light.** Without a light in the scene, most objects show up black ([[frontend/frameworks/threejs/04-lighting-and-shadows|lesson 04]]).
4. **The animation loop redraws every frame.** Things move by changing a little, then the whole scene is drawn again many times a second ([[frontend/frameworks/threejs/05-transformations-and-animation-loop|lesson 05]]).
5. **The same scene can be written in React.** React Three Fiber lets you describe objects, lights and the camera as React components ([[frontend/frameworks/threejs/09-react-three-fiber|lesson 09]]).

## What you'll learn in this subject
<!-- bite: c3bb766f-a5ba-4faa-bdf7-356db84b90f3 -->

There are ten lessons, in order:

- **01 — Installing and Setting Up Three.js:** installing `three` in a Vite project, importing the add-ons, a dev server, and an empty scene that proves the renderer works. Still a stub.
- **02 — Intro:** the browser's three-dimensional drawing layer, the scene, camera and renderer trio, and the coordinate system.
- **03 — Geometries, Materials, and Meshes:** the split between a mesh's shape and its surface material, including physically based materials.
- **04 — Lighting and Shadows:** the kinds of light, why most materials need light to be seen, and the flags that switch shadows on.
- **05 — Transformations and the Animation Loop:** position, rotation and scale, redrawing every frame, and measuring elapsed time.
- **06 — Textures:** loading texture images, the maps a surface can carry, and how texture coordinates wrap a shape.
- **07 — Loading Models:** the model format to use, loading with compression, playing a model's own animations, and a loading screen. Still a stub.
- **08 — Camera Controls and Raycasting:** orbiting the camera with the mouse, and picking a three-dimensional object by pointing at it.
- **09 — React Three Fiber:** the declarative React renderer for Three.js, its per-frame hook, and its companion library.
- **10 — Performance and Gotchas:** freeing resources by hand, limiting draw calls, instancing repeated objects, and levels of detail.

By the end you will be able to build, light, texture and animate a scene, load a model into it, let a visitor move the camera, and dispose of what you no longer use.

## Check your understanding
<!-- bite: 8174b31e-9626-4120-bfa3-2292c9a3046e -->

Try each one before you open the answer.

1. <!-- q: mcq id="45789c26" -->
   What three things does a Three.js scene get built from and drawn with?

   - [ ] Text, styles and scripts
   - [x] Objects, lights and a camera, drawn by the renderer
   - [ ] Pages, routes and components

   <details><summary>Answer</summary>

   A scene of objects, lights and a camera. Three.js draws that scene on the page, wrapping the browser's three-dimensional drawing layer.

   </details>

2. <!-- q: open id="a43ad477" -->
   In your own words, how is Three.js's job different from the two-dimensional animation libraries in this folder?

   <details><summary>Answer</summary>

   Those move page elements on a flat page. Three.js renders a real three-dimensional scene onto a canvas, continuously — objects with shape and surface, lit and viewed from a movable camera.

   </details>

3. <!-- q: gap id="1a2cc024" answers="Mesh" -->
   A drawn object pairs a shape with a surface: the geometry plus the material together make a ___.

   <details><summary>Answer</summary>

   A mesh. The geometry-plus-material split is a whole lesson in this subject.

   </details>

## Before moving on
<!-- bite: e67bc6e2-1923-422a-870d-58e6504e59c9 -->

**Done when** you can summarise this subject in your own words: what Three.js is for, how a scene, lights and a camera make a picture, the route from setting up to performance, and the animated scene you will build.

**Next:** [[frontend/frameworks/threejs/01-installing-and-setting-up-threejs|01 — Installing and Setting Up Three.js]] gets the library working in a Vite project. That lesson is still a stub, so expect a planned lesson there rather than a written one.

## Related
<!-- bite: 125a36da-0623-4ad1-981e-dd8c80cd437c -->

- [[frontend/frameworks/index|All frontend frameworks]] · [[frontend/frameworks/threejs/index|Three.js subject index]]
- [[frontend/frameworks/threejs/01-installing-and-setting-up-threejs|01 — Installing and Setting Up Three.js]]
- [[frontend/frameworks/gsap/index|GSAP]] and [[frontend/frameworks/framer-motion/index|Framer Motion]]: two-dimensional animation, a different drawing model entirely

## About this lesson
<!-- bite: 583e830b-870e-4943-b325-f6e700acb49f -->

**Level:** beginner. **Covers:** what Three.js is, why a scene-building library exists over the browser's drawing layer, and the route through this subject only. **Sources:** the [[frontend/frameworks/threejs/index|Three.js subject index]] for the definition and lesson route, and the planned 01 stub for what to ready before it.
