---
id: c07e7746-cf39-4f4a-9006-f4b15e76e0f0
---

# Functions of Random Variables

**A function of a random variable, such as $X^2$ or $\sqrt{X^2 + Y^2}$, is itself random, and its distribution can be found from the original one by the cdf method or the change-of-variable formula.**

## Before you start
<!-- bite: 5522e9a0-53bc-4413-a894-a6eaa1c9c7ba -->

You should have worked through [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-covariance-and-correlation|Covariance and Correlation]] (joint pdfs) and know how to differentiate inverse functions.

After this lesson you will be able to:

1. find the pdf of $Y = g(X)$ by the cdf method;
2. use $f_Y(y) = f_X(x)\,|dx/dy|$ for a one-to-one $g$, and add the branches when $g$ is not one-to-one;
3. find the pdf of a product $Z = XY$;
4. transform a joint pdf with a Jacobian, including to polar coordinates and for linear maps.

## What the two methods do
<!-- bite: 7e934758-2a46-4aa9-a85c-a10439c9ff35 -->

An engineer rarely needs $X$ itself; they need its square, its tangent, or a radius $\sqrt{X^2 + Y^2}$. Given the distribution of $X$, how do you get the distribution of the new quantity?

**cdf method.** Write $F_Y(y) = P(g(X) \le y)$, turn the event into one about $X$, then differentiate: $f_Y = F_Y'$. It always works and is the safest.

**Change of variable.** If $g$ is one-to-one with inverse $x = h(y)$, then $f_Y(y) = f_X(h(y))\,\big|h'(y)\big|$. The $|h'(y)|$ stretches or squeezes probability as the axis is stretched or squeezed. If several $x$ give the same $y$, add one such term per branch.

## Think of it like this
<!-- bite: 4c25c6ed-77b0-4816-94a2-eef7c34462cc -->

Think of pouring sand through a funnel shaped like the function. The amount of sand never changes, but where the funnel narrows the sand piles higher, and where it widens the sand thins out. The factor $|dx/dy|$ in the change-of-variable formula is that narrowing or widening.

Where it stops matching: if two parts of the funnel pour into the same place, as in a two-to-one map such as $y = x^2$, you must add the sand from both, which a single funnel never does.

## Worked example 1: from uniform to exponential
<!-- bite: 2023ba19-8e6f-4f2b-bbd4-4c6d6f6d0068 -->

**Formula.** $F_Y(y) = P(g(X) \le y)$, then $f_Y = F_Y'$.

**What we know:** $U$ is uniform on $(0, 1)$ and $Y = -2\ln U$. **What we want:** the pdf of $Y$ and $P(Y \le 2)$.

**Put in the values.**

- $F_Y(y) = P(-2\ln U \le y) = P(U \ge e^{-y/2}) = 1 - e^{-y/2}$ for $y > 0$.
- $f_Y(y) = \tfrac12e^{-y/2}$: **exponential with mean 2** (also $\chi^2_2$). This is how computers turn uniform random numbers into exponential ones.
- $P(Y \le 2) = 1 - e^{-1} = \mathbf{0.632}$.

## Worked example 2: the tangent of a uniform angle
<!-- bite: 570f891f-e386-4561-9f69-6f6172f865b3 -->

**Formula.** $f_Y(y) = f_X(h(y))\,|h'(y)|$.

**What we know:** $X$ is uniform on $(-\pi/2, \pi/2)$, so $f_X = 1/\pi$, and $Y = \tan X$. **What we want:** the pdf of $Y$.

**Put in the values:** $\tan$ is one-to-one there, with $h(y) = \tan^{-1}y$ and $h'(y) = \dfrac{1}{1 + y^2}$. So $f_Y(y) = \mathbf{\dfrac{1}{\pi(1 + y^2)}}$ for all $y$: the **Cauchy** distribution. $P(|Y| \le 1) = \tfrac12$, the same as $P(|X| \le \pi/4)$.

## Seeing worked examples 1 and 2
<!-- bite: a505903d-e5de-45fd-8d08-9ea49700ac10 -->

![Left, the exponential pdf ½e^(−y/2) obtained from −2 ln U, with the area up to 2 shaded (0.632). Right, the Cauchy pdf 1/(π(1 + y²)) against the standard normal: lower in the middle, with much heavier tails.](../../images/geg413-trans-exp-cauchy.svg)

## Worked example 3: a two-to-one map
<!-- bite: f70c4210-b3e0-44c6-92ec-1ac9b72857f3 -->

**Formula.** Add one term per branch: $f_Y(y) = \sum f_X(x_i)\,|dx_i/dy|$.

**What we know:** $Z$ is standard normal and $Y = Z^2$. **What we want:** the pdf of $Y$.

**Put in the values:** both $z = \sqrt y$ and $z = -\sqrt y$ give $y$, each with $|dz/dy| = \dfrac{1}{2\sqrt y}$. So $f_Y(y) = 2 \cdot \dfrac{1}{\sqrt{2\pi}}e^{-y/2} \cdot \dfrac{1}{2\sqrt y} = \mathbf{\dfrac{e^{-y/2}}{\sqrt{2\pi y}}}$ for $y > 0$: chi-square with 1 degree of freedom. Check: $P(Y \le 1) = P(|Z| \le 1) = 0.6827$.

## Products of two variables
<!-- bite: 1849eac1-db88-4f0d-98a0-a39240305909 -->

For $Z = XY$ with joint pdf $f(x, y)$: fix $x$, then $y = z/x$ and $|dy/dz| = 1/|x|$, so

$f_Z(z) = \int_{-\infty}^{\infty} f\!\big(x, \tfrac{z}{x}\big)\,\dfrac{1}{|x|}\,dx$.

The limits come from where $f(x, z/x) > 0$.

## Worked example 4: product of two uniforms
<!-- bite: 7e5498b8-0d8a-4259-b8da-c6c3e4903096 -->

**Formula.** $f_Z(z) = \int f(x, z/x)\,\dfrac{dx}{|x|}$.

**What we know:** $X$ and $Y$ are independent and uniform on $(0, 1)$; $Z = XY$. **What we want:** $f_Z$ and $P(Z \le 0.5)$.

**Put in the values.**

- $f(x, z/x) = 1$ needs $0 < x < 1$ and $0 < z/x < 1$, that is $z < x < 1$.
- $f_Z(z) = \int_z^1 \dfrac{dx}{x} = \mathbf{-\ln z}$ for $0 < z < 1$.
- $P(Z \le 0.5) = \int_0^{0.5}(-\ln z)\,dz = \big[z - z\ln z\big]_0^{0.5} = 0.5 + 0.3466 = \mathbf{0.8466}$.

## Seeing worked examples 3 and 4
<!-- bite: bc37ff28-0fb7-4a59-84b6-72d1a4ac02b6 -->

![Left, the chi-square pdf with 1 degree of freedom, infinite at 0, with the area up to 1 shaded (0.6827). Right, the pdf −ln z of a product of two uniforms, also infinite at 0, with the area up to 0.5 shaded (0.8466).](../../images/geg413-trans-square-product.svg)

## Two variables: the Jacobian
<!-- bite: 347fe5a5-1c01-4fed-94e6-d4a3564a894b -->

If $(U, V) = g(X, Y)$ is one-to-one, then $f_{UV}(u, v) = f_{XY}(x, y)\,|J|$, where $J = \dfrac{\partial(x, y)}{\partial(u, v)}$ is the determinant of partial derivatives of the **old** variables with respect to the **new** ones.

- **Polar.** $x = r\cos\theta$, $y = r\sin\theta$ gives $J = r$, so $f_{R\Theta}(r, \theta) = r\,f_{XY}(r\cos\theta, r\sin\theta)$.
- **Linear.** For $\mathbf Y = A\mathbf X$ with $A$ invertible, $f_{\mathbf Y}(\mathbf y) = \dfrac{f_{\mathbf X}(A^{-1}\mathbf y)}{|\det A|}$.

## Worked example 5: polar coordinates of two normals
<!-- bite: 73228fae-a66a-4f3c-b4e6-abbbc0bda51c -->

**Formula.** $f_{R\Theta}(r, \theta) = r\,f_{XY}(r\cos\theta, r\sin\theta)$.

**What we know:** $X$ and $Y$ are independent standard normals: $f_{XY} = \dfrac{1}{2\pi}e^{-(x^2 + y^2)/2}$. **What we want:** the joint pdf of $R = \sqrt{X^2 + Y^2}$ and $\Theta = \tan^{-1}(Y/X)$.

**Put in the values.**

- $f_{R\Theta} = \dfrac{1}{2\pi}\cdot re^{-r^2/2}$ for $r > 0$, $0 \le \theta < 2\pi$.
- It factorises: $\Theta$ is **uniform** on $(0, 2\pi)$ and $R$ has the **Rayleigh** pdf $re^{-r^2/2}$, independently.
- $P(R \le 1) = 1 - e^{-1/2} = \mathbf{0.3935}$; $E(R) = \sqrt{\pi/2} = 1.253$.

## Seeing worked example 5
<!-- bite: c71e9400-9317-4d9a-bca0-4621453ad78b -->

![Left, the Rayleigh pdf r e^(−r²/2) peaking at r = 1, with mean 1.253 and the area up to 1 shaded (0.3935). Right, the uniform pdf of the angle, 1/(2π) on 0 to 2π.](../../images/geg413-trans-polar.svg)

## Worked example 6: a linear map of three normals
<!-- bite: 9c0f6d07-cc07-4289-8d6a-e4673b2feb9f -->

**Formula.** $f_{\mathbf Y}(\mathbf y) = f_{\mathbf X}(A^{-1}\mathbf y)/|\det A|$, and $\mathbf x^{\mathsf T}\mathbf x = \mathbf y^{\mathsf T}(AA^{\mathsf T})^{-1}\mathbf y$.

**What we know:** $X_1, X_2, X_3$ are independent standard normals, and $Y_1 = X_1 + X_2 + X_3$, $Y_2 = X_1 - X_2$, $Y_3 = X_2 - X_3$. **What we want:** the joint pdf of $Y_1, Y_2, Y_3$.

**Put in the values.**

- $A = \begin{pmatrix} 1 & 1 & 1 \\ 1 & -1 & 0 \\ 0 & 1 & -1 \end{pmatrix}$, $\det A = 1(1) - 1(-1) + 1(1) = \mathbf 3$.
- $AA^{\mathsf T} = \begin{pmatrix} 3 & 0 & 0 \\ 0 & 2 & -1 \\ 0 & -1 & 2 \end{pmatrix}$, whose inverse is $\tfrac13\begin{pmatrix} 1 & 0 & 0 \\ 0 & 2 & 1 \\ 0 & 1 & 2 \end{pmatrix}$.
- So $f(\mathbf y) = \dfrac{1}{3(2\pi)^{3/2}}\exp\!\Big[-\dfrac{1}{6}\big(y_1^2 + 2y_2^2 + 2y_2y_3 + 2y_3^2\big)\Big]$.
- The $y_1$ term stands alone: the total $Y_1$ is **independent** of the differences $(Y_2, Y_3)$.

## Your turn: a linear change
<!-- bite: 50297e05-f92e-4873-ac5a-120e1195f8ad -->

$X$ is exponential with mean 1. Find the pdf of $Y = 3X + 1$ and $P(Y > 4)$.

<details><summary>Check</summary>

$x = (y - 1)/3$, $|dx/dy| = 1/3$: $f_Y(y) = \tfrac13e^{-(y - 1)/3}$ for $y > 1$. $P(Y > 4) = P(X > 1) = e^{-1} = 0.3679$.

</details>

## Common pitfalls
<!-- bite: a9d899b4-b4f4-4180-9db3-3d4d60d6ca10 -->

1. **Forgetting $|dx/dy|$**, which leaves a "pdf" that does not integrate to 1.
2. **Missing a branch** when $g$ is not one-to-one, as with $Y = X^2$.
3. **Inverting the Jacobian.** Use $\partial(\text{old})/\partial(\text{new})$, or divide by $\partial(\text{new})/\partial(\text{old})$.
4. **Not stating the new range** ($y > 0$, $0 < z < 1$, …).

## Check your understanding
<!-- bite: 92cd5ccd-f68e-4803-b7a6-a32f02dbf444 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1ccf89ee-9aab-4180-acb8-c6ef9f7df5fe" -->
   $X$ is uniform on $(-\pi/2, \pi/2)$. What is the distribution of $\tan X$?

   - [ ] uniform
   - [ ] normal
   - [x] Cauchy
   - [ ] exponential

   <details><summary>Answer</summary>

   $f_Y = \frac1\pi \cdot \frac{1}{1 + y^2}$.

   </details>

2. <!-- q: exact id="fa87a76d-aca1-4d50-bb21-a0a765cb23c9" answer="0.8466" sigfigs="4" -->
   For the product of two independent uniforms on $(0, 1)$, what is $P(Z \le 0.5)$?

   <details><summary>Answer</summary>

   $0.5 - 0.5\ln 0.5 = 0.8466$.

   </details>

3. <!-- q: exact id="4e16c3b3-aa51-49b4-bd37-dc4daaaa0a6a" answer="5" sigfigs="1" -->
   $\mathbf{Y} = A\mathbf{X}$, where $A$ has rows $(2, 1, 0)$, $(0, 1, 3)$ and $(1, 0, 1)$. What is $|\det A|$, the factor in the Jacobian?

   <details><summary>Answer</summary>

   Expanding along the first row: $2(1 \cdot 1 - 3 \cdot 0) - 1(0 \cdot 1 - 3 \cdot 1) + 0 = 2 + 3 = 5$.

   </details>

4. <!-- q: mcq id="2554ce3b-b415-435c-a518-8479647f1860" -->
   In polar coordinates, $f_{R\Theta}(r, \theta)$ equals:

   - [ ] $f_{XY}(r\cos\theta, r\sin\theta)$
   - [x] $r\,f_{XY}(r\cos\theta, r\sin\theta)$
   - [ ] $f_{XY}(r\cos\theta, r\sin\theta)/r$
   - [ ] $r^2 f_{XY}(r\cos\theta, r\sin\theta)$

   <details><summary>Answer</summary>

   The Jacobian of $(r, \theta) \mapsto (x, y)$ is $r$.

   </details>

5. <!-- q: open id="c564772f-ff23-49d1-809d-860d24f2d8ea" -->
   Why does $Y = Z^2$ get a factor 2 in its pdf?

   <details><summary>Answer</summary>

   Two values, $\pm\sqrt y$, map to each $y$, and by symmetry both contribute the same amount.

   </details>

## Before moving on
<!-- bite: 348ab390-327e-4f1c-9b49-b196c079e5c3 -->

You can find the distribution of a function of one or several random variables. **Next:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/05-the-theory-of-errors|The Theory of Errors]].

## Related
<!-- bite: b8c33af0-c594-4659-ad27-99499c66a333 -->

- [[mathematics/05-probability-statistics/04-random-variables-and-distributions/03-the-gamma-distribution|The Gamma Distribution]]: chi-square as a gamma
- [[mathematics/05-probability-statistics/geg-413-question-bank|GEG 413 question bank]]: the transformation questions from the past papers
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]

## About this lesson
<!-- bite: 7c94245a-e59d-4e81-a696-57e79b639d1d -->

**Level:** Advanced. **Covers:** the cdf method, the change-of-variable formula with branches, products of random variables, Jacobians, polar coordinates and linear maps of normals. **Sources:** the GEG 413 lecture notes on functions of random variables and the course's past papers.
