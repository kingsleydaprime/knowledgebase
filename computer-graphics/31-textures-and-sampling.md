---
id: 2398a968-48d1-42eb-89ab-0bceec43eab7
---

# Textures and Sampling

A texture is an image wrapped onto a 3D surface; sampling is reading colours from it.

## What textures and sampling are
<!-- bite: 0ea82c12-efd9-43db-a807-fb237cacea69 -->

A texture is an image wrapped onto the surface of a 3D object, like a label stuck onto a tin, and sampling is reading colours from that image at the right spots. It is how a game makes a plain box look like a wooden crate or a brick wall, without drawing every plank or brick.

Next: texture mapping.

## Texture mapping
<!-- bite: 28db6938-b739-4be8-8ee4-f46a4148b99d -->

**A texture is an image sampled across a surface**, indexed by **UV coordinates** stored per vertex and interpolated across the triangle.

**UV unwrapping** — flattening a 3D surface into 2D — is genuinely hard, because **you cannot flatten a sphere without distortion** (that's Gauss's *Theorema Egregium*, and it's why every world map lies). Real unwrapping cuts the mesh into charts and packs them, minimising stretch and seams.

**Wrap modes** at the edges: repeat, clamp, mirror, border. **Repeat plus a non-tiling texture gives visible seams**, which is why tileable textures are authored deliberately.

**Textures carry far more than colour now:** albedo, normal, roughness, metallic, ambient occlusion, height, emissive. **A "texture" is any per-surface data lookup.**

## Sampling and aliasing
<!-- bite: 964dfdce-e5b2-49a3-83bb-589c94eccbad -->

> **The central problem: a pixel covers an *area* of texture, not a point.** Sampling one texel per pixel is point-sampling a continuous signal, and that aliases.

**This is exactly the Nyquist problem.** → [[information-theory/01-what-information-is|Information Theory]]

**The two failure directions:**

**Magnification** — the texture is smaller than the screen area. **Blocky texels.** Fixed by interpolation.

**Minification** — the texture is *larger*, so one pixel covers many texels. **Shimmering, moiré, crawling patterns as the camera moves.** This is the harder and more objectionable one.

## Texture filtering options
<!-- bite: 0fb8028a-07ed-436f-86bb-92d2df03519a -->

**Filtering options:**

**Nearest** — pick the closest texel. Blocky, and correct for pixel art and for data textures where interpolation would be meaningless (index maps, IDs).

**Bilinear** — weighted average of the 4 surrounding texels. **The default for magnification.**

**Trilinear** — bilinear on two mip levels, blended. **Removes visible mip transitions.**

**Anisotropic** — multiple samples along the direction of compression.

## Mipmaps
<!-- bite: 72e7fcee-864e-456f-9ab2-9543ae21a38f -->

**The solution to minification, and one of the most effective ideas in graphics.**

**Precompute a pyramid of downsampled versions** — each level half the resolution.

```text
 level 0:  512×512
 level 1:  256×256
 level 2:  128×128     ... down to 1×1
```

**At render time, pick the level where one texel ≈ one pixel**, chosen from the screen-space derivatives of the UV coordinates (which is why fragments are shaded in 2×2 quads — you need neighbours to compute the derivative). → [[computer-graphics/29-rasterisation|Quads]]

> **Mipmapping is pre-filtering.** Instead of averaging many texels per pixel at runtime, you average them once, offline. **A band-limited version of the signal, ready at every scale.**
>
> **Cost: 33% more memory** ($1 + 1/4 + 1/16 + \cdots = 4/3$). **Benefit: no shimmering, and *better* cache behaviour** — distant surfaces read a small texture that fits in cache. **Mipmapping frequently makes rendering faster as well as better-looking**, which is unusual for a quality feature.

## Seeing a mipmap pyramid
<!-- bite: 77e855ce-6847-42e5-8db8-fed0f423592e -->

A real 16 × 16 checker, averaged down level by level. By level 2 the fine checker has blurred to grey, which is exactly what a distant surface should show instead of shimmering.

![Mipmap levels of a checker texture: 16 by 16, 8 by 8, then 4, 2 and 1 texels, each half the size of the last; by level 2 the checker has averaged to grey.](images/mipmap-pyramid.svg)

## Making and using mipmaps
<!-- bite: 4b2326c4-5b1b-4291-86fa-d79ad7a520ab -->

**Generate them with a proper filter.** A box filter is standard; a Kaiser or Lanczos filter is better. **And generate mipmaps in the correct colour space** — averaging sRGB values directly is wrong, and produces mips that are too dark.

### Mipmaps assume a square footprint

**Mipmaps assume the pixel footprint is square. It usually isn't.**

**A floor stretching to the horizon is compressed heavily in one direction and barely in the other.** Trilinear picks a mip level based on the *worst* axis — **so the texture is blurred along the axis that didn't need it.**

## Anisotropic filtering
<!-- bite: 6495a8bd-8cb2-437b-9f00-915bf96d9e4f -->

**Anisotropic filtering takes several samples along the long axis** at a sharper mip level.

> **This is why "16× anisotropic filtering" makes ground textures look dramatically better in games**, at very little cost on modern hardware. **It's usually the highest quality-per-performance setting available**, and it should essentially always be on.

## Compression
<!-- bite: 4949c87e-bc6a-4d0f-b221-35eb7afdd28b -->

**Textures dominate memory in real applications.**

**Block compression** (BC/DXT, ETC, ASTC) — fixed-ratio, **decompressed in hardware at sample time.** 4:1 to 8:1.

**The key property: fixed block size means random access.** You can sample any texel without decompressing the whole image — **which is why JPEG is unusable as a GPU texture format** despite compressing better. JPEG is for storage; BC is for sampling.

| Format | Ratio | For |
|---|---|---|
| **BC1/DXT1** | 8:1 | opaque colour |
| BC3/DXT5 | 4:1 | colour + alpha |
| **BC5** | 4:1 | **normal maps** (two channels) |
| BC7 | 4:1 | high-quality colour |
| **BC6H** | 6:1 | **HDR** |
| ASTC | variable | mobile, flexible block sizes |

## Which compression format to use
<!-- bite: dff6bd00-e9c3-4be8-a2ef-13dfb34ea08a -->

**Use BC5 for normal maps specifically** — it stores two channels well and you reconstruct $z$ from $x$ and $y$ knowing the vector is unit length. **Compressing a normal map as BC1 produces visible lighting artefacts**, and it's a common mistake.

**Supercompression** (Basis Universal, KTX2) compresses further for *transmission*, then transcodes to the target's native block format at load. **Standard for the web and cross-platform assets.**

## Texture memory and streaming
<!-- bite: cf231890-e179-4111-b8f4-68c178b446a9 -->

**A modern game has far more texture data than VRAM.**

**Streaming** — load mip levels on demand based on what's visible. **Distant objects need only small mips.** The characteristic artefact is a texture visibly "popping" to higher resolution as you approach.

**Virtual texturing / sparse textures** — treat texture memory like [[os/04-virtual-memory|virtual memory]], with page tables and on-demand residency. **The same idea as OS paging, applied to textures**, and it's what allows enormous unique-textured worlds.

**Texture atlases and arrays** — pack many textures together to reduce state changes and draw calls. **Atlases have bleeding problems at mip boundaries** (neighbouring textures blur into each other), which is why texture *arrays* are usually better where available.

**Bindless textures** — index into a large table rather than binding slots. **Removes a major source of draw-call overhead**, and it's how modern GPU-driven renderers work.

## Procedural texturing
<!-- bite: 5dd19d63-af60-453f-a3d9-6b47c08a68aa -->

**Generate rather than store.**

**Noise functions** — Perlin, simplex, Worley/cellular. **The basis of terrain, clouds, marble, wood, fire.**

**Fractal Brownian motion** — sum octaves of noise at increasing frequency and decreasing amplitude:

$$\text{fBm}(x) = \sum_{i} \frac{1}{2^i}\,\text{noise}(2^i x)$$

**This single construction produces convincing terrain, clouds and turbulence**, and it's why it's ubiquitous.

## Seeing fBm built from octaves
<!-- bite: 8e647dd0-20f2-4dc0-a82a-6ab214bb96fe -->

![Fractal Brownian motion from four octaves of one noise function. Octave 0 has amplitude 1 and slow wiggles; each next octave doubles the frequency and halves the amplitude: 0.5, 0.25, 0.125. Added together they make a rough, natural-looking profile, like a hillside: big shapes from the first octave, fine detail from the last. The sum can never exceed 1 + 0.5 + 0.25 + 0.125 = 1.875](images/sweep-fbm-octaves.svg)

Four octaves of one noise function, each with double the frequency and half the amplitude. The sum keeps the big shapes of octave 0 and the fine detail of octave 3, and can never go beyond $1 + 0.5 + 0.25 + 0.125 = 1.875$.

## Procedural textures: advantages and costs
<!-- bite: 4aee50b4-cac8-4add-b9ed-dd35faff3c8b -->

**Advantages:** no memory, infinite detail, no UV unwrapping, no seams.

**Disadvantages:** expensive at runtime, hard to art-direct, **and difficult to antialias** — a procedural texture has detail at every scale, so there's no mip pyramid. **You have to band-limit analytically, which is genuinely hard.**

**Signed distance fields** deserve a mention: store distance-to-surface instead of coverage. **Scales to any size with sharp edges** — which is why they're the standard for text rendering in games (Valve's 2007 paper), and they enable cheap outlines and glows.

## Sampling beyond textures
<!-- bite: 22cfb5ef-20b1-4302-ba5e-90de254c2cdb -->

**The same theory applies throughout rendering**, which is the reason this note connects outward:

**Antialiasing** — sampling geometry coverage. → [[computer-graphics/29-rasterisation|MSAA and TAA]]

**Shadow maps** — sampling a depth texture, with PCF as the filter.

**Monte Carlo integration** in path tracing — sampling the light integral. → [[computer-graphics/33-ray-tracing-and-path-tracing|Path Tracing]]

**Temporal sampling** — motion blur is sampling over time; TAA accumulates samples across frames.

> **Blue-noise sampling is worth knowing across all of these.** Randomly-placed samples clump; regularly-placed samples alias. **Blue noise is random but evenly spread** — no clumps, no structure. **The error it produces is high-frequency, which the eye and any subsequent blur handle far better.**
>
> **Substituting blue noise for white noise in a dither pattern or a sampling sequence is often a free quality improvement** — the same total error, distributed where it's less visible.

## Practical notes
<!-- bite: 93c7b1b5-cbaa-4d3e-a81c-72dceeeb0c18 -->

**Always generate mipmaps** unless the texture is a data lookup or UI element.

**Turn on anisotropic filtering.** Best quality per cost available.

**Use the right compression format per texture type** — BC5 for normals, BC6H for HDR.

**Mark colour textures as sRGB, and data textures as linear.** Normal, roughness and metallic maps are **data** — sRGB-decoding them is a real and subtle bug. → [[computer-graphics/30-shading-and-lighting|Colour space]]

**Watch for texture bleeding** in atlases — pad each entry by the mip chain's worth of border.

**Power-of-two dimensions** are no longer required but still help with mip chains and some compression formats.

**Profile texture memory.** It's usually the largest single consumer, and streaming problems show up as stutter rather than low frame rate.

## Check your understanding
<!-- bite: 513825d9-a74a-4279-81d6-4fc6314fcdf1 -->

Try each one before you open the answer.

1. <!-- q: exact id="5af9ddcd" answer="33.3333333333" accept="33%|33.3%|1/3" sigfigs="2" -->
   About what percentage of extra memory does a full mipmap chain add to a texture?

   <details><summary>Answer</summary>

   About 33%. 1 + 1/4 + 1/16 + … = 4/3. Mipmapping often makes rendering faster too, because distant surfaces read small textures that fit in cache.

   </details>

2. <!-- q: mcq id="9ea73a95" -->
   A detailed texture shimmers and shows moiré patterns on a distant wall. What is happening?

   - [ ] Magnification: the texels are too big
   - [x] Minification: one pixel covers many texels
   - [ ] The texture is compressed

   <details><summary>Answer</summary>

   Minification. The fix is mipmapping: pre-filtered levels where one texel is about one pixel.

   </details>

3. <!-- q: mcq id="8816282c" -->
   A floor stretches to the horizon and looks blurry with trilinear filtering. What fixes it?

   - [x] Anisotropic filtering
   - [ ] Nearest filtering
   - [ ] Turning mipmaps off

   <details><summary>Answer</summary>

   Anisotropic filtering. It takes several samples along the compressed direction, so the texture isn't blurred along the axis that didn't need it.

   </details>

4. <!-- q: gap id="00565ebc" answers="bc5" -->
   Fill in the gap. Normal maps should use the block compression format ___, which stores two channels well and reconstructs z.

   <details><summary>Answer</summary>

   BC5. Compressing a normal map as BC1 gives visible lighting artefacts.

   </details>

5. <!-- q: open id="2920f63c" -->
   JPEG compresses better than BC formats. Why can't a GPU use JPEG for textures?

   <details><summary>Answer</summary>

   A GPU needs random access: it samples any texel at any time. BC formats use fixed-size blocks, so one block is decompressed in hardware at sample time. JPEG would have to be decompressed as a whole, so it is for storage, not sampling.

   </details>

---

## Before moving on
<!-- bite: 9a6ec41b-8ab6-482c-af64-0af9ec261855 -->

Transform, rasterise, shade, sample: that is the whole picture, one step at a time. **Next:** [[computer-graphics/32-the-gpu-graphics-pipeline|The GPU Graphics Pipeline]], how a graphics card runs all of these steps at once, and which of them you write yourself.

## Related
<!-- bite: 2d9ae25f-0428-4b86-bf12-30bc1ad7ba10 -->
- [[computer-graphics/30-shading-and-lighting|Shading and Lighting]] — what the textures feed
- [[computer-graphics/29-rasterisation|Rasterisation]] — antialiasing, the same sampling problem
- [[information-theory/01-what-information-is|Information Theory]] — sampling and band-limiting
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 2ceb2e43-9ca3-4a19-8c37-1ae0340898ad -->

**Level:** Intermediate. **Covers:** UV mapping, filtering, mipmaps, and why aliasing is a signal-processing problem rather than a graphics one.
