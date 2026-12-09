---
id: 599b14c1-fca7-4ebd-9047-900ca1bb9036
---

# Vectors 4: Vectors with Any Number of Parts

A vector can have any number of parts, like a document stored as how often each of 50,000 words appears, and every rule from parts 1 to 3 still works on it.

## Before you start
<!-- bite: f27822a4-c826-4657-9b94-1d6079b88f3c -->

You can add and scale vectors and find their length ([[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]]), and work out a dot product, an angle and a shadow length ([[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3]]).

**After this lesson you will be able to:**

1. Add, scale and measure vectors with any number of parts, and say which operation doesn't survive the move beyond three.
2. Project one vector onto another, and split a vector into a part along it and a part at right angles.
3. Prove the **Cauchy–Schwarz inequality**, and get the triangle inequality from it.
4. Explain **cosine similarity**, and why it compares documents better than distance does.

## What vectors with many parts are
<!-- bite: ffc4369e-a586-495c-b6a7-45e315f45caa -->

In parts 1 to 3 every vector had 2 or 3 parts, so you could draw it as an arrow. Plenty of useful vectors have far more.

A document can be stored as how often each word in the dictionary appears in it: one part per word, so maybe 50,000 parts. An AI model stores the meaning of a sentence as a list of 1,536 numbers. Neither can be drawn. But the **rules** don't change: you can still add them, scale them, take dot products, measure angles, and ask whether two point the same way.

That's this lesson. Everything is done with formulas on the parts, so nothing depends on being able to picture it.

## Terms used in this lesson
<!-- bite: 8d3b55f8-aa93-42ce-872b-fdfb72009acd -->

1. **Component**: This is one part of a vector. In $a = (a_1, a_2, \dots, a_n)$, the components are $a_1$ up to $a_n$, and $n$ is how many there are.
2. **Norm**: This is another name for a vector's length, written $\lVert a \rVert$ in this lesson.
3. **Linear combination**: This is a sum of scaled vectors, $c_1v_1 + c_2v_2 + \dots$. It's the most used phrase in linear algebra.
4. **Orthogonal**: This means at right angles, and with many parts it is defined as "dot product zero".
5. **Cosine similarity**: This is the cosine of the angle between two vectors, used to say how alike two lists of numbers are.

## The same rules, any number of parts
<!-- bite: 709cd98c-0528-48db-a572-ee6d10e9e4af -->

Adding, scaling, length and the dot product all work part by part, so they carry over unchanged:

$$a + b = (a_1+b_1, \dots, a_n+b_n), \qquad ka = (ka_1, \dots, ka_n)$$

$$\lVert a \rVert = \sqrt{a_1^2 + a_2^2 + \cdots + a_n^2}, \qquad a \cdot b = a_1b_1 + a_2b_2 + \cdots + a_nb_n = \sum_{i=1}^{n} a_i b_i$$

Worked, with four parts: $a = (1, 2, 2, 4)$ has length $\sqrt{1 + 4 + 4 + 16} = \sqrt{25} = 5$. And $(1, 2, 2, 4) \cdot (2, 0, 1, 1) = 2 + 0 + 2 + 4 = 8$. No arrow to draw, but you can still draw the parts, as the next picture shows.

**One thing does not carry over: the cross product.** It only exists with 3 parts. Anything built on it stays stuck in 3D.

## Seeing four parts as bars
<!-- bite: 529fef8f-636d-429b-94db-8a10b5bf5acf -->

![Vectors with four parts drawn as bar charts, one bar per part. a = (1, 2, 2, 4), b = (2, 0, 1, 1), a + b = (3, 2, 3, 5). The part-by-part products (2, 0, 2, 4) add to 8, the dot product. The squares of a, (1, 4, 4, 16), add to 25, and the square root, 5, is the length](../../images/sweep-vec-bars.svg)

With four parts there's no arrow, but each part can be a bar. Adding goes bar by bar. The dot product multiplies bar by bar, $(2, 0, 2, 4)$, and adds: $8$. The length squares each bar of $a$, $(1, 4, 4, 16)$, adds to $25$, and takes the square root: $5$.

## The angle, defined by the dot product
<!-- bite: 1ad5f742-2d92-44e3-887e-7f73ee4846f4 -->

In 2D and 3D, $a \cdot b = \lVert a \rVert\,\lVert b \rVert \cos\theta$ is a fact about an angle you can see. With 50 parts there's no angle to see, so the formula is turned round and used to **define** the angle:

$$\cos\theta = \frac{a \cdot b}{\lVert a \rVert\,\lVert b \rVert}$$

This only makes sense if the right-hand side always lands between −1 and 1, because no angle has a cosine outside that range. Is it guaranteed? Yes, and the proof is the Cauchy–Schwarz inequality, coming up after projection.

## Seeing the angle
<!-- bite: fecbdae0-b933-4434-93d8-4fef965ebcd1 -->

The formula is the same one you drew in part 3:

![a = (3, 4) and b = (2, 1) with the angle of about 26.6 degrees between them. The green bar is the shadow of a on the line of b, of length 10 over root 5, about 4.47.](../../images/vec-dot-angle.svg)

The picture is the 2D case from part 3. With more parts the same formula runs; you just can't draw it.

## Projection as a vector
<!-- bite: f42ddc5a-fe14-4116-afd3-0623bfdcb0cb -->

In part 3 the shadow of $a$ on $b$ was a length. To get the shadow as a **vector**, ask how many copies of $b$ it takes:

$$\operatorname{proj}_b a = \left(\frac{a \cdot b}{b \cdot b}\right) b$$

The fraction is a number (how many copies of $b$), and multiplying by $b$ turns it back into a vector along $b$.

Worked: $a = (2, 4)$ and $b = (3, 1)$. $a \cdot b = 6 + 4 = 10$ and $b \cdot b = 9 + 1 = 10$, so the fraction is 1 and $\operatorname{proj}_b a = (3, 1)$.

## Splitting a vector in two
<!-- bite: 8432cff2-d16a-454e-a5b6-9238c11c28ab -->

Take the projection away from $a$ and what's left is at right angles to $b$:

$$a = \underbrace{\operatorname{proj}_b a}_{\text{along } b} + \underbrace{(a - \operatorname{proj}_b a)}_{\text{at right angles to } b}$$

For our example, $a - (3, 1) = (-1, 3)$, and $(-1, 3) \cdot (3, 1) = -3 + 3 = 0$. ✓

![Projecting a = (2, 4) onto b = (3, 1): the parallel part is (3, 1) along b, the perpendicular part is (minus 1, 3), and they add back to a.](../../images/vec-projection-split.svg)

Every vector splits this way, and only one way. Fitting a straight line to data, and building a set of directions all at right angles to each other (Gram–Schmidt, in the lab), are both made of this split.

## The Cauchy–Schwarz inequality
<!-- bite: 91c1d3ef-faec-48c0-9207-0455a95c48de -->

**The claim:** for any two vectors, with any number of parts,

$$\lvert a \cdot b \rvert \le \lVert a \rVert\,\lVert b \rVert$$

and the two sides are equal exactly when one vector is a multiple of the other.

In 2D it says something you can see: **a shadow is never longer than the stick.** The shadow of $a$ on $b$ has length $\lvert a \cdot b \rvert / \lVert b \rVert$, and that's at most $\lVert a \rVert$.

## Seeing Cauchy–Schwarz
<!-- bite: c4fa5f62-dacc-4252-9ac6-0947cd0d6e46 -->

On the left the two vectors point different ways, so the shadow is shorter than the stick. On the right they point the same way, and the shadow is the whole stick: the equal case.

![Left: a = (2, 4), b = (3, 1); the shadow of a on b is 3.16, shorter than a at 4.47, and |a·b| = 10 is less than |a||b| = 14.14. Right: b = (1, 2) is parallel to a, so the shadow is all of a, and |a·b| = 10 equals |a||b| = 10.](../../images/vec-cauchy-schwarz.svg)

Divide both sides by $\lVert a \rVert\,\lVert b \rVert$ and you get $-1 \le \cos\theta \le 1$: the angle formula is safe in any number of dimensions.

## Why Cauchy–Schwarz is true
<!-- bite: f9155520-ed72-4f75-b203-90eaa1234957 -->

The proof uses one fact: a length squared can't be negative. Take the vector $a - tb$ for any number $t$:

$$0 \le \lVert a - tb \rVert^2 = (a - tb) \cdot (a - tb) = \lVert a \rVert^2 - 2t\,(a \cdot b) + t^2\lVert b \rVert^2$$

The right-hand side is a **quadratic in $t$** that never goes below zero. So it can't cross the axis twice, which means its discriminant is at most zero. For a quadratic $At^2 + Bt + C$ that's $B^2 - 4AC$, and here $A = \lVert b \rVert^2$, $B = -2(a \cdot b)$ and $C = \lVert a \rVert^2$:

$$4(a \cdot b)^2 - 4\lVert b \rVert^2\lVert a \rVert^2 \le 0$$

Divide by 4, move the second term over and take square roots: $\lvert a \cdot b \rvert \le \lVert a \rVert\,\lVert b \rVert$. $\blacksquare$

Equal means the discriminant is exactly zero, so $\lVert a - tb \rVert = 0$ for some $t$, which means $a = tb$: one is a multiple of the other. Nothing in the proof used pictures or the number of parts.

## The triangle inequality
<!-- bite: 28d69476-853a-4f68-a3b7-2124ef848f81 -->

Cauchy–Schwarz gives a second famous fact in three lines:

$$\lVert a+b \rVert^2 = \lVert a \rVert^2 + 2(a \cdot b) + \lVert b \rVert^2 \le \lVert a \rVert^2 + 2\lVert a \rVert\lVert b \rVert + \lVert b \rVert^2 = \left(\lVert a \rVert+\lVert b \rVert\right)^2$$

so $\lVert a+b \rVert \le \lVert a \rVert + \lVert b \rVert$. **No detour is shorter than going straight.**

![Left: a = (3, 1) then b = (1, 3); the straight route a + b = (4, 4) is 5.66, shorter than the detour 3.16 + 3.16 = 6.32. Right: a = (2, 1) then b = (4, 2) point the same way, so both routes are 6.71.](../../images/vec-triangle-inequality.svg)

It's only equal when there's no turn: $a$ and $b$ point the same way.

## Predict before reading on
<!-- bite: 6a1b0318-b894-4032-a0b9-2456a76a2368 -->

> [!TIP]
> **Predict first.** Two documents are stored as word counts. Document A uses every word exactly twice as often as document B: same topic, just twice as long. What is the **angle** between their vectors, and what is the **distance** between them? Which is the better measure of "same topic"? The answer is in the next two sections.

## Cosine similarity
<!-- bite: 6b9f5796-dca7-4388-98f9-34197154f22d -->

Comparing two documents by the **distance** between their word-count vectors punishes length: a long article and a short note on the same topic sit far apart, just because one has bigger numbers.

Comparing them by the **angle** doesn't. Scaling a vector doesn't change its direction, so

$$\text{similarity}(a, b) = \cos\theta = \frac{a \cdot b}{\lVert a \rVert\,\lVert b \rVert}$$

is 1 for the same direction, 0 for right angles, and (for counts, which are never negative) never below 0.

## Seeing cosine similarity
<!-- bite: 19c5b2e0-c3eb-4dc6-852f-6f9eba8194b7 -->

Shrink the dictionary to two words, "cache" and "recipe", and documents become 2D arrows you can draw:

![A note (4, 1) and the same note twice as long (8, 2) point the same way: cosine similarity 1, though they are 4.12 apart. A baking post (1, 5) points another way: cosine similarity 0.43.](../../images/vec-cosine-similarity.svg)

The note and its doubled copy have similarity exactly 1, even though they're 4.12 apart. That answers the prediction: angle 0°, distance large, and **angle** is the right measure of "same topic". Every "find similar documents" or "find similar songs" feature is this formula, with hundreds or thousands of parts. It's just the dot product with the lengths divided out, and Cauchy–Schwarz is what makes it a real cosine.

## Worked example: the lab
<!-- bite: 25b5ca99-be72-467f-8361-4dfe44d6af8f -->

Save this as `vectors.py` in any empty folder and run `python3 vectors.py`. It uses only the standard library and writes no files. It checks every claim in this lesson on vectors with 2, 3, 6 and 10 parts.

```python
"""Vector algebra that does not depend on being able to draw the vectors."""
import math

EPS = 1e-9


def add(a, b):     return tuple(x + y for x, y in zip(a, b))
def sub(a, b):     return tuple(x - y for x, y in zip(a, b))
def scale(a, k):   return tuple(k * x for x in a)
def dot(a, b):     return sum(x * y for x, y in zip(a, b))
def norm(a):       return math.sqrt(dot(a, a))


def unit(a):
    n = norm(a)
    if n < EPS:
        raise ValueError("the zero vector has no direction")
    return scale(a, 1 / n)


def angle_between(a, b):
    c = dot(a, b) / (norm(a) * norm(b))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def project(a, b):
    """The part of a that points along b."""
    return scale(b, dot(a, b) / dot(b, b))


def cosine_similarity(a, b):
    return dot(a, b) / (norm(a) * norm(b))


def gram_schmidt(vectors):
    """Turn a list of vectors into an orthogonal set spanning the same space."""
    out = []
    for v in vectors:
        w = v
        for u in out:                       # subtract off every direction already taken
            w = sub(w, project(w, u))
        if norm(w) > 1e-8:                  # discard anything already spanned
            out.append(w)
    return out


if __name__ == "__main__":
    print("Block 1 - the same formulas in 2, 3 and 10 dimensions")
    for v in [(3.0, 4.0), (1.0, 2.0, 2.0), tuple(float(i) for i in range(1, 11))]:
        print(f"  dim {len(v):2}: norm = {norm(v):9.6f},  unit norm = {norm(unit(v)):.9f}")
        assert abs(norm(unit(v)) - 1) < EPS
    assert abs(norm((3.0, 4.0)) - 5.0) < EPS         # the 3-4-5 triangle
    try:
        unit((0.0, 0.0, 0.0))
    except ValueError as e:
        print(f"  the zero vector: {e}")

    print()
    print("Block 2 - Cauchy-Schwarz and the triangle inequality")
    print("            a.b      |a||b|    slack      |a+b|   |a|+|b|")
    pairs = [((3.0, 4.0), (4.0, 3.0)),
             ((1.0, 0.0), (0.0, 1.0)),
             ((2.0, 1.0), (4.0, 2.0)),                # parallel: equality case
             ((1.0, 2.0, 3.0), (-2.0, 0.0, 5.0))]
    for a, b in pairs:
        cs_lhs, cs_rhs = abs(dot(a, b)), norm(a) * norm(b)
        tri_lhs, tri_rhs = norm(add(a, b)), norm(a) + norm(b)
        print(f"  {cs_lhs:9.4f}  {cs_rhs:9.4f}  {cs_rhs - cs_lhs:8.4f}"
              f"  {tri_lhs:9.4f}  {tri_rhs:9.4f}")
        assert cs_lhs <= cs_rhs + EPS
        assert tri_lhs <= tri_rhs + EPS
    # the parallel pair should hit equality in BOTH inequalities
    a, b = (2.0, 1.0), (4.0, 2.0)
    assert abs(abs(dot(a, b)) - norm(a) * norm(b)) < EPS
    assert abs(norm(add(a, b)) - (norm(a) + norm(b))) < EPS
    print("  row 3 is the equality case: b = 2a, so the vectors are parallel")

    print()
    print("Block 3 - every vector splits into parallel and perpendicular parts")
    a, b = (4.0, 3.0), (1.0, 0.0)
    par = project(a, b)
    perp = sub(a, par)
    print(f"  a = {a}, b = {b}")
    print(f"    parallel part      {par}")
    print(f"    perpendicular part {perp}")
    print(f"    they sum back to   {add(par, perp)}")
    print(f"    perp . b = {dot(perp, b):.9f}  (must be zero)")
    assert abs(dot(perp, b)) < EPS
    assert all(abs(x - y) < EPS for x, y in zip(add(par, perp), a))
    # Pythagoras holds for the two parts
    assert abs(norm(a) ** 2 - (norm(par) ** 2 + norm(perp) ** 2)) < EPS
    print(f"    |a|^2 = |par|^2 + |perp|^2: {norm(a)**2:.6f}"
          f" = {norm(par)**2:.6f} + {norm(perp)**2:.6f}")

    print()
    print("Block 4 - comparing documents, where no picture is available")
    VOCAB = ["cache", "memory", "latency", "recipe", "flour", "oven"]
    docs = {
        "systems note ": (4, 6, 5, 0, 0, 0),
        "same, longer ": (8, 12, 10, 0, 0, 0),      # exactly twice as long
        "systems essay": (2, 9, 7, 0, 1, 0),
        "baking post  ": (0, 1, 0, 5, 7, 6),
    }
    names = list(docs)
    print(f"  vocabulary: {VOCAB}")
    print("                     " + "".join(f"{n[:9]:>11}" for n in names))
    for n1 in names:
        row = "".join(f"{cosine_similarity(docs[n1], docs[n2]):11.4f}" for n2 in names)
        print(f"  {n1}      {row}")
    # a document and a scaled copy of it are at angle zero
    assert abs(cosine_similarity(docs["systems note "], docs["same, longer "]) - 1) < EPS
    print("  'systems note' and 'same, longer' have similarity exactly 1.0:")
    print("    identical direction, because one is a scalar multiple of the other")
    d = norm(sub(docs["systems note "], docs["same, longer "]))
    print(f"    yet the DISTANCE between them is {d:.4f} - which is why angle wins")
    assert d > 5
    assert cosine_similarity(docs["systems note "], docs["baking post  "]) < 0.1
    print("  and the baking post is nearly orthogonal to all three systems notes")

    print()
    print("Block 5 - Gram-Schmidt: building an orthogonal set by repeated projection")
    basis = [(1.0, 1.0, 0.0), (1.0, 0.0, 1.0), (0.0, 1.0, 1.0)]
    ortho = gram_schmidt(basis)
    for i, v in enumerate(ortho):
        print(f"  v{i+1} = {tuple(round(x, 6) for x in v)}")
    for i in range(len(ortho)):
        for j in range(i + 1, len(ortho)):
            assert abs(dot(ortho[i], ortho[j])) < 1e-9, (i, j)
    print("  every pair is orthogonal, to within 1e-9")

    dependent = [(1.0, 1.0, 0.0), (2.0, 2.0, 0.0), (0.0, 0.0, 3.0)]
    result = gram_schmidt(dependent)
    print(f"  given a dependent set of 3, Gram-Schmidt returns {len(result)} vectors")
    print("    the second was already spanned by the first, so it contributed nothing")
    assert len(result) == 2

    print()
    print("vectors: passed")
```

Expected output:

```text
Block 1 - the same formulas in 2, 3 and 10 dimensions
  dim  2: norm =  5.000000,  unit norm = 1.000000000
  dim  3: norm =  3.000000,  unit norm = 1.000000000
  dim 10: norm = 19.621417,  unit norm = 1.000000000
  the zero vector: the zero vector has no direction

Block 2 - Cauchy-Schwarz and the triangle inequality
            a.b      |a||b|    slack      |a+b|   |a|+|b|
    24.0000    25.0000    1.0000     9.8995    10.0000
     0.0000     1.0000    1.0000     1.4142     2.0000
    10.0000    10.0000    0.0000     6.7082     6.7082
    13.0000    20.1494    7.1494     8.3066     9.1268
  row 3 is the equality case: b = 2a, so the vectors are parallel

Block 3 - every vector splits into parallel and perpendicular parts
  a = (4.0, 3.0), b = (1.0, 0.0)
    parallel part      (4.0, 0.0)
    perpendicular part (0.0, 3.0)
    they sum back to   (4.0, 3.0)
    perp . b = 0.000000000  (must be zero)
    |a|^2 = |par|^2 + |perp|^2: 25.000000 = 16.000000 + 9.000000

Block 4 - comparing documents, where no picture is available
  vocabulary: ['cache', 'memory', 'latency', 'recipe', 'flour', 'oven']
                       systems n  same, lon  systems e  baking po
  systems note            1.0000     1.0000     0.9514     0.0649
  same, longer            1.0000     1.0000     0.9514     0.0649
  systems essay           0.9514     0.9514     1.0000     0.1307
  baking post             0.0649     0.0649     0.1307     1.0000
  'systems note' and 'same, longer' have similarity exactly 1.0:
    identical direction, because one is a scalar multiple of the other
    yet the DISTANCE between them is 8.7750 - which is why angle wins
  and the baking post is nearly orthogonal to all three systems notes

Block 5 - Gram-Schmidt: building an orthogonal set by repeated projection
  v1 = (1.0, 1.0, 0.0)
  v2 = (0.5, -0.5, 1.0)
  v3 = (-0.666667, 0.666667, 0.666667)
  every pair is orthogonal, to within 1e-9
  given a dependent set of 3, Gram-Schmidt returns 2 vectors
    the second was already spanned by the first, so it contributed nothing

vectors: passed
```

## Reading the lab
<!-- bite: 4a9bec75-aecc-4ff7-ab38-c20d632ba8a5 -->

Block 4 is the point of the lesson. Nothing there can be drawn: it's a six-part space of word counts. Yet every operation is the same one used on arrows, and the answer is exactly right: the note and its doubled copy are at angle zero, and the baking post is nearly at right angles to all of them.

Block 5 builds directions at right angles to each other by repeating the split from earlier: take each new vector, remove its shadow on every direction already chosen, and keep what's left. That's Gram–Schmidt.

## Common pitfalls
<!-- bite: e906d61c-fe38-4152-a4ed-dc34f5e4483b -->

1. **Using the cross product with more than three parts.** It doesn't exist there.
2. **Mixing up $a \cdot b$ (a number) with $\operatorname{proj}_b a$ (a vector).** The projection is the dot product divided by $b \cdot b$ and then multiplied by $b$ again; forgetting that last step is the usual slip.
3. **Normalising the zero vector.** It has no direction, and dividing by a length of 0 is undefined. The lab raises an error.
4. **Using distance where angle is wanted.** When size only reflects length or loudness (documents, ratings, sound), cosine similarity is usually the right measure.
5. **Trusting the cosine to stay in range on a computer.** Rounding can give $1.0000000000000002$, which crashes `acos`. Cauchy–Schwarz says it *should* be in range; clamp it anyway, as the lab does.
6. **Expecting Gram–Schmidt to return as many vectors as it was given.** If one input was already a combination of the others, it returns fewer. That's useful, not a bug.

## Check your understanding
<!-- bite: f00f6f2e-42d4-453f-b075-0be996e91cd3 -->

Try each one before you open the answer.

1. <!-- q: exact id="5f6a5ced" answer="7" -->
   What is the length of $(2, -3, 6)$?

   <details><summary>Answer</summary>

   7. $\sqrt{4 + 9 + 36} = \sqrt{49} = 7$. The unit vector is $\left(\tfrac27, -\tfrac37, \tfrac67\right)$.

   </details>

2. <!-- q: exact id="dcb5a2d5" answer="60" accept="60°" -->
   What is the angle in degrees between $(1, 0, 1)$ and $(0, 1, 1)$?

   <details><summary>Answer</summary>

   60°. $\cos\theta = \frac{0 + 0 + 1}{\sqrt2 \times \sqrt2} = \tfrac12$, so $\theta = 60°$.

   </details>

3. <!-- q: mcq id="6dc0e36a" -->
   Two vectors have $a \cdot b = 12$, $\lVert a \rVert = 3$ and $\lVert b \rVert = 4$. What can you say?

   - [ ] They are at right angles
   - [x] They point exactly the same way
   - [ ] They point exactly opposite ways
   - [ ] Nothing: this can't happen

   <details><summary>Answer</summary>

   They point exactly the same way. Cauchy–Schwarz says $\lvert a \cdot b \rvert \le 3 \times 4 = 12$, and here it's exactly 12: the equal case, so one is a multiple of the other. The dot product is positive, so it's a positive multiple, and the angle is 0°.

   </details>

4. <!-- q: mcq id="4b60856d" -->
   Which of these can you **not** do with two vectors of 5 parts each?

   - [ ] Find the angle between them
   - [x] Find their cross product
   - [ ] Project one onto the other

   <details><summary>Answer</summary>

   The cross product. It only exists with 3 parts. The angle and projection are both built from the dot product, which works with any number of parts.

   </details>

5. <!-- q: open id="39deeb89" -->
   Why does cosine similarity give 1 for a document and a copy of it that is twice as long, while the distance between them is not 0?

   <details><summary>Answer</summary>

   Doubling a vector changes its length but not its direction. Cosine similarity divides both lengths out, so it sees only direction and gives 1. Distance measures the gap between the two end points, which grows with the doubling.

   </details>

## Check your understanding: worked problems
<!-- bite: 0244c8ba-48cd-40f6-b83b-90d5161e93e6 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="fa4a5e79" answer="3" -->
   What is the length of the vector with 9 parts, all equal to 1?

   <details><summary>Answer</summary>

   3. $\sqrt{1 + 1 + \dots + 1} = \sqrt9 = 3$.

   </details>

2. <!-- q: gap id="43a2f93f" answers="3.2;2.4" -->
   Fill in the gaps. Projecting $a = (5, 0)$ onto $b = (4, 3)$ gives (___, ___).

   <details><summary>Answer</summary>

   (3.2, 2.4). $a \cdot b = 20$ and $b \cdot b = 25$, so the fraction is 0.8 and $0.8 \times (4, 3) = (3.2, 2.4)$. The part left over is $(1.8, -2.4)$, and $(1.8)(4) + (-2.4)(3) = 0$. ✓

   </details>

3. <!-- q: exact id="f2ad20dd" answer="0.444" sigfigs="3" accept="4/9" -->
   Two playlists are stored as play counts for 4 songs: $(1, 2, 0, 2)$ and $(2, 1, 2, 0)$. What is their cosine similarity?

   <details><summary>Answer</summary>

   4/9 ≈ 0.444. The dot product is $2 + 2 + 0 + 0 = 4$. Both lengths are $\sqrt{1 + 4 + 0 + 4} = 3$. So $4 / (3 \times 3) = 4/9$.

   </details>

4. <!-- q: mcq id="4fb84450" -->
   Someone reports $a \cdot b = 13$ with $\lVert a \rVert = 2$ and $\lVert b \rVert = 6$. What do you say?

   - [ ] The vectors are parallel
   - [ ] The angle is about 30°
   - [x] There's a mistake: Cauchy–Schwarz rules it out

   <details><summary>Answer</summary>

   There's a mistake. $\lvert a \cdot b \rvert$ can be at most $2 \times 6 = 12$, so 13 is impossible.

   </details>

5. <!-- q: exact id="6103a8f5" answer="8" -->
   $\lVert a \rVert = 3$ and $\lVert b \rVert = 5$. What is the largest $\lVert a + b \rVert$ can possibly be?

   <details><summary>Answer</summary>

   8. The triangle inequality says $\lVert a + b \rVert \le 3 + 5 = 8$, and it reaches 8 when $a$ and $b$ point the same way.

   </details>

## Practice: independent tasks
<!-- bite: 9d639551-4c14-43f7-81bf-edfe423d2f67 -->

Write `least_squares_fit(points)`: given $(x, y)$ data, find the straight line with the smallest total squared vertical error, using **projection**, not the memorised formulas.

1. Set it up with vectors. With $\mathbf{x}$ the list of $x$ values, $\mathbf{y}$ the list of $y$ values and $\mathbf{1}$ a list of ones, you want the combination $m\mathbf{x} + c\mathbf{1}$ closest to $\mathbf{y}$.
2. Use Gram–Schmidt to make $\{\mathbf{1}, \mathbf{x}\}$ into two directions at right angles, project $\mathbf{y}$ onto both, and recover $m$ and $c$.
3. Check that what's left over, $\mathbf{y} - (m\mathbf{x} + c\mathbf{1})$, has dot product 0 with both $\mathbf{x}$ and $\mathbf{1}$.
4. Compare with $m = \frac{n\sum xy - \sum x\sum y}{n\sum x^2 - (\sum x)^2}$ and $c = \bar{y} - m\bar{x}$, to within `1e-9`.
5. On data that lies exactly on a line, what's left over must be all zeros.

**Edge cases:** every $x$ the same (a vertical line, which no $y = mx + c$ fits: say what you return), fewer than two points, and exactly two points.

**Done when** step 3 passes on at least five datasets, your answers match the formulas, and you can say in one sentence why "smallest squared error" and "left-over part at right angles" are the same condition.

## Going further
<!-- bite: 2528236a-ddfe-40ae-9385-a2f062ecdc0b -->

1. **Length is a choice.** The Pythagoras length is one option. Adding the sizes of the parts, $\sum \lvert a_i \rvert$, gives "city-block" distance, used in LASSO regression because it pushes answers to have many zeros. Pythagoras is the standard because it's the only one that comes from a dot product, which is what makes angles and projection possible.
2. **Many parts behave strangely.** With 1,000 parts, two random vectors are almost always nearly at right angles. Intuition from 3D arrows misleads you, which is another reason to trust the formulas over the picture.
3. **Dot products run modern computing.** Multiplying matrices is a grid of dot products, and the "attention" step in AI language models is dot products between vectors. Graphics cards exist mostly to do this one operation fast.

## Before moving on
<!-- bite: 4d269773-cd7b-4797-8421-919e63a4e63f -->

You can work out lengths, angles and projections with any number of parts, split a vector into a part along another and a part at right angles, prove Cauchy–Schwarz from "a length squared can't be negative", and say why cosine similarity beats distance for comparing documents.

**Next:** [[mathematics/04-linear-algebra/03-systems-of-linear-equations/01-gaussian-elimination|Systems of Linear Equations]]: solving $A\mathbf{x} = \mathbf{b}$ the way software actually does it.

## Related
<!-- bite: c7b08d1d-ee2b-4219-b3f2-00f6f2b36957 -->

- [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3]]: the dot and cross products
- [[mathematics/04-linear-algebra/04-vector-spaces/01-vector-spaces|Vector Spaces]]: when polynomials and functions are vectors too
- [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]]: what acts on vectors

## About this lesson
<!-- bite: 1b220c61-d248-4a24-b441-40ce5ec37b0f -->

**Level:** Intermediate. **Covers:** vectors with any number of parts; why the cross product doesn't carry over; the angle defined by the dot product; projection as a vector and the split into parallel and perpendicular parts; the Cauchy–Schwarz inequality and its proof; the triangle inequality; cosine similarity; Gram–Schmidt in the lab.

Part 4 of 4 on vectors, from the SS3 and Year 1 vector algebra in the [[mathematics/uni-math-course-outline|university track]]. Rewritten in plain language on 2026-12-01, when parts 1–3 moved here from computer graphics; the lab and its output are unchanged from the earlier version, which was run.
