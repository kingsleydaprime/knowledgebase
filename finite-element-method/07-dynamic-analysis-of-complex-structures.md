---
id: a3042fcc-5b99-4393-ba96-c8e89e761d71
---

# Dynamic Analysis of Complex Structures

**Vibration, natural frequencies and response over time.**

## Before you start
<!-- bite: 071a2b3c -->

- You can build $M$ and $K$ and write $M\ddot u + Ku = F$: [[finite-element-method/06-odes-in-a-finite-element-formulation|Systems of Ordinary Differential Equations in a Finite Element Formulation]].
- You know that $\cos$ and $\sin$ describe repeating motion.

**After this lesson you will be able to:**

1. Find the natural frequencies and mode shapes of a structure.
2. Say what a mode shape means: every node moving together at one frequency.
3. Find the response from a given starting position.

## What dynamic analysis is
<!-- bite: 072d3e4f -->

Static analysis (lesson 05) answers: if the load stays, how far does each node move? Dynamic analysis answers: if the load changes, or the structure is struck and left alone, how does each node move in time? A building in an earthquake, a bridge under a train, a crankshaft turning — all dynamic.

> **Dynamic analysis of a complex structure is the solution of $M\ddot u + Ku = F$ in time: the natural frequencies, the mode shapes, and the response from a given start.**

## Think of it like this
<!-- bite: 073f4a5b -->

Pluck a guitar string. It does not move in one wobble: it moves in its own shapes, each with its own note — the string is shortest, stiffest and highest-pitched in one shape, longest and lowest in another. A structure is the same: it has its own shapes and its own natural frequencies.

Where it stops matching: the string's note dies away as the air takes energy. Our basic model keeps vibrating for ever unless we add damping.

## Terms used in dynamic analysis
<!-- bite: 074a5b6c -->

1. **Natural frequency**: This is written $\omega_n$ (omega-n). This is how fast a structure vibrates when left alone, in rad/s.
2. **Mode shape**: This is the pattern of movements at one natural frequency — every node moving together, growing and shrinking in time.
3. **Eigenproblem**: This is $K\phi = \omega^2M\phi$ — find $\omega^2$ and $\phi$ together.
4. **Free vibration**: vibration with no applied force ($F = 0$), started only by a displacement or a velocity.

![Two mode shapes of two masses: together, and against each other.](images/fem-mode-shapes.svg)

## The free-vibration equation
<!-- bite: 075b6c7d -->

With no applied force, $M\ddot u + Ku = 0$. Try a solution $u = \phi\cos\omega t$: every dof moves as a cosine at the same frequency $\omega$. Then $\ddot u = -\omega^2\phi\cos\omega t$, and:

$$(K - \omega^2M)\phi = 0$$

This has a non-zero answer only when $\det(K - \omega^2M) = 0$ — that equation gives the natural frequencies $\omega$, and each one gives its mode shape $\phi$.

## A structure on one page
<!-- bite: 076c7d8e -->

1. **Build $M$ and $K$** as in lesson 06.
2. **Solve $\det(K - \omega^2M) = 0$** for $\omega^2$ — each root is one natural frequency squared.
3. **Take the square root** to get $\omega$ in rad/s, and $T = 2\pi/\omega$ for the period in seconds.
4. **For each $\omega^2$, solve $(K - \omega^2M)\phi = 0$** to get the mode shape $\phi$.
5. **The response** from a starting position $u(0)$ is a sum of the modes, each swinging as a cosine at its own frequency.

## Worked example 1: natural frequencies and modes of two masses
<!-- bite: 077d8e9f -->

Two equal masses, $m_1 = m_2 = 1$ kg, joined by springs so that $M = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}$ kg and $K = \begin{bmatrix} 10 & -6 \\ -6 & 10 \end{bmatrix}$ N/m. Find the natural frequencies, the periods, and the mode shapes.

![Two mode shapes: both masses moving together, and the masses moving against each other.](images/fem-mode-shapes.svg)

**What we know:** $M = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}$ kg, $K = \begin{bmatrix} 10 & -6 \\ -6 & 10 \end{bmatrix}$ N/m. **What we want:** $\omega_1 = ?$, $\omega_2 = ?$, $T_1 = ?$, $T_2 = ?$, the two mode shapes

$$\begin{aligned}
\det(K - \omega^2M) &= 0 &&\text{put the values in} \\
(10 - \omega^2)^2 - (-6)^2 &= 0 &&\text{write the determinant} \\
(10 - \omega^2)^2 - 36 &= 0 &&\text{square $-6$} \\
10 - \omega^2 &= \pm 6 &&\text{take the square root}
\end{aligned}$$

$$\begin{aligned}
\omega^2 &= 4 & \omega^2 &= 16 &&\text{the two roots} \\
\omega_1 &= 2 \text{ rad/s} & \omega_2 &= 4 \text{ rad/s} &&\text{take the square root}
\end{aligned}$$

**The periods:**

$$\begin{aligned}
T_1 &= \dfrac{2\pi}{2} &&\text{put the values in} \\
T_1 &= \pi &&\text{divide} \\
T_1 &= \mathbf{3.14 \text{ s}}
\end{aligned}$$

$$\begin{aligned}
T_2 &= \dfrac{2\pi}{4} &&\text{put the values in} \\
T_2 &= \dfrac{\pi}{2} &&\text{divide} \\
T_2 &= \mathbf{1.57 \text{ s}}
\end{aligned}$$

**The mode shapes.** For $\omega^2 = 4$:

$$\begin{aligned}
(K - 4M)\phi &= 0 &&\text{put the values in} \\
\begin{bmatrix} 6 & -6 \\ -6 & 6 \end{bmatrix} \begin{bmatrix} \phi_1 \\ \phi_2 \end{bmatrix} &= \begin{bmatrix} 0 \\ 0 \end{bmatrix} &&\text{subtract $4M$ from $K$} \\
6\phi_1 - 6\phi_2 &= 0 &&\text{write the row} \\
\phi_1 &= \phi_2 &&\text{divide both sides by $6$}
\end{aligned}$$

So $\phi_1 = (1, 1)$: both masses move together, in phase.

For $\omega^2 = 16$:

$$\begin{aligned}
(K - 16M)\phi &= 0 &&\text{put the values in} \\
\begin{bmatrix} -6 & -6 \\ -6 & -6 \end{bmatrix} \begin{bmatrix} \phi_1 \\ \phi_2 \end{bmatrix} &= \begin{bmatrix} 0 \\ 0 \end{bmatrix} &&\text{subtract $16M$ from $K$} \\
-6\phi_1 - 6\phi_2 &= 0 &&\text{write the row} \\
\phi_2 &= -\phi_1 &&\text{divide both sides by $-6$}
\end{aligned}$$

So $\phi_2 = (1, -1)$: the masses move against each other, out of phase.

## Your turn: stiffer springs
<!-- bite: 078e9f0a -->

$M = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}$ kg and $K = \begin{bmatrix} 5 & -4 \\ -4 & 5 \end{bmatrix}$ N/m. Find the two natural frequencies and the two mode shapes.

<details><summary>Check</summary>

**What we know:** $M = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}$ kg, $K = \begin{bmatrix} 5 & -4 \\ -4 & 5 \end{bmatrix}$ N/m. **What we want:** $\omega_1 = ?$, $\omega_2 = ?$, the two mode shapes

$$\begin{aligned}
(5 - \omega^2)^2 - 16 &= 0 &&\text{write the determinant} \\
5 - \omega^2 &= \pm 4 &&\text{take the square root} \\
\omega^2 &= 1 & \omega^2 &= 9 &&\text{the two roots} \\
\omega_1 &= 1 \text{ rad/s} & \omega_2 &= 3 \text{ rad/s} &&\text{take the square root}
\end{aligned}$$

For $\omega^2 = 1$: $(K - M)\phi = 0$ gives $\begin{bmatrix} 4 & -4 \\ -4 & 4 \end{bmatrix}\phi = 0$, so $\phi_1 = \phi_2$: $\boldsymbol{\phi_1 = (1, 1)}$, in phase.

For $\omega^2 = 9$: $(K - 9M)\phi = 0$ gives $\begin{bmatrix} -4 & -4 \\ -4 & -4 \end{bmatrix}\phi = 0$, so $\phi_2 = -\phi_1$: $\boldsymbol{\phi_2 = (1, -1)}$, out of phase.

</details>

## Worked example 2: the response from a starting position
<!-- bite: 079f0a1b -->

Take the structure from worked example 1. Pull mass 1 down by 6 mm, hold mass 2 at zero, and release both from rest. Find where each mass is at $t = \pi/3$ s.

![The response: each mass swinging as a sum of two cosines.](images/fem-response.svg)

**What we know:** $u(0) = (6, 0)$ mm, $\dot u(0) = (0, 0)$, $\omega_1 = 2$ rad/s, $\omega_2 = 4$ rad/s, $\phi_1 = (1, 1)$, $\phi_2 = (1, -1)$. **What we want:** $u_1 = ?$, $u_2 = ?$ at $t = \pi/3$ s

The response is a sum of the two modes, each swinging as a cosine (zero velocity means no sine term):

$$u(t) = q_1\cos(\omega_1 t)\,\phi_1 + q_2\cos(\omega_2 t)\,\phi_2$$

At $t = 0$: $u(0) = q_1(1, 1) + q_2(1, -1) = (6, 0)$, so:

$$\begin{aligned}
q_1 + q_2 &= 6 &&\text{first mass} \\
q_1 - q_2 &= 0 &&\text{second mass} \\
q_1 &= 3 &&\text{add the two equations} \\
q_2 &= 3 &&\text{subtract the second from the first}
\end{aligned}$$

So:

$$u_1(t) = 3\cos(2t) + 3\cos(4t), \qquad u_2(t) = 3\cos(2t) - 3\cos(4t)$$

with $u$ in millimetres and $t$ in seconds. At $t = \pi/3$:

$$\begin{aligned}
u_1 &= 3\cos(2\pi/3) + 3\cos(4\pi/3) &&\text{put $t = \pi/3$ in} \\
u_1 &= 3(-0.5) + 3(-0.5) &&\text{find the cosines} \\
u_1 &= \mathbf{-3 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
u_2 &= 3\cos(2\pi/3) - 3\cos(4\pi/3) &&\text{put $t = \pi/3$ in} \\
u_2 &= 3(-0.5) - 3(-0.5) &&\text{find the cosines} \\
u_2 &= \mathbf{0 \text{ mm}}
\end{aligned}$$

At $t = \pi/3$ s, mass 1 is 3 mm down and mass 2 is back at zero.

## Common pitfalls and traps
<!-- bite: 07a0b1c2 -->

1. **Forgetting the square root.** $\det(K - \omega^2M) = 0$ gives $\omega^2$ — take the square root for $\omega$ in rad/s.
2. **Period versus frequency.** $T = 2\pi/\omega$: a higher natural frequency means a shorter period.
3. **Mode shapes are not unique.** $(\phi_1, \phi_2)$ and $(2\phi_1, 2\phi_2)$ are the same mode — only the ratio matters.
4. **Zero starting velocity means cosines only.** If the structure is released from rest, there are no sine terms.

## Check your understanding
<!-- bite: 07b1c2d3 -->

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
<!-- bite: 07a6b7c8 -->

1. <!-- q: exact id="07b6c7d8" answer="4" -->
   $M = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}$ kg and $K = \begin{bmatrix} 10 & -6 \\ -6 & 10 \end{bmatrix}$ N/m. What is $\omega_1^2$?

   <details><summary>Answer</summary>

   **What we know:** $M$ and $K$ as above. **What we want:** $\omega_1^2 = ?$

   $$\begin{aligned}
   (10 - \omega^2)^2 - 36 &= 0 &&\text{write the determinant} \\
   10 - \omega^2 &= 6 &&\text{the smaller root} \\
   \omega^2 &= \mathbf{4} &&\text{subtract}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="07c7d8e9" answer="4" -->
   The same structure: what is $\omega_2$, in rad/s?

   <details><summary>Answer</summary>

   **What we know:** $\omega_2^2 = 16$. **What we want:** $\omega_2 = ?$

   $$\begin{aligned}
   \omega_2 &= \sqrt{16} &&\text{take the square root} \\
   \omega_2 &= \mathbf{4 \text{ rad/s}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="07d8e9f0" answer="3.14" -->
   The same structure: what is the period $T_1$, in seconds?

   <details><summary>Answer</summary>

   **What we know:** $\omega_1 = 2$ rad/s. **What we want:** $T_1 = ?$

   $$\begin{aligned}
   T_1 &= \dfrac{2\pi}{2} &&\text{put the values in} \\
   T_1 &= 3.14 \text{ s} &&\text{divide}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="07e9f0a1" answer="-3" -->
   From worked example 2: at $t = \pi/3$ s, what is $u_1$, in mm?

   <details><summary>Answer</summary>

   **What we know:** $u_1(t) = 3\cos(2t) + 3\cos(4t)$, $t = \pi/3$ s. **What we want:** $u_1 = ?$

   $$\begin{aligned}
   u_1 &= 3\cos(2\pi/3) + 3\cos(4\pi/3) &&\text{put the values in} \\
   u_1 &= 3(-0.5) + 3(-0.5) &&\text{find the cosines} \\
   u_1 &= -1.5 + 3(-0.5) &&\text{multiply the first pair} \\
   u_1 &= -1.5 - 1.5 &&\text{multiply the last pair} \\
   u_1 &= -1.5 - 1.5 &&\text{subtract} \\
   u_1 &= \mathbf{-3 \text{ mm}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 07f0a1b2 -->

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
<!-- bite: 07e5f6a7 -->

$M = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}$ kg and $K = \begin{bmatrix} 2 & -1 \\ -1 & 2 \end{bmatrix}$ N/m. Find the two natural frequencies and the two mode shapes.

**Done when:** $\omega_1 = 1$ rad/s and $\omega_2 = \sqrt3 \approx 1.73$ rad/s, with mode shapes $(1, 1)$ in phase and $(1, -1)$ out of phase.

## Before moving on
<!-- bite: 07f6a7b8 -->

You are done when you can, with the lesson closed:

- [ ] Find the natural frequencies from $\det(K - \omega^2M) = 0$.
- [ ] Find each mode shape from $(K - \omega^2M)\phi = 0$.
- [ ] Build the response from a starting position as a sum of modes.

Vibration understood. The last step is to give a real structure to a real program — NASTRAN reads your text file and does the solving for you. **Next:** [[finite-element-method/08-fea-of-heat-transfer|Finite Element Analysis of Heat Transfer]].

Hmm wait — course order is 07 then 08 then 09. But 08 is heat transfer (a parallel topic) and 09 is NASTRAN (the capstone). From 07, linking to 08 follows course order. But pedagogically "give a real structure to a real program" = NASTRAN = 09. Lesson 02's text says NASTRAN needs only lessons 01 and 02. Lesson 08's About says next is 09. Let me link 07 → 08 to follow course order (the course page lists 07 then 08 then 09). Actually the "Next" link should be the next lesson the learner should read. Course page order: 03, 04, 05, 06, 07, 08, 09. So 07 → 08 ✓.

## Related
<!-- bite: 07a7b8c9 -->

- [[control-theory/19-time-response-1|First-order Systems]]: the response of one dof in time
- [[finite-element-method/09-nastran|NASTRAN]]: giving a structure to a real finite element program

## About this lesson
<!-- bite: 07b7c8d9 -->

**Level:** Foundation. **Covers:** free vibration, natural frequencies, mode shapes, and the response from a starting position. Planned from the SSG 533 (Computational Methods I) outline. Every answer is checked, and every picture drawn, by `scripts/diagrams/finite_element.py`.
