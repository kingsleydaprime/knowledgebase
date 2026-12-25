---
id: d953bee4-c776-404e-8572-63fb44f67e87
---

# Plasticity and Rheology

**Plasticity is about solids that change shape for good once the stress is high enough, and rheology is about how materials of every kind flow.**

## Before you start
<!-- bite: 290d3ac2-256a-52ee-bfa4-d6cf58d1b5a5 -->

You should have worked through [[continuum-mechanics/13-constitutive-models|13 — Constitutive Models]], which brought in yield, hardening and springback, and [[continuum-mechanics/18-failure-and-yield|18 — Failure and Yield]]. You need powers and natural logs.

After this lesson you will be able to:

1. turn engineering stress and strain into true stress and strain;
2. say when a stretched bar starts to neck;
3. find the moment that turns a beam into a hinge;
4. tell a Newtonian fluid from a Bingham one, and find the solid plug in a tube;
5. compare creep rates at two stresses.

## What plasticity and rheology are
<!-- bite: 7519e17b-353f-51fd-8162-910dcef93f1f -->

In lesson 18 yield was the end: the part had failed. But how do you make a car door out of a flat sheet? You go past yield on purpose.

> **Plasticity is the permanent, rate-independent deformation of a solid once its stress reaches the yield stress. Rheology is the study of how matter deforms and flows.**

Plasticity asks **how much stress**. Rheology also asks **how fast** and **for how long**. Toothpaste, hot steel, mud and ice need both.

## Think of it like this
<!-- bite: b754d177-0da1-5549-84c8-75a0080d3752 -->

Put a new pack of cards on the table and push the top half sideways. A light push and nothing much happens. Push harder and it slides, and when you let go, it stays where it is. Each card is as good as before. Only its place has changed.

Where it stops matching: friction holds the cards. In a metal it is the pull between rows of atoms, and the rows don't slide all at once.

## Why metals change shape for good
<!-- bite: 63e4cf05-f780-5c4d-911c-1603458db93e -->

The atoms in a metal sit in rows. Lean on them a little and the rows tilt, then spring back: **elastic**. Lean harder and one part slips along by a whole place. Each atom now has new neighbours, just as good as the old ones, so nothing pulls it back: **plastic**.

![Rows of atoms in a metal in three states. At rest they sit in line. Pushed a little, the rows lean and spring back. Pushed hard, the top rows slip along by one whole place, and there they fit just as well, so they stay](images/ce-slip.svg)

The slip runs along a line like a ruck pushed across a carpet, which is far easier than dragging the whole carpet. That moving line is a **dislocation**. Two results follow:

1. **Slip is driven by shear**, so squeezing evenly from all sides does nothing. That is why yield uses the deviator.
2. **Slip keeps the volume.** The atoms move along and don't pack closer.

As more dislocations form they get in each other's way, and the metal gets harder to deform. That is **strain hardening**.

## True stress and true strain
<!-- bite: d9bf05d3-c10e-5493-9451-aebeeb76059b -->

Stretch a bar a lot and it gets thinner. So which area do you divide by?

1. **Engineering stress and strain** use the first sizes: $\sigma_e = \dfrac{F}{A_0}$ and $e = \dfrac{L - L_0}{L_0}$.
2. **True stress and strain** use the present ones: $\sigma = \dfrac{F}{A}$ and $\varepsilon = \ln\dfrac{L}{L_0}$.

Plastic flow keeps the volume, so $A L = A_0 L_0$. That joins them:

$$\sigma = \sigma_e\,(1 + e) \qquad\qquad \varepsilon = \ln(1 + e)$$

For small strains the two agree. In forming a metal they don't, and you need the true ones.

## Worked example 1: a bar pulled a long way
<!-- bite: 772ded5f-3c0e-54df-ab93-1e5ad3d98bc6 -->

**What we know:** a bar with $A_0 = 100$ mm² and $L_0 = 50$ mm is pulled with $F = 40\,000$ N until it is 60 mm long. It has not necked.

**What we want:** $\sigma,\ \varepsilon = ?$

1. **Engineering values:**

$$\begin{aligned}
\sigma_e &= \dfrac{F}{A_0} &&\text{put the values in} \\
\sigma_e &= \dfrac{40\,000}{100} &&\text{divide} \\
\sigma_e &= 400 \text{ MPa}
\end{aligned}$$

$$\begin{aligned}
e &= \dfrac{L - L_0}{L_0} &&\text{put the values in} \\
e &= \dfrac{60 - 50}{50} &&\text{subtract} \\
e &= \dfrac{10}{50} &&\text{divide} \\
e &= 0.2
\end{aligned}$$

2. **True values:**

$$\begin{aligned}
\sigma &= \sigma_e\,(1 + e) &&\text{put the values in} \\
\sigma &= 400 \times (1 + 0.2) &&\text{add} \\
\sigma &= 400 \times 1.2 &&\text{multiply} \\
\sigma &= \mathbf{480} \text{ MPa}
\end{aligned}$$

$$\begin{aligned}
\varepsilon &= \ln(1 + e) &&\text{put the value in} \\
\varepsilon &= \ln(1 + 0.2) &&\text{add} \\
\varepsilon &= \ln 1.2 &&\text{take the log} \\
\varepsilon &= \mathbf{0.182}
\end{aligned}$$

The metal really feels 480 MPa, a fifth more than the simple sum says.

## Hardening, and where the neck starts
<!-- bite: 3d5b582e-35ae-5d08-99cd-ca0b380ed61a -->

Many metals follow a **power law** once they flow:

$$\sigma = K\,\varepsilon^{\,n}$$

$K$ is the strength at a true strain of 1, and $n$ is the **hardening exponent**, between about 0.1 and 0.5.

Pull such a bar. Two things race each other: it gets harder, which helps, and thinner, which hurts. At first hardening wins and the bar stretches evenly. Then thinning wins, one spot runs away, and a **neck** forms. For a power-law metal the change comes at:

$$\varepsilon = n$$

So a metal with a big $n$ can be stretched further before it necks. Car body steel is chosen for that.

## Worked example 2: a point on the curve
<!-- bite: 2c746f9c-d1a4-5c88-af12-05d1f56baac1 -->

**What we know:** a steel has $K = 500$ MPa and $n = 0.2$. Find the true stress at a true strain of 0.1. Has it necked?

**What we want:** $\sigma = ?$

$$\begin{aligned}
\sigma &= K\,\varepsilon^{\,n} &&\text{put the values in} \\
\sigma &= 500 \times 0.1^{0.2} &&\text{take the power} \\
\sigma &= 500 \times 0.631 &&\text{multiply} \\
\sigma &= \mathbf{315.5} \text{ MPa}
\end{aligned}$$

The neck starts at $\varepsilon = n = 0.2$. At 0.1 the bar is still stretching evenly.

![True stress and engineering stress for a metal that follows 500 times strain to the power 0.2. The true stress keeps climbing. The engineering stress, load over first area, reaches its top of 297 MPa at a true strain of 0.2 and then falls, because the bar thins at a neck](images/ce-true-stress.svg)

The orange curve is what a testing machine shows. It falls after the neck starts, though the metal itself keeps getting stronger.

## Which way does it flow?
<!-- bite: 71cb4cb5-616e-5428-b9e7-7b9ecb9f1b64 -->

Yield tells you **when**. In three dimensions you also need **which way**. For metals the plastic strain follows the deviatoric stress:

$$d\varepsilon^{p}_{ij} = d\lambda\;s_{ij}$$

$d\lambda$ is how much, and $s_{ij}$ gives the direction. This is the **flow rule** that goes with von Mises.

**Try it on a pulled bar.** With $\sigma$ along the bar only, the deviator is $\left(\tfrac{2}{3}\sigma,\ -\tfrac{1}{3}\sigma,\ -\tfrac{1}{3}\sigma\right)$. So for each 2 parts it grows in length, it shrinks 1 part in each side direction. The three add to zero: the volume stays the same, as the atoms said it must.

A computer uses it in small steps. Guess that the step is elastic; if the stress lands outside the yield surface, bring it back to the surface. That is called **return mapping**.

## A beam that turns into a hinge
<!-- bite: e8eb373d-f625-5808-9418-2508e2ea272c -->

Bend a steel beam until the outer faces reach the yield stress. Is it finished? No. The inside is still elastic and can take more. As the moment grows, the yielded part spreads inwards until the whole depth has yielded. For a rectangle $b$ wide and $h$ deep:

$$M_y = \sigma_y\,\frac{bh^2}{6} \quad\text{(faces just yield)} \qquad\qquad M_p = \sigma_y\,\frac{bh^2}{4} \quad\text{(all yielded)}$$

At $M_p$ the beam turns with no more moment, as if it had a hinge: a **plastic hinge**. A beam on two supports falls after one. A beam built in at both ends needs three, so it has much more in reserve.

## Worked example 3: first yield and full hinge
<!-- bite: a6d5ba60-eaa0-51ec-abb9-fbdc674558fc -->

**What we know:** a steel beam with $b = 50$ mm, $h = 100$ mm and $\sigma_y = 250$ MPa.

**What we want:** $M_y,\ M_p = ?$

1. **First yield:**

$$\begin{aligned}
M_y &= \sigma_y\,\dfrac{bh^2}{6} &&\text{put the values in} \\
M_y &= 250 \times \dfrac{50 \times 100^2}{6} &&\text{square} \\
M_y &= 250 \times \dfrac{50 \times 10\,000}{6} &&\text{multiply the top} \\
M_y &= 250 \times \dfrac{500\,000}{6} &&\text{divide} \\
M_y &= 250 \times 83\,333 &&\text{multiply} \\
M_y &= 20\,833\,000 \text{ N·mm}
\end{aligned}$$

That is **20.8 kN·m**.

2. **Full hinge:**

$$\begin{aligned}
M_p &= \sigma_y\,\dfrac{bh^2}{4} &&\text{put the values in} \\
M_p &= 250 \times \dfrac{50 \times 100^2}{4} &&\text{square} \\
M_p &= 250 \times \dfrac{50 \times 10\,000}{4} &&\text{multiply the top} \\
M_p &= 250 \times \dfrac{500\,000}{4} &&\text{divide} \\
M_p &= 250 \times 125\,000 &&\text{multiply} \\
M_p &= 31\,250\,000 \text{ N·mm}
\end{aligned}$$

That is **31.25 kN·m**, 1.5 times the first yield. For an I-beam the ratio is only about 1.15, because most of its steel is already in the outer faces.

![Stress across a steel beam 100 mm deep as the bending grows. At 20.8 kN·m only the two faces reach the yield stress. Then the yielded part spreads inwards. At 31.25 kN·m the whole section has yielded and it turns like a hinge](images/ce-plastic-hinge.svg)

## Rheology: how things flow
<!-- bite: 3440b485-c750-52fc-ae1d-bb1f14c022b9 -->

Now to materials that flow. Shear them at a rate $\dot\gamma$ and measure the shear stress $\tau$. The shape of that curve names the material:

| Kind | Law | Example |
|---|---|---|
| **Newtonian** | $\tau = \mu\dot\gamma$ | water, oil, honey |
| **Shear-thinning** | $\tau = k\dot\gamma^{\,n}$, $n < 1$ | paint, ketchup, blood |
| **Shear-thickening** | $\tau = k\dot\gamma^{\,n}$, $n > 1$ | cornflour in a little water |
| **Bingham** | $\tau = \tau_y + \mu_p\dot\gamma$ | toothpaste, mud, fresh concrete |

A **Bingham** material is a solid below its **yield stress** $\tau_y$ and a liquid above it. That is why toothpaste sits on the brush and still comes out of the tube.

Compare it with a metal. Both have a yield stress. The metal then flows at about the same stress however fast you go; the paste needs more stress to go faster.

## Worked example 4: toothpaste in a tube
<!-- bite: aba7c0bc-0b1f-5cdc-95fe-ce54db863e47 -->

**What we know:** the paste has $\tau_y = 200$ Pa. The nozzle has a radius $R = 0.005$ m and a length $L = 0.1$ m, and you press with $\Delta p = 16\,000$ Pa. Does it flow, and how wide is the part that stays solid?

**What we want:** $\tau_w,\ r_p = ?$

A plug of radius $r$ is pushed by the pressure on its end and held by the shear on its side, so $\tau = \dfrac{\Delta p\,r}{2L}$. It is zero in the middle and largest at the wall.

1. **At the wall:**

$$\begin{aligned}
\tau_w &= \dfrac{\Delta p\,R}{2L} &&\text{put the values in} \\
\tau_w &= \dfrac{16\,000 \times 0.005}{2 \times 0.1} &&\text{multiply the top} \\
\tau_w &= \dfrac{80}{2 \times 0.1} &&\text{multiply the bottom} \\
\tau_w &= \dfrac{80}{0.2} &&\text{divide} \\
\tau_w &= \mathbf{400} \text{ Pa}
\end{aligned}$$

That is more than 200 Pa, so it flows.

2. **The edge of the solid part**, where $\tau$ is just $\tau_y$:

$$\begin{aligned}
\tau_y &= \dfrac{\Delta p\,r_p}{2L} &&\text{multiply both sides by $2L$} \\
2L\,\tau_y &= \Delta p\,r_p &&\text{divide both sides by $\Delta p$ and swap them} \\
r_p &= \dfrac{2L\,\tau_y}{\Delta p} &&\text{put the values in} \\
r_p &= \dfrac{2 \times 0.1 \times 200}{16\,000} &&\text{multiply $2 \times 0.1$} \\
r_p &= \dfrac{0.2 \times 200}{16\,000} &&\text{multiply the top} \\
r_p &= \dfrac{40}{16\,000} &&\text{divide} \\
r_p &= \mathbf{0.0025} \text{ m}
\end{aligned}$$

Half the radius moves as one solid plug. Below 8000 Pa the plug would fill the tube and nothing would come out.

![Toothpaste in a tube 10 mm wide pushed with 16 000 Pa. The shear stress is 0 in the middle and 400 Pa at the wall. Where it is under 200 Pa, within 2.5 mm of the middle, the paste moves as one solid plug. Only the outside layer flows](images/ce-toothpaste.svg)

## Creep: flowing slowly for years
<!-- bite: 4880294e-547f-5ea5-be81-6566df128bb0 -->

Hold a steady stress on a hot metal and it keeps stretching, though it is far below yield. This is **creep**. It matters above about 0.4 of the melting temperature, measured in kelvin. Lead is above that at room temperature; for steel it is roughly 450 °C.

![Strain against time for a hot metal under a steady load, an example curve. It stretches at once, then the creep slows down, then goes on at a steady rate for most of its life, and at the end speeds up until the part breaks](images/ce-creep.svg)

Most of the life is spent in the steady stage, where **Norton's law** gives the rate:

$$\dot\varepsilon = B\,\sigma^{\,n}\,e^{-Q/RT}$$

$n$ is often between 3 and 8, so a little more stress costs a lot of life. The last factor says the same of temperature: every few degrees count.

The cousin of creep is **relaxation**: hold the stretch and the stress fades. Hot bolts slowly lose their grip this way.

## Worked example 5: a little more stress
<!-- bite: 318801a2-af9d-5ed1-b8d5-0de70851e5a5 -->

**What we know:** a turbine blade creeps with $n = 5$. The stress goes up by 10 % at the same temperature. How many times faster does it creep?

**What we want:** $\dfrac{\dot\varepsilon_2}{\dot\varepsilon_1} = ?$

$$\begin{aligned}
\dfrac{\dot\varepsilon_2}{\dot\varepsilon_1} &= \dfrac{B\,\sigma_2^{\,n}\,e^{-Q/RT}}{B\,\sigma_1^{\,n}\,e^{-Q/RT}} &&\text{cancel what is the same} \\
\dfrac{\dot\varepsilon_2}{\dot\varepsilon_1} &= \left(\dfrac{\sigma_2}{\sigma_1}\right)^n &&\text{put the values in} \\
\dfrac{\dot\varepsilon_2}{\dot\varepsilon_1} &= 1.1^5 &&\text{take the power} \\
\dfrac{\dot\varepsilon_2}{\dot\varepsilon_1} &= \mathbf{1.61}
\end{aligned}$$

10 % more stress, 61 % faster creep, and a blade that lasts only about 62 % as long.

## Which model do I need?
<!-- bite: 4cb00163-1986-5bc5-814f-a80650daf93f -->

1. **Below yield, not hot, not for long?** Elastic. Lesson 14 is enough.
2. **Past yield, metal, cold?** Plasticity: von Mises, the flow rule and hardening. Use true stress and strain.
3. **How much can a beam or frame take before it falls?** Plastic hinges.
4. **Hot, or loaded for years?** Creep.
5. **A paste, mud or slurry?** Bingham.
6. **A plastic or a tissue?** Time matters at any stress: viscoelastic, lesson 13.

## Common pitfalls
<!-- bite: b330bf0e-3a97-5b7e-9d31-a057b6185645 -->

1. **Using engineering stress for forming.** Past a few per cent the two part ways.
2. **Taking first yield as collapse.** A rectangular beam carries 1.5 times as much before it turns into a hinge.
3. **Forgetting elastic strain.** Take the load off and part of the stretch still comes back.
4. **Calling every thick liquid Bingham.** Honey is thick and has no yield stress: it always runs flat in the end.
5. **Checking a hot part for yield only.** It can creep to failure at a stress you thought was safe.

## Check your understanding
<!-- bite: 65798485-55a2-5eee-beaa-823fd77d5d0d -->

1. <!-- q: exact id="4f2872ae-716c-5686-8dc7-52698c3a30d1" answer="375" -->
   A bar has an engineering stress of 300 MPa and an engineering strain of 0.25, and has not necked. What is the true stress, in MPa?

   <details><summary>Answer</summary>

   **What we want:** $\sigma = ?$

   $$\begin{aligned}
   \sigma &= \sigma_e\,(1 + e) &&\text{put the values in} \\
   \sigma &= 300 \times (1 + 0.25) &&\text{add} \\
   \sigma &= 300 \times 1.25 &&\text{multiply} \\
   \sigma &= 375 \text{ MPa}
   \end{aligned}$$

   </details>

2. <!-- q: mcq id="7ace4d8c-e6df-52bf-9103-5e4a20c95665" -->
   Two sheet metals follow $\sigma = K\varepsilon^n$. A has $n = 0.1$ and B has $n = 0.3$. Which can be stretched further before it necks?

   - [ ] A
   - [x] B
   - [ ] both the same
   - [ ] it depends on $K$

   <details><summary>Answer</summary>

   The neck starts at $\varepsilon = n$: 0.1 for A and 0.3 for B. $K$ sets how strong it is, not when it necks.

   </details>

3. <!-- q: exact id="f0f4d8b5-f71b-5941-9afb-db726c79df31" answer="10.8" -->
   A rectangular steel beam has $b = 40$ mm, $h = 60$ mm and $\sigma_y = 300$ MPa. What is its full plastic moment, in kN·m?

   <details><summary>Answer</summary>

   **What we want:** $M_p = ?$

   $$\begin{aligned}
   M_p &= \sigma_y\,\dfrac{bh^2}{4} &&\text{put the values in} \\
   M_p &= 300 \times \dfrac{40 \times 60^2}{4} &&\text{square} \\
   M_p &= 300 \times \dfrac{40 \times 3600}{4} &&\text{multiply the top} \\
   M_p &= 300 \times \dfrac{144\,000}{4} &&\text{divide} \\
   M_p &= 300 \times 36\,000 &&\text{multiply} \\
   M_p &= 10\,800\,000 \text{ N·mm}
   \end{aligned}$$

   That is 10.8 kN·m.

   </details>

4. <!-- q: exact id="2f0a638a-7bfc-5054-ae49-e38f31e5c7df" answer="5000" -->
   A paste with $\tau_y = 50$ Pa sits in a pipe of radius 0.004 m and length 0.2 m. What is the smallest pressure, in Pa, that makes it flow?

   <details><summary>Answer</summary>

   **What we want:** $\Delta p = ?$

   It starts when the wall stress reaches $\tau_y$:

   $$\begin{aligned}
   \tau_y &= \dfrac{\Delta p\,R}{2L} &&\text{multiply both sides by $2L$} \\
   2L\,\tau_y &= \Delta p\,R &&\text{divide both sides by $R$ and swap them} \\
   \Delta p &= \dfrac{2L\,\tau_y}{R} &&\text{put the values in} \\
   \Delta p &= \dfrac{2 \times 0.2 \times 50}{0.004} &&\text{multiply $2 \times 0.2$} \\
   \Delta p &= \dfrac{0.4 \times 50}{0.004} &&\text{multiply the top} \\
   \Delta p &= \dfrac{20}{0.004} &&\text{divide} \\
   \Delta p &= 5000 \text{ Pa}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="584b040f-998c-580e-b0c7-c27a81887e72" answer="16" -->
   A hot pipe creeps with $n = 4$. The stress is doubled. How many times faster does it creep?

   <details><summary>Answer</summary>

   **What we want:** $\dfrac{\dot\varepsilon_2}{\dot\varepsilon_1} = ?$

   $$\begin{aligned}
   \dfrac{\dot\varepsilon_2}{\dot\varepsilon_1} &= \left(\dfrac{\sigma_2}{\sigma_1}\right)^n &&\text{put the values in} \\
   \dfrac{\dot\varepsilon_2}{\dot\varepsilon_1} &= 2^4 &&\text{take the power} \\
   \dfrac{\dot\varepsilon_2}{\dot\varepsilon_1} &= 16
   \end{aligned}$$

   </details>

6. <!-- q: open id="be1926cf-3af6-5339-834b-095f64b6a816" -->
   A machine that pulls a steel bar shows the stress falling just before the bar breaks. Is the steel getting weaker? Explain.

   <details><summary>Answer</summary>

   No. The machine divides the load by the first area. After a neck forms, the real area there shrinks fast, so less load is needed. The true stress, which uses the present area, keeps rising because the steel is still hardening.

   </details>

## Before moving on
<!-- bite: 3e830d9e-aaf5-5f26-a2d8-a1e8836a5df4 -->

You can follow a material past its yield point, and through years at high temperature. **Next:** [[continuum-mechanics/25-simple-anisotropic-materials|25 — Simple Anisotropic Materials]]: when the answer depends on which way you pull.

## Related
<!-- bite: dbe36d8a-053b-5447-a044-76b411f296a3 -->

- [[continuum-mechanics/13-constitutive-models|Constitutive Models]] — hardening, springback and viscoelasticity
- [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]] — the Newtonian case in full
- [[continuum-mechanics/18-failure-and-yield|Failure and Yield]] — the yield criteria
- [[continuum-mechanics/index|Continuum mechanics map]]

## About this lesson
<!-- bite: e0bcdad8-8fcf-489a-8e4c-b3c5f2eec238 -->

**Level:** Advanced. **Covers:** true stress and strain, hardening and necking, the flow rule, plastic hinges, yield-stress fluids and creep.
