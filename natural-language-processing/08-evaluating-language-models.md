---
id: 64f6bbfb-4d52-441c-aa3b-6fe36609ebdc
---

# Evaluating Language Models

**The best language model is the one that is least surprised by a text it has never seen.**

## Before you start
<!-- bite: 878206e5-43ca-4120-967e-0354d506fe67 -->

- You can score a sentence with a bigram model: [[natural-language-processing/07-n-gram-language-models|N-gram Language Models]].
- You know that $2^3 = 8$ means $\log_2 8 = 3$: [[mathematics/01-core/01-numbers/03-indices-and-logarithms/01-indices-and-logarithms|Indices and Logarithms]].

**After this lesson you will be able to:**

1. Divide a corpus into training, development and test text.
2. Work out the perplexity of a model on a sentence.
3. Do the same with logarithms, and say if a comparison of two models is fair.

## What evaluating a language model is
<!-- bite: c31187a7-a9c0-49da-a62e-122c9dd05726 -->

We ended the last lesson with two models, a bigram one and a trigram one. You like the first, and your friend likes the second. Who is right? Arguing won't help. We need a number.

**Evaluating** means finding out how good something is by testing it.

The test is simple. Take a real text that the model has never seen. Go through it word by word, and each time look at the probability that the model gave to the word that really came. A good model gave it a high one. A bad model says "ah! I didn't expect that" again and again.

From all those probabilities we make one number, called the **perplexity**. *Perplexed* means *puzzled*, so a low perplexity is good: the model is seldom puzzled.

![Two robots read the same sentence. One is calm, and the other is surprised at every word.](images/nlp-surprise.svg)

## Think of it like this
<!-- bite: 171edf32-78d7-4381-93d2-bce67b8ee644 -->

Your teacher gives the class 50 questions to practise with, and the answers too. Then comes the exam.

If the exam has the same 50 questions, everybody gets full marks. Even the boy who understood nothing, because he learnt the answers by heart! So a good teacher keeps some questions back. Only new questions show who has really understood.

A model that is tested on its own training text is that boy.

Where it stops matching: a pupil gets a mark for each right answer. A language model isn't right or wrong. It gets more or less credit, depending on how much probability it gave to the real word.

![A pile of practice questions with the answers, and a locked envelope with the exam questions.](images/nlp-exam.svg)

## Two ways to test
<!-- bite: 5ca88171-0b2a-4c70-a4b6-e6a5c546d718 -->

**1. Put it to work.** Build the model into the real thing, such as the phone that turns your voice into text. Then count how many mistakes the phone makes. This is called **extrinsic evaluation**. *Extrinsic* means *from outside*: we test the whole machine, not the model alone.

**2. Test the model alone.** Give it a new text, and see how surprised it is. This is called **intrinsic evaluation**. *Intrinsic* means *from inside*.

| | Extrinsic | Intrinsic |
| :--- | :--- | :--- |
| Question | does the phone work better? | does the model guess better? |
| Time | often days | minutes |
| Tells you | what really matters | a quick hint |

The first way is the honest one, but it's slow. So people use the second every day, and the first when it counts.

![Above, the model inside a phone, and the mistakes of the phone are counted. Below, the model alone with a text.](images/nlp-twoways.svg)

## Divide the corpus in three
<!-- bite: e58c7bf4-897b-43bc-bcea-20208a606f7d -->

Before you count anything, cut your corpus into three parts:

1. **Training set**: This is the big part. The model counts its bigrams here.
2. **Development set**: This is also known as the **dev set** or the **validation set**. You try things out here, such as "is $n = 2$ or $n = 3$ better?"
3. **Test set**: This is locked away. You open it once, at the very end, and you report that number.

Why do we need the dev set? If you try twenty ideas on the test set and keep the best one, you have chosen the idea that fits those questions. That is a slow way of peeping at the exam!

A usual cut is 80%, 10% and 10%. More about it is in [[machine-learning/03-working-with-data/03-train-val-test-splits|Train, Validation and Test Splits]].

![A long bar cut in three: a big training part, a small development part, and a small test part with a lock.](images/nlp-split3.svg)

## Worked example 1: cut a corpus
<!-- bite: 54703f95-7528-450e-bafb-1e9fb9d354c9 -->

A corpus has 600 sentences. Cut it into 80% training, 10% development and 10% test.

**What we know:** all $= 600$, training share $= 0.8$. **What we want:** $\text{training} = ?$, and then $\text{rest} = ?$

$$\begin{aligned}
\text{training} &= \text{share} \times \text{all} &&\text{put the values in} \\
\text{training} &= 0.8 \times 600 &&\text{multiply} \\
\text{training} &= \mathbf{480}
\end{aligned}$$

$$\begin{aligned}
\text{rest} &= \text{all} - \text{training} &&\text{put the values in} \\
\text{rest} &= 600 - 480 &&\text{subtract} \\
\text{rest} &= \mathbf{120}
\end{aligned}$$

Half of the rest is for development and half is for the test: **60** sentences each.

Be careful with messages that come twice! If *Happy new year!* is in the training set and in the test set, the model has seen that exam question already. Take out the doubles first.

![A bar of 600 sentences cut into 480, 60 and 60.](images/nlp-ex81.svg)

## Perplexity: how many ways to go?
<!-- bite: 6643c753-c349-4b02-a43a-cb8493ce8a24 -->

You stand at a crossing. If one road goes on, you aren't puzzled at all. If there are ten roads and all look the same, you are very puzzled.

A language model stands at such a crossing before every word. If it says "one of 2 words, half and half", its perplexity is 2. If it says "any of 1,000 words, all alike", its perplexity is 1,000.

Most of the time the roads aren't alike: *rice* is a wide road, and *spaghetti* is a small path. Perplexity then tells us how many **equal** roads would puzzle us just as much.

So:

- The lowest possible perplexity is **1**. The model was sure of each word, and it was right.
- **Lower is better.**

![Three crossings, with one road, two roads and ten roads, and their perplexity below.](images/nlp-roads.svg)

## The formula
<!-- bite: 198e064c-5fe6-49a9-82a0-59dfbbbb328d -->

> **The perplexity of a model on a test text is one divided by the probability of the text, with the N-th root taken, where N is the number of tokens.**

$$PP = \left(\dfrac{1}{P}\right)^{\frac{1}{N}}$$

Haba, who invited roots to this party? Look, there are only three steps:

1. $P$ is the probability of the whole text. You find it by multiplying one probability for each step, as before.
2. **One divided by $P$** turns it round, so that a *small* probability becomes a *big* puzzle.
3. **The N-th root** makes it fair for long texts. A long text always has a smaller $P$, because we multiply more numbers. The root brings it back to "per word". The fourth root of 16 is 2, because $2 \times 2 \times 2 \times 2 = 16$.

Count the **end** marks in $N$, but not the **start** marks. The model has to guess the end, and nobody guesses the start.

On a calculator, a fourth root is the power $\frac{1}{4}$, or 0.25.

![The probability is turned round, and then the root shares the puzzle over four words.](images/nlp-ppformula.svg)

## Worked example 2: phone numbers
<!-- bite: 88e31ad4-39b2-44e8-b0a1-c42d1dfcbe1b -->

A model reads the last four digits of a phone number. It has no idea what comes, so it gives each of the ten digits 0.1. What is its perplexity on *4 0 7 1*?

**What we know:** four digits with 0.1 each, $N = 4$. **What we want:** $P = ?$, and then $PP = ?$

$$\begin{aligned}
P &= p_1 \times p_2 \times p_3 \times p_4 &&\text{put the values in} \\
P &= 0.1 \times 0.1 \times 0.1 \times 0.1 &&\text{multiply the first two} \\
P &= 0.01 \times 0.1 \times 0.1 &&\text{multiply the first two} \\
P &= 0.001 \times 0.1 &&\text{multiply} \\
P &= \mathbf{0.0001}
\end{aligned}$$

$$\begin{aligned}
PP &= \left(\dfrac{1}{P}\right)^{\frac{1}{N}} &&\text{put the values in} \\
PP &= \left(\dfrac{1}{0.0001}\right)^{\frac{1}{4}} &&\text{divide} \\
PP &= 10000^{\frac{1}{4}} &&\text{take the fourth root} \\
PP &= \mathbf{10}
\end{aligned}$$

Ten digits, all alike, and the perplexity is 10. The formula does just what we said about the roads!

![Four crossings, one for each digit, with ten equal roads at every one.](images/nlp-ex82.svg)

## Worked example 3: a new order at the bukka
<!-- bite: a7be7e78-b5c3-4612-9248-beb2507242d6 -->

Our bigram model learnt from five orders. Now a customer says something new: *you want beans*. The model gives these four steps: *you* 0.4, *want* 0.5, *beans* 0.25, **end** 1. What is its perplexity?

**What we know:** the four probabilities, $N = 4$. **What we want:** $P = ?$, and then $PP = ?$

$$\begin{aligned}
P &= p_1 \times p_2 \times p_3 \times p_4 &&\text{put the values in} \\
P &= 0.4 \times 0.5 \times 0.25 \times 1 &&\text{multiply the first two} \\
P &= 0.2 \times 0.25 \times 1 &&\text{multiply the first two} \\
P &= 0.05 \times 1 &&\text{multiply} \\
P &= \mathbf{0.05}
\end{aligned}$$

$$\begin{aligned}
PP &= \left(\dfrac{1}{P}\right)^{\frac{1}{N}} &&\text{put the values in} \\
PP &= \left(\dfrac{1}{0.05}\right)^{\frac{1}{4}} &&\text{divide} \\
PP &= 20^{\frac{1}{4}} &&\text{take the fourth root} \\
PP &= \mathbf{2.11}
\end{aligned}$$

At each word the model was as puzzled as at a crossing with about two equal roads. That is very low, because our bukka language has only a few words.

![The four steps as bars, and a crossing with about two roads.](images/nlp-ex83.svg)

## Worked example 4: one zero spoils it all
<!-- bite: fe6b5259-e816-4409-850d-3bbdaa55424c -->

Now test the trigram model on the same sentence. After *you want* it has only ever seen *jollof*, so it gives *beans* 0.

**What we know:** *you* 0.4, *want* 0.5, *beans* 0, **end** 1. **What we want:** $P = ?$, and then $PP = ?$

$$\begin{aligned}
P &= p_1 \times p_2 \times p_3 \times p_4 &&\text{put the values in} \\
P &= 0.4 \times 0.5 \times 0 \times 1 &&\text{multiply the first two} \\
P &= 0.2 \times 0 \times 1 &&\text{multiply the first two} \\
P &= 0 \times 1 &&\text{multiply} \\
P &= \mathbf{0}
\end{aligned}$$

Now we need one divided by 0, and that can't be done. As $P$ gets smaller and smaller, $\frac{1}{P}$ grows without any limit. So we say that the perplexity is **infinite**, written $\infty$.

One word that the model called impossible, and the whole test is lost! So the answer to your friend is: with only five orders to learn from, the **bigram** model is better. And both of them need a cure for zeros.

![The curve of one divided by P. It climbs faster and faster as P goes towards zero.](images/nlp-ex84.svg)

## Surprise in bits
<!-- bite: cd106fee-669a-4967-b2d0-c8578a3691c8 -->

A real test text has thousands of words. Multiply thousands of small numbers, and the computer soon writes 0. So programs use **logarithms**. They turn "times" into "plus", and sums don't shrink to nothing.

$\log_2$ asks: "2 to which power gives this number?" So $\log_2 8 = 3$, and $\log_2 \frac{1}{8} = -3$.

The surprise of one word is $-\log_2 p$, measured in **bits**. A word with $p = 1$ has 0 bits of surprise. Each time $p$ is halved, you get one bit more.

> **The cross-entropy of a model on a test text is its average surprise per token, in bits.**

$$H = -\dfrac{\log_2 p_1 + \log_2 p_2 + \dots + \log_2 p_N}{N} \qquad\qquad PP = 2^H$$

Both roads lead to the same perplexity. More about $H$ is in [[information-theory/04-cross-entropy-and-kl-divergence|Cross-Entropy and KL Divergence]].

![The surprise in bits against the probability: 0 bits at 1, one bit at a half, two bits at a quarter, three at an eighth.](images/nlp-bits.svg)

## Worked example 5: add instead of multiplying
<!-- bite: a229b7b9-61be-4f31-93a2-82f6e5bc38ec -->

A model gives the four words of a text the probabilities $\frac{1}{2}$, $\frac{1}{4}$, $\frac{1}{8}$ and $\frac{1}{4}$. Find the cross-entropy and the perplexity.

**What we know:** the logarithms are $-1$, $-2$, $-3$ and $-2$, and $N = 4$. **What we want:** $H = ?$, and then $PP = ?$

$$\begin{aligned}
H &= -\dfrac{\log_2 p_1 + \log_2 p_2 + \log_2 p_3 + \log_2 p_4}{N} &&\text{put the values in} \\
H &= -\dfrac{-1 - 2 - 3 - 2}{4} &&\text{take the 2 away} \\
H &= -\dfrac{-3 - 3 - 2}{4} &&\text{take the 3 away} \\
H &= -\dfrac{-6 - 2}{4} &&\text{take the 2 away} \\
H &= -\dfrac{-8}{4} &&\text{divide} \\
H &= \mathbf{2}
\end{aligned}$$

$$\begin{aligned}
PP &= 2^H &&\text{put the value in} \\
PP &= 2^2 &&\text{square the 2} \\
PP &= \mathbf{4}
\end{aligned}$$

**Your turn.** Do it the long way: what is $P$, and what is its perplexity?

<details><summary>Check</summary>

$\frac{1}{2} \times \frac{1}{4} \times \frac{1}{8} \times \frac{1}{4}$ gives $P = \frac{1}{256}$. The fourth root of 256 is 4. The same answer!

</details>

![Four bars of surprise, 1, 2, 3 and 2 bits, and a line at their average, 2 bits.](images/nlp-ex85.svg)

## What real numbers look like
<!-- bite: a9386835-2f5b-44f1-8aed-a47d396ac53f -->

In a well-known experiment, three models learnt from 38 million words of an American business newspaper, and were tested on 1.5 million new words from it. The vocabulary had about 20,000 words.

| Model | Looks back at | Perplexity |
| :--- | :-: | :-: |
| unigram | nothing | 962 |
| bigram | one word | 170 |
| trigram | two words | 109 |

A model that knows nothing would have a perplexity of about 20,000. Just counting single words brings it to 962. One word of memory brings it down to 170! The third word helps too, but not as much.

With so much text, the trigram model wins. With our five orders, it lost. So the answer to "how far back should we look?" depends on how much you have to count.

![Three bars, 962, 170 and 109, for the unigram, bigram and trigram model.](images/nlp-wsj.svg)

## Is the comparison fair?
<!-- bite: 7b5034da-0c95-44b7-bcbf-2d2f7192ec70 -->

Before you believe that model A beats model B, ask four questions:

1. **Was it the same test text?** Football news is easier to guess than poems.
2. **Was it the same vocabulary?** A model that knows only 100 words has fewer roads to choose from. It looks clever, but it isn't.
3. **Was the text cut into the same tokens?** Perplexity is "per token". Shorter tokens are easier to guess.
4. **Was the test text really new?**

The fourth is the one that fools people. Our bigram model has a perplexity of 1.27 on *i want jollof rice*, and 2.11 on *you want beans*. Did it get worse? No! It had seen the first sentence before.

Big models today read a large part of the internet. So it is hard to find a test that they haven't seen already. This is called **data contamination**: the test has leaked into the training.

![A check list with four questions, beside two bars, 1.27 for a seen sentence and 2.11 for a new one.](images/nlp-fair.svg)

## Perplexity in code
<!-- bite: dd30b4d5-e7af-4dd7-ba8b-08313c40691d -->

Save this as `perplexity.py`, and run it with `python3 perplexity.py`:

```python
import math

def perplexity(ps):
    if 0 in ps:
        return math.inf                 # one impossible word, and it is over
    bits = -sum(math.log2(p) for p in ps) / len(ps)
    return 2 ** bits

tests = {
    "four digits": [0.1, 0.1, 0.1, 0.1],
    "you want beans, bigram": [0.4, 0.5, 0.25, 1],
    "you want beans, trigram": [0.4, 0.5, 0, 1],
    "example 5": [1/2, 1/4, 1/8, 1/4],
}
for name, ps in tests.items():
    print(f"{name}: {perplexity(ps):.2f}")
```

It should print:

```text
four digits: 10.00
you want beans, bigram: 2.11
you want beans, trigram: inf
example 5: 4.00
```

`inf` is how Python writes *infinite*.

## What perplexity doesn't tell you
<!-- bite: e8b0e85e-20d9-4b69-a2fd-b9e5f6187c4e -->

- **It doesn't check the facts.** *Kano is the capital of Nigeria* can have a low perplexity, and it is false.
- **It doesn't check the use.** A model with a lower perplexity often makes a better voice typer, but not always. Test the real thing before you ship it.
- **It isn't a mark out of 100.** Is 109 good? You can only say "better than 170 on the same test".

So chatbots are also tested with questions that have known answers, and by people who read two replies and choose the better one.

![Three cards: false but smooth, better number but same phone, and no fixed scale.](images/nlp-pplimits.svg)

## Common pitfalls
<!-- bite: 6f0f87d3-0bfc-4b95-811f-7da706b397ad -->

1. **Thinking that higher is better.** Perplexity is puzzlement. Low is good.
2. **Forgetting the end mark in $N$.** *You want beans* has 4 steps, not 3.
3. **Forgetting the root.** Without it, every long text looks terrible.
4. **Losing the minus sign.** Logarithms of numbers below 1 are negative, so the minus in front makes $H$ positive.
5. **Testing on the training text.** The number looks lovely, and it means nothing.

## Practice — independent task
<!-- bite: 54eba7e9-6eea-41ee-bffc-68b3101b0525 -->

1. Take the bigram table that you made from your own messages in the last lesson.
2. Write two new messages out of the same words. Work out the perplexity of each by hand.
3. Now do it for one of the messages that you trained on. Compare.
4. Check all three with `perplexity.py`.

**Done when:** your numbers agree with the program, and you can explain why the third one is the lowest or why one of them is infinite.

## Check your understanding
<!-- bite: 6575fb72-f612-4a29-a9fb-6dd652199571 -->

1. <!-- q: mcq id="925c7060" -->
   Model A has a perplexity of 80 and model B has 120, on the same test text with the same vocabulary. Which is better?

   - [x] Model A
   - [ ] Model B
   - [ ] They are equally good

   <details><summary>Answer</summary>

   Lower is better. Model A was less puzzled by the text.

   </details>

2. <!-- q: mcq id="11d75d14" -->
   You want to find out if $n = 2$ or $n = 3$ is better. Which part of the corpus do you use to choose?

   - [ ] The training set
   - [x] The development set
   - [ ] The test set

   <details><summary>Answer</summary>

   The development set is for trying things out. The test set stays locked until the end.

   </details>

3. <!-- q: gap id="24b13d7d" answers="1|one;infinite|infinity" -->
   The lowest possible perplexity is ___. If the model gives one word of the test text the probability 0, the perplexity is ___.

   <details><summary>Answer</summary>

   1, infinite.

   </details>

4. <!-- q: open id="21615912" -->
   Why must the test text be new to the model?

   <details><summary>Answer</summary>

   A model can learn its training text by heart, and then it isn't surprised by it. That tells us nothing about how it handles new sentences, and new sentences are what it will meet in real life.

   </details>

## Check your understanding: worked problems
<!-- bite: 7740cc24-c621-4e52-a372-b0842eb2cda5 -->

1. <!-- q: exact id="ce36b0e6" answer="700" -->
   A corpus has 1,000 messages. You use 70% of them for training. How many training messages are there?

   <details><summary>Answer</summary>

   **What we know:** share $= 0.7$, all $= 1000$. **What we want:** $\text{training} = ?$

   $$\begin{aligned}
   \text{training} &= \text{share} \times \text{all} &&\text{put the values in} \\
   \text{training} &= 0.7 \times 1000 &&\text{multiply} \\
   \text{training} &= \mathbf{700}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="233aae49" answer="5" -->
   A test text has 2 tokens, and the model gives it the probability 0.04. What is the perplexity?

   <details><summary>Answer</summary>

   **What we know:** $P = 0.04$, $N = 2$. **What we want:** $PP = ?$

   $$\begin{aligned}
   PP &= \left(\dfrac{1}{P}\right)^{\frac{1}{N}} &&\text{put the values in} \\
   PP &= \left(\dfrac{1}{0.04}\right)^{\frac{1}{2}} &&\text{divide} \\
   PP &= 25^{\frac{1}{2}} &&\text{take the square root} \\
   PP &= \mathbf{5}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="064b305c" answer="2" -->
   A model gives the three tokens of a text the probabilities 0.5, 0.25 and 1. What is its perplexity?

   <details><summary>Answer</summary>

   **What we know:** the three probabilities, $N = 3$. **What we want:** $P = ?$, and then $PP = ?$

   $$\begin{aligned}
   P &= p_1 \times p_2 \times p_3 &&\text{put the values in} \\
   P &= 0.5 \times 0.25 \times 1 &&\text{multiply the first two} \\
   P &= 0.125 \times 1 &&\text{multiply} \\
   P &= \mathbf{0.125}
   \end{aligned}$$

   $$\begin{aligned}
   PP &= \left(\dfrac{1}{P}\right)^{\frac{1}{N}} &&\text{put the values in} \\
   PP &= \left(\dfrac{1}{0.125}\right)^{\frac{1}{3}} &&\text{divide} \\
   PP &= 8^{\frac{1}{3}} &&\text{take the third root} \\
   PP &= \mathbf{2}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="d4823b27" answer="3" -->
   A model gives two tokens the probabilities $\frac{1}{4}$ and $\frac{1}{16}$. Their logarithms to base 2 are $-2$ and $-4$. What is the cross-entropy in bits?

   <details><summary>Answer</summary>

   **What we know:** the logarithms $-2$ and $-4$, $N = 2$. **What we want:** $H = ?$

   $$\begin{aligned}
   H &= -\dfrac{\log_2 p_1 + \log_2 p_2}{N} &&\text{put the values in} \\
   H &= -\dfrac{-2 - 4}{2} &&\text{take the 4 away} \\
   H &= -\dfrac{-6}{2} &&\text{divide} \\
   H &= \mathbf{3}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="cf6cdd21" answer="32" -->
   A model has a cross-entropy of 5 bits per token. What is its perplexity?

   <details><summary>Answer</summary>

   **What we know:** $H = 5$. **What we want:** $PP = ?$

   $$\begin{aligned}
   PP &= 2^H &&\text{put the value in} \\
   PP &= 2^5 &&\text{work out the power} \\
   PP &= \mathbf{32}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 0badaafb-c709-4f20-90cb-c05514890cd4 -->

1. <!-- card: id="d3edac46" --> State the formula for perplexity.

   <details><summary>Answer</summary>

   $PP = \left(\dfrac{1}{P}\right)^{\frac{1}{N}}$, where $P$ is the probability of the test text and $N$ is its number of tokens.

   </details>

2. <!-- card: id="ae98f02c" --> What does a perplexity of 10 mean, in everyday words?

   <details><summary>Answer</summary>

   At each word the model was as puzzled as if it had to choose between 10 equally likely words.

   </details>

3. <!-- card: id="ff956bdb" --> What is the difference between extrinsic and intrinsic evaluation?

   <details><summary>Answer</summary>

   Extrinsic evaluation tests the model inside a real job. Intrinsic evaluation tests the model alone.

   </details>

4. <!-- card: id="140a06f1" --> What is cross-entropy?

   <details><summary>Answer</summary>

   The average surprise per token, in bits. Perplexity is $2^H$.

   </details>

5. <!-- card: id="190001a1" --> What is data contamination?

   <details><summary>Answer</summary>

   Test text that has leaked into the training text, so that the model has seen the exam before.

   </details>

## Before moving on
<!-- bite: 1928ea96-8638-486e-a896-ccf2fb465d82 -->

You are done when you can, with the lesson closed:

- [ ] Say what each of the three parts of a corpus is for.
- [ ] Work out a perplexity from the probabilities of the words.
- [ ] Name two reasons why a comparison can be unfair.

One zero gave the trigram model an infinite perplexity, and *i eat rice* would do the same to the bigram model. We can't collect every sentence in the world. But we can stop saying "impossible". **Next:** [[natural-language-processing/09-smoothing|Smoothing]].

## Related
<!-- bite: 2937c416-ebad-48c0-86aa-4f890c3c928a -->

- [[information-theory/04-cross-entropy-and-kl-divergence|Cross-Entropy and KL Divergence]]: where the bits come from
- [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1|Overfitting and Regularization 1]]: models that learn the answers by heart

## About this lesson
<!-- bite: e8ec3d65-d506-4131-8bb8-1554b59b8b24 -->

- **Not run yet:** `perplexity.py` hasn't been run, so its output here is what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** Intermediate in natural language processing. **Covers:** extrinsic and intrinsic evaluation, training, development and test sets, perplexity, cross-entropy in bits, and fair comparison. For "Language models: n-grams, evaluation and smoothing" in LAG-SSG 563. The newspaper experiment (962, 170 and 109 on Wall Street Journal text) is from Jurafsky and Martin, *Speech and Language Processing*, the chapter on n-gram language models. Every worked number is checked, and every picture drawn, by `scripts/diagrams/nlp_lessons.py`.
