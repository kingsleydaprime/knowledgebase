---
id: a7fe2a17-4518-422d-b813-5e4c936beebe
---

# Induction and Recursion

**Recursion is defining something in terms of a smaller version of itself, and induction is the matching way to prove a statement true for every whole number.**

## What induction and recursion are
<!-- bite: fddf96c4-aa91-49ac-aa73-81acdaa51c33 -->

How do you prove something for every whole number? They have the same shape: a starting case, and a step that gets you from one case to the next, like knocking down a row of dominoes.

## The idea
<!-- bite: 3ddb0f44-5715-4326-a995-71687d714433 -->

**Recursion defines. Induction proves.** They have the same shape because they *are* the same shape.

| | Recursion | Induction |
|---|---|---|
| Base | `if (n == 0) return 1` | prove $P(0)$ |
| Step | `return n * fact(n-1)` | prove $P(k) \to P(k+1)$ |
| Gets you | a value for any $n$ | truth for all $n$ |

> **Write a recursive function and you've written the skeleton of an inductive proof.** Which is why recursive code is easier to reason about than a loop even when it's harder to write — the correctness argument comes with the structure.

## Weak induction
<!-- bite: 5418f56d-3c58-471b-8fb0-708b1d7bcfb9 -->

**To prove $P(n)$ for all $n \geq n_0$:**

1. **Base case:** prove $P(n_0)$
2. **Inductive step:** assume $P(k)$ (the *inductive hypothesis*), prove $P(k+1)$

> **Claim:** $1 + 2 + \cdots + n = \dfrac{n(n+1)}{2}$
>
> **Base ($n=1$):** LHS $=1$, RHS $=\frac{1\cdot2}{2}=1$. ✓
>
> **Step:** assume it holds for $k$. Then
> $$\underbrace{1+\cdots+k}_{\text{by hypothesis}} + (k+1) = \frac{k(k+1)}{2} + (k+1) = \frac{(k+1)(k+2)}{2}$$
> which is the formula at $k+1$. $\blacksquare$

**Two things people get wrong:**

**Assuming $P(k)$ is not circular.** You're proving the *implication* $P(k) \to P(k+1)$, and inside an implication you assume the antecedent. You are not assuming what you're proving.

**The base case is not a formality.** Without it the chain has nothing to start from — and you can "prove" false statements. *"All horses are the same colour"* is the classic fallacious induction, and it fails precisely at the step from one horse to two.

## Seeing why the sum formula is true
<!-- bite: d215394b-0859-45ce-b4ff-7eb022fe3097 -->

![Why 1 + 2 + … + n = n(n + 1)/2, for n = 4. The blue staircase has 1 + 2 + 3 + 4 = 10 squares. A second, orange copy turned upside down fills a 4 by 5 rectangle of 20 squares, so one staircase is half of it: 4 × 5 / 2 = 10](../images/sweep-induction-staircase.svg)

The blue staircase is $1 + 2 + 3 + 4$. A second copy (orange), turned upside down, fits on top and makes a $4 \times 5$ rectangle. So one staircase is half the rectangle: $\frac{4 \times 5}{2} = 10$. The same picture works for any $n$, which is what $\frac{n(n+1)}{2}$ says; the induction proof checks it step by step.

## Worked example 1: a sum with more algebra in the step
<!-- bite: ced45702-fd0e-499e-b01f-e5af97e12bdc -->

Prove that, for every natural number $n$,

$$1 \times 2 + 2 \times 3 + 3 \times 4 + \dots + n(n + 1) = \frac{n(n + 1)(n + 2)}{3}$$

Call the left side $S_n$. Every induction proof has the same three parts, so write them as headings in your answer.

**Base case,** $n = 1$. The left side is $1 \times 2 = 2$. The right side is $\frac{1 \times 2 \times 3}{3} = 2$. They are equal ✓.

**Assume** it is true for $n = k$:

$$S_k = \frac{k(k + 1)(k + 2)}{3}$$

**Show it for $n = k + 1$.** What we want: $S_{k+1} = ?$, and it should come out as $\frac{(k + 1)(k + 2)(k + 3)}{3}$. The new sum is the old sum plus one more term. The next term is $n(n + 1)$ with $n = k + 1$, which is $(k + 1)(k + 2)$:

$$\begin{aligned}
S_{k+1} &= S_k + (k + 1)(k + 2) &&\text{put in what we assumed} \\
&= \frac{k(k + 1)(k + 2)}{3} + (k + 1)(k + 2) &&\text{write the second term over 3} \\
&= \frac{k(k + 1)(k + 2)}{3} + \frac{3(k + 1)(k + 2)}{3} &&\text{add the two fractions} \\
&= \frac{k(k + 1)(k + 2) + 3(k + 1)(k + 2)}{3} &&\text{take out the common factor} \\
&= \frac{(k + 1)(k + 2)(k + 3)}{3}
\end{aligned}$$

That is the formula with $k + 1$ in place of $n$. **Conclusion:** it is true for 1, and true for $k + 1$ whenever it is true for $k$, so it is true for every natural number $n$. $\blacksquare$

**The trick to remember:** don't multiply the brackets out. Look for the factor both parts share, and take it out.

![The sums 1×2 + 2×3 + … + n(n+1) for n = 1 to 5 as bars of height 2, 8, 20, 40 and 70. Each bar is the one before plus one more term, and the formula n(n+1)(n+2)/3 gives the same heights](../images/ind-ex1-sums.svg)

## Worked example 2: a divisibility proof
<!-- bite: 728623c7-df02-41fe-82ba-38efe3fdf048 -->

Prove that $5^n - 1$ can be divided by 4, with no remainder, for every natural number $n$.

"Can be divided by 4" means "is 4 times a whole number". So write that as an equation, with a letter for the whole number.

**Base case,** $n = 1$: $5^1 - 1 = 4 = 4 \times 1$ ✓.

**Assume** it is true for $n = k$. So $5^k - 1 = 4m$ for some whole number $m$. Add 1 to both sides, so that $5^k$ stands alone: $5^k = 4m + 1$.

**Show it for $n = k + 1$.** What we want: $5^{k+1} - 1 = ?$, written as 4 times a whole number.

$$\begin{aligned}
5^{k+1} - 1 &= 5 \times 5^k - 1 &&\text{use what we assumed} \\
&= 5(4m + 1) - 1 &&\text{open the bracket} \\
&= 20m + 5 - 1 &&\text{subtract} \\
&= 20m + 4 &&\text{take out 4} \\
&= 4(5m + 1)
\end{aligned}$$

$5m + 1$ is a whole number, so $5^{k+1} - 1$ is 4 times a whole number. **Conclusion:** true for every natural number $n$. $\blacksquare$

**The trick to remember:** split $5^{k+1}$ into $5 \times 5^k$, so that the thing you assumed appears.

![5^n − 1 for n = 1 to 4: 4 = 4×1, 24 = 4×6, 124 = 4×31 and 624 = 4×156. Every one is 4 times a whole number](../images/ind-ex2-fives.svg)

## Worked example 3: an inequality that starts late
<!-- bite: ac515bfd-ce12-4b6c-be17-02f411d5a322 -->

Prove that $n! > 2^n$ for every whole number $n \ge 4$. ($n!$, "n factorial", is $1 \times 2 \times \dots \times n$.)

Try small numbers first: $1! = 1 < 2$, $2! = 2 < 4$, $3! = 6 < 8$. So it is false for 1, 2 and 3. That is fine: induction can start at any number, and here **the base case is $n = 4$**.

**Base case,** $n = 4$: $4! = 24$ and $2^4 = 16$, and $24 > 16$ ✓.

**Assume** it is true for $n = k$, where $k \ge 4$: $k! > 2^k$.

**Show it for $n = k + 1$.** What we want: $(k + 1)! = ?$, shown to be bigger than $2^{k+1}$. With an inequality you don't need to land on an equals sign. You need a chain of steps, each one "is bigger than", that goes from the left side to the right side.

$$\begin{aligned}
(k + 1)! &= (k + 1) \times k! &&\text{use what we assumed} \\
&> (k + 1) \times 2^k &&\text{make the first factor smaller: 2 in place of k + 1} \\
&> 2 \times 2^k &&\text{multiply the powers of 2} \\
&= 2^{k+1}
\end{aligned}$$

Line 2 to line 3 is allowed because $k + 1 > 2$ when $k \ge 4$, so the right side only got smaller.

**Conclusion:** true for 4, and true for $k + 1$ whenever true for $k$, so true for every $n \ge 4$. $\blacksquare$

**The trick to remember:** in an inequality proof, each line may make the right side smaller (or the left side bigger) and still keep the $>$. Say why each time.

![n! and 2^n side by side for n = 1 to 6. 2^n is bigger for n = 1, 2 and 3; from n = 4 on n! is bigger: 24 against 16, 120 against 32, 720 against 64](../images/ind-ex3-factorial.svg)

## Strong induction
<!-- bite: 7fb2d43e-cb75-45c5-a42f-a95c0acb5e6c -->

Assume $P(j)$ for **all** $j \leq k$, not just $P(k)$.

**Use it when the step needs to reach further back than one.**

> **Claim:** Every integer $n \geq 2$ has a prime factorisation.
>
> **Step:** let $n > 2$. If $n$ is prime, done. Otherwise $n = ab$ with $1 < a, b < n$. **By strong induction both $a$ and $b$ factorise** — and note that $a$ and $b$ could be anywhere below $n$, so weak induction's single-step hypothesis wouldn't reach them. Multiply the factorisations. $\blacksquare$

**Weak and strong induction are logically equivalent** — each proves the other. **Strong is just more convenient**, and it's the natural fit for divide-and-conquer, where a problem of size $n$ becomes subproblems of size $n/2$.

## Structural induction
<!-- bite: 439533fe-ad77-427e-92ba-8eddb22787a6 -->

**The version that matters most in computing.** Induct over the *structure* of a recursively-defined object rather than over a number.

**A binary tree is either** empty, **or** a node with a left and right subtree. So:

- **Base:** prove $P(\text{empty})$
- **Step:** assume $P(L)$ and $P(R)$, prove $P(\text{node}(L, R))$

> **Claim:** a binary tree with $n$ nodes has $n+1$ null links.
>
> **Base:** empty tree — 0 nodes, 1 null link. ✓
>
> **Step:** a node with subtrees of $n_L$ and $n_R$ nodes has $n_L + n_R + 1$ nodes, and by hypothesis $(n_L+1) + (n_R+1) = n_L+n_R+2$ null links, which is (nodes) + 1. ✓ $\blacksquare$

**This is the workhorse for anything tree-shaped**, which is most of computing: ASTs, JSON, file systems, expression evaluation, [[compilers/04-asts-and-semantic-analysis|semantic analysis]], and type-soundness proofs.

**It works because algebraic data types are recursively defined**, and it's why [[languages/03-rust/06-structs-enums-and-pattern-matching|pattern matching]] on an enum feels like doing a proof: each arm is a case, and exhaustiveness checking is the compiler verifying you covered every constructor.

## Recurrence relations
<!-- bite: 835d973d-b2b6-4d35-b50f-1ffa59d10758 -->

A sequence defined in terms of earlier terms.

$$T(n) = 2T(n/2) + n, \qquad T(1) = 1$$

**That's merge sort**: split into two halves, recurse, merge in linear time. **Solving the recurrence gives you the complexity.**

### The Master Theorem

For $T(n) = a\,T(n/b) + f(n)$ — the shape of every divide-and-conquer algorithm:

| Case | Condition | Result |
|---|---|---|
| 1 | $f(n) = O(n^{\log_b a - \epsilon})$ | $T(n) = \Theta(n^{\log_b a})$ |
| 2 | $f(n) = \Theta(n^{\log_b a})$ | $T(n) = \Theta(n^{\log_b a}\log n)$ |
| 3 | $f(n) = \Omega(n^{\log_b a + \epsilon})$, regular | $T(n) = \Theta(f(n))$ |

**The intuition, which is more useful than the cases:** compare the work at the leaves ($n^{\log_b a}$) against the work at the root ($f(n)$). **Whichever dominates, wins**; if they're balanced, you pay a $\log n$ factor for the balance.

**Worked examples worth recognising instantly:**

| Recurrence | Solution | Algorithm |
|---|---|---|
| $T(n)=2T(n/2)+n$ | $\Theta(n\log n)$ | merge sort |
| $T(n)=2T(n/2)+1$ | $\Theta(n)$ | tree traversal |
| $T(n)=T(n/2)+1$ | $\Theta(\log n)$ | binary search |
| $T(n)=T(n-1)+n$ | $\Theta(n^2)$ | worst-case quicksort |
| $T(n)=2T(n-1)+1$ | $\Theta(2^n)$ | towers of Hanoi |

> **The two rows to compare are rows 1 and 2.** Same recursion, different combine cost, and the whole difference between $\Theta(n)$ and $\Theta(n\log n)$ comes from whether merging costs linear time. **That's the kind of thing you can't see by staring at code and can see immediately from the recurrence.** → [[dsa/03-algorithms/05-sorting/index|Sorting]]

**The Master Theorem doesn't cover everything** — unequal splits, non-polynomial $f$. Then use the **recursion tree method** (draw the levels, sum the work per level) or **substitution** (guess, verify by induction). The recursion tree is the most intuitive and is usually enough.

## Seeing the merge sort recurrence
<!-- bite: 30add14c-93ec-42a1-ae95-0110f75bf1cf -->

![The merge sort recurrence T(n) = 2T(n/2) + n drawn as a tree for n = 8. Each level splits every piece in two, and the merging on each level costs 8 in total: 8, 4 + 4, 2 + 2 + 2 + 2. There are log₂ 8 = 3 levels of merging, so the work is 8 × 3 = 24, which is n log₂ n](../images/sweep-induction-merge-tree.svg)

Each row splits every piece in two, which is the $2T(n/2)$ part. Merging on each row costs $n$ in total, which is the $+\,n$ part. For $n = 8$ there are $\log_2 8 = 3$ rows of merging, each costing 8, so the total is $8 \times 3 = 24 = n \log_2 n$.

## Recursion in practice
<!-- bite: 2393b7ef-e78e-4b90-a8d5-0503bdc7e2ad -->

**Where the maths meets the machine.**

**Every recursive call costs a stack frame.** Deep recursion overflows the stack — a hard limit around a few thousand frames in Python, more in C but still finite. → [[os/02-processes-and-threads|Processes and Threads]]

**Tail calls can be optimised away.** If the recursive call is the *last* operation, the frame can be reused, turning recursion into iteration. **Guaranteed in Scheme and functional languages, not guaranteed in C/C++, and absent in Python and the JVM by design.** Don't rely on it unless your language promises it. → [[compilers/07-optimisation|Optimisation]]

**Naive recursion can be exponentially wasteful.** Fibonacci recomputes the same subproblems:

$$T(n) = T(n-1) + T(n-2) + 1 \quad\Rightarrow\quad \Theta(\phi^n)$$

**Memoisation collapses it to $\Theta(n)$** by ensuring each subproblem is solved once. **That observation is the whole of dynamic programming** — overlapping subproblems plus optimal substructure. → [[dsa/04-patterns/15-dynamic-programming|Dynamic Programming]]

**Any recursion can be made iterative** with an explicit stack. Sometimes clearer, sometimes much worse. Use recursion when the *data* is recursive.

## Seeing naive recursion repeat itself
<!-- bite: 2214fb96-891e-4abd-9601-97eb760f0ab8 -->

![Naive recursion repeats work. The call tree for fib(5) has 15 calls: fib(3) is computed twice and fib(2) three times (orange). Memoisation keeps each answer the first time, so only the 6 different calls fib(0) to fib(5) are needed](../images/sweep-induction-fib-tree.svg)

Every box is one call. The orange ones are repeats: $f(3)$ is worked out twice and $f(2)$ three times, all from scratch. That is 15 calls to get $f(5)$. Memoisation saves each answer the first time, so only the 6 different calls $f(0)$ to $f(5)$ are ever computed.

## Well-founded recursion
<!-- bite: c90d3c73-ff9f-43a2-b58a-0ba45c440c97 -->

**Why does recursion terminate?** Because each call is on something "smaller", and you can't descend forever.

**Formally:** the recursion must be on a **well-founded** partial order — one with no infinite descending chains. $\mathbb{N}$ under $<$ is well-founded; $\mathbb{Z}$ is not, and $\mathbb{R}$ under $<$ on $[0,1]$ is not (you can always halve).

**Induction past the whole numbers.** Well-founded orders can be longer than $\mathbb{N}$: after all the whole numbers comes a first "infinite number", $\omega$, and induction keeps working along it. That is **transfinite induction** → [[mathematics/02-discrete-math/12-ordinals-and-transfinite-induction|Ordinals and Transfinite Induction]].

**The practical rule:** identify what decreases and what its floor is. If you can't name it, you may not have termination — **the same variant argument as a loop**, because it's the same argument. → [[mathematics/02-discrete-math/03-proof-techniques|Proof Techniques]]

**And this is why total-functional languages (Coq, Agda, Lean) reject recursion they can't prove terminating.** They must — a non-terminating function would let you "prove" anything, since an infinite loop inhabits every type. It's the Curry–Howard correspondence enforcing itself.

## Where induction shows up
<!-- bite: cde11807-c3f8-41eb-8106-430171d6416c -->

**Loop invariants** — induction on iterations. → [[mathematics/02-discrete-math/03-proof-techniques|Proof Techniques]]

**Algorithm correctness** — every divide-and-conquer proof is strong induction.

**Type soundness** — "well-typed programs don't go wrong" is proved by structural induction on typing derivations. → [[compilers/05-type-systems-and-checking|Type Systems]]

**Compiler correctness** — induction over the AST.

**Protocol safety** — "this invariant holds in every reachable state" is induction over execution steps. **This is precisely what TLA+ checks**, and what Raft's safety proof does. → [[architecture/04-distributed-systems/08-raft-in-depth|Raft]]

**Recursive data structures** — trees, lists, grammars, JSON. Define recursively, prove structurally.

## Check your understanding: worked problems
<!-- bite: b32a8b65-193b-47bd-9e37-ab9cf32f94b2 -->

Try each one on paper before you open the answer.

1. <!-- q: gap id="5d1e7a03" answers="6m + 1|6m+1" -->
   You are proving that $6^n - 1$ can be divided by 5. You assumed $6^k = 5m + 1$. Finish the step: $6^{k+1} - 1 = 6(5m + 1) - 1 = 30m + 5 = 5(\,$___$\,)$.

   <details><summary>Answer</summary>

   $6m + 1$. Open the bracket: $30m + 6 - 1 = 30m + 5$. Take out 5: $5(6m + 1)$. That is 5 times a whole number.

   </details>

2. <!-- q: exact id="a83c4f61" answer="5" -->
   The statement $2^n > n^2$ is true from some whole number onwards, and stays true. What is the smallest whole number you can use as the base case?

   <details><summary>Answer</summary>

   5. Check: $n = 1$: $2 > 1$ is true, but $n = 2$: $4 > 4$ is false, $n = 3$: $8 > 9$ is false, $n = 4$: $16 > 16$ is false. $n = 5$: $32 > 25$ is true, and it stays true. The base case must be where the chain starts and never breaks, so 5.

   </details>

3. <!-- q: exact id="0c9be2d4" answer="7" -->
   The statement $n! > 3^n$ is true from some whole number onwards. What is the smallest base case?

   <details><summary>Answer</summary>

   7. $6! = 720$ and $3^6 = 729$, so 6 fails just barely. $7! = 5040$ and $3^7 = 2187$, so 7 works. In the step you'd use $k + 1 > 3$.

   </details>

4. <!-- q: open id="e2f7b950" -->
   Prove by induction that $1 + 2 + 4 + \dots + 2^{n-1} = 2^n - 1$ for every natural number $n$.

   <details><summary>Answer</summary>

   **Base case,** $n = 1$: the left side is $1$, the right side is $2^1 - 1 = 1$ ✓.

   **Assume** $1 + 2 + \dots + 2^{k-1} = 2^k - 1$.

   **Show it for $k + 1$.** Add the next term, $2^k$:

   $$\begin{aligned}
   1 + 2 + \dots + 2^{k-1} + 2^k &= (2^k - 1) + 2^k &&\text{add the two equal powers of 2} \\
   &= 2 \times 2^k - 1 &&\text{multiply the powers of 2} \\
   &= 2^{k+1} - 1
   \end{aligned}$$

   That is the formula for $k + 1$, so it is true for every $n$.

   </details>

5. <!-- q: open id="71b6c3e8" -->
   In an inequality proof, a student writes "$(k + 1) \times 2^k > 2 \times 2^k$" with no reason. What reason must be given, and when would the line be false?

   <details><summary>Answer</summary>

   It needs $k + 1 > 2$, which is true when $k > 1$. Say it, and say why it holds (here because the base case is at least 2). For $k = 1$ the two sides are equal, so the line would be false.

   </details>

---

## Related
<!-- bite: 6b82113d-ce55-48a7-8908-bf581146b1b3 -->
- [[mathematics/02-discrete-math/03-proof-techniques|Proof Techniques]] — the other methods
- [[dsa/04-patterns/15-dynamic-programming|Dynamic Programming]] — recursion plus memoisation
- [[01-growth-and-asymptotic-notation|Algorithms]] — where these complexities land
- [[mathematics/02-discrete-math/index|Discrete maths map]]

## About this lesson
<!-- bite: 9c24a947-db94-4e89-a0f9-2553800bf4f4 -->

**Level:** Intermediate. **Covers:** Two faces of one idea, and the single most important technique in this track for a programmer.
