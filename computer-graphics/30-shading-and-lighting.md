---
id: 3a9c6d41-efb4-4bfa-81fe-7b95421f41ad
---

# Shading and Lighting

**Shading is working out what colour each point on a surface should be, based on the lights, the material and where the viewer is standing.**

## Before you start
<!-- bite: 4afa9b73-7b5c-49ac-b478-19fa55d4cc42 -->

[[computer-graphics/25-how-rendering-works|Lesson 25]] wrote down the equation both renderers approximate ([[computer-graphics/25-how-rendering-works|lesson 25]]); this lesson prices it for direct light only. The dot product that measures how squarely light strikes a surface is from [[computer-graphics/13-vectors-in-graphics-3|lesson 13]], refreshed here with fresh vectors. And shading runs per fragment, on the interpolated data [[computer-graphics/29-rasterisation|lesson 29]] handed over — normals included, renormalised, as [[computer-graphics/28-the-transform-pipeline|lesson 28]]'s normal matrix left them.

**After this lesson you will be able to:**
1. Compute a Lambertian colour from a normal, a light direction, an albedo and an intensity, channel by channel.
2. Sum two lights at a point, with the behind-the-surface clamp applied per light.
3. Compute a specular term both ways — Phong's $\mathbf{r} \cdot \mathbf{v}$ and Blinn–Phong's $\mathbf{n} \cdot \mathbf{h}$ — and say why they differ.
4. Apply Schlick's Fresnel at a stated angle, and convert a mid-grey between sRGB and linear without darkening it.

## What shading is
<!-- bite: ec8ccb46-6eb0-43ca-93f4-779949ef6f12 -->

Rasterisation found the pixel. Now what colour is it? Shading answers that. It is why a ball in a game looks round, with a bright side facing the light and a darker side away from it.

Next: the question shading answers.

## Think of it like this
<!-- bite: 00b1ca65-fe7f-4e04-a5c9-cf8f1c3bdb4f -->

Shine a torch at a ball. A bright patch faces the torch, the colour fades around the curve, and the far side sits in its own shadow — nobody painted that gradient; the ball's roundness and the torch's direction made it. Shading is computing that gradient point by point: how squarely each point faces the light, how the material scatters what it catches, and whether the viewer stands where a reflection would land.

**Where the analogy stops working.** A real ball also receives light bounced off the table and the wall. Shading in this lesson is *direct* lighting only — light straight from each lamp — which is the rendering equation with every bounce after the first thrown away. [[computer-graphics/33-ray-tracing-and-path-tracing|Lesson 33]] buys the bounces back, at a price.

## Terms used in shading
<!-- bite: 0e8389f2-7ca4-43ec-bf62-58c5c964d14b -->

1. **Shading**: This is working out the colour at a surface point from its normal, the material there, the lights and the viewer.
2. **Normal**: This is the unit vector pointing straight out of the surface at a point. Almost every shading formula is a dot product involving the normal.
3. **BRDF**: This is the bidirectional reflectance distribution function from [[computer-graphics/25-how-rendering-works|lesson 25]] — how a material turns incoming light into outgoing light, as a function of both directions. Choosing a shading model is choosing a BRDF.
4. **Diffuse**: This is light scattered roughly equally in all directions, the matte component. Lambert's law, $L_o = \frac{\rho}{\pi} L_i \max(0, \mathbf{n} \cdot \mathbf{l})$ with albedo $\rho$, is the standard diffuse term.

## Terms used in shading: specular and materials
<!-- bite: 2cee766b-9228-4913-a56f-33dd3d1c1ec7 -->

5. **Specular**: This is the mirror-like component: light reflected in a preferred direction, producing a highlight where the reflection meets the eye.
6. **Halfway vector**: This is $\mathbf{h}$, the normalised sum of the light and view directions. Blinn–Phong tests specular strength with $\mathbf{n} \cdot \mathbf{h}$ instead of reflecting the light.
7. **Albedo**: This is the material's base colour — the diffuse reflectance, or the specular tint for a metal. In the metallic-roughness workflow, metallic (0 dielectric, 1 metal) and roughness (0 mirror, 1 matte) sit beside it.
8. **Tone mapping**: This is compressing HDR linear radiance, which has no upper bound, into the 8-bit nonlinear range a display can show.

## The question
<!-- bite: e8bd660b-b8af-4430-bab4-622341828736 -->

**Given a surface point, its normal, the light, and the viewer — what colour?**

**The answer is the rendering equation restricted to direct lighting:**

$$L_o = \sum_{\text{lights}} f_r(\omega_i, \omega_o)\, L_i\,(\omega_i\cdot\mathbf{n})$$

**Everything below is a choice of $f_r$** — the BRDF. → [[computer-graphics/25-how-rendering-works|The Rendering Equation]]

## Seeing the $\mathbf{n} \cdot \mathbf{l}$ term
<!-- bite: 1046ed96-e230-4152-89ba-edfaca1c5cf4 -->

![Diffuse lighting with N pointing straight up. Light overhead: N dot L = 1, brightness 1. Light 60 degrees up: 0.866. Light 30 degrees up: 0.5. Light below the surface: N dot L is negative, about minus 0.342, so the brightness is 0.](images/vec-lambert.svg)

The cosine every model below shares. Light straight overhead counts fully, light 30° above the surface counts 0.5, and light from below the surface counts 0: that is the $\max(0, \cdot)$.

## The classical models
<!-- bite: cffeacd0-e0a7-4de0-8eed-fabe19b3e74a -->

**Lambertian (diffuse)** — light scatters equally in all directions:

$$L_o = \frac{\rho}{\pi}\,L_i\,\max(0, \mathbf{n}\cdot\mathbf{l})$$

> **The $\mathbf{n}\cdot\mathbf{l}$ term is the whole of basic shading**, and it's geometry rather than optics: **a surface at a glancing angle catches light spread over a larger area, so less lands per unit area.** Lambert's cosine law.

**Phong specular** — a highlight from the reflected direction:

$$L_{\text{spec}} = k_s\,(\mathbf{r}\cdot\mathbf{v})^{\alpha}$$

## Worked example 1: Lambertian colour, channel by channel
<!-- bite: ec082143-9b94-43c2-bfe7-2d250ff6d6d0 -->

**Formula.** $L_o = \dfrac{\rho}{\pi} L_i \max(0, \mathbf{n} \cdot \mathbf{l})$, applied per colour channel with the albedo $\rho$ and light colour $L_i$ as channel values.

**Knowns:** normal $\mathbf{n} = (0, 0, 1)$. Light direction $\mathbf{l} = (0.6, 0, 0.8)$ — already unit length, since $0.6^2 + 0.8^2 = 1$ — pointing *toward* the light. White light with $L_i = \pi$. Albedo $\rho = (0.8, 0.2, 0.1)$.

**Unknowns:** $\mathbf{n} \cdot \mathbf{l} = ?$; $L_o$ per channel $= ?$

![Lambertian shading at one point. Normal (0, 0, 1), light direction (0.6, 0, 0.8) already unit length, dot product 0.8. With white light of intensity pi and albedo (0.8, 0.2, 0.1), the pi cancels and each channel is albedo times 0.8: (0.64, 0.16, 0.08)](images/part2-shading-lambert-colour.svg)

## Worked example 1 continued: the pi cancels, the dot does not
<!-- bite: ce983a33-47c5-49db-8393-23d3e6087815 -->

**Put in the values.** Dot product: $\mathbf{n} \cdot \mathbf{l} = 0 \times 0.6 + 0 \times 0 + 1 \times 0.8 = \mathbf{0.8}$, positive, so the clamp changes nothing here.

Per channel, $L_o = \frac{\rho}{\pi} \times \pi \times 0.8 = \rho \times 0.8$: red $0.8 \times 0.8 = \mathbf{0.64}$; green $0.2 \times 0.8 = \mathbf{0.16}$; blue $0.1 \times 0.8 = \mathbf{0.08}$. Colour: **(0.64, 0.16, 0.08)** — the albedo, dimmed to $80\%$ by the slant. Slant the light further and every channel scales by the same dot; the clamp only bites at $90^\circ$, where the point turns its back on the light entirely.

## Worked example 2: two lights at one point
<!-- bite: 556a1eac-5cd9-4164-b849-fc619856e150 -->

**Formula.** $L_o = \sum_{\text{lights}} \dfrac{\rho}{\pi} L_i \max(0, \mathbf{n} \cdot \mathbf{l})$ — the Lambert term per light, summed. (Lambertian BRDF, both lights direct.)

**Knowns:** same normal $\mathbf{n} = (0, 0, 1)$; grey albedo $\rho = (0.5, 0.5, 0.5)$. Light A: white, $L_i = \pi$, $\mathbf{n} \cdot \mathbf{l}_A = 0.8$. Light B: tinted $(1, 0.5, 0)$, $L_i = \pi$ per channel, $\mathbf{n} \cdot \mathbf{l}_B = 0.6$.

**Unknowns:** each light's contribution $= ?$; the total $= ?$

![Two lights summed at one point, grey albedo 0.5. Light A white, dot 0.8, contributes 0.4 per channel. Light B tinted (1, 0.5, 0), dot 0.6, contributes (0.3, 0.15, 0). The sum is (0.7, 0.55, 0.4). A third light behind the surface would add 0 through the max(0, dot) clamp](images/part2-shading-two-lights.svg)

## Worked example 2 continued: sum, then clamp each light
<!-- bite: 2b872c67-fdf6-4141-9fea-9b4641cc3a19 -->

**Put in the values.** (The $\pi$ cancels per light as before.) Light A: $0.5 \times 0.8 \times (1, 1, 1) = \mathbf{(0.4, 0.4, 0.4)}$.

Light B: $0.5 \times 0.6 \times (1, 0.5, 0) = 0.3 \times (1, 0.5, 0) = \mathbf{(0.3, 0.15, 0)}$.

Total: $(0.4 + 0.3,\ 0.4 + 0.15,\ 0.4 + 0) = \mathbf{(0.7,\ 0.55,\ 0.4)}$.

The clamp lives *inside* the sum: a third light behind the surface ($\mathbf{n} \cdot \mathbf{l} < 0$) contributes $\max(0, \cdot) = 0$ and leaves the total untouched — it does not subtract. That is why a scene with many lights costs linearly in light count per fragment in forward rendering ([[computer-graphics/29-rasterisation|lesson 29]]), and why deferred shading's reordering matters.

## Blinn–Phong
<!-- bite: 5a30264c-8f8e-44a0-9e1e-631f7e09652a -->

**Blinn–Phong** uses the halfway vector $\mathbf{h} = \frac{\mathbf{l}+\mathbf{v}}{\|\mathbf{l}+\mathbf{v}\|}$ instead — **cheaper and closer to measured reality** at grazing angles.

**Flat, Gouraud and Phong shading** are about *where* you evaluate, not which model:

| | Evaluated | Result |
|---|---|---|
| **Flat** | per triangle | faceted |
| **Gouraud** | per vertex, interpolated | **misses highlights inside triangles** |
| **Phong** | per fragment | correct, standard now |

**Gouraud's failure is visible:** a specular highlight falling in the middle of a large triangle disappears entirely, because it was never sampled at a vertex. **Per-fragment shading is standard now precisely because of this.**

## Seeing the shading vectors
<!-- bite: b334d566-540f-4748-b0ef-b154a72dbbbe -->

All the vectors the formulas use, at one surface point. Diffuse light only needs n and l. Phong’s highlight compares the reflection r with the view direction v; Blinn–Phong compares the halfway vector h with n.

![At a point on a surface: the normal n points straight up, l points to the light, v to the viewer, r is l reflected about n, and h lies halfway between l and v.](images/phong-vectors.svg)

## Worked example 3: one highlight, computed both ways
<!-- bite: c1c7b004-d015-4dbc-8fa9-8585f76e8025 -->

**Formula.** Phong: $L_{\text{spec}} = k_s (\mathbf{r} \cdot \mathbf{v})^{\alpha}$ with $\mathbf{r} = 2(\mathbf{n} \cdot \mathbf{l})\mathbf{n} - \mathbf{l}$. Blinn–Phong: $k_s (\mathbf{n} \cdot \mathbf{h})^{\alpha}$ with $\mathbf{h} = \frac{\mathbf{l} + \mathbf{v}}{\|\mathbf{l} + \mathbf{v}\|}$.

**Knowns:** $\mathbf{n} = (0, 0, 1)$; light $\mathbf{l} = (0.6, 0, 0.8)$; viewer overhead, $\mathbf{v} = (0, 0, 1)$; $k_s = 0.4$; shininess $\alpha = 16$.

**Unknowns:** $\mathbf{h}$ and $\mathbf{n} \cdot \mathbf{h} = ?$; Blinn–Phong term $= ?$; $\mathbf{r}$ and $\mathbf{r} \cdot \mathbf{v} = ?$; Phong term $= ?$

![Specular terms at one point with normal up, light direction (0.6, 0, 0.8), viewer overhead (0, 0, 1). The halfway vector is (0.32, 0, 0.95), so n dot h is 0.949 and Blinn-Phong gives 0.4 times 0.949 to the 16 = 0.172. The reflection vector is (-0.6, 0, 0.8), r dot v is 0.8, and Phong gives 0.4 times 0.8 to the 16 = 0.011](images/part2-shading-specular.svg)

## Worked example 3 continued: halfway stays near the normal
<!-- bite: 5406b2c0-1673-46c2-bb80-a6d231dbba2d -->

**Put in the values.** Halfway vector: $\mathbf{l} + \mathbf{v} = (0.6, 0, 1.8)$, length $\sqrt{0.36 + 3.24} = \sqrt{3.6} \approx 1.897$, so $\mathbf{h} \approx (0.316, 0, 0.949)$ and $\mathbf{n} \cdot \mathbf{h} = \mathbf{0.949}$. Blinn–Phong: $0.4 \times 0.949^{16} \approx 0.4 \times 0.430 = \mathbf{0.172}$.

Reflection: $\mathbf{n} \cdot \mathbf{l} = 0.8$, so $\mathbf{r} = 2(0.8)(0,0,1) - (0.6, 0, 0.8) = \mathbf{(-0.6, 0, 0.8)}$, and $\mathbf{r} \cdot \mathbf{v} = 0.8$ (the viewer is overhead). Phong: $0.4 \times 0.8^{16} = 0.4 \times 0.0281 = \mathbf{0.011}$.

Same light, same viewer, same $k_s$ and shininess — a highlight $15\times$ stronger in Blinn–Phong, because $\mathbf{h}$ only swung partway from $\mathbf{n}$ while $\mathbf{r}$ swung fully away from $\mathbf{v}$. That is the grazing behaviour the bite above credits Blinn–Phong with, visible in one pair of numbers. (Shininess is not directly comparable between the two models — in practice each is tuned to match — but the *shape* difference at grazing angles is real.)

## Physically based rendering
<!-- bite: 4fb52ffb-7ae1-49ae-934c-49ff3b9b68e7 -->

**The shift, roughly 2012 onwards, that made materials look consistent.**

> **The core idea: obey physics.** Energy conservation (a surface can't reflect more light than it receives), reciprocity, and parameters that describe *materials* rather than *appearance under this light*.
>
> **The practical payoff is enormous: an asset authored once looks right in every lighting environment.** Before PBR, artists tuned specular values per scene, and a model that looked good outdoors looked wrong indoors. **PBR decoupled material from lighting**, which is why it became universal so quickly.

**The metallic-roughness workflow** — the parameters you'll see everywhere:

| Parameter | Meaning |
|---|---|
| **Base colour / albedo** | diffuse colour (or specular tint, if metal) |
| **Metallic** | 0 = dielectric, 1 = metal. **Essentially binary** |
| **Roughness** | 0 = mirror, 1 = fully diffuse |
| **Normal map** | surface detail |
| **Ambient occlusion** | baked local shadowing |

## Metals and dielectrics
<!-- bite: 3eca88e5-a0aa-4852-a54d-c3ac61dafe7f -->

**Metals and dielectrics differ physically:** metals have no diffuse component (light is absorbed or reflected at the surface) and **tint their specular reflection**; dielectrics have white specular and coloured diffuse. **That's why metallic is nearly binary** — intermediate values are physically meaningless and used only for blending at material boundaries.

## The Cook–Torrance BRDF
<!-- bite: 570204b0-40f2-407c-a870-4fd6af3cc581 -->

**The microfacet model behind essentially every modern renderer.**

**The idea: a rough surface is a field of tiny perfect mirrors.** Roughness controls their distribution.

$$f_r = \underbrace{\frac{k_d\,c}{\pi}}_{\text{diffuse}} + \underbrace{\frac{D\,F\,G}{4(\mathbf{n}\cdot\mathbf{l})(\mathbf{n}\cdot\mathbf{v})}}_{\text{specular}}$$

**$D$ — normal distribution.** How many microfacets point toward $\mathbf{h}$. **GGX/Trowbridge–Reitz is the standard**, chosen over Beckmann for its longer tails — which match measured materials better and give the characteristic soft highlight falloff.

## Seeing microfacets
<!-- bite: bae1681f-e2de-49ef-859b-cd94c408810e -->

![The microfacet idea behind Cook-Torrance. Light comes in at 45 degrees from the left and the viewer is at 45 degrees on the right, so the half vector h points straight up. Only tiny facets whose normal lies near h reflect light to the viewer. On a smooth surface all 8 facets do, giving a small bright highlight; on a rough surface only 1 of 8 does, and the rest send light elsewhere, giving a wide dim highlight](images/sweep-microfacets.svg)

Light from the left at 45° and the viewer on the right at 45°, so $\mathbf{h}$ points straight up. Only facets whose normals point along $\mathbf{h}$ send light to the viewer: all 8 on the smooth surface, 1 of 8 on the rough one. $D$ measures that share.

## Cook–Torrance: the Fresnel and geometry terms
<!-- bite: 86688a6f-5760-4677-b98a-3ee15058e690 -->

**$F$ — Fresnel.** Reflectance rises toward grazing angles.

> **Fresnel is why every surface becomes mirror-like at a glancing angle.** Look along a rough wooden table toward a window and you'll see a reflection you can't see looking straight down. **Schlick's approximation** — $F_0 + (1-F_0)(1-\cos\theta)^5$ — is cheap and accurate enough that it's universal.

**$G$ — geometry/shadowing.** Microfacets occluding each other at grazing angles. Smith's formulation is standard.

## Worked example 4: Schlick's Fresnel at three angles
<!-- bite: 9ee45d83-d968-4014-a616-4ccbdd2733c9 -->

**Formula.** $F = F_0 + (1 - F_0)(1 - \cos\theta)^5$, where $\theta$ is the angle between view (or light) direction and normal, so $\cos\theta = \mathbf{n} \cdot \mathbf{v}$.

**Knowns:** a dielectric with $F_0 = 0.04$. Three viewing angles: head-on ($\cos\theta = 1$), $60^\circ$ ($\cos\theta = 0.5$), near grazing ($\cos\theta = 0.1$).

**Unknowns:** $F$ at each angle $= ?$

![Schlick Fresnel for a dielectric with F0 = 0.04. Head-on (cosine 1) reflectance is 0.04. At 60 degrees (cosine 0.5) it is 0.07. Near grazing (cosine 0.1) it is 0.607. Reflectance barely moves until the angle grows, then rushes to 1 at grazing](images/part2-shading-fresnel.svg)

## Worked example 4 continued: flat, then a rush to 1
<!-- bite: beb449cf-4219-470c-8a9a-d5ca3e627634 -->

**Put in the values.** Head-on: $F = 0.04 + 0.96 \times (1 - 1)^5 = \mathbf{0.04}$.

At $60^\circ$: $F = 0.04 + 0.96 \times (0.5)^5 = 0.04 + 0.96 / 32 = 0.04 + 0.03 = \mathbf{0.07}$.

Near grazing: $F = 0.04 + 0.96 \times (0.9)^5 = 0.04 + 0.96 \times 0.59049 = 0.04 + 0.567 = \mathbf{0.607}$.

From head-on to $60^\circ$ the reflectance barely moved ($0.04 \to 0.07$); the last stretch to grazing multiplied it fifteen-fold. That fifth power is why a wooden table shows a window reflection only when you look along it, and why every surface in a PBR renderer turns mirror-like at glancing angles whether the artist asked or not.

## Image-based lighting
<!-- bite: 41db191c-a211-4a01-b00a-3b147466f90e -->

**Real environments don't have three point lights.**

**IBL uses an environment map — a captured or rendered panorama — as the light source**, which is what makes PBR materials actually look right.

**Split into two precomputed pieces:**

**Irradiance map** — the diffuse contribution, convolved with a cosine lobe. **A tiny cubemap** (32×32 is plenty).

**Prefiltered environment map** — the specular contribution, with **roughness in the mip levels.** Rougher surfaces sample blurrier mips.

**Plus a BRDF lookup table**, precomputed once for all materials — the split-sum approximation from Epic's 2013 course notes, which is what made real-time IBL practical.

**HDR is essential here.** A light source is thousands of times brighter than a wall; **8-bit textures cannot represent that**, and clamping destroys the highlights that make reflections read as reflections.

## Shadows
<!-- bite: 2eddc275-54ee-4e40-b40b-818a75fe0eff -->

**Rasterisation's fundamental weakness** — a fragment can't see other geometry. → [[computer-graphics/25-how-rendering-works|How Rendering Works]]

**Shadow mapping** is the standard workaround:

1. **Render depth from the light's point of view**
2. **When shading, transform the fragment into light space and compare depths**
3. **Farther than the stored depth → in shadow**

**The problems, all of which have named workarounds:**

## Shadow problems: acne and peter-panning
<!-- bite: dda327f5-bd63-4064-9a66-5fd87bbc2069 -->

**Shadow acne** — self-shadowing from depth quantisation. **Fixed with a depth bias**, which causes **peter-panning** (shadows detaching from objects). **Normal-offset bias and slope-scaled bias** are better; front-face culling in the shadow pass helps.

**Aliasing** — the shadow map has fixed resolution. **Cascaded shadow maps** use several maps at different scales for the view frustum — **standard for directional lights and outdoor scenes.**

**Hard edges** — a real penumbra needs an area light. **PCF** (percentage-closer filtering) samples several depths and averages; **PCSS** varies the filter width by estimated blocker distance for contact-hardening.

## Shadows from point lights, and softer shadows
<!-- bite: d7c39e0b-922f-4fe2-9ba6-8a2364e0e4f5 -->

**Point lights need a cubemap** — six renders, or a geometry-shader trick.

**Ray-traced shadows** solve all of this correctly and cost a ray per light per pixel — **the first thing hardware ray tracing was used for**, because shadows are where rasterisation's approximations are most visible.

## Tone mapping and colour
<!-- bite: 5a54859a-5c15-4aee-8963-a027361260f9 -->

**The step people skip, and it's why renders look flat.**

**Rendering happens in HDR** — linear radiance values with no upper bound. **Displays take 8 bits in a nonlinear space.**

**Tone mapping compresses the range**, and it's a creative as well as technical choice. Reinhard, ACES (the film-industry standard, and a good default), and Uncharted 2's filmic curve.

> **Do all lighting maths in linear space.** Textures authored in sRGB **must be converted to linear before use**, and the result converted back for display.
>
> **Getting this wrong is extremely common and looks like "my renders are too dark and the highlights blow out."** The gamma curve is roughly $x^{2.2}$ — treating sRGB values as linear makes mid-tones far too dark and breaks every blend and interpolation.
>
> **Hardware does it for free:** use `GL_SRGB8_ALPHA8` texture formats and an sRGB framebuffer, and the conversions happen in the sampler and the output merger at no cost.

**Also: alpha and normal maps must NOT be sRGB-decoded.** They're data, not colour. **Tagging a normal map as sRGB is a subtle bug that produces slightly wrong lighting everywhere.**

## Worked example 5: mid-grey, converted and not
<!-- bite: 04deb4b3-12c9-40cf-9c0a-f5899998fd78 -->

**Formula.** The gamma curve is roughly $x^{2.2}$: linear $= (\text{sRGB})^{2.2}$.

**Knowns:** an albedo texture stores mid-grey as sRGB $0.5$.

**Unknowns:** its linear value $= ?$; the error factor if $0.5$ is used as if already linear $= ?$

![The gamma curve y = x to the 2.2 against the line y = x. A mid-grey sRGB value 0.5 converts to linear 0.218. Treating 0.5 as already linear overstates it by a factor of about 2.3, which is why mid-tones go dark when the conversion is skipped](images/part2-shading-gamma.svg)

## Worked example 5 continued: 0.5 is really 0.218
<!-- bite: 299fcec1-8ef5-4314-b05c-653448e8e6ae -->

**Put in the values.** Linear value: $0.5^{2.2} = \mathbf{0.218}$ (to three figures). Error factor: $0.5 / 0.218 = \mathbf{2.30}$ — using the stored number directly makes the surface reflect $2.3\times$ too much light at mid-grey, and proportionally worse darker down (at $0.25$: linear $0.047$, a $5.3\times$ overstatement).

That factor is the "too dark and blown out" symptom from the bite above, run in reverse through a lighting calculation: every blend, interpolation and diffuse term downstream inherits the wrong albedo, and no tone-mapping curve can undo a mistake made before the lighting maths. Convert on sample (`GL_SRGB8_ALPHA8`), light in linear, convert back for display — and leave data maps (normals, roughness, alpha) unconverted, because they were never colours.

## Normal and other maps
<!-- bite: adbc7c5a-8d83-4a9d-b598-c98613c375ba -->

**Normal mapping** — perturb the shading normal per-pixel from a texture. **Detail without geometry**, and it's the highest-value texture after albedo.

**Tangent space** is the usual encoding — normals relative to the surface, so the map works on a deforming or instanced mesh. Requires a tangent basis per vertex, and **mismatched tangent conventions between your modelling tool and renderer produce subtly wrong lighting** (MikkTSpace exists to standardise this).

**Parallax and displacement mapping** add apparent depth; displacement actually moves geometry.

**Ambient occlusion** — baked local shadowing, or computed in screen space (SSAO). **Cheap approximation of contact shadows**, and it does a lot of visual work for the cost.

## Practical notes
<!-- bite: 260ef79d-30b4-448f-90cf-309a72397c83 -->

**Work in linear space. Verify it.** Render a mid-grey and check the output value.

**Use HDR and tone map.** Without it, bright areas clip and the image looks washed out.

**Normalise your normals after interpolation** — barycentric interpolation of unit vectors doesn't give a unit vector.

**Use the halfway vector** (Blinn–Phong) over the reflection vector.

**Prefer PBR parameters** even in a toy renderer. **Energy conservation makes materials look right without tuning**, and it's less work, not more.

**Check for the classic tells:** shadow acne (bias), peter-panning (too much bias), dark mid-tones (gamma), blown highlights (no tone mapping), faceted surfaces (per-vertex shading or missing smooth normals).

**Debug by isolating.** Render normals as RGB, render albedo alone, render each BRDF term separately. **Almost every shading bug is visible in one channel.**

## Common pitfalls
<!-- bite: 9387ea61-c034-4b66-8922-38495dc2662e -->

1. **Forgetting the clamp, or clamping the sum.** $\max(0, \mathbf{n} \cdot \mathbf{l})$ applies per light, inside the sum (worked example 2). A behind-surface light must contribute $0$, never a negative amount that darkens other lights.
2. **Feeding unnormalised vectors into dots.** $\mathbf{n} \cdot \mathbf{l}$ is a cosine only for unit vectors. Interpolated normals shrink below unit length ([[computer-graphics/29-rasterisation|lesson 29]]), and a $\mathbf{l}$ built from an unnormalised position difference does too — normalise both, every fragment.
3. **Doing lighting in sRGB space.** Albedo textures must decode to linear first (worked example 5). The symptom — dark mid-tones, blown highlights — gets blamed on tone mapping, which cannot fix it.

## Common pitfalls: models and maps
<!-- bite: 3bdaad8a-73cf-4bcc-a27c-ee4a5f9c4094 -->

4. **Expecting per-vertex shading to survive a highlight.** Gouraud shading samples lighting only at vertices; a specular peak mid-triangle vanishes. Per-fragment evaluation exists precisely because of worked example 3's narrow terms.
5. **Biasing shadows by one knob.** Depth bias trades acne for peter-panning; slope-scaled bias and normal offset exist because a single constant bias is wrong somewhere on every curved surface.
6. **Tagging data maps as sRGB.** Normal, roughness and alpha maps are data, not colour. Decoding them bends every value they carry — subtly wrong lighting everywhere, with no obvious single culprit.

## Limits: direct lighting, honestly labelled
<!-- bite: af31cc01-12b3-49c3-aea9-1f41e1fb0e49 -->

- **The sum over lights is direct light only.** $L_o = \sum f_r L_i (\omega_i \cdot \mathbf{n})$ throws away every bounce after the first ([[computer-graphics/25-how-rendering-works|lesson 25]]). Indirect light arrives only through bolt-ons — image-based lighting, baked probes — each an approximation with its own artifacts.
- **Every BRDF here is a model of convenience.** Lambertian, Blinn–Phong and even Cook–Torrance are fitted shapes, not measurements; the $\pi$ normalisations and GGX tails are chosen to match reality closely enough to forgive, then tuned until the forgiving stops being visible.
- **Shadows are a visibility hack, not occlusion.** A shadow map compares one depth per texel from the light; resolution, bias and filtering trade acne, peter-panning and edge softness against each other, and none of the three is free.

## Practice — independent tasks
<!-- bite: 613968e4-e75b-4287-9b50-14787c18918a -->

1. **Lambert, fresh vectors** — $\mathbf{n} = (0, 1, 0)$, $\mathbf{l} = (0.28, 0.96, 0)$ (unit: $0.28^2 + 0.96^2 = 1$), grey albedo $0.75$, white light $L_i = \pi$. **Done when** the dot is $0.96$ and the colour is $0.75 \times 0.96 = 0.72$ per channel.
2. **Fresnel between the worked angles** — $F_0 = 0.04$ at $\cos\theta = 0.25$. **Done when** $F = 0.04 + 0.96 \times 0.75^5 = 0.04 + 0.228 = 0.268$, between the $60^\circ$ and grazing values of worked example 4.

## Check your understanding
<!-- bite: 84fa6ef7-e86f-4161-b7ff-3f4a151132d1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="517de56b" -->
   A surface is turned to a glancing angle from the light. Why does it look darker under Lambertian shading?

   - [x] The same light is spread over a larger area, so less lands per unit area (the n·l term)
   - [ ] The surface absorbs more light at an angle
   - [ ] The viewer is further away

   <details><summary>Answer</summary>

   Lambert's cosine law. The n·l term is geometry, not optics.

   </details>

2. <!-- q: mcq id="e0d93caa" -->
   A specular highlight falls in the middle of a large triangle and disappears. Which shading method causes that?

   - [ ] Flat shading
   - [x] Gouraud shading (lighting computed only at the vertices)
   - [ ] Per-fragment Phong shading

   <details><summary>Answer</summary>

   Gouraud. The highlight was never sampled at a vertex, so interpolation can't produce it. That is why per-fragment shading is standard now.

   </details>

3. <!-- q: gap id="e59cf122" answers="acne;peter-panning|peter panning|peterpanning" -->
   Fill in the gaps. Self-shadowing from depth quantisation is called shadow ___. Fixing it with too much depth bias makes shadows detach from objects, which is called ___.

   <details><summary>Answer</summary>

   Shadow acne, then peter-panning. Normal-offset and slope-scaled bias are better fixes.

   </details>

4. <!-- q: mcq id="041777cc" -->
   Your renders have dark mid-tones and blown-out highlights. What are the likely causes? Choose all that apply.

   - [x] sRGB textures treated as linear (no gamma conversion)
   - [x] No tone mapping from HDR to the display
   - [ ] Too many triangles

   <details><summary>Answer</summary>

   Both. Do all lighting maths in linear space, and tone map the HDR result for display.

   </details>

5. <!-- q: open id="ce6aee61" -->
   What was the practical payoff of physically based rendering (PBR)?

   <details><summary>Answer</summary>

   An asset authored once looks right in every lighting environment. PBR obeys physics, such as energy conservation, and its parameters describe the material, not how it looks under one light. Before PBR, artists tuned specular values per scene.

   </details>

## Check your understanding: worked problems
<!-- bite: d4a266ce-992d-4665-b920-855ed22f0fde -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="6f00663b" answer="0.4" -->
   Lambertian: $\mathbf{n} = (0,0,1)$, $\mathbf{l} = (0, 0.6, 0.8)$, grey albedo $0.5$, white light $L_i = \pi$. What is $L_o$ per channel?

   <details><summary>Answer</summary>

   Dot $= 0.8$. $L_o = \frac{0.5}{\pi} \times \pi \times 0.8 = 0.5 \times 0.8 = 0.4$ per channel.

   </details>

2. <!-- q: exact id="162bc310" answer="0" -->
   A light sits behind a surface: $\mathbf{n} \cdot \mathbf{l} = -0.3$. What does its Lambertian term contribute?

   <details><summary>Answer</summary>

   $\max(0, -0.3) = 0$. The light contributes nothing — it does not subtract from other lights.

   </details>

3. <!-- q: exact id="88012f6d" answer="0.2" -->
   Phong specular with $k_s = 0.8$, $\alpha = 2$, and $\mathbf{r} \cdot \mathbf{v} = 0.5$. What is the specular term?

   <details><summary>Answer</summary>

   $0.8 \times 0.5^2 = 0.8 \times 0.25 = 0.2$.

   </details>

4. <!-- q: exact id="645aa232" answer="0.48" -->
   Grey albedo $0.4$, two white lights with $L_i = \pi$ and dots $0.9$ and $0.3$. What is the total diffuse per channel?

   <details><summary>Answer</summary>

   Per light, $\frac{0.4}{\pi} \times \pi \times \text{dot}$: light one $0.4 \times 0.9 = 0.36$, light two $0.4 \times 0.3 = 0.12$. Total $0.36 + 0.12 = 0.48$.

   </details>

5. <!-- q: exact id="e56eeecb" answer="0.047366" sigfigs="2" -->
   A texture stores $0.25$ in sRGB. Using the $x^{2.2}$ approximation, what is its linear value?

   <details><summary>Answer</summary>

   $0.25^{2.2} \approx 0.0474$. Treating $0.25$ as already linear would overstate it more than fivefold.

   </details>

---

## Before moving on
<!-- bite: 1367dc94-cbfd-436e-bab2-a914b6db864a -->

Shading needs the material's colour at every point, and real surfaces change colour across their area. **Next:** [[computer-graphics/31-textures-and-sampling|Textures and Sampling]], reading that colour from an image wrapped onto the shape.

## Related
<!-- bite: e16cd4d4-1255-443a-8017-cb13213373ae -->
- [[computer-graphics/31-textures-and-sampling|Textures and Sampling]] — where the material parameters come from
- [[computer-graphics/33-ray-tracing-and-path-tracing|Ray Tracing]] — solving the light transport properly
- [[computer-graphics/25-how-rendering-works|How Rendering Works]] — the rendering equation
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: e8c3871e-afcc-4f2a-8c6e-c95f1f53683b -->

**Level:** Intermediate → Advanced. **Covers:** What colour is this pixel? BRDFs, physically based rendering, and why everything got more consistent after 2012, in five worked examples (Lambertian colour channel by channel; two lights summed with the per-light clamp; one highlight computed as Phong $0.011$ and as Blinn–Phong $0.172$; Schlick Fresnel at head-on, $60^\circ$ and grazing; sRGB mid-grey $0.5$ converted to linear $0.218$), each pictured in `scripts/diagrams/cg_part2.py` (`shading_lambert_colour`, `shading_two_lights`, `shading_specular`, `shading_fresnel`, `shading_gamma`). Brought to standard: Before you start, an everyday picture, numbered terms, pitfalls and limits, and the quiz taken from 5 to 10 questions with a worked-problems set.
