---
id: fe877e25-4f89-4d19-a134-c909388e5fc1
---

# Parsing 2: Dependency Trees

**In every sentence one word is the boss, and each of the other words answers to exactly one word.**

## Before you start
<!-- bite: 90cef11c-af9d-44c2-8be2-d845934175e4 -->

- You can draw the tree of a sentence with phrases: [[natural-language-processing/10-parsing-1|Parsing 1]].
- You know the difference between a noun, a verb and a determiner: [[natural-language-processing/04-part-of-speech-tagging-1|Part-of-Speech Tagging 1]].

**After this lesson you will be able to:**

1. Draw the arrows of a sentence, with their labels.
2. Turn a tree of phrases into arrows.
3. Follow a parser that builds the arrows step by step, and score its work.

## What a dependency tree is
<!-- bite: 21efda08-464b-4bc2-b98b-f75ed437cb45 -->

In the last lesson, *the cook washed the pot* had five words, but its tree also had boxes for S, NP and VP. Those boxes are useful, but nobody says them. Can we do without?

Yes! Join the words directly. *Washed* is what the sentence is about. Who washed? The *cook*. Washed what? The *pot*. So draw an arrow from *washed* to *cook*, and one from *washed* to *pot*.

> **A dependency tree shows the structure of a sentence with arrows from word to word, where each arrow goes from a head to a word that depends on it.**

To **depend** on something means to need it, to hang on it. So *the pot* hangs on *washed*. Finding these arrows is called **dependency parsing**.

![The five words in a row, with arrows from washed to cook and to pot, and from each noun to its the.](images/nlp-dep.svg)

## Think of it like this
<!-- bite: 66a6f74e-2b56-4e1b-8d53-6d3dc29f098c -->

Think of a small company. At the top is the boss, the managing director. Every other worker reports to exactly **one** person. The driver reports to the transport manager, and the transport manager reports to the boss.

Nobody has two bosses, or there would be a quarrel. And nobody is, in the end, the boss of their own boss.

A sentence is run in the same way. The main verb is the managing director. *Cook* and *pot* report to the verb, and each *the* reports to its noun.

Where it stops matching: in a company, a boss has power over the workers. In a sentence, a head doesn't give orders. The other word only tells us more about it.

![A company chart beside the sentence. The boss is washed, below are cook and pot, and below each of them is the.](images/nlp-company.svg)

## Heads and dependents
<!-- bite: 6286afa5-7fa0-4c1d-88bc-910b1fb06ea4 -->

Every arrow has two ends:

1. **Head**: This is also known as the **governor**. It is the word that the other one belongs to. The arrow starts here.
2. **Dependent**: This is the word that belongs to the head. The arrow points at it.

How do you know which of two words is the head? Ask: "if I keep only one, which one still says what it is?" Take *old goat*. An old goat is a kind of **goat**, not a kind of old. So *goat* is the head, and *old* depends on it.

One word has no head in the sentence, usually the main verb. It is called the **root**. We draw one arrow to it from a make-believe word, also called *root*, that stands outside the sentence.

![Old goat with an arrow from goat to old. The head and the dependent are named.](images/nlp-head.svg)

## Names on the arrows
<!-- bite: 78004466-a11a-4b66-b670-cedcc43e38ea -->

An arrow alone says "these two belong together". A label says **how**. These are the ones we need, from a list called Universal Dependencies:

| Label | Name | From → to |
| :--- | :--- | :--- |
| nsubj | subject: who does it | washed → *cook* |
| obj | object: what it is done to | washed → *pot* |
| iobj | second object: who gets it | gave → *boy* |
| det | determiner | pot → *the* |
| amod | adjective on a noun | goat → *old* |
| case | the small word before a noun | torch → *with* |
| obl | extra information on a verb | saw → *torch* |
| nmod | a noun that describes a noun | man → *torch* |
| root | the main word | root → *washed* |

The short forms look strange, but you have the names beside them. And now you can read off who did what to whom: look for **nsubj**, the verb and **obj**.

![Ada gave the boy a mango, with nsubj, iobj, obj and det on the arrows.](images/nlp-deplabels.svg)

## Worked example 1: draw the arrows
<!-- bite: 8232254e-c561-4f6c-b456-ffd7ff3537c7 -->

Draw the dependency tree of *the cook washed the pot*.

**Step 1: find the root.** What is the sentence about? A washing. The root is *washed*.

**Step 2: ask the verb.** Who washed? *cook*: nsubj. Washed what? *pot*: obj.

**Step 3: give a head to the words that are left.** Each *the* belongs to the noun after it: det.

| Word | Its head | Label |
| :--- | :--- | :--- |
| the | cook | det |
| cook | washed | nsubj |
| washed | root | root |
| the | pot | det |
| pot | washed | obj |

Such a table is all that a computer needs to store. Each word has **one** row, with one head.

**Your turn.** What are the head and the label of *old* in *the old cook washed the pot*?

<details><summary>Check</summary>

Its head is *cook*, and the label is amod. An old cook is a kind of cook.

</details>

![The finished tree with the labels det, nsubj, root, det and obj.](images/nlp-ex111.svg)

## Three rules for a tree
<!-- bite: cb96cc2c-e611-422f-83eb-02eb74e21c24 -->

You can't draw arrows just anyhow. To be a tree, they must keep three rules:

1. **Exactly one word is the root.**
2. **Every other word has exactly one head.** Many arrows may leave a word, but only one may arrive.
3. **There are no loops.** If you follow the arrows backwards from any word, you always end at the root.

So a sentence of $n$ words always has exactly $n$ arrows, one arriving at each word, if you count the one from the root.

That gives you a quick check. Five words, five arrows. If you have drawn six, some word has two bosses. If you have drawn four, a word was forgotten.

![Three broken drawings: two roots, a word with two heads, and a loop.](images/nlp-deprules.svg)

## Worked example 2: the torch again
<!-- bite: 20c1825a-529b-428e-b3be-9a485b8d1b03 -->

*The boy saw the man with the torch.* Last time, this sentence needed two big trees. What does it look like with arrows?

Most arrows are the same in both meanings. *Saw* is the root. *Boy* is its nsubj, and *man* is its obj. Each *the* goes to its noun, and *with* goes to *torch* (case).

Only one question is left: **what is the head of *torch*?**

| Meaning | Head of *torch* | Label |
| :--- | :--- | :--- |
| the boy used the torch | **saw** | obl |
| the man has the torch | **man** | nmod |

So the whole quarrel is about a single arrow! That is one reason why many people like dependency trees: they show the difference, and nothing else.

![The sentence with all its arrows in grey, and two coloured arrows that could go to torch: one from saw, one from man.](images/nlp-ex112.svg)

## From phrases to arrows
<!-- bite: 2bea92a6-c2d9-4c3f-bd5b-9b1dce7772be -->

If you already have a tree of phrases, you get the arrows for free. You only need to know which part of each phrase is the most important:

| Phrase | Its parts | The head part |
| :--- | :--- | :--- |
| NP | D and N | **N** |
| NP | NP and PP | **NP** |
| VP | V and NP | **V** |
| VP | VP and PP | **VP** |
| PP | P and NP | **NP** |
| S | NP and VP | **VP** |

These are called **head rules**.

Now go through the tree from the bottom to the top. At every fork:

1. Find the head word of each of the two parts.
2. The head part wins. Its word goes up, and speaks for the whole phrase.
3. Draw an arrow from the winner to the head word of the other part.

It is like a school election: the class captains compete, and the winner goes on to the next round.

![A fork for the pot. Pot goes up as the winner, and an arrow is drawn from pot to the.](images/nlp-headrule.svg)

## Worked example 3: turn a tree into arrows
<!-- bite: 05c9d337-78bb-4862-81aa-c076bb6b0427 -->

Take the phrase tree of *the cook washed the pot*. It has four forks. Work from the bottom to the top:

| Fork | The two head words | Winner | Arrow |
| :--- | :--- | :-: | :--- |
| NP → D N | the, cook | cook | cook → the |
| NP → D N | the, pot | pot | pot → the |
| VP → V NP | washed, pot | washed | washed → pot |
| S → NP VP | cook, washed | washed | washed → cook |

*Washed* has won the last round, so it is the root.

Four forks gave four arrows, and with the root arrow that makes five. They are the same five as in example 1.

Can you go back, from arrows to phrases? Not always. The arrows don't say in which order the groups were packed.

![The phrase tree with the head word written at every box. Washed climbs all the way up to S.](images/nlp-ex113.svg)

## When arrows cross
<!-- bite: be246f56-3d3c-4597-8167-d827f4479b52 -->

In most English sentences you can draw all the arrows above the words, and no two of them cross. Such a tree is called **projective**.

Now look at *Ada saw a goat yesterday that wore a hat*. Who wore the hat? The goat! So *wore* depends on *goat*. But *yesterday* stands between them, and it depends on *saw*. The two arrows must cross. This tree is **non-projective**.

Phrases can't show that at all: *a goat that wore a hat* is one group, but its words don't stand side by side.

In English this is rare. In languages where words can move about freely, such as Czech or Latin, it happens all the time. That is why dependency trees are used so much for them.

![The sentence with the arrow from saw to yesterday crossing the arrow from goat to wore.](images/nlp-cross.svg)

## A parser with a stack
<!-- bite: d5821e98-fe0a-44a6-a901-84cace08e247 -->

How does a computer find the arrows? One fast way reads the sentence once, from left to right, like you do. It is called a **transition-based parser**. A **transition** is a step, and here it means a move.

It has two places for words:

- the **buffer**: the words that are still waiting, in a queue
- the **stack**: the words we are working on, like a pile of plates. We only touch the top two.

And it knows three moves:

1. **Shift**: Take the next word from the buffer, and put it on top of the stack.
2. **Left**: The top word is the head of the word just below it. Draw that arrow, and take away the lower one.
3. **Right**: The word below is the head of the top word. Draw that arrow, and take away the top one.

A word that has found its head goes away. So before you take a word away, all its own dependents must be found.

![A pile of words on the left, a queue on the right, and the three moves.](images/nlp-stack.svg)

## Worked example 4: parse with three moves
<!-- bite: 89b1b908-9bf9-46d1-9297-53554f04323e -->

Parse *Ada washed the pot*. We start with only *root* on the stack.

| | Move | Stack after it (top on the right) | Buffer | New arrow |
| :-: | :--- | :--- | :--- | :--- |
| 1 | Shift | root Ada | washed the pot | |
| 2 | Shift | root Ada washed | the pot | |
| 3 | **Left** | root washed | the pot | washed → Ada |
| 4 | Shift | root washed the | pot | |
| 5 | Shift | root washed the pot | | |
| 6 | **Left** | root washed pot | | pot → the |
| 7 | **Right** | root washed | | washed → pot |
| 8 | **Right** | root | | root → washed |

The buffer is empty, and only *root* is left. Finished!

Look at line 4. Why didn't we do Right there, and join *root → washed*? Because *washed* would be taken away, and *pot* would never find its head.

![Eight small pictures of the stack, one after each move.](images/nlp-ex114.svg)

## How does it choose, and how long does it take?
<!-- bite: 82abbce1-0742-4c54-adab-84ec198cac70 -->

At each step the parser must choose one of the three moves. It learns that from a treebank. From each finished tree we can work out which moves would have built it, just as we did in the table. That gives thousands of examples: "the stack looked like this, and the right move was Left". A classifier learns from them. Today it is a neural network.

And the time? Every word goes onto the stack once, and is taken away once. That is two moves for each word.

**What we know:** $n = 4$ words. **What we want:** $\text{moves} = ?$

$$\begin{aligned}
\text{moves} &= 2 \times n &&\text{put the value in} \\
\text{moves} &= 2 \times 4 &&\text{multiply} \\
\text{moves} &= \mathbf{8}
\end{aligned}$$

A sentence that is twice as long takes only twice as long to parse. That is very fast! But the parser never goes back. A wrong move early on can spoil the moves after it.

![Each word with one arrow up, on, and one arrow down, off. Four words make eight moves.](images/nlp-moves.svg)

## Score a parser: UAS and LAS
<!-- bite: 82457dbb-ff6b-426f-8c56-ff8402391ab9 -->

To test a parser, compare its table with the one that people made. Each word has one head, so we can simply count words.

> **The unlabelled attachment score (UAS) is the share of words that got the right head.**

> **The labelled attachment score (LAS) is the share of words that got the right head and the right label.**

$$\text{UAS} = \dfrac{\text{words with the right head}}{\text{all words}} \qquad\qquad \text{LAS} = \dfrac{\text{words with the right head and label}}{\text{all words}}$$

**Attachment** is where something is fixed on, like a handle on a pot. **Unlabelled** means that we don't look at the label.

LAS asks for more, so it can never be higher than UAS.

![A word with three results: head and label right, only the head right, and the head wrong.](images/nlp-uaslas.svg)

## Worked example 5: score a tree
<!-- bite: 4747ea02-c69f-485c-bde9-c27aed01c0d8 -->

The sentence is *Ada gave the boy a mango*.

| Word | True head, label | Parser's head, label | Head right? | Both right? |
| :--- | :--- | :--- | :-: | :-: |
| Ada | gave, nsubj | gave, nsubj | yes | yes |
| gave | root, root | root, root | yes | yes |
| the | boy, det | boy, det | yes | yes |
| boy | gave, iobj | gave, obj | yes | **no** |
| a | mango, det | mango, det | yes | yes |
| mango | gave, obj | boy, nmod | **no** | **no** |

**What we know:** 6 words, 5 right heads, 4 with the right head and label. **What we want:** $\text{UAS} = ?$ and $\text{LAS} = ?$

$$\begin{aligned}
\text{UAS} &= \dfrac{\text{right heads}}{\text{all words}} &&\text{put the values in} \\
\text{UAS} &= \dfrac{5}{6} &&\text{divide} \\
\text{UAS} &= \mathbf{0.833}
\end{aligned}$$

$$\begin{aligned}
\text{LAS} &= \dfrac{\text{right heads and labels}}{\text{all words}} &&\text{put the values in} \\
\text{LAS} &= \dfrac{4}{6} &&\text{divide} \\
\text{LAS} &= \mathbf{0.667}
\end{aligned}$$

The parser thinks that Ada gave away the boy! For a program that must answer "what did Ada give?", that one word matters more than the score shows.

![The true arrows above the words and the parser's arrows below. The arrow to mango is wrong, and the label on boy is wrong.](images/nlp-ex115.svg)

## The parser in code
<!-- bite: 7f5829bf-84ac-404c-885b-be2de95d7592 -->

This program is given the right heads, and works out the moves. That is how the training examples are made. Save it as `arrows.py`, and run it with `python3 arrows.py`:

```python
words = ["root", "Ada", "washed", "the", "pot"]
head = {1: 2, 2: 0, 3: 4, 4: 2}             # word 1 has head 2, and so on

stack, buffer, done = [0], [1, 2, 3, 4], set()
while buffer or len(stack) > 1:
    top = stack[-1]
    below = stack[-2] if len(stack) > 1 else None
    waiting = [w for w in head if head[w] == top and w not in done]
    if below and head[below] == top:
        move = "Left"
        done.add(below)
        stack.pop(-2)
    elif below is not None and head[top] == below and not waiting:
        move = "Right"
        done.add(top)
        stack.pop()
    else:
        move = "Shift"
        stack.append(buffer.pop(0))
    print(f"{move:5}", " ".join(words[i] for i in stack))
```

It should print:

```text
Shift root Ada
Shift root Ada washed
Left  root washed
Shift root washed the
Shift root washed the pot
Left  root washed pot
Right root washed
Right root
```

## Phrases or arrows?
<!-- bite: 55f397a4-9525-46fe-a05c-1bb02e3c22fd -->

| | Constituency tree | Dependency tree |
| :--- | :--- | :--- |
| Shows | which words form a group | which word belongs to which |
| Has | words and boxes such as NP | only words |
| Good for | finding whole phrases | finding who did what to whom |
| Free word order | hard | easy |

For most jobs today people choose arrows, because they are small and fast, and there are treebanks for more than a hundred languages in the same style. Yoruba and Naija, the Nigerian Pidgin, are among them.

Big language models don't draw any tree. But when you need a clear answer that you can check, such as "find every sentence in which a company **buys** another", a parser is still a good tool.

![The same sentence twice, as nested boxes and as arrows.](images/nlp-twotrees.svg)

## Common pitfalls
<!-- bite: d7e7f78f-56f5-416a-989d-653d43ebf9c8 -->

1. **Turning the arrow round.** Here it goes from the head to the dependent. Some books draw it the other way, so check first.
2. **Making the first word the root.** The root is usually the main verb.
3. **Two heads for one word.** Count the arrows: $n$ words, $n$ arrows, with the one from the root.
4. **Taking a word away too early.** Do Right only when the top word has all its own dependents.
5. **Dividing LAS by the right heads.** Both scores are divided by **all** words.

## Practice — independent task
<!-- bite: b0487542-3862-4fdd-aeea-b9140ea1d6a7 -->

1. Write a sentence of five or six words, with a subject, a verb and an object.
2. Make its table: every word with its head and label. Draw the arrows.
3. Write down the moves of the parser, with the stack after each one.
4. Put your words and heads into `arrows.py`, and compare. Change the buffer too, so that it has all your word numbers.

**Done when:** the program makes the same moves as you, and there are two for each word.

## Check your understanding
<!-- bite: f3b23461-4566-45ca-9166-788412b6a414 -->

1. <!-- q: mcq id="8655b71b" -->
   What is the root of *My uncle repairs old radios*?

   - [ ] uncle
   - [x] repairs
   - [ ] radios

   <details><summary>Answer</summary>

   The sentence is about a repairing. *Uncle* and *radios* both depend on *repairs*.

   </details>

2. <!-- q: mcq id="f2517404" -->
   In *a red car*, which arrows are right?

   - [x] car → a, car → red
   - [ ] a → red, red → car
   - [ ] red → a, red → car

   <details><summary>Answer</summary>

   A red car is a kind of car. So *car* is the head of both other words.

   </details>

3. <!-- q: gap id="8ae470f1" answers="buffer;stack" -->
   In a transition-based parser, the move Shift takes the next word from the ___ and puts it on top of the ___.

   <details><summary>Answer</summary>

   Buffer, stack. The words wait in the buffer, and we work on the stack.

   </details>

4. <!-- q: sketch id="92db0846" -->
   Draw the dependency tree of *Musa sold a fat goat* on paper, with labels.

   <details><summary>Answer</summary>

   ![Arrows from sold to Musa and to goat, and from goat to a and to fat.](images/nlp-musa.svg)

   What to check:

   - *Sold* is the root.
   - *Musa* is its nsubj, and *goat* is its obj.
   - *A* (det) and *fat* (amod) both hang on *goat*.
   - Five words, five arrows, with the one from the root.

   </details>

## Check your understanding: worked problems
<!-- bite: 61ab0523-a886-4212-8162-ec86c4bce825 -->

1. <!-- q: exact id="cb387c72" answer="24" -->
   A transition-based parser reads a sentence of 12 words. Each word is put on the stack once and taken away once. How many moves does it make?

   <details><summary>Answer</summary>

   **What we know:** $n = 12$. **What we want:** $\text{moves} = ?$

   $$\begin{aligned}
   \text{moves} &= 2 \times n &&\text{put the value in} \\
   \text{moves} &= 2 \times 12 &&\text{multiply} \\
   \text{moves} &= \mathbf{24}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="1ef869a8" answer="0.9" accept="90%|9/10" -->
   A test text has 50 words. A parser finds the right head for 45 of them, and the right head and label for 40. What is its UAS?

   <details><summary>Answer</summary>

   **What we know:** right heads = 45, all words = 50. **What we want:** $\text{UAS} = ?$

   $$\begin{aligned}
   \text{UAS} &= \dfrac{\text{right heads}}{\text{all words}} &&\text{put the values in} \\
   \text{UAS} &= \dfrac{45}{50} &&\text{divide} \\
   \text{UAS} &= \mathbf{0.9}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="a5eb4679" answer="0.8" accept="80%|4/5" -->
   A test text has 50 words. A parser finds the right head for 45 of them, and the right head and label for 40. What is its LAS?

   <details><summary>Answer</summary>

   **What we know:** right heads and labels = 40, all words = 50. **What we want:** $\text{LAS} = ?$

   $$\begin{aligned}
   \text{LAS} &= \dfrac{\text{right heads and labels}}{\text{all words}} &&\text{put the values in} \\
   \text{LAS} &= \dfrac{40}{50} &&\text{divide} \\
   \text{LAS} &= \mathbf{0.8}
   \end{aligned}$$

   </details>

4. <!-- q: mcq id="fd5197b4" -->
   The stack is *root ate the yam*, with *yam* on top, and the buffer is empty. The sentence is *Bola ate the yam*. What is the next move?

   - [ ] Shift
   - [x] Left
   - [ ] Right

   <details><summary>Answer</summary>

   The top word *yam* is the head of *the*, just below it. So the move is Left: draw yam → the, and take *the* away. Right must wait until *yam* has its dependents.

   </details>

## Flashcards
<!-- bite: d5b1f8b8-9f36-4390-8da9-e95caede3c6c -->

1. <!-- card: id="7da021d9" --> What is a dependency tree?

   <details><summary>Answer</summary>

   The structure of a sentence as arrows from word to word, each from a head to a word that depends on it.

   </details>

2. <!-- card: id="c43c38ac" --> What are the three rules of a dependency tree?

   <details><summary>Answer</summary>

   One root, exactly one head for every other word, and no loops.

   </details>

3. <!-- card: id="8e1aa8c4" --> What do nsubj and obj mean?

   <details><summary>Answer</summary>

   The subject, who does it, and the object, what it is done to.

   </details>

4. <!-- card: id="493ae190" --> What are the three moves of a transition-based parser?

   <details><summary>Answer</summary>

   Shift (next word onto the stack), Left (the top is the head of the one below) and Right (the one below is the head of the top).

   </details>

5. <!-- card: id="9ff9a15c" --> What is the difference between UAS and LAS?

   <details><summary>Answer</summary>

   UAS counts words with the right head. LAS counts words with the right head **and** the right label.

   </details>

6. <!-- card: id="ee0c1225" --> When is a dependency tree non-projective?

   <details><summary>Answer</summary>

   When you can't draw all its arrows above the words without a crossing.

   </details>

## Before moving on
<!-- bite: 91e65c12-7421-4f61-9274-8a1f92d992a4 -->

You are done when you can, with the lesson closed:

- [ ] Draw the labelled arrows of a short sentence.
- [ ] Turn a phrase tree into arrows with the head rules.
- [ ] Write down the moves of the parser, and find UAS and LAS.

Now the computer knows that Ada washed the pot. But does it know what a word **means**? A *bank* can hold your money or a river. **Next:** [[natural-language-processing/12-word-senses-and-disambiguation|Word Senses and Disambiguation]].

## Related
<!-- bite: 22cec5db-7268-47e0-a4c5-c40fd5a547a3 -->

- [[natural-language-processing/10-parsing-1|Parsing 1]]: the same sentences as phrases
- [[natural-language-processing/06-named-entity-recognition|Named Entity Recognition]]: names and arrows together tell you which company did what

## About this lesson
<!-- bite: 4f9cd3bd-3d07-409a-917f-c7ab9993a2cb -->

- **Not run yet:** `arrows.py` hasn't been run, so its output here is what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** Intermediate in natural language processing. **Covers:** heads and dependents, labels from Universal Dependencies, the rules of a dependency tree, head rules, projective trees, transition-based parsing with the arc-standard moves, and the attachment scores UAS and LAS. Part 2 of 2 on parsing. For "Parsing: context-free grammars, dependency and constituency parsing" in LAG-SSG 563. Every worked number is checked, and every picture drawn, by `scripts/diagrams/nlp_lessons.py`.
