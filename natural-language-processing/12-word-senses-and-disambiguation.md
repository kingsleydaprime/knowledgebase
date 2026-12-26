---
id: db4bc157-c2ad-4362-b195-d037ffa4cf7a
---

# Word Senses and Disambiguation

**One spelling can hide several meanings, and the words around it tell you which one is meant.**

## Before you start
<!-- bite: 5f323215-7530-4e77-bb25-900bcaa9bdab -->

- You know what stop words and stems are: [[natural-language-processing/03-stop-words-stemming-and-lemmatisation|Stop Words, Stemming and Lemmatisation]].
- You can use add-one smoothing: [[natural-language-processing/09-smoothing|Smoothing]].

**After this lesson you will be able to:**

1. Tell apart two unrelated meanings and two related ones.
2. Choose a meaning with a dictionary, by the Lesk method.
3. Choose a meaning by counting, with naive Bayes.

## What a word sense is
<!-- bite: ff55d324-d11e-4dd8-952a-75f2f1d76099 -->

*I am going to the bank.* Are you going to collect money, or to catch fish?

The tagger says that *bank* is a noun. The parser says what it depends on. Neither of them can tell a money bank from a river bank! The spelling is the same, but there are two meanings.

> **A word sense is one of the meanings of a word.**

So *bank* has a money sense and a river sense. We write them with small numbers, such as bank₁ and bank₂.

You choose the right one all day long and never notice. A computer has to work for it. Without that, a translator can put you on a river when you wanted cash.

![The word bank in the middle, with an arrow to a building with money and an arrow to the side of a river.](images/nlp-bank.svg)

## Think of it like this
<!-- bite: ad7e933b-8af9-432d-a956-b17bc0871533 -->

There are three Emekas in your street. Your mother says: "Emeka has scored again!" You think of the one who plays football. She says: "Emeka has repaired my phone." Now you think of the one with the shop.

She never said which Emeka. The **other words** told you: *scored*, *repaired*, *phone*.

A word with many senses is like the name Emeka. And the words around it are called its **context**.

Where it stops matching: the three Emekas are three clearly different people. The senses of a word can be very close to each other, and even dictionaries don't agree on how many there are.

![Three boys called Emeka, with a ball, a phone and a book. The word scored points to the one with the ball.](images/nlp-emeka.svg)

## Strangers and cousins
<!-- bite: d9856f22-8c15-481b-902c-65d692f8fb80 -->

Two senses of a word can stand to each other in two ways:

> **Homonymy is when one spelling has senses that have nothing to do with each other.**

A *bat* flies at night, and a *bat* hits a ball. They are strangers who happen to have the same name.

> **Polysemy is when one word has several senses that are related.**

You have a *mouth*, and a river has a *mouth*. Both are openings! These senses are cousins.

The Greek parts help you to remember: *homo* means *same*, *poly* means *many*, and *-onymy* and *-semy* are about names and meanings.

Why does it matter? Mixing up strangers gives nonsense. Mixing up cousins often does little harm. So a program should work hardest on the strangers.

![On the left two bats, an animal and a stick, with a wall between them. On the right two mouths, of a face and of a river, joined by a line.](images/nlp-cousins.svg)

## A dictionary for computers
<!-- bite: 81e6bd17-d2b5-4ddd-9c83-76da3e1f239d -->

To choose a sense, the computer needs a list of senses. The best-known one for English is **WordNet**. It holds about 117,000 meanings.

1. **Gloss**: This is the short explanation of a sense, as in a dictionary. For example: *the land along the side of a river*.
2. **Synset**: This is short for *synonym set*. It is a group of words that share one sense, such as *car* and *automobile*.
3. **Hypernym**: This is the more general thing. *Bird* is a hypernym of *parrot*.
4. **Hyponym**: This is the more special thing. *Parrot* is a hyponym of *bird*.
5. **Meronym**: This is a part of something. *Wheel* is a meronym of *car*.
6. **Antonym**: This is the opposite, such as *hot* and *cold*.

*Hyper* means *over*, and *hypo* means *under*. So the hypernym stands above in the picture. Every arrow up says "is a kind of".

![A small tree. Animal is above bird, bird is above parrot and crane, and wing hangs on bird as a part.](images/nlp-wordnet.svg)

## The task: choose a sense
<!-- bite: fb8fd7cb-0adb-4ede-ac18-0f6485609de7 -->

> **Word sense disambiguation (WSD) is the task of choosing the right sense of a word in its sentence.**

Try saying *disambiguation* three times fast! Cut it up: *ambiguous* means *having more than one meaning*, and *dis-* takes that away. So it's just "making it clear which one".

There are three things on the table each time:

- the **target word**, the one we must decide about, such as *bank*
- its **senses**, from a list
- its **context**, the words around it

We will do it in three ways, and each is a bit cleverer than the one before: always take the most common sense, compare with a dictionary, and learn from examples.

![The target word and its context go into a box with a list of senses, and one sense comes out.](images/nlp-wsd.svg)

## Worked example 1: always the same answer
<!-- bite: c7b251eb-e7d0-4b69-af48-774287f5ad83 -->

The laziest method doesn't look at the sentence at all. Count which sense is the most common, and always answer that. It is called the **most frequent sense** method, and it's the same trick as the most-frequent-tag tagger.

In a corpus that people have marked, *bank* comes 50 times: 40 times about money, and 10 times about a river. How often is the lazy method right?

**What we know:** $C(\text{money}) = 40$, $C(\text{bank}) = 50$. **What we want:** $\text{accuracy} = ?$

$$\begin{aligned}
\text{accuracy} &= \dfrac{C(\text{money})}{C(\text{bank})} &&\text{put the values in} \\
\text{accuracy} &= \dfrac{40}{50} &&\text{divide} \\
\text{accuracy} &= \mathbf{0.8}
\end{aligned}$$

80% for no work! Such an easy method that others must beat is called a **baseline**. If your clever program gets 78%, throw it away.

But it is wrong at **every** river bank. A fisherman would not be happy.

![Fifty small squares, 40 for money and 10 for a river. The lazy method gets all the river squares wrong.](images/nlp-ex121.svg)

## Use the dictionary: the Lesk method
<!-- bite: 8a428256-e61c-4fa0-b436-898c4b53f0b4 -->

> **The Lesk algorithm chooses the sense whose dictionary entry shares the most words with the context.**

Michael Lesk had this idea in 1986. Think about it: the entry for the money sense will use words such as *money* and *lend*. People who talk about that sense use the same words!

1. Take the context, without the target word and without the stop words.
2. For each sense, take the words of its gloss and of its example sentence, also without them.
3. Count how many **different** words are in both. This is called the **overlap**.
4. The sense with the biggest overlap wins. If there is a tie, take the most common sense.

It needs no training at all. A dictionary is enough.

![Two circles of words, the context and the entry, with lends and money in the part they share.](images/nlp-lesk.svg)

## Worked example 2: a bank that lends
<!-- bite: b9ce0d2a-21d5-44ae-a292-0758cd888fa2 -->

Which *bank* is it in ***The bank lends money to farmers***? This is our dictionary:

| Sense | Gloss | Example |
| :--- | :--- | :--- |
| bank₁ | a place that keeps money for people and lends it to them | I went to the bank to save my money |
| bank₂ | the land along the side of a river or a canal | they sat on the bank and watched the water |

**Step 1: clean the context.** Without *bank* and the stop words, we keep: *lends, money, farmers*.

**Step 2: clean the entries.**

- bank₁: *place, keeps, **money**, people, **lends**, went, save*
- bank₂: *land, along, side, river, canal, sat, watched, water*

**Step 3: count the overlap.**

| Sense | Shared words | Overlap |
| :--- | :--- | :-: |
| bank₁ | lends, money | **2** |
| bank₂ | none | 0 |

The answer is **bank₁**, the one with the money.

*Money* stands twice in the entry of bank₁, in the gloss and in the example. We count it once, because we count different words.

![The three words of the context, with green lines from lends and money to the entry of bank 1.](images/nlp-ex122.svg)

## Worked example 3: one shared word, and none
<!-- bite: e5678c14-965b-4d42-bf0c-585594249398 -->

Try the same dictionary on two more sentences.

**(a) *The boys fished from the bank of the river.*** The context is *boys, fished, river*.

| Sense | Shared words | Overlap |
| :--- | :--- | :-: |
| bank₁ | none | 0 |
| bank₂ | river | **1** |

One word is enough: **bank₂**.

**(b) *The bank was closed on Friday.*** The context is *closed, Friday*.

| Sense | Shared words | Overlap |
| :--- | :--- | :-: |
| bank₁ | none | 0 |
| bank₂ | none | 0 |

A tie at zero! Then we fall back on the most common sense: **bank₁**. This time it is right, but it was only a guess.

That is the weak side of the method. Dictionary entries are short, so often nothing matches. You can help it a little: use stems, so that *fished* matches *fish*, and add the entries of the hypernyms too.

![Two sentences. In the first, river matches bank 2. In the second, nothing matches, and the most common sense is taken.](images/nlp-ex123.svg)

## Learn from examples: naive Bayes
<!-- bite: 1b7628b9-cc7d-408f-acde-0bf6f6eea326 -->

You know that clouds and wind mean rain, because you have seen it many times. Let the computer do the same: give it sentences in which people have marked the sense, and count which words come with which sense.

Then score each sense $s$ with the clue words $w_1, w_2, \dots$ of the sentence:

$$\text{score}(s) = P(s) \times P(w_1 \mid s) \times P(w_2 \mid s) \times \dots$$

- $P(s)$ is how common the sense is by itself. It is called the **prior**: what you believe *before* you look.
- $P(w \mid s)$ is how often the clue word comes with that sense.

The highest score wins. This method is called **naive Bayes**. *Naive* means *too simple*, because it acts as if the clue words had nothing to do with each other. Bayes was an English minister who loved probability.

A clue that never came with a sense would give 0 and kill the score. So we smooth it, and add one to each count:

$$P(w \mid s) = \dfrac{C(w, s) + 1}{N_s + V}$$

$N_s$ is the number of all clue words counted with the sense, and $V$ is the number of different clue words. More about it is in [[machine-learning/06-classical-ml/17-naive-bayes-1|Naive Bayes 1]].

![Two bags of words, one for the crane that is a bird and one for the crane that is a machine.](images/nlp-bags.svg)

## Worked example 4: what kind of crane?
<!-- bite: e2aa3891-98d6-424d-9cb6-2353ba2196ff -->

A *crane* is a tall bird, and also a tall machine that lifts things. In the training sentences 40% were birds and 60% machines. These clue words were counted:

| | flew | water | wings | nest | tree | lifted | heavy | steel | driver | road | $N_s$ |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| bird | 4 | 3 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 10 |
| machine | 0 | 0 | 0 | 0 | 0 | 4 | 5 | 3 | 2 | 1 | 15 |

There are $V = 10$ different clue words. So the bottom is $10 + 10 = 20$ for the bird, and $15 + 10 = 25$ for the machine.

Which one is it in *the **crane** flew over the water*?

**What we know:** for the bird, *flew* has $\frac{4 + 1}{20} = 0.25$ and *water* has $\frac{3 + 1}{20} = 0.2$. For the machine, both have $\frac{0 + 1}{25} = 0.04$. **What we want:** $\text{score}(\text{bird}) = ?$ and $\text{score}(\text{machine}) = ?$

$$\begin{aligned}
\text{score}(\text{bird}) &= P(\text{bird}) \times P(\text{flew} \mid \text{bird}) \times P(\text{water} \mid \text{bird}) &&\text{put the values in} \\
\text{score}(\text{bird}) &= 0.4 \times 0.25 \times 0.2 &&\text{multiply the first two} \\
\text{score}(\text{bird}) &= 0.1 \times 0.2 &&\text{multiply} \\
\text{score}(\text{bird}) &= \mathbf{0.02}
\end{aligned}$$

$$\begin{aligned}
\text{score}(\text{machine}) &= P(\text{machine}) \times P(\text{flew} \mid \text{machine}) \times P(\text{water} \mid \text{machine}) &&\text{put the values in} \\
\text{score}(\text{machine}) &= 0.6 \times 0.04 \times 0.04 &&\text{multiply the first two} \\
\text{score}(\text{machine}) &= 0.024 \times 0.04 &&\text{multiply} \\
\text{score}(\text{machine}) &= \mathbf{0.00096}
\end{aligned}$$

The **bird** wins, about twenty times over. The machine was more common, but the two clues were stronger.

![Two bars, 0.02 for the bird and 0.00096 for the machine, with the bird above the water.](images/nlp-ex124.svg)

## Worked example 5: clues that disagree
<!-- bite: bcd1bd3d-09fe-45fe-ae95-bb3a1aab46e6 -->

Which crane is it in *the **crane** lifted a heavy box out of the water*? *Lifted* and *heavy* say machine, but *water* says bird. *Box* was never counted, so we leave it out.

**What we know:** the prior is 0.4 for the bird and 0.6 for the machine. With add-one smoothing, the clues have:

| | lifted | heavy | water |
| :--- | :-: | :-: | :-: |
| bird | $\frac{1}{20} = 0.05$ | $\frac{1}{20} = 0.05$ | $\frac{4}{20} = 0.2$ |
| machine | $\frac{5}{25} = 0.2$ | $\frac{6}{25} = 0.24$ | $\frac{1}{25} = 0.04$ |

**What we want:** $\text{score}(\text{bird}) = ?$ and $\text{score}(\text{machine}) = ?$

$$\begin{aligned}
\text{score}(\text{bird}) &= P(\text{bird}) \times P(\text{lifted}) \times P(\text{heavy}) \times P(\text{water}) &&\text{put the values in} \\
\text{score}(\text{bird}) &= 0.4 \times 0.05 \times 0.05 \times 0.2 &&\text{multiply the first two} \\
\text{score}(\text{bird}) &= 0.02 \times 0.05 \times 0.2 &&\text{multiply the first two} \\
\text{score}(\text{bird}) &= 0.001 \times 0.2 &&\text{multiply} \\
\text{score}(\text{bird}) &= \mathbf{0.0002}
\end{aligned}$$

$$\begin{aligned}
\text{score}(\text{machine}) &= P(\text{machine}) \times P(\text{lifted}) \times P(\text{heavy}) \times P(\text{water}) &&\text{put the values in} \\
\text{score}(\text{machine}) &= 0.6 \times 0.2 \times 0.24 \times 0.04 &&\text{multiply the first two} \\
\text{score}(\text{machine}) &= 0.12 \times 0.24 \times 0.04 &&\text{multiply the first two} \\
\text{score}(\text{machine}) &= 0.0288 \times 0.04 &&\text{multiply} \\
\text{score}(\text{machine}) &= \mathbf{0.001152}
\end{aligned}$$

The **machine** wins, nearly six to one. Two clues beat one. And without smoothing? Both scores would be 0, and we would know nothing!

![A pair of scales. Lifted and heavy pull down the side of the machine, and water is alone on the side of the bird.](images/nlp-ex125.svg)

## Three good habits of words
<!-- bite: 37d8ee4f-8873-47c1-801f-75e742afa877 -->

Researchers have noticed some habits that make the work easier:

1. **The nearest words are the strongest clues.** In *savings bank* or *river bank*, the word just before settles it. Two words that often come side by side are called a **collocation**.
2. **One sense per text.** If *bank* means the money kind at the top of a news story, it nearly always means that all the way down. So decide once for the whole text.
3. **Grammar helps.** *I bank with them* is a verb, and a river can't do that. So tag the text first.

![Three cards: savings bank, a page on which every bank is the same, and bank as a verb.](images/nlp-habits.svg)

## Lesk in code
<!-- bite: 320088b1-11b3-4314-a957-1a8ca510a152 -->

Save this as `lesk.py`, and run it with `python3 lesk.py`:

```python
stop = set("a the to of and or it i my they them that for on from was is".split())
entries = {                                 # the most common sense comes first
    "money": "a place that keeps money for people and lends it to them "
             "i went to the bank to save my money",
    "river": "the land along the side of a river or a canal "
             "they sat on the bank and watched the water",
}

def clean(text, target):
    return set(text.lower().split()) - stop - {target}

def lesk(sentence, target):
    context = clean(sentence, target)
    overlap = {s: len(context & clean(e, target)) for s, e in entries.items()}
    return max(overlap, key=overlap.get), overlap

for line in ("The bank lends money to farmers",
             "The boys fished from the bank of the river",
             "The bank was closed on Friday"):
    print(*lesk(line, "bank"))
```

It should print:

```text
money {'money': 2, 'river': 0}
river {'money': 0, 'river': 1}
money {'money': 0, 'river': 0}
```

At a tie, `max` takes the first entry. That's why the most common sense stands first in the list.

## How good can it get?
<!-- bite: b75d6afb-1dd2-43ad-a570-c8ebd7d359e4 -->

On the usual English tests, always taking the most frequent sense gets about 65% right. The best programs today, built on neural networks, get about 80%.

Why not 100%? Give the same sentences to two **people**, with the fine list of senses in WordNet. They agree only about 70 to 80 times in 100! Some senses are so close that nobody can say which one was meant.

With strangers such as the two bats, it is much easier. People and programs get well over 90%.

How do the neural ones do it? They turn each word into a list of numbers that depends on the whole sentence. So *bank* near *river* gets other numbers than *bank* near *loan*. Then they look for the sense whose numbers are the closest.

![Four bars: 65 for the most frequent sense, 80 for the best programs, 70 to 80 for two people, and over 90 for unrelated senses.](images/nlp-ceiling.svg)

## Common pitfalls
<!-- bite: 65747665-54c3-4cfa-b86d-491535fe08f0 -->

1. **Counting the target word in the overlap.** *Bank* is in every entry of *bank*. It tells you nothing.
2. **Counting stop words.** *The* and *of* match everything.
3. **Forgetting the prior in naive Bayes.** A common sense starts with a head start.
4. **Not comparing with the baseline.** 80% sounds good, until you know that the lazy method gets 80% too.
5. **Mixing up hypernym and hyponym.** The hy**per**nym is the u**pper** one.

## Practice — independent task
<!-- bite: 362ca686-6aac-497d-ab8b-c4f050be18c4 -->

1. Choose a word with two unrelated senses, such as *match*, *bark*, *palm* or *ring*.
2. Write a gloss and an example sentence for each sense.
3. Write six sentences with the word, and find the overlaps by hand.
4. Put your entries into `lesk.py`, and test your six sentences.

**Done when:** you know how many of the six are right, and you have made one wrong one right with a better gloss.

## Check your understanding
<!-- bite: 4e9763a1-ca1b-41aa-b2dc-2823119faf40 -->

1. <!-- q: mcq id="055a9920" -->
   Which pair of senses is homonymy (strangers, not cousins)?

   - [ ] the *foot* of a person and the *foot* of a mountain
   - [x] the *bark* of a dog and the *bark* of a tree
   - [ ] the *head* of a girl and the *head* of a school

   <details><summary>Answer</summary>

   The noise of a dog has nothing to do with the skin of a tree. A foot is at the bottom, and a head is at the top, so those senses are related.

   </details>

2. <!-- q: mcq id="dfffe631" -->
   *Yam* is a kind of *food*. What is *food* to *yam*?

   - [x] A hypernym
   - [ ] A hyponym
   - [ ] A meronym

   <details><summary>Answer</summary>

   *Food* is the more general word, so it stands above. *Yam* is a hyponym of *food*.

   </details>

3. <!-- q: gap id="fe489d92" answers="gloss;context" -->
   The short explanation of a sense in a dictionary is called its ___. The words around the target word are called its ___.

   <details><summary>Answer</summary>

   Gloss, context.

   </details>

4. <!-- q: open id="a73285bc" -->
   A new program for word senses gets 72% on a test. Why must you know the score of the most frequent sense method before you praise it?

   <details><summary>Answer</summary>

   The most frequent sense method doesn't look at the sentence at all. If it already gets 75% on the same test, the new program is worse than no thinking. The baseline shows how much of a score is really earned.

   </details>

## Check your understanding: worked problems
<!-- bite: 8fcf5007-40db-4744-ab01-a113fae205c6 -->

1. <!-- q: exact id="ea31fa30" answer="0.65" accept="65%|13/20" -->
   *Palm* comes 60 times in a marked corpus: 39 times as a part of the hand and 21 times as a tree. What is the accuracy of the most frequent sense method on these 60?

   <details><summary>Answer</summary>

   **What we know:** $C(\text{hand}) = 39$, $C(\text{palm}) = 60$. **What we want:** $\text{accuracy} = ?$

   $$\begin{aligned}
   \text{accuracy} &= \dfrac{C(\text{hand})}{C(\text{palm})} &&\text{put the values in} \\
   \text{accuracy} &= \dfrac{39}{60} &&\text{divide} \\
   \text{accuracy} &= \mathbf{0.65}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="48c7d2d0" answer="2" accept="two" -->
   The sentence is *the pupil opened his book in class*. The entry for the school sense is *a child who learns in a school class; the pupil read her book*. Leave out *pupil* and small words such as *the*, *a*, *in*, *his* and *her*. How big is the overlap?

   <details><summary>Answer</summary>

   The context is *opened, book, class*. The entry has *child, learns, school, class, read, book*. They share *book* and *class*, so the overlap is **2**.

   </details>

3. <!-- q: exact id="a95d50be" answer="0.1" accept="1/10|10%" -->
   The clue word *leaf* was counted 2 times with the tree sense of *palm*. All clue words with that sense add up to 18, and there are 12 different clue words. What is $P(\text{leaf} \mid \text{tree})$ with add-one smoothing?

   <details><summary>Answer</summary>

   **What we know:** $C(\text{leaf}, \text{tree}) = 2$, $N_s = 18$, $V = 12$. **What we want:** $P(\text{leaf} \mid \text{tree}) = ?$

   $$\begin{aligned}
   P(\text{leaf} \mid \text{tree}) &= \dfrac{C(\text{leaf}, \text{tree}) + 1}{N_s + V} &&\text{put the values in} \\
   P(\text{leaf} \mid \text{tree}) &= \dfrac{2 + 1}{18 + 12} &&\text{add the top} \\
   P(\text{leaf} \mid \text{tree}) &= \dfrac{3}{18 + 12} &&\text{add the bottom} \\
   P(\text{leaf} \mid \text{tree}) &= \dfrac{3}{30} &&\text{divide} \\
   P(\text{leaf} \mid \text{tree}) &= \mathbf{0.1}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="0ec6be8d" answer="0.03" -->
   Naive Bayes scores the animal sense of *bat*. The prior is 0.3, and the clues are $P(\text{night} \mid \text{animal}) = 0.5$ and $P(\text{cave} \mid \text{animal}) = 0.2$. What is the score?

   <details><summary>Answer</summary>

   **What we know:** the prior 0.3 and the clues 0.5 and 0.2. **What we want:** $\text{score} = ?$

   $$\begin{aligned}
   \text{score} &= P(\text{animal}) \times P(\text{night} \mid \text{animal}) \times P(\text{cave} \mid \text{animal}) &&\text{put the values in} \\
   \text{score} &= 0.3 \times 0.5 \times 0.2 &&\text{multiply the first two} \\
   \text{score} &= 0.15 \times 0.2 &&\text{multiply} \\
   \text{score} &= \mathbf{0.03}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: a7ac97f7-e87b-4e88-a9ea-0ef83ca7c62f -->

1. <!-- card: id="f04c9cbe" --> What is word sense disambiguation?

   <details><summary>Answer</summary>

   The task of choosing the right sense of a word in its sentence.

   </details>

2. <!-- card: id="423f97d9" --> What is the difference between homonymy and polysemy?

   <details><summary>Answer</summary>

   In homonymy the senses have nothing to do with each other. In polysemy they are related.

   </details>

3. <!-- card: id="07f51dcc" --> How does the Lesk algorithm choose a sense?

   <details><summary>Answer</summary>

   It takes the sense whose dictionary entry shares the most words with the context.

   </details>

4. <!-- card: id="3077b351" --> What is a synset?

   <details><summary>Answer</summary>

   A group of words that share one sense, such as *car* and *automobile*.

   </details>

5. <!-- card: id="ceab3b8c" --> What is a baseline?

   <details><summary>Answer</summary>

   A very easy method whose score a better method must beat.

   </details>

6. <!-- card: id="5429a78c" --> How does naive Bayes score a sense?

   <details><summary>Answer</summary>

   It multiplies the prior of the sense by the probability of each clue word, given that sense.

   </details>

## Before moving on
<!-- bite: b69a256d-fe56-4b43-b3bd-6ca17cdac2b1 -->

You are done when you can, with the lesson closed:

- [ ] Give one example of homonymy and one of polysemy.
- [ ] Choose a sense with the Lesk method.
- [ ] Choose a sense with naive Bayes, with smoothing.

We can now say that two *banks* are different. What about the other way round: two different words that mean nearly the same, such as *big* and *large*? How alike are they, in a number? **Next:** [[natural-language-processing/13-word-similarity|Word Similarity]].

## Related
<!-- bite: 1321cad5-5dfb-46cc-adca-b5112ae0311b -->

- [[machine-learning/06-classical-ml/18-naive-bayes-2|Naive Bayes 2]]: the same method on whole emails
- [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings|NLP and Embeddings]]: words as lists of numbers

## About this lesson
<!-- bite: 1140eb60-6f1d-4954-9774-bb8dd8c09edb -->

- **Not run yet:** `lesk.py` hasn't been run, so its output here is what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** Intermediate in natural language processing. **Covers:** word senses, homonymy and polysemy, WordNet and its relations, the most frequent sense baseline, the (simplified) Lesk algorithm, and naive Bayes with add-one smoothing. For "Semantics: word sense disambiguation and similarity" in LAG-SSG 563. The two dictionary entries and the crane counts are made up, so that they can be worked by hand. The scores of real programs and of people are rounded from published tests with WordNet senses. Every worked number is checked, and every picture drawn, by `scripts/diagrams/nlp_lessons.py`.
