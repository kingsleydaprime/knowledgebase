---
id: 59fa5e2c-8239-443c-9a8c-23af24860226
---

# The Case for Logic

**First-order logic can talk about things and how they are related, which plain true-or-false sentences cannot do.**

## Before you start
<!-- bite: 978a8f79-f22e-4bf5-b9e1-be7af88eda57 -->

Read [[artificial-intelligence/06-logic-and-knowledge/01-representing-knowledge|Representing Knowledge]] first. You need propositions, connectives and truth values. For the predicate-logic recap, see the predicate section of [[mathematics/02-discrete-math/02-logic|Logic]].

After this lesson you will be able to:

1. say what propositional logic cannot express, and what predicates, terms and variables add;
2. translate simple English sentences about objects into first-order logic, using $\forall$ and $\exists$ correctly;
3. evaluate a ground atom and a quantified sentence in a small model, naming witnesses and counterexamples;
4. explain why the order of quantifiers changes meaning.

## What the case for logic is
<!-- bite: 62cda091-3a2b-405b-ab88-f31666da710a -->

Logic is a good language for knowledge for three reasons. First, **meaning is exact**: a sentence is true or false in a described world, with no room for two readers to take it differently. Second, **it scales to objects**: predicates and variables let one sentence cover many things — "every student passed" is one sentence, not one per student. Third, **it supports checking**: whether a sentence follows from a knowledge base is a mechanical question with a definite answer, which the next lesson turns into a procedure. Frames and semantic nets are quicker to sketch; none of the four notations from last lesson matches logic on all three.

## Think of it like this
<!-- bite: 66f78421-ce28-483a-8ceb-8dd575437b8f -->

Think of describing a party. Propositional logic can only say whole-party statements: "everyone is happy", "someone is singing". First-order logic lets you name the guests and say things about each one: "Ana is tall", "every guest who arrived late is already eating", "somebody here knows Ben". The second description is longer to write — and it is the only one that can answer "who, exactly?".

**Where the analogy stops working.** At a party, "happy" is fuzzy and everyone understands it differently. In logic, every predicate must be settled exactly in the world being described: for each object, either the predicate holds or it does not. There is no fuzzy middle — that precision is bought with the effort of saying exactly what you mean.

## What propositions cannot say
<!-- bite: 4d4ae3ca-557f-43f4-bf98-aa1ee1992199 -->

Propositional letters hide their subjects. $P$ = "Ana is tall" and $Q$ = "Ben is tall" are unrelated letters: the logic cannot see that both are about tallness, cannot reuse one pattern for both, and cannot say "everyone is tall" without a letter per person, forever. It also cannot express relationships: "Ana loves Ben" as a single letter $R$ says nothing about who loves whom.

Three ingredients fix this:

1. **Predicates** name properties and relations: $\text{Tall}(x)$, $\text{Loves}(x, y)$.
2. **Terms** name objects: constants such as $\text{Ana}$, variables such as $x$, and **function terms** such as $\text{MotherOf}(x)$ that build new names from old ones.
3. **Quantifiers** say how much: $\forall x$ means "for every object $x$", and $\exists x$ means "there exists an object $x$ such that".

An atom with no variables, like $\text{Loves}(\text{Ana}, \text{Ben})$, is a **ground atom**: it is simply true or false in a given world.

## Translating English into logic
<!-- bite: 0393adb2-6da4-440d-a22c-f9c0b8cbb73a -->

Two patterns do most of the work. Watch how the connective changes with the quantifier — this is the classic trap:

1. **Every** $\to$ implication: "every student passed" is $\forall x\ (\text{Student}(x) \to \text{Passed}(x))$. The implication says: *if* something is a student, *then* it passed. Non-students are covered vacuously.
2. **Some** $\to$ conjunction: "some bird cannot fly" is $\exists x\ (\text{Bird}(x) \wedge \neg\text{CanFly}(x))$. The conjunction says: *there is* a thing that is a bird *and* cannot fly.

Swap them and the meaning breaks: $\forall x\ (\text{Bird}(x) \wedge \neg\text{CanFly}(x))$ claims everything in the world is a flightless bird, and $\exists x\ (\text{Student}(x) \to \text{Passed}(x))$ is satisfied by any single non-student, vacuously. The test is always: what would make this sentence false?

## Models with objects in them
<!-- bite: bcc9b7ef-8f1d-4de2-b474-4dfda1864b20 -->

A world for first-order logic is a **model**: a domain of objects, plus a fixed list of which ground atoms are true. To evaluate a sentence, check it against that list:

1. A ground atom is true exactly when it is on the list.
2. $\forall x\ \phi(x)$ is true when $\phi$ holds for **every** object in the domain — one failure, with that object as a counterexample, makes it false.
3. $\exists x\ \phi(x)$ is true when $\phi$ holds for **some** object — one success, with that object as a witness, is enough.

That checking procedure is the whole semantics. The worked examples run it on a four-person model small enough to see every case.

## Worked example 1: translating three sentences
<!-- bite: c06edf6e-e131-4046-8a41-e8b5aa922b3f -->

**What we know:** the sentences "every student in the class passed", "some bird cannot fly" and "Ana loves Ben". **What we want:** a logic sentence for each.

Apply the two patterns. "Every student passed" matches the every pattern: $\forall x\ (\text{Student}(x) \to \text{Passed}(x))$. "Some bird cannot fly" matches the some pattern: $\exists x\ (\text{Bird}(x) \wedge \neg\text{CanFly}(x))$. "Ana loves Ben" names two constants and no variable: $\text{Loves}(\text{Ana}, \text{Ben})$, a ground atom.

**Answer:** the three sentences in the picture, in that order — a general rule, an existence claim, and a ground fact.

## Seeing example 1
<!-- bite: d6e19ad3-3729-401d-b0ac-5dda71d63162 -->

The three sentences and their translations:

![Three English sentences with their first-order logic translations: every student in the class passed as for all x, student of x implies passed of x; some bird cannot fly as there exists x with bird of x and not can-fly of x; Ana loves Ben as the ground atom Loves(Ana, Ben).](../images/lg-translations.svg)

## Worked example 2: evaluating sentences in a model
<!-- bite: 98e88f03-eb00-46e3-ab76-02bf97867412 -->

**What we know:** the domain is Ana, Ben, Cy and Dee. $\text{Tall}$ holds for Ana and Ben only. $\text{Loves}$ holds for (Ana, Ben), (Ben, Ana), (Ben, Cy), (Cy, Dee) and (Dee, Dee) — each filled cell in the picture.

**What we want:** the value of $\forall x\ \text{Tall}(x)$, of $\exists x\ \text{Tall}(x)$, and of $\text{Loves}(\text{Ben}, \text{Cy})$.

Check each against the list. $\text{Loves}(\text{Ben}, \text{Cy})$ is on the list: **true**. $\forall x\ \text{Tall}(x)$ needs every person tall, but Cy is not: **false**, with Cy (or Dee) as a counterexample. $\exists x\ \text{Tall}(x)$ needs one tall person, and Ana is tall: **true**, with Ana as witness.

## Seeing example 2
<!-- bite: f338568d-3d65-4b5c-b03f-308dcc883e67 -->

The model itself, with the tall people marked:

![A four person model with Ana, Ben, Cy and Dee: Ana and Ben are marked tall, and a grid shows the true Loves pairs Ana loves Ben, Ben loves Ana and Cy, Cy loves Dee and Dee loves Dee, one filled cell per true statement.](../images/lg-model-matrix.svg)

## Worked example 3: quantifier order
<!-- bite: 624b5fd5-ca5e-4814-b18f-111fe473ad21 -->

**What we know:** the same model. **What we want:** $\forall x\ \exists y\ \text{Loves}(x, y)$ and $\exists y\ \forall x\ \text{Loves}(x, y)$ — "everyone loves someone" against "someone is loved by everyone".

For the first, go person by person and find a witness for each: Ana loves Ben; Ben loves Ana (and Cy); Cy loves Dee; Dee loves Dee. Every row has a filled cell, so the sentence is **true**.

For the second, we need one person loved by all four. Count the filled cells per column: Ana, Ben and Cy are each loved once, Dee twice. Nobody reaches 4, so the sentence is **false** — even though the previous one was true. The order of the quantifiers changed the claim: in the first, each person may have a different witness; in the second, one witness must serve everybody.

## Seeing example 3
<!-- bite: 0b03d18b-18ee-40eb-8684-d3a02e9adb81 -->

Each row's first witness highlighted, with the column counts below:

![The loves grid with the first loved person in each row highlighted and loved-by counts of 1, 1, 1 and 2 under the columns, showing everyone loves someone is true while someone loved by everyone is false because no column reaches 4.](../images/lg-quantifier-order.svg)

## Worked example 4: ground instances
<!-- bite: d09a2bd4-87bb-49ea-a195-d5ca82aacf84 -->

**What we know:** the same domain. $\text{Student}$ holds for Ana and Ben; $\text{Graduate}$ holds for Ana and Cy. **What we want:** the value of $\forall x\ (\text{Student}(x) \to \text{Graduate}(x))$.

Substitute each person in turn. Ana: true $\to$ true = true. Ben: true $\to$ false = **false**. Cy: false $\to$ true = true. Dee: false $\to$ false = true, vacuously.

**Answer: false**, because Ben is a student who is not a graduate — one false ground instance sinks a universal sentence, just as one counterexample did in example 2.

## Seeing example 4
<!-- bite: 82f84154-77b8-4997-b69b-a2e6919b4514 -->

The four ground instances, computed one by one:

![A table of the four ground instances of student implies graduate over Ana, Ben, Cy and Dee: Ana true implies true, Ben true implies false, Cy false implies true and Dee false implies false, with Ben the false instance.](../images/lg-ground-instances.svg)

## Terms used in this lesson
<!-- bite: 0a93b31b-9898-4860-9ab6-e660c5186c1c -->

1. **Predicate**: This is a name for a property or relation, such as $\text{Tall}(x)$ or $\text{Loves}(x, y)$, applied to terms.
2. **Term**: This is a name for an object: a constant, a variable, or a function term such as $\text{MotherOf}(x)$.
3. **Ground atom**: This is an atom with no variables, like $\text{Loves}(\text{Ana}, \text{Ben})$, true or false outright in a model.
4. **Domain**: This is the set of objects a model talks about.
5. **Quantifier**: This is $\forall$ ("for every") or $\exists$ ("there exists"), binding a variable in a sentence.
6. **Witness**: This is an object that makes an existential claim true. A **counterexample** is an object that makes a universal claim false.
7. **Ground instance**: This is what a sentence containing a variable becomes when one object is substituted for that variable.

## Common pitfalls and traps
<!-- bite: 8001f5c6-71e5-45e4-a4b2-5c00460a7e9e -->

- **Swapping the patterns.** “Every” takes $\to$ and “some” takes $\wedge$. $\exists x\ (\text{Student}(x) \to \text{Passed}(x))$ is nearly always true and says almost nothing.
- **Reading $\forall x\ \exists y$ as $\exists y\ \forall x$.** The witness may change with $x$ in the first; the second demands one witness for all. Example 3 separates them.
- **Forgetting vacuous truth.** $\forall x\ (\text{Student}(x) \to \text{Passed}(x))$ says nothing about non-students — their instances are true whatever they did.
- **Treating a variable as a name.** $x$ ranges over the domain; only constants like $\text{Ana}$ name one object.
- **Checking a universal claim by examples that pass.** One counterexample settles it; ten confirming instances settle nothing.

## Check your understanding
<!-- bite: 07682456-3218-4f44-985b-512350b81585 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a1cc6820" -->
   Which of these is a ground atom?

   - [x] $\text{Loves}(\text{Ana}, \text{Ben})$
   - [ ] $\text{Loves}(x, \text{Ben})$
   - [ ] $\forall x\ \text{Loves}(x, \text{Ben})$
   - [ ] $\text{Loves}(y, z)$

   <details><summary>Answer</summary>

   $\text{Loves}(\text{Ana}, \text{Ben})$: both arguments are constants, so there is no variable left to bind or substitute.

   </details>

2. <!-- q: exact id="579458bb" answer="false" accept="F" -->
   The domain is Ada, Bob and Cid, and $\text{Tall}$ holds only for Ada. What is $\forall x\ \text{Tall}(x)$?

   <details><summary>Answer</summary>

   False. Bob (and Cid) is a counterexample: $\text{Tall}(\text{Bob})$ does not hold.

   </details>

3. <!-- q: gap id="90a99a9c" answers="universal|for-all|for all" -->
   The quantifier $\forall$ is called the ___ quantifier.

   <details><summary>Answer</summary>

   Universal (for all). Its partner $\exists$ is the existential quantifier.

   </details>

4. <!-- q: mcq id="1fd09f8c" -->
   $\exists y\ \forall x\ \text{Loves}(x, y)$ says:

   - [ ] everyone loves someone
   - [x] someone is loved by everyone
   - [ ] everyone is loved by someone
   - [ ] somebody loves everybody

   <details><summary>Answer</summary>

   Someone is loved by everyone: there is one $y$ such that every $x$ loves that $y$.

   </details>

5. <!-- q: open id="72d7703c" -->
   Why is “some bird cannot fly” written $\exists x\ (\text{Bird}(x) \wedge \neg\text{CanFly}(x))$ and not with an implication?

   <details><summary>Answer</summary>

   The some-pattern needs a witness that is both a bird and unable to fly, which is a conjunction. With $\to$, any non-bird would satisfy the sentence vacuously, so it would claim almost nothing.

   </details>

## Check your understanding: worked problems
<!-- bite: a76d8dd3-c041-495f-b7c9-194bea46188a -->

Use the model given in each question. Work it out before opening the answer.

1. <!-- q: exact id="a06f9e01" answer="true" accept="T" -->
   The domain is Ada, Bob and Cid. $\text{Loves}$ holds for (Ada, Bob), (Bob, Cid) and (Cid, Ada) and nothing else. What is $\forall x\ \exists y\ \text{Loves}(x, y)$?

   <details><summary>Answer</summary>

   True. Ada loves Bob, Bob loves Cid and Cid loves Ada, so every person has a witness.

   </details>

2. <!-- q: exact id="175b34e3" answer="false" accept="F" -->
   In that same model, what is $\exists y\ \forall x\ \text{Loves}(x, y)$?

   <details><summary>Answer</summary>

   False. Each person is loved by exactly one of the three, by nobody all three.

   </details>

3. <!-- q: exact id="949ef97f" answer="2" -->
   The domain is Ana, Ben, Cy and Dee, and $\text{Student}$ holds for Ana and Ben only. In how many of the four ground instances of $\text{Student}(x)$ is the instance true?

   <details><summary>Answer</summary>

   2: $\text{Student}(\text{Ana})$ and $\text{Student}(\text{Ben})$.

   </details>

4. <!-- q: exact id="b68a7a1d" answer="true" accept="T" -->
   $\text{Loves}$ holds for (Ana, Ben), (Ben, Ana), (Ben, Cy), (Cy, Dee) and (Dee, Dee). What is $\text{Loves}(\text{Ben}, \text{Cy})$?

   <details><summary>Answer</summary>

   True. (Ben, Cy) is one of the listed pairs.

   </details>

5. <!-- q: sketch id="9dbb54c0" -->
   Draw the model for Ada, Bob and Cid where $\text{Loves}$ holds for (Ada, Bob), (Bob, Cid) and (Cid, Ada): a grid with rows and columns Ada, Bob, Cid, a filled cell for each true pair, and the first witness in each row marked.

   <details><summary>Answer</summary>

   ![Answer model grid for Ada, Bob and Cid in a loves cycle: Ada loves Bob, Bob loves Cid and Cid loves Ada, with one filled cell in each row and no full column.](../images/lg-model-sketch.svg)

   **What to check in your drawing**

   - Exactly three filled cells: (Ada, Bob), (Bob, Cid), (Cid, Ada).
   - One filled cell in every row, so $\forall x\ \exists y$ holds.
   - No column full, so $\exists y\ \forall x$ fails.
   - Row and column labels kept: without them the cells mean nothing.

   </details>

## Practice — independent task
<!-- bite: dd38f40f-b1f3-4cf6-8209-a38515907b7f -->

On paper, about a small class:

1. Translate these into logic: “every student enrolled in computer science passed”, “some student failed”, “Ana is enrolled in computer science”.
2. Build a model with three students of your choosing: fix who is enrolled in computer science and who passed, as lists.
3. Evaluate your three sentences in your model, naming the witness or counterexample each time.

**Done when** all three translations use the right pattern ($\to$ under $\forall$, $\wedge$ under $\exists$), your model’s lists are written out in full, and each evaluation cites the object that settles it.

## Tradeoffs, limits and extensions
<!-- bite: 431b0dda-0614-4997-88b8-54a4b3e0e1f9 -->

First-order logic buys expressiveness at a price. Checking a sentence by enumerating the domain works only for small, finite worlds; over large or infinite domains there is no list to check against, so truth has to be *derived* from other sentences instead — the next lesson. The logic here also has no degrees: a predicate either holds or not, so “probably raining” needs machinery this section does not build. And equality ($x = y$), which later lessons need, has been left out so far; it extends the same semantics rather than replacing it.

## Before moving on
<!-- bite: 701f5fb1-bb91-470e-abbf-34ec26d04c5a -->

You're done when you can translate “every” and “some” sentences without swapping their connectives, evaluate quantified sentences in a small model with witnesses, and say why quantifier order matters.

Recap: predicates and terms let sentences talk about objects; $\forall$ asks for every object, $\exists$ asks for one; “every” pairs with $\to$, “some” with $\wedge$; and a model — a domain plus true ground atoms — settles every sentence by witnesses and counterexamples.

**Next:** [[artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge|Reasoning with Knowledge]] puts the sentences to work: deriving new facts from a knowledge base by inference rules, instead of checking them against a given world.

## Related
<!-- bite: d241db32-5737-4f57-96bc-2bd3a6a255f1 -->

- [[artificial-intelligence/06-logic-and-knowledge/01-representing-knowledge|Representing Knowledge]]: the previous lesson, propositions and truth tables.
- [[mathematics/02-discrete-math/02-logic|Logic]]: predicate logic and quantifier order in the maths subject.

## About this lesson
<!-- bite: f325cce0-0adf-48aa-8b36-096ee7529b38 -->

**Level:** introductory. Lesson 2 of section 06 (logic and knowledge). It covers why logic is a good language for knowledge, predicates, terms and variables, quantifiers and their translation patterns, evaluation in a small model, ground instances, and quantifier order.

**Source:** planned from the SSG 524 (Automated Reasoning) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Every model value, witness, count and quiz answer is computed and asserted by `scripts/diagrams/ai_logic.py`.
