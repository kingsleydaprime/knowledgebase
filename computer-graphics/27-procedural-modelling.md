---
id: 53ab1f56-dd68-464d-a21f-5fb34075d004
---

# Procedural Modelling

**Procedural modelling is building a shape from a rule instead of from stored points.**

## Before you start
<!-- bite: 6a3664d9-6d2b-4223-a6a2-208eee7b25b8 -->

You can count the vertices and triangles of a mesh and cost its storage ([[computer-graphics/26-geometry-and-meshes|lesson 26]]) — a procedural terrain ends up as exactly such a mesh, a height grid. The one piece of maths used everywhere below is the line formula $P(t) = (1-t)A + tB$ ([[mathematics/04-linear-algebra/02-vectors/02-vectors-2|maths Vectors 2]]), because every interpolation here is that formula wearing a different $t$. Chaikin's repeated refinement ([[computer-graphics/18-chaikins-algorithm|lesson 18]]) is the same "refine, then refine again" rhythm, with randomness added instead of corner cutting.

**After this lesson you will be able to:**
1. Evaluate value noise at a fresh point, by hand, with smoothstep easing.
2. Run midpoint displacement for two generations and state the heights.
3. Rewrite an L-system string for 2–3 generations and count its symbols.
4. Combine noise octaves into one fBm value, and count the mesh a height grid makes.

## What procedural modelling is
<!-- bite: 7967e402-36f4-46aa-af10-a29486a40b35 -->

What if a rule built the shape instead of a person placing every point? You write the rule — a growth pattern, a noise function, a subdivision with random offsets — fix a **seed** so the same rule always builds the same shape, and let the computer generate the vertices. The artist stops placing every hill and branch by hand and starts tuning the rule that places them: rougher or gentler terrain, denser or sparser forest, this(seed) valley or that one.

You have already seen the family without the name. Chaikin's algorithm in [[computer-graphics/18-chaikins-algorithm|lesson 18]] is procedural in shape — a rule, applied repeatedly, generating points nobody placed one by one — just with no randomness in it. This lesson adds the randomness, and the control that comes with seeding it.

Next: the everyday picture, the words, then the three building blocks — noise, displacement, rewriting rules — each worked by hand.

## Think of it like this
<!-- bite: 00ae04ca-1044-4fad-b1ac-6c501d9808ad -->

A gardener does not place every leaf on a tree. She plants a seed, and the tree grows itself by a rule, tweaked by conditions. Procedural modelling is the same bargain: write the growth rule once, plant a seed, and get a tree — then plant the same rule with a different seed and get a cousin of a tree, recognisably the same species, never the same individual. Terrain, plants, cities and textures are all grown this way.

**Where the analogy stops working.** A real seed's growing is physics we only imitate. Here the "growth" is arithmetic we choose exactly — interpolation, offsets, string rewriting — so every number in this lesson can be checked by hand, and the same seed really does regrow the identical shape, pixel for pixel.

## Terms used in procedural modelling
<!-- bite: 4555d574-f20c-420c-a084-39b7dfd4aa6d -->

1. **Procedural modelling**: This is building a shape from rules and functions — noise, displacement, rewriting systems — rather than storing hand-placed points.
2. **Seed**: This is the starting number fed to the pseudo-random generator. Same seed, same shape, every run: that repeatability is what makes procedural content debuggable.
3. **Value noise**: This is smooth random variation made by storing a random value at each lattice point (every integer grid point) and interpolating between them. It is the workhorse texture and terrain function.
4. **Smoothstep**: This is the easing $s(t) = t^2(3 - 2t)$ applied to the fractional offset inside a lattice cell. It runs flat near $t = 0$ and $t = 1$, so interpolated values meet smoothly at lattice points instead of creasing.

## Terms used in procedural modelling: growth rules
<!-- bite: 35e6bfd7-7af5-4fcf-96ca-c4c00c6ce4dd -->

5. **Midpoint displacement**: This is building a rough profile or terrain by repeatedly inserting midpoints displaced by a random offset, with the offsets shrinking each generation.
6. **L-system (Lindenmayer system)**: This is a string-rewriting growth rule: a starting string (the **axiom**) and rules replacing each symbol, applied in parallel, generation after generation. Read as drawing instructions — step, turn — the string becomes a plant or a curve.
7. **Fractal Brownian motion (fBm)**: This is noise summed over octaves: the same noise sampled at doubled frequencies and halved amplitudes, added together and normalised. It is how one noise function becomes convincing terrain.

## Value noise: random values, interpolated
<!-- bite: 488617a6-3c5d-4a0b-aa92-4c491498aa1b -->

Value noise has two halves. First, a **lattice**: at every integer grid point, store one pseudo-random value from the seed. Second, **interpolation**: between lattice points, blend neighbouring stored values with the line formula, using smoothstep on the fractional offset so the blends flatten out at the lattice points themselves.

In one cell $(0,0)$, $(1,0)$, $(0,1)$, $(1,1)$ of the plane, at a point with fractional offsets $(t_x, t_y)$: ease both offsets, $s_x = t_x^2(3 - 2t_x)$ and $s_y = t_y^2(3 - 2t_y)$; blend along the bottom edge, blend along the top edge, then blend those two results by $s_y$. That is the whole method — three line formulas and an easing.

## Worked example 1: value noise at one point
<!-- bite: d1f077b4-4a57-4355-8987-5eeb68129e68 -->

**Formula.** $s(t) = t^2(3 - 2t)$ on each fractional offset; bottom $= v_{00} + s_x(v_{10} - v_{00})$; top $= v_{01} + s_x(v_{11} - v_{01})$; result $=$ bottom $+ s_y(\text{top} - \text{bottom})$.

**Knowns:** lattice values $v_{00} = 0.2$ at $(0,0)$, $v_{10} = 0.8$ at $(1,0)$, $v_{01} = 0.6$ at $(0,1)$, $v_{11} = 0.4$ at $(1,1)$. The point is $(0.25, 0.5)$, so $t_x = 0.25$ and $t_y = 0.5$.

**Unknowns:** $s_x = ?$; $s_y = ?$; bottom $= ?$; top $= ?$; the noise value $= ?$

![Value noise in one unit square. The four lattice corners hold stored random values 0.2 bottom-left, 0.8 bottom-right, 0.6 top-left and 0.4 top-right. At the point (0.25, 0.5) the fractional offsets ease to 0.15625 across and 0.5 up. Along the bottom edge this mixes to 0.29375, along the top to 0.56875, and halfway up between them gives 0.43125](images/part2-procedural-value-noise.svg)

## Worked example 1 continued: three blends
<!-- bite: 9093a821-04c9-4429-b916-4769bbf28d63 -->

**Put in the values.** Easing: $s_x = 0.25^2 \times (3 - 0.5) = 0.0625 \times 2.5 = \mathbf{0.15625}$ — a quarter of the way across, eased down to about a sixth. And $s_y = 0.5^2 \times (3 - 1) = \mathbf{0.5}$, unchanged at the midpoint, as easing should be.

Bottom edge: $0.2 + 0.15625 \times (0.8 - 0.2) = 0.2 + 0.09375 = \mathbf{0.29375}$.

Top edge: $0.6 + 0.15625 \times (0.4 - 0.6) = 0.6 - 0.03125 = \mathbf{0.56875}$.

Up between them, halfway: $0.29375 + 0.5 \times (0.56875 - 0.29375) = 0.29375 + 0.1375 = \mathbf{0.43125}$.

So the noise at $(0.25, 0.5)$ is **0.43125**. Straight-line interpolation (no easing) would give $0.45$ here; the difference is small in one cell, but easing is what stops every lattice point from being a crease in a large terrain.

## Worked example 2: easing against straight lines
<!-- bite: d8d43216-f16a-4c8e-beff-3a22abbeb70f -->

**Formula.** In 1D: value at $x$ between lattice points $i$ and $i+1$ is $v_i + s \cdot (v_{i+1} - v_i)$, with $s$ the raw fraction for straight lines, or $s = t^2(3-2t)$ eased.

**Knowns:** a 1D lattice with values $0, 1, 0.2, 0.8$ at $x = 0, 1, 2, 3$. The point $x = 1.25$ sits in the cell between $1$ (value $1$) and $2$ (value $0.2$), at fraction $t = 0.25$.

**Unknowns:** straight-line value $= ?$; eased value $= ?$

![One-dimensional value noise. Stored values at integer positions 0, 1, 2, 3 are 0, 1, 0.2 and 0.8. Straight-line interpolation between 1 and 2 gives 0.8 at x = 1.25. Smoothstep eases the fraction 0.25 to 0.15625, giving 0.875: the curve runs flatter near each stored point, so there are no creases at the integers](images/part2-procedural-noise-line.svg)

## Worked example 2 continued: the curve flattens at the lattice
<!-- bite: 8c1384f5-2ab3-4ded-9738-2516c7a74479 -->

**Put in the values.** Straight lines: $1 + 0.25 \times (0.2 - 1) = 1 - 0.2 = \mathbf{0.8}$.

Eased: $s = 0.15625$ (from worked example 1), so $1 + 0.15625 \times (0.2 - 1) = 1 - 0.125 = \mathbf{0.875}$.

Same endpoints, different middle: easing holds the value back near $x = 1$ (where it should level out at the stored $1$) and hurries through the middle. Join the eased pieces at every integer and the slope is zero at each lattice point from both sides — smooth, where straight segments would kink. That is the entire reason smoothstep is in the formula.

## Midpoint displacement: terrain from averages and offsets
<!-- bite: 53cb5df9-7e74-445c-9962-2749db37fd17 -->

Start with two endpoints. Insert the midpoint, displaced from the average of its neighbours by a random offset. Then do the same to each new half, with smaller offsets. Each generation doubles the points and halves (say) the offset range, so early generations set the big hills and later ones only roughen them — the same coarse-to-fine rhythm as fBm below, built by subdivision instead of summation.

**Formula.** $h_{\text{mid}} = \dfrac{h_{\text{left}} + h_{\text{right}}}{2} + \text{offset}$, the offset drawn from the seed within a range that shrinks each generation.

## Worked example 3: two generations of a ridge line
<!-- bite: 539589da-90c7-4124-a7d7-8deceadd8347 -->

**Formula.** $h_{\text{mid}} = \frac{h_L + h_R}{2} + \text{offset}$.

**Knowns:** a profile from $(0, 0)$ to $(8, 0)$ — $x$ along, height $0$ at both ends. Seeded offsets: generation 1, offset $+3$ at the midpoint $x = 4$; generation 2, offsets $-1.5$ at $x = 2$ and $+0.75$ at $x = 6$ (the range has halved: $3$, then at most $1.5$).

**Unknowns:** the height at $x = 4$ after generation 1 $= ?$; the heights at $x = 2$ and $x = 6$ after generation 2 $= ?$

![Midpoint displacement in three generations. Generation 0 is a flat line from height 0 at x=0 to height 0 at x=8. Generation 1 puts the midpoint at height 3 (average 0 plus offset +3). Generation 2 fills in x=2 at height 0 (average 1.5 minus 1.5) and x=6 at height 2.25 (average 1.5 plus 0.75). The offsets halve each generation: 3, then at most 1.5](images/part2-procedural-midpoint.svg)

## Worked example 3 continued: averages first, offsets second
<!-- bite: 42627710-3db5-4be5-ad5a-1b33dd3f4b90 -->

**Put in the values.** Generation 1: $h_4 = \frac{0 + 0}{2} + 3 = \mathbf{3}$. One hill, placed by one offset.

Generation 2, left half: $h_2 = \frac{h_0 + h_4}{2} + (-1.5) = \frac{0 + 3}{2} - 1.5 = 1.5 - 1.5 = \mathbf{0}$.

Generation 2, right half: $h_6 = \frac{h_4 + h_8}{2} + 0.75 = \frac{3 + 0}{2} + 0.75 = 1.5 + 0.75 = \mathbf{2.25}$.

Profile now: $(0,0), (2,0), (4,3), (6,2.25), (8,0)$. The $x = 2$ offset exactly cancelled its average — a flat shoulder; the $x = 6$ offset sat on top of its average — a shoulder that stays high. Same rule, opposite luck, which is precisely the texture randomness buys. In 2D the same step runs on a grid: each new grid point takes the average of its neighbours plus a shrinking offset, and the finished height grid is the terrain mesh of [[computer-graphics/26-geometry-and-meshes|lesson 26]].

## L-systems: shapes from rewriting strings
<!-- bite: 78e9a0f1-0553-4fb6-92fa-5ddc3868c005 -->

An L-system grows by rewriting. Start with the **axiom** string. Every generation, replace *every* symbol simultaneously by its rule — parallel rewriting, like every cell dividing at once. Read the final string as instructions for a turtle: `F` means step forward, `+` and `-` mean turn. A plant is branching instructions; a fractal curve is steps and turns; both are strings first.

## Worked example 4: three generations by hand
<!-- bite: b70f552f-96df-4766-96e3-f3d9f5bb5e1c -->

**Formula.** Rewrite every symbol at once: $A \to AB$, $B \to A$. The axiom is $A$.

**Knowns:** the rules above, generation 0 $= A$.

**Unknowns:** generations 1, 2, 3 $= ?$; the length at each generation $= ?$

![An L-system rewritten three times. Axiom A with rules A becomes A B and B becomes A gives A, then A B, then A B A, then A B A A B: lengths 1, 2, 3, 5. Below, the Koch rule F becomes F plus F minus F minus F plus F drawn with a turtle turning 90 degrees at each sign gives one square bump of 5 segments](images/part2-procedural-lsystem.svg)

## Worked example 4 continued: every symbol, every time
<!-- bite: 1b569cc0-998f-4fbf-922d-88be3ea3a6eb -->

**Put in the values.** Generation 1: rewrite the axiom's one symbol: $A \to AB$: **`AB`**, length $2$.

Generation 2: rewrite *both* symbols of `AB` — $A \to AB$ and $B \to A$, side by side: `AB` + `A` = **`ABA`**, length $3$.

Generation 3: `ABA` $\to$ $AB$ + $A$ + $AB$ = **`ABAAB`**, length $5$.

Lengths $1, 2, 3, 5$ — each generation's length is the sum of the two before, because every $A$ becomes two symbols and every $B$ becomes one. The Koch rule in the picture works the same way with drawing symbols: axiom `F`, rule $F \to$ `F+F-F-F+F`. One generation has $5$ `F`s; generation 2 replaces each of those $5$, giving $25$ steps, plus the $4 + 5 \times 4 = 24$ turn signs the replacements and the original string carry — $49$ symbols in all. Rules this small, rewritten this mechanically, are how whole branching plants and fractal coastlines are specified in a line or two.

## Fractal Brownian motion: octaves of noise
<!-- bite: 3d4c9f90-410d-46fa-94f9-979b536cf0be -->

One octave of value noise is smooth blobs at one scale — hills with no detail. **fBm** adds the same noise at twice the frequency and half the amplitude (an **octave**), again and again: big shape from the first octave, detail piled on by the later ones. Normalise by the sum of amplitudes so the result stays in range.

**Formula.** $\text{fBm}(\mathbf{p}) = \dfrac{\sum_k a_k\, n_k(2^k \mathbf{p})}{\sum_k a_k}$, with amplitudes $a_k$ halving each octave.

## Worked example 5: three octaves at one point
<!-- bite: 5f5f63a1-e65f-4447-a293-fcc08ff3ba0b -->

**Formula.** $\text{fbm} = \dfrac{a_1 n_1 + a_2 n_2 + a_3 n_3}{a_1 + a_2 + a_3}$.

**Knowns:** amplitudes $a = 1, 0.5, 0.25$ (halving). At one point the three octaves' noise values are $n_1 = 0.6$ (coarsest), $n_2 = 0.8$, $n_3 = 0.2$ (finest).

**Unknowns:** each octave's contribution $= ?$; the normalised fBm value $= ?$

![Fractional Brownian motion at one point, three octaves. Octave values 0.6, 0.8 and 0.2 with amplitudes 1, 0.5 and 0.25 contribute 0.60, 0.40 and 0.05. The sum 1.05 divided by the amplitude sum 1.75 gives 0.6. At right, a tiny 3 by 3 terrain height grid: 9 vertices, 4 squares, 8 triangles](images/part2-procedural-fbm.svg)

## Worked example 5 continued: coarse sets the height, fine adds texture
<!-- bite: cdc6c479-d1d6-427e-8b91-603fa7bdb55c -->

**Put in the values.** Contributions: $1 \times 0.6 = \mathbf{0.60}$; $0.5 \times 0.8 = \mathbf{0.40}$; $0.25 \times 0.2 = \mathbf{0.05}$. Sum $= 1.05$. Amplitude sum $= 1 + 0.5 + 0.25 = 1.75$.

Normalised: $\text{fbm} = 1.05 / 1.75 = \mathbf{0.6}$.

The coarsest octave alone already said $0.6$; the finer two pulled it down and back up to land on $0.6$ again here — at another point they would move it more. That is the division of labour: octave 1 decides hill or valley, the rest decide how craggy the hill is.

And the terrain this builds is [[computer-graphics/26-geometry-and-meshes|lesson 26]]'s mesh: evaluate fBm at each point of a $3 \times 3$ grid and the heights in the picture's grid — $9$ vertices, $4$ squares $= 8$ triangles, $24$ indices — are that mesh in miniature. Bigger worlds are the same counts with bigger grids.

## Runnable check
<!-- bite: 8a1c3bfc-c91c-4deb-aa28-7dc2196906e6 -->

All five examples are one short program. Run it and check every line against the hand working above:

```python
# procedural.py — run: python3 procedural.py
import math

def smooth(t):
    return t * t * (3 - 2 * t)

def lerp(a, b, t):
    return a + t * (b - a)

def value_noise_2d(lat, x, y):
    ix, iy = math.floor(x), math.floor(y)      # lattice cell, also for negative x, y
    tx, ty = x - ix, y - iy                     # fractional offsets in the cell
    sx, sy = smooth(tx), smooth(ty)
    bottom = lerp(lat[(ix, iy)], lat[(ix + 1, iy)], sx)
    top = lerp(lat[(ix, iy + 1)], lat[(ix + 1, iy + 1)], sx)
    return lerp(bottom, top, sy)

def midpoint(offsets_by_level):
    h = {0: 0.0, 8: 0.0}
    step = 8
    for offsets in offsets_by_level:
        step //= 2
        for x, off in offsets.items():
            h[x] = (h[x - step] + h[x + step]) / 2 + off
    return [h[x] for x in sorted(h)]

def lsystem(axiom, rules, gens):
    s = axiom
    for _ in range(gens):
        s = ''.join(rules.get(ch, ch) for ch in s)
    return s

lat = {(0, 0): 0.2, (1, 0): 0.8, (0, 1): 0.6, (1, 1): 0.4}
print('value noise at (0.25, 0.5):', value_noise_2d(lat, 0.25, 0.5))
vals = [0.0, 1.0, 0.2, 0.8]
print('1D at x=1.25:  smooth', round(lerp(vals[1], vals[2], smooth(0.25)), 4),
      ' straight', round(lerp(vals[1], vals[2], 0.25), 4))
print('midpoint heights:', midpoint([{4: 3.0}, {2: -1.5, 6: 0.75}]))
print('lsystem gen 3:', lsystem('A', {'A': 'AB', 'B': 'A'}, 3))
koch2 = lsystem('F', {'F': 'F+F-F-F+F'}, 2)
print('koch gen 2: F count', koch2.count('F'), 'length', len(koch2))
amps, ns = [1.0, 0.5, 0.25], [0.6, 0.8, 0.2]
fbm = sum(a * n for a, n in zip(amps, ns)) / sum(amps)
print('fbm:', round(fbm, 4))
heights = [[0, 2, 1], [3, 5, 2], [1, 2, 0]]
verts = len(heights) * len(heights[0])
tris = (len(heights) - 1) * (len(heights[0]) - 1) * 2
print('terrain grid:', verts, 'vertices,', tris, 'triangles,', tris * 3, 'indices')
```

Save it as `procedural.py` and run `python3 procedural.py`. You should see:

```text
value noise at (0.25, 0.5): 0.43125
1D at x=1.25:  smooth 0.875  straight 0.8
midpoint heights: [0.0, 0.0, 3.0, 2.25, 0.0]
lsystem gen 3: ABAAB
koch gen 2: F count 25 length 49
fbm: 0.6
terrain grid: 9 vertices, 8 triangles, 24 indices
```

Worked examples 1–5, all checking out — including the Koch count, $25$ steps in a $49$-symbol string, which the code counts rather than trusts.

## Common pitfalls
<!-- bite: 898bb336-98e1-4f99-967d-28905cba4bcb -->

1. **Using the raw fraction instead of the eased one.** Straight-line interpolation between lattice values creases at every lattice point (worked example 2). Smoothstep's zero slope at $t = 0$ and $t = 1$ is what removes the crease.
2. **Forgetting the floor for negative coordinates.** At $x = -0.5$ the cell starts at $-1$ and the fraction is $0.5$ — truncating toward zero puts the point in the wrong cell with a negative fraction, and the noise tears along the axes.
3. **Letting midpoint offsets stay big.** If the offset range does not shrink each generation, late points jump as wildly as early ones and the profile turns to spikes. Halving (or similar) is what makes it terrain instead of static.

## Common pitfalls: growth rules
<!-- bite: bc49b45b-882c-432f-ac92-bdf3981c342d -->

4. **Rewriting an L-system left-to-right in place.** Rules apply in parallel, to the whole previous generation at once. Rewriting the string you are still reading lets new symbols be rewritten again in the same generation, and the counts explode differently (worked example 4).
5. **Skipping the fBm normalisation.** An unnormalised sum of octaves drifts out of the value range as octaves are added — heights clip or blow up. Divide by the amplitude sum (worked example 5).
6. **Treating the seed as decoration.** Different seeds, different shapes — that is the point — but an unrecorded seed makes a shape nobody can rebuild. Log the seed with the asset, always.

## Limits: what rules cannot choose
<!-- bite: c326342a-e40e-4117-8847-104149fb5574 -->

- **Generative is not the same as designed.** Noise and rewriting produce plausible variety, not intention: a valley exactly *here*, a branch exactly *there*. Hero shapes still get placed by hand; procedure fills the acres around them.
- **Every method has a signature.** Value noise with smoothstep shows its lattice if you stare; midpoint displacement repeats its midpoint rhythm; fBm's octaves can read as the same mountain everywhere. Recognising the signature is how you know which knob you are hearing.
- **Counts grow fast.** L-system lengths and terrain grids multiply per generation and per doubling — the $49$-symbol Koch string and the $24$-index toy grid are the small end of their curves.

## Practice — independent tasks
<!-- bite: 71d20c3b-e360-4aa2-8e53-eb08541501a5 -->

1. **Negative lattice** — lattice values $(-1,0)=0.9$, $(0,0)=0.1$, $(-1,1)=0.3$, $(0,1)=0.7$; evaluate at $(-0.5, 0.25)$. **Done when** your cell is columns $-1$ to $0$ with $t_x = 0.5$, $s_x = 0.5$, $s_y = 0.15625$, bottom and top both $0.5$, and the value is **0.5**.
2. **One more generation** — continue worked example 3 to generation 3 with offsets $+0.4$ at $x=1$, $-0.3$ at $x=3$, $+0.2$ at $x=5$, $-0.1$ at $x=7$ (range halved again to at most $0.75$). **Done when** the new heights are $0.4, 1.2, 2.825, 1.025$ at $x = 1, 3, 5, 7$ respectively — averages $0$, $1.5$, $2.625$ and $1.125$ plus their offsets — between the old profile's points.

## Check your understanding
<!-- bite: da4535f8-d960-4bba-86a0-174d47a23ec8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="17a3e18f" -->
   What does fixing a seed buy you in procedural modelling?

   - [ ] The shape becomes smoother
   - [x] The same rule rebuilds the identical shape every run
   - [ ] The noise becomes true random noise

   <details><summary>Answer</summary>

   Repeatability. Same seed, same pseudo-random sequence, same shape — which is what makes a generated shape debuggable and shippable.

   </details>

2. <!-- q: mcq id="17a5dfba" -->
   Why is smoothstep used instead of the raw fraction in value noise?

   - [x] Its slope is zero at lattice points, so joins have no crease
   - [ ] It is faster to compute
   - [ ] It removes the lattice values

   <details><summary>Answer</summary>

   $s(t) = t^2(3-2t)$ is flat at $t = 0$ and $t = 1$, so eased pieces meet smoothly at lattice points instead of kinking (worked example 2).

   </details>

3. <!-- q: gap id="462f954e" answers="average;offset" -->
   Fill in the gaps. In midpoint displacement, a new point's height is the ___ of its neighbours plus a random ___.

   <details><summary>Answer</summary>

   Average, then offset. The average keeps the shape anchored to what came before; the shrinking offset adds the roughness.

   </details>

4. <!-- q: mcq id="c6cb7172" -->
   An L-system's rules are applied how, each generation?

   - [ ] One symbol at a time, left to right, in place
   - [x] In parallel: every symbol of the old string is replaced at once
   - [ ] Only to the first symbol

   <details><summary>Answer</summary>

   In parallel. Rewriting in place would let freshly written symbols be rewritten again in the same generation — a different system entirely.

   </details>

5. <!-- q: open id="fcb65b0d" -->
   A terrain looks like the same mountain repeated everywhere. Which part of the method is showing, and what knob do you turn?

   <details><summary>Answer</summary>

   The method's signature: one noise scale (or one octave recipe) tiling across the world. Vary the scales — more octaves, a domain warp, a second seeded field modulating amplitude — so the character changes region to region instead of repeating.

   </details>

## Check your understanding: worked problems
<!-- bite: 096dfafa-18de-4dd6-b62a-21ba61c141e8 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="293187a4" answer="0.5625" -->
   1D value noise: lattice values $0.4$ at $x=2$ and $0.9$ at $x=3$. With smoothstep easing, what is the value at $x = 2.5$?

   <details><summary>Answer</summary>

   Fraction $t = 0.5$, eased $s(0.5) = 0.5$. Value $= 0.4 + 0.5 \times (0.9 - 0.4) = 0.4 + 0.25 = 0.5625$. At the midpoint easing changes nothing — it bites near the lattice points.

   </details>

2. <!-- q: exact id="cb343927" answer="1.75" -->
   Midpoint displacement: neighbours at heights $2$ and $5$, offset $-1.75$. What is the new midpoint height?

   <details><summary>Answer</summary>

   Average $= (2 + 5)/2 = 3.5$; plus offset: $3.5 - 1.75 = 1.75$.

   </details>

3. <!-- q: exact id="ba7999e8" answer="8" -->
   An L-system has axiom $A$ and rules $A \to AB$, $B \to A$. How long is generation 4?

   <details><summary>Answer</summary>

   Lengths run $1, 2, 3, 5$, each the sum of the two before: generation 4 has length $3 + 5 = 8$.

   </details>

4. <!-- q: exact id="bc52c3a4" answer="144" -->
   A square terrain grid has $7 \times 7$ height vertices. Each square makes 2 triangles and each triangle stores 3 indices. How many indices?

   <details><summary>Answer</summary>

   Squares: $6 \times 6 = 36$; triangles: $72$; indices: $3 \times 72 = 144$.

   </details>

5. <!-- q: exact id="4539249f" answer="0.5" -->
   fBm with amplitudes $1, 0.5$ and octave values $0.4, 0.7$: what is the normalised value?

   <details><summary>Answer</summary>

   Contributions: $1 \times 0.4 = 0.4$ and $0.5 \times 0.7 = 0.35$; sum $0.75$. Divide by the amplitude sum $1.5$: $0.75 / 1.5 = 0.5$.

   </details>

## Before moving on
<!-- bite: c79d2cc5-0d34-42ca-9df7-2a2ba69b1ef2 -->

You can now grow a shape three ways — interpolate seeded noise, displace midpoints, rewrite a string — combine octaves into terrain, and count the mesh the terrain becomes, with the seed recorded so it all rebuilds. **Next:** [[computer-graphics/28-the-transform-pipeline|The Transform Pipeline]]. A procedurally built mesh still sits in its own local coordinates; the transform pipeline is the chain of matrices that carries every one of its vertices to its spot on the screen.

## Related
<!-- bite: 65484ab8-b2e0-4cab-819d-f92555f6ce08 -->

- [[computer-graphics/26-geometry-and-meshes|Geometry and Meshes]] — the mesh a procedural terrain becomes, and its storage counts
- [[computer-graphics/18-chaikins-algorithm|Chaikin's Algorithm]] — refinement without randomness, the deterministic cousin
- [[computer-graphics/31-textures-and-sampling|Textures and Sampling]] — procedural texturing, this lesson's noise on a surface
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: c69dfa89-e4ee-4844-82a0-b06cba6264f8 -->

**Level:** Intermediate. **Covers:** Building shapes, terrain and motion from rules and noise instead of by hand: value noise with smoothstep easing (2D at a fresh point; 1D against straight lines), midpoint displacement over two generations, an L-system rewritten three generations (and the Koch rule counted), and fBm over three octaves normalised, ending in the height-grid mesh counts — five worked examples, each pictured in `scripts/diagrams/cg_part2.py` (`procedural_value_noise`, `procedural_noise_line`, `procedural_midpoint`, `procedural_lsystem`, `procedural_fbm`), plus a runnable check verified against the lesson's own code block.

Written from the stub planned from the SSG 511 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide, and brought to standard on writing: Before you start, an everyday picture, numbered terms, pitfalls and limits, and a 10-question quiz with a worked-problems set.

Planned from the SSG 511 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
