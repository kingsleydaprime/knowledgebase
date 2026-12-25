---
id: 3dc94225-57ba-4584-9000-b3e6b5bf03ae
---

# Syllogisms

**With three circles and a pencil, you can test an argument that sounds perfect and find the hole in it.**

## Before you start
<!-- bite: b250f70d-4f50-4069-952b-56abaf45a798 -->

- You know premises, conclusions and validity: [[engineers-in-society/06-logic-and-arguments|Logic and Arguments]].

**What you will be able to do after this lesson:**

1. Name the three terms of a syllogism.
2. Say which of the four sentence types a statement is.
3. Test a syllogism with three circles.
4. Test it with five rules, and name the rule that it breaks.

## What a syllogism is
<!-- bite: 26c97bc4-3d3c-43e6-8520-39e46843476a -->

- All mangoes are fruits.
- All fruits have seeds.
- So all mangoes have seeds.

Two premises, one conclusion. Aristotle studied arguments like this one more than 2300 years ago, and gave them a name.

> **A syllogism is a deductive argument with exactly two premises and one conclusion, built from three terms.**

Say it: **SIL-o-jiz-um**. A **term** is the name of a group of things, such as *mangoes* or *fruits*.

**Think of it like this:** two people who don't know each other meet through a friend. The friend is the term that is in both premises. When the introduction is over, the friend goes home, and isn't in the conclusion.

**Where the picture stops working.** A friend who knows both people is always enough for them to meet. In logic, sharing a term is **not** always enough, as you'll soon see.

## The three terms
<!-- bite: a0f4d89b-cb77-4ab3-9da7-48916f515bd5 -->

Always start from the **conclusion**.

![The mango syllogism with the three terms coloured: mangoes is S, have seeds is P and fruits is M.](images/syl-terms.svg)

1. **Minor term (S):** the **subject** of the conclusion, what it talks about. Here: *mangoes*.
2. **Major term (P):** the **predicate** of the conclusion, what it says about S. Here: *things with seeds*.
3. **Middle term (M):** in both premises, and never in the conclusion. Here: *fruits*.

The premise with P in it is the **major premise**, and the one with S is the **minor premise**. In books the major premise is written first.

## The four kinds of sentence
<!-- bite: efb4db29-2c70-4a43-a89d-fcccf956850a -->

Every statement in a syllogism is one of four kinds. Each has a letter.

| Letter | Sentence | Example | Picture |
| :-: | :--- | :--- | :--- |
| **A** | All S are P | All nurses are workers | S has nothing outside P |
| **E** | No S are P | No nurses are robots | the two don't meet |
| **I** | Some S are P | Some nurses are tall | at least one is in both |
| **O** | Some S are not P | Some nurses are not tall | at least one S is outside P |

![Four pairs of circles for the sentences A, E, I and O. Shaded means empty, and a cross means that something is there.](images/syl-four.svg)

Two marks are used in the circles:

- **Shaded** means **empty**: nothing is there.
- A **cross ×** means that **something** is there.

In logic, **some** means *at least one*. It doesn't mean "not all". If all the nurses came, then it is also true that some came.

## Turning daily speech into the four kinds
<!-- bite: 134b9e55-5633-44b0-a52b-28c89d7e1a8d -->

People don't speak like logic books. Change the sentence first.

- "Every driver has a licence" → **All** drivers are people with a licence.
- "Snakes don't have legs" → **No** snakes are things with legs.
- "A few buses are late" → **Some** buses are late things.
- "Not every student eats breakfast" → **Some** students are **not** people who eat breakfast.
- "**Only** members may enter" → **All** people who may enter are members.

![The word "only" turns the sentence round: only members may enter means that all who enter are members.](images/syl-only.svg)

The last one is a famous trap. **Only turns the sentence round.** "Only members may enter" doesn't promise that all members may enter.

## The three-circle test
<!-- bite: 0c1b0202-4599-4449-869f-ab86596760eb -->

> **A Venn diagram is a drawing of overlapping circles that shows how groups share their members.**

![Three overlapping circles, S on the left, P on the right and M below.](images/syl-circles.svg)

1. Draw **three** circles that overlap: S, P and M.
2. Draw **only the premises**. If one of them begins with *all* or *no*, draw it first.
3. **Stop, and look.** Is the conclusion already there, without drawing anything more?
   - **Yes:** the syllogism is **valid**.
   - **No:** it is **invalid**.

Don't draw the conclusion. That would be like writing the answer into your own exam paper.

## Worked example 1: the mangoes
<!-- bite: d5bf429f-cf67-464d-9f15-babb904239ba -->

**Test: All fruits have seeds. All mangoes are fruits. So all mangoes have seeds.**

- **S** = mangoes, **P** = things with seeds, **M** = fruits.
- **All M are P:** shade the part of M that is outside P.
- **All S are M:** shade the part of S that is outside M.

![Three circles with the two premises shaded. The only part of S that is left is inside P.](images/syl-ex1.svg)

**Look:** which part of S is still open? Only the middle, and it is inside P. So all S are P. The conclusion is already there. **Valid.**

This is the most famous shape of all: **All M are P; all S are M; so all S are P.** All three sentences are of the kind A, so it was given a name with three A's: **Barbara**.

## Worked example 2: thieves and students
<!-- bite: 20824976-a3ed-4e1a-9d20-801a243ace1f -->

**Test: All thieves run at night. All night students run at night. So all night students are thieves.**

- **S** = night students, **P** = thieves, **M** = people who run at night.
- **All P are M:** shade the part of P that is outside M.
- **All S are M:** shade the part of S that is outside M.

![Three circles. S still has an open part inside M and outside P, so the conclusion doesn't follow.](images/syl-ex2.svg)

**Look:** S still has an open part that is inside M and **outside P**. Night students can be there who aren't thieves. **Invalid.**

Two groups share something, and that is all. My goat and my aunt both breathe. This mistake is called the **undistributed middle**, and it is behind many false accusations.

## Worked example 3: with a "no"
<!-- bite: 70bf41b0-b243-4828-a0b9-dbba6b8fd30d -->

**Test: No reptiles have fur. All snakes are reptiles. So no snakes have fur.**

- **S** = snakes, **P** = things with fur, **M** = reptiles.
- **No M are P:** shade everything that M and P share.
- **All S are M:** shade the part of S that is outside M.

![Three circles. The whole overlap of S and P is shaded.](images/syl-ex3.svg)

**Look:** the whole overlap of S and P is shaded, so there is nothing in both. No S are P. **Valid.**

## Worked example 4: with a "some"
<!-- bite: 4308a4d8-4579-4743-a142-320fe6aa0078 -->

**Test: All engineers can count. Some women are engineers. So some women can count.**

- **S** = women, **P** = people who can count, **M** = engineers.
- **All M are P** goes first: shade the part of M that is outside P.
- **Some S are M:** put a cross in the overlap of S and M. One half of it is shaded, so the cross must go into the other half, which is **inside P**.

![Three circles. The cross sits in the middle, inside S, M and P.](images/syl-ex4.svg)

**Look:** the cross is in S **and** in P. Some S are P. **Valid.** That is why *all* and *no* go first: they show the cross where to stand.

## When the cross sits on a line
<!-- bite: f1ec1f2a-e5e5-4791-a3ac-a0bbf1a52054 -->

**Test: Some doctors are singers. Some singers are rich. So some doctors are rich.**

Here nothing is shaded, so nothing tells the cross where to stand. The first cross could be a doctor who sings and is rich, or one who isn't. You must put it **on the line** between the two parts.

![Three circles with two crosses on lines. Neither is surely in the overlap of S and P.](images/syl-line.svg)

A cross on a line means "I don't know which side". The conclusion isn't there. **Invalid.** From two *some* premises, nothing ever follows.

## Distributed terms
<!-- bite: 94694994-32ec-41a9-b45e-aff9ab8fccfe -->

There is a second test that needs no drawing. It needs one new idea.

> **A term is distributed in a statement if the statement says something about every member of its group.**

| Kind | Statement | S | P |
| :-: | :--- | :--- | :--- |
| **A** | All S are P | **distributed** | not |
| **E** | No S are P | **distributed** | **distributed** |
| **I** | Some S are P | not | not |
| **O** | Some S are not P | not | **distributed** |

"All goats are animals" speaks about **every** goat, but not about every animal. "No goats are fish" speaks about every goat **and** every fish.

![A hand that covers the whole group for distributed, and only a part of the group for not distributed.](images/syl-dist.svg)

An easy way to remember it: **A** gives the subject, **E** gives both, **I** gives neither, **O** gives the predicate.

## The five rules
<!-- bite: a109d44f-c9fe-4614-b868-e615b73f618c -->

A syllogism is valid if it keeps **all** of these. If it breaks one, it is invalid.

1. The **middle term** is distributed at least **once**.
2. A term that is distributed in the **conclusion** is distributed in its **premise**.
3. The premises aren't **both negative** (E or O).
4. If one premise is negative, the conclusion is negative; and a negative conclusion needs a negative premise.
5. Two *all/no* premises can't give a *some* conclusion.

![Five boxes with the five rules in short words.](images/syl-rules.svg)

Why rule 5? "All ghosts are spirits" can be true even if there are no ghosts. *Some* says that at least one exists. You can't pull a real thing out of two sentences that never promised one.

## Worked example 5: test with the rules
<!-- bite: 4d8278de-6eea-4d8a-83b0-c81cde25d931 -->

**(a) No cats are dogs. No dogs are birds. So no cats are birds. (b) All lions are strong. No goats are lions. So no goats are strong. (c) All pilots are trained people. Some women are pilots. So some women are trained people.**

- **(a)** Both premises are negative. It breaks **rule 3**. **Invalid**, although the conclusion happens to be true.
- **(b)** The conclusion, "No goats are strong", is of the kind E, so *strong* is distributed there. In "All lions are strong" it isn't. It breaks **rule 2**. **Invalid.** An elephant is strong, and it isn't a lion.
- **(c)** The middle term is *pilots*. In "All pilots are…" it is distributed. The conclusion is of the kind I, so nothing in it is distributed. No premise is negative. One premise begins with *some*, so rule 5 is fine. **Valid.**

![A table with the five rules and a tick or a cross for each argument.](images/syl-ex5.svg)

Use the circles when you have time, and the rules to check. The two tests always agree.

## Two cousins of the syllogism
<!-- bite: f49123b7-2d0c-458e-a8ea-25566a2f2cb8 -->

Not every two-step argument is about groups.

- **Hypothetical syllogism** (with *if*): If it rains, the road floods. If the road floods, the market closes. So **if it rains, the market closes**. The steps join like a chain.
- **Disjunctive syllogism** (with *or*): The fault is in the plug or in the wire. It isn't in the plug. So **it is in the wire**. You cross out one choice and keep the other.

![A chain with three links for if, and two boxes with one crossed out for or.](images/syl-cousins.svg)

Mechanics use the second one all day. It is only as good as the first premise: was it *really* one of those two?

## Check your understanding
<!-- bite: df41a23f-a6ca-4f64-af4f-c8571d6ba960 -->

1. <!-- q: mcq id="cde57e70" -->
   "All tailors are workers. All workers are tired people. So all tailors are tired people." Which one is the middle term?

   - [ ] tailors
   - [x] workers
   - [ ] tired people
   - [ ] all

   <details><summary>Answer</summary>

   It is in both premises, and it isn't in the conclusion.

   </details>

2. <!-- q: mcq id="69763ba4" -->
   "Not every teacher drinks tea." Which kind of sentence is it?

   - [ ] A: All S are P
   - [ ] E: No S are P
   - [ ] I: Some S are P
   - [x] O: Some S are not P

   <details><summary>Answer</summary>

   It says that at least one teacher doesn't drink tea.

   </details>

3. <!-- q: gap id="c7ef3766" answers="shaded;cross" -->
   In a Venn diagram, a part with nothing in it is ___, and a part with at least one thing in it gets a ___.

   <details><summary>Answer</summary>

   Shaded, then a cross.

   </details>

4. <!-- q: mcq id="0b3b688b" -->
   "Only adults may vote." What does it mean?

   - [ ] All adults may vote
   - [x] All people who may vote are adults
   - [ ] No adults may vote
   - [ ] Some adults may not vote

   <details><summary>Answer</summary>

   *Only* turns the sentence round. An adult who isn't registered may not vote, and the sentence is still true.

   </details>

5. <!-- q: open id="ef2ee7b8" -->
   Why must you not draw the conclusion in the circles?

   <details><summary>Answer</summary>

   The question is whether the premises alone already show it. If you draw the conclusion yourself, it will always be there, and every argument would look valid.

   </details>

6. <!-- q: open id="a1583d66" -->
   "All corrupt people have big houses. My neighbour has a big house. So my neighbour is corrupt." Explain the mistake to a friend, without any logic words.

   <details><summary>Answer</summary>

   The first sentence is about corrupt people, and says that they have big houses. It doesn't say that only corrupt people have them. A nurse who saved for thirty years may have one too. Having one thing in common doesn't put two people in the same group.

   </details>

## Check your understanding: worked problems
<!-- bite: 9768e651-d09d-45b2-a66a-acec4687895f -->

1. <!-- q: mcq id="cba818c0" -->
   Test with three circles: "No plastics are metals. All spoons in this box are plastics. So no spoons in this box are metals."

   - [x] Valid
   - [ ] Invalid: the middle term is not distributed
   - [ ] Invalid: both premises are negative
   - [ ] Invalid: nothing follows from "no"

   <details><summary>Answer</summary>

   S = spoons in this box, P = metals, M = plastics. Shade what M and P share. Shade the part of S that is outside M. All that S and P share is now shaded, so no S are P.

   </details>

2. <!-- q: mcq id="ced921b1" -->
   Which rule does this break? "All birds have wings. All aeroplanes have wings. So all aeroplanes are birds."

   - [x] The middle term must be distributed at least once
   - [ ] The premises can't both be negative
   - [ ] A negative premise needs a negative conclusion
   - [ ] Two "all" premises can't give a "some" conclusion

   <details><summary>Answer</summary>

   The middle term is *things with wings*. In both premises it stands after *are*, in an A sentence, so it is never distributed.

   </details>

3. <!-- q: mcq id="152f8544" -->
   "Some farmers are teachers. All teachers can read. So some farmers can read." What is right?

   - [x] It is valid
   - [ ] It is invalid, because of the word "some"
   - [ ] It is invalid, because the middle term is not distributed
   - [ ] It isn't a syllogism

   <details><summary>Answer</summary>

   S = farmers, P = people who can read, M = teachers. "All M are P" shades the part of M outside P, so the cross for "some S are M" lands inside P.

   </details>

## Flashcards
<!-- bite: 2a37da64-782f-43f1-a95c-15b76591b453 -->

1. <!-- card: id="8299c23f" --> What is a syllogism?

   <details><summary>Answer</summary>

   A deductive argument with exactly two premises and one conclusion, built from three terms.

   </details>

2. <!-- card: id="378cfdd4" --> How do you find the middle term?

   <details><summary>Answer</summary>

   It is in both premises, and not in the conclusion.

   </details>

3. <!-- card: id="6a4245f8" --> What are the four kinds of sentence?

   <details><summary>Answer</summary>

   A: all S are P. E: no S are P. I: some S are P. O: some S are not P.

   </details>

4. <!-- card: id="971aa585" --> What does "some" mean in logic?

   <details><summary>Answer</summary>

   At least one.

   </details>

5. <!-- card: id="f84ccf03" --> What are the steps of the circle test?

   <details><summary>Answer</summary>

   Draw three circles, draw only the premises with all and no first, then look if the conclusion is already there.

   </details>

6. <!-- card: id="11e082af" --> When is a term distributed?

   <details><summary>Answer</summary>

   When the statement says something about every member of its group.

   </details>

7. <!-- card: id="e8ae0a11" --> What is the undistributed middle?

   <details><summary>Answer</summary>

   The mistake of linking two groups only because both share something.

   </details>

## Before moving on
<!-- bite: 156e9124-7175-444b-ac27-f93ecf4e10c9 -->

You are done when you can, with the lesson closed:

- [ ] Find S, P and M in any syllogism.
- [ ] Draw the four kinds of sentence.
- [ ] Test one valid and one invalid syllogism with circles.
- [ ] Give the five rules.

These mistakes are in the **shape**. But most bad arguments that you meet in a day have a good shape and a rotten inside. **Next:** [[engineers-in-society/08-informal-fallacies|Informal Fallacies]].

## Related
<!-- bite: 8641096f-fc02-4050-af31-592db9081784 -->

- [[mathematics/02-discrete-math/02-logic|Logic]]: *if* and *or* with symbols

## About this lesson
<!-- bite: 791b2e6c-80c0-4f22-9faa-811e6e0d88ef -->

**Level:** Foundation. **Covers:** the three terms, the sentences A, E, I and O, daily speech, Venn diagrams, distribution, the five rules, and hypothetical and disjunctive syllogisms. **Sources:** Aristotle's *Prior Analytics*; the circles are John Venn's (1880). The modern reading is used, in which *all S are P* doesn't promise that any S exists. A few older books leave out rule 5. Every example is tested by a program that tries every possible world: `scripts/diagrams/philosophy_logic.py`.
