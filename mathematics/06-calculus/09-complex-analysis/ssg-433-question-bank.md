---
id: 24fee04b-a557-4780-9156-0e95db81866a
kind: reference
---

# SSG 433 Question Bank

Past questions for SSG 433 Operational Methods II (old UNILAG curriculum), with model answers. Each question points to the lesson that teaches it. Answers sit in a hidden "Check" block.

**How to use this:** answer each question on paper first, then open the Check block. If you are off, go to the linked lesson.

**Paper format:** 2025/26 exam: answer any four of five questions.

**What comes up:** complex analysis only, although the outline also lists integral transforms: complex numbers and De Moivre's theorem; regions; contour integrals along segments and round contours; Cauchy–Goursat and Cauchy's integral formula; residues and real trigonometric integrals; Taylor and Maclaurin series and convergence tests; the Joukowski map.

**About the wording:** no scan of this paper was available when this bank was written. The questions below are taken from a student's typed summary of the paper, so the wording is close but not exact, and marks are not shown. The figure for question 2c is not reproduced; the answer assumes contour $A$ runs anticlockwise round 1, $B$ clockwise round $-1$ and $C$ anticlockwise round $-2$.

---

## 2025/26 exam

SSG 433, first semester 2025/26 (answer any four).

### Question 1: complex numbers

- **(a)** Explain the complex plane, and the Cartesian and polar forms of a complex number. → [[mathematics/01-core/01-numbers/06-complex-numbers/01-complex-numbers|Complex Numbers]]

  <details><summary>Check</summary>

  $z = x + iy$ is plotted as the point $(x, y)$: real part on the horizontal (real) axis, imaginary part on the vertical (imaginary) axis. Cartesian form $x + iy$; polar form $r(\cos\theta + i\sin\theta) = re^{i\theta}$, with $r = |z|$, $x = r\cos\theta$, $y = r\sin\theta$. A sketch of the Argand diagram earns marks.

  </details>

- **(b)** Define the modulus, the argument and the principal value of the argument. → [[mathematics/01-core/01-numbers/06-complex-numbers/01-complex-numbers|Complex Numbers]]

  <details><summary>Check</summary>

  $|z| = \sqrt{x^2 + y^2}$, the distance from 0. $\arg z$ is any angle $\theta$ from the positive real axis to $z$, so it is many-valued: $\arg z = \operatorname{Arg} z + 2n\pi$. The principal value $\operatorname{Arg} z$ is the one in $-\pi < \operatorname{Arg} z \le \pi$. Example: $z = -1 + i\sqrt3$ has $|z| = 2$, $\operatorname{Arg} z = 2\pi/3$.

  </details>

- **(c)** Prove De Moivre's theorem using the binomial expansion of $(\cos\theta + i\sin\theta)^n$. → [[mathematics/01-core/01-numbers/06-complex-numbers/02-de-moivres-theorem-and-roots-of-unity|De Moivre's Theorem and Roots of Unity]]

  <details><summary>Check</summary>

  Write $c = \cos\theta$, $s = \sin\theta$ and expand $(c + is)^n = \sum\binom nk c^{n-k}i^ks^k$. Even $k$ give the real part, odd $k$ the imaginary part. For $n = 3$: real part $c^3 - 3cs^2 = 4c^3 - 3c = \cos3\theta$, imaginary part $3c^2s - s^3 = 3s - 4s^3 = \sin3\theta$. In general complete it by induction: if true for $k$, $(c + is)^{k+1} = (\cos k\theta + i\sin k\theta)(c + is) = \cos(k + 1)\theta + i\sin(k + 1)\theta$ by the addition formulas.

  </details>

### Question 2: contour integrals

- **(a)** Explain the difference between a path integral and a contour integral. → [[mathematics/06-calculus/09-complex-analysis/06-complex-integration|Complex Integration]]

  <details><summary>Check</summary>

  A path integral is taken along any arc $z(t)$, $a \le t \le b$, between two points. A contour integral is taken along a contour, a piecewise-smooth curve, usually closed ($\oint$) and traversed anticlockwise. Both are computed as $\int f(z(t))z'(t)\,dt$.

  </details>

- **(b)** Evaluate $\int z\,dz$ along the sides of the triangle $A(2, 2)$, $B(6, 2)$, $C(6, 3)$, by $A \to B \to C$ and by $A \to C$, and comment. → [[mathematics/06-calculus/09-complex-analysis/06-complex-integration|Complex Integration]]

  <details><summary>Check</summary>

  $AB$ ($z = x + 2i$): $16 + 8i$. $BC$ ($z = 6 + iy$, $dz = i\,dy$): $-\frac52 + 6i$. Sum: $\frac{27}2 + 14i$. $AC$ ($z = 2 + 2i + t(4 + i)$): $(2 + 2i)(4 + i) + \frac{(4 + i)^2}2 = \frac{27}2 + 14i$. They agree because $z$ is analytic, so the integral depends only on the endpoints: $\left[\frac{z^2}2\right]_{2+2i}^{6+3i} = \frac{27}2 + 14i$.

  </details>

- **(c)** Evaluate $\oint\dfrac{4z^2 + 11z - 3}{z^3 + 2z^2 - z - 2}\,dz$ round the connected contours $A$, $B$, $C$ of the figure. → [[mathematics/06-calculus/09-complex-analysis/07-cauchys-theorem-and-integral-formula|Cauchy's Theorem]]

  <details><summary>Check</summary>

  The bottom factorises as $(z - 1)(z + 1)(z + 2)$, and $f = \frac{2}{z - 1} + \frac{5}{z + 1} - \frac{3}{z + 2}$. Each enclosed pole gives $2\pi i$ times its coefficient, negated for a clockwise contour. With $A$ anticlockwise round 1, $B$ clockwise round $-1$ and $C$ anticlockwise round $-2$: $4\pi i - 10\pi i - 6\pi i = -12\pi i$. Apply the same rule to the poles your figure's contours actually enclose.

  </details>

### Question 3: regions and closed integrals

- **(a)** Sketch $|z| = 2$, $|z - 3| = 5$ and $3 \le |z - 1| \le 5$. → [[mathematics/06-calculus/09-complex-analysis/01-complex-functions|Complex Functions]]

  <details><summary>Check</summary>

  A circle of centre 0 and radius 2; a circle of centre 3 and radius 5; and the closed annulus about 1 between radii 3 and 5, both edges included.

  </details>

- **(b)** Evaluate $\oint_{|z| = 2}\left[\dfrac{4}{z - 1} - \dfrac{5}{z + 4}\right]dz$. → [[mathematics/06-calculus/09-complex-analysis/07-cauchys-theorem-and-integral-formula|Cauchy's Theorem]]

  <details><summary>Check</summary>

  1 is inside, $-4$ outside: $4 \cdot 2\pi i = 8\pi i$.

  </details>

- **(c)** Evaluate $\oint_{|z| = 5}\dfrac{\sin z}{z^2 - 4}\,dz$. → [[mathematics/06-calculus/09-complex-analysis/07a-cauchys-integral-formula|Cauchy's Integral Formula]]

  <details><summary>Check</summary>

  Poles $\pm2$, both inside. Partial fractions: $\frac{1}{z^2 - 4} = \frac14\left(\frac{1}{z - 2} - \frac{1}{z + 2}\right)$. Cauchy's formula on each piece with $f = \sin z$: $\frac14\left[2\pi i\sin 2 - 2\pi i\sin(-2)\right] = \pi i\sin 2 \approx 2.857i$. (Residues give the same: $\frac{\sin 2}{4}$ at each pole.)

  </details>

- **(d)** Evaluate $\oint_{|z| = 1}\dfrac{dz}{z^2\sin z}$. → [[mathematics/06-calculus/09-complex-analysis/09-residue-calculus|Residue Calculus]]

  <details><summary>Check</summary>

  Only $z = 0$ is inside (the other zeros of $\sin z$ are at $\pm\pi, \dots$). It is a pole of order 3: $\frac{1}{z^2\sin z} = z^{-3}(1 - \frac{z^2}6 + \dots)^{-1} = z^{-3} + \frac16z^{-1} + \dots$ Residue $\frac16$; integral $\frac{\pi i}3$.

  </details>

### Question 4: Cauchy's theorems

- **(a)** State the Cauchy–Goursat theorem and Cauchy's integral formula. → [[mathematics/06-calculus/09-complex-analysis/07-cauchys-theorem-and-integral-formula|Cauchy's Theorem]] and [[mathematics/06-calculus/09-complex-analysis/07a-cauchys-integral-formula|Cauchy's Integral Formula]]

  <details><summary>Check</summary>

  Cauchy–Goursat: if $f$ is analytic on and inside a simple closed contour $C$, then $\oint_C f\,dz = 0$ (extended form: for a region with holes, the outer integral equals the sum over the inner contours). Integral formula: with $z_0$ inside $C$, $f(z_0) = \frac{1}{2\pi i}\oint_C\frac{f(z)}{z - z_0}\,dz$ and $f^{(n)}(z_0) = \frac{n!}{2\pi i}\oint_C\frac{f(z)}{(z - z_0)^{n+1}}\,dz$.

  </details>

- **(b)** Evaluate $\oint_{|z - \pi/2| = 1}\dfrac{\cos z}{(z - \pi/4)^3}\,dz$. → [[mathematics/06-calculus/09-complex-analysis/07a-cauchys-integral-formula|Cauchy's Integral Formula]]

  <details><summary>Check</summary>

  $|\pi/4 - \pi/2| \approx 0.785 < 1$, so the pole is inside. With $n = 2$ and $f = \cos z$, $f'' = -\cos z$: $\frac{2\pi i}{2!}\left(-\cos\frac\pi4\right) = -\frac{\pi i}{\sqrt2} \approx -2.221i$.

  </details>

- **(c)** Evaluate $\int(4z^2 - 3iz)\,dz$ from $3 + 4i$ to $4 - 3i$ along $|z| = 5$. → [[mathematics/06-calculus/09-complex-analysis/07-cauchys-theorem-and-integral-formula|Cauchy's Theorem]]

  <details><summary>Check</summary>

  The integrand is entire, so use $F = \frac43z^3 - \frac32iz^2$: $F(4 - 3i) - F(3 + 4i) = \frac{76}3 - \frac{707}3i \approx 25.33 - 235.67i$.

  </details>

- **(d)** Show that $\int_0^{2\pi}\dfrac{d\theta}{2 + \sin\theta} = \dfrac{2\pi}{\sqrt3}$. → [[mathematics/06-calculus/09-complex-analysis/09-residue-calculus|Residue Calculus]]

  <details><summary>Check</summary>

  With $z = e^{i\theta}$: $\oint_{|z|=1}\frac{2\,dz}{z^2 + 4iz - 1}$. Poles $i(-2 \pm \sqrt3)$; only $z_1 = i(\sqrt3 - 2)$ is inside. Residue $\frac{2}{z_1 - z_2} = \frac{1}{\sqrt3\,i}$. Integral $2\pi i \cdot \frac{1}{\sqrt3\,i} = \frac{2\pi}{\sqrt3}$.

  </details>

### Question 5: mapping and series

- **(a)** Find the image of $|z| = 1$ under $w = z + 4/z$. → [[mathematics/06-calculus/09-complex-analysis/05-conformal-mapping|Conformal Mapping]]

  <details><summary>Check</summary>

  $z = e^{i\theta}$ gives $w = 5\cos\theta - 3i\sin\theta$, so $u = 5\cos\theta$, $v = -3\sin\theta$: the ellipse $\frac{u^2}{25} + \frac{v^2}{9} = 1$, traced clockwise.

  </details>

- **(b)** Find the Maclaurin series of $\dfrac{z}{(1 - 3z)^2}$ and its radius of convergence. → [[mathematics/06-calculus/09-complex-analysis/08-taylor-and-laurent-series|Taylor and Laurent Series]]

  <details><summary>Check</summary>

  $\sum_{n\ge1}n\,3^{n-1}z^n = z + 6z^2 + 27z^3 + 108z^4 + \dots$, with $R = \frac13$ (the singular point $\frac13$).

  </details>

- **(c)** Find the Taylor series of $\dfrac{z^2 + z}{(1 - z)^2}$ about $z = -1$ and its radius of convergence. → [[mathematics/06-calculus/09-complex-analysis/08-taylor-and-laurent-series|Taylor and Laurent Series]]

  <details><summary>Check</summary>

  With $w = z + 1$, $f = \frac{w(w - 1)}{(2 - w)^2}$, and the coefficient of $w^k$ is $\frac{k - 2}{2^{k+1}}$: $-\frac14(z + 1) + \frac1{16}(z + 1)^3 + \frac1{16}(z + 1)^4 + \frac3{64}(z + 1)^5 + \dots$ The singular point 1 is 2 away, so $R = 2$.

  </details>

- **(d)** Test $\sum\left(\dfrac{\alpha n}{\alpha n + 1}\right)^{n^2}i^n$ for absolute convergence. → [[mathematics/06-calculus/09-complex-analysis/08-taylor-and-laurent-series|Taylor and Laurent Series]]

  <details><summary>Check</summary>

  Root test: $|a_n|^{1/n} = \left(1 + \frac{1}{\alpha n}\right)^{-n} \to e^{-1/\alpha}$. For $\alpha > 0$ this is less than 1: absolutely convergent. For $\alpha < 0$ it is greater than 1: divergent.

  </details>

---

## Related

- [[mathematics/06-calculus/09-complex-analysis/01-complex-functions|Complex Functions]]: the first complex-analysis lesson
- [[old-unilag-systems-engineering/400l/ssg-433-operational-methods-ii|SSG 433 course page]]: the course outline and topics
