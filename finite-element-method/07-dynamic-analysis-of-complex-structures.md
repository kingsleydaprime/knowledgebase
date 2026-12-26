---
id: a3042fcc-5b99-4393-ba96-c8e89e761d71
---

# Dynamic Analysis of Complex Structures

**Push a structure and let go, and it vibrates in its own shapes, each at its own speed.**

## Before you start
<!-- bite: 412994cc-025a-4401-aba2-090ad50f0514 -->

- You can build $M$ and $K$ and write $M\ddot u + Ku = F$: [[finite-element-method/06-odes-in-a-finite-element-formulation|Systems of Ordinary Differential Equations in a Finite Element Formulation]].
- You know that $\cos$ and $\sin$ describe repeating motion.

**After this lesson you will be able to:**

1. Find the natural frequencies and mode shapes of a structure.
2. Say what a mode shape means: every node moving together at one frequency.
3. Find the response from a given starting position.

## What dynamic analysis is
<!-- bite: 4c053044-1315-4631-8103-4b7feba640fe -->

Static analysis (lesson 05) answers: if the load stays, how far does each node move? Dynamic analysis answers: if the load changes, or the structure is struck and left alone, how does each node move in time? A building in an earthquake, a bridge under a train, a crankshaft turning — all dynamic.

> **Dynamic analysis of a complex structure is the solution of $M\ddot u + Ku = F$ in time: the natural frequencies, the mode shapes, and the response from a given start.**

## Think of it like this
<!-- bite: 7cec684d-aec7-452c-8354-3f0b78cb08ec -->

Pluck a guitar string. It does not move in one simple wobble: it moves in several shapes at once, each with its own note. The shape with one hump gives the lowest note, and shapes with more humps give higher notes. A structure is the same: it has its own shapes and its own natural frequencies.

Where it stops matching: the string's note dies away as the air takes energy. Our basic model keeps vibrating for ever unless we add damping.

## Terms used in dynamic analysis
<!-- bite: a03c7713-43da-4dbb-ba2b-0da525f75171 -->

1. **Natural frequency**: This is written $\omega_n$ (omega-n). This is how fast a structure vibrates when left alone, in rad/s.
2. **Mode shape**: This is the pattern of movements at one natural frequency — every node moving together, growing and shrinking in time.
3. **Eigenproblem**: This is $K\phi = \omega^2M\phi$ — find $\omega^2$ and $\phi$ together.
4. **Free vibration**: vibration with no applied force ($F = 0$), started only by a displacement or a velocity.

![Two mode shapes of two masses: together, and against each other.](images/fem-mode-shapes.svg)

## The free-vibration equation
<!-- bite: c8aa0ebc-4acc-4dbb-8762-13a02343f90b -->

With no applied force, $M\ddot u + Ku = 0$. Try a solution $u = \phi\cos\omega t$: every dof moves as a cosine at the same frequency $\omega$. Then $\ddot u = -\omega^2\phi\cos\omega t$, and:

$$(K - \omega^2M)\phi = 0$$

This has a non-zero answer only when $\det(K - \omega^2M) = 0$ — that equation gives the natural frequencies $\omega$, and each one gives its mode shape $\phi$.

## A structure on one page
<!-- bite: 7b13fdbb-e7bc-4c14-b684-d6b0a009e477 -->

1. **Build $M$ and $K$** as in lesson 06.
2. **Solve $\det(K - \omega^2M) = 0$** for $\omega^2$ — each root is one natural frequency squared.
3. **Take the square root** to get $\omega$ in rad/s, and $T = 2\pi/\omega$ for the period in seconds.
4. **For each $\omega^2$, solve $(K - \omega^2M)\phi = 0$** to get the mode shape $\phi$.
5. **The response** from a starting position $u(0)$ is a sum of the modes, each swinging as a cosine at its own frequency.

## Worked example 1: natural frequencies and modes of two masses
<!-- bite: c549192c-c057-4767-bf48-2a5cf7189847 -->

Two equal masses, $m_1 = m_2 = 1$ kg, joined by springs so that $M = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}$ kg and $K = \begin{bmatrix} 10 & -6 \\ -6 & 10 \end{bmatrix}$ N/m. Find the natural frequencies, the periods, and the mode shapes.

![Two mode shapes: both masses moving together, and the masses moving against each other.](images/fem-mode-shapes.svg)

**What we know:** $M = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}$ kg, $K = \begin{bmatrix} 10 & -6 \\ -6 & 10 \end{bmatrix}$ N/m. **What we want:** $\omega_1 = ?$, $\omega_2 = ?$, $T_1 = ?$, $T_2 = ?$, the two mode shapes

$$\begin{aligned}
\det(K - \omega^2M) &= 0 &&\text{write the determinant} \\
(10 - \omega^2)^2 - (-6)^2 &= 0 &&\text{square $-6$} \\
(10 - \omega^2)^2 - 36 &= 0 &&\text{add $36$ to both sides} \\
(10 - \omega^2)^2 &= 36 &&\text{take the square root} \\
10 - \omega^2 &= \pm 6
\end{aligned}$$

The plus sign gives the smaller root:

$$\begin{aligned}
10 - \omega_1^2 &= 6 &&\text{subtract $10$ from both sides} \\
-\omega_1^2 &= -4 &&\text{change both signs} \\
\omega_1^2 &= 4 &&\text{take the square root} \\
\omega_1 &= \mathbf{2 \text{ rad/s}}
\end{aligned}$$

The minus sign gives the bigger root:

$$\begin{aligned}
10 - \omega_2^2 &= -6 &&\text{subtract $10$ from both sides} \\
-\omega_2^2 &= -16 &&\text{change both signs} \\
\omega_2^2 &= 16 &&\text{take the square root} \\
\omega_2 &= \mathbf{4 \text{ rad/s}}
\end{aligned}$$

**The periods:**

$$\begin{aligned}
T_1 &= \dfrac{2\pi}{\omega_1} &&\text{put the values in} \\
T_1 &= \dfrac{2\pi}{2} &&\text{cancel the $2$} \\
T_1 &= \pi &&\text{put $\pi = 3.142$ in} \\
T_1 &= \mathbf{3.14 \text{ s}}
\end{aligned}$$

$$\begin{aligned}
T_2 &= \dfrac{2\pi}{\omega_2} &&\text{put the values in} \\
T_2 &= \dfrac{2\pi}{4} &&\text{cancel the $2$} \\
T_2 &= \dfrac{\pi}{2} &&\text{put $\pi = 3.142$ in} \\
T_2 &= \mathbf{1.57 \text{ s}}
\end{aligned}$$

**The mode shapes.** Write each shape as $\phi = (a, b)$: $a$ is the movement of mass 1 and $b$ is the movement of mass 2. For $\omega^2 = 4$, take 4 from each diagonal entry of $K$:

$$\begin{aligned}
(K - 4M)\phi &= 0 &&\text{put the values in} \\
\begin{bmatrix} 6 & -6 \\ -6 & 6 \end{bmatrix} \begin{bmatrix} a \\ b \end{bmatrix} &= \begin{bmatrix} 0 \\ 0 \end{bmatrix} &&\text{write row 1} \\
6a - 6b &= 0 &&\text{add $6b$ to both sides} \\
6a &= 6b &&\text{divide both sides by $6$} \\
a &= b
\end{aligned}$$

So $\phi_1 = (1, 1)$: both masses move together, in phase.

For $\omega^2 = 16$, take 16 from each diagonal entry of $K$:

$$\begin{aligned}
(K - 16M)\phi &= 0 &&\text{put the values in} \\
\begin{bmatrix} -6 & -6 \\ -6 & -6 \end{bmatrix} \begin{bmatrix} a \\ b \end{bmatrix} &= \begin{bmatrix} 0 \\ 0 \end{bmatrix} &&\text{write row 1} \\
-6a - 6b &= 0 &&\text{add $6a$ to both sides} \\
-6b &= 6a &&\text{divide both sides by $-6$} \\
b &= -a
\end{aligned}$$

So $\phi_2 = (1, -1)$: the masses move against each other, out of phase.

## Your turn: stiffer springs
<!-- bite: 28a674d9-e57c-47db-94e8-315c8125a660 -->

$M = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}$ kg and $K = \begin{bmatrix} 5 & -4 \\ -4 & 5 \end{bmatrix}$ N/m. Find the two natural frequencies and the two mode shapes.

<details><summary>Check</summary>

**What we know:** $M = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}$ kg, $K = \begin{bmatrix} 5 & -4 \\ -4 & 5 \end{bmatrix}$ N/m. **What we want:** $\omega_1 = ?$, $\omega_2 = ?$, the two mode shapes

$$\begin{aligned}
\det(K - \omega^2M) &= 0 &&\text{write the determinant} \\
(5 - \omega^2)^2 - (-4)^2 &= 0 &&\text{square $-4$} \\
(5 - \omega^2)^2 - 16 &= 0 &&\text{add $16$ to both sides} \\
(5 - \omega^2)^2 &= 16 &&\text{take the square root} \\
5 - \omega^2 &= \pm 4
\end{aligned}$$

$$\begin{aligned}
5 - \omega_1^2 &= 4 &&\text{subtract $5$ from both sides} \\
-\omega_1^2 &= -1 &&\text{change both signs} \\
\omega_1^2 &= 1 &&\text{take the square root} \\
\omega_1 &= \mathbf{1 \text{ rad/s}}
\end{aligned}$$

$$\begin{aligned}
5 - \omega_2^2 &= -4 &&\text{subtract $5$ from both sides} \\
-\omega_2^2 &= -9 &&\text{change both signs} \\
\omega_2^2 &= 9 &&\text{take the square root} \\
\omega_2 &= \mathbf{3 \text{ rad/s}}
\end{aligned}$$

For $\omega^2 = 1$:

$$\begin{aligned}
(K - 1M)\phi &= 0 &&\text{put the values in} \\
\begin{bmatrix} 4 & -4 \\ -4 & 4 \end{bmatrix} \begin{bmatrix} a \\ b \end{bmatrix} &= \begin{bmatrix} 0 \\ 0 \end{bmatrix} &&\text{write row 1} \\
4a - 4b &= 0 &&\text{add $4b$ to both sides} \\
4a &= 4b &&\text{divide both sides by $4$} \\
a &= b
\end{aligned}$$

So $\phi_1 = (1, 1)$, in phase. For $\omega^2 = 9$:

$$\begin{aligned}
(K - 9M)\phi &= 0 &&\text{put the values in} \\
\begin{bmatrix} -4 & -4 \\ -4 & -4 \end{bmatrix} \begin{bmatrix} a \\ b \end{bmatrix} &= \begin{bmatrix} 0 \\ 0 \end{bmatrix} &&\text{write row 1} \\
-4a - 4b &= 0 &&\text{add $4a$ to both sides} \\
-4b &= 4a &&\text{divide both sides by $-4$} \\
b &= -a
\end{aligned}$$

So $\phi_2 = (1, -1)$, out of phase.

</details>

## Worked example 2: the response from a starting position
<!-- bite: 1ee6841b-bec4-4173-9766-e16f47de6cdc -->

Take the structure from worked example 1. Pull mass 1 down by 6 mm, hold mass 2 at zero, and release both from rest. Take down as plus. Find where each mass is at $t = \pi/3$ s.

![The two masses at the start, and at t = π/3 s: mass 1 is 3 mm above its rest line and mass 2 is on it.](images/fem-response.svg)

**What we know:** $u(0) = (6, 0)$ mm, $\dot u(0) = (0, 0)$, $\omega_1 = 2$ rad/s, $\omega_2 = 4$ rad/s, $\phi_1 = (1, 1)$, $\phi_2 = (1, -1)$. **What we want:** $u_1 = ?$, $u_2 = ?$ at $t = \pi/3$ s

The response is a sum of the two modes, each swinging as a cosine (zero velocity means no sine term):

$$u(t) = q_1\cos(\omega_1 t)\,\phi_1 + q_2\cos(\omega_2 t)\,\phi_2$$

At $t = 0$: $u(0) = q_1(1, 1) + q_2(1, -1) = (6, 0)$, so:

$$q_1 + q_2 = 6 \quad \text{(mass 1)}$$

$$q_1 - q_2 = 0 \quad \text{(mass 2)}$$

Row 2 says $q_1 = q_2$. Put that in row 1:

$$\begin{aligned}
q_1 + q_2 &= 6 &&\text{put $q_2 = q_1$ in} \\
2q_1 &= 6 &&\text{divide both sides by $2$} \\
q_1 &= \mathbf{3 \text{ mm}}
\end{aligned}$$

and $q_2 = 3$ mm too.

So:

$$u_1(t) = 3\cos(2t) + 3\cos(4t), \qquad u_2(t) = 3\cos(2t) - 3\cos(4t)$$

with $u$ in millimetres and $t$ in seconds. At $t = \pi/3$ the two angles are $2t = 2\pi/3$ and $4t = 4\pi/3$, and the cosine of each is $-0.5$:

$$\begin{aligned}
u_1 &= 3\cos(2t) + 3\cos(4t) &&\text{put the cosines in} \\
u_1 &= 3(-0.5) + 3(-0.5) &&\text{multiply the first pair} \\
u_1 &= -1.5 + 3(-0.5) &&\text{multiply the last pair} \\
u_1 &= -1.5 - 1.5 &&\text{subtract} \\
u_1 &= \mathbf{-3 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
u_2 &= 3\cos(2t) - 3\cos(4t) &&\text{put the cosines in} \\
u_2 &= 3(-0.5) - 3(-0.5) &&\text{multiply the first pair} \\
u_2 &= -1.5 - 3(-0.5) &&\text{multiply the last pair} \\
u_2 &= -1.5 + 1.5 &&\text{add} \\
u_2 &= \mathbf{0 \text{ mm}}
\end{aligned}$$

Down is plus here, so the minus means mass 1 has swung to 3 mm **above** its rest position, while mass 2 is passing through its own rest position.

## Common pitfalls and traps
<!-- bite: eebeb510-8749-4329-b58d-3e54c9f8dc30 -->

1. **Forgetting the square root.** $\det(K - \omega^2M) = 0$ gives $\omega^2$ — take the square root for $\omega$ in rad/s.
2. **Period versus frequency.** $T = 2\pi/\omega$: a higher natural frequency means a shorter period.
3. **Mode shapes are not unique.** $(a, b)$ and $(2a, 2b)$ are the same mode — only the ratio matters.
4. **Zero starting velocity means cosines only.** If the structure is released from rest, there are no sine terms.

## Check your understanding
<!-- bite: a36cf313-51f1-46dc-9527-ab2df8c6641c -->

Try each one before you open the answer.

1. <!-- q: mcq id="07c2d3e4" -->
   What is a natural frequency?

   - [x] how fast a structure vibrates when left alone
   - [ ] how fast the load changes
   - [ ] the number of nodes
   - [ ] the stiffness divided by the mass

   <details><summary>Answer</summary>

   A natural frequency is how fast the structure vibrates when left alone, after a push or a displacement.

   </details>

2. <!-- q: gap id="07d3e4f5" answers="rad/s;seconds" -->
   Natural frequency comes out in ___, and the period $T = 2\pi/\omega$ comes out in ___.

   <details><summary>Answer</summary>

   rad/s, seconds.

   </details>

3. <!-- q: open id="07e4f5a6" -->
   Why does a structure with two dofs have two natural frequencies?

   <details><summary>Answer</summary>

   $\det(K - \omega^2M) = 0$ is a quadratic equation for $\omega^2$ — two roots, two frequencies, each with its own mode shape.

   </details>

4. <!-- q: mcq id="07f5a6b7" -->
   In mode shape $(1, -1)$, what do the masses do?

   - [x] move against each other, out of phase
   - [ ] move together, in phase
   - [ ] only mass 1 moves
   - [ ] they do not move at all

   <details><summary>Answer</summary>

   One moves up while the other moves down — against each other.

   </details>

## Check your understanding: worked problems
<!-- bite: e9903a50-6629-4033-bf27-5655da7a2f44 -->

1. <!-- q: exact id="07b6c7d8" answer="1" -->
   $M = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}$ kg and $K = \begin{bmatrix} 13 & -12 \\ -12 & 13 \end{bmatrix}$ N/m. What is the smaller value of $\omega^2$?

   <details><summary>Answer</summary>

   **What we know:** $M$ and $K$ as above. **What we want:** $\omega_1^2 = ?$

   $$\begin{aligned}
   \det(K - \omega^2M) &= 0 &&\text{write the determinant} \\
   (13 - \omega^2)^2 - (-12)^2 &= 0 &&\text{square $-12$} \\
   (13 - \omega^2)^2 - 144 &= 0 &&\text{add $144$ to both sides} \\
   (13 - \omega^2)^2 &= 144 &&\text{take the square root} \\
   13 - \omega^2 &= \pm 12
   \end{aligned}$$

   The plus sign gives the smaller root:

   $$\begin{aligned}
   13 - \omega_1^2 &= 12 &&\text{subtract $13$ from both sides} \\
   -\omega_1^2 &= -1 &&\text{change both signs} \\
   \omega_1^2 &= \mathbf{1}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="07c7d8e9" answer="5" -->
   For a structure with two masses, $\det(K - \omega^2M) = 0$ gives $\omega^2 = 9$ and $\omega^2 = 25$. What is the higher natural frequency, $\omega_2$, in rad/s?

   <details><summary>Answer</summary>

   **What we know:** $\omega_2^2 = 25$. **What we want:** $\omega_2 = ?$

   $$\begin{aligned}
   \omega_2 &= \sqrt{\omega_2^2} &&\text{put the value in} \\
   \omega_2 &= \sqrt{25} &&\text{take the square root} \\
   \omega_2 &= \mathbf{5 \text{ rad/s}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="07d8e9f0" answer="1.26" -->
   A structure has a natural frequency of 5 rad/s. What is its period, in seconds, to 2 decimal places? Use $\pi = 3.142$.

   <details><summary>Answer</summary>

   **What we know:** $\omega = 5$ rad/s. **What we want:** $T = ?$

   $$\begin{aligned}
   T &= \dfrac{2\pi}{\omega} &&\text{put the values in} \\
   T &= \dfrac{2 \times 3.142}{5} &&\text{multiply on top} \\
   T &= \dfrac{6.284}{5} &&\text{divide} \\
   T &= \mathbf{1.26 \text{ s}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="07e9f0a1" answer="2" -->
   A mass moves as $u(t) = 2\cos(3t) + 4\cos(6t)$, in mm. What is $u$ at $t = \pi/3$ s, in mm?

   <details><summary>Answer</summary>

   **What we know:** $u(t) = 2\cos(3t) + 4\cos(6t)$, $t = \pi/3$ s. **What we want:** $u = ?$

   The angles are $3t = \pi$ and $6t = 2\pi$, so the cosines are $-1$ and $1$.

   $$\begin{aligned}
   u &= 2\cos(3t) + 4\cos(6t) &&\text{put the cosines in} \\
   u &= 2(-1) + 4(1) &&\text{multiply the first pair} \\
   u &= -2 + 4(1) &&\text{multiply the last pair} \\
   u &= -2 + 4 &&\text{add} \\
   u &= \mathbf{2 \text{ mm}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: b5fc0057-8dcc-4eb7-8bf4-aee177d6c8ab -->

1. <!-- card: id="07a1b2c3" --> What is the eigenproblem of free vibration?

   <details><summary>Answer</summary>

   $K\phi = \omega^2M\phi$: find $\omega^2$ and $\phi$ together.

   </details>

2. <!-- card: id="07b2c3d4" --> How do you get the period from the natural frequency?

   <details><summary>Answer</summary>

   $T = 2\pi/\omega$.

   </details>

3. <!-- card: id="07c3d4e5" --> What does mode shape $(1, -1)$ mean?

   <details><summary>Answer</summary>

   The two dofs move against each other, out of phase.

   </details>

4. <!-- card: id="07d4e5f6" --> What does a cosine-only response mean?

   <details><summary>Answer</summary>

   The structure was released from rest: no sine terms.

   </details>

## Practice — independent task
<!-- bite: 0141c810-671f-4eda-92f6-08d55bb26365 -->

$M = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}$ kg and $K = \begin{bmatrix} 2 & -1 \\ -1 & 2 \end{bmatrix}$ N/m. Find the two natural frequencies and the two mode shapes.

**Done when:** $\omega_1 = 1$ rad/s and $\omega_2 = \sqrt3 \approx 1.73$ rad/s, with mode shapes $(1, 1)$ in phase and $(1, -1)$ out of phase.

## Before moving on
<!-- bite: 713e9526-ee2e-4f71-9e0e-2f58b895008e -->

You are done when you can, with the lesson closed:

- [ ] Find the natural frequencies from $\det(K - \omega^2M) = 0$.
- [ ] Find each mode shape from $(K - \omega^2M)\phi = 0$.
- [ ] Build the response from a starting position as a sum of modes.

You have now assembled springs, bars, beams and masses. The same assembly also works for something that is not a movement at all: temperature. **Next:** [[finite-element-method/08-fea-of-heat-transfer|Finite Element Analysis of Heat Transfer]].

## Related
<!-- bite: e0078cb8-327b-4d28-bb2b-f46f23b43d06 -->

- [[control-theory/19-time-response-1|Time Response 1: First-Order Systems]]: the response of one dof in time
- [[finite-element-method/09-nastran|NASTRAN]]: giving a structure to a real finite element program

## About this lesson
<!-- bite: c0dc47bb-060a-4fda-b97d-5a17e4c5c427 -->

**Level:** Foundation. **Covers:** free vibration, natural frequencies, mode shapes, and the response from a starting position. Planned from the SSG 533 (Computational Methods I) outline. Every answer is checked, and every picture drawn, by `scripts/diagrams/finite_element.py`.
