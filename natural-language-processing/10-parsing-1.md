---
id: b2b0f00e-7fa3-4709-9eee-7ab4a72746e1
---

# Parsing 1: Grammars and Constituency Trees

**Words in a sentence sit together in small groups, and the small groups sit inside bigger ones, like plates stacked in a cupboard.**

## Before you start
<!-- bite: 5a7ccccc-6bf3-4d15-b941-a296494de01d -->

- You can say if a word is a determiner, a noun or a verb: [[natural-language-processing/04-part-of-speech-tagging-1|Part-of-Speech Tagging 1]].
- You can score something by multiplying probabilities: [[natural-language-processing/05-part-of-speech-tagging-2|Part-of-Speech Tagging 2]].

**After this lesson you will be able to:**

1. Find the phrases in a sentence.
2. Draw the tree of a sentence from a small grammar.
3. Show why one sentence can have two trees, and choose the better one.
4. Fill in a CKY table by hand.

## What parsing is
<!-- bite: 501ef97a-b8b1-4b37-be86-846d8638c6db -->

*The boy saw the man with the torch.* Who has the torch? The boy, or the man?

Both are possible! The words are the same, and so are their tags. The difference is in which words **belong together**. An n-gram model can't show that, and a tagger can't either.

> **Parsing is finding the structure of a sentence: which words belong together, and how the groups are joined.**

*Structure* means *how something is built*. The program that does it is called a **parser**.

There are two ways to show the structure. This lesson groups words into phrases. The next one draws an arrow from word to word.

![A boy, a man and a torch. Above, the boy holds the torch, and below, the man does.](images/nlp-torch.svg)

## Think of it like this
<!-- bite: 21ea2ffe-5611-4993-bb76-48f8688cdf7a -->

You are packing for boarding school. The toothbrush and the soap go into a small bag. The small bag and the towel go into a bigger bag. The bigger bag and your shoes go into the suitcase.

Now everything has its place. If somebody says "bring the small bag", you know just what to carry. Nobody would say "bring the soap and the left shoe", because those two aren't packed together.

Words are packed like that. *The* and *pot* go into one small bag. That bag and *washed* go into a bigger one.

Where it stops matching: you can pack a suitcase in any way you like. Words follow the rules of the language.

![A suitcase with a bag in it, and in that bag a smaller bag with soap and a toothbrush.](images/nlp-suitcase.svg)

## Words that belong together
<!-- bite: 790db7e6-2a2f-487e-be29-b1fc9e4a0068 -->

> **A constituent is a group of words that behaves as one unit in a sentence.**

A **unit** is one single thing. You can also call a constituent a **phrase**.

How do you find one? Use the **swap test**: put one small word in the place of the group. If the sentence still works, the group is a constituent.

- *The cook washed **the pot**.* → *The cook washed **it**.* Good, so *the pot* is a constituent.
- ***The cook** washed the pot.* → ***She** washed the pot.* Good again.
- *The cook **washed the pot**.* → *The cook **did**.* That also works!
- *The cook **washed the** pot.* → *The cook **it** pot.* No. *Washed the* belongs to nothing.

![The sentence with green brackets under the cook, the pot and washed the pot, and a red cross under washed the.](images/nlp-swap.svg)

## Worked example 1: find the constituents
<!-- bite: 106e590d-e32c-4196-965f-fc6d105f6bf5 -->

Which of these groups are constituents in *The old man sold a goat in the market*?

| Group | Swap | Does it still work? | Constituent? |
| :--- | :--- | :-: | :-: |
| the old man | **He** sold a goat in the market | yes | **yes** |
| a goat | The old man sold **it** in the market | yes | **yes** |
| in the market | The old man sold a goat **there** | yes | **yes** |
| man sold | The old **it** a goat in the market | no | **no** |

*It* and *he* stand in for things and people. *There* stands in for places. *Did* stands in for actions.

**Your turn.** Is *goat in* a constituent?

<details><summary>Check</summary>

No. *The old man sold a it the market* is nonsense. *Goat* belongs to *a*, and *in* belongs to *the market*.

</details>

![The sentence as eight blocks with a bracket under the three groups that passed the test.](images/nlp-ex101.svg)

## Names for the phrases
<!-- bite: 2feb57df-840c-4889-937b-da12a401e83d -->

A phrase gets its name from its most important word:

1. **Noun phrase (NP)**: This is a group around a noun, such as *the pot*. A name such as *Ada* is a noun phrase too, all by itself.
2. **Verb phrase (VP)**: This is a group around a verb, with what belongs to it, such as *washed the pot*.
3. **Prepositional phrase (PP)**: This is a small word such as *in*, *on* or *with*, and the noun phrase after it. The small word is called a **preposition**, because it is *posted before*. An example is *with the torch*.
4. **Sentence (S)**: This is the biggest group of all.

For single words we keep the short tags of the last lessons: D for determiner, N for noun and V for verb. A new one is P, for preposition.

![Four boxes, S, NP, VP and PP, each with an example.](images/nlp-phrases.svg)

## A grammar is a list of rules
<!-- bite: a78ab676-c345-4c84-80b5-08eb5b98f430 -->

How does the computer know which groups are allowed? We give it rules. A rule looks like this:

$$\text{NP} \rightarrow \text{D} \;\; \text{N}$$

Read the arrow as "can be made of". So: *a noun phrase can be made of a determiner and a noun*.

> **A context-free grammar (CFG) is a set of rules in which every rule says what one symbol can be made of, whatever stands around it.**

"Context-free", wahala! Relax, it's two easy words. **Context** is what stands around something. **Free** means that we don't look at it. An NP can be *the pot* at the start of a sentence, at the end, or anywhere.

A grammar has four parts:

- the symbols for groups, such as S, NP and VP. They are called **nonterminals**, because you can open them further.
- the words, such as *pot*. They are called **terminals**, because there the road ends.
- the rules
- one symbol to start with, here S.

![The rule NP to D N as a big box that opens into two smaller boxes, and then into the words the pot.](images/nlp-rule.svg)

## Our small grammar
<!-- bite: 73036932-fe56-42f4-95ac-e7c303d63d7c -->

These six rules are enough for all of this lesson:

| Rule | In words |
| :--- | :--- |
| S → NP VP | a sentence is somebody, and what they do |
| NP → D N | *the* and *pot* |
| NP → NP PP | a noun phrase can grow: *the man* + *with the torch* |
| VP → V NP | *washed* and *the pot* |
| VP → VP PP | a verb phrase can grow too: *washed the pot* + *in the river* |
| PP → P NP | *with* and *the torch* |

And the words:

- D → the, a
- N → cook, pot, boy, man, torch, park
- V → washed, saw
- P → with, in

Look at the third rule. NP stands on both sides! So a noun phrase can have a noun phrase inside, and that one can have another. Such a rule is called **recursive**. It is how a handful of rules can build sentences without end.

![The rule NP to NP PP used again and again: the man, the man with the torch, the man with the torch in the park.](images/nlp-recursive.svg)

## Worked example 2: from S down to the words
<!-- bite: 6e3eeada-9528-4915-96b1-61717326e6c5 -->

Build *the cook washed the pot* with the grammar. Start with S. In each line, open one symbol.

| What we have | The rule we use next |
| :--- | :--- |
| **S** | S → NP VP |
| **NP** VP | NP → D N |
| D N **VP** | VP → V NP |
| D N V **NP** | NP → D N |
| D N V D N | the five words |
| the cook washed the pot | |

Every step used a rule, and only words are left. So the grammar allows this sentence. Such a list of steps is called a **derivation**.

Now draw it: put S at the top, and under each symbol draw what it was opened into.

> **A constituency tree, also known as a parse tree, is a drawing of the phrases of a sentence, with S at the top and the words at the bottom.**

Every box in the tree is a constituent. Compare it with the swap test: *the cook*, *the pot* and *washed the pot* are all there. *Washed the* is not.

![The tree of the cook washed the pot. S opens into NP and VP, and VP opens into V and NP.](images/nlp-ex102.svg)

## Worked example 3: who has the torch?
<!-- bite: d393aef8-7065-4315-9729-54af8280ca5e -->

Build *the boy saw the man with the torch*. Everything is clear up to *the man*. But where do we hang the PP *with the torch*?

**Tree A: on the verb phrase.** Use VP → VP PP. The groups are:

(the boy) ((saw (the man)) (with the torch))

The seeing was done with the torch. The **boy** has it.

**Tree B: on the noun phrase.** Use NP → NP PP. The groups are:

(the boy) (saw ((the man) (with the torch)))

*The man with the torch* is now one unit, so you can swap it: *the boy saw **him***. The **man** has it.

> **A sentence is ambiguous if the grammar gives it more than one tree.**

You say it *am-big-you-us*. Both trees follow every rule. The grammar alone can't tell us which one was meant.

![Two trees side by side. In A the phrase with the torch hangs on VP, and in B it hangs on NP.](images/nlp-ex103.svg)

## More phrases, many more trees
<!-- bite: 07df2806-e677-4a56-a3d8-c307db333bef -->

You may think "two trees, that isn't so bad". Add one more phrase: *the boy saw the man with the torch **in the park***. What was in the park? The seeing, the man, or the torch?

| Prepositional phrases at the end | Trees |
| :-: | :-: |
| 0 | 1 |
| 1 | 2 |
| 2 | 5 |
| 3 | 14 |
| 4 | 42 |

People don't even notice! When you hear *I ate rice with a spoon*, you never think of rice that owns a spoon. You know the world. The parser doesn't.

So a parser needs two more things: a way to **choose** between trees, and a way to build them all without going mad.

![Bars that grow from 1 to 2, 5, 14 and 42 trees.](images/nlp-manytrees.svg)

## Give every rule a probability
<!-- bite: 09196d2b-f305-41e4-8f99-f71b2f002076 -->

Some rules are used more often than others. So take a big pile of sentences for which people have drawn the trees. It is called a **treebank**. Then count, as always:

$$P(\text{rule}) = \dfrac{C(\text{rule})}{C(\text{symbol on its left})}$$

If NP comes 200 times, and it was opened into D N 100 times, then that rule has the probability $\frac{100}{200}$, which is 0.5.

> **A probabilistic context-free grammar (PCFG) is a context-free grammar in which every rule has a probability, and the rules of the same symbol add up to 1.**

| Rule | P | Rule | P |
| :--- | :-: | :--- | :-: |
| S → NP VP | 1 | VP → V NP | 0.6 |
| NP → D N | 0.5 | VP → VP PP | 0.4 |
| NP → NP PP | 0.2 | PP → P NP | 1 |
| NP → a name | 0.3 | | |

The probability of a tree is the product of all the rules in it. The best tree has the highest one.

![The symbol NP with three arrows, 0.5 to D N, 0.2 to NP PP and 0.3 to a name.](images/nlp-pcfg.svg)

## Worked example 4: choose a tree
<!-- bite: f9f2462b-3e13-40f1-bedd-658649e9a2a0 -->

Which tree is better for *the boy saw the man with the torch*? Both trees have the same words, so the words can't decide. We leave them out, and multiply only the rules in the table.

**What we know:** both trees use S → NP VP (1) and PP → P NP (1) once, VP → V NP (0.6) once, and NP → D N (0.5) three times. Tree A also has VP → VP PP (0.4). Tree B also has NP → NP PP (0.2). **What we want:** $P_A = ?$ and $P_B = ?$

$$\begin{aligned}
P_A &= P(\text{S}) \times P(\text{PP}) \times P(\text{V NP}) \times P(\text{D N})^3 \times P(\text{VP PP}) &&\text{put the values in} \\
P_A &= 1 \times 1 \times 0.6 \times 0.5^3 \times 0.4 &&\text{work out the power} \\
P_A &= 1 \times 1 \times 0.6 \times 0.125 \times 0.4 &&\text{multiply the first two} \\
P_A &= 1 \times 0.6 \times 0.125 \times 0.4 &&\text{multiply the first two} \\
P_A &= 0.6 \times 0.125 \times 0.4 &&\text{multiply the first two} \\
P_A &= 0.075 \times 0.4 &&\text{multiply} \\
P_A &= \mathbf{0.03}
\end{aligned}$$

$$\begin{aligned}
P_B &= P(\text{S}) \times P(\text{PP}) \times P(\text{V NP}) \times P(\text{D N})^3 \times P(\text{NP PP}) &&\text{put the values in} \\
P_B &= 1 \times 1 \times 0.6 \times 0.5^3 \times 0.2 &&\text{work out the power} \\
P_B &= 1 \times 1 \times 0.6 \times 0.125 \times 0.2 &&\text{multiply the first two} \\
P_B &= 1 \times 0.6 \times 0.125 \times 0.2 &&\text{multiply the first two} \\
P_B &= 0.6 \times 0.125 \times 0.2 &&\text{multiply the first two} \\
P_B &= 0.075 \times 0.2 &&\text{multiply} \\
P_B &= \mathbf{0.015}
\end{aligned}$$

**Tree A** wins, two to one. The boy used the torch to see.

Only one rule was different, 0.4 against 0.2, and it decided everything.

![Two bars, 0.03 for tree A and 0.015 for tree B, with the one rule that is different.](images/nlp-ex104.svg)

## The CKY table
<!-- bite: 07a6fc31-09d8-46e5-8f0d-bb2325deb4ec -->

Trying every tree is hopeless for long sentences. But the small groups come back in many trees. *The man* is an NP in tree A and in tree B. So find it **once**, and write it down!

> **The CKY algorithm finds all the constituents of a sentence, from short groups to long ones, and keeps them in a table.**

The letters stand for Cocke, Kasami and Younger, who found it.

1. Make a box for every group of neighbouring words: first single words, then groups of 2, then 3, up to the whole sentence.
2. For a longer group, try every place to **cut** it in two. Look up the left part and the right part in the table.
3. If a rule joins those two, write its symbol in the box.
4. If S is in the box of the whole sentence, the sentence fits the grammar.

Every rule must join exactly **two** groups, or be a single word. A grammar like that is in **Chomsky normal form**. Our grammar already is.

It is the same idea as Viterbi: keep the answers to small questions, and never work them out twice.

![A group of three words with its two cuts, 1 and 2 or 2 and 1.](images/nlp-ckycut.svg)

## Worked example 5: fill in a table
<!-- bite: c0cbb5d7-7048-47b3-91ec-0510616e1b8b -->

Parse *the cook washed the pot* with CKY.

**One word:** D, N, V, D, N.

| Words | Group | The cuts | What fits |
| :-: | :--- | :--- | :-: |
| 2 | the cook | D + N | **NP** |
| 2 | cook washed | N + V | nothing |
| 2 | washed the | V + D | nothing |
| 2 | the pot | D + N | **NP** |
| 3 | the cook washed | D + nothing · NP + V | nothing |
| 3 | cook washed the | N + nothing · nothing + D | nothing |
| 3 | washed the pot | V + NP | **VP** |
| 4 | the cook washed the | no cut fits | nothing |
| 4 | cook washed the pot | N + VP | nothing |
| 5 | the cook washed the pot | NP + VP | **S** |

S stands in the last box, so the sentence is allowed. Write down which cut you used in each box, and you can draw the tree from top to bottom.

How many boxes did we need for $n = 5$ words? **What we want:** $\text{boxes} = ?$

$$\begin{aligned}
\text{boxes} &= \dfrac{n \times (n + 1)}{2} &&\text{put the values in} \\
\text{boxes} &= \dfrac{5 \times (5 + 1)}{2} &&\text{add in the bracket} \\
\text{boxes} &= \dfrac{5 \times 6}{2} &&\text{multiply} \\
\text{boxes} &= \dfrac{30}{2} &&\text{divide} \\
\text{boxes} &= \mathbf{15}
\end{aligned}$$

For 20 words it is only 210 boxes, even if the sentence has thousands of trees.

![The CKY table as a staircase of fifteen boxes over the five words, with NP, NP, VP and S filled in.](images/nlp-ex105.svg)

## CKY in code
<!-- bite: f15d2ad8-31b3-401d-8386-fac52aaba0a6 -->

This version counts the trees of a sentence. Save it as `cky.py`, and run it with `python3 cky.py`:

```python
from collections import Counter

rules = [("S", "NP", "VP"), ("NP", "D", "N"), ("NP", "NP", "PP"),
         ("VP", "V", "NP"), ("VP", "VP", "PP"), ("PP", "P", "NP")]
kind = {"the": "D", "a": "D", "with": "P", "in": "P", "saw": "V", "washed": "V"}
for noun in "cook pot boy man torch park".split():
    kind[noun] = "N"

def trees(words):
    n = len(words)
    box = {(i, i + 1): Counter([kind[w]]) for i, w in enumerate(words)}
    for size in range(2, n + 1):                # short groups first
        for i in range(n - size + 1):
            j = i + size
            box[i, j] = Counter()
            for cut in range(i + 1, j):
                for whole, left, right in rules:
                    box[i, j][whole] += box[i, cut][left] * box[cut, j][right]
    return box[0, n]["S"]

for line in ("the cook washed the pot",
             "washed the cook the pot",
             "the boy saw the man with the torch",
             "the boy saw the man with the torch in the park"):
    print(line, "->", trees(line.split()))
```

It should print:

```text
the cook washed the pot -> 1
washed the cook the pot -> 0
the boy saw the man with the torch -> 2
the boy saw the man with the torch in the park -> 5
```

## Where this kind of parser stops
<!-- bite: e4f92a2c-03d0-43c8-8987-11fb48108610 -->

- **Grammars leak.** People say *abeg, that one na wahala*. No list of rules covers all of that.
- **The rules can't see the words.** Our grammar gives tree A twice the score of tree B, also for *the boy saw the man with the beard*. But nobody sees with a beard!
- **Not every language keeps its words in order.** In Latin or Russian, words that belong together can stand far apart.

Better parsers let the words themselves join in the choice, and today a neural network scores the boxes. The table is often still CKY.

Parsing is useful when you must know **who did what to whom**: to answer questions, to check grammar, or to translate into a language with another order.

![Three cards: rules that leak, a beard that nobody sees with, and words that stand far apart.](images/nlp-cfglimits.svg)

## Common pitfalls
<!-- bite: 7b2d1d83-67ef-4006-b4c3-6507240e8af4 -->

1. **Joining words only because they are neighbours.** *Washed the* stand side by side, but they aren't a constituent. Use the swap test.
2. **Opening a symbol with a rule that isn't in the grammar.** Every fork in your tree must be one of the rules.
3. **Letting branches cross.** The words at the bottom must stand in the order of the sentence.
4. **Stopping at the first tree.** Ask if a PP could hang somewhere else.
5. **Forgetting a cut in CKY.** A group of 4 words has 3 cuts. Try all of them.

## Practice — independent task
<!-- bite: c1628fcc-7351-4bc6-a363-628658327c47 -->

1. Write a sentence of your own that has two meanings because of a PP, such as *I hit the thief with the stick*.
2. Draw both trees with the six rules, and say in plain words what each one means.
3. Add your words to `kind` in `cky.py`, and count the trees.

**Done when:** the program says 2, and a friend who sees your trees can tell you the two meanings.

## Check your understanding
<!-- bite: 6f351c4b-6ad7-4a3c-accc-262fc9ebc4de -->

1. <!-- q: mcq id="f1228e68" -->
   Which group is a constituent in *My sister bought a new phone*?

   - [ ] sister bought
   - [ ] bought a
   - [x] a new phone

   <details><summary>Answer</summary>

   You can swap it: *My sister bought **it***. The other two can't be swapped for one word.

   </details>

2. <!-- q: mcq id="b4ca5a8a" -->
   What does the rule PP → P NP say?

   - [x] A prepositional phrase can be made of a preposition and a noun phrase
   - [ ] A preposition and a noun phrase are the same thing
   - [ ] A noun phrase is made of prepositional phrases

   <details><summary>Answer</summary>

   Read the arrow as "can be made of". An example is *on the table*.

   </details>

3. <!-- q: gap id="a4626eed" answers="ambiguous;treebank" -->
   A sentence with more than one tree is called ___. A collection of sentences for which people have drawn the trees is called a ___.

   <details><summary>Answer</summary>

   Ambiguous, treebank.

   </details>

4. <!-- q: sketch id="5707c916" -->
   Draw the constituency tree of *the goat ate a yam* on paper. Use the rules S → NP VP, NP → D N and VP → V NP.

   <details><summary>Answer</summary>

   ![S opens into NP and VP. NP opens into the and goat. VP opens into ate and an NP with a and yam.](images/nlp-goat.svg)

   What to check:

   - S is at the top, with NP on the left and VP on the right.
   - *Ate* hangs on V, and V is next to an NP under the VP.
   - No branches cross, and the words at the bottom are in the right order.

   </details>

## Check your understanding: worked problems
<!-- bite: f0da9fd8-b2ba-4c51-8e88-175a6938015d -->

1. <!-- q: exact id="fcec779d" answer="0.25" accept="1/4|25%" -->
   In a treebank, VP comes 80 times. It was opened into VP PP 20 times. What is the probability of the rule VP → VP PP?

   <details><summary>Answer</summary>

   **What we know:** $C(\text{rule}) = 20$, $C(\text{VP}) = 80$. **What we want:** $P(\text{rule}) = ?$

   $$\begin{aligned}
   P(\text{rule}) &= \dfrac{C(\text{rule})}{C(\text{VP})} &&\text{put the values in} \\
   P(\text{rule}) &= \dfrac{20}{80} &&\text{divide} \\
   P(\text{rule}) &= \mathbf{0.25}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="833b50a0" answer="0.128" -->
   A tree uses these rules: S → NP VP (1), NP → D N (0.4) twice, and VP → V NP (0.8). What is the probability of the tree, without the words?

   <details><summary>Answer</summary>

   **What we know:** the rules and their probabilities. **What we want:** $P = ?$

   $$\begin{aligned}
   P &= P(\text{S}) \times P(\text{D N})^2 \times P(\text{V NP}) &&\text{put the values in} \\
   P &= 1 \times 0.4^2 \times 0.8 &&\text{square the 0.4} \\
   P &= 1 \times 0.16 \times 0.8 &&\text{multiply the first two} \\
   P &= 0.16 \times 0.8 &&\text{multiply} \\
   P &= \mathbf{0.128}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="4bb138f5" answer="36" -->
   How many boxes does a CKY table have for a sentence of 8 words?

   <details><summary>Answer</summary>

   **What we know:** $n = 8$. **What we want:** $\text{boxes} = ?$

   $$\begin{aligned}
   \text{boxes} &= \dfrac{n \times (n + 1)}{2} &&\text{put the values in} \\
   \text{boxes} &= \dfrac{8 \times (8 + 1)}{2} &&\text{add in the bracket} \\
   \text{boxes} &= \dfrac{8 \times 9}{2} &&\text{multiply} \\
   \text{boxes} &= \dfrac{72}{2} &&\text{divide} \\
   \text{boxes} &= \mathbf{36}
   \end{aligned}$$

   </details>

4. <!-- q: mcq id="bed82b2b" -->
   In a CKY table, the box for *kicked* has V, the box for *the ball* has NP, and the box for *kicked the* is empty. The rules are NP → D N, VP → V NP and S → NP VP. What goes into the box for *kicked the ball*?

   - [ ] S
   - [x] VP
   - [ ] nothing

   <details><summary>Answer</summary>

   Cut it after *kicked*: V + NP. The rule VP → V NP joins them. The other cut, after *kicked the*, has an empty left part.

   </details>

## Flashcards
<!-- bite: a0349ad3-eff6-4e45-8359-ee8b58d64657 -->

1. <!-- card: id="90343dbc" --> What is a constituent?

   <details><summary>Answer</summary>

   A group of words that behaves as one unit in a sentence.

   </details>

2. <!-- card: id="33d53d47" --> What is a context-free grammar?

   <details><summary>Answer</summary>

   A set of rules in which every rule says what one symbol can be made of, whatever stands around it.

   </details>

3. <!-- card: id="5c9a8387" --> When is a sentence ambiguous for a grammar?

   <details><summary>Answer</summary>

   When the grammar gives it more than one tree.

   </details>

4. <!-- card: id="d9b93d54" --> How do you find the probability of a tree in a PCFG?

   <details><summary>Answer</summary>

   Multiply the probabilities of all the rules that were used in it.

   </details>

5. <!-- card: id="75834bd1" --> What does the CKY algorithm keep in its table?

   <details><summary>Answer</summary>

   For every group of neighbouring words, the symbols that can cover it. It starts with short groups.

   </details>

6. <!-- card: id="78aa3e8f" --> What is Chomsky normal form?

   <details><summary>Answer</summary>

   A grammar in which every rule joins exactly two groups or makes a single word.

   </details>

## Before moving on
<!-- bite: e3daf02d-c531-491e-ac3b-13ab110890cd -->

You are done when you can, with the lesson closed:

- [ ] Find constituents with the swap test.
- [ ] Draw the two trees of a sentence such as *the boy saw the man with the torch*.
- [ ] Fill in the CKY table of a five-word sentence.

A tree has many boxes that aren't words at all. What if we throw away NP and VP, and join the words directly? **Next:** [[natural-language-processing/11-parsing-2|Parsing 2: Dependency Trees]].

## Related
<!-- bite: a6dcc2a9-2de0-4cc4-8807-986f68e34d32 -->

- [[compilers/03-parsing|Parsing]]: how a compiler does it with program code, where two trees are never allowed
- [[dsa/03-algorithms/07-dynamic-programming/index|Dynamic Programming]]: the idea behind the CKY table

## About this lesson
<!-- bite: 422a8112-6ccf-40cb-b438-d2efc6db9fd7 -->

- **Not run yet:** `cky.py` hasn't been run, so its output here is what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** Intermediate in natural language processing. **Covers:** constituents, context-free grammars, derivations and constituency trees, ambiguity, probabilistic grammars, and the CKY algorithm. Part 1 of 2 on parsing. For "Parsing: context-free grammars, dependency and constituency parsing" in LAG-SSG 563. The rule probabilities are made up, so that they can be worked by hand. Every worked number is checked, and every picture drawn, by `scripts/diagrams/nlp_lessons.py`.
