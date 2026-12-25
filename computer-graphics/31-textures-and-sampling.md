---
id: 2398a968-48d1-42eb-89ab-0bceec43eab7
---

# Textures and Sampling

**Real surfaces change colour from place to place, and textures are how graphics copies that.**

## Before you start
<!-- bite: 719debad-2396-4ed6-a15d-f62eebdbc031 -->

[[computer-graphics/26-geometry-and-meshes|Lesson 26]] stored UV coordinates per vertex when it introduced the mesh ([[computer-graphics/26-geometry-and-meshes|lesson 26]]); [[computer-graphics/29-rasterisation|lesson 29]] interpolated them across triangles like every other attribute ([[computer-graphics/29-rasterisation|lesson 29]]); [[computer-graphics/30-shading-and-lighting|lesson 30]]'s shading consumes the sampled colour, decoded from sRGB to linear ([[computer-graphics/30-shading-and-lighting|lesson 30]]). [[computer-graphics/25-how-rendering-works|Lesson 25]]'s warning — a pixel is an area, not a point — is the whole of the sampling problem in this lesson.

**After this lesson you will be able to:**
1. Bilinearly interpolate four texels at a sample point, by hand.
2. Choose a mip level from a pixel footprint, and say when anisotropic filtering is needed instead.
3. Map any $u$ coordinate under repeat, mirror and clamp wrap modes.
4. Cost a mip chain and a compressed texture in bytes, level by level.

## What textures and sampling are
<!-- bite: 0ea82c12-efd9-43db-a807-fb237cacea69 -->

A texture is an image wrapped onto the surface of a 3D object, like a label stuck onto a tin, and sampling is reading colours from that image at the right spots. It is how a game makes a plain box look like a wooden crate or a brick wall, without drawing every plank or brick.

Next: texture mapping.

## Think of it like this
<!-- bite: b76b7edb-f7c4-4748-914c-5877a27570d9 -->

A label stuck round a tin: the printed picture wraps the curved surface, and anywhere you look, the colour is whatever part of the label sits there. A texture is that label for a 3D shape, and sampling is reading the label at the exact spot your eye lands. Two wrinkles decide everything that follows: the label is made of printed dots (texels), so reading between dots means blending them; and from far away one screen pixel covers a whole patch of label, so reading a single dot is choosing badly.

**Where the analogy stops working.** A real label cannot repeat seamlessly, shrink its print for distant viewers, or be stored at a quarter of its size. The computer's label does all three — wrap modes, mipmaps and block compression below — and each trick has a price measured in seams, blur or artefacts.

## Terms used in textures and sampling
<!-- bite: 3c5029d9-b333-46d1-a3e1-53903844afce -->

1. **Texture**: This is per-surface data stored as an image — albedo colour most often, but normals, roughness and other maps too — looked up by coordinates rather than stored per vertex.
2. **Texel**: This is one stored sample in a texture, the texture-space counterpart of a pixel: the smallest unit sampling can address.
3. **UV coordinates**: These are the two coordinates, $u$ and $v$, at which a surface point looks up the texture — like $x$ and $y$ in the image, but glued to the surface and interpolated across triangles.
4. **Wrap mode**: This is what sampling does outside $[0, 1]$: repeat tiles the texture, mirror folds it back, clamp pins to the edge texel, border returns a fixed border colour.

## Terms used in textures and sampling: filtering
<!-- bite: 839f2520-fd9d-422a-9f6b-22efec427e4e -->

5. **Magnification**: This is when the texture is smaller than the screen area it covers — texels grow big on screen. **Minification** is the reverse: one pixel covers many texels, and point-sampling them shimmers.
6. **Filtering**: This is how a sample between texels is computed: nearest picks one, bilinear blends the four around the point, trilinear blends two mip levels.
7. **Mipmap**: This is one level of a precomputed pyramid of halved textures. Sampling picks the level where one texel is about one pixel, chosen from the footprint.
8. **Block compression**: This is fixed-ratio texture compression (BC, ETC, ASTC) decompressed a block at a time in hardware, so any texel stays randomly accessible.

## Texture mapping
<!-- bite: 28db6938-b739-4be8-8ee4-f46a4148b99d -->

**A texture is an image sampled across a surface**, indexed by **UV coordinates** stored per vertex and interpolated across the triangle.

**UV unwrapping** — flattening a 3D surface into 2D — is genuinely hard, because **you cannot flatten a sphere without distortion** (that's Gauss's *Theorema Egregium*, and it's why every world map lies). Real unwrapping cuts the mesh into charts and packs them, minimising stretch and seams.

**Wrap modes** at the edges: repeat, clamp, mirror, border. **Repeat plus a non-tiling texture gives visible seams**, which is why tileable textures are authored deliberately.

**Textures carry far more than colour now:** albedo, normal, roughness, metallic, ambient occlusion, height, emissive. **A "texture" is any per-surface data lookup.**

## Worked example 1: wrap modes on out-of-range coordinates
<!-- bite: b3a31780-b0e0-4baa-b3c0-746c73ee2d5d -->

**Formula.** Repeat: $u' = u - \lfloor u \rfloor$ (the fractional part, always in $[0, 1)$). Mirror: fold with period $2$ — reduce $u$ modulo $2$ into $[0, 2)$, then $u' = m$ if $m \le 1$, else $2 - m$. Clamp: $u' = \min(1, \max(0, u))$.

**Knowns:** two sampled coordinates, $u = -0.25$ (before the texture) and $u = 1.25$ (past it).

**Unknowns:** the in-range coordinate each mode samples, for both $u$ values $= ?$

![Wrap modes at u = -0.25 and u = 1.25. Repeat wraps into [0, 1]: 0.75 and 0.25. Mirror folds back: 0.25 and 0.75. Clamp pins to the edge: 0 and 1. The same texture repeats or folds, but the samples land in different places](images/part2-texture-wrap.svg)

## Worked example 1 continued: negative coordinates floor, they do not truncate
<!-- bite: 3e988742-132e-4a8a-862e-8167558f3b34 -->

**Put in the values.** Repeat: $-0.25 - \lfloor -0.25 \rfloor = -0.25 - (-1) = \mathbf{0.75}$; and $1.25 - 1 = \mathbf{0.25}$. The floor matters: truncating $-0.25$ toward zero would give $-0.25$, still out of range.

Mirror: $-0.25$ modulo $2$ is $1.75$, past the fold at $1$, so $u' = 2 - 1.75 = \mathbf{0.25}$ — the texture reflected back, reading as if the negative side were a mirrored copy. And $1.25$: modulo $2$ is $1.25$, fold gives $2 - 1.25 = \mathbf{0.75}$.

Clamp: $-0.25 \to \mathbf{0}$; $1.25 \to \mathbf{1}$ — the edge texel stretched forever.

| $u$ | Repeat | Mirror | Clamp |
|---|---|---|---|
| $-0.25$ | $\mathbf{0.75}$ | $\mathbf{0.25}$ | $\mathbf{0}$ |
| $1.25$ | $\mathbf{0.25}$ | $\mathbf{0.75}$ | $\mathbf{1}$ |

Repeat and mirror trade places between the two rows — same texture, samples landing in mirrored spots. Which is right is an authoring choice: repeat for tiling floors, mirror when seams must hide, clamp for labels and decals that must not tile at all.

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

## Worked example 2: bilinear interpolation of four texels
<!-- bite: 77091c1c-8d1f-4b4f-bfa3-3927991b0581 -->

**Formula.** With texel centres at integer coordinates, blend along the bottom row by the fractional $x$, along the top row likewise, then blend the two by the fractional $y$ — the same three line formulas as [[computer-graphics/27-procedural-modelling|lesson 27]]'s value noise, on stored values instead of random ones.

**Knowns:** four texel centres: $(0,0) = 200$, $(1,0) = 100$, $(0,1) = 50$, $(1,1) = 0$ (greyscale values). Sample point $(0.25, 0.5)$.

**Unknowns:** bottom-row mix $= ?$; top-row mix $= ?$; final sample $= ?$

![Bilinear filtering of four texels with values 200, 100, 50 and 0 at their centres. At the sample point (0.25, 0.5): along the bottom row the mix is 175, along the top row 37.5, and halfway up between them the result is 106.25](images/part2-texture-bilinear.svg)

## Worked example 2 continued: three blends, nearest would lie
<!-- bite: c835a904-31b6-4b94-ab14-7fa9ddc513f2 -->

**Put in the values.** Bottom row, a quarter of the way from $200$ toward $100$: $200 + 0.25 \times (100 - 200) = 200 - 25 = \mathbf{175}$.

Top row: $50 + 0.25 \times (0 - 50) = 50 - 12.5 = \mathbf{37.5}$.

Halfway up ($y$ fraction $0.5$): $175 + 0.5 \times (37.5 - 175) = 175 - 68.75 = \mathbf{106.25}$.

Nearest-texel filtering would instead return the single closest centre — $(0,0)$ at distance $\sqrt{0.25^2 + 0.5^2}$, value **200** — nearly double the blended answer. That jumpiness as a sample point crosses a midpoint between texels is exactly the blockiness nearest filtering shows under magnification, and exactly what the four-texel blend removes.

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

## Worked example 3: choosing the level from the footprint
<!-- bite: 772a3878-6834-45c7-916d-38a8d65e2587 -->

**Formula.** Level $\approx \log_2(\text{texels per pixel along the worst axis})$: each mip level halves the texture, so covering $2^k$ texels per pixel needs level $k$ for one texel $\approx$ one pixel.

**Knowns:** a $512 \times 512$ texture. Case A: a pixel footprint of $32 \times 32$ texels (a distant wall, square-on). Case B: a floor at a glancing angle, footprint $64 \times 4$ texels.

**Unknowns:** the trilinear level for each case $= ?$; what anisotropic filtering does differently for case B $= ?$

![Choosing a mip level from the footprint. A pixel covering 32 by 32 texels selects level 5 of a 512 texture, where one texel is 16 by 16: texel about pixel. A stretched footprint 64 by 4 selects level 6 from the worst axis under trilinear filtering, blurring the sharp axis too; anisotropic filtering samples along the long axis at a sharper level](images/part2-texture-mip-choice.svg)

## Worked example 3 continued: the worst axis decides, anisotropic protests
<!-- bite: 4320e836-6013-4fdf-8feb-4e3c49bcdc45 -->

**Put in the values.** Case A: $\log_2 32 = \mathbf{5}$. Level $5$ of $512$ is $512 / 2^5 = 16 \times 16$ texels — across the footprint, one level-5 texel spans the same screen area as the $32$ level-0 texels it replaces. Texel $\approx$ pixel, as required; trilinear blends levels $5$ and $6$ at the boundary.

Case B: worst axis is $64$, so level $= \log_2 64 = \mathbf{6}$ ($8 \times 8$). But the short axis only had $4$ texels per pixel — level $6$ blurs it $16\times$ more than needed. That smear along the floor toward the horizon is the square-footprint assumption from the bite below, priced.

Anisotropic filtering keeps the sharp axis sharp: it samples several points stretched along the $64$-texel direction at around level $5$, covering the long footprint with texel-sized samples instead of one blurred sample. Same footprint, no smear — which is why the practical notes below put it on by default.

## Seeing a mipmap pyramid
<!-- bite: 77e855ce-6847-42e5-8db8-fed0f423592e -->

A real 16 × 16 checker, averaged down level by level. By level 2 the fine checker has blurred to grey, which is exactly what a distant surface should show instead of shimmering.

![Mipmap levels of a checker texture: 16 by 16, 8 by 8, then 4, 2 and 1 texels, each half the size of the last; by level 2 the checker has averaged to grey.](images/mipmap-pyramid.svg)

## Worked example 4: costing a whole mip chain
<!-- bite: 294ef278-7fd6-4d3b-90d6-55f83a3b1735 -->

**Formula.** Chain texels $= \sum_{\text{levels}} (\text{width} \times \text{height})$ down to $1 \times 1$; bytes $=$ texels $\times$ bytes per texel. The level sizes form the geometric series behind the $4/3$ in the mipmaps bite.

**Knowns:** a $256 \times 256$ RGBA texture, $4$ bytes per texel, full chain to $1 \times 1$.

**Unknowns:** texels per level and in total $= ?$; level-0 bytes $= ?$; whole-chain bytes $= ?$

![Mip chain memory for a 256 by 256 RGBA texture at 4 bytes per texel. Level 0 is 262144 bytes. All nine levels down to 1 by 1 total 87381 texels, 349524 bytes: one third more than level 0 alone, the 4/3 of the geometric series](images/part2-texture-mip-memory.svg)

## Worked example 4 continued: a third more, to the byte
<!-- bite: 98278189-c211-45f6-b3b3-421f9dc65876 -->

**Put in the values.** Levels: $256^2 + 128^2 + 64^2 + 32^2 + 16^2 + 8^2 + 4^2 + 2^2 + 1^2 = 65536 + 16384 + 4096 + 1024 + 256 + 64 + 16 + 4 + 1 = \mathbf{87381}$ texels.

Level 0 alone: $65536 \times 4 = \mathbf{262144}$ bytes. Whole chain: $87381 \times 4 = \mathbf{349524}$ bytes. Extra: $349524 - 262144 = 87380$ bytes $\approx \mathbf{+33\%}$ — the $4/3$ rule, exact here because the chain happens to bottom out at $1 \times 1$ with no rounding.

That third is the price of every distant surface reading a cache-sized texture instead of shimmering — and with streaming (below), the levels you actually hold in memory at once are usually far fewer than the whole chain.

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

## Worked example 5: costing compression, level 0
<!-- bite: 48ab0144-52f4-4a7c-81d6-c12359eb53d7 -->

**Formula.** Bytes $=$ texels $\times$ bits-per-texel $/ 8$. Ratios in the table are against $32$-bit RGBA: $8{:}1$ means $4$ bits per texel, $4{:}1$ means $8$.

**Knowns:** a $1024 \times 1024$ texture ($1024^2 = 1048576$ texels), level 0 only. Three stores: uncompressed RGBA ($4$ bytes/texel), BC7 ($8$ bits/texel), BC1 ($4$ bits/texel).

**Unknowns:** bytes in each store $= ?$

![Memory for a 1024 by 1024 texture at level 0. Uncompressed RGBA at 4 bytes per texel: 4194304 bytes (4 MiB). BC1 at 4 bits per texel: 524288 bytes (8 to 1). BC7 at 8 bits per texel: 1048576 bytes (4 to 1). Fixed block sizes keep every texel randomly accessible](images/part2-texture-compression.svg)

## Worked example 5 continued: eight to one, still random access
<!-- bite: 83fc9254-f048-4937-a7c9-334290cdbbee -->

**Put in the values.** Uncompressed: $1048576 \times 4 = \mathbf{4194304}$ bytes ($4$ MiB). BC7: $1048576 \times 8 / 8 = \mathbf{1048576}$ bytes ($1$ MiB, the $4{:}1$ row). BC1: $1048576 \times 4 / 8 = \mathbf{524288}$ bytes ($\frac{1}{2}$ MiB, the $8{:}1$ row).

Same picture, a factor of eight between the stores — and any single texel is still one block-decode away, which is the property JPEG-style whole-image compression cannot offer a sampler. Add the mip chain (worked example 4) and multiply each by $4/3$: the BC1 chain is about $699$ KB against the uncompressed chain's $5.6$ MB. Texture memory is usually the largest consumer in a game (below) precisely because these four numbers, times thousands of textures, are where the gigabytes live.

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

## Common pitfalls
<!-- bite: bb2f04c7-e5cc-4c0c-b67a-3951b716b59d -->

1. **Point-sampling a minified texture.** One texel per pixel when a pixel covers $32 \times 32$ texels aliases into shimmer and moiré (worked example 3). The fix is pre-filtering (mipmaps), not a sharper single sample.
2. **Averaging mipmaps in sRGB space.** Downsampling stored sRGB bytes directly averages the wrong numbers and the mips come out too dark — generate mips in linear, as [[computer-graphics/30-shading-and-lighting|lesson 30]]'s colour-space rule demands.
3. **Truncating negative UVs toward zero.** Repeat wrapping needs the floor: $-0.25$ wraps to $0.75$, not $-0.25$ (worked example 1). The tear shows along the axes wherever UVs go negative.

## Common pitfalls: formats and maps
<!-- bite: b6925988-8375-4508-bdc3-1250fe747d5b -->

4. **Filtering data textures as if they were colour.** Bilinear-blending an ID or index map invents IDs that do not exist; sRGB-decoding a normal map bends every normal. Nearest for indices, linear for data — colour rules do not apply off-colour.
5. **Packing an atlas without padding.** Mips shrink each entry toward its centre and pull neighbours in at the seams — bleeding. Pad entries by the mip chain's border, or use texture arrays.
6. **Reaching for JPEG because it compresses better.** A sampler needs random access to any texel; block formats decode one fixed block at a time. JPEG whole-image decompression makes per-texel sampling impossible — storage format, not GPU format.

## Limits: what filtering cannot recover
<!-- bite: e40a9d8c-a771-40e3-bb03-61a837089636 -->

- **Mipmaps assume square footprints.** Trilinear blur follows the worst axis (worked example 3); anisotropic filtering buys the sharp axis back with several samples, at a cost that scales with the anisotropy ratio.
- **Pre-filtering throws detail away on purpose.** A mip level is an average: the checker of the pyramid picture is honestly grey by level 2 when distant, and honestly gone when near again — popping at level switches is the visible price, softened by trilinear blending.
- **Compression is lossy below the block.** BC artifacts in smooth gradients and normal maps (wrong format, [[computer-graphics/30-shading-and-lighting|lesson 30]]) are baked into the stored texture; no filtering at sample time can recover what the encoder discarded.

## Practice — independent tasks
<!-- bite: 6235a7c6-f133-4338-9df9-465263f659f5 -->

1. **Bilinear, other corner** — texels $(0,0)=80$, $(1,0)=160$, $(0,1)=240$, $(1,1)=40$; sample at $(0.75, 0.25)$. **Done when** bottom $= 140$, top $= 90$, and the result is $140 + 0.25 \times (90 - 140) = 127.5$.
2. **Wrap a deeper negative** — $u = -2.25$ under repeat, mirror and clamp. **Done when** repeat gives $0.75$ (floor is $-3$), mirror gives $0.25$ (mod $2$ is $1.75$, folded), and clamp gives $0$.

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

## Check your understanding: worked problems
<!-- bite: 57692ed0-ab46-44ea-995a-41d6b1462883 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="8d988f41" answer="150" -->
   Bilinear sample at $(0.5, 0.5)$ from texels $(0,0)=100$, $(1,0)=200$, $(0,1)=200$, $(1,1)=100$. What is the value?

   <details><summary>Answer</summary>

   Bottom $= 100 + 0.5 \times 100 = 150$; top $= 200 + 0.5 \times (-100) = 150$; halfway between equal rows is $150$.

   </details>

2. <!-- q: exact id="10d249c3" answer="6" -->
   A pixel footprint covers $64 \times 64$ texels of a $1024$ texture. Which mip level has about one texel per pixel?

   <details><summary>Answer</summary>

   Level $= \log_2 64 = 6$. Level 6 is $1024 / 64 = 16 \times 16$ texels.

   </details>

3. <!-- q: exact id="5e85acbb" answer="0.25" -->
   Under mirror wrapping, what coordinate does $u = 2.25$ sample?

   <details><summary>Answer</summary>

   Modulo $2$, $2.25$ reduces to $0.25$, which is inside $[0, 1]$, so no fold applies this period: it samples **0.25**. (At $u = 1.25$ the fold *would* apply, giving $0.75$ — worked example 1.)

   </details>

4. <!-- q: exact id="14f947e0" answer="262144" -->
   A $512 \times 512$ texture is stored at level 0 in BC7 at $8$ bits per texel. How many bytes is level 0?

   <details><summary>Answer</summary>

   Texels $= 512 \times 512 = 262144$; at $8$ bits $= 1$ byte per texel, **262144 bytes**. Uncompressed RGBA would be $4\times$ this, $1048576$ bytes.

   </details>

5. <!-- q: exact id="ce9dbb95" answer="87381" -->
   How many texels are in the full mip chain (down to $1 \times 1$) of a $256 \times 256$ texture?

   <details><summary>Answer</summary>

   $65536 + 16384 + 4096 + 1024 + 256 + 64 + 16 + 4 + 1 = 87381$ texels, about a third more than level 0's $65536$.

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

**Level:** Intermediate. **Covers:** UV mapping, filtering, mipmaps, and why aliasing is a signal-processing problem rather than a graphics one, in five worked examples (wrap modes on $-0.25$ and $1.25$; bilinear filtering of four texels to $106.25$; mip level from a $32 \times 32$ and a $64 \times 4$ footprint, with anisotropic filtering for the stretched case; a full $256$ mip chain costed to $349524$ bytes; a $1024$ texture costed uncompressed, BC7 and BC1), each pictured in `scripts/diagrams/cg_part2.py` (`texture_wrap_modes`, `texture_bilinear`, `texture_mip_choice`, `texture_mip_memory`, `texture_compression_memory`). Brought to standard: Before you start, an everyday picture, numbered terms, pitfalls and limits, and the quiz taken from 5 to 10 questions with a worked-problems set.
