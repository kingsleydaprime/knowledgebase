---
id: 09b2ec3b-7879-4e78-9dd4-41978a05b13b
---


# Interpolation and Approximation 2: Splines, Least Squares and Choosing a Fit

**A spline is a curve made of low-degree polynomial pieces joined smoothly at the data points; least squares is the fit that makes the sum of the squared misses between a curve and noisy data as small as possible.**

## Before you start
<!-- bite: 0116985f-809a-4a7c-b23a-07a7c809a06e -->

[[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-1|Interpolation and Approximation 1]] showed why one high-degree polynomial through many points can swing wildly; this part is the answer for when you cannot choose the points. [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2|Linear Systems 2]] showed why least squares is solved with QR and never with the normal equations; here you do small fits by hand, where the formulas are safe.

After this part you will be able to:

1. say what a cubic spline is and why cubic is the usual choice;
2. build a natural cubic spline through three points and evaluate it;
3. fit a straight line to data by least squares, by hand;
4. show how one bad reading drags a least-squares line, and what ridge regression does;
5. choose a model, and explain why extrapolation is risky.

## What splines and least squares are
<!-- bite: fc4a0fea-adb2-4b37-911b-d8e2cabe361d -->

How does a font draw the smooth curve of a letter "S", and how does a lab turn wobbly readings into one clean line?

The font joins short cubic pieces, a spline, so the curve passes through its control points without any piece having to bend far. The lab fits a line that passes close to every reading without trusting any one of them. Both avoid what went wrong in part 1, a single high-degree polynomial forced through everything.

| Where | Tool |
|---|---|
| Fonts, CAD, car body design | splines (Bézier curves, B-splines, NURBS) |
| Calibrating a sensor | a least-squares line |
| [[machine-learning/06-classical-ml/index\|Linear regression]] | least squares with many inputs |
| [[robotics/07-jacobians-and-singularities\|Robot arms near a singularity]] | damped least squares, the same as ridge regression |

## Think of it like this
<!-- bite: f2fbc78f-3532-4df8-8a5a-65cec884c5ca -->

A boat builder bends a long thin strip of wood, held at a few points by heavy weights called ducks, to draw the curve of a hull. The strip settles into the shape that bends least overall. Old draughtsmen called that strip a spline, and the cubic spline is its mathematical copy.

Least squares is like hanging a rigid rod from springs, one spring to each reading. Each spring pulls with a force that grows with its stretch, and the rod settles where the total stored energy, the sum of the squared stretches, is smallest.

Where the picture stops working: real springs are all the same, but one reading far from the rest stretches its spring a lot, and squared stretch grows fast, so that one spring can drag the whole rod (worked example 3).

## Terms used in this part
<!-- bite: eca72ee9-759b-4e02-a1f5-186e6860a854 -->

1. **Knot**: A knot is a point where two spline pieces join; for an interpolating spline the knots are the data points.
2. **Cubic spline**: A cubic spline is a curve that is a cubic on each interval between knots, with the value, slope and curvature all matching where the pieces join.
3. **Natural spline**: A natural spline is a cubic spline whose second derivative is $0$ at both ends.
4. **Residual**: A residual is a reading minus the curve's value at the same $x$, $r_i = y_i - f(x_i)$.
5. **Least squares**: Least squares is choosing the curve's parameters so that the sum of squared residuals $\sum r_i^2$ is as small as possible.
6. **Outlier**: An outlier is a reading far from the pattern of the others, often a mistake.
7. **Ridge regression**: Ridge regression is least squares with an extra penalty $\lambda\|\beta\|^2$ that keeps the parameters small.
8. **Extrapolation**: Extrapolation is using a curve outside the range of the data it was built from.

## Splines
<!-- bite: 0b8e7792-3744-4067-b119-f9d16830d15b -->

A spline joins low-degree polynomial pieces smoothly, so no piece has to swing.

**Cubic splines** are the standard: a cubic on each interval, with the value, the first derivative and the second derivative all continuous at every knot.

With $n$ intervals there are $4n$ unknowns (four per cubic) and $4n - 2$ conditions, so two more are needed, one at each end:

1. **Natural**: the second derivative is $0$ at both ends.
2. **Clamped**: the first derivative is given at both ends.
3. **Not-a-knot**: the third derivative is also continuous at the second and second-to-last knots. This is the usual default in SciPy and MATLAB.

**Why cubic:** it is the lowest degree whose curvature is continuous, and the eye sees a jump in curvature as a kink. It is also the interpolant that bends least overall, like the strip of wood.

**Finding a cubic spline is a tridiagonal system**, one equation per inner knot, so it costs only $O(n)$ ([[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-1|Linear Systems 1]]). For equal spacing $h$, with $M_i$ the second derivative at knot $i$:

$$M_{i-1} + 4M_i + M_{i+1} = \frac{6}{h^2}\left(y_{i-1} - 2y_i + y_{i+1}\right).$$

## Spline variants worth knowing
<!-- bite: 425f0e62-550a-40b0-9907-87cd99c8e33b -->

Ordinary cubic splines are not the only kind. Four others turn up often:

1. **Monotone splines (PCHIP)** keep rising data rising. Cubic splines can overshoot; if the quantity must stay monotone, such as a concentration or a probability, use PCHIP.
2. **B-splines** use basis pieces that are nonzero only over a few knots, so moving one control point changes only the curve nearby. They are the foundation of CAD and of font outlines.
3. **NURBS** (non-uniform rational B-splines) can draw circles and other conic sections exactly. They are the standard in CAD and 3D modelling ([[computer-graphics/index|Computer Graphics]]).
4. **Bézier curves** are defined by control points the curve usually does not pass through. Every vector drawing tool and font format uses them.

## Worked example 1: a natural spline through three points
<!-- bite: f5d5df84-acf0-45c4-af85-c11dce6bd218 -->

Build the natural cubic spline through $(0, 0)$, $(1, 1)$, $(2, 0)$ and find $S(0.5)$.

What we know: $h = 1$; $y_0, y_1, y_2 = 0, 1, 0$; natural ends, $M_0 = M_2 = 0$. What we want: $M_1 = ?$ and $S(0.5) = ?$

$$\begin{aligned}
M_0 + 4M_1 + M_2 &= \frac{6}{h^2}(y_0 - 2y_1 + y_2) &&\text{the one inner knot} \\
0 + 4M_1 + 0 &= \frac{6}{1}(0 - 2 + 0) \\
4M_1 &= -12 \\
M_1 &= -3
\end{aligned}$$

On the first interval, $0 \le x \le 1$, the spline is

$$S(x) = M_0\frac{(x_1 - x)^3}{6h} + M_1\frac{(x - x_0)^3}{6h} + \left(y_0 - \frac{M_0h^2}{6}\right)\frac{x_1 - x}{h} + \left(y_1 - \frac{M_1h^2}{6}\right)\frac{x - x_0}{h}.$$

$$\begin{aligned}
S(0.5) &= 0 + (-3)\frac{(0.5)^3}{6} + 0 + \left(1 - \frac{-3}{6}\right)(0.5) \\
&= -3 \times \frac{0.125}{6} + 1.5 \times 0.5 \\
&= -0.0625 + 0.75 \\
&= 0.6875
\end{aligned}$$

The parabola through the same points, $2x - x^2$, gives $0.75$ at $x = 0.5$. The spline is a little flatter there because its ends are straight ($M = 0$), while the parabola curves the same amount everywhere.

![A natural cubic spline and the parabola 2x − x² through (0, 0), (1, 1), (2, 0): the spline's second derivative is −3 at the join and 0 at both ends; at x = 0.5 the spline gives 0.6875 and the parabola 0.75](../../images/sweep-interp-spline.svg)

## Least squares
<!-- bite: b187a475-1699-4b3e-936a-0005b82fc3a4 -->

For noisy data, choose the parameters $\beta$ that make the sum of squared residuals smallest:

$$\min_\beta \|A\beta - y\|^2.$$

For a straight line $y = c + mx$ through $n$ readings, setting the derivatives to zero gives

$$m = \frac{n\sum xy - \sum x \sum y}{n\sum x^2 - \left(\sum x\right)^2}, \qquad c = \frac{\sum y - m\sum x}{n}.$$

These formulas are fine by hand on small data. In a program, solve with QR or SVD, as [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2|Linear Systems 2]] shows.

> **Never form the normal equations $A^TA\beta = A^Ty$ in code.** It squares the condition number and can lose half your digits. The fix is one call, `numpy.linalg.lstsq`, not `inv(A.T @ A) @ A.T @ y`.

**Why squared misses:** the answer has a formula, it is the most likely line when the noise is Gaussian, and it is smooth to minimise. The price is sensitivity to outliers, because a miss twice as big costs four times as much.

## Worked example 2: a least-squares line by hand
<!-- bite: 23baceee-c75b-435f-91b8-32154e3fcbd4 -->

Fit $y = c + mx$ to the readings $(0, 1)$, $(1, 3)$, $(2, 4)$, $(3, 6)$.

What we know: $n = 4$, the four readings. What we want: $m = ?$, $c = ?$ and $\sum r^2 = ?$

$$\begin{aligned}
\sum x &= 0 + 1 + 2 + 3 = 6 \\
\sum y &= 1 + 3 + 4 + 6 = 14 \\
\sum x^2 &= 0 + 1 + 4 + 9 = 14 \\
\sum xy &= 0 + 3 + 8 + 18 = 29 \\
m &= \frac{4 \times 29 - 6 \times 14}{4 \times 14 - 6^2} = \frac{116 - 84}{56 - 36} = \frac{32}{20} = 1.6 \\
c &= \frac{14 - 1.6 \times 6}{4} = \frac{14 - 9.6}{4} = \frac{4.4}{4} = 1.1
\end{aligned}$$

The residuals $y - (1.1 + 1.6x)$:

| $x$ | $y$ | line | residual | squared |
|---|---|---|---|---|
| 0 | 1 | 1.1 | −0.1 | 0.01 |
| 1 | 3 | 2.7 | 0.3 | 0.09 |
| 2 | 4 | 4.3 | −0.3 | 0.09 |
| 3 | 6 | 5.9 | 0.1 | 0.01 |

The line is $y = 1.1 + 1.6x$, and the squares add to $0.2$. The residuals also add to $0$, which a least-squares line with an intercept always does.

## Worked example 3: one bad reading
<!-- bite: f80fed72-9ab0-422c-ab85-7db27771bc20 -->

Someone misreads the last value as $12$ instead of $6$. Fit the line again.

What we know: $(0, 1)$, $(1, 3)$, $(2, 4)$, $(3, 12)$. What we want: $m = ?$, $c = ?$ and $\sum r^2 = ?$

$$\begin{aligned}
\sum x &= 6, \quad \sum x^2 = 14 &&\text{unchanged} \\
\sum y &= 1 + 3 + 4 + 12 = 20 \\
\sum xy &= 0 + 3 + 8 + 36 = 47 \\
m &= \frac{4 \times 47 - 6 \times 20}{56 - 36} = \frac{188 - 120}{20} = \frac{68}{20} = 3.4 \\
c &= \frac{20 - 3.4 \times 6}{4} = \frac{20 - 20.4}{4} = -0.1
\end{aligned}$$

The residuals $y - (-0.1 + 3.4x)$ are $1.1$, $-0.3$, $-2.7$, $1.9$; their squares $1.21 + 0.09 + 7.29 + 3.61 = 12.2$.

One wrong reading more than doubled the slope, from $1.6$ to $3.4$. The line now misses the good reading at $x = 2$ by $2.7$, because it tilted to reduce the bad reading's square.

## Seeing worked examples 2 and 3
<!-- bite: 615768d7-25b9-40c3-b1a6-61715c3259af -->

![Least squares by hand: left, (0, 1), (1, 3), (2, 4), (3, 6) and the line y = 1.1 + 1.6x with short red residuals, squares adding to 0.2; right, the last reading misread as 12 and the line tilted to y = −0.1 + 3.4x, squares adding to 12.2](../../images/sweep-interp-ls-hand.svg)

The red bars are the residuals. On the right, the misread point pulls the line up at that end, which pushes it away from the good points.

## Seeing least squares as squares
<!-- bite: b75915a3-2c82-4b0d-9bef-835c85d5d885 -->

![Left: six readings and the line y = 1.97x + 1.07, whose residual squares total 0.17. Right: the same readings with x = 4 read as 3.0; the line tilts to y = 1.44x + 1.37 and that one square, 17.0, is 70% of the total of 24.2](../../images/sweep-interp-least-squares.svg)

Each orange square's side is a residual; least squares makes the total area smallest. Left: $y = 1.97x + 1.07$, total $0.17$. Right: one reading misread as $3.0$ tilts the line to $y = 1.44x + 1.37$, and its square, $17.0$, is $70\%$ of the $24.2$ total.

## Robust fits and regularisation
<!-- bite: 93c7634d-bec2-430a-ab7c-f15ab5a238f9 -->

Two changes to plain least squares cover most real trouble.

**When outliers are real**, use a fit that grows more slowly for big misses: $L_1$ (least absolute deviations), the Huber loss (squared near zero, straight in the tails), or RANSAC, which fits to random small groups and keeps the one most points agree with ([[machine-learning/06-classical-ml/index|Classical ML]]).

**When the fit is badly conditioned or overfits**, add a penalty on the size of the parameters:

$$\min_\beta \|A\beta - y\|^2 + \lambda\|\beta\|^2 \qquad\text{(ridge, or Tikhonov)}.$$

For a line through the origin, $y = \beta x$, this has the answer

$$\beta = \frac{\sum xy}{\sum x^2 + \lambda}.$$

In words: $\lambda$ is added to the bottom, so the bigger it is, the smaller the slope. This is exactly the damping in [[robotics/07-jacobians-and-singularities|damped least squares]] for robot arms: adding $\lambda I$ keeps the answer bounded near a singularity.

## Worked example 4: ridge by hand
<!-- bite: 6e065757-f6a3-488a-9e1a-15ea9cf0cf81 -->

Fit $y = \beta x$ to $(1, 2)$, $(2, 4)$, $(3, 7)$ with $\lambda = 0$, $1$ and $10$.

What we know: the readings, three values of $\lambda$. What we want: $\beta = ?$ for each.

$$\begin{aligned}
\sum xy &= 1 \times 2 + 2 \times 4 + 3 \times 7 = 2 + 8 + 21 = 31 \\
\sum x^2 &= 1 + 4 + 9 = 14 \\
\lambda = 0:\quad \beta &= \frac{31}{14 + 0} = 2.214 \\
\lambda = 1:\quad \beta &= \frac{31}{14 + 1} = 2.067 \\
\lambda = 10:\quad \beta &= \frac{31}{14 + 10} = 1.292
\end{aligned}$$

A small $\lambda$ barely changes the fit; a large one pulls the slope well below the data. In practice $\lambda$ is chosen by checking the fit on data it was not trained on.

![Ridge regression on y = βx through (1, 2), (2, 4), (3, 7): with λ = 0 the slope is 2.214, with λ = 1 it is 2.067, with λ = 10 it is 1.292, each line lower than the last](../../images/sweep-interp-ridge.svg)

## Choosing a fit
<!-- bite: 910ad96f-c1d2-4171-8bac-fa208d75b933 -->

The question people skip is what shape the model should be.

1. **Polynomials** are fine for low degree over a small range, and terrible outside it: they head off to $\pm\infty$.
2. **Splines** interpolate and smooth very well, and say nothing useful outside the data.
3. **Forms from the physics**, such as exponential decay, a power law or a logistic curve: fit these when you know the mechanism, because the parameters mean something and extrapolation can be defended.
4. **Fourier (sine and cosine) series** suit periodic data, and are extremely accurate for smooth periodic functions.
5. **Radial basis functions** suit scattered data in several dimensions, where splines get awkward.

> **Extrapolation is a different job from interpolation, and far more dangerous.** Interpolation stays inside your data; extrapolation is a claim about the world. A model that fits perfectly inside the data range says nothing about outside it, the same point [[research/09-analyzing-and-interpreting-results-2|Analysing Results]] makes about experiments.

## Worked example 5: two models, one data set
<!-- bite: e1a69f65-f9f3-4f52-86c2-9a38f9c45df3 -->

Fit a parabola through $(0, 1)$, $(1, 3)$, $(2, 4)$, and a least-squares line to the same points. Compare them at $x = 5$.

What we know: the three points. What we want: parabola$(5) = ?$ and line$(5) = ?$

Parabola $q(x) = a + bx + cx^2$:

$$\begin{aligned}
q(0) &= a = 1 \\
q(1) &= 1 + b + c = 3 &&\Rightarrow b + c = 2 \\
q(2) &= 1 + 2b + 4c = 4 &&\Rightarrow 2b + 4c = 3 \\
2b + 4c - 2(b + c) &= 3 - 4 &&\text{take twice the first away} \\
2c &= -1 \Rightarrow c = -0.5, \quad b = 2.5 \\
q(5) &= 1 + 2.5 \times 5 - 0.5 \times 25 = 1 + 12.5 - 12.5 = 1
\end{aligned}$$

Line, with $n = 3$, $\sum x = 3$, $\sum y = 8$, $\sum x^2 = 5$, $\sum xy = 0 + 3 + 8 = 11$:

$$\begin{aligned}
m &= \frac{3 \times 11 - 3 \times 8}{3 \times 5 - 3^2} = \frac{33 - 24}{15 - 9} = \frac{9}{6} = 1.5 \\
c &= \frac{8 - 1.5 \times 3}{3} = \frac{3.5}{3} = 1.167 \\
\text{line}(5) &= 1.167 + 1.5 \times 5 = 8.667
\end{aligned}$$

Inside the data the two never differ by more than $0.17$. At $x = 5$ one says $1$ and the other $8.67$. The data cannot tell you which is right; only knowing what produced it can.

![Extrapolation: a parabola through (0, 1), (1, 3), (2, 4) and the least-squares line y = 7/6 + 1.5x follow the data between 0 and 2; at x = 5, in the shaded region with no data, the parabola says 1 and the line 8.67](../../images/sweep-interp-extrapolate.svg)

## More than one input
<!-- bite: e9693f84-f8f0-42c7-a70e-67524f4e2782 -->

Everything so far had one input, $x$. With two or more, the choice depends on how the data is laid out.

**On a regular grid**, such as image pixels: bilinear or trilinear interpolation (fast, but the creases show), or bicubic (smooth, the standard for resizing images).

**On scattered data**: split the points into triangles (Delaunay triangulation) and interpolate linearly on each, use radial basis functions, or use kriging (Gaussian process regression) when you also want an error estimate.

**The curse of dimensionality bites hard.** A grid with $m$ points per axis has $m^d$ points: 10 per axis in 10 dimensions is $10^{10}$. Above about 4 dimensions grids are hopeless, and you need scattered methods, sparse grids or a learned model ([[machine-learning/index|Machine Learning]]).

## Common pitfalls when fitting
<!-- bite: d67c5346-a428-4aea-a66c-08143e67565d -->

1. **Not plotting the fit against the data.** A plot of the residuals shows patterns a single number like $R^2$ hides; a curve in the residuals means the model's shape is wrong.
2. **Cubic splines near a sharp step.** They overshoot and ring; use PCHIP when the data must stay monotone.
3. **Fitting a polynomial on raw inputs far from zero.** For $x$ between 1000 and 1010 the matrix has a condition number around $10^{20}$. Shift and scale $x$ to $[-1, 1]$ first; that alone fixes most polynomial-fitting failures.
4. **Forming the normal equations in code.** Use `numpy.linalg.lstsq` or QR.
5. **Too many parameters for the data.** Ten parameters fitted to twelve points is memorising, not fitting ([[machine-learning/05-model-evaluation/index|Model Evaluation]]).
6. **Writing your own when a library exists.** `scipy.interpolate` has `CubicSpline`, `PchipInterpolator` and `RBFInterpolator`; `numpy.polynomial.chebyshev` does Chebyshev fits; `numpy.polyfit` warns about conditioning for a reason.

## Check your understanding
<!-- bite: 3b1d0ce6-b716-4e93-840d-b7cb4c01d739 -->

Try each one before you open the answer.

1. <!-- q: mcq id="83c513ee" -->
   Why are cubic splines the usual choice rather than quadratic or quartic ones?

   - [ ] Cubics are the only polynomials that can pass through two points
   - [x] Cubic is the lowest degree whose curvature can be continuous at the joins, and the eye sees a curvature jump as a kink
   - [ ] Cubic splines never overshoot
   - [ ] Higher degrees cannot be solved with a tridiagonal system

   <details><summary>Answer</summary>

   Cubic is the lowest degree whose curvature (second derivative) can be continuous at every join. A jump in curvature is visible, so cubic is the smoothest-looking choice at the lowest cost.

   </details>

2. <!-- q: mcq id="c4040715" -->
   A least-squares line is fitted to 50 readings, and one reading was typed with an extra zero. What is most likely?

   - [ ] The line ignores it, because the other 49 outvote it
   - [x] The line tilts noticeably towards it, because its squared residual is huge
   - [ ] The fit fails to compute
   - [ ] Only the intercept changes

   <details><summary>Answer</summary>

   The line tilts towards it. Squared misses grow fast, so one large residual can outweigh many small ones; worked example 3 more than doubled a slope with one bad reading.

   </details>

3. <!-- q: mcq id="62ef446f" -->
   In ridge regression, what happens to the fitted parameters as $\lambda$ grows very large?

   - [ ] They grow without limit
   - [ ] They stay the same as plain least squares
   - [x] They are pulled towards zero
   - [ ] They become equal to the data

   <details><summary>Answer</summary>

   They are pulled towards zero. The penalty $\lambda\|\beta\|^2$ makes large parameters expensive; for $y = \beta x$, $\beta = \sum xy / (\sum x^2 + \lambda)$ shrinks as $\lambda$ grows.

   </details>

4. <!-- q: mcq id="73c8ab68" -->
   Two models fit your data from $x = 0$ to $x = 10$ equally well. You need a prediction at $x = 30$. What is the honest position?

   - [ ] Use the one with the smaller sum of squared residuals
   - [ ] Average the two predictions
   - [x] The data cannot choose; only knowledge of the mechanism behind the data can justify a prediction that far out
   - [ ] Use the higher-degree model, since it is more flexible

   <details><summary>Answer</summary>

   The data cannot choose. Both fit inside the range, so outside it they can disagree wildly (worked example 5); only a model based on how the data is produced makes extrapolation defensible.

   </details>

## Check your understanding: worked problems
<!-- bite: 087edca2-fd08-4e16-9fef-9b1649e5a2d7 -->

1. <!-- q: exact id="8447a200" answer="1.5" tolerance="0.001" -->
   Fit a least-squares line $y = c + mx$ to $(0, 2)$, $(1, 3)$, $(2, 5)$. What is the slope $m$?

   <details><summary>Answer</summary>

   What we know: $n = 3$ and the readings. What we want: $m = ?$

   $$\begin{aligned}
   \sum x &= 3, \quad \sum y = 10, \quad \sum x^2 = 5 \\
   \sum xy &= 0 + 3 + 10 = 13 \\
   m &= \frac{3 \times 13 - 3 \times 10}{3 \times 5 - 3^2} = \frac{39 - 30}{15 - 9} = \frac{9}{6} = 1.5
   \end{aligned}$$

   So $m = 1.5$ (and $c = (10 - 4.5)/3 = 1.833$).

   </details>

2. <!-- q: exact id="865ede0a" answer="-6" tolerance="0.001" -->
   A natural cubic spline passes through $(0, 0)$, $(1, 2)$, $(2, 0)$, equally spaced with $h = 1$. What is $M_1$, its second derivative at $x = 1$?

   <details><summary>Answer</summary>

   What we know: $h = 1$; $y = 0, 2, 0$; $M_0 = M_2 = 0$. What we want: $M_1 = ?$

   $$\begin{aligned}
   M_0 + 4M_1 + M_2 &= \frac{6}{h^2}(y_0 - 2y_1 + y_2) \\
   4M_1 &= 6(0 - 4 + 0) = -24 \\
   M_1 &= -6
   \end{aligned}$$

   So $M_1 = -6$: twice the height gives twice the curvature of worked example 1.

   </details>

3. <!-- q: exact id="f8ecaacf" answer="2.167" tolerance="0.001" -->
   Fit $y = \beta x$ to $(1, 3)$, $(2, 5)$ with ridge penalty $\lambda = 1$. What is $\beta$?

   <details><summary>Answer</summary>

   What we know: the readings, $\lambda = 1$. What we want: $\beta = ?$

   $$\begin{aligned}
   \sum xy &= 3 + 10 = 13 \\
   \sum x^2 &= 1 + 4 = 5 \\
   \beta &= \frac{13}{5 + 1} = \frac{13}{6} = 2.167
   \end{aligned}$$

   So $\beta = 2.167$. Without the penalty it would be $13/5 = 2.6$.

   </details>

## Before moving on
<!-- bite: 7d80e50c-d2c1-4ff0-acdc-812378e5e941 -->

You can build a natural cubic spline, fit a least-squares line by hand, show how one bad reading drags it and what ridge does, and explain why a good fit inside the data says nothing outside it. The next lesson works the Lagrange formula by hand on exam-style tables, with the bound on how far the interpolant can be wrong.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/09a-lagrange-interpolation-by-hand|09a — Lagrange Interpolation by Hand]]: the Lagrange formula worked by hand, with its error bound.

---

## Related
<!-- bite: d8a568b8-12b3-4956-b5e2-3be12b0afdd8 -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2|Linear Systems 2]]: least squares solved properly with QR
- [[machine-learning/06-classical-ml/index|Classical ML]]: regression as statistical fitting
- [[computer-graphics/index|Computer Graphics]]: Bézier curves and B-splines in drawing
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: b7d3eb55-c7ac-43ca-b6ae-0bd951924d73 -->

**Level:** Intermediate. **Covers:** cubic splines and their end conditions, spline variants, least squares by hand, outliers, robust fits and ridge regression, choosing a model, extrapolation, and interpolation in several dimensions. Part 2 of 2 on interpolation and approximation. **Sources:** de Boor, *A Practical Guide to Splines*; Burden and Faires, *Numerical Analysis*. Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
