---
id: 1127b9ef-fd13-4013-93e4-c23216a5d74d
---

# Thermal Stress and Strain

**Thermal strain is the stretch or shrink that a change of temperature causes, and thermal stress is the stress that appears when something stops that from happening.**

## Before you start
<!-- bite: f1f2058a-d69c-587a-8765-eb77bb5c1225 -->

You should have worked through [[continuum-mechanics/14-linear-elasticity|14 — Linear Elasticity]]. You need Hooke's law, Poisson's ratio and the idea of a strain.

After this lesson you will be able to:

1. work out how far a part grows when it warms;
2. find the stress in a part that is not allowed to grow;
3. deal with a gap, and with two materials joined together;
4. say why cold water can crack a hot glass dish;
5. write Hooke's law with temperature in it.

## What thermal stress and strain are
<!-- bite: c61bd1e0-5cb2-5d69-967a-b676dad66709 -->

Every stress so far came from a load. Can a part break with nothing pushing on it? It can, and railway lines have buckled on hot days to prove it.

> **Thermal strain is the strain a material takes up because its temperature changes. Thermal stress is the stress set up when that strain is partly or fully prevented.**

Remember the second half. Heat alone makes strain. Heat **and something in the way** makes stress.

## Think of it like this
<!-- bite: 8f43264c-07b8-5928-9ed6-ebc67fb111d3 -->

The metal lid on a glass jar won't turn. You hold it under hot water for a minute and it comes off easily. Both got warmer, but the metal grew more than the glass.

![A tight metal lid on a glass jar. Under hot water the metal grows more than the glass, so the lid gets loose](images/ce-lid.svg)

Where it stops matching: the lid had room to grow, so it only got loose. If it had no room, it would push.

## Free to grow
<!-- bite: 4406e816-6c91-52e2-b108-8c1db3e53161 -->

A part with nothing in its way grows by the same share in every direction:

$$\varepsilon_{th} = \alpha\,\Delta T \qquad\qquad \Delta L = \alpha\,\Delta T\,L$$

$\Delta T$ is the change of temperature and $\alpha$ is the **coefficient of thermal expansion**: the strain for each degree.

| Material | $\alpha$ (per °C) | A 1 m bar, 50 °C warmer |
|---|---|---|
| Glass, ordinary | $9 \times 10^{-6}$ | 0.45 mm longer |
| Concrete | $10 \times 10^{-6}$ | 0.50 mm |
| Steel | $12 \times 10^{-6}$ | 0.60 mm |
| Aluminium | $23 \times 10^{-6}$ | 1.15 mm |
| Many plastics | about $80 \times 10^{-6}$ | 4 mm |

Steel and concrete are nearly the same. That luck is one reason reinforced concrete works at all.

## Two strains that add
<!-- bite: 0866d605-da53-5f7c-99fb-01fb819dfb17 -->

Now let the part carry a stress too. Its total strain has two parts:

$$\varepsilon = \underbrace{\frac{\sigma}{E}}_{\text{from stress}} + \underbrace{\alpha\,\Delta T}_{\text{from heat}}$$

The left side is what you would measure with a ruler. Everything in this lesson comes from asking what $\varepsilon$ is **allowed** to be:

1. **Free to grow:** $\sigma = 0$, so $\varepsilon = \alpha\Delta T$.
2. **Held at both ends:** $\varepsilon = 0$, so $\sigma = -E\,\alpha\,\Delta T$.

Look at the second one. The length has gone. A long rail and a short one, held tight and warmed the same, carry the same stress.

## Worked example 1: a rail on a hot day
<!-- bite: 14c49997-daa6-5aad-86e7-9d8dc6916086 -->

**What we know:** a steel rail with $L = 10\,000$ mm warms by $\Delta T = 30$ °C. $E = 200\,000$ MPa and $\alpha = 12 \times 10^{-6}$ per °C.

**What we want:** $\Delta L,\ \sigma = ?$

1. **Free to grow:**

$$\begin{aligned}
\Delta L &= \alpha\,\Delta T\,L &&\text{put the values in} \\
\Delta L &= 12 \times 10^{-6} \times 30 \times 10\,000 &&\text{multiply $12 \times 10^{-6} \times 30$} \\
\Delta L &= 0.00036 \times 10\,000 &&\text{multiply} \\
\Delta L &= \mathbf{3.6} \text{ mm}
\end{aligned}$$

2. **Held at both ends:**

$$\begin{aligned}
\sigma &= -E\,\alpha\,\Delta T &&\text{put the values in} \\
\sigma &= -200\,000 \times 12 \times 10^{-6} \times 30 &&\text{multiply $200\,000 \times 12 \times 10^{-6}$} \\
\sigma &= -2.4 \times 30 &&\text{multiply} \\
\sigma &= \mathbf{-72} \text{ MPa}
\end{aligned}$$

The minus sign means squeezed. A push of 72 MPa won't crush steel, but a rail is long and thin, so it can **buckle** sideways.

![A 10 m steel rail warmed by 30 °C in three cases. Free, it grows 3.6 mm and has no stress. Held at both ends, it cannot grow and is squeezed with 72 MPa. With a gap of 2 mm, it grows 2 mm, meets the wall and is squeezed with 32 MPa](images/ce-free-fixed.svg)

## Worked example 2: a gap at the end
<!-- bite: df569fc0-aa6d-50fd-b1de-d90eb70062bf -->

**What we know:** the same rail, with a gap of $g = 2$ mm left at one end. Find the stress on the same hot day.

**What we want:** $\sigma = ?$

It wants to grow 3.6 mm, which is more than 2, so it closes the gap and is then stopped. The strain it is allowed is $g/L$:

$$\begin{aligned}
\varepsilon &= \dfrac{\sigma}{E} + \alpha\,\Delta T &&\text{put $g/L$ in for $\varepsilon$} \\
\dfrac{g}{L} &= \dfrac{\sigma}{E} + \alpha\,\Delta T &&\text{take $\alpha\,\Delta T$ from both sides} \\
\dfrac{g}{L} - \alpha\,\Delta T &= \dfrac{\sigma}{E} &&\text{multiply both sides by $E$ and swap them} \\
\sigma &= E\left(\dfrac{g}{L} - \alpha\,\Delta T\right) &&\text{put the values in} \\
\sigma &= 200\,000 \times \left(\dfrac{2}{10\,000} - 0.00036\right) &&\text{divide} \\
\sigma &= 200\,000 \times (0.0002 - 0.00036) &&\text{subtract} \\
\sigma &= 200\,000 \times (-0.00016) &&\text{multiply} \\
\sigma &= \mathbf{-32} \text{ MPa}
\end{aligned}$$

**Always check that the gap closes first.** If the free growth is less than the gap, the stress is 0 and this formula is wrong.

## Two materials joined together
<!-- bite: 9f149c1d-45b1-51f4-9210-79e826aa2df5 -->

You warm two metals fixed to each other. One wants to grow more. Neither gets its way, so they settle on a length in between: the eager one is squeezed and the lazy one is stretched. Two facts solve it:

1. **The forces balance.** With no load from outside, the pull in one is the push in the other: $F$ in both.
2. **The lengths match.** Both have the same total strain.

Put them together, for materials 1 and 2 with areas $A_1$ and $A_2$:

$$\alpha_1\Delta T + \frac{F}{E_1A_1} = \alpha_2\Delta T - \frac{F}{E_2A_2}$$

A **bimetal strip** uses this. Two metals are bonded face to face, one side grows more, and the strip bends. Old thermostats and electric irons switch off that way.

## Worked example 3: a steel bolt in an aluminium tube
<!-- bite: beb0eb29-685d-5e41-b6d1-91cb7f78c479 -->

**What we know:** a steel bolt ($E_1 = 200\,000$ MPa, $A_1 = 140$ mm²) holds an aluminium tube ($E_2 = 70\,000$ MPa, $A_2 = 400$ mm²) between two nuts that just touch. Both warm by 50 °C. Find the stresses.

**What we want:** $F,\ \sigma_1,\ \sigma_2 = ?$

1. **The stiffnesses.** $E_1A_1 = 28\,000\,000$ N, and $E_2A_2 = 28\,000\,000$ N too. Call both $EA$.
2. **The force:**

$$\begin{aligned}
\alpha_1\Delta T + \dfrac{F}{EA} &= \alpha_2\Delta T - \dfrac{F}{EA} &&\text{add $\dfrac{F}{EA}$ to both sides} \\
\alpha_1\Delta T + \dfrac{2F}{EA} &= \alpha_2\Delta T &&\text{take $\alpha_1\Delta T$ from both sides} \\
\dfrac{2F}{EA} &= (\alpha_2 - \alpha_1)\,\Delta T &&\text{multiply both sides by $\dfrac{EA}{2}$} \\
F &= \dfrac{EA\,(\alpha_2 - \alpha_1)\,\Delta T}{2} &&\text{put the values in} \\
F &= \dfrac{28\,000\,000 \times (23 - 12) \times 10^{-6} \times 50}{2} &&\text{subtract} \\
F &= \dfrac{28\,000\,000 \times 11 \times 10^{-6} \times 50}{2} &&\text{multiply $28\,000\,000 \times 11 \times 10^{-6}$} \\
F &= \dfrac{308 \times 50}{2} &&\text{multiply} \\
F &= \dfrac{15\,400}{2} &&\text{divide} \\
F &= \mathbf{7700} \text{ N}
\end{aligned}$$

3. **The stresses.** The bolt is stretched and the tube squeezed:

$$\begin{aligned}
\sigma_1 &= \dfrac{F}{A_1} &&\text{put the values in} \\
\sigma_1 &= \dfrac{7700}{140} &&\text{divide} \\
\sigma_1 &= \mathbf{55} \text{ MPa}
\end{aligned}$$

$$\begin{aligned}
\sigma_2 &= -\dfrac{F}{A_2} &&\text{put the values in} \\
\sigma_2 &= -\dfrac{7700}{400} &&\text{divide} \\
\sigma_2 &= \mathbf{-19.25} \text{ MPa}
\end{aligned}$$

![A steel bolt through an aluminium tube, warmed by 50 °C. The aluminium wants to grow more, so it pulls the bolt longer and is squeezed back itself. The bolt is pulled with 55 MPa and the tube squeezed with 19 MPa](images/ce-bolt-tube.svg)

## Hooke's law with temperature
<!-- bite: e91b39e4-2fe3-5636-991a-91300a17cada -->

In three dimensions, heat makes a material grow the same in all directions and doesn't change its angles. So take the thermal strain away from the normal strains first, then use Hooke's law on what is left:

$$\sigma_{ij} = \lambda\,\varepsilon_{kk}\,\delta_{ij} + 2\mu\,\varepsilon_{ij} - 3K\alpha\,\Delta T\,\delta_{ij}$$

with $3K = 3\lambda + 2\mu = \dfrac{E}{1-2\nu}$. The $\delta_{ij}$ says it plainly: **temperature makes no shear stress by itself** in an isotropic material.

Three cases come up all the time, for a part held so that it cannot grow:

| Held in | Stress |
|---|---|
| 1 direction (a rail) | $-E\alpha\Delta T$ |
| 2 directions (a skin on a thick body) | $-\dfrac{E\alpha\Delta T}{1-\nu}$ |
| 3 directions (buried deep) | $-\dfrac{E\alpha\Delta T}{1-2\nu}$ |

The more it is held, the bigger the stress.

## Worked example 4: cold water on hot glass
<!-- bite: 1a06de49-e5cd-5058-8639-478d42e108cf -->

**What we know:** a glass dish comes out of the oven and cold water runs over it. The thin skin cools at once by 60 °C, and the hot glass below will not let it shrink. $E = 70\,000$ MPa, $\alpha = 9 \times 10^{-6}$ per °C, $\nu = 0.22$. The skin is held in 2 directions, and $\Delta T = -60$.

**What we want:** $\sigma = ?$

$$\begin{aligned}
\sigma &= -\dfrac{E\,\alpha\,\Delta T}{1 - \nu} &&\text{put the values in} \\
\sigma &= -\dfrac{70\,000 \times 9 \times 10^{-6} \times (-60)}{1 - 0.22} &&\text{multiply $70\,000 \times 9 \times 10^{-6}$} \\
\sigma &= -\dfrac{0.63 \times (-60)}{1 - 0.22} &&\text{multiply} \\
\sigma &= \dfrac{37.8}{1 - 0.22} &&\text{subtract} \\
\sigma &= \dfrac{37.8}{0.78} &&\text{divide} \\
\sigma &= \mathbf{48.5} \text{ MPa}
\end{aligned}$$

It is a **pull**, and ordinary glass often breaks near 40 MPa. So the dish cracks. This is **thermal shock**. Oven glass has an $\alpha$ about three times smaller, so the same water gives it about a third of the stress.

![Cold water on a hot glass dish. The thin skin cools and wants to shrink, but the hot glass below will not let it, so the skin is pulled with 48 MPa in both directions. A dish taken slowly from hot to cold has almost no stress](images/ce-glass.svg)

## Where does the temperature come from?
<!-- bite: 22cdb433-7e39-53ce-884c-70c62198d21b -->

So far someone handed us $\Delta T$. In a real part it varies from place to place, and you find it from the **heat equation**:

$$\rho c\,\frac{\partial T}{\partial t} = k\,\nabla^2 T$$

1. **Solve for the temperature first**, everywhere and at each moment.
2. **Put it into Hooke's law** and solve for the stress.

That is **one-way coupling**: heat affects stress, but stress hardly affects heat. It is right for nearly all structures.

**Two-way coupling** is needed when the deforming makes heat itself: metal being cut or forged, brakes, rubber tyres flexed fast.

One surprise: a flat plate that is free, with a temperature that goes up in a **straight line** from one face to the other, bends but has no stress. It is the **curved** temperature profiles, as in a sudden cooling, that hurt.

## Thermal stress on one page
<!-- bite: 7afdb4c7-18b6-5757-a00c-a8aa16cb37b1 -->

1. **Find the free growth:** $\alpha\Delta T L$.
2. **Ask what stops it.** Nothing? Then $\sigma = 0$. Stop here.
3. **A gap?** Check that it closes.
4. **Held fully:** divide $E\alpha\Delta T$ by $1$, $1-\nu$ or $1-2\nu$, for 1, 2 or 3 directions.
5. **Two materials:** same force, same length.
6. **Check the sign.** Warm and held: squeezed. Cold and held: pulled.
7. **To lower it,** let the part move: expansion joints, bends in pipes, rollers under bridges. Making it thicker does **not** help, because thickness isn't in the formula.

## Common pitfalls
<!-- bite: 8ac12415-c675-5b75-95a3-7e1f6a6c078c -->

1. **Multiplying by $E$ when nothing holds the part.** Free growth has strain and no stress.
2. **Losing the sign of $\Delta T$.** Cooling is negative, and a held part that cools is pulled.
3. **Using the gap formula before the gap has closed.**
4. **Making the part thicker.** The force goes up and the stress stays the same.

## Check your understanding
<!-- bite: 8f30af5f-d64a-5dfb-bc25-2106ef39a2c1 -->

1. <!-- q: exact id="2d53ec33-1c60-5a08-b131-b7dbd41c63bc" answer="2.3" -->
   An aluminium bar 2000 mm long warms by 50 °C and is free to grow. How much longer does it get, in mm? ($\alpha = 23 \times 10^{-6}$ per °C)

   <details><summary>Answer</summary>

   **What we want:** $\Delta L = ?$

   $$\begin{aligned}
   \Delta L &= \alpha\,\Delta T\,L &&\text{put the values in} \\
   \Delta L &= 23 \times 10^{-6} \times 50 \times 2000 &&\text{multiply $23 \times 10^{-6} \times 50$} \\
   \Delta L &= 0.00115 \times 2000 &&\text{multiply} \\
   \Delta L &= 2.3 \text{ mm}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="7af551f6-6baf-5410-950f-c151aa87fd4b" answer="96" accept="+96" -->
   A steel rod is held at both ends and **cools** by 40 °C. What is the stress in MPa, with its sign? ($E = 200\,000$ MPa, $\alpha = 12 \times 10^{-6}$ per °C)

   <details><summary>Answer</summary>

   **What we want:** $\sigma = ?$

   $$\begin{aligned}
   \sigma &= -E\,\alpha\,\Delta T &&\text{put the values in} \\
   \sigma &= -200\,000 \times 12 \times 10^{-6} \times (-40) &&\text{multiply $200\,000 \times 12 \times 10^{-6}$} \\
   \sigma &= -2.4 \times (-40) &&\text{multiply} \\
   \sigma &= 96 \text{ MPa}
   \end{aligned}$$

   It is positive: the rod wants to shrink and can't, so it is pulled.

   </details>

3. <!-- q: mcq id="8a7f6aa2-242a-50d9-aede-304fcda9e357" -->
   A steel ring lies on a table and is heated evenly by 200 °C. What is the thermal stress in it?

   - [x] zero
   - [ ] 480 MPa, squeezed
   - [ ] 480 MPa, pulled
   - [ ] it depends on the size of the ring

   <details><summary>Answer</summary>

   Nothing stops it growing, and every part of it grows by the same share. It gets bigger and carries no stress.

   </details>

4. <!-- q: exact id="14886ef2-3209-5475-8b1c-d311a83aee28" answer="-36" accept="−36" -->
   A steel beam 5000 mm long has a gap of 1.5 mm at one end and warms by 40 °C. What is the stress in MPa, with its sign? (Same steel.)

   <details><summary>Answer</summary>

   **What we want:** $\sigma = ?$

   The free growth is 2.4 mm, which is more than 1.5, so the gap closes.

   $$\begin{aligned}
   \sigma &= E\left(\dfrac{g}{L} - \alpha\,\Delta T\right) &&\text{put the values in} \\
   \sigma &= 200\,000 \times \left(\dfrac{1.5}{5000} - 0.00048\right) &&\text{divide} \\
   \sigma &= 200\,000 \times (0.0003 - 0.00048) &&\text{subtract} \\
   \sigma &= 200\,000 \times (-0.00018) &&\text{multiply} \\
   \sigma &= -36 \text{ MPa}
   \end{aligned}$$

   </details>

5. <!-- q: mcq id="d40cac77-2e96-5cf1-8773-114d09238caa" -->
   A pipe between two fixed walls gets too much thermal stress. Which change helps?

   - [ ] a thicker pipe wall
   - [ ] a longer pipe
   - [x] a U-shaped bend in the pipe
   - [ ] a stiffer steel

   <details><summary>Answer</summary>

   The bend lets the pipe flex, so it can grow. The stress $E\alpha\Delta T$ has no thickness and no length in it, and a stiffer material would raise it.

   </details>

6. <!-- q: open id="d1b1e177-3b86-51ab-b0cc-5f55e3c2dc6c" -->
   A thick glass breaks when you pour boiling water into it, but a thin one often survives. Why?

   <details><summary>Answer</summary>

   In thick glass the inside face is hot while the outside is still cold. The hot part wants to grow and the cold part holds it, so the outside is pulled and glass is weak in tension. Thin glass warms right through in a moment, so the two faces stay at nearly the same temperature.

   </details>

## Before moving on
<!-- bite: fb9fd191-9cc2-54a4-abbb-bc9aa4e7f4fb -->

You can find the stress that temperature makes, and you know the cure is to let things move. **Next:** [[continuum-mechanics/24-plasticity-and-rheology|24 — Plasticity and Rheology]]: what happens when a solid stops springing back and starts to flow.

## Related
<!-- bite: f85149f5-f9b4-556f-b549-591fe43a2083 -->

- [[continuum-mechanics/14-linear-elasticity|Linear Elasticity]] — Hooke's law without heat
- [[continuum-mechanics/12-conservation-laws|Conservation Laws]] — the energy balance behind the heat equation
- [[continuum-mechanics/18-failure-and-yield|Failure and Yield]] — whether the stress is too much
- [[continuum-mechanics/index|Continuum mechanics map]]

## About this lesson
<!-- bite: 64da7481-4b5d-4580-a543-9bc2754a5432 -->

**Level:** Intermediate. **Covers:** free and prevented expansion, gaps, joined materials, Hooke's law with temperature, and thermal shock.
