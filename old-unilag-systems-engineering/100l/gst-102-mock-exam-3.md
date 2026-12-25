---
id: 065d88c2-e857-4d61-97ae-ab1278974a21
kind: exam
minutes: 120
choose: 4
---

# GST 102 Mock Exam 3

This mock covers all of GST 102: what philosophy is, the philosophy of science, logic and symbols, valid and invalid arguments, syllogisms, fallacies and the laws of thought, creative and critical thinking, and philosophy and human existence. Sit it closed book, on paper, in one go. You need a pencil for the diagrams.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Write in full sentences, and give a reason for each answer: the marks are for the reasons. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) What do you really know?
<!-- q: open id="c093cd1a" marks="8" -->

(i) Give the old three-part definition of knowledge. (ii) Say whether each person **knows**, and which part is missing if they don't: (a) Kemi says "Heads!" before the coin falls, and it is heads. (b) Tayo read in a good book that a town has 3 schools, but a fourth opened last week. (iii) What did rationalists and empiricists disagree about? Name one thinker of each kind. (8 marks)

<details><summary>Solution</summary>

**(i)** Knowledge is **justified true belief** (1 mark): you believe it, it is true, and you have a good reason.

**(ii)**

- (a) Kemi **doesn't know** (1 mark). She has no **good reason**: it was luck (1 mark).
- (b) Tayo **doesn't know** (1 mark). His reason is good, but what he believes is not **true** any more (1 mark).

![Three circles: belief, truth and good reason. Knowledge is in the middle.](../../engineers-in-society/images/what-jtb.svg)

**(iii)** They disagreed about where the **surest knowledge** comes from (1 mark). Rationalists, such as **Descartes**, said reason (1 mark). Empiricists, such as **Locke** or Hume, said the senses (1 mark).

**Revise:** [[engineers-in-society/18-what-philosophy-is|What Philosophy Is]].

</details>

### (b) Where science stops
<!-- q: open id="b2dbd4ec" marks="7" -->

A new machine can read a baby's genes before it is born. (i) Give one question about it that science can answer, one that engineering must answer, and one that belongs to ethics. (ii) Give the scientific method as steps. (iii) In science, why is a theory not "only a guess"? (7 marks)

<details><summary>Solution</summary>

**(i)** One mark each (3 marks), for example:

- **Science:** how often does the machine read a gene correctly?
- **Engineering:** can we build one that is safe, and that a small clinic can pay for?
- **Ethics:** is it right to choose a baby by its genes?

**(ii)** Observe, guess a **hypothesis**, **predict**, test, compare, and keep, change or drop the guess (3 marks). Take one mark off for each missing step.

![Steps from observation to theory, with an arrow back when a test fails.](../../engineers-in-society/images/phil-steps.svg)

**(iii)** A theory is an explanation that has **passed many tests**. The guess is called a hypothesis (1 mark).

**Revise:** [[engineers-in-society/01-the-philosophy-of-science|The Philosophy of Science]].

</details>

## Question 2

### (a) The switch and the lamp
<!-- q: open id="909a4d34" marks="8" -->

Two switches, $p$ and $q$, control two lamps. Lamp 1 is on when **both** switches are on. Lamp 2 is on when **at least one** is on. (i) Write both lamps in symbols. (ii) Make one truth table for both. (iii) De Morgan's law says that $\neg(p \vee q)$ is the same as $\neg p \wedge \neg q$. Say it in words about lamp 2. (iv) "The fault is in the lamp or in the wire. It is not in the lamp. So it is in the wire." Name this rule. (8 marks)

<details><summary>Solution</summary>

**(i)** Lamp 1: $\boldsymbol{p \wedge q}$ (1 mark). Lamp 2: $\boldsymbol{p \vee q}$ (1 mark).

**(ii)** Two marks for each column of answers (4 marks); take one off for each mistake.

| $p$ | $q$ | $p \wedge q$ | $p \vee q$ |
| :-: | :-: | :-: | :-: |
| T | T | **T** | **T** |
| T | F | **F** | **T** |
| F | T | **F** | **T** |
| F | F | **F** | **F** |

![Four pairs of switches, with the two lamps for each pair.](../../engineers-in-society/images/gst102-m3-lamps.svg)

**(iii)** Lamp 2 is off exactly when **the first switch is off and the second one is off too** (1 mark).

**(iv)** **Disjunctive syllogism** (1 mark).

**Revise:** [[mathematics/02-discrete-math/02-logic|Logic]].

</details>

### (b) The detective's three steps
<!-- q: open id="6ebc129e" marks="7" -->

(i) Put this in standard form, and find the hidden premise: "Sade must be at home. Her light is on." (ii) What kind of reasoning is it: deduction, induction or inference to the best explanation? (iii) Give another explanation of the light. (iv) Prove by contradiction that there is no largest whole number. (7 marks)

<details><summary>Solution</summary>

**(i)**

- Premise: **Sade's light is on** (1 mark).
- Hidden premise: **when her light is on, she is usually at home** (1 mark).
- Conclusion: **Sade is at home.**

![The argument in standard form, with the hidden premise in a dashed box.](../../engineers-in-society/images/gst102-m3-sade.svg)

**(ii)** **Inference to the best explanation** (1 mark): from a sign to its cause.

**(iii)** She **forgot** to switch it off, or her sister is there (1 mark).

**(iv)** Suppose that there **is** a largest whole number, $N$ (1 mark). Then $N + 1$ is also a whole number, and it is larger than $N$ (1 mark). That **contradicts** what we supposed. So there is **no largest** whole number (1 mark).

**Revise:** [[engineers-in-society/06-logic-and-arguments|Logic and Arguments]] and [[mathematics/02-discrete-math/03-proof-techniques|Proof Techniques]].

</details>

## Question 3

### (a) Not all that glitters
<!-- q: open id="d21b3b1a" marks="8" -->

Test with three circles: "No cheap batteries last long. Some batteries in this shop are cheap batteries. So some batteries in this shop do not last long." (i) Name S, P and M. (ii) Draw it. (iii) Is it valid? (iv) Which kind of sentence, A, E, I or O, is each one? (8 marks)

<details><summary>Solution</summary>

**(i)** **S** = batteries in this shop, **P** = things that last long, **M** = cheap batteries (2 marks). Give one mark if two are right.

**(ii)** Shade all that M and P share (1 mark). Put the cross where S and M overlap. The half inside P is shaded, so the cross goes **outside P** (1 mark).

![Three circles. What cheap batteries and long-lasting things share is shaded, and the cross is in S and M, outside P.](../../engineers-in-society/images/gst102-m3-battery.svg)

**(iii)** **Valid** (1 mark): the cross is in S and outside P, so some S are not P (1 mark).

**(iv)** The first is **E**, the second **I**, and the conclusion **O** (2 marks). Give one mark if one is wrong.

**Revise:** [[engineers-in-society/07-syllogisms|Syllogisms]].

</details>

### (b) From the market to logic
<!-- q: open id="ddb819f8" marks="7" -->

(i) Change each sentence into one of the four kinds: (a) "Every trader pays the toll." (b) "Not all roads are safe." (c) "Only adults may drive." (ii) "Some traders are farmers. Some farmers are rich. So some traders are rich." Is it valid? (iii) Why does nothing follow from two *some* premises? (7 marks)

<details><summary>Solution</summary>

**(i)** One mark each (3 marks):

- (a) **All traders are people who pay the toll** (A).
- (b) **Some roads are not safe** (O).
- (c) **All people who may drive are adults** (A).

![Only members may enter means that all who enter are members.](../../engineers-in-society/images/syl-only.svg)

**(ii)** **Invalid** (1 mark). Change the words: "Some **men** are **tall people**. Some **tall people** are **women**. So some **men** are **women**." The premises are true, and the conclusion is false (1 mark).

**(iii)** Each cross sits **on a line** (1 mark). The farmers who trade and the farmers who are rich may be **different** farmers (1 mark).

**Revise:** [[engineers-in-society/07-syllogisms|Syllogisms]].

</details>

## Question 4

### (a) The salesman's speech
<!-- q: open id="067cde6d" marks="8" -->

"This water filter is the best, because no other one is as good (1). A famous singer uses it (2). If you don't buy it, your child will fall ill (3). Millions can't be wrong (4)!" (i) Name the four fallacies. (ii) What is left of the speech when you take them out? (iii) Give two reasons that would really support the filter, and one way to answer the man politely. (8 marks)

<details><summary>Solution</summary>

**(i)** One mark each (4 marks):

1. **Begging the question**: "best" and "none as good" are the same claim.
2. **Appeal to the wrong authority**: a singer isn't an expert on water.
3. **Appeal to emotion**: fear.
4. **Appeal to popularity**.

![Steps for a polite answer: repeat, find, ask, return.](../../engineers-in-society/images/fal-answer.svg)

**(ii)** **Nothing** (1 mark). Not one reason speaks about what the filter **does** to the water.

**(iii)** Two reasons (2 marks), for example: a **laboratory test** shows how many germs are left after filtering; it cleans 20 litres an hour and costs less than boiling. A polite answer: "**May I see the test of the water?**" (1 mark).

**Revise:** [[engineers-in-society/08-informal-fallacies|Informal Fallacies]].

</details>

### (b) Storks and babies
<!-- q: open id="f4364075" marks="7" -->

In a country, villages with more storks (large birds) have more babies born. (i) What does it mean to say that the two are correlated? (ii) Give the four possible explanations of any correlation. (iii) Large villages have more roofs for nests and more families. Which explanation fits, and what is the name of the mistake in "Storks bring babies"? (7 marks)

<details><summary>Solution</summary>

**(i)** They **go up and down together** (1 mark).

**(ii)** One mark each (4 marks):

1. A causes B: **storks** cause babies.
2. B causes A: **babies** bring storks.
3. **Something else** causes both.
4. It is only **luck**.

![A large village has more roofs and so more storks, and more families and so more babies.](../../engineers-in-society/images/gst102-m3-storks.svg)

**(iii)** Number 3: the **size of the village** causes both (1 mark). The mistake is **false cause** (1 mark).

**Revise:** [[engineers-in-society/08-informal-fallacies|Informal Fallacies]].

</details>

## Question 5

### (a) Twenty uses for a tyre
<!-- q: open id="4d12794f" marks="8" -->

(i) Give the four rules of brainstorming. (ii) Give four different uses for an old car tyre. (iii) Which rule did you need for the strangest one? (iv) Now use critical thinking: choose one of your uses, and ask two questions about it. (8 marks)

<details><summary>Solution</summary>

**(i)** One mark for each two rules (2 marks): **no judging** yet; **wild** ideas are welcome; go for **many**; **build** on the ideas of others.

**(ii)** Any four (4 marks), such as: a **swing**; a flower **pot**; the soles of **sandals**; a wall that holds back **soil**; a seat with rope round it.

![Four uses of an old tyre: swing, flower pot, sandals and a wall.](../../engineers-in-society/images/gst102-m3-tyre.svg)

**(iii)** **Wild ideas are welcome** (1 mark).

**(iv)** For example, for the sandals: "How long do they **last**, and is there anything **harmful** in the rubber?" (1 mark).

**Revise:** [[engineers-in-society/09-creative-and-critical-thinking|Creative and Critical Thinking]].

</details>

### (b) The bus company's promise
<!-- q: open id="306d39c3" marks="7" -->

A company says, "Our new brakes cut accidents by 50%!" Before, there were 8 accidents in 1 000 000 trips, and now there are 4. (i) Check the 50%. (ii) How many accidents in a million trips were avoided? (iii) The company tested the brakes only in the dry season. What is wrong? (iv) You own old brakes that cost you a lot last year. Is that a reason to keep them? Name the bias. (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\text{Cut} &= \frac{\text{before} - \text{after}}{\text{before}} \times 100 &&\text{put the values in} \\
&= \frac{8 - 4}{8} \times 100 &&\text{work it out} \\
&= \mathbf{50\%}
\end{aligned}$$

Working (1 mark), answer (1 mark).

**(ii)**

$$\begin{aligned}
\text{Avoided} &= \text{before} - \text{after} &&\text{put the values in} \\
&= 8 - 4 &&\text{subtract} \\
&= \mathbf{4 \text{ in } 1\,000\,000}
\end{aligned}$$

Answer (1 mark).

![Two bars: 8 before and 4 after, in a million trips.](../../engineers-in-society/images/gst102-m3-brakes.svg)

**(iii)** Dry roads have **fewer accidents anyway** (1 mark). The weather may explain the fall, and nobody knows how the brakes work on a **wet** road (1 mark).

**(iv)** **No** (1 mark). The money is gone, whether you keep them or not. This is the **sunk cost** bias (1 mark).

**Revise:** [[engineers-in-society/09-creative-and-critical-thinking|Creative and Critical Thinking]].

</details>

## Question 6

### (a) The question of evil
<!-- q: open id="6b54eb2c" marks="8" -->

(i) Set out the problem of evil in standard form. (ii) Give two answers that believers make, and say which premise each one attacks. (iii) Give one reply to one of these answers. (iv) Why should such a discussion be careful and respectful? (8 marks)

<details><summary>Solution</summary>

**(i)** Three premises and a conclusion (3 marks); take one off for each part that is missing:

- **1.** A perfectly good God would want to stop great evil.
- **2.** A God who can do everything could stop it.
- **3.** Great evil exists.
- **So** there is no God who is both perfectly good and able to do everything.

![The argument in standard form, and the place where most answers attack.](../../engineers-in-society/images/life-evil.svg)

**(ii)** Any two (2 marks), both against premise **1**: **free will** (a world with free people is better than one with puppets); **growth** (without pain there would be no courage); **our limits** (we may not see the reason, as a child doesn't understand the needle). One mark for naming the premise (1 mark).

**(iii)** Free will explains **murder**, but not an **earthquake** or malaria (1 mark).

**(iv)** For many people it isn't a puzzle but their **own loss**, and faith is part of who they are (1 mark).

**Revise:** [[engineers-in-society/10-philosophy-and-human-existence|Philosophy and Human Existence]].

</details>

### (b) "I'm just like that"
<!-- q: open id="9bf91133" marks="7" -->

A man shouts at his workers each day. He says, "I'm just like that. I can't change." (i) What does Sartre mean by "existence comes before essence"? (ii) Use it to answer the man. (iii) What would a determinist say? (iv) What do you think? Give a reason. (7 marks)

<details><summary>Solution</summary>

**(i)** We **exist first**, and then we become who we are through our **choices** (1 mark). A knife is planned before it is made; a person isn't (1 mark).

![For a knife the plan comes first. For a person, many choices make who they are.](../../engineers-in-society/images/life-essence.svg)

**(ii)** Nobody is "just like that". Each morning he **chooses** to shout (1 mark). "I can't change" is an excuse, which Sartre calls **bad faith** (1 mark).

**(iii)** Every event has a **cause** that fixes it. His genes, his home and his past made him shout, so perhaps he couldn't do otherwise (1 mark).

**(iv)** Any clear view (1 mark) with a **reason** (1 mark). For example: "His past makes it harder, but he doesn't shout at the governor. So he can stop himself when he wants to."

**Revise:** [[engineers-in-society/10-philosophy-and-human-existence|Philosophy and Human Existence]].

</details>

## About this mock exam

No past paper for GST 102 is held, so the format is assumed: 2 hours, any four of six. In a question that asks what you think, give yourself the marks for any answer with a clear reason. Every truth table and syllogism is checked by `scripts/diagrams/gst102_mocks.py`.
