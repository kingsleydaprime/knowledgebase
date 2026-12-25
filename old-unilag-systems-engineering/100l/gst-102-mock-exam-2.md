---
id: b9332f64-6372-4a1f-9565-aec03aeebabc
kind: exam
minutes: 120
choose: 4
---

# GST 102 Mock Exam 2

This mock covers all of GST 102: what philosophy is, the philosophy of science, logic and symbols, valid and invalid arguments, syllogisms, fallacies and the laws of thought, creative and critical thinking, and philosophy and human existence. Sit it closed book, on paper, in one go. You need a pencil for the diagrams.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Write in full sentences, and give a reason for each answer: the marks are for the reasons. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Socrates at the motor park
<!-- q: open id="a3a6b7ad" marks="8" -->

(i) What is the Socratic method? (ii) A driver says, "Justice means giving everybody the same." Give a counterexample, repair the definition, and test it once more. (iii) What is the difference between how religion and philosophy give reasons? (8 marks)

<details><summary>Solution</summary>

**(i)** Searching for the truth by **asking questions that test each answer** (1 mark).

![A loop: define, break, repair, test again.](../../engineers-in-society/images/what-socratic.svg)

**(ii)** For example:

- **Counterexample:** a baby and a builder get the same plate of food (1 mark). One has too much, and the other goes hungry. It is the same, and it isn't just (1 mark).
- **Repair:** "Justice means giving each person what they **need**" (1 mark).
- **Test:** a lazy man needs money. Must the hard worker give him half of his pay (1 mark)?
- **Repair again:** "Justice means giving each person what is **fairly theirs**, by need and by work" (1 mark).

**(iii)** Religion accepts reasons from **faith, holy books and tradition** (1 mark). Philosophy accepts only reasons that can be **argued** for, with anybody (1 mark).

**Revise:** [[engineers-in-society/18-what-philosophy-is|What Philosophy Is]].

</details>

### (b) The woman who smells rain
<!-- q: open id="261202aa" marks="7" -->

A woman says that she can smell today whether it will rain tomorrow. She is right on 4 days in a row. In this season it rains on half of the days. (i) What is the chance of being right 4 times only by guessing? (ii) Is this enough to believe her? (iii) Describe a better test. (iv) Why must she agree to the rules of the test before it starts? (7 marks)

<details><summary>Solution</summary>

**(i)** Each guess is right half of the time.

$$\begin{aligned}
\text{Chance} &= \left(\frac12\right)^n &&\text{put } n = 4 \text{ in} \\
&= \frac12 \times \frac12 \times \frac12 \times \frac12 &&\text{multiply} \\
&= \mathbf{\frac{1}{16}}
\end{aligned}$$

Method (1 mark), answer (1 mark).

![Bars that halve with each guess.](../../engineers-in-society/images/phil-guess.svg)

**(ii)** **No** (1 mark). If 16 people guess, about one of them will do as well as she did, only by luck (1 mark).

**(iii)** Let her write her answer each evening for **30 days**, and give the paper to somebody else. Let a second person **only guess**, and compare the two (2 marks).

**(iv)** So that nobody can **invent an excuse** afterwards, such as "the wind was wrong". A claim that explains away every failure can't be tested (1 mark).

**Revise:** [[engineers-in-society/01-the-philosophy-of-science|The Philosophy of Science]].

</details>

## Question 2

### (a) The exam and the party
<!-- q: open id="3cff1a7b" marks="8" -->

Let $p$ mean "I study" and $q$ mean "I pass". (i) Write $p \to q$ and $\neg q \to \neg p$ in words. (ii) Show with a truth table that the two say the same thing. (iii) Name this rule: "If I study, I pass. I didn't pass. So I didn't study." (iv) "If I study, I pass. I didn't study. So I won't pass." Is this valid? Give a reason. (8 marks)

<details><summary>Solution</summary>

**(i)** "**If I study, I pass**" (1 mark), and "**If I don't pass, I didn't study**" (1 mark).

**(ii)** The last two columns are the same in every row, so they are **equivalent** (3 marks): two marks for the table, and one for saying why.

| $p$ | $q$ | $\neg q$ | $\neg p$ | $p \to q$ | $\neg q \to \neg p$ |
| :-: | :-: | :-: | :-: | :-: | :-: |
| T | T | F | F | **T** | **T** |
| T | F | T | F | **F** | **F** |
| F | T | F | T | **T** | **T** |
| F | F | T | T | **T** | **T** |

![Two sentences joined by an equals sign: the same thing said from both ends.](../../engineers-in-society/images/gst102-m2-contra.svg)

**(iii)** **Modus tollens** (1 mark).

**(iv)** **Invalid**: it denies the antecedent (1 mark). The exam may be easy, or I may know the subject already, so I can pass without studying (1 mark).

**Revise:** [[mathematics/02-discrete-math/02-logic|Logic]].

</details>

### (b) One case is enough
<!-- q: open id="8bb2fda6" marks="7" -->

(i) "Every number that ends in 3 is a prime number." Prove that this is false. (A prime number can be divided only by 1 and by itself.) (ii) "3, 13, 23, 43, 53 and 73 are all prime, so the claim is probably true." What kind of reasoning is this, and why did it fail? (iii) Give an argument about animals that is valid but not sound. (7 marks)

<details><summary>Solution</summary>

**(i)** Take **33** (1 mark). It ends in 3, and $33 = 3 \times 11$, so it isn't prime (1 mark). One **counterexample** is enough to break an *every* claim (1 mark).

![Six numbers with a tick, and 33 with a cross.](../../engineers-in-society/images/gst102-m2-primes.svg)

**(ii)** **Induction** (1 mark). The cases were real, but they were **picked**: 33 and 63 were left out. Many cases that agree never prove a rule (1 mark).

**(iii)** For example: "All animals can fly. A cow is an animal. So a cow can fly." The **shape** is right (1 mark), but the first **premise is false** (1 mark).

**Revise:** [[engineers-in-society/06-logic-and-arguments|Logic and Arguments]] and [[mathematics/02-discrete-math/03-proof-techniques|Proof Techniques]].

</details>

## Question 3

### (a) Nurses who sing
<!-- q: open id="8fd26a0c" marks="8" -->

Test with three circles: "All members of the choir can read music. Some nurses are members of the choir. So some nurses can read music." (i) Name S, P and M. (ii) Which premise do you draw first, and why? (iii) Draw it. (iv) Is it valid? (v) Does it follow that some nurses *can't* read music? (8 marks)

<details><summary>Solution</summary>

**(i)** **S** = nurses, **P** = people who can read music, **M** = members of the choir (2 marks). Give one mark if two are right.

**(ii)** The **all** premise (1 mark). It shades one half of the place where S and M overlap, so the cross for *some* knows where to stand (1 mark).

**(iii)** Shading (1 mark), and the cross in the middle (1 mark).

![Three circles. The part of the choir outside music readers is shaded, and a cross sits where all three overlap.](../../engineers-in-society/images/gst102-m2-choir.svg)

**(iv)** **Valid**: the cross is in S and in P (1 mark).

**(v)** **No.** *Some* means *at least one*. Perhaps all of them can (1 mark).

**Revise:** [[engineers-in-society/07-syllogisms|Syllogisms]].

</details>

### (b) Find the broken rule
<!-- q: open id="bacdebc9" marks="7" -->

For each argument, say whether it is valid. If it isn't, name the rule that it breaks. (a) "No lazy people are rich. No poets are lazy. So no poets are rich." (b) "All snakes bite. No dogs are snakes. So no dogs bite." (c) "No robots are alive. All these machines are robots. So no machines here are alive." (d) What are a major term and a minor term? (7 marks)

<details><summary>Solution</summary>

**(a)** **Invalid** (1 mark): **both premises are negative** (1 mark).

**(b)** **Invalid** (1 mark): *things that bite* is distributed in the conclusion, but **not in its premise** (1 mark). Dogs do bite.

**(c)** **Valid** (1 mark).

![Three arguments against the five rules.](../../engineers-in-society/images/gst102-m2-rules.svg)

**(d)** The **minor** term is the subject of the conclusion (1 mark). The **major** term is the predicate, what the conclusion says about the subject (1 mark).

**Revise:** [[engineers-in-society/07-syllogisms|Syllogisms]].

</details>

## Question 4

### (a) The town meeting
<!-- q: open id="55fffe88" marks="8" -->

A woman says, "Let us move the rubbish dump, because it is close to the well." Name the fallacy in each reply, and explain it: (a) "So she wants the whole town to be buried in rubbish!" (b) "What about the bad football pitch? Let's talk about that." (c) "Nobody has proved that the well is dirty, so it is clean." (d) Write one fair reply that is *against* her idea. (8 marks)

<details><summary>Solution</summary>

Name and reason, two marks each (6 marks):

- (a) **Straw man.** She asked to **move** the dump. She never said that.
- (b) **Red herring.** The pitch is another subject, and it pulls people away from the well.
- (c) **Appeal to ignorance.** Did anyone **test** the water? Not looking isn't the same as finding nothing.

![A real speaker, and a straw man that is easier to hit.](../../engineers-in-society/images/fal-straw.svg)

**(d)** For example: "The new place costs ₦6 million, and the dump is 400 metres from the well. Can we **test the water** first?" It speaks about **her reason** (1 mark), and gives a fact that can be checked (1 mark).

**Revise:** [[engineers-in-society/08-informal-fallacies|Informal Fallacies]].

</details>

### (b) Parts and wholes
<!-- q: open id="d2b8f75f" marks="7" -->

(i) What is the difference between a formal and an informal fallacy? (ii) Name the fallacy: (a) "Each wire in this cable is weak, so the cable is weak." (b) "Lagos is a rich city, so everyone in Lagos is rich." (c) "He is honest, because he says so, and an honest man doesn't lie." (iii) Is it a fallacy to believe your doctor about medicine? Why? (7 marks)

<details><summary>Solution</summary>

**(i)** A **formal** fallacy is a mistake in the **shape** of the argument (1 mark). An **informal** one is a mistake in **what it says** (1 mark).

**(ii)** One mark each (3 marks): (a) **composition**; (b) **division**; (c) **begging the question**, or circular reasoning.

![Light bricks make a heavy wall: what is true of the parts may not be true of the whole.](../../engineers-in-society/images/fal-parts.svg)

**(iii)** **No** (1 mark). The doctor speaks **inside** their own field, and most other doctors would agree (1 mark).

**Revise:** [[engineers-in-society/08-informal-fallacies|Informal Fallacies]].

</details>

## Question 5

### (a) Why is the library empty?
<!-- q: open id="797223d3" marks="8" -->

(i) What are the five whys for? (ii) The library is empty in the evening. Use the whys, with at least four steps, and end with an action. (iii) What must you do with each answer before you believe it? (iv) What is the difference between divergent and convergent thinking? (8 marks)

<details><summary>Solution</summary>

**(i)** To find the **real cause** of a problem, and not only its first sign (1 mark).

**(ii)** Steps that follow from each other (3 marks), for example:

1. Why is it empty? Students leave at six.
2. Why do they leave? It gets dark, and there is no light.
3. Why is there no light? The generator is off.
4. Why is it off? Nobody planned money for fuel in the evening.

**Action:** put evening fuel, or solar lamps, into the budget (1 mark).

![Five steps down from an empty library to a budget.](../../engineers-in-society/images/gst102-m2-library.svg)

**(iii)** **Check it**: go there at six, look, and ask (1 mark).

**(iv)** **Divergent** thinking opens from one question to many ideas (1 mark). **Convergent** thinking closes from many ideas to the best one (1 mark).

**Revise:** [[engineers-in-society/09-creative-and-critical-thinking|Creative and Critical Thinking]].

</details>

### (b) Which club project?
<!-- q: open id="e1e3c751" marks="7" -->

A club scores three projects from 1 to 5. Cost has weight 4, help to people has weight 5, and speed has weight 1. Tree planting: 5, 2, 4. Free lessons: 4, 4, 3. A football cup: 2, 2, 5. (i) Work out the three scores. (ii) Which one wins? (iii) The chairman wants to change the weights now, so that the cup wins. Name the bias, and say what is wrong. (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\text{Score} &= \text{cost} \times 4 + \text{help} \times 5 + \text{speed} \times 1 &&\text{put the values for the trees in} \\
&= 5 \times 4 + 2 \times 5 + 4 \times 1 &&\text{multiply, then add} \\
&= \mathbf{34}
\end{aligned}$$

$$\begin{aligned}
\text{Score} &= \text{cost} \times 4 + \text{help} \times 5 + \text{speed} \times 1 &&\text{put the values for the lessons in} \\
&= 4 \times 4 + 4 \times 5 + 3 \times 1 &&\text{multiply, then add} \\
&= \mathbf{39}
\end{aligned}$$

$$\begin{aligned}
\text{Score} &= \text{cost} \times 4 + \text{help} \times 5 + \text{speed} \times 1 &&\text{put the values for the cup in} \\
&= 2 \times 4 + 2 \times 5 + 5 \times 1 &&\text{multiply, then add} \\
&= \mathbf{23}
\end{aligned}$$

One mark for each score (3 marks).

![Three bars: lessons 39, trees 34, cup 23.](../../engineers-in-society/images/gst102-m2-club.svg)

**(ii)** The **free lessons** (1 mark).

**(iii)** **Confirmation bias**: he looks only for what agrees with him (1 mark). The weights say what matters, so they are agreed **before** scoring (1 mark). If they change until his favourite wins, the table decides nothing (1 mark).

**Revise:** [[engineers-in-society/09-creative-and-critical-thinking|Creative and Critical Thinking]].

</details>

## Question 6

### (a) A person among persons
<!-- q: open id="fa4855af" marks="8" -->

(i) Explain "I am because we are", and say from which part of the world this idea comes. (ii) Compare it with Descartes' "I think, therefore I am". (iii) Give one good thing and one danger of putting the community first. (iv) What does the Yoruba word *omoluabi* mean? (8 marks)

<details><summary>Solution</summary>

**(i)** A person becomes a person **among others**: through family, language and village (1 mark). It is **African** thought, known as Ubuntu in southern Africa, and John Mbiti of Kenya wrote the sentence (1 mark).

![One person alone, and the same person in a ring of people.](../../engineers-in-society/images/life-ubuntu.svg)

**(ii)** Descartes starts with **one mind**: my own thinking proves that I exist (1 mark). The African saying starts with the **group**: without the others there would be no *me* (1 mark).

**(iii)** Good: nobody is left **alone** when they are old or sick (1 mark). Danger: the group can **crush** a person who thinks differently (1 mark).

**(iv)** A person of **good character** (1 mark), who respects others, speaks well, works hard and is honest (1 mark).

**Revise:** [[engineers-in-society/10-philosophy-and-human-existence|Philosophy and Human Existence]].

</details>

### (b) The golden mean
<!-- q: open id="d59106d0" marks="7" -->

(i) What is character? (ii) Put these on a line from too little to too much, and name the virtue: shouting at everybody; never getting angry, even at cruelty. (iii) How does a person get a virtue, according to Aristotle? (iv) Give one thing that has no good middle, and say why. (7 marks)

<details><summary>Solution</summary>

**(i)** The set of **habits** that makes a person act in the same way again and again, even when nobody is looking (1 mark).

**(ii)** Too little: **never angry**, even at cruelty (1 mark). Too much: **shouting** at everybody (1 mark). The virtue in the middle is **patience**, or good temper: angry for the right reason, and no more than needed (1 mark).

![A line with no anger on the left, patience in the middle, and rage on the right.](../../engineers-in-society/images/gst102-m2-anger.svg)

**(iii)** By **doing** it again and again, as you learn football by playing (1 mark).

**(iv)** For example **theft** (1 mark). It is wrong in itself, so a "middle amount" of it is still wrong (1 mark).

**Revise:** [[engineers-in-society/10-philosophy-and-human-existence|Philosophy and Human Existence]].

</details>

## About this mock exam

No past paper for GST 102 is held, so the format is assumed: 2 hours, any four of six. In a question that asks what you think, give yourself the marks for any answer with a clear reason. Every truth table and syllogism is checked by `scripts/diagrams/gst102_mocks.py`.
