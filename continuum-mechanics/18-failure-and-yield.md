---
id: 282d695c-d7ae-4005-85ad-71a0ff0cf539
---

# Failure and Yield

**Failure is when a material breaks, and yield is when it bends for good and does not spring back.**

## Before you start
<!-- bite: ad4bce63-c457-55dc-8b17-c8c214a98213 -->

You should have worked through [[continuum-mechanics/14-linear-elasticity|14 — Linear Elasticity]], and remember principal stresses and the deviator from [[continuum-mechanics/11-stress|11 — Stress]].

After this lesson you will be able to:

1. choose a failure criterion that fits the material;
2. work out the von Mises and Tresca stresses and compare them with a yield stress;
3. add up fatigue damage and predict a life;
4. find the crack size that will break a part;
5. run through the checks that a stress number alone doesn't cover.

## What failure and yield are
<!-- bite: 25a741f3-4a06-47c8-96f1-1214c123b13c -->

We can now find the stress almost anywhere. So is the part safe? The stress is six numbers at every point, but a pulling test on the material gives you only one.

> **Yielding is the start of permanent deformation. A failure criterion is a rule that combines the stress components into a single value to compare with a measured strength.**

Six numbers in, one number out. That's the whole job.

## Think of it like this
<!-- bite: 304d702c-9edd-5b02-b62c-e565aa307646 -->

Bend a paper clip a little and it springs back. Bend it a lot and it stays bent: it has **yielded**. Bend it back and forth and it snaps, though no single bend was enough to break it: that is **fatigue**.

![A paper clip in three states. Bent a little, it springs back. Bent a lot, it stays bent: that is yield. Bent back and forth many times, it snaps: that is fatigue](images/ca-clip.svg)

Where it stops matching: a paper clip is ductile, so it warns you by bending. Glass and cast iron give no warning at all.

## The problem
<!-- bite: a5d36560-7c09-4e7f-86ae-e7d6db359ed3 -->

Written as a formula, the criterion is a function $f$ of the whole stress:

$$f(\boldsymbol\sigma) \geq \sigma_{\text{allowable}} \quad\Longrightarrow\quad \text{failure}$$

Different criteria embody different assumptions about *how* the material fails, and choosing the wrong one gives a confidently wrong answer.

## Ductile vs brittle
<!-- bite: 577f29e0-392d-4d49-98d1-44047f2c937e -->

The distinction that determines which criterion applies.

| | Ductile | Brittle |
|---|---|---|
| Mechanism | **shear** — dislocation slip | **tensile separation** |
| Warning | large plastic deformation first | none — sudden |
| Fracture plane | 45° to max principal stress | ⊥ to max principal stress |
| Tension vs compression | roughly symmetric | **much stronger in compression** |
| Examples | mild steel, aluminium, copper | cast iron, concrete, glass, ceramics |

**The fracture surface tells you the mechanism.** Twist a piece of chalk (brittle) and it breaks along a 45° helix — following the principal *tension*. Twist mild steel and it fails on a transverse plane — following the maximum *shear*. Same loading, different criterion, visibly different result. → [[continuum-mechanics/11-stress|Stress]]

## Von Mises — for ductile materials
<!-- bite: 80430c6e-79e1-47cf-9195-4e6b379397c3 -->

For metals, this is the one you'll use most. With principal stresses $\sigma_1$, $\sigma_2$, $\sigma_3$ and yield stress $\sigma_y$:

$$\sigma_v = \sqrt{\tfrac{1}{2}\left[(\sigma_1-\sigma_2)^2 + (\sigma_2-\sigma_3)^2 + (\sigma_3-\sigma_1)^2\right]}$$

Yield when $\sigma_v \geq \sigma_y$.

Equivalently, in terms of the deviatoric stress:

$$\sigma_v = \sqrt{\tfrac{3}{2}\,s_{ij}s_{ij}}$$

**Why it's built on the deviator:** metals yield by dislocation slip, which is driven by shear. **Hydrostatic pressure produces no shear**, so it produces no yielding — a solid steel ball at the bottom of the ocean is unharmed, while a hollow one implodes (that's buckling, a different failure). → [[continuum-mechanics/11-stress|the deviatoric split]]

## Von Mises: what it means
<!-- bite: 60168856-cbc3-5adb-ae74-92d575ca77a7 -->

What is this number measuring? **Distortion energy**: yielding begins when the energy of shape change reaches a critical value, independent of the energy of volume change.

Plot the three principal stresses along three axes, and the von Mises limit is a **cylinder** whose axis is the hydrostatic line $\sigma_1=\sigma_2=\sigma_3$. Move along that axis — pure pressure — and you never reach the surface.

> **Von Mises stress is what FE post-processors plot by default**, and it's usually the right thing to look at for metals. But it is a **scalar with no sign** — it cannot distinguish tension from compression. For a material with different tensile and compressive strengths (concrete, cast iron, most polymers) it is simply the wrong criterion.

## Tresca — maximum shear stress
<!-- bite: 8d80fe9b-b43a-4bbf-bb2a-c9c288b3647b -->

Metal slips because of shear, so Tresca looks only at the largest shear stress:

$$\tau_{max} = \frac{\sigma_1 - \sigma_3}{2} \geq \frac{\sigma_y}{2}$$

Simpler, and **always conservative relative to von Mises** — up to 15% more so in pure shear.

On the same three axes it's a **six-sided prism** that fits just inside the von Mises cylinder.

**Used in pressure-vessel codes** (ASME) precisely because it's conservative and easy to hand-check. Experimentally, von Mises fits metal data better; Tresca errs safe. The corners of the hexagon make it awkward numerically, which is why FE plasticity uses von Mises.

## Worked example 1: two criteria, two answers
<!-- bite: 13c02795-b626-5789-9d09-ff850722f260 -->

A steel part has principal stresses $\sigma_1 = 200$, $\sigma_2 = 0$ and $\sigma_3 = -100$ MPa. The steel yields at 280 MPa. Does it yield?

**Von Mises:**

$$\begin{aligned}
\sigma_v &= \sqrt{\tfrac12\left[(\sigma_1-\sigma_2)^2 + (\sigma_2-\sigma_3)^2 + (\sigma_3-\sigma_1)^2\right]} &&\text{put the values in} \\
\sigma_v &= \sqrt{\tfrac12\left[200^2 + 100^2 + (-300)^2\right]} &&\text{square} \\
\sigma_v &= \sqrt{\tfrac12\left[40\,000 + 10\,000 + 90\,000\right]} &&\text{add} \\
\sigma_v &= \sqrt{\tfrac12 \times 140\,000} &&\text{halve} \\
\sigma_v &= \sqrt{70\,000} &&\text{take the square root} \\
\sigma_v &= \mathbf{264.6} \text{ MPa}
\end{aligned}$$

264.6 is less than 280, so it is **safe, but only just**: $280 \div 264.6 = 1.06$.

**Tresca**, comparing $\sigma_1 - \sigma_3$ with $\sigma_y$:

$$\begin{aligned}
\sigma_1 - \sigma_3 &= 200 - (-100) &&\text{subtract} \\
\sigma_1 - \sigma_3 &= \mathbf{300} \text{ MPa}
\end{aligned}$$

300 is more than 280, so Tresca says it **yields**. Tests on metals agree better with von Mises, but nobody sensible would run a part at a margin of 1.06.

![Yield limits for a steel with σ_y = 280 MPa and the third stress 0. Von Mises is the blue ellipse and Tresca is the orange six-sided shape inside it. The point (200, −100) lies between the two: von Mises says safe, Tresca says it yields](images/ca-yield-surface.svg)

## Maximum principal stress (Rankine) — for brittle materials
<!-- bite: 65520ba3-3645-45d8-a813-6b51cb2192ac -->

Pull a stick of chalk and it snaps clean across. A brittle material fails when the largest principal *tension* reaches its ultimate tensile strength, $\sigma_{ut}$:

$$\sigma_1 \geq \sigma_{ut}$$

Correct for brittle materials, which separate rather than slip. And it captures the asymmetry: concrete is roughly **10× stronger in compression than tension**, which is the entire reason for reinforced concrete — steel carries the tension the concrete cannot.

**Mohr–Coulomb** generalises this for materials whose shear strength depends on normal stress:

$$\tau = c + \sigma_n\tan\phi$$

with $c$ the cohesion and $\phi$ the friction angle. **The standard criterion in soil and rock mechanics**, where confining pressure does increase strength — which is why deep rock is stronger than surface rock, and why sand holds together under load but not loose.

**Drucker–Prager** is the smooth version, used in FE because it has no corners.

## Choosing
<!-- bite: 8798671a-ac7c-49be-b55b-ea2127d5a949 -->

| Material | Criterion |
|---|---|
| Ductile metal (steel, aluminium) | **von Mises** |
| Ductile, conservative / code work | **Tresca** |
| Brittle (cast iron, glass, ceramic) | **max principal stress** |
| Concrete, rock, soil | **Mohr–Coulomb** or Drucker–Prager |
| Composites | **Tsai–Wu / Hashin** — direction-dependent |
| Anything cyclic | **none of these** — see fatigue |

That last row matters more than the rest.

## Fatigue
<!-- bite: 175d8406-0a41-4b74-9410-d3c75578dca0 -->

> **Most real structural failures are fatigue.** A part that survives its static load indefinitely can fail after millions of cycles at a fraction of that load.

Cracks initiate at a stress concentration, grow a little each cycle, and eventually the remaining section fails suddenly. **Static criteria say nothing about this.**

**The S–N curve** plots stress amplitude against cycles to failure:

- **Steel has an endurance limit** — below roughly $0.5\sigma_{ut}$ it survives indefinitely ($>10^7$ cycles)
- **Aluminium does not.** It fails eventually at any stress amplitude, which is why aircraft have finite fatigue lives and mandated inspection intervals

The curves below are examples with round numbers, not design data.

![Stress against number of cycles to failure, example curves. The steel line falls from 450 MPa at a thousand cycles to 250 MPa at a million, then stays level: that is the endurance limit. The aluminium line keeps falling](images/ca-sn-curve.svg)

## Fatigue: what changes the life
<!-- bite: c51e0567-3522-5362-b21f-94673c4da711 -->

**Mean stress matters.** A steady pull on top of the cycles makes them more harmful. The Goodman rule says $\dfrac{\sigma_a}{S_e} + \dfrac{\sigma_m}{\sigma_{ut}} = 1$, where $\sigma_a$ is the swing, $\sigma_m$ the steady part and $S_e$ the endurance limit. This is why **compressive residual stress improves fatigue life** — and why shot peening, cold-rolling threads, and autofrettage of gun barrels all work.

**The practical levers:**

- **Eliminate stress concentrations.** Fillets, generous radii, no sharp internal corners. This dominates everything else → [[continuum-mechanics/14-linear-elasticity|stress concentration]]
- **Surface finish matters enormously** — cracks initiate at the surface, so a machined finish outperforms an as-cast one substantially
- **Compressive residual stress** via peening
- **Avoid fretting** at joints and press fits

**Miner's rule** sums damage over variable amplitude: $\sum n_i/N_i \geq 1$ predicts failure. It's crude — it ignores load sequence — and it's still what's used.

The **de Havilland Comet** airliners lost in 1954 broke up from fatigue cracks that started at the corners of openings in the cabin, where stress piles up. Every aircraft window you've looked through has well-rounded corners.

## Worked example 2: how long will the crane last?
<!-- bite: 01c457af-2e8f-5364-bb74-c57c6dc8153a -->

Each year a crane hook makes 10 000 heavy lifts and 300 000 light lifts. The heavy stress alone would break it after 100 000 cycles, and the light stress alone after 1 000 000. How many years will it last?

1. **Damage in one year**, by Miner's rule:

$$\begin{aligned}
D &= \dfrac{n_1}{N_1} + \dfrac{n_2}{N_2} &&\text{put the values in} \\
D &= \dfrac{10\,000}{100\,000} + \dfrac{300\,000}{1\,000\,000} &&\text{divide} \\
D &= 0.1 + 0.3 &&\text{add} \\
D &= 0.4
\end{aligned}$$

2. **It breaks when the damage reaches 1:**

$$\begin{aligned}
\text{years} &= \dfrac{1}{D} &&\text{put the value in} \\
\text{years} &= \dfrac{1}{0.4} &&\text{divide} \\
\text{years} &= \mathbf{2.5}
\end{aligned}$$

The light lifts do three quarters of the damage, because there are so many of them. In practice you would replace the hook long before 2.5 years.

![Fatigue life used up by a crane, as a bar that is full at 1. Each year heavy lifts use 0.1 and light lifts use 0.3, so 0.4 a year. The bar is full after 2.5 years](images/ca-miner.svg)

## Fracture mechanics
<!-- bite: ceff6d9b-9c9b-4072-87ed-83640629814d -->

For a body that already contains a crack, stress-based criteria fail: [[continuum-mechanics/14-linear-elasticity|linear elasticity predicts infinite stress at a crack tip]].

**Replace stress with the stress intensity factor:**

$$K_I = Y\sigma\sqrt{\pi a}$$

where $a$ is the crack's size (half its length if it is inside the plate, its whole depth if it starts at an edge) and $Y$ is a shape factor close to 1. Fracture when $K_I \geq K_{Ic}$, the **fracture toughness** — a measured material property.

**The $\sqrt{a}$ is the important part.** Doubling crack length raises $K$ by only 41% — cracks grow slowly, then accelerate. Combined with **Paris' law** ($da/dN = C\Delta K^m$, with $m \approx 3$ for steel), this is the basis of **damage-tolerant design**: assume a crack exists, predict its growth, and inspect before it reaches critical length. That's how aircraft are certified.

**Toughness and strength trade off.** High-strength steels are generally less tough — they tolerate smaller cracks before fracturing. Choosing the strongest available alloy can *reduce* structural safety, which is counterintuitive and a real design trap.

**Ductile-to-brittle transition:** many steels become brittle below a transition temperature. The **Liberty ship** fractures of the Second World War — hulls splitting in cold North Atlantic water — established this, and it's why toughness is specified at service temperature rather than at room temperature.

## Worked example 3: the crack that breaks it
<!-- bite: 3a745167-40e1-5643-8d19-77d36c14a635 -->

A wide steel plate carries 200 MPa. Its toughness is $K_{Ic} = 50$ MPa√m, and $Y = 1$. What size of crack breaks it? What if a stronger steel is used, with $K_{Ic} = 25$?

**What we want:** $a = ?$

$$\begin{aligned}
K_{Ic} &= \sigma\sqrt{\pi a} &&\text{divide both sides by $\sigma$} \\
\dfrac{K_{Ic}}{\sigma} &= \sqrt{\pi a} &&\text{square both sides} \\
\left(\dfrac{K_{Ic}}{\sigma}\right)^2 &= \pi a &&\text{divide both sides by $\pi$} \\
\dfrac{1}{\pi}\left(\dfrac{K_{Ic}}{\sigma}\right)^2 &= a
\end{aligned}$$

**First steel:**

$$\begin{aligned}
a &= \dfrac{1}{\pi}\left(\dfrac{K_{Ic}}{\sigma}\right)^2 &&\text{put the values in} \\
a &= \dfrac{1}{\pi}\left(\dfrac{50}{200}\right)^2 &&\text{divide} \\
a &= \dfrac{1}{\pi} \times 0.25^2 &&\text{square} \\
a &= \dfrac{0.0625}{\pi} &&\text{divide} \\
a &= 0.0199 \text{ m} = \mathbf{19.9} \text{ mm}
\end{aligned}$$

**Stronger steel:** half the toughness, and $a$ goes with its square, so $19.9 \div 4 = \mathbf{5.0}$ **mm**. A crack that size is much easier to miss.

![Stress that breaks a plate against crack size a. For a steel with toughness 50 the limit at 200 MPa is a crack of a = 19.9 mm. For a stronger steel with toughness 25 it is 5.0 mm, four times smaller](images/ca-crack.svg)

## Other failure modes
<!-- bite: 7d1bb4b0-be5f-420b-bc71-1fcdec9e9cf9 -->

Stress-based criteria miss several important ones entirely:

**Buckling** — instability, not strength. A slender column fails at a stress far below yield, with the material undamaged. **Strength doesn't help; only stiffness and geometry do.** → [[continuum-mechanics/15-beams-and-structures|Beams and Structures]]

**Creep** — slow deformation under sustained load at high temperature (above ~0.4 of the melting point in kelvin). The design limit for turbine blades, boiler tubes, and lead pipes.

**Corrosion and stress-corrosion cracking** — chemistry, not mechanics, and often the actual initiator of a fatigue crack.

**Wear and fretting** — surface degradation at contacts.

**Impact** — high strain rate changes material behaviour; many materials embrittle. A static toughness value can be badly optimistic.

## Safety factors
<!-- bite: 1e19428a-a40f-4c65-a968-50af986b8cb1 -->

$$n = \frac{\text{strength}}{\text{applied stress}}$$

Typical values: 1.5–2 for well-characterised static loads; 2–4 where loads are uncertain; **1.5 for aircraft structure** (with extremely well-known loads and rigorous inspection); 3–5 for pressure vessels.

**A safety factor covers ignorance, not physics.** Material variability, load uncertainty, manufacturing tolerance, modelling error, and degradation over life.

Which is why **a large safety factor does not compensate for the wrong criterion.** Applying von Mises to a brittle material with $n=4$ is still wrong — you've scaled a prediction that was never valid.

**Limit-state design** (used in the Eurocodes) is the modern replacement: separate partial factors on loads and on resistances, calibrated so the *probability* of failure meets a target. It says more than one lumped number, because it separates "we don't know the load" from "we don't know the material".

## The practical checklist
<!-- bite: c071b408-39a7-4f2b-b0f4-2dd46348a02b -->

1. **Ductile or brittle?** Choose von Mises or max principal accordingly
2. **Static or cyclic?** If cyclic, fatigue governs and static criteria are irrelevant
3. **Stress concentrations?** Check fillets and holes; that's where it will fail
4. **Slender in compression?** Check buckling before strength
5. **Hot, or loaded for years?** Check creep
6. **Cracks assumed present?** Fracture mechanics, not stress
7. **Cold service?** Check the ductile–brittle transition
8. **Did the analysis stay inside its assumptions?** If a linear-elastic run predicts stress above yield, the result is invalid — rerun it plastic → [[continuum-mechanics/13-constitutive-models|Constitutive Models]]

That last one is the most commonly ignored, and the most consequential.

## Common pitfalls
<!-- bite: 51e12d54-2e2c-5988-99d0-b02c7e6d5a66 -->

1. **Using von Mises for everything.** It is for ductile metals. Brittle materials need the largest tension.
2. **Thinking a big safety factor fixes the wrong criterion.** It scales an answer that was never right.
3. **Skipping fatigue because the stress is low.** Low and repeated is exactly how most parts break.
4. **Putting millimetres into $K = Y\sigma\sqrt{\pi a}$** when the toughness is in MPa√m. Change $a$ to metres first.

## Check your understanding
<!-- bite: d35d45f4-c0ae-5081-8d98-049f8116dcb0 -->

1. <!-- q: exact id="9c3c4f0b-6c9d-51ce-9d2a-be8f085b10a9" answer="132.2876" sigfigs="3" -->
   A point in a steel part has principal stresses 150, 50 and 0 MPa. What is the von Mises stress in MPa?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \sigma_v &= \sqrt{\tfrac12\left[(\sigma_1-\sigma_2)^2 + (\sigma_2-\sigma_3)^2 + (\sigma_3-\sigma_1)^2\right]} &&\text{put the values in} \\
   \sigma_v &= \sqrt{\tfrac12\left[100^2 + 50^2 + (-150)^2\right]} &&\text{square} \\
   \sigma_v &= \sqrt{\tfrac12\left[10\,000 + 2500 + 22\,500\right]} &&\text{add} \\
   \sigma_v &= \sqrt{\tfrac12 \times 35\,000} &&\text{halve} \\
   \sigma_v &= \sqrt{17\,500} &&\text{take the square root} \\
   \sigma_v &= 132.3 \text{ MPa}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="ef737a9a-9d71-558e-bd3c-5a66f8024ae3" answer="1.5" -->
   A steel yields at 300 MPa. A part made of it has principal stresses 150, 0 and −50 MPa. What safety factor does Tresca give?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   n &= \dfrac{\sigma_y}{\sigma_1 - \sigma_3} &&\text{put the values in} \\
   n &= \dfrac{300}{150 - (-50)} &&\text{subtract} \\
   n &= \dfrac{300}{200} &&\text{divide} \\
   n &= 1.5
   \end{aligned}$$

   </details>

3. <!-- q: mcq id="4f5e9a92-85f5-564a-9aa6-eda3291b4bab" -->
   A steel ball sinks to the deep sea, where the pressure is 100 MPa on every side. What is its von Mises stress?

   - [x] 0
   - [ ] 100 MPa
   - [ ] 173 MPa
   - [ ] 300 MPa

   <details><summary>Answer</summary>

   All three principal stresses are −100 MPa, so every difference is 0. Equal pressure on all sides doesn't change the shape, and doesn't make metal yield.

   </details>

4. <!-- q: mcq id="22b9377b-5c79-50ca-ba04-b1a21067211f" -->
   Which criterion fits a cast iron bracket?

   - [ ] von Mises
   - [ ] Tresca
   - [x] maximum principal stress
   - [ ] none, cast iron cannot fail

   <details><summary>Answer</summary>

   Cast iron is brittle. It fails by pulling apart, so the largest tension decides.

   </details>

5. <!-- q: exact id="97640a6f-530e-5035-ac47-ace8ca65a2a4" answer="10" -->
   Each week a part takes 2000 cycles at a stress that would break it in 40 000, and 5000 cycles at one that would break it in 100 000. After how many weeks does Miner's rule say it breaks?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   D &= \dfrac{n_1}{N_1} + \dfrac{n_2}{N_2} &&\text{put the values in} \\
   D &= \dfrac{2000}{40\,000} + \dfrac{5000}{100\,000} &&\text{divide} \\
   D &= 0.05 + 0.05 &&\text{add} \\
   D &= 0.1
   \end{aligned}$$

   $1 \div 0.1 = 10$ weeks.

   </details>

6. <!-- q: exact id="444e6eb3-4602-53d2-85ea-9238f05b178e" answer="12.7324" sigfigs="2" -->
   A plate carries 300 MPa and has toughness $K_{Ic} = 60$ MPa√m, with $Y = 1$. What crack size $a$, in millimetres, breaks it?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   a &= \dfrac{1}{\pi}\left(\dfrac{K_{Ic}}{\sigma}\right)^2 &&\text{put the values in} \\
   a &= \dfrac{1}{\pi}\left(\dfrac{60}{300}\right)^2 &&\text{divide} \\
   a &= \dfrac{1}{\pi} \times 0.2^2 &&\text{square} \\
   a &= \dfrac{0.04}{\pi} &&\text{divide} \\
   a &= 0.0127 \text{ m} = 12.7 \text{ mm}
   \end{aligned}$$

   </details>

7. <!-- q: open id="49782b64-73a6-56f4-88d3-ce081d7ecf21" -->
   A shaft passes its strength check with a safety factor of 3, yet breaks after two years of turning. How is that possible?

   <details><summary>Answer</summary>

   Fatigue. A turning shaft under a bending load is pulled and pushed once every turn, so it sees millions of cycles. A strength check compares one load with the yield stress and says nothing about cycles. A small crack starts, often at a groove or a corner, grows a little each turn, and the rest breaks suddenly.

   </details>

## Before moving on
<!-- bite: ba8bf0f5-3551-5a28-9cf9-755a95e6358f -->

You can turn a stress into a verdict, and you know which checks a stress number misses. **Next:** [[continuum-mechanics/19-computational-methods-and-fem|19 — Computational Methods and FEM]]: how a computer finds the stress when no formula fits the shape.

## Related
<!-- bite: 414ef1ca-e466-4264-bcd6-34dcedbf3c54 -->
- [[continuum-mechanics/11-stress|Stress]] — principal stresses and the deviator
- [[continuum-mechanics/14-linear-elasticity|Linear Elasticity]] — stress concentration and the crack-tip singularity
- [[continuum-mechanics/15-beams-and-structures|Beams and Structures]] — buckling
- [[continuum-mechanics/index|Continuum mechanics map]]

## About this lesson
<!-- bite: ab83d595-b076-4f32-8e1a-961de9ae58bf -->

**Level:** Intermediate → Advanced. **Covers:** Turning a six-component stress tensor into one number and a verdict. The criteria, what each assumes, and why most real failures are fatigue.
