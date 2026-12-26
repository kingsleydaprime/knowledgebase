---
id: b784f8ba-d554-4c39-bd5a-a9598b741b55
---

# Ordinals and Transfinite Induction

**Transfinite induction is induction that keeps going after all the whole numbers, along the ordinals: numbers that count positions, even infinitely far along.**

## Before you start
<!-- bite: ad6829e7-9746-4d52-9270-1a898c090c37 -->

- You can write a proof by induction: base case, assume for $k$, show for $k + 1$ → [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]].
- You know what a set is, and have met the idea of building numbers from sets → [[mathematics/02-discrete-math/11-axiomatic-set-theory|Axiomatic Set Theory]].

**What you will be able to do after this lesson:**

1. Say what an ordinal is, and what $\omega$ and $\omega + 1$ are.
2. Tell a successor from a limit.
3. Work out small sums of ordinals, and show that $1 + \omega$ and $\omega + 1$ are different.
4. Write a proof by transfinite induction with its three cases.

## What an ordinal is
<!-- bite: ac647190-d29e-4bcd-a3d7-8240c0c9a3bf -->

Ordinary induction knocks down a row of dominoes: 0, 1, 2, 3, and so on for ever. But what if, after that whole endless row, there is **another** domino? Can induction reach it?

> **An ordinal is a number that says a position in a line: first, second, third, and on past all the whole numbers.**

The whole numbers $0, 1, 2, 3, \dots$ are the first ordinals. After **all** of them comes the first infinite ordinal. It is called **omega**, written $\omega$. Then comes $\omega + 1$, $\omega + 2$, and so on. After all of those comes $\omega + \omega$, which is written $\omega \cdot 2$.

## Think of it like this
<!-- bite: fe9e8eeb-6201-4bca-bdea-e9bcc1f4e4cb -->

Picture a queue at a bank that never ends: person 0, person 1, person 2, and on for ever. Now a manager walks in and stands **behind the whole queue**. Nobody is just in front of her: whoever you pick, there are more people after them. But she still has a place. Her place is $\omega$.

If her assistant stands behind her, his place is $\omega + 1$. He *does* have someone just in front of him: the manager.

![A line of marks for 0, 1, 2, 3, … getting closer and closer together until they reach ω; then ω+1, ω+2, … squeeze together until they reach ω·2](../images/ord-ladder.svg)

## Successors and limits
<!-- bite: d50fac44-0f6e-42f8-b23d-ef68777a784b -->

Every ordinal is one of three kinds:

1. **Zero**, $0$: the start.
2. **A successor**: the ordinal just after another one. $5 = 4 + 1$, and $\omega + 3 = (\omega + 2) + 1$.
3. **A limit**: not zero, and not just after anything. It comes after a whole endless run with no last member. $\omega$ is a limit, and so is $\omega \cdot 2$.

> **A limit ordinal is an ordinal that is not zero and has no ordinal just before it.**

This split into three kinds is the heart of the lesson. Ordinary induction has two cases (zero and "plus one"). Transfinite induction has three, because limits exist.

## Why you can't fall for ever
<!-- bite: e9f288e4-4816-405f-9af7-741e579d2bff -->

Ordinals have one property that makes them safe for proofs:

> **The ordinals are well-ordered: any collection of them has a smallest member.**

It means that every countdown ends. Start at any ordinal and keep stepping down. Each step goes to a smaller ordinal. You can never step down for ever. This is the "no infinite descending chain" idea from [[mathematics/02-discrete-math/05-induction-and-recursion|well-founded recursion]], stretched past the whole numbers.

## Worked example 1: a countdown from ω·2
<!-- bite: 8858ce8f-5274-4bc2-abca-e7b6bdfdc467 -->

Start at $\omega \cdot 2$ and count down. At a successor, step down by one. At a limit there is no "one less", so **you choose** any smaller ordinal to jump to. Say you choose $\omega + 3$ at $\omega \cdot 2$, and $4$ at $\omega$. How many steps until you reach 0?

What we want: $\text{steps} = ?$ Write the countdown out:

$$\omega \cdot 2 \to \omega + 3 \to \omega + 2 \to \omega + 1 \to \omega \to 4 \to 3 \to 2 \to 1 \to 0$$

Count the arrows: 9 steps.

Now be greedy: start at $\omega + 2$, and choose one million at $\omega$:

$$\omega + 2 \to \omega + 1 \to \omega \to 1{,}000{,}000 \to \dots \to 0$$

That is $2 + 1 + 1{,}000{,}000 = 1{,}000{,}003$ steps. Huge, but **it still ends**. Whatever you choose, you only get finitely many steps. That is what "well-ordered" promises.

![A countdown in 9 steps: ω·2, then you pick ω+3, then ω+2, ω+1, ω, then you pick 4, then 3, 2, 1, 0. The two limits are green](../images/ord-countdown.svg)

## Transfinite recursion: defining along the ordinals
<!-- bite: f857d80f-25f9-4a50-a9ff-1c72fff851d8 -->

> **Transfinite recursion defines something for every ordinal by saying what it is at zero, at each successor, and at each limit.**

**Ordinal addition** is defined this way. To find $\alpha + \beta$ (Greek letters are used for ordinals):

1. **Zero:** $\alpha + 0 = \alpha$.
2. **Successor:** $\alpha + (\beta + 1) = (\alpha + \beta) + 1$.
3. **Limit:** $\alpha + \lambda$ is the first ordinal that comes after every $\alpha + \beta$ with $\beta < \lambda$.

The limit rule says: work out all the values on the way up, and take the first place above them all. That place is called their **supremum**, written $\sup$.

## Worked example 2: 1 + ω is not ω + 1
<!-- bite: a28e45d5-f942-445e-858f-24bb77336e96 -->

Work out $1 + \omega$ and $\omega + 1$ with the rules. What we want: $1 + \omega = ?$ and $\omega + 1 = ?$

**$1 + \omega$.** $\omega$ is a limit, so use rule 3:

$$\begin{aligned}
1 + \omega &= \sup\{1 + n : n \text{ a whole number}\} &&\text{work out each value 1 + n} \\
&= \sup\{1, 2, 3, \dots\} &&\text{the first place after every whole number} \\
&= \omega
\end{aligned}$$

So $1 + \omega = \omega$.

**$\omega + 1$.** $1 = 0 + 1$ is a successor, so use rule 2, then rule 1:

$$\begin{aligned}
\omega + 1 &= (\omega + 0) + 1 &&\text{use rule 1} \\
&= \omega + 1
\end{aligned}$$

That is the place just after $\omega$, which is bigger than $\omega$.

**So order matters.** In the bank queue: one person joining at the **front** of an endless queue just makes another endless queue, $\omega$. One person joining at the **back** stands behind everyone: $\omega + 1$. Ordinary addition doesn't care about order; ordinal addition does.

## Transfinite induction
<!-- bite: d45937bb-d9c0-4dcc-8b79-4bb0da55180e -->

> **Transfinite induction: to prove a statement $P(\alpha)$ for every ordinal $\alpha$, prove it for 0, prove that $P(\beta)$ gives $P(\beta + 1)$, and prove that if $P$ holds for every ordinal below a limit $\lambda$, it holds for $\lambda$.**

The three cases, side by side with ordinary induction:

| Case | Ordinary induction | Transfinite induction |
|---|---|---|
| Start | prove $P(0)$ | prove $P(0)$ |
| Step | $P(k) \Rightarrow P(k + 1)$ | $P(\beta) \Rightarrow P(\beta + 1)$ |
| Limit | (none) | $P(\beta)$ for all $\beta < \lambda$ $\Rightarrow P(\lambda)$ |

**Why it works.** Suppose some ordinal made $P$ false. Because the ordinals are well-ordered, there would be a **smallest** such ordinal. It can't be 0 (case 1). It can't be a successor (case 2 would make it true). It can't be a limit (case 3 would make it true). So no such ordinal exists.

## Worked example 3: a proof by transfinite induction
<!-- bite: 4863ca0e-cf5b-4e00-bf4e-fb52394ab5b0 -->

Prove that $0 + \alpha = \alpha$ for every ordinal $\alpha$. What we want: $0 + \alpha = ?$, shown to be $\alpha$ in each of the three cases.

This looks obvious, but remember: $1 + \omega = \omega$ while $\omega + 1 \neq \omega$, so ordinal sums need proof.

**Case 1, zero.**

$$\begin{aligned}
0 + 0 &= 0 &&\text{rule 1, with } \alpha = 0
\end{aligned}$$

✓

**Case 2, successor.** Assume $0 + \beta = \beta$. Show $0 + (\beta + 1) = \beta + 1$:

$$\begin{aligned}
0 + (\beta + 1) &= (0 + \beta) + 1 &&\text{use what we assumed} \\
&= \beta + 1
\end{aligned}$$

✓

**Case 3, limit.** Let $\lambda$ be a limit, and assume $0 + \beta = \beta$ for every $\beta < \lambda$:

$$\begin{aligned}
0 + \lambda &= \sup\{0 + \beta : \beta < \lambda\} &&\text{use what we assumed} \\
&= \sup\{\beta : \beta < \lambda\} &&\text{the first place above all of them} \\
&= \lambda
\end{aligned}$$

✓

**Conclusion:** all three cases hold, so $0 + \alpha = \alpha$ for every ordinal. $\blacksquare$

## Where it is used
<!-- bite: 1793f520-4dc7-4854-b4e4-1a7ede1f010c -->

- **Programs that must stop.** To prove a loop ends, you show that some quantity goes down each time. Sometimes a whole number isn't enough, for example when one step can reset a counter to any size. Then the quantity is an ordinal like $\omega \cdot 2$, and worked example 1 is the argument. Proof tools such as Lean and Coq do this.
- **Building things in stages.** Some sets in mathematics can only be built by adding to them at every ordinal, taking everything so far at each limit.
- **Set theory itself.** Every well-ordered set has the same shape as exactly one ordinal, so ordinals measure "how long" an ordering is.

## Common pitfalls and traps
<!-- bite: a2752111-2812-4d10-9cb7-1ce005f133ed -->

1. **Forgetting the limit case.** Zero and "plus one" only reach the whole numbers. Without case 3 the proof never gets to $\omega$.
2. **Treating $\omega$ as a very big whole number.** It isn't one. There is no $\omega - 1$.
3. **Assuming addition can swap.** $1 + \omega = \omega$, but $\omega + 1 > \omega$.
4. **Thinking a countdown from an infinite ordinal can go on for ever.** It can be as long as you like, but it always ends.

## Check your understanding
<!-- bite: 8553f214-7f8e-4ccd-8157-615a015238c1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4c7a2e91" -->
   Which of these is a limit ordinal?

   - [ ] $7$
   - [ ] $\omega + 1$
   - [x] $\omega \cdot 2$
   - [ ] $0$

   <details><summary>Answer</summary>

   $\omega \cdot 2$. It has no ordinal just before it: $\omega + n$ for every whole number $n$ comes before it, and none is last. 7 and $\omega + 1$ are successors, and 0 is its own case.

   </details>

2. <!-- q: exact id="b3f60d18" answer="9" -->
   Count down from $\omega \cdot 2$. At a successor step down by one. At $\omega \cdot 2$ you choose $\omega + 4$, and at $\omega$ you choose $3$. How many steps to reach 0?

   <details><summary>Answer</summary>

   9. $\omega \cdot 2 \to \omega + 4$ (1 step), then 4 steps down to $\omega$, then $\omega \to 3$ (1 step), then 3 steps to 0. $1 + 4 + 1 + 3 = 9$.

   </details>

3. <!-- q: exact id="e81c5a47" answer="1000003" accept="1,000,003" -->
   Count down from $\omega + 2$, choosing one million at $\omega$. How many steps to reach 0?

   <details><summary>Answer</summary>

   1,000,003. Two steps to $\omega$, one jump to 1,000,000, then 1,000,000 steps to 0.

   </details>

4. <!-- q: exact id="2d9b7f35" answer="2" -->
   Count down from $\omega \cdot 2$, choosing $\omega$ itself at $\omega \cdot 2$ and $0$ at $\omega$. How many steps?

   <details><summary>Answer</summary>

   2. $\omega \cdot 2 \to \omega \to 0$. The choice at a limit can be any smaller ordinal, even a limit or 0.

   </details>

5. <!-- q: open id="6f0e3b2c" -->
   Use the rules of ordinal addition to work out $5 + \omega$. Is it equal to $\omega + 5$?

   <details><summary>Answer</summary>

   $\omega$ is a limit, so $5 + \omega = \sup\{5 + n\} = \sup\{5, 6, 7, \dots\} = \omega$. But $\omega + 5$ is five places after $\omega$, which is bigger. So they are not equal.

   </details>

6. <!-- q: open id="a5d28c64" -->
   Why does a proof by transfinite induction need three cases, when ordinary induction needs two?

   <details><summary>Answer</summary>

   Because some ordinals, the limits such as $\omega$, are not "one more" than anything. The "plus one" step can never reach them, so there must be a separate case that says: if it holds for everything below the limit, it holds at the limit.

   </details>

## Before moving on
<!-- bite: 8404d394-db32-4838-8dee-36085aab8021 -->

You're ready when you can, with the lesson closed: say what $\omega$ is with the bank queue; sort 0, 5, $\omega$, $\omega + 1$ and $\omega \cdot 2$ into zero, successors and limits; show that $1 + \omega \neq \omega + 1$; and write the three cases of a transfinite induction proof.

**Recap:**

1. Ordinals count positions, and keep going past all the whole numbers: $\omega$, $\omega + 1$, …, $\omega \cdot 2$.
2. Every ordinal is zero, a successor or a limit.
3. They are well-ordered, so every countdown ends.
4. Transfinite recursion and induction each have three cases: zero, successor, limit.

**Next:** [[mathematics/02-discrete-math/06-combinatorics-and-counting|Combinatorics and Counting]] — back to finite things, and how to count them without listing them.

## Related
<!-- bite: a3ea8f6a-012c-444a-99b6-bec72958b64e -->

- [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]] — the finite version
- [[mathematics/02-discrete-math/11-axiomatic-set-theory|Axiomatic Set Theory]] — where the counting numbers are built from sets
- [[theory-of-computation/index|Theory of Computation]] — proving that programs stop
- [[mathematics/02-discrete-math/index|Discrete maths map]]

## About this lesson
<!-- bite: d0584cc4-b4f8-405f-81e1-d516b7108f0e -->

**Level:** Intermediate. **Covers:** ordinals, successors and limits, well-ordering, ordinal addition by transfinite recursion, and transfinite induction. Written for the GEG 115 topic "Transfinite induction and recursion". **Sources:** Halmos, *Naive Set Theory*, sections 17–21; Enderton, *Elements of Set Theory*, chapter 8.
