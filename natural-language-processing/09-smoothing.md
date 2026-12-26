---
id: ae6301b6-77aa-4a16-846e-86b4a19138c1
---

# Smoothing

**A good language model never says "impossible" about a pair of words, only "I haven't seen it yet".**

## Before you start
<!-- bite: d243b521-7372-4488-b86c-c33a876df542 -->

- You can find a bigram probability by counting: [[natural-language-processing/07-n-gram-language-models|N-gram Language Models]].
- You can work out a perplexity, and you know that one zero makes it infinite: [[natural-language-processing/08-evaluating-language-models|Evaluating Language Models]].

**After this lesson you will be able to:**

1. Give unseen pairs a small probability with add-one and add-k smoothing.
2. Mix a bigram model with a unigram model.
3. Handle a word that the model has never met.

## What smoothing is
<!-- bite: f7ff78d4-d383-4a63-bf08-9eec0c1782fd -->

Our bukka model gives *i eat rice* the probability 0, only because none of our five customers said *i eat*. But the next customer may well say it!

A pair that never came in the training text is called an **unseen** pair. We want to give every unseen pair a small chance. But all the chances after one word must still add up to 1. So the new share has to come from somewhere: we take a little from the pairs that we have seen.

> **Smoothing is taking a little probability away from the word sequences that were seen, and giving it to those that were not.**

Why such a name? Draw the probabilities as bars. Before, you have a few high towers with holes between them. After, the towers are a bit lower and the holes are filled. The picture is *smoother*.

![Bars after the word i. Before smoothing there is one tower and seven holes. After it, the tower is lower and every hole has a small bar.](images/nlp-smooth.svg)

## Think of it like this
<!-- bite: fd132884-648d-4e2f-8186-b64236d422e4 -->

Mama has shared the soup, and the pot is empty. Then there is a knock on the door. A visitor!

No Nigerian mother says "sorry, there is no food". She takes one spoon from each plate, and suddenly there is a plate for the visitor too. Everyone at the table has a little less. Nobody goes hungry.

The soup is the probability, and there is only one pot of it. The people at the table are the pairs that we have seen. The visitor is the new pair.

Where it stops matching: Mama takes only when the visitor comes. Smoothing takes the spoons **before** anybody knocks, for every visitor who could ever come.

![Three full plates, a spoon taken from each, and a fourth plate for a visitor at the door.](images/nlp-soup.svg)

## Where the zeros come from
<!-- bite: b7bdcb65-93e1-46c5-9e97-3a72f1c479d9 -->

Is our corpus just too small? Five orders are very few, yes. But a bigger pile of text doesn't end the problem.

Think of a language with 10,000 words. A hundred million pairs are possible. Even in a million sentences, most of those pairs never come. Some of them are nonsense, such as *the of*. But many are perfectly good, such as *purple goat*. Nobody happened to write it.

This is called **data sparsity**. *Sparse* means *thinly spread*, like grass in the dry season.

So a count of 0 can mean two things: "this can't happen" or "this hasn't happened yet". The counts alone don't tell us which. The safe answer is to treat every zero as "not yet".

![A big grid of word pairs. Only a few cells are filled, and all the others are empty.](images/nlp-sparse.svg)

## Add one to every count
<!-- bite: 9a1530ed-29f9-4eaa-bff7-3262fb556edd -->

The simplest cure: pretend that you have seen every pair **once more** than you really have. A pair seen 3 times gets 4. A pair seen 0 times gets 1.

> **Add-one smoothing, also known as Laplace smoothing, adds 1 to every count before the probabilities are worked out.**

$$P(w_2 \mid w_1) = \dfrac{C(w_1, w_2) + 1}{C(w_1) + V}$$

Laplace was a French mathematician.

Why $V$ at the bottom? $V$ is the number of different words that could come next. Each of them got one extra count, so after the old word there are now $V$ extra pairs in all. If you forget them, the probabilities add up to more than 1.

In our bukka model, 8 things can come next: *i*, *you*, *want*, *eat*, *jollof*, *rice*, *beans* and **end**. So $V = 8$. **Start** isn't one of them, because nothing ever comes before it.

![Eight boxes for the next words after i, and each gets one extra count.](images/nlp-addone.svg)

## Worked example 1: a pair nobody has said
<!-- bite: 46157139-f21a-4320-800e-1d1411e3e31f -->

*I* comes 3 times in our orders, and *eat* never follows it. What is $P(\text{eat} \mid \text{i})$ with add-one smoothing?

**What we know:** $C(\text{i}, \text{eat}) = 0$, $C(\text{i}) = 3$, $V = 8$. **What we want:** $P(\text{eat} \mid \text{i}) = ?$

$$\begin{aligned}
P(\text{eat} \mid \text{i}) &= \dfrac{C(\text{i}, \text{eat}) + 1}{C(\text{i}) + V} &&\text{put the values in} \\
P(\text{eat} \mid \text{i}) &= \dfrac{0 + 1}{3 + 8} &&\text{add the top} \\
P(\text{eat} \mid \text{i}) &= \dfrac{1}{3 + 8} &&\text{add the bottom} \\
P(\text{eat} \mid \text{i}) &= \dfrac{1}{11} &&\text{divide} \\
P(\text{eat} \mid \text{i}) &= \mathbf{0.091}
\end{aligned}$$

About 9%. It isn't zero any more, and that's all we wanted.

**Your turn.** What is $P(\text{beans} \mid \text{i})$?

<details><summary>Check</summary>

*Beans* never follows *i* either. So it gets the same $\dfrac{1}{11}$, which is 0.091. Add-one treats all unseen pairs alike.

</details>

![The word i with an arrow to eat. The arrow was missing before, and now it carries 1 of 11.](images/nlp-ex91.svg)

## Worked example 2: who paid for it?
<!-- bite: ad1e61e2-f6e9-4634-96f9-61b60e3776b0 -->

*Want* followed *i* all 3 times, so it had the probability 1. What is it after smoothing?

**What we know:** $C(\text{i}, \text{want}) = 3$, $C(\text{i}) = 3$, $V = 8$. **What we want:** $P(\text{want} \mid \text{i}) = ?$

$$\begin{aligned}
P(\text{want} \mid \text{i}) &= \dfrac{C(\text{i}, \text{want}) + 1}{C(\text{i}) + V} &&\text{put the values in} \\
P(\text{want} \mid \text{i}) &= \dfrac{3 + 1}{3 + 8} &&\text{add the top} \\
P(\text{want} \mid \text{i}) &= \dfrac{4}{3 + 8} &&\text{add the bottom} \\
P(\text{want} \mid \text{i}) &= \dfrac{4}{11} &&\text{divide} \\
P(\text{want} \mid \text{i}) &= \mathbf{0.364}
\end{aligned}$$

Now check the whole row after *i*: *want* has $\frac{4}{11}$, and the other seven words have $\frac{1}{11}$ each.

$$\begin{aligned}
\text{sum} &= \text{want} + 7 \times \text{each other} &&\text{put the values in} \\
\text{sum} &= \dfrac{4}{11} + 7 \times \dfrac{1}{11} &&\text{multiply} \\
\text{sum} &= \dfrac{4}{11} + \dfrac{7}{11} &&\text{add} \\
\text{sum} &= \dfrac{11}{11} &&\text{divide} \\
\text{sum} &= \mathbf{1}
\end{aligned}$$

Good, no soup was lost. But look at *want*: it fell from 1 to 0.364! That is more than a spoon. We will come back to that.

![One pot cut into 11 equal slices. Want has four of them, and each other word has one.](images/nlp-ex92.svg)

## Worked example 3: save the sentence
<!-- bite: 5fd1a476-076d-4f18-a8a4-b31d3637fe64 -->

Score *i eat rice* with the smoothed model, and find its perplexity.

First the four steps, each with $C + 1$ on top and $C(\text{old}) + 8$ below:

| Step | Pair seen | Old word seen | Smoothed |
| :--- | :-: | :-: | :-: |
| start → i | 3 | 5 | $\frac{4}{13}$ |
| i → eat | 0 | 3 | $\frac{1}{11}$ |
| eat → rice | 1 | 1 | $\frac{2}{9}$ |
| rice → end | 4 | 4 | $\frac{5}{12}$ |

**What we know:** the four smoothed steps, $N = 4$. **What we want:** $P = ?$, and then $PP = ?$

$$\begin{aligned}
P &= p_1 \times p_2 \times p_3 \times p_4 &&\text{put the values in} \\
P &= \dfrac{4}{13} \times \dfrac{1}{11} \times \dfrac{2}{9} \times \dfrac{5}{12} &&\text{multiply the first two} \\
P &= \dfrac{4}{143} \times \dfrac{2}{9} \times \dfrac{5}{12} &&\text{multiply the first two} \\
P &= \dfrac{8}{1287} \times \dfrac{5}{12} &&\text{multiply} \\
P &= \dfrac{40}{15444} &&\text{divide} \\
P &= \mathbf{0.00259}
\end{aligned}$$

$$\begin{aligned}
PP &= \left(\dfrac{1}{P}\right)^{\frac{1}{N}} &&\text{put the values in} \\
PP &= \left(\dfrac{1}{0.00259}\right)^{\frac{1}{4}} &&\text{divide} \\
PP &= 386.1^{\frac{1}{4}} &&\text{take the fourth root} \\
PP &= \mathbf{4.43}
\end{aligned}$$

From infinite down to 4.43. The model has survived a sentence that it never saw!

![The path start, i, eat, rice, end, with a smoothed probability on every step. The step from i to eat was a broken bridge before.](images/nlp-ex93.svg)

## Add-one takes too much
<!-- bite: 81deb008-ab14-442e-b942-6529d8055ee5 -->

With 8 words, add-one is rough but it works. With a real vocabulary, it goes wrong badly.

Say *good* comes 100 times, and *morning* follows it 50 times. The honest probability is 0.5. Now smooth it with a vocabulary of 10,000 words.

**What we know:** $C(\text{good}, \text{morning}) = 50$, $C(\text{good}) = 100$, $V = 10000$. **What we want:** $P(\text{morning} \mid \text{good}) = ?$

$$\begin{aligned}
P(\text{morning} \mid \text{good}) &= \dfrac{C(\text{good}, \text{morning}) + 1}{C(\text{good}) + V} &&\text{put the values in} \\
P(\text{morning} \mid \text{good}) &= \dfrac{50 + 1}{100 + 10000} &&\text{add the top} \\
P(\text{morning} \mid \text{good}) &= \dfrac{51}{100 + 10000} &&\text{add the bottom} \\
P(\text{morning} \mid \text{good}) &= \dfrac{51}{10100} &&\text{divide} \\
P(\text{morning} \mid \text{good}) &= \mathbf{0.00505}
\end{aligned}$$

From a half down to half of a hundredth! Ten thousand visitors came to eat, and the family got nothing.

The cure is easy: use a smaller spoon.

![A tall bar of 0.5 before smoothing, and next to it a bar so low that you can hardly see it.](images/nlp-toomuch.svg)

## Worked example 4: a smaller spoon
<!-- bite: acf98146-8773-4bbe-bbcb-7b7870ba8e18 -->

> **Add-k smoothing adds a small number k, such as 0.1, to every count instead of 1.**

$$P(w_2 \mid w_1) = \dfrac{C(w_1, w_2) + k}{C(w_1) + k \times V}$$

Each of the $V$ words gets $k$, so the bottom grows by $k \times V$. Find $P(\text{want} \mid \text{i})$ and $P(\text{eat} \mid \text{i})$ with $k = 0.1$.

**What we know:** $C(\text{i}, \text{want}) = 3$, $C(\text{i}, \text{eat}) = 0$, $C(\text{i}) = 3$, $V = 8$, $k = 0.1$. **What we want:** $P(\text{want} \mid \text{i}) = ?$ and $P(\text{eat} \mid \text{i}) = ?$

$$\begin{aligned}
P(\text{want} \mid \text{i}) &= \dfrac{C(\text{i}, \text{want}) + k}{C(\text{i}) + k \times V} &&\text{put the values in} \\
P(\text{want} \mid \text{i}) &= \dfrac{3 + 0.1}{3 + 0.1 \times 8} &&\text{add the top} \\
P(\text{want} \mid \text{i}) &= \dfrac{3.1}{3 + 0.1 \times 8} &&\text{multiply} \\
P(\text{want} \mid \text{i}) &= \dfrac{3.1}{3 + 0.8} &&\text{add the bottom} \\
P(\text{want} \mid \text{i}) &= \dfrac{3.1}{3.8} &&\text{divide} \\
P(\text{want} \mid \text{i}) &= \mathbf{0.816}
\end{aligned}$$

$$\begin{aligned}
P(\text{eat} \mid \text{i}) &= \dfrac{C(\text{i}, \text{eat}) + k}{C(\text{i}) + k \times V} &&\text{put the values in} \\
P(\text{eat} \mid \text{i}) &= \dfrac{0 + 0.1}{3 + 0.1 \times 8} &&\text{add the top} \\
P(\text{eat} \mid \text{i}) &= \dfrac{0.1}{3 + 0.1 \times 8} &&\text{multiply} \\
P(\text{eat} \mid \text{i}) &= \dfrac{0.1}{3 + 0.8} &&\text{add the bottom} \\
P(\text{eat} \mid \text{i}) &= \dfrac{0.1}{3.8} &&\text{divide} \\
P(\text{eat} \mid \text{i}) &= \mathbf{0.0263}
\end{aligned}$$

Now *want* keeps most of its soup, and *eat* still gets a taste. How do you choose $k$? Try a few values on the development set, and keep the one with the lowest perplexity.

![Want and eat with no smoothing, with k = 0.1 and with k = 1.](images/nlp-ex94.svg)

## Ask a shorter memory
<!-- bite: da534e86-9808-427d-8c88-b9a9d9cd3d44 -->

Add-k has one more weakness: it treats all unseen pairs alike. After *i*, it gives *eat* and *beans* the same chance. But some words are common everywhere, and others are rare. Shouldn't that count?

So when the bigram has nothing to say, ask the **unigram**: how common is the new word on its own?

$$P(w) = \dfrac{C(w)}{\text{all tokens}}$$

There are two ways to use it:

1. **Backoff**: Use the bigram if you have seen it. If not, *back off*, which means step back, to the unigram, and make it a bit smaller.
2. **Interpolation**: Always use both, and mix them.

It's like asking for the price of a bus to Owerri. If your friend went last week, use what they say. If nobody you know went, ask what buses usually cost.

![On the left, a road that turns off to the unigram when the bigram is missing. On the right, both are poured into one cup.](images/nlp-backoff.svg)

## Interpolation: mix the two
<!-- bite: 8781f7fa-3545-4ba0-a657-96bc8c136f31 -->

> **Interpolation is adding up the probabilities of a long and a short n-gram model, each multiplied by a weight, where the weights add up to 1.**

$$P(w_2 \mid w_1) = \lambda \times P_{\text{bigram}}(w_2 \mid w_1) + (1 - \lambda) \times P_{\text{unigram}}(w_2)$$

The sign $\lambda$ is the Greek letter *lambda*, and here it is just a number between 0 and 1. It says how much you trust the bigram. With $\lambda = 0.7$, the mix is 70% bigram and 30% unigram, like a drink with 7 cups of juice and 3 cups of water.

Why must the weights add up to 1? Each model alone adds up to 1. So 70% of one pot and 30% of the other make exactly one full pot again.

Once more, the development set chooses the best $\lambda$. With three models (trigram, bigram, unigram) you need three weights, and it works the same way.

![Seven cups of bigram and three cups of unigram are poured into one jug.](images/nlp-interp.svg)

## Worked example 5: mix them
<!-- bite: 2d9a3911-982c-4f07-8fcf-6a0698350390 -->

Our orders hold 22 tokens, with the **end** marks counted in. *Eat* comes once and *want* comes 4 times. Take $\lambda = 0.7$, and find $P(\text{eat} \mid \text{i})$ and $P(\text{want} \mid \text{i})$.

**What we know:** the bigrams $P(\text{eat} \mid \text{i}) = 0$ and $P(\text{want} \mid \text{i}) = 1$, the unigrams $P(\text{eat}) = \frac{1}{22}$ and $P(\text{want}) = \frac{4}{22}$, $\lambda = 0.7$, so $1 - \lambda = 0.3$. **What we want:** $P_{\text{eat}} = ?$ and $P_{\text{want}} = ?$

$$\begin{aligned}
P_{\text{eat}} &= \lambda \times P(\text{eat} \mid \text{i}) + (1 - \lambda) \times P(\text{eat}) &&\text{put the values in} \\
P_{\text{eat}} &= 0.7 \times 0 + 0.3 \times \dfrac{1}{22} &&\text{multiply the first two} \\
P_{\text{eat}} &= 0 + 0.3 \times \dfrac{1}{22} &&\text{multiply} \\
P_{\text{eat}} &= 0 + \dfrac{0.3}{22} &&\text{divide} \\
P_{\text{eat}} &= 0 + 0.0136 &&\text{add} \\
P_{\text{eat}} &= \mathbf{0.0136}
\end{aligned}$$

$$\begin{aligned}
P_{\text{want}} &= \lambda \times P(\text{want} \mid \text{i}) + (1 - \lambda) \times P(\text{want}) &&\text{put the values in} \\
P_{\text{want}} &= 0.7 \times 1 + 0.3 \times \dfrac{4}{22} &&\text{multiply the first two} \\
P_{\text{want}} &= 0.7 + 0.3 \times \dfrac{4}{22} &&\text{multiply} \\
P_{\text{want}} &= 0.7 + \dfrac{1.2}{22} &&\text{divide} \\
P_{\text{want}} &= 0.7 + 0.0545 &&\text{add} \\
P_{\text{want}} &= \mathbf{0.7545}
\end{aligned}$$

And now unseen pairs are no longer all alike. After *i*, the common word *rice* gets four times as much as the rare word *beans*, because it comes 4 times and *beans* comes once.

![Two bars built from a bigram part and a unigram part. Want is 0.7 plus 0.0545, and eat is only the small unigram part.](images/nlp-ex95.svg)

## Count the friends, not the visits
<!-- bite: aa2f0e03-26ff-4a42-b3e9-4cefe452a591 -->

A common word isn't always a good guess. Take a newspaper from Rivers State. The word *Harcourt* comes hundreds of times. So the unigram says "very common, use it anywhere!" But *Harcourt* comes only after *Port*. After any other word it would be silly.

So don't ask "how often did this word come?" Ask: **"after how many different words did it come?"**

- *Harcourt* comes 300 times, but after only 1 word.
- *Rice* comes 100 times, after 40 different words: *want*, *eat*, *jollof*, *cook* …

After a new word, *rice* is the better guess. It makes friends with everybody.

This idea is the heart of **Kneser-Ney smoothing**, named after two researchers. It also takes the same small amount away from every count, instead of adding to it. For n-gram models it is about the best that we have.

![Harcourt with one thick arrow, from Port. Rice with many arrows from many words.](images/nlp-friends.svg)

## A word nobody has met
<!-- bite: 7669e69a-e7ed-4efa-9cca-26b27689a949 -->

Smoothing helps with new **pairs** of known words. But what if a customer says *i want amala*, and *amala* isn't in the vocabulary at all?

Then we need a seat for strangers. It is a make-believe word called **UNK**, short for *unknown*:

1. Before you count, choose the words that come only once in the training text. Write UNK in their place.
2. Count as usual. UNK now has its own counts, like any other word.
3. When a new word comes in the test, treat it as UNK.

So *i want amala* is scored as *i want UNK*, and the model has a number for that.

Models that cut words into subwords don't need this trick. They can spell any new word from small pieces, as you saw in [[natural-language-processing/02-tokenisation|Tokenisation]].

![The word amala arrives, finds no seat with its name, and sits on the seat marked UNK.](images/nlp-unk.svg)

## Which one should you use?
<!-- bite: d4b14114-a138-4781-91ef-e38761c408d6 -->

| Method | Good | Bad |
| :--- | :--- | :--- |
| Add-one | very easy | takes far too much with a big vocabulary |
| Add-k | easy, with a spoon you can choose | all unseen pairs are alike |
| Backoff | fast, asks the shorter model only when needed | needs care so that all adds up to 1 |
| Interpolation | uses all it knows, every time | the weights must be tuned |
| Kneser-Ney | the best for n-grams | more work to write |

Add-one isn't useless. In a classifier with a few features it works well, and you will meet it again when we choose between the meanings of a word.

And the neural models of today? They never give an exact zero, so they don't need these recipes.

![A row of five steps that go up from add-one to Kneser-Ney.](images/nlp-ladder.svg)

## Smoothing in code
<!-- bite: 8d2c55dc-3567-4333-8782-b44d07332e8b -->

Save this as `smooth.py`, and run it with `python3 smooth.py`:

```python
from collections import Counter, defaultdict

corpus = ["i want rice", "i want jollof rice", "i want beans",
          "you want jollof rice", "you eat rice"]

after, single = defaultdict(Counter), Counter()
for line in corpus:
    words = ["start"] + line.split() + ["end"]
    single.update(words[1:])            # start is never guessed
    for old, new in zip(words, words[1:]):
        after[old][new] += 1
V = len(single)

def add_k(new, old, k):
    return (after[old][new] + k) / (sum(after[old].values()) + k * V)

def mix(new, old, lam):
    return lam * add_k(new, old, 0) + (1 - lam) * single[new] / sum(single.values())

def perplexity(line, k):
    words, p = ["start"] + line.split() + ["end"], 1
    for old, new in zip(words, words[1:]):
        p *= add_k(new, old, k)
    return (1 / p) ** (1 / (len(words) - 1))

print("V =", V)
for new in ("want", "eat"):
    row = [add_k(new, "i", k) for k in (0, 0.1, 1)] + [mix(new, "i", 0.7)]
    print(new, " ".join(f"{p:.3f}" for p in row))
print(f"i eat rice: {perplexity('i eat rice', 1):.2f}")
```

It should print:

```text
V = 8
want 1.000 0.816 0.364 0.755
eat 0.000 0.026 0.091 0.014
i eat rice: 4.43
```

The four numbers in a row are: no smoothing, $k = 0.1$, $k = 1$, and the mix.

## Common pitfalls
<!-- bite: f8220cec-4f4e-445d-8ce5-8475dec984e7 -->

1. **Adding only at the top.** The bottom must grow by $V$ (or by $k \times V$), or the row adds up to more than 1.
2. **Smoothing only the zeros.** Every count gets the extra, the seen ones too.
3. **Using the wrong $V$.** It is the number of **different** words that can come next, not the number of tokens. Count **end**, and leave out **start**.
4. **Choosing $k$ or $\lambda$ on the test set.** That is peeping. Use the development set.
5. **Weights that don't add up to 1.**

## Practice — independent task
<!-- bite: 817a80cd-4e50-4cea-8984-67beae88c46b -->

1. Take the bigram table from your own messages. Write a new message that has an unseen pair, and check that its probability is 0.
2. Smooth it by hand with add-one, and work out the new score.
3. Put your messages into `smooth.py`. Try $k = 0.01$, $0.1$ and $1$ on two new messages.

**Done when:** you can say which $k$ gives the lowest perplexity on your new messages, and your score by hand agrees with the program.

## Check your understanding
<!-- bite: 20c36830-5c6a-4f26-a4c9-7954964ef15b -->

1. <!-- q: mcq id="3a12447b" -->
   Where does the probability for unseen pairs come from?

   - [ ] From nowhere: the row now adds up to more than 1
   - [x] From the pairs that were seen
   - [ ] From the start mark

   <details><summary>Answer</summary>

   The row must still add up to 1. So the seen pairs give up a little.

   </details>

2. <!-- q: mcq id="4e2fe472" -->
   Why is add-one smoothing bad when the vocabulary is very big?

   - [ ] It leaves some zeros
   - [ ] It can't be calculated
   - [x] It gives nearly all the probability to unseen pairs

   <details><summary>Answer</summary>

   Each word of the vocabulary gets one extra count. With thousands of words, the extra counts are far more than the real ones.

   </details>

3. <!-- q: gap id="228c41e7" answers="backoff|back-off;interpolation" -->
   Using the unigram only when the bigram was never seen is called ___. Always mixing the two with weights is called ___.

   <details><summary>Answer</summary>

   Backoff, interpolation.

   </details>

4. <!-- q: open id="632b8210" -->
   A bigram has a count of 0 in the training text. Why shouldn't its probability be 0?

   <details><summary>Answer</summary>

   Most possible pairs never come in any corpus, even many good ones. So 0 often means "not seen yet" and not "impossible". And a single zero makes the probability of the whole sentence 0.

   </details>

## Check your understanding: worked problems
<!-- bite: 6c62368b-d698-4a3e-9bcf-cd5d320836d8 -->

1. <!-- q: exact id="fec1383b" answer="0.02" accept="1/50|2%" -->
   *Hot* comes 30 times in a corpus, and *pepper* never follows it. The vocabulary has 20 words. What is $P(\text{pepper} \mid \text{hot})$ with add-one smoothing?

   <details><summary>Answer</summary>

   **What we know:** $C(\text{hot}, \text{pepper}) = 0$, $C(\text{hot}) = 30$, $V = 20$. **What we want:** $P(\text{pepper} \mid \text{hot}) = ?$

   $$\begin{aligned}
   P(\text{pepper} \mid \text{hot}) &= \dfrac{C(\text{hot}, \text{pepper}) + 1}{C(\text{hot}) + V} &&\text{put the values in} \\
   P(\text{pepper} \mid \text{hot}) &= \dfrac{0 + 1}{30 + 20} &&\text{add the top} \\
   P(\text{pepper} \mid \text{hot}) &= \dfrac{1}{30 + 20} &&\text{add the bottom} \\
   P(\text{pepper} \mid \text{hot}) &= \dfrac{1}{50} &&\text{divide} \\
   P(\text{pepper} \mid \text{hot}) &= \mathbf{0.02}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="5dc19845" answer="0.2" accept="1/5|20%" -->
   *Hot* comes 30 times in a corpus, and *tea* follows it 9 times. The vocabulary has 20 words. What is $P(\text{tea} \mid \text{hot})$ with add-one smoothing?

   <details><summary>Answer</summary>

   **What we know:** $C(\text{hot}, \text{tea}) = 9$, $C(\text{hot}) = 30$, $V = 20$. **What we want:** $P(\text{tea} \mid \text{hot}) = ?$

   $$\begin{aligned}
   P(\text{tea} \mid \text{hot}) &= \dfrac{C(\text{hot}, \text{tea}) + 1}{C(\text{hot}) + V} &&\text{put the values in} \\
   P(\text{tea} \mid \text{hot}) &= \dfrac{9 + 1}{30 + 20} &&\text{add the top} \\
   P(\text{tea} \mid \text{hot}) &= \dfrac{10}{30 + 20} &&\text{add the bottom} \\
   P(\text{tea} \mid \text{hot}) &= \dfrac{10}{50} &&\text{divide} \\
   P(\text{tea} \mid \text{hot}) &= \mathbf{0.2}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="a9e5b788" answer="0.05" accept="1/20|5%" -->
   *Old* comes 5 times, and *bicycle* never follows it. The vocabulary has 10 words. What is $P(\text{bicycle} \mid \text{old})$ with add-k smoothing and $k = 0.5$?

   <details><summary>Answer</summary>

   **What we know:** $C(\text{old}, \text{bicycle}) = 0$, $C(\text{old}) = 5$, $V = 10$, $k = 0.5$. **What we want:** $P(\text{bicycle} \mid \text{old}) = ?$

   $$\begin{aligned}
   P(\text{bicycle} \mid \text{old}) &= \dfrac{C(\text{old}, \text{bicycle}) + k}{C(\text{old}) + k \times V} &&\text{put the values in} \\
   P(\text{bicycle} \mid \text{old}) &= \dfrac{0 + 0.5}{5 + 0.5 \times 10} &&\text{add the top} \\
   P(\text{bicycle} \mid \text{old}) &= \dfrac{0.5}{5 + 0.5 \times 10} &&\text{multiply} \\
   P(\text{bicycle} \mid \text{old}) &= \dfrac{0.5}{5 + 5} &&\text{add the bottom} \\
   P(\text{bicycle} \mid \text{old}) &= \dfrac{0.5}{10} &&\text{divide} \\
   P(\text{bicycle} \mid \text{old}) &= \mathbf{0.05}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="4f6f91d7" answer="0.34" accept="34%" -->
   A bigram model says 0.4 for the next word, and a unigram model says 0.1. Mix them with $\lambda = 0.8$ for the bigram. What do you get?

   <details><summary>Answer</summary>

   **What we know:** bigram 0.4, unigram 0.1, $\lambda = 0.8$, so $1 - \lambda = 0.2$. **What we want:** $P = ?$

   $$\begin{aligned}
   P &= \lambda \times P_{\text{bigram}} + (1 - \lambda) \times P_{\text{unigram}} &&\text{put the values in} \\
   P &= 0.8 \times 0.4 + 0.2 \times 0.1 &&\text{multiply the first two} \\
   P &= 0.32 + 0.2 \times 0.1 &&\text{multiply} \\
   P &= 0.32 + 0.02 &&\text{add} \\
   P &= \mathbf{0.34}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: f182f9d8-195b-431a-87e7-783fff75c278 -->

1. <!-- card: id="868c0c3b" --> What is smoothing?

   <details><summary>Answer</summary>

   Taking a little probability away from the word sequences that were seen, and giving it to those that were not.

   </details>

2. <!-- card: id="0e7249b2" --> State the formula for add-one smoothing of a bigram.

   <details><summary>Answer</summary>

   $P(w_2 \mid w_1) = \dfrac{C(w_1, w_2) + 1}{C(w_1) + V}$, where $V$ is the number of different words that can come next.

   </details>

3. <!-- card: id="7842ff1d" --> What is the difference between backoff and interpolation?

   <details><summary>Answer</summary>

   Backoff goes to the shorter n-gram only when the longer one is missing. Interpolation always mixes both with weights.

   </details>

4. <!-- card: id="0f1c3418" --> What does Kneser-Ney smoothing ask about a word, instead of how often it comes?

   <details><summary>Answer</summary>

   After how many different words it comes.

   </details>

5. <!-- card: id="8795f185" --> What is UNK for?

   <details><summary>Answer</summary>

   It is a make-believe word that stands for every word that isn't in the vocabulary.

   </details>

## Before moving on
<!-- bite: 9b3bc505-fac2-4dc5-ba9a-40e7cec3a468 -->

You are done when you can, with the lesson closed:

- [ ] Smooth a bigram with add-one, and check that the row adds up to 1.
- [ ] Say why a small $k$ is often better than 1.
- [ ] Mix a bigram and a unigram with a weight.

An n-gram model sees a sentence as beads on a string, one after the other. But a sentence also has a shape: small groups of words sit inside bigger ones. Can we find that shape? **Next:** [[natural-language-processing/10-parsing-1|Parsing 1: Grammars and Constituency Trees]].

## Related
<!-- bite: a1c041b3-d21b-43cd-8af1-7d3dbc37af35 -->

- [[machine-learning/06-classical-ml/18-naive-bayes-2|Naive Bayes 2]]: the same zero problem in a classifier
- [[natural-language-processing/05-part-of-speech-tagging-2|Part-of-Speech Tagging 2]]: emissions of 0 for unknown words can be smoothed too

## About this lesson
<!-- bite: 213a76b1-4110-419a-b3da-bfa8cda117a9 -->

- **Not run yet:** `smooth.py` hasn't been run, so its output here is what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** Intermediate in natural language processing. **Covers:** data sparsity, add-one (Laplace) and add-k smoothing, backoff, interpolation, the idea of Kneser-Ney smoothing, and unknown words. For "Language models: n-grams, evaluation and smoothing" in LAG-SSG 563. Every worked number is checked, and every picture drawn, by `scripts/diagrams/nlp_lessons.py`.
