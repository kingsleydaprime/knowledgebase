---
id: 5efe8373-de48-4249-a586-1ef2d70b923e
kind: exam
minutes: 120
choose: 4
---

# SSG 524 Mock Exam 3

The last of the three: a market in a semantic net, a list drawn as boxes, and a question for a database. This paper covers representing knowledge, entailment, writing Prolog, Lisp, uses of logic programming, and learning machines. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show every step of a proof or a trace, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Why logic?
<!-- q: open id="00fa7a12" marks="6" -->

Give three reasons why logic is a good language for storing knowledge in a machine. (6 marks)

<details><summary>Solution</summary>

1. **Exact meaning.** A sentence is true or false in a given world. Two readers can't take it in different ways (2 marks).
2. **It speaks about objects.** With variables, one rule such as "every trader pays rent" covers a thousand traders (2 marks).
3. **It can be reasoned with.** New true sentences can be worked out by steps that a machine can follow and check (2 marks).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/02-the-case-for-logic|The Case for Logic]].

</details>

### (b) A market as a semantic net
<!-- q: sketch id="eadc6af5" marks="6" -->

Draw a semantic net for: "Iya Bose is a trader. A trader is a person. Iya Bose sells pepper. Pepper is a food." (6 marks)

<details><summary>Solution</summary>

![A semantic net. Iya Bose is a trader, trader is a person, Iya Bose sells pepper, and pepper is a food](../../artificial-intelligence/images/ssg524-m3-net.svg)

**What to check in your drawing:**

- Five boxes: Iya Bose, trader, person, pepper, food (2 marks).
- Four arrows, each with a name on it: "is a" three times and "sells" once (2 marks).
- The arrows point the right way, such as from Iya Bose **to** trader (2 marks).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/01-representing-knowledge|Representing Knowledge]].

</details>

### (c) Always, never or sometimes?
<!-- q: open id="afd98da0" marks="3" -->

Say whether each is a tautology, a contradiction or a contingency: (i) $P \vee \neg P$, (ii) $P \wedge \neg P$, (iii) $P \to Q$. (3 marks)

<details><summary>Solution</summary>

1. (i) **Tautology**: true in every row (1 mark).
2. (ii) **Contradiction**: false in every row (1 mark).
3. (iii) **Contingency**: false when $P$ is true and $Q$ is false, and true in the other rows (1 mark).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/01-representing-knowledge|Representing Knowledge]].

</details>

## Question 2

### (a) Bus or keke
<!-- q: open id="37ee6e0b" marks="6" -->

"She came by bus or by keke. She didn't come by bus." Use a truth table to show that this entails "she came by keke". Let $B$ be bus and $K$ be keke. (6 marks)

<details><summary>Solution</summary>

| $B$ | $K$ | $B \vee K$ | $\neg B$ | Both known sentences true? |
| --- | --- | --- | --- | --- |
| T | T | T | F | no |
| T | F | T | F | no |
| F | T | T | T | **yes** |
| F | F | F | T | no |

The table earns (4 marks). Only one row makes both sentences true, and $K$ is true in that row (1 mark). So the two sentences **entail** $K$ (1 mark).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge|Reasoning with Knowledge]], [[artificial-intelligence/06-logic-and-knowledge/01-representing-knowledge|Representing Knowledge]].

</details>

### (b) The gate and the dog
<!-- q: open id="16c8023a" marks="6" -->

Clauses: $\{\neg G, D\}$, $\{\neg D, B\}$, $\{G, B\}$. ($G$: the gate is open. $D$: the dog is out. $B$: there is barking.) Prove $B$ by resolution. (6 marks)

<details><summary>Solution</summary>

Add the opposite of what we want: $\{\neg B\}$ (1 mark).

1. $\{\neg D, B\}$ with $\{\neg B\}$ gives $\{\neg D\}$ (1 mark).
2. $\{\neg G, D\}$ with $\{\neg D\}$ gives $\{\neg G\}$ (1 mark).
3. $\{G, B\}$ with $\{\neg G\}$ gives $\{B\}$ (1 mark).
4. $\{B\}$ with $\{\neg B\}$ gives $\{\}$ (1 mark).

We reached the empty clause, so **$B$ is proved** (1 mark). Another order of steps is also fine, if each step is legal.

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge|Reasoning with Knowledge]].

</details>

### (c) One cross at a time
<!-- q: open id="38659dcb" marks="3" -->

A student resolves $\{P, Q\}$ with $\{\neg P, \neg Q\}$ and writes $\{\}$. Why is this wrong? (3 marks)

<details><summary>Solution</summary>

Each step may remove only **one** pair (1 mark). Taking out $P$ and $\neg P$ leaves $\{Q, \neg Q\}$, which is always true and proves nothing (1 mark). And the two clauses can both be true, for example when $P$ is true and $Q$ is false, so there is no contradiction (1 mark).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge|Reasoning with Knowledge]].

</details>

## Question 3

A program holds these facts:

```prolog
parent(ada, bola).
parent(ada, chi).
parent(bola, dan).
parent(chi, efe).
parent(chi, femi).
```

### (a) Write the rules
<!-- q: open id="2b64667e" marks="6" -->

Write Prolog rules for (i) `grandparent(X, Y)`, and (ii) `sibling(X, Y)`, where nobody is their own sibling. (6 marks)

<details><summary>Solution</summary>

```prolog
grandparent(X, Y) :- parent(X, Z), parent(Z, Y).
sibling(X, Y) :- parent(P, X), parent(P, Y), X \= Y.
```

(i) `Z` is the person in the middle (3 marks). (ii) `P` is the parent they share (2 marks), and `X \= Y` stops a person from being their own sibling (1 mark).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/05-prolog|Prolog]], [[artificial-intelligence/06-logic-and-knowledge/06-ai-applications-of-logic-programming|AI Applications of Logic Programming]].

</details>

### (b) Run the queries
<!-- q: open id="f1532917" marks="6" -->

With the five facts above, and `grandparent(X, Y) :- parent(X, Z), parent(Z, Y).`, give all the answers, in order, to (i) `?- grandparent(ada, W).` and (ii) `?- grandparent(W, femi).` (6 marks)

<details><summary>Solution</summary>

1. (i) `Z = bola` first: Bola's child is `dan`. Then `Z = chi`: Chi's children are `efe` and `femi`. The answers are **dan, efe, femi** (4 marks).
2. (ii) Femi's parent is Chi, and Chi's parent is Ada. The only answer is **ada** (2 marks).

The same rule answers both questions. We never told it which one is the input.

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/05-prolog|Prolog]].

</details>

### (c) Capital letters
<!-- q: open id="d1470a17" marks="3" -->

A student types `?- parent(Ada, bola).` and Prolog answers `Ada = ada`. The student expected `true`. Explain. (3 marks)

<details><summary>Solution</summary>

A word that starts with a capital letter is a **variable** (1 mark). So the query asked, "Who is a parent of bola?" (1 mark), and Prolog answered with the value it found. The student should type `parent(ada, bola)`, all in small letters (1 mark).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/05-prolog|Prolog]].

</details>

## Question 4

### (a) A list as boxes
<!-- q: sketch id="102e1675" marks="5" -->

Draw the cells of the list `'(rice beans yam)`. Show what `car` and `cdr` of the whole list give. (5 marks)

<details><summary>Solution</summary>

![The list rice beans yam as three cells. Each cell has an item and an arrow to the next cell, and the last arrow goes to the empty list. car is the first item and cdr is everything from the second cell on](../../artificial-intelligence/images/ssg524-m3-cells.svg)

**What to check in your drawing:**

- Three cells, each with two halves: an item, and an arrow to the next cell (2 marks).
- The last arrow goes to the empty list `()` (1 mark).
- `car` is `rice` (1 mark), and `cdr` is the list `(beans yam)`, not just `beans` (1 mark).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/07-lisp|Lisp]].

</details>

### (b) Is it in the list?
<!-- q: open id="1050ad67" marks="6" -->

Here is a function:

```lisp
(defun my-member (a xs)
  (if (null xs)
      ()
      (if (equal a (car xs))
          t
          (my-member a (cdr xs)))))
```

Trace (i) `(my-member 'yam '(rice yam oil))` and (ii) `(my-member 'egg '(rice yam))`. (6 marks)

<details><summary>Solution</summary>

**(i)** The list isn't empty, and `rice` isn't `yam`, so look in `(yam oil)` (1 mark). Now `yam` equals `yam`, so the answer is **`t`** (1 mark). It never looks at `oil` (1 mark).

**(ii)** `rice` isn't `egg`, so look in `(yam)`. `yam` isn't `egg`, so look in `()` (1 mark). The list is empty, so the answer is **`()`**, which means false (2 marks).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/07-lisp|Lisp]].

</details>

### (c) A function with no name
<!-- q: open id="65c5eaa3" marks="4" -->

What does `((lambda (x) (* x x)) 7)` give? Explain what `lambda` does, and why the list-like shape of a Lisp program helped early AI. (4 marks)

<details><summary>Solution</summary>

`lambda` makes a function with no name (1 mark). Here $x$ is 7, so the value is $7 \times 7 =$ **49** (2 marks).

A Lisp program is itself a list. So one program can build, read or change another program with the same tools it uses for data (1 mark).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/07-lisp|Lisp]].

</details>

## Question 5

### (a) Four jobs for one engine
<!-- q: open id="ac008583" marks="4" -->

Name four uses of logic programming in AI. (4 marks)

<details><summary>Solution</summary>

1. **Understanding language**: a grammar is a set of rules, and parsing a sentence is a proof (1 mark).
2. **Databases that reason**: tables are facts, and questions are goals (1 mark).
3. **Planning**: a plan is a proof that the goal can be reached (1 mark).
4. **Expert systems**: the specialist's rules are clauses (1 mark).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/06-ai-applications-of-logic-programming|AI Applications of Logic Programming]].

</details>

### (b) Who can lend me a drill?
<!-- q: open id="aec110f6" marks="6" -->

A tool library stores `owns(P, T)` and `near(P, Q)`: `owns(kemi, drill)`, `owns(sani, ladder)`, `owns(tola, drill)`, `near(me, sani)`, `near(me, tola)`, `near(sani, kemi)`. Write a rule `can_lend(P, T)` for "somebody near me who owns the tool". Then trace `?- can_lend(P, drill).` (6 marks)

<details><summary>Solution</summary>

```prolog
can_lend(P, T) :- near(me, P), owns(P, T).
```

The rule earns (2 marks).

1. `near(me, P)` gives `P = sani`. Is `owns(sani, drill)` a fact? No, so go back (2 marks).
2. `near(me, P)` gives `P = tola`. `owns(tola, drill)` is a fact. The answer is **`P = tola`** (2 marks).

Kemi has a drill too, but she is near Sani, not near me.

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/06-ai-applications-of-logic-programming|AI Applications of Logic Programming]].

</details>

### (c) The rule book that broke
<!-- q: open id="5cdc7473" marks="5" -->

An expert system for one clinic worked well with 40 rules. Another clinic added 900 rules, and now it gives strange advice. Give two reasons why that can happen, and one way that machine learning is different. (5 marks)

<details><summary>Solution</summary>

1. New rules can **clash** with old ones, and nobody can keep 940 rules in their head (2 marks).
2. The rules came from one place. They are **brittle**: a case that no expert thought of gets no answer, or a wrong one (2 marks).

In machine learning, nobody types the rules. The machine works out the pattern from many examples, so you correct it with more data, not with more rules (1 mark).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/08-implementing-expert-systems|Implementing an Expert System]], [[machine-learning/01-foundations-of-ml/01-what-is-ai|What AI Is]].

</details>

## Question 6

### (a) Rules or examples?
<!-- q: open id="c32078aa" marks="5" -->

You must catch spam messages. Compare a hand-written rule with a machine learning filter. Give one advantage of each, and say which one still works when the spammers change their words. (5 marks)

<details><summary>Solution</summary>

- **Hand-written rule** ("if it says *you have won*, block it"): a person writes the logic (1 mark). It is easy to read and explain (1 mark).
- **Machine learning**: it works out what spam looks like from thousands of marked messages (1 mark). It finds patterns that no person listed (1 mark).

When the words change, the learned filter can be **trained again** on new messages. The rule stays wrong until somebody rewrites it (1 mark).

**Revise:** [[machine-learning/01-foundations-of-ml/01-what-is-ai|What AI Is]].

</details>

### (b) Near in meaning
<!-- q: open id="d3abb4df" marks="5" -->

What is an embedding? Say which two of `goat`, `sheep` and `laptop` should be near each other, and give one thing it can do that bag of words can't. (5 marks)

<details><summary>Solution</summary>

> **An embedding is a list of numbers that stands for a word (or a sentence), placed so that things with similar meanings are close together.**

That earns (2 marks). **`goat` and `sheep`** should be near each other (1 mark).

Bag of words sees `goat` and `sheep` as two columns with nothing in common. An embedding knows that they are alike, so a search for "goat" can also find a page about sheep (2 marks).

**Revise:** [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings|NLP and Embeddings]].

</details>

### (c) One word, two meanings
<!-- q: open id="91df63de" marks="5" -->

"I sat on the bank of the river." "I put money in the bank." How does a fixed word embedding treat `bank`? How does a contextual one, such as BERT's, treat it? Which kind of model gives the second one? (5 marks)

<details><summary>Solution</summary>

- **Fixed** embedding: `bank` has one list of numbers, the same in both sentences (1 mark). So the two meanings are mixed together (1 mark).
- **Contextual** embedding: the numbers depend on the words around it (1 mark), so the two `bank`s are different (1 mark).

A **transformer** gives the contextual kind (1 mark).

**Revise:** [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings|NLP and Embeddings]].

</details>

## About this mock exam

We hold no past paper for SSG 524, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 524 mocks together touch every topic on the course page. Every trace is run by a small program, and every picture drawn, by `scripts/diagrams/ssg524_mocks.py`.
