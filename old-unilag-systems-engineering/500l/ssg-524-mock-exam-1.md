---
id: 5d77e0a9-b53f-4ecd-a3e0-421eb4de1061
kind: exam
minutes: 120
choose: 4
---

# SSG 524 Mock Exam 1

A generator doctor, a family tree and two blocks on a table. This paper covers expert systems, logic, Prolog, planning, machine learning and language. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show every step of a proof or a trace, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) The parts of an expert system
<!-- q: open id="8c7293b4" marks="6" -->

What is an expert system? Name its three main parts, and say what each one does. (6 marks)

<details><summary>Solution</summary>

> **An expert system is a program that stores a specialist's knowledge as rules, and applies those rules to a new case.**

That definition earns (3 marks). The parts earn (3 marks), 1 each:

1. **Knowledge base**: the rules and the facts.
2. **Inference engine**: matches the rules with the facts, and works out new facts.
3. **Explanation facility**: shows which rules and facts led to an answer.

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/08-implementing-expert-systems|Implementing an Expert System]].

</details>

### (b) The generator doctor
<!-- q: open id="4018d6e7" marks="6" -->

A system for small generators has these rules:

- R1: if `noCrank` and `dimLights`, then `flatBattery`.
- R2: if `cranks` and `noSmoke`, then `noFuelArriving`.
- R3: if `flatBattery`, then `chargeBattery`.
- R4: if `noFuelArriving` and `tankFull`, then `cleanFuelPipe`.

A user reports `cranks`, `noSmoke` and `tankFull`. Run forward chaining, round by round, and give the final list of facts. (6 marks)

<details><summary>Solution</summary>

Forward chaining starts from the facts, and fires every rule whose conditions are all known.

1. **Round 1:** R2 has both conditions, so it gives `noFuelArriving`. R1 has neither. R4 still needs `noFuelArriving`, which was not there at the start of this round (2 marks).
2. **Round 2:** R4 now has both, so it gives `cleanFuelPipe` (2 marks).
3. **Round 3:** nothing new, so stop (1 mark).

The final list has 5 facts: `cranks`, `noSmoke`, `tankFull`, `noFuelArriving`, `cleanFuelPipe` (1 mark).

![Forward chaining on the generator. Cranks and noSmoke give noFuelArriving by rule 2. That and tankFull give cleanFuelPipe by rule 4](../../artificial-intelligence/images/ssg524-m1-chain.svg)

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/08-implementing-expert-systems|Implementing an Expert System]], [[artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge|Reasoning with Knowledge]].

</details>

### (c) Why the boom ended
<!-- q: open id="e4e77adb" marks="3" -->

Expert systems sold very well in the 1980s, and then the market fell. Give three weaknesses that caused it. (3 marks)

<details><summary>Solution</summary>

Any three, 1 each (3 marks):

1. Getting the rules out of a human expert is slow and costly.
2. With thousands of rules, a new rule can clash with an old one, so they are hard to keep up to date.
3. They don't learn. Somebody must type every new rule.
4. Outside their small subject they fail badly, and they don't know that they are failing.

**Revise:** [[artificial-intelligence/01-foundations/06-history-of-ai-2|History of AI 2]], [[artificial-intelligence/06-logic-and-knowledge/08-implementing-expert-systems|Implementing an Expert System]].

</details>

## Question 2

### (a) A small truth table
<!-- q: open id="576d86fa" marks="6" -->

Let $P$ be "it rains" and $Q$ be "the match is moved". Write $(P \to Q) \wedge \neg Q$ in plain English. Then draw its truth table, and say in which case it is true. (6 marks)

<details><summary>Solution</summary>

In English: **"If it rains, the match is moved; and the match is not moved."** (1 mark)

| $P$ | $Q$ | $P \to Q$ | $\neg Q$ | $(P \to Q) \wedge \neg Q$ |
| --- | --- | --- | --- | --- |
| T | T | T | F | F |
| T | F | F | T | F |
| F | T | T | F | F |
| F | F | T | T | **T** |

The four rows earn (4 marks), 1 each. It is true only when $P$ and $Q$ are **both false**. So it did not rain (1 mark).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/01-representing-knowledge|Representing Knowledge]].

</details>

### (b) Not both
<!-- q: open id="ec7eb17a" marks="5" -->

Use a truth table to show that $\neg(P \wedge Q)$ and $\neg P \vee \neg Q$ mean the same thing. Name the law. (5 marks)

<details><summary>Solution</summary>

| $P$ | $Q$ | $P \wedge Q$ | $\neg(P \wedge Q)$ | $\neg P \vee \neg Q$ |
| --- | --- | --- | --- | --- |
| T | T | T | **F** | **F** |
| T | F | F | **T** | **T** |
| F | T | F | **T** | **T** |
| F | F | F | **T** | **T** |

The table earns (3 marks). The last two columns are the same in every row, so the formulas are **equivalent** (1 mark). This is **De Morgan's law** (1 mark).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/01-representing-knowledge|Representing Knowledge]].

</details>

### (c) Four ways to write it down
<!-- q: open id="7743ba96" marks="4" -->

"A keke is a vehicle with three wheels." Name four ways of representing knowledge, and write this sentence in any one of them. (4 marks)

<details><summary>Solution</summary>

**Rules, frames, semantic nets and logic** (2 marks, half a mark each).

Any one correct form earns (2 marks):

- Rule: if it is a keke, then it is a vehicle and it has 3 wheels.
- Frame: `Keke { isA: vehicle, wheels: 3 }`
- Semantic net: `keke → is a → vehicle`, `keke → has wheels → 3`
- Logic: $\forall x\ (\text{Keke}(x) \to \text{Vehicle}(x) \wedge \text{Wheels}(x, 3))$

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/01-representing-knowledge|Representing Knowledge]].

</details>

## Question 3

### (a) From English to logic
<!-- q: open id="5f774980" marks="6" -->

Write each sentence in first-order logic: (i) every nurse is kind, (ii) some driver is asleep, (iii) no goat can read. (6 marks)

<details><summary>Solution</summary>

1. (i) $\forall x\ (\text{Nurse}(x) \to \text{Kind}(x))$ (2 marks)
2. (ii) $\exists x\ (\text{Driver}(x) \wedge \text{Asleep}(x))$ (2 marks)
3. (iii) $\forall x\ (\text{Goat}(x) \to \neg\text{CanRead}(x))$ (2 marks)

For (iii), $\neg\exists x\ (\text{Goat}(x) \wedge \text{CanRead}(x))$ says the same thing, and also earns 2.

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/02-the-case-for-logic|The Case for Logic]].

</details>

### (b) True or false in this world?
<!-- q: open id="1fb3d1a4" marks="5" -->

A small world has three people: Ada, Bisi and Chidi. $\text{Cooks}$ is true for Ada and Chidi. $\text{Helps}$ is true for (Ada, Bisi) and (Bisi, Chidi). Say whether each is true, and why: (i) $\forall x\ \text{Cooks}(x)$, (ii) $\exists x\ \text{Helps}(x, \text{Chidi})$, (iii) $\forall x\ (\text{Cooks}(x) \to \exists y\ \text{Helps}(x, y))$. (5 marks)

<details><summary>Solution</summary>

1. (i) **False.** Bisi doesn't cook. She is the counterexample (1 mark).
2. (ii) **True.** Bisi helps Chidi. She is the witness (2 marks).
3. (iii) **False.** It says that every cook helps somebody. Ada cooks and helps Bisi, but Chidi cooks and helps nobody (2 marks).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/02-the-case-for-logic|The Case for Logic]].

</details>

### (c) The wrong connective
<!-- q: open id="2ed7ea65" marks="4" -->

A student writes "every nurse is kind" as $\forall x\ (\text{Nurse}(x) \wedge \text{Kind}(x))$. What does that really say, and why is $\to$ right? (4 marks)

<details><summary>Solution</summary>

It says that **everything in the world is a nurse and is kind**, even your chair (2 marks).

With $\to$, the sentence only speaks about nurses. If $x$ is not a nurse, "if nurse, then kind" is already true, so chairs cause no trouble (2 marks).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/02-the-case-for-logic|The Case for Logic]].

</details>

## Question 4

### (a) Make them match
<!-- q: open id="ac1751f2" marks="6" -->

Unify each pair, or say why it fails. Capital letters are variables. (i) `likes(X, rice)` and `likes(tolu, Y)`; (ii) `owns(X, X)` and `owns(musa, ada)`; (iii) `route(X, stop(Y))` and `route(yaba, stop(X))`. (6 marks)

<details><summary>Solution</summary>

1. (i) $X = \text{tolu}$ and $Y = \text{rice}$. Both become `likes(tolu, rice)` (2 marks).
2. (ii) **Fails.** The first part makes $X = \text{musa}$. The second part then needs musa to equal ada (2 marks).
3. (iii) $X = \text{yaba}$. Then `stop(Y)` must match `stop(X)`, which is now `stop(yaba)`, so $Y = \text{yaba}$. Both become `route(yaba, stop(yaba))` (2 marks).

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/04-logic-programming|Logic Programming]].

</details>

### (b) Who are Mama Nkechi's descendants?
<!-- q: open id="4c8fd118" marks="6" -->

Here is a Prolog program:

```prolog
parent(nkechi, obi).
parent(nkechi, uche).
parent(obi, ife).
parent(uche, dayo).
anc(X, Y) :- parent(X, Y).
anc(X, Y) :- parent(X, Z), anc(Z, Y).
```

Give every answer to `?- anc(nkechi, W).`, in the order Prolog finds them, and say which rule gives each one. (6 marks)

<details><summary>Solution</summary>

Prolog tries the clauses from top to bottom, and finishes one branch before it starts the next.

1. **Rule 1**: `parent(nkechi, W)` gives `W = obi` (1 mark), then `W = uche` (1 mark).
2. **Rule 2** with `Z = obi`: `anc(obi, W)` gives `W = ife` (2 marks).
3. **Rule 2** with `Z = uche`: `anc(uche, W)` gives `W = dayo` (2 marks).

The order is **obi, uche, ife, dayo**.

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/05-prolog|Prolog]].

</details>

### (c) The rule that never ends
<!-- q: open id="8974dc34" marks="3" -->

A student writes the second rule as `anc(X, Y) :- anc(Z, Y), parent(X, Z).` and puts it first. What happens, and why? (3 marks)

<details><summary>Solution</summary>

It runs for ever, until the memory is full (1 mark). To prove `anc`, the first thing Prolog must do is prove another `anc`, and that one needs another, before it reaches any fact (2 marks). So put the fact-checking goal, `parent`, first.

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/05-prolog|Prolog]], [[artificial-intelligence/06-logic-and-knowledge/04-logic-programming|Logic Programming]].

</details>

## Question 5

Two blocks, `a` and `b`, are on a table. The operators are:

| Operator | Needs | Adds | Deletes |
| --- | --- | --- | --- |
| `pickup(x)` | `Clear(x)`, `HandEmpty`, `OnTable(x)` | `Holding(x)` | `Clear(x)`, `HandEmpty`, `OnTable(x)` |
| `putdown(x)` | `Holding(x)` | `OnTable(x)`, `Clear(x)`, `HandEmpty` | `Holding(x)` |
| `stack(x, y)` | `Holding(x)`, `Clear(y)` | `On(x, y)`, `Clear(x)`, `HandEmpty` | `Holding(x)`, `Clear(y)` |
| `unstack(x, y)` | `On(x, y)`, `Clear(x)`, `HandEmpty` | `Holding(x)`, `Clear(y)` | `On(x, y)`, `Clear(x)`, `HandEmpty` |

At the start, `a` is on `b`: the facts are `On(a, b)`, `OnTable(b)`, `Clear(a)`, `HandEmpty`.

### (a) One step
<!-- q: open id="583dc3b2" marks="4" -->

Can `unstack(a, b)` be used at the start? If so, write the facts after it. (4 marks)

<details><summary>Solution</summary>

It needs `On(a, b)`, `Clear(a)` and `HandEmpty`. All three are there, so **yes** (1 mark).

- Delete `On(a, b)`, `Clear(a)` and `HandEmpty` (1 mark).
- Add `Holding(a)` and `Clear(b)` (1 mark).

The new facts are `OnTable(b)`, `Clear(b)`, `Holding(a)` (1 mark).

**Revise:** [[artificial-intelligence/07-planning/01-planning|Planning]].

</details>

### (b) Turn the tower over
<!-- q: open id="3593b0a0" marks="8" -->

Find the shortest plan that ends with `On(b, a)`. Draw the state after each step. (8 marks)

<details><summary>Solution</summary>

1. `unstack(a, b)` (1 mark)
2. `putdown(a)` (1 mark)
3. `pickup(b)` (1 mark)
4. `stack(b, a)` (1 mark)

![Turning a two-block tower over in four steps. Start with a on b, hold a, put a down, hold b, then stack b on a](../../artificial-intelligence/images/ssg524-m1-blocks.svg)

**What to check in your drawing** (3 marks): five pictures counting the start, the hand is empty in the first, third and last, and `b` ends on top of `a`.

It can't be shorter: `a` must be lifted and put down to free `b`, and then `b` must be lifted and stacked. That is four moves (1 mark).

**Revise:** [[artificial-intelligence/07-planning/01-planning|Planning]].

</details>

### (c) What a plan is made of
<!-- q: open id="c8774f56" marks="3" -->

What three things describe a planning problem? (3 marks)

<details><summary>Solution</summary>

1. The **initial state**: the facts true at the start (1 mark).
2. The **goal**: the facts that must be true at the end (1 mark).
3. The **operators**: the actions, each with what it needs, what it adds and what it deletes (1 mark).

**Revise:** [[artificial-intelligence/07-planning/01-planning|Planning]].

</details>

## Question 6

### (a) AI, ML and deep learning
<!-- q: open id="f0334b21" marks="5" -->

Draw a picture that shows how AI, machine learning and deep learning are related. Then place each of these in the right box: (i) a chess program with hand-written rules, (ii) face unlock on a phone. (5 marks)

<details><summary>Solution</summary>

![Three boxes inside one another. AI is the biggest, machine learning is inside it, and deep learning is inside machine learning](../../artificial-intelligence/images/ssg524-m1-boxes.svg)

**What to check in your drawing** (3 marks): AI is outside, machine learning is inside it, and deep learning is inside machine learning.

(i) The chess program is **AI only**, because it learned nothing (1 mark). (ii) Face unlock is **deep learning** (1 mark).

**Revise:** [[machine-learning/01-foundations-of-ml/01-what-is-ai|What AI Is]].

</details>

### (b) Words into numbers
<!-- q: open id="637c97b2" marks="6" -->

The vocabulary is, in this order: `rice`, `stew`, `hot`, `cold`. Write the bag-of-words row for (i) "hot rice hot stew", (ii) "stew hot rice hot". What do you notice, and what does it tell you about this method? (6 marks)

<details><summary>Solution</summary>

1. (i) rice 1, stew 1, hot 2, cold 0: **(1, 1, 2, 0)** (2 marks).
2. (ii) stew 1, hot 2, rice 1, cold 0: **(1, 1, 2, 0)** (2 marks).

They are the same row. Bag of words counts the words and **throws the order away** (2 marks).

**Revise:** [[machine-learning/06-classical-ml/18-naive-bayes-2|Naive Bayes 2]].

</details>

### (c) Cleaning the text
<!-- q: open id="ff73a3c5" marks="4" -->

Say what each step does to text, with one example: (i) tokenisation, (ii) stop-word removal, (iii) stemming, (iv) lemmatisation. (4 marks)

<details><summary>Solution</summary>

1. (i) **Tokenisation** cuts text into units: "I ate rice" becomes `I`, `ate`, `rice` (1 mark).
2. (ii) **Stop-word removal** drops very common words, such as "the" (1 mark).
3. (iii) **Stemming** chops the end off by rule, even if the result isn't a word: "studies" becomes `studi` (1 mark).
4. (iv) **Lemmatisation** gives the real dictionary word: "studies" becomes `study` (1 mark).

**Revise:** [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings|NLP and Embeddings]].

</details>

## About this mock exam

We hold no past paper for SSG 524, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 524 mocks together touch every topic on the course page. Every trace is run by a small program, and every picture drawn, by `scripts/diagrams/ssg524_mocks.py`.
