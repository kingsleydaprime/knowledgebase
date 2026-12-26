---
id: 2d81e5fb-26ca-4e91-9482-8aed9eda4fc8
---

# Part-of-Speech Tagging 2: Hidden Markov Models and Viterbi

**A tagger that remembers one tag back can tell "water the plants" from "drink water", and it doesn't need to know what water is.**

## Before you start
<!-- bite: d4fb0d62-b3eb-4b14-87a4-eda63a1b6846 -->

- You can tag by counting, and you know $P(t \mid w)$: [[natural-language-processing/04-part-of-speech-tagging-1|Part-of-Speech Tagging 1]].
- You know that for two things to happen one after the other, you multiply their probabilities: [[mathematics/05-probability-statistics/03-probability/02-probability-by-hand|Probability by Hand]].

**After this lesson you will be able to:**

1. Find transition and emission probabilities from tagged sentences.
2. Score a whole row of tags for a sentence.
3. Find the best row of tags with the Viterbi algorithm, by hand.

## What a hidden Markov model tagger is
<!-- bite: 44bc69f0-5488-4903-b9a4-de8e0b861db1 -->

The tagger of part 1 looked at one word at a time. It said that the *can* on the shelf is a helping verb, although *the* stood right in front of it.

A **hidden Markov model** tagger uses two clues at once: the word itself, and the tag just before it. And it doesn't decide word by word. It looks for the best **row** of tags for the whole sentence.

A row of tags is called a **tag sequence**. *Sequence* means *things in a fixed order*.

To keep the tables small, we use only three tags in this lesson: D for determiners, N for nouns and V for verbs.

![The word water with two clues pointing at its tag: the word itself, and the tag before it.](images/nlp-hmm.svg)

## Think of it like this
<!-- bite: c188b762-d65e-457c-bf82-4f99addc280f -->

You are in your room, and somebody is busy in the kitchen. You can't see anything. You only hear sounds: water running, then a knife on a board, then something frying.

You can still say what is going on, from two kinds of clue:

- **The sound.** Frying makes one kind of noise, and washing makes another.
- **The order.** People cut the onions and *then* fry them. Nobody fries first and cuts later.

If one sound isn't clear, the order helps you out. A tagger does the same: the tags are the hidden work, and the words are the sounds.

Where it stops matching: you know how cooking goes, because you have cooked. The tagger only knows what it has counted.

![A closed kitchen door. Behind it are three hidden steps, wash, cut and fry, and in front are the three sounds you hear.](images/nlp-kitchen.svg)

## The two kinds of clue
<!-- bite: f160d845-31e7-42d5-af16-633f0fbacefd -->

> **The transition probability is the probability of a tag, given the tag just before it.**

> **The emission probability is the probability of a word, given its tag.**

A **transition** is a step from one state to the next. An **emission** is something that is sent out: the hidden tag sends out the word that we see.

We get both by counting, just as in part 1. $t_1$ is the tag before, and $t_2$ is the tag now:

$$P(t_2 \mid t_1) = \dfrac{C(t_1, t_2)}{C(t_1)} \qquad\qquad P(w \mid t) = \dfrac{C(t, w)}{C(t)}$$

For the first word there is no tag before. So we put a mark called **start** in front of every sentence, and count it like a tag.

Be careful! The emission is $P(w \mid t)$, the word given the tag. Part 1 used $P(t \mid w)$, the other way round.

![A chain of hidden tags, start to D to N to V, with arrows between them, and each tag sending a word down.](images/nlp-clues.svg)

## The model and its two promises
<!-- bite: 77395ba0-c994-4b83-9794-ea5c72880faf -->

> **A hidden Markov model (HMM) is a model with a chain of hidden states that we can't see, in which every state sends out something that we can see.**

**Hidden** means that we can't look at the states: nobody writes the tags into a text. **Markov** was a Russian mathematician. His name stands for the first of two promises that keep the model simple:

1. **Each tag depends only on the tag just before it.** Everything further back is forgotten.
2. **Each word depends only on its own tag.** Its neighbours don't matter for that.

Neither promise is really true. Language remembers much more! But they make the counting possible, and the model still works well.

More on such chains is in [[mathematics/05-probability-statistics/06-stochastic-processes/01-markov-chains|Markov Chains]].

![A chain of four tags. A glowing arrow shows that the last tag only looks at the one before it.](images/nlp-promises.svg)

## Worked example 1: count the two kinds of clue
<!-- bite: d275cd02-6a29-4c49-b79c-0161b6770ccf -->

Here is a whole training corpus:

| Sentence | Tags |
| :--- | :--- |
| the cook tastes the fish | D N V D N |
| cook the fish | V D N |
| the boys cook rice | D N V N |
| the boys fish | D N V |

Find $P(V \mid N)$, $P(D \mid V)$ and $P(\text{fish} \mid N)$.

Count the tags first: D 5 times, N 6 times, V 4 times. **What we know:** V comes right after N 3 times. D comes right after V 2 times. *Fish* is an N 2 times. **What we want:** $P(V \mid N) = ?$, $P(D \mid V) = ?$, $P(\text{fish} \mid N) = ?$

$$\begin{aligned}
P(V \mid N) &= \dfrac{C(N, V)}{C(N)} &&\text{put the values in} \\
P(V \mid N) &= \dfrac{3}{6} &&\text{divide} \\
P(V \mid N) &= \mathbf{0.5}
\end{aligned}$$

$$\begin{aligned}
P(D \mid V) &= \dfrac{C(V, D)}{C(V)} &&\text{put the values in} \\
P(D \mid V) &= \dfrac{2}{4} &&\text{divide} \\
P(D \mid V) &= \mathbf{0.5}
\end{aligned}$$

$$\begin{aligned}
P(\text{fish} \mid N) &= \dfrac{C(N, \text{fish})}{C(N)} &&\text{put the values in} \\
P(\text{fish} \mid N) &= \dfrac{2}{6} &&\text{divide} \\
P(\text{fish} \mid N) &= \mathbf{0.333}
\end{aligned}$$

**Your turn.** Find $P(N \mid D)$.

<details><summary>Check</summary>

After every one of the 5 D's comes an N. So $P(N \mid D) = \dfrac{5}{5}$, which is 1.

</details>

![The four tagged sentences, with the three steps from N to V marked in orange.](images/nlp-ex51.svg)

## Score a row of tags
<!-- bite: 29f71ff4-78ec-430f-bfb1-ff6bc970c90c -->

How good is one row of tags for a sentence? Walk through it from left to right, and multiply everything you meet: at each word, one transition and one emission.

$$P(\text{tags}, \text{words}) = P(t_1 \mid \text{start})\,P(w_1 \mid t_1) \times P(t_2 \mid t_1)\,P(w_2 \mid t_2) \times \dots$$

The row with the highest score wins.

From here on we use this small model. It was counted in a bigger corpus, and it knows only a few words. If a row adds up to less than 1, the rest belongs to tags and words that we leave out.

| From ↓ to → | D | N | V |
| :--- | :-: | :-: | :-: |
| start | 0.5 | 0.3 | 0.2 |
| D | 0 | 0.8 | 0 |
| N | 0.1 | 0.2 | 0.5 |
| V | 0.5 | 0.3 | 0.1 |

| Tag ↓ word → | the | water | plants | boys |
| :--- | :-: | :-: | :-: | :-: |
| D | 0.5 | 0 | 0 | 0 |
| N | 0 | 0.2 | 0.1 | 0.1 |
| V | 0 | 0.1 | 0.05 | 0 |

![A map with four stops, start, D, N and V, and an arrow with its probability for every step.](images/nlp-model.svg)

## Worked example 2: two rows for one sentence
<!-- bite: 3a25cb33-786f-49e4-8718-85990432a905 -->

Score *water the plants* with the tags N D N, and then with V D N. Which one is better?

**What we know:** the two tables of the model. **What we want:** $P_1 = ?$ for N D N, and $P_2 = ?$ for V D N.

$$\begin{aligned}
P_1 &= P(N \mid \text{start})P(\text{water} \mid N) \times P(D \mid N)P(\text{the} \mid D) \times P(N \mid D)P(\text{plants} \mid N) &&\text{put the values in} \\
P_1 &= 0.3 \times 0.2 \times 0.1 \times 0.5 \times 0.8 \times 0.1 &&\text{multiply the first two} \\
P_1 &= 0.06 \times 0.1 \times 0.5 \times 0.8 \times 0.1 &&\text{multiply the first two} \\
P_1 &= 0.006 \times 0.5 \times 0.8 \times 0.1 &&\text{multiply the first two} \\
P_1 &= 0.003 \times 0.8 \times 0.1 &&\text{multiply the first two} \\
P_1 &= 0.0024 \times 0.1 &&\text{multiply} \\
P_1 &= \mathbf{0.00024}
\end{aligned}$$

$$\begin{aligned}
P_2 &= P(V \mid \text{start})P(\text{water} \mid V) \times P(D \mid V)P(\text{the} \mid D) \times P(N \mid D)P(\text{plants} \mid N) &&\text{put the values in} \\
P_2 &= 0.2 \times 0.1 \times 0.5 \times 0.5 \times 0.8 \times 0.1 &&\text{multiply the first two} \\
P_2 &= 0.02 \times 0.5 \times 0.5 \times 0.8 \times 0.1 &&\text{multiply the first two} \\
P_2 &= 0.01 \times 0.5 \times 0.8 \times 0.1 &&\text{multiply the first two} \\
P_2 &= 0.005 \times 0.8 \times 0.1 &&\text{multiply the first two} \\
P_2 &= 0.004 \times 0.1 &&\text{multiply} \\
P_2 &= \mathbf{0.0004}
\end{aligned}$$

**V D N** wins, and it is right: *water* is an order here. On its own, *water* looked more like a noun. But a noun is seldom followed by *the*, and a verb often is. The neighbour changed the answer!

![Two paths for the same sentence with a number at every step. The path V D N ends higher, at 0.0004.](images/nlp-ex52.svg)

## Too many rows to try
<!-- bite: 3225ea9f-b467-41d1-874e-9af63424b928 -->

So we score every possible row and take the best? With 3 tags and 3 words there are $3 \times 3 \times 3 = 27$ rows. Now take a sentence of 10 words.

**What we know:** tags $T = 3$, words $n = 10$. **What we want:** $\text{rows} = ?$

$$\begin{aligned}
\text{rows} &= T^n &&\text{put the values in} \\
\text{rows} &= 3^{10} &&\text{work out the power} \\
\text{rows} &= \mathbf{59049}
\end{aligned}$$

With the 17 Universal tags and 20 words, the number has 25 digits. No computer will ever finish that.

But think: many of those rows are the same at the beginning. If two rows both have N at word 2, and one of them has a lower score up to there, can it still win later? No! From there on, both can take exactly the same steps. So throw the weaker one away at once.

![Two paths meet at the same box. The weaker one is cut off, and only the stronger one goes on.](images/nlp-prune.svg)

## The Viterbi algorithm
<!-- bite: 1e144291-eda8-417a-907c-cda82ee7f7f3 -->

> **The Viterbi algorithm finds the most probable sequence of hidden states. At each step it keeps, for every state, only the best path that ends there.**

An **algorithm** is a list of steps that always leads to the answer. This one is named after Andrew Viterbi.

$v(t)$ is the score of the best path that ends in tag $t$ at the present word.

1. **First word:** for each tag, $v(t) = P(t \mid \text{start}) \times P(w \mid t)$.
2. **Each next word:** for each tag $t$, multiply every old $v$ by the transition to $t$. Keep the biggest one, multiply it by the emission $P(w \mid t)$, and **write down which old tag it came from**.
3. **At the end:** take the tag with the biggest $v$, and follow your notes back to the start.

The note in step 2 is called a **back pointer**. A box with $v = 0$ is dead, and you can leave it out.

![A grid with a column for each word and a row for each tag. Arrows come into one box, and only the best is kept.](images/nlp-viterbi.svg)

## Worked example 3: Viterbi on "water the plants"
<!-- bite: 7bfd4df4-25bf-4067-9af1-cb21d3af4090 -->

**What we know:** the two tables of the model. **What we want:** $v = ?$ for every box, and then the best row of tags.

**Word 1, *water*.** A D can't be *water*, so only N and V live:

$$\begin{aligned}
v(N) &= P(N \mid \text{start}) \times P(\text{water} \mid N) &&\text{put the values in} \\
v(N) &= 0.3 \times 0.2 &&\text{multiply} \\
v(N) &= \mathbf{0.06}
\end{aligned}$$

$$\begin{aligned}
v(V) &= P(V \mid \text{start}) \times P(\text{water} \mid V) &&\text{put the values in} \\
v(V) &= 0.2 \times 0.1 &&\text{multiply} \\
v(V) &= \mathbf{0.02}
\end{aligned}$$

N leads, three to one. **Word 2, *the*.** Only D can be *the*. It can come from N or from V:

- from N: $0.06 \times 0.1 = 0.006$
- from V: $0.02 \times 0.5 = 0.01$, the bigger one. Note: **D came from V**.

$$\begin{aligned}
v(D) &= \text{biggest} \times P(\text{the} \mid D) &&\text{put the values in} \\
v(D) &= 0.01 \times 0.5 &&\text{multiply} \\
v(D) &= \mathbf{0.005}
\end{aligned}$$

**Word 3, *plants*.** Everything comes from D. The step from D to V is 0, so V is dead. Note: **N came from D**.

$$\begin{aligned}
v(N) &= v(D) \times P(N \mid D) \times P(\text{plants} \mid N) &&\text{put the values in} \\
v(N) &= 0.005 \times 0.8 \times 0.1 &&\text{multiply the first two} \\
v(N) &= 0.004 \times 0.1 &&\text{multiply} \\
v(N) &= \mathbf{0.0004}
\end{aligned}$$

Follow the notes back: N came from D, and D came from V. The answer is **V D N**, with the same 0.0004 as in example 2.

![The Viterbi grid for water the plants. V, D and N are joined by a thick green path, and N at the first word is left behind.](images/nlp-ex53.svg)

## Worked example 4: when every box is alive
<!-- bite: 5869cd95-9476-49a1-8b67-f3bc2f19c29e -->

Tag *boys water plants*.

**What we know:** the two tables of the model. **What we want:** $v = ?$ for every box, and then the best row of tags.

**Word 1, *boys*.** Only N can be *boys*:

$$\begin{aligned}
v(N) &= P(N \mid \text{start}) \times P(\text{boys} \mid N) &&\text{put the values in} \\
v(N) &= 0.3 \times 0.1 &&\text{multiply} \\
v(N) &= \mathbf{0.03}
\end{aligned}$$

**Word 2, *water*.** Everything comes from N:

$$\begin{aligned}
v(N) &= v(N) \times P(N \mid N) \times P(\text{water} \mid N) &&\text{put the values in} \\
v(N) &= 0.03 \times 0.2 \times 0.2 &&\text{multiply the first two} \\
v(N) &= 0.006 \times 0.2 &&\text{multiply} \\
v(N) &= \mathbf{0.0012}
\end{aligned}$$

$$\begin{aligned}
v(V) &= v(N) \times P(V \mid N) \times P(\text{water} \mid V) &&\text{put the values in} \\
v(V) &= 0.03 \times 0.5 \times 0.1 &&\text{multiply the first two} \\
v(V) &= 0.015 \times 0.1 &&\text{multiply} \\
v(V) &= \mathbf{0.0015}
\end{aligned}$$

**Word 3, *plants*.** Now both boxes have two ways in:

| To | From N | From V | Biggest | Times emission | $v$ |
| :-: | :--- | :--- | :-: | :-: | :-: |
| N | $0.0012 \times 0.2 = 0.00024$ | $0.0015 \times 0.3 = 0.00045$ | 0.00045, from V | 0.1 | **0.000045** |
| V | $0.0012 \times 0.5 = 0.0006$ | $0.0015 \times 0.1 = 0.00015$ | 0.0006, from N | 0.05 | **0.00003** |

The biggest at the end is N. It came from V, and V came from N. So the answer is **N V N**: the boys are watering plants.

Look at the second row. It means N N V, as if some "boys water" were planting something. It lost, but it was close.

![The Viterbi grid for boys water plants. All boxes for N and V are alive at words 2 and 3, and the green path is N, V, N.](images/nlp-ex54.svg)

## Worked example 5: how much work did we save?
<!-- bite: 1d870623-7053-4d25-abac-8838f463e00a -->

Viterbi looks at $T$ old tags for each of the $T$ new tags, at each of the $n$ words. How many looks does it need for the 17 Universal tags and 20 words?

**What we know:** $T = 17$, $n = 20$. **What we want:** $\text{looks} = ?$

$$\begin{aligned}
\text{looks} &= T^2 \times n &&\text{put the values in} \\
\text{looks} &= 17^2 \times 20 &&\text{square the 17} \\
\text{looks} &= 289 \times 20 &&\text{multiply} \\
\text{looks} &= \mathbf{5780}
\end{aligned}$$

A number with 25 digits has become 5,780, and the answer is exactly the same. Nothing was guessed!

![Two bars. Trying every row needs a number with 25 digits, and Viterbi needs 5,780.](images/nlp-ex55.svg)

## Viterbi in code
<!-- bite: 597a5f6b-a36b-45ad-9519-525027da4d89 -->

Save this as `viterbi.py`, and run it with `python3 viterbi.py`:

```python
step = {                              # transition probabilities
    "start": {"D": 0.5, "N": 0.3, "V": 0.2},
    "D": {"D": 0.0, "N": 0.8, "V": 0.0},
    "N": {"D": 0.1, "N": 0.2, "V": 0.5},
    "V": {"D": 0.5, "N": 0.3, "V": 0.1},
}
emit = {                              # emission probabilities
    "D": {"the": 0.5},
    "N": {"water": 0.2, "plants": 0.1, "boys": 0.1},
    "V": {"water": 0.1, "plants": 0.05},
}

def viterbi(words):
    v = {"start": 1.0}
    notes = []
    for word in words:
        new, back = {}, {}
        for t in emit:
            best = max(v, key=lambda old: v[old] * step[old][t])
            new[t] = v[best] * step[best][t] * emit[t].get(word, 0.0)
            back[t] = best
        v = new
        notes.append(back)
    last = max(v, key=v.get)
    tags = [last]
    for back in reversed(notes[1:]):  # follow the notes back
        tags.append(back[tags[-1]])
    return tags[::-1], v[last]

for text in ("water the plants", "boys water plants"):
    tags, score = viterbi(text.split())
    print(text, "->", " ".join(tags), f"{score:.6f}")
```

It should print:

```text
water the plants -> V D N 0.000400
boys water plants -> N V N 0.000045
```

## Where this model stops
<!-- bite: e063beee-9066-496f-b2d0-df4993ead8ba -->

- **Tiny numbers.** After 200 words the score is so small that the computer writes 0. Real programs add **logarithms** instead of multiplying: a logarithm turns "times" into "plus".
- **Unknown words.** A word that was never counted has emission 0 for every tag, and one zero kills the whole path. The cure is called smoothing: [[natural-language-processing/09-smoothing|Smoothing]].
- **A short memory.** It sees only one tag back. In *the boys that you saw yesterday **water** plants*, the clue is too far away.

Newer taggers use neural networks that read the whole sentence at once. But the same Viterbi idea still finds the best path in speech recognition, in phones and in the study of DNA.

![Three cards: numbers that shrink to zero, a word nobody has seen, and a clue that is too far away.](images/nlp-limits.svg)

## Common pitfalls
<!-- bite: 69a2fe65-2615-419f-b6ae-8b17d5882197 -->

1. **Turning the emission round.** It is $P(\text{word} \mid \text{tag})$: divide by the count of the **tag**.
2. **Taking the best tag at each word.** N was best at *water*, and it was wrong. Only the notes at the end give the answer.
3. **Forgetting to write down where a box came from.** Then you have a score, but no path.
4. **Choosing the biggest $v$, not the biggest $v \times$ transition,** when you fill a box.
5. **Forgetting the first step from the start.**
6. **Reading a transition table the wrong way.** Here the row is the tag **before**.

## Check your understanding
<!-- bite: 5817d97f-da56-4b98-86b3-f5179868e49e -->

1. <!-- q: mcq id="2847ed54" -->
   In a hidden Markov model tagger, what is hidden?

   - [ ] The words
   - [x] The tags
   - [ ] The probabilities

   <details><summary>Answer</summary>

   We see the words. The tags aren't written in the text, so we have to find them.

   </details>

2. <!-- q: mcq id="9af9c644" -->
   Which of these is an emission probability?

   - [ ] $P(\text{NOUN} \mid \text{DET})$
   - [x] $P(\text{rice} \mid \text{NOUN})$
   - [ ] $P(\text{NOUN} \mid \text{rice})$

   <details><summary>Answer</summary>

   An emission is a word, given its tag. The first one is a transition. The last one is what the most-frequent-tag tagger uses.

   </details>

3. <!-- q: gap id="42920f83" answers="transition;back pointer|backpointer" -->
   The probability of a tag, given the tag before it, is a ___ probability. The note that says which old tag a box came from is a ___.

   <details><summary>Answer</summary>

   Transition, back pointer.

   </details>

4. <!-- q: open id="2c8e0803" -->
   Why may the Viterbi algorithm throw away the weaker of two paths that meet at the same tag?

   <details><summary>Answer</summary>

   Each tag depends only on the tag just before it. So from the meeting point on, both paths can take exactly the same steps, with the same probabilities. The path that is weaker there stays weaker for ever, so it can't become the best one.

   </details>

## Check your understanding: worked problems
<!-- bite: 81762cf0-9975-486f-b153-992242143440 -->

1. <!-- q: exact id="30b4651e" answer="0.6" accept="60%|3/5" -->
   In a tagged corpus, the tag ADJ appears 50 times. Right after it, NOUN comes 30 times. What is $P(\text{NOUN} \mid \text{ADJ})$?

   <details><summary>Answer</summary>

   **What we know:** $C(\text{ADJ}, \text{NOUN}) = 30$, $C(\text{ADJ}) = 50$. **What we want:** $P(\text{NOUN} \mid \text{ADJ}) = ?$

   $$\begin{aligned}
   P(\text{NOUN} \mid \text{ADJ}) &= \dfrac{C(\text{ADJ}, \text{NOUN})}{C(\text{ADJ})} &&\text{put the values in} \\
   P(\text{NOUN} \mid \text{ADJ}) &= \dfrac{30}{50} &&\text{divide} \\
   P(\text{NOUN} \mid \text{ADJ}) &= \mathbf{0.6}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="41465bdc" answer="0.04" accept="4%|1/25" -->
   The tag VERB appears 200 times in a corpus, and 8 of them are the word *eat*. What is $P(\text{eat} \mid \text{VERB})$?

   <details><summary>Answer</summary>

   **What we know:** $C(\text{VERB}, \text{eat}) = 8$, $C(\text{VERB}) = 200$. **What we want:** $P(\text{eat} \mid \text{VERB}) = ?$

   $$\begin{aligned}
   P(\text{eat} \mid \text{VERB}) &= \dfrac{C(\text{VERB}, \text{eat})}{C(\text{VERB})} &&\text{put the values in} \\
   P(\text{eat} \mid \text{VERB}) &= \dfrac{8}{200} &&\text{divide} \\
   P(\text{eat} \mid \text{VERB}) &= \mathbf{0.04}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="6839dca0" answer="0.012" -->
   Score *the fish* with the tags D N. The model says: $P(D \mid \text{start}) = 0.4$, $P(\text{the} \mid D) = 0.5$, $P(N \mid D) = 0.6$, $P(\text{fish} \mid N) = 0.1$.

   <details><summary>Answer</summary>

   **What we know:** the four probabilities. **What we want:** $P = ?$

   $$\begin{aligned}
   P &= P(D \mid \text{start})\,P(\text{the} \mid D) \times P(N \mid D)\,P(\text{fish} \mid N) &&\text{put the values in} \\
   P &= 0.4 \times 0.5 \times 0.6 \times 0.1 &&\text{multiply the first two} \\
   P &= 0.2 \times 0.6 \times 0.1 &&\text{multiply the first two} \\
   P &= 0.12 \times 0.1 &&\text{multiply} \\
   P &= \mathbf{0.012}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="d89d02ef" answer="0.0024" -->
   In a Viterbi grid, the old boxes are $v(N) = 0.02$ and $v(V) = 0.03$. The steps are $P(V \mid N) = 0.6$ and $P(V \mid V) = 0.1$. The new word has the emission 0.2 for V. What is the new $v(V)$?

   <details><summary>Answer</summary>

   From N: $0.02 \times 0.6 = 0.012$. From V: $0.03 \times 0.1 = 0.003$. The bigger one is 0.012, from N.

   **What we know:** $\text{biggest} = 0.012$, emission 0.2. **What we want:** $v(V) = ?$

   $$\begin{aligned}
   v(V) &= \text{biggest} \times P(w \mid V) &&\text{put the values in} \\
   v(V) &= 0.012 \times 0.2 &&\text{multiply} \\
   v(V) &= \mathbf{0.0024}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="b68587dd" answer="1000" -->
   A tagger has 10 tags. How many looks does the Viterbi algorithm need for a sentence of 10 words, if it looks at every old tag for every new tag at every word?

   <details><summary>Answer</summary>

   **What we know:** $T = 10$, $n = 10$. **What we want:** $\text{looks} = ?$

   $$\begin{aligned}
   \text{looks} &= T^2 \times n &&\text{put the values in} \\
   \text{looks} &= 10^2 \times 10 &&\text{square the 10} \\
   \text{looks} &= 100 \times 10 &&\text{multiply} \\
   \text{looks} &= \mathbf{1000}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 8caa7f71-542a-43c1-8955-4947c4f456f8 -->

1. <!-- card: id="4ea7ccac" --> What is a transition probability?

   <details><summary>Answer</summary>

   The probability of a tag, given the tag just before it: $P(t_2 \mid t_1) = \dfrac{C(t_1, t_2)}{C(t_1)}$.

   </details>

2. <!-- card: id="578a7abc" --> What is an emission probability?

   <details><summary>Answer</summary>

   The probability of a word, given its tag: $P(w \mid t) = \dfrac{C(t, w)}{C(t)}$.

   </details>

3. <!-- card: id="05ae662a" --> What is a hidden Markov model?

   <details><summary>Answer</summary>

   A model with a chain of hidden states that we can't see, in which every state sends out something that we can see.

   </details>

4. <!-- card: id="0cd64a63" --> What are the two promises of a hidden Markov model tagger?

   <details><summary>Answer</summary>

   Each tag depends only on the tag before it, and each word depends only on its own tag.

   </details>

5. <!-- card: id="5c1fa471" --> What does the Viterbi algorithm keep at each step?

   <details><summary>Answer</summary>

   For every state, only the best path that ends there, and a note of where it came from.

   </details>

## Practice — independent task
<!-- bite: 9d541d4c-d207-46e9-bb5f-4dfea748fc1c -->

1. Write five short sentences that use only determiners, nouns and verbs. Use one word as a noun in one sentence and as a verb in another.
2. Tag them by hand, and count your transitions and emissions.
3. Make a new sentence from your words. Fill in the Viterbi grid on paper, with a back pointer in every box.
4. Put your tables into `viterbi.py`, and compare.

**Done when:** the program gives the same row of tags and the same score as your paper.

## Before moving on
<!-- bite: e9f4b24d-6842-4b80-a17d-305d6d1898c3 -->

You are done when you can, with the lesson closed:

- [ ] Find a transition and an emission probability from tagged sentences.
- [ ] Score a row of tags.
- [ ] Fill in a Viterbi grid, and read the best row from the back pointers.

Now the computer knows that *Dangote* is a proper noun. But is it a man, or his company? For that, one word is not enough. **Next:** [[natural-language-processing/06-named-entity-recognition|Named Entity Recognition]].

## Related
<!-- bite: 660555ca-670a-490a-9082-f92b496633bc -->

- [[mathematics/05-probability-statistics/06-stochastic-processes/01-markov-chains|Markov Chains]]: chains in which you can see the states
- [[dsa/03-algorithms/07-dynamic-programming/index|Dynamic Programming]]: the idea behind Viterbi, keep the best and never count twice
- [[machine-learning/10-sequence-models-and-nlp/02-rnns-lstms-grus|RNNs, LSTMs and GRUs]]: networks with a longer memory

## About this lesson
<!-- bite: 5008e79d-e650-4f3b-89c7-403fcfa49ed1 -->

- **Not run yet:** `viterbi.py` hasn't been run, so its output here is what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** Intermediate in natural language processing. **Covers:** transition and emission probabilities, the hidden Markov model and its assumptions, scoring a tag sequence, and the Viterbi algorithm with back pointers. Part 2 of 2 on part-of-speech tagging. For "Part-of-speech tagging" in LAG-SSG 563. The numbers of the small model are made up, so that they can be worked by hand. Every worked number is checked, and every picture drawn, by `scripts/diagrams/nlp_lessons.py`.
