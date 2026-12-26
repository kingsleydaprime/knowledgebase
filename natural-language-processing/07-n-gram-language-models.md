---
id: 59ab4682-5056-458c-8728-c94801813e8b
---

# N-gram Language Models

**You can guess the next word of a sentence quite well by counting which word usually comes after the last one.**

## Before you start
<!-- bite: daa5f547-bf80-4f6d-b75b-b439f8dce705 -->

- You can find a probability by counting pairs: [[natural-language-processing/05-part-of-speech-tagging-2|Part-of-Speech Tagging 2]].
- You know what a token and a vocabulary are: [[natural-language-processing/02-tokenisation|Tokenisation]].
- You can read a power such as $10^4$: [[mathematics/01-core/01-numbers/03-indices-and-logarithms/01-indices-and-logarithms|Indices and Logarithms]].

**After this lesson you will be able to:**

1. Cut a sentence into bigrams and trigrams.
2. Find next-word probabilities by counting in a corpus.
3. Score a whole sentence, and let the model write one.

## What a language model is
<!-- bite: df898a90-35ca-44b7-af47-5ed780cea2cc -->

Finish this sentence: *I want jollof …* You said *rice*, didn't you? Nobody told you. You have heard those words together so many times that the next one comes by itself.

A computer can do that too, and the thing inside it that does the guessing has a name:

> **A language model gives a probability to every word that could come next, and so to every whole sentence.**

It doesn't say "the next word is rice". It says "*rice* 0.7, *spaghetti* 0.1, …", one number for each word it knows, and they add up to 1.

The simplest kind is the **n-gram** model. It only counts.

![I want jollof, and then four possible next words with bars. Rice has the longest bar.](images/nlp-nextword.svg)

## Think of it like this
<!-- bite: c56abdaf-feae-4b16-979d-1430c5a1c97c -->

Look at the keyboard of your phone. You type *good*, and above the keys it offers *morning*, *night* and *luck*. It has seen what people type after *good*.

Now play the game that children play with it: keep pressing the word in the middle. You get a sentence that nobody wrote, and it nearly makes sense! That is a language model writing.

Where it stops matching: your own phone also learns from what you type. The models in this lesson learn once, from a fixed pile of text.

![A phone with the word good typed, and three suggestions above the keys: morning, night and luck.](images/nlp-phone.svg)

## Two jobs for a language model
<!-- bite: 965f1abc-b71e-4b12-922d-d33bdb71223e -->

**1. Choose the next word.** Phone keyboards do it, and so do chatbots.

**2. Say which of two sentences sounds more normal.** Imagine a phone that turns your voice into text. The sound fits both of these:

- *I want rice*
- *eye want rice*

They sound exactly alike! A language model gives the first one a far higher probability, so the phone writes that one. Spelling checkers and translators choose between sentences in the same way.

So we need two things: the probability of a next word, and the probability of a whole sentence. The second one is made out of the first.

![One sound wave leads to two sentences, and the language model puts a tick at I want rice.](images/nlp-eye.svg)

## A sentence is a chain of guesses
<!-- bite: 751c0afd-8825-4153-b6b6-76ebffab1eed -->

Read a sentence word by word, and at each word ask: "how likely is this one, after all the words so far?" Then multiply the answers. This is called the **chain rule**:

$$P(\text{i want rice}) = P(\text{i}) \times P(\text{want} \mid \text{i}) \times P(\text{rice} \mid \text{i want})$$

Read $P(\text{rice} \mid \text{i want})$ as "the probability of *rice*, given that *i want* came before it".

It is a true rule, but it doesn't help us yet. Think of the tenth word of a sentence. We must count how often the nine words before it came in just that order. Most long rows of words were never written by anybody before! There is nothing to count.

So we have to look at less.

![Three boxes in a chain, i, want and rice. Each one looks back at all the words before it.](images/nlp-chain.svg)

## N-grams
<!-- bite: b07a6bf9-32ab-476d-ab30-2f2b1f5a4482 -->

> **An n-gram is a row of n tokens that stand side by side in a text.**

The $n$ is just a number, and the small ones have names:

1. **Unigram**: This is one token on its own, such as *rice*.
2. **Bigram**: This is a row of two tokens, such as *jollof rice*.
3. **Trigram**: This is a row of three tokens, such as *want jollof rice*.

To cut a text into bigrams, put a window over the first two tokens. Write them down, move the window **one** token on, and do it again.

We also put a mark called **start** before every sentence and a mark called **end** after it. Then the model learns how sentences begin, and when to stop.

![A window over two tokens that slides one token at a time along start, i, want, jollof, rice, end.](images/nlp-ngrams.svg)

## Worked example 1: cut a sentence
<!-- bite: e4eb0288-aae8-49bf-891a-9dd99d9f93c5 -->

Cut *start i want jollof rice end* into bigrams, and then into trigrams.

**Bigrams:** start i · i want · want jollof · jollof rice · rice end. That makes 5.

**Trigrams:** start i want · i want jollof · want jollof rice · jollof rice end. That makes 4.

Is there a rule for how many? The window stands on the first token, then the second, and it must stop when its right edge reaches the end.

**What we know:** tokens $m = 6$, window $n = 3$. **What we want:** $\text{windows} = ?$

$$\begin{aligned}
\text{windows} &= m - n + 1 &&\text{put the values in} \\
\text{windows} &= 6 - 3 + 1 &&\text{subtract} \\
\text{windows} &= 3 + 1 &&\text{add} \\
\text{windows} &= \mathbf{4}
\end{aligned}$$

That agrees with the 4 trigrams on our list.

![The five bigrams and the four trigrams of the sentence as rows of blocks.](images/nlp-ex71.svg)

## Forget all but the last word
<!-- bite: 05cf44cf-e8e2-4a88-9325-af696b86a7c6 -->

Here is the trick. Instead of the whole beginning of the sentence, a **bigram model** looks back at only **one** word:

$$P(\text{rice} \mid \text{i want}) \approx P(\text{rice} \mid \text{want})$$

The sign $\approx$ means *is about the same as*. It is not quite true, but it is close enough to be useful. And two words side by side are easy to count.

This is the same promise that the hidden Markov model made about its tags: only the last step matters. It is called the **Markov assumption**. An **assumption** is something you take as true without checking it.

- A **unigram model** looks back at nothing.
- A **bigram model** looks back at one word.
- A **trigram model** looks back at two words.

![Four words before a gap. A bigram model sees only the last one, and the others are grey.](images/nlp-lookback.svg)

## The bigram probability
<!-- bite: aaa90cd9-e1fa-4e55-a4a2-064c4295683b -->

In words: look at every place where the old word stands. In what share of them does the new word come next?

> **The bigram probability of a word is the count of the old word followed by the new word, divided by the count of the old word.**

$$P(w_2 \mid w_1) = \dfrac{C(w_1, w_2)}{C(w_1)}$$

- $w_1$ is the old word, and $w_2$ is the new word.
- $C(w_1, w_2)$ counts the bigram, the two side by side.
- $C(w_1)$ counts the old word.

If you add up $P(w_2 \mid w_1)$ for every possible next word, you get 1. Something has to come next, even if it is only **end**.

![The word want with three arrows, to rice, jollof and beans, with their shares.](images/nlp-bigram.svg)

## Worked example 2: count the pairs
<!-- bite: 1aa65bf2-5244-4714-9a13-b2573342f069 -->

This is our whole corpus: five orders at a bukka.

| Order |
| :--- |
| start i want rice end |
| start i want jollof rice end |
| start i want beans end |
| start you want jollof rice end |
| start you eat rice end |

Find $P(\text{jollof} \mid \text{want})$ and $P(\text{i} \mid \text{start})$.

**What we know:** *want* comes 4 times, and *jollof* follows it 2 times. *Start* comes 5 times, and *i* follows it 3 times. **What we want:** $P(\text{jollof} \mid \text{want}) = ?$ and $P(\text{i} \mid \text{start}) = ?$

$$\begin{aligned}
P(\text{jollof} \mid \text{want}) &= \dfrac{C(\text{want}, \text{jollof})}{C(\text{want})} &&\text{put the values in} \\
P(\text{jollof} \mid \text{want}) &= \dfrac{2}{4} &&\text{divide} \\
P(\text{jollof} \mid \text{want}) &= \mathbf{0.5}
\end{aligned}$$

$$\begin{aligned}
P(\text{i} \mid \text{start}) &= \dfrac{C(\text{start}, \text{i})}{C(\text{start})} &&\text{put the values in} \\
P(\text{i} \mid \text{start}) &= \dfrac{3}{5} &&\text{divide} \\
P(\text{i} \mid \text{start}) &= \mathbf{0.6}
\end{aligned}$$

**Your turn.** Find $P(\text{rice} \mid \text{want})$.

<details><summary>Check</summary>

*Rice* comes right after *want* only once, in the first order. So $P(\text{rice} \mid \text{want}) = \dfrac{1}{4}$, which is 0.25.

</details>

![The five orders as rows of blocks. Want is marked in every row where it stands, and the two times jollof follows are orange.](images/nlp-ex72.svg)

## The whole model in one table
<!-- bite: 82ead825-b5df-497b-a6c8-7a9b935853ae -->

Do the same for every pair, and you have the finished model. An empty box means 0: that pair never came.

| Old ↓ new → | i | you | want | eat | jollof | rice | beans | end |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| start | 0.6 | 0.4 | | | | | | |
| i | | | 1 | | | | | |
| you | | | 0.5 | 0.5 | | | | |
| want | | | | | 0.5 | 0.25 | 0.25 | |
| eat | | | | | | 1 | | |
| jollof | | | | | | 1 | | |
| rice | | | | | | | | 1 |
| beans | | | | | | | | 1 |

Every row adds up to 1. And look how much it has learnt from five orders! *Jollof* is always followed by *rice*, and nobody starts with *beans*. No one wrote down a rule.

![The words as stops on a map, with an arrow for every pair that was seen.](images/nlp-wordmap.svg)

## Worked example 3: score two sentences
<!-- bite: 3c55b3eb-401b-49ff-8e7d-9d1b550b0dc5 -->

Score *i want rice* and *you want beans*. Multiply one probability for each step, from **start** to **end**.

**What we know:** the table of the model. **What we want:** $P_1 = ?$ for *i want rice*, and $P_2 = ?$ for *you want beans*.

$$\begin{aligned}
P_1 &= P(\text{i} \mid \text{start}) \times P(\text{want} \mid \text{i}) \times P(\text{rice} \mid \text{want}) \times P(\text{end} \mid \text{rice}) &&\text{put the values in} \\
P_1 &= 0.6 \times 1 \times 0.25 \times 1 &&\text{multiply the first two} \\
P_1 &= 0.6 \times 0.25 \times 1 &&\text{multiply the first two} \\
P_1 &= 0.15 \times 1 &&\text{multiply} \\
P_1 &= \mathbf{0.15}
\end{aligned}$$

$$\begin{aligned}
P_2 &= P(\text{you} \mid \text{start}) \times P(\text{want} \mid \text{you}) \times P(\text{beans} \mid \text{want}) \times P(\text{end} \mid \text{beans}) &&\text{put the values in} \\
P_2 &= 0.4 \times 0.5 \times 0.25 \times 1 &&\text{multiply the first two} \\
P_2 &= 0.2 \times 0.25 \times 1 &&\text{multiply the first two} \\
P_2 &= 0.05 \times 1 &&\text{multiply} \\
P_2 &= \mathbf{0.05}
\end{aligned}$$

*You want beans* isn't in the corpus at all! But its pieces are, so the model still gives it a chance. That is the strength of small pieces.

![Two paths from start to end with the probability on every arrow. They finish at 0.15 and 0.05.](images/nlp-ex73.svg)

## Worked example 4: look back two words
<!-- bite: f1d7483f-d1e9-468e-8585-4ec1bd13ffdf -->

A trigram model counts three words in a row:

$$P(w_3 \mid w_1, w_2) = \dfrac{C(w_1, w_2, w_3)}{C(w_1, w_2)}$$

In our five orders, how likely is *jollof* after *you want*, and after *i want*?

**What we know:** *you want* comes 1 time, and *jollof* follows it 1 time. *I want* comes 3 times, and *jollof* follows it 1 time. **What we want:** $P(\text{jollof} \mid \text{you want}) = ?$ and $P(\text{jollof} \mid \text{i want}) = ?$

$$\begin{aligned}
P(\text{jollof} \mid \text{you want}) &= \dfrac{C(\text{you want jollof})}{C(\text{you want})} &&\text{put the values in} \\
P(\text{jollof} \mid \text{you want}) &= \dfrac{1}{1} &&\text{divide} \\
P(\text{jollof} \mid \text{you want}) &= \mathbf{1}
\end{aligned}$$

$$\begin{aligned}
P(\text{jollof} \mid \text{i want}) &= \dfrac{C(\text{i want jollof})}{C(\text{i want})} &&\text{put the values in} \\
P(\text{jollof} \mid \text{i want}) &= \dfrac{1}{3} &&\text{divide} \\
P(\text{jollof} \mid \text{i want}) &= \mathbf{0.333}
\end{aligned}$$

The bigram model said 0.5 for both. The trigram model sees who is asking, so it can tell them apart.

But is *you want* really followed by *jollof* **every** time? We saw it only once! A longer look back has less to count.

![After you want there is one arrow, to jollof. After i want there are three arrows, to rice, jollof and beans.](images/nlp-ex74.svg)

## Worked example 5: how far back should we look?
<!-- bite: e9e9f4fc-1c49-4e8a-8718-cc063636af7b -->

Then why not look back five words? Let's count how many rows are possible. In a language with $V$ words, the first place can hold any of $V$ words, the second place again any of $V$, and so on. Take a small vocabulary of 10,000 words.

**What we know:** $V = 10^4$, and $n = 3$ for trigrams. **What we want:** $\text{rows} = ?$

$$\begin{aligned}
\text{rows} &= V^n &&\text{put the values in} \\
\text{rows} &= (10^4)^3 &&\text{multiply the powers} \\
\text{rows} &= \mathbf{10^{12}}
\end{aligned}$$

That is a million million trigrams. For bigrams it is $10^8$, a hundred million. No pile of text can show us all of them!

| | Short look back | Long look back |
| :--- | :--- | :--- |
| Good | many counts for every row | knows more about the sentence |
| Bad | forgets nearly everything | most rows were never seen |

In practice, people used $n = 3$ up to $n = 5$, with very big piles of text.

![Three bars for the number of possible rows: ten thousand, a hundred million and a million million.](images/nlp-ex75.svg)

## Let it write
<!-- bite: f2cfe544-7730-4247-a1a2-da56b6bdcafe -->

Now press the middle button of the phone! Begin at **start**, take the most probable next word, and go on until **end**:

1. After *start*: *i* has 0.6 and *you* has 0.4. Take **i**.
2. After *i*: **want**, with 1.
3. After *want*: *jollof* has 0.5, and the others have 0.25. Take **jollof**.
4. After *jollof*: **rice**. After *rice*: **end**.

It wrote *i want jollof rice*. This is called **greedy** writing, because it always grabs the biggest number. It also writes the same sentence every time.

To get something new, throw a die instead: *i* wins in 6 of 10 throws, and *you* in 4 of 10. This is called **sampling**. Then a sentence such as *you want beans* can come out as well.

![The path from start to i, want, jollof, rice and end, with the smaller choices in grey.](images/nlp-greedy.svg)

## A bigram model in code
<!-- bite: 47445f64-6fab-44d3-95c8-1672b23b8cb1 -->

Save this as `ngram.py`, and run it with `python3 ngram.py`:

```python
from collections import Counter, defaultdict

corpus = [
    "i want rice",
    "i want jollof rice",
    "i want beans",
    "you want jollof rice",
    "you eat rice",
]

after = defaultdict(Counter)            # after["want"]["jollof"] is 2
for line in corpus:
    words = ["start"] + line.split() + ["end"]
    for old, new in zip(words, words[1:]):
        after[old][new] += 1

def p(new, old):
    return after[old][new] / sum(after[old].values())

def score(line):
    words = ["start"] + line.split() + ["end"]
    total = 1
    for old, new in zip(words, words[1:]):
        total *= p(new, old)
    return total

def write():
    word, line = "start", []
    while True:
        word = after[word].most_common(1)[0][0]
        if word == "end":
            return " ".join(line)
        line.append(word)

print(f"{p('jollof', 'want'):.2f}")
for line in ("i want rice", "you want beans", "i eat rice"):
    print(f"{line}: {score(line):.3f}")
print(write())
```

It should print:

```text
0.50
i want rice: 0.150
you want beans: 0.050
i eat rice: 0.000
i want jollof rice
```

## What it can't do
<!-- bite: 5f4d99b9-cab0-4b60-8705-a13a9aecedf7 -->

- **It calls new pairs impossible.** *I eat rice* scored 0, only because nobody in our corpus said *i eat*. That is silly, and the cure comes in [[natural-language-processing/09-smoothing|Smoothing]].
- **It forgets.** In *the **keys** that my brother left on the table **are** mine*, the word *are* depends on *keys*, eight words back.
- **It doesn't know what words mean.** It can't guess that *yam* behaves like *beans*.

Today's large language models do the same job, a probability for each next word. But they use a neural network that looks back over thousands of words, and they learn that *yam* and *beans* are alike.

![Three cards: a pair it never saw, a word too far back, and two foods it can't compare.](images/nlp-nglimits.svg)

## Common pitfalls
<!-- bite: 88b758ea-efe9-463d-a4a0-fd4f2e6efeb1 -->

1. **Dividing by the wrong word.** Divide by the count of the **old** word, the one after the bar in $P(\text{new} \mid \text{old})$.
2. **Jumping the window two steps.** It moves one token at a time, so the bigrams overlap.
3. **Forgetting the end mark.** A sentence of 3 words has 4 steps, because **end** must be guessed too.
4. **Making bigrams across two sentences.** The last word of one order and the first of the next aren't a pair.
5. **Thinking that longer is always better.** A trigram that was seen once tells you very little.

## Practice — independent task
<!-- bite: ef654467-046d-4c75-b055-73135e4eef59 -->

1. Write six short messages that you send often. Put **start** and **end** around each.
2. Count all the bigrams on paper, and make the table of probabilities.
3. Score one new message that is made from old pieces. Then write one with the greedy method.
4. Put your messages into `ngram.py`, and compare.

**Done when:** each row of your table adds up to 1, and the program gives the same score as your paper.

## Check your understanding
<!-- bite: 1fb69e6e-870e-428a-9a68-8336b8bd899f -->

1. <!-- q: mcq id="6e4a81d1" -->
   What does a language model give you?

   - [x] A probability for every word that could come next
   - [ ] The meaning of every word
   - [ ] The part of speech of every word

   <details><summary>Answer</summary>

   It gives every possible next word a probability. With those you can also score a whole sentence.

   </details>

2. <!-- q: mcq id="739ba6bb" -->
   Which of these is a trigram from the sentence *Bola sold her old car*?

   - [ ] Bola sold car
   - [x] sold her old
   - [ ] old car

   <details><summary>Answer</summary>

   A trigram is three tokens side by side. *Bola sold car* leaves out words in between, and *old car* is a bigram.

   </details>

3. <!-- q: gap id="4c110138" answers="two|2;Markov" -->
   A trigram model looks back at ___ words. The promise that only the last few words matter is called the ___ assumption.

   <details><summary>Answer</summary>

   Two, Markov.

   </details>

4. <!-- q: open id="08f9d914" -->
   Why don't we simply use very long n-grams, such as rows of ten words?

   <details><summary>Answer</summary>

   There are far too many possible rows of ten words. Nearly all of them never come in any corpus, so there is nothing to count, and the model calls almost every new sentence impossible.

   </details>

## Check your understanding: worked problems
<!-- bite: a31f7827-1d84-48f8-8a93-799908d62499 -->

1. <!-- q: exact id="1bbd7cd1" answer="8" -->
   A sentence has 9 tokens, with the start and end marks counted in. How many bigrams does it have?

   <details><summary>Answer</summary>

   **What we know:** $m = 9$, $n = 2$. **What we want:** $\text{windows} = ?$

   $$\begin{aligned}
   \text{windows} &= m - n + 1 &&\text{put the values in} \\
   \text{windows} &= 9 - 2 + 1 &&\text{subtract} \\
   \text{windows} &= 7 + 1 &&\text{add} \\
   \text{windows} &= \mathbf{8}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="5e192262" answer="0.35" accept="35%|7/20" -->
   In a corpus, *good* comes 200 times, and *morning* comes right after it 70 times. What is $P(\text{morning} \mid \text{good})$?

   <details><summary>Answer</summary>

   **What we know:** $C(\text{good}, \text{morning}) = 70$, $C(\text{good}) = 200$. **What we want:** $P(\text{morning} \mid \text{good}) = ?$

   $$\begin{aligned}
   P(\text{morning} \mid \text{good}) &= \dfrac{C(\text{good}, \text{morning})}{C(\text{good})} &&\text{put the values in} \\
   P(\text{morning} \mid \text{good}) &= \dfrac{70}{200} &&\text{divide} \\
   P(\text{morning} \mid \text{good}) &= \mathbf{0.35}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="262646f2" answer="0.25" accept="1/4|25%" -->
   A corpus has four sentences: *the goat ran*, *the goat slept*, *the dog ran*, *the boy sang*. What is $P(\text{dog} \mid \text{the})$?

   <details><summary>Answer</summary>

   *The* comes 4 times, and *dog* follows it once.

   **What we know:** $C(\text{the}, \text{dog}) = 1$, $C(\text{the}) = 4$. **What we want:** $P(\text{dog} \mid \text{the}) = ?$

   $$\begin{aligned}
   P(\text{dog} \mid \text{the}) &= \dfrac{C(\text{the}, \text{dog})}{C(\text{the})} &&\text{put the values in} \\
   P(\text{dog} \mid \text{the}) &= \dfrac{1}{4} &&\text{divide} \\
   P(\text{dog} \mid \text{the}) &= \mathbf{0.25}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="3a044475" answer="0.06" -->
   Score *she sings* with a bigram model that says: $P(\text{she} \mid \text{start}) = 0.5$, $P(\text{sings} \mid \text{she}) = 0.2$, $P(\text{end} \mid \text{sings}) = 0.6$.

   <details><summary>Answer</summary>

   **What we know:** the three probabilities. **What we want:** $P = ?$

   $$\begin{aligned}
   P &= P(\text{she} \mid \text{start}) \times P(\text{sings} \mid \text{she}) \times P(\text{end} \mid \text{sings}) &&\text{put the values in} \\
   P &= 0.5 \times 0.2 \times 0.6 &&\text{multiply the first two} \\
   P &= 0.1 \times 0.6 &&\text{multiply} \\
   P &= \mathbf{0.06}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="c245c21d" answer="250000" accept="250,000" -->
   A small language has 500 words. How many different bigrams are possible?

   <details><summary>Answer</summary>

   **What we know:** $V = 500$, $n = 2$. **What we want:** $\text{rows} = ?$

   $$\begin{aligned}
   \text{rows} &= V^n &&\text{put the values in} \\
   \text{rows} &= 500^2 &&\text{square the 500} \\
   \text{rows} &= \mathbf{250000}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 1b5df33c-1840-4c95-b789-d4c0701f8880 -->

1. <!-- card: id="33543ae2" --> What is a language model?

   <details><summary>Answer</summary>

   A model that gives a probability to every word that could come next, and so to every whole sentence.

   </details>

2. <!-- card: id="277f9123" --> What is an n-gram?

   <details><summary>Answer</summary>

   A row of n tokens that stand side by side in a text.

   </details>

3. <!-- card: id="8b5df3b6" --> State the formula for a bigram probability.

   <details><summary>Answer</summary>

   $P(w_2 \mid w_1) = \dfrac{C(w_1, w_2)}{C(w_1)}$: how often the new word follows the old one, divided by how often the old one comes.

   </details>

4. <!-- card: id="04bb0eb4" --> Why do we add start and end marks to a sentence?

   <details><summary>Answer</summary>

   So that the model learns how sentences begin, and when to stop.

   </details>

5. <!-- card: id="9d73488d" --> What is the difference between greedy writing and sampling?

   <details><summary>Answer</summary>

   Greedy writing always takes the most probable next word. Sampling draws the next word by chance, so likely words come more often.

   </details>

## Before moving on
<!-- bite: 4d97d912-3c9b-4afe-b588-9f33847a06a9 -->

You are done when you can, with the lesson closed:

- [ ] Cut a sentence into bigrams and trigrams.
- [ ] Build the table of a bigram model from a few sentences.
- [ ] Score a sentence from start to end.

So a bigram model and a trigram model give different numbers for the same sentence. Which one is better? We need a fair test. **Next:** [[natural-language-processing/08-evaluating-language-models|Evaluating Language Models]].

## Related
<!-- bite: 75a84fa4-19b4-4b33-9c43-dcce919d5b8b -->

- [[mathematics/05-probability-statistics/06-stochastic-processes/01-markov-chains|Markov Chains]]: a bigram model is a Markov chain of words
- [[machine-learning/10-sequence-models-and-nlp/02-rnns-lstms-grus|RNNs, LSTMs and GRUs]]: language models with a longer memory

## About this lesson
<!-- bite: fd1e59f5-c899-41de-911a-a00b766f6676 -->

- **Not run yet:** `ngram.py` hasn't been run, so its output here is what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** Beginner in natural language processing. **Covers:** what a language model is, the chain rule, n-grams, the Markov assumption, bigram and trigram probabilities from counts, scoring a sentence, and writing by the greedy method and by sampling. For "Language models: n-grams, evaluation and smoothing" in LAG-SSG 563. The five orders are made up, so that they can be counted by hand. Every worked number is checked, and every picture drawn, by `scripts/diagrams/nlp_lessons.py`.
