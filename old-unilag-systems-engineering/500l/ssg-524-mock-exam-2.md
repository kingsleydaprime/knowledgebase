---
id: cdba1c3a-2f7a-4ce9-a3ad-fbbba4fffc29
kind: exam
minutes: 120
choose: 4
---

# SSG 524 Mock Exam 2

A loan office, a cook in a sentence and an okada that delivers a parcel. This paper covers resolution, Lisp, both kinds of chaining, grammars, building an expert system, and planning. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show every step of a proof or a trace, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Prove it by contradiction
<!-- q: open id="676a5b3c" marks="8" -->

We know: (1) if the light is on, the fridge works; (2) if the fridge works, the milk is fresh; (3) the light is on. Let $P$, $Q$ and $R$ stand for "light on", "fridge works" and "milk fresh". Write the knowledge as clauses, and use resolution to prove $R$. Draw the resolution tree. (8 marks)

<details><summary>Solution</summary>

**Clauses.** An "if" becomes an "or": $P \to Q$ is the same as $\neg P \vee Q$.

1. $\{\neg P, Q\}$
2. $\{\neg Q, R\}$
3. $\{P\}$

These earn (2 marks). To prove $R$, add its opposite: 4. $\{\neg R\}$ (1 mark).

**Resolve.** Take two clauses with opposite literals, drop the pair, and join what is left:

- 2 with 4: $\neg Q$ is left, so $\{\neg Q\}$ (1 mark).
- 1 with $\{\neg Q\}$: $\neg P$ is left, so $\{\neg P\}$ (1 mark).
- 3 with $\{\neg P\}$: nothing is left, so $\{\}$ (1 mark).

The empty clause is a contradiction. So $\neg R$ can't be true, and **$R$ is proved** (1 mark).

![A resolution tree. Not Q or R with not R gives not Q. That with not P or Q gives not P. That with P gives the empty clause](../../artificial-intelligence/images/ssg524-m2-resolution.svg)

**What to check in your drawing** (1 mark): every new clause has exactly two parents, and the tree ends in the empty clause.

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge|Reasoning with Knowledge]].

</details>

### (b) Two important words
<!-- q: open id="e429434c" marks="4" -->

What does it mean to say that a knowledge base **entails** a sentence? What does it mean to say that an inference rule is **sound**? (4 marks)

<details><summary>Solution</summary>

- A knowledge base **entails** a sentence when the sentence is true in **every** world where the whole knowledge base is true (2 marks).
- A rule is **sound** when it never takes you from true sentences to a false one (2 marks).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge|Reasoning with Knowledge]].

</details>

### (c) A tempting mistake
<!-- q: open id="70675eb0" marks="3" -->

"If it rains, the road floods. The road is flooded. So it rained." Is this modus ponens? Is it correct? (3 marks)

<details><summary>Solution</summary>

**No.** Modus ponens goes from $P$ and $P \to Q$ to $Q$ (1 mark). This one goes backwards, from $Q$ to $P$ (1 mark). It is wrong, because a burst pipe can flood the road with no rain (1 mark).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge|Reasoning with Knowledge]].

</details>

## Question 2

### (a) What does Lisp print?
<!-- q: open id="4e78afc4" marks="5" -->

Give the value of each: (i) `(car '(yam egg oil))`, (ii) `(cdr '(yam egg oil))`, (iii) `(cons 'salt '(egg oil))`, (iv) `(car (cdr '(yam egg oil)))`, (v) `(null '())`. (5 marks)

<details><summary>Solution</summary>

1. (i) `yam`: the first item (1 mark).
2. (ii) `(egg oil)`: all the rest, still a list (1 mark).
3. (iii) `(salt egg oil)`: salt goes to the front (1 mark).
4. (iv) `egg`: first `cdr` gives `(egg oil)`, then `car` takes its first item (1 mark).
5. (v) `t`, which means true: the list is empty (1 mark).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/07-lisp|Lisp]].

</details>

### (b) Trace the sum
<!-- q: open id="f8dc9ab8" marks="6" -->

Here is a function:

```lisp
(defun my-sum (xs)
  (if (null xs)
      0
      (+ (car xs) (my-sum (cdr xs)))))
```

Trace `(my-sum '(4 7 2))` step by step, going down and coming back up. (6 marks)

<details><summary>Solution</summary>

**Going down** (3 marks). **What we want:** `(my-sum '(4 7 2))` $= ?$

1. `(my-sum '(4 7 2))` is 4 + `(my-sum '(7 2))`
2. `(my-sum '(7 2))` is 7 + `(my-sum '(2))`
3. `(my-sum '(2))` is 2 + `(my-sum '())`
4. `(my-sum '())` is **0**, because the list is empty

**Coming back up** (3 marks):

$$\begin{aligned}
\text{my-sum} &= \text{first} + \text{sum of the rest} &&\text{put the values in} \\
\text{my-sum} &= 4 + (7 + (2 + 0)) &&\text{add the inside bracket} \\
\text{my-sum} &= 4 + (7 + 2) &&\text{add in the bracket} \\
\text{my-sum} &= 4 + 9 &&\text{add} \\
\text{my-sum} &= \mathbf{13}
\end{aligned}$$

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/07-lisp|Lisp]].

</details>

### (c) The missing line
<!-- q: open id="683e2ff9" marks="4" -->

A student leaves out the `(if (null xs) 0 …)` part of a recursive list function. What goes wrong? What name do we give to that part? (4 marks)

<details><summary>Solution</summary>

It is the **base case** (1 mark). Without it, the function keeps calling itself on a shorter list. When the list is empty, it still asks for `(car '())`, which has no first item (2 marks). The calls never get a value to come back up with (1 mark).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/07-lisp|Lisp]].

</details>

## Question 3

A loan office uses these rules, where $x$ is a customer:

- R1: $\text{Trader}(x) \wedge \text{HasShop}(x) \to \text{SteadyIncome}(x)$
- R2: $\text{SteadyIncome}(x) \wedge \text{NoDebt}(x) \to \text{LoanOk}(x)$

The facts are $\text{Trader}(\text{ada})$, $\text{Trader}(\text{bola})$, $\text{HasShop}(\text{ada})$, $\text{HasShop}(\text{bola})$, $\text{NoDebt}(\text{bola})$, $\text{NoDebt}(\text{chi})$.

### (a) Forward: who gets a loan?
<!-- q: open id="372a5493" marks="7" -->

Run forward chaining until nothing new appears. Show each round, and count the facts at the end. (7 marks)

<details><summary>Solution</summary>

1. **Round 1:** R1 matches $x = \text{ada}$ and $x = \text{bola}$. New: $\text{SteadyIncome}(\text{ada})$, $\text{SteadyIncome}(\text{bola})$ (2 marks).
2. **Round 2:** R2 matches $x = \text{bola}$ only. Ada has no $\text{NoDebt}$ fact. New: $\text{LoanOk}(\text{bola})$ (2 marks).
3. **Round 3:** nothing new, so stop (1 mark).

**What we want:** facts at the end $= ?$

$$\begin{aligned}
\text{Facts} &= \text{at the start} + \text{new} &&\text{put the values in} \\
\text{Facts} &= 6 + 3 &&\text{add} \\
\text{Facts} &= \mathbf{9}
\end{aligned}$$

This earns (1 mark).

Only **Bola** gets the loan (1 mark).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge|Reasoning with Knowledge]].

</details>

### (b) Backward: start from the question
<!-- q: open id="27c657aa" marks="5" -->

Now start from the question $\text{LoanOk}(\text{bola})$ and work backwards. Draw the proof tree. (5 marks)

<details><summary>Solution</summary>

1. R2 can give $\text{LoanOk}(\text{bola})$. It needs $\text{SteadyIncome}(\text{bola})$ and $\text{NoDebt}(\text{bola})$ (1 mark).
2. $\text{NoDebt}(\text{bola})$ is a fact (1 mark).
3. R1 can give $\text{SteadyIncome}(\text{bola})$. It needs $\text{Trader}(\text{bola})$ and $\text{HasShop}(\text{bola})$, and both are facts (1 mark).

![A proof tree for LoanOk of bola. It needs SteadyIncome and NoDebt. SteadyIncome needs Trader and HasShop. All three leaves are facts](../../artificial-intelligence/images/ssg524-m2-backward.svg)

**What to check in your drawing** (2 marks): the question is at the top, and every branch ends in a given fact.

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge|Reasoning with Knowledge]].

</details>

### (c) Which one, and when?
<!-- q: open id="56fd46f3" marks="3" -->

Which kind of chaining suits (i) a doctor asking "is it malaria?", (ii) a factory alarm that receives readings all day and must report anything it can work out? (3 marks)

<details><summary>Solution</summary>

1. (i) **Backward**: there is one question, so only look at what can answer it (1 mark).
2. (ii) **Forward**: the facts keep coming, and there is no single question (1 mark).

Forward chaining works out everything, and backward chaining works out only what the goal needs (1 mark).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge|Reasoning with Knowledge]].

</details>

## Question 4

A small grammar:

```prolog
s   --> np, vp.
np  --> det, n.
np  --> name.
vp  --> v, np.
vp  --> vi.
det --> [the].
n   --> [cook].
n   --> [pot].
name --> [ben].
v   --> [washes].
vi  --> [sings].
```

### (a) Draw the parse tree
<!-- q: open id="9d661631" marks="7" -->

Draw the parse tree of "ben washes the pot". (7 marks)

<details><summary>Solution</summary>

1. `s` splits into `np` and `vp` (1 mark).
2. `np` becomes `name`, which is "ben" (1 mark).
3. `vp` becomes `v` and `np` (1 mark). `v` is "washes" (1 mark).
4. That `np` becomes `det` and `n`: "the" and "pot" (1 mark).

![The parse tree of ben washes the pot. S splits into NP and VP. NP is the name ben. VP is the verb washes and an NP made of the and pot](../../artificial-intelligence/images/ssg524-m2-parse.svg)

**What to check in your drawing** (2 marks): `s` is at the top, and the four words read from left to right along the bottom.

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/06-ai-applications-of-logic-programming|AI Applications of Logic Programming]].

</details>

### (b) Two sentences that fail
<!-- q: open id="f78132fb" marks="4" -->

Why does this grammar reject (i) "the ben sings", (ii) "ben washes"? (4 marks)

<details><summary>Solution</summary>

1. (i) After "the", the rule `np --> det, n` needs an `n`. "ben" is a `name`, not an `n` (2 marks).
2. (ii) "washes" is a `v`, and `vp --> v, np` needs an `np` after it. There are no words left. The rule `vp --> vi` doesn't help, because "washes" is not a `vi` (2 marks).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/06-ai-applications-of-logic-programming|AI Applications of Logic Programming]].

</details>

### (c) Ask the database
<!-- q: open id="da3e1c52" marks="4" -->

A school stores `teaches(T, C)` and `takes(S, C)` as facts: `teaches(eze, maths)`, `teaches(eze, physics)`, `teaches(lola, art)`, `takes(ada, maths)`, `takes(ben, art)`, `takes(chi, physics)`. Write a rule `student_of(S, T)`, and give the answers to `?- student_of(S, eze).` (4 marks)

<details><summary>Solution</summary>

```prolog
student_of(S, T) :- teaches(T, C), takes(S, C).
```

The rule earns (2 marks). The shared variable `C` joins the two tables. Eze teaches maths, which Ada takes, and physics, which Chi takes. So the answers are **ada, then chi** (2 marks).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/06-ai-applications-of-logic-programming|AI Applications of Logic Programming]].

</details>

## Question 5

### (a) From talk to rules
<!-- q: open id="478e460f" marks="5" -->

A poultry farmer says: "If the birds are gasping and the comb is blue, it's Newcastle disease. When it's Newcastle disease, I call the vet and keep the sick ones apart." Write this as named rules. What is this kind of interview called, and why is it hard? (5 marks)

<details><summary>Solution</summary>

- R1: if `gasping` and `blueComb`, then `newcastle` (1 mark).
- R2: if `newcastle`, then `callVet` (1 mark).
- R3: if `newcastle`, then `separateSick` (1 mark).

It is called **knowledge elicitation** (1 mark). It is hard because experts leave out steps that feel too obvious to say (1 mark).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/08-implementing-expert-systems|Implementing an Expert System]].

</details>

### (b) "Why should I call the vet?"
<!-- q: open id="5dbccded" marks="5" -->

The rules are R1: if `gasping` and `blueComb`, then `newcastle`; and R2: if `newcastle`, then `callVet`. The user reported `gasping` and `blueComb`. The system says `callVet`, and the user asks why. Write the explanation, and say what the engine had to store in order to give it. (5 marks)

<details><summary>Solution</summary>

"Call the vet, because the birds have Newcastle disease (**R2**). They have Newcastle disease, because you told me that they are gasping and the comb is blue (**R1**)." (3 marks)

For each fact it worked out, the engine stored a **justification**: the rule it used, and the facts that matched it (2 marks).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/08-implementing-expert-systems|Implementing an Expert System]].

</details>

### (c) Nobody looked at the comb
<!-- q: open id="505f15d3" marks="5" -->

In the same poultry system (R1: if `gasping` and `blueComb`, then `newcastle`; R2: if `newcastle`, then `callVet`), only `gasping` is reported. (i) What does forward chaining find? (ii) What should a good system do next? (iii) How is "not reported" different from "false"? (5 marks)

<details><summary>Solution</summary>

1. (i) **Nothing new.** R1 is missing `blueComb`, so R1 and R2 can't fire (1 mark).
2. (ii) Ask the user: "Is the comb blue?" It knows that this one fact would let R1 fire (2 marks).
3. (iii) "Not reported" means that nobody checked. "False" means that somebody checked, and the comb is not blue. A system that treats the two as the same can miss a sick bird (2 marks).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/08-implementing-expert-systems|Implementing an Expert System]].

</details>

## Question 6

An okada delivers a parcel. The places are `shop` and `house`. The operators are:

| Operator | Needs | Adds | Deletes |
| --- | --- | --- | --- |
| `load(p)` | `BikeAt(p)`, `ParcelAt(p)` | `OnBike` | `ParcelAt(p)` |
| `ride(p, q)` | `BikeAt(p)` | `BikeAt(q)` | `BikeAt(p)` |
| `drop(p)` | `BikeAt(p)`, `OnBike` | `ParcelAt(p)` | `OnBike` |

At the start: `BikeAt(house)`, `ParcelAt(shop)`. The goal is `ParcelAt(house)`.

### (a) Deliver it
<!-- q: open id="5b431e76" marks="7" -->

Find the shortest plan. Write the facts after every step. (7 marks)

<details><summary>Solution</summary>

| Step | Action | Facts after it |
| --- | --- | --- |
| 0 | start | `BikeAt(house)`, `ParcelAt(shop)` |
| 1 | `ride(house, shop)` | `BikeAt(shop)`, `ParcelAt(shop)` |
| 2 | `load(shop)` | `BikeAt(shop)`, `OnBike` |
| 3 | `ride(shop, house)` | `BikeAt(house)`, `OnBike` |
| 4 | `drop(house)` | `BikeAt(house)`, `ParcelAt(house)` |

The four actions earn (4 marks), and the facts (3 marks).

**Revise:** [[artificial-intelligence/07-planning/01-planning|Planning]].

</details>

### (b) Check a friend's plan
<!-- q: open id="d561dfe4" marks="5" -->

A friend suggests `load(shop)`, `ride(shop, house)`, `drop(house)` for the same start: `BikeAt(house)`, `ParcelAt(shop)`. Check it step by step. (5 marks)

<details><summary>Solution</summary>

Step 1, `load(shop)`, needs `BikeAt(shop)` and `ParcelAt(shop)` (2 marks). The parcel is at the shop, but the bike is at the **house** (1 mark). So the plan is **rejected at step 1** (1 mark). There is no need to check the rest: a plan is good only if every step is allowed when its turn comes (1 mark).

**Revise:** [[artificial-intelligence/07-planning/01-planning|Planning]].

</details>

### (c) Planning is search
<!-- q: open id="4dc86cf7" marks="3" -->

A planner can use breadth-first search. What are the nodes, what are the edges, and why does it find a shortest plan? (3 marks)

<details><summary>Solution</summary>

- Nodes: the **states**, which are sets of facts (1 mark).
- Edges: the **operators** that are allowed there (1 mark).
- It looks at every plan of 1 step, then of 2 steps, and so on. So the first plan it meets has the fewest steps (1 mark).

**Revise:** [[artificial-intelligence/07-planning/01-planning|Planning]].

</details>

## About this mock exam

We hold no past paper for SSG 524, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 524 mocks together touch every topic on the course page. Every trace is run by a small program, and every picture drawn, by `scripts/diagrams/ssg524_mocks.py`.
