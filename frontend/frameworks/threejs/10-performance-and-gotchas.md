---
id: 48101d0b-5a5a-4459-8f40-92409afd8a65
---

# Performance and Gotchas

**Smooth three.js scenes come from keeping draw calls and GPU memory under control, and cleaning up what you no longer need.**

## What keeps a three.js scene smooth
<!-- bite: 5e708b46-8061-40a7-8b86-70ab2af9928b -->

Why does a scene slow down over time? Unlike the rest of a web page, 3D objects use memory on the graphics card that is not cleaned up for you. A 3D site that gets slower the longer you use it often has this problem.

## Manual memory management: `dispose()`
<!-- bite: fcd43a2a-2f5a-4697-8fce-6c04aebd00dd -->

Unlike DOM elements, three.js objects (geometries, materials, textures) allocate GPU memory that JavaScript's garbage collector **cannot reclaim automatically** — removing a mesh from the scene doesn't free the GPU buffers it used. Each must be disposed explicitly:

```js
scene.remove(mesh);
mesh.geometry.dispose();
mesh.material.dispose();
if (mesh.material.map) mesh.material.map.dispose(); // textures too
```

**Why this is necessary at all**: geometries/materials/textures are uploaded to the GPU as buffers outside the reach of JS's garbage collector, which only tracks JS heap memory. Forgetting to dispose creates a real memory leak that accumulates every time objects are created and removed — a common cause of a three.js app that "gets slower the longer it runs" or eventually crashes the tab, especially in single-page apps where scenes are frequently rebuilt (e.g. navigating between routes). [[frontend/frameworks/threejs/09-react-three-fiber|React Three Fiber]] mitigates this by disposing automatically on unmount for anything it created.

## Draw calls: batch, don't duplicate
<!-- bite: 902925b6-f161-48b1-aaa9-6397e57cc46b -->

Every distinct mesh with its own geometry/material combination is (roughly) a separate draw call — an instruction sent to the GPU. Many draw calls, even of simple geometry, cost more than fewer draw calls of more complex geometry, because of the CPU-side overhead of issuing each one.

```js
// Expensive: 1000 draw calls
for (let i = 0; i < 1000; i++) {
  scene.add(new THREE.Mesh(geometry, material));
}

// Cheap: 1 draw call for all 1000 instances
const instancedMesh = new THREE.InstancedMesh(geometry, material, 1000);
const matrix = new THREE.Matrix4();
for (let i = 0; i < 1000; i++) {
  matrix.setPosition(Math.random() * 10, Math.random() * 10, Math.random() * 10);
  instancedMesh.setMatrixAt(i, matrix);
}
scene.add(instancedMesh);
```

`InstancedMesh` renders many copies of the *same* geometry/material with per-instance transforms in a single draw call — the standard fix once a scene has hundreds/thousands of visually-identical objects (particle effects, foliage, crowds), covered briefly in [[frontend/frameworks/threejs/03-geometries-materials-meshes|geometries, materials, and meshes]].

## Polygon count and LOD
<!-- bite: 23fc8994-4c5e-4c2e-8718-b5a9e37eb0c7 -->

High-`segments` geometry (see [[frontend/frameworks/threejs/03-geometries-materials-meshes|geometries, materials, and meshes]]) looks better up close but costs more to render regardless of how close the camera actually is. **Level of Detail (LOD)** swaps between a high-detail and low-detail version of the same object based on camera distance:

```js
import { LOD } from "three";

const lod = new LOD();
lod.addLevel(highDetailMesh, 0);   // used when camera is within 0 units
lod.addLevel(medDetailMesh, 10);    // used from 10 units away
lod.addLevel(lowDetailMesh, 50);     // used from 50 units away
scene.add(lod);
```

## Texture size and memory
<!-- bite: 84316eef-e8a8-43c5-8c68-2547052b7097 -->

Large texture images (4K+) consume significant GPU memory and bandwidth, especially with multiple maps (`map`, `normalMap`, `roughnessMap`, etc. — see [[frontend/frameworks/threejs/06-textures|textures]]) all loaded per material. Texture dimensions that are powers of two (512, 1024, 2048...) are historically the safest/most compatible choice, and resizing source images to only as large as they'll actually appear on screen is a straightforward, high-impact optimization most projects skip until it becomes a visible problem.

## Shadow cost (cross-reference)
<!-- bite: 90b8639b-7ad8-44de-8a3f-b0420c9ee513 -->

Covered in [[frontend/frameworks/threejs/04-lighting-and-shadows|lighting and shadows]], but worth repeating here as a performance line item: every shadow-casting light adds a full extra render pass, and `PointLight` shadows specifically render six times per frame (once per cube face) — budget shadow-casting lights carefully in performance-sensitive scenes rather than enabling `castShadow` by default on every light.

## Profiling: don't guess
<!-- bite: 89b4aa98-f9a7-4ca9-becc-6af967106031 -->

Before optimizing, check what's actually slow — `renderer.info` exposes real counts (draw calls, triangles, geometries, textures currently in memory):

```js
console.log(renderer.info.render.calls);     // draw calls this frame
console.log(renderer.info.render.triangles); // triangles rendered this frame
console.log(renderer.info.memory.geometries); // geometries currently tracked
console.log(renderer.info.memory.textures);    // textures currently tracked
```

A steadily climbing `memory.geometries`/`memory.textures` count over time, with no corresponding growth in visible scene complexity, is the clearest sign of a disposal leak described above.

## Related
<!-- bite: cba85306-515b-4057-bea8-71583d72411b -->
- [[frontend/frameworks/threejs/03-geometries-materials-meshes|geometries, materials, and meshes]] — `InstancedMesh`, segment counts
- [[frontend/frameworks/threejs/04-lighting-and-shadows|lighting and shadows]] — shadow map cost
- [[frontend/frameworks/threejs/09-react-three-fiber|React Three Fiber]] — automatic disposal on unmount
