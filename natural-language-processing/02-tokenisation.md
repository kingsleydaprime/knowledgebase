---
id: abf838bc-add8-4c77-bd51-59fccac483f7
---

# Tokenisation

**A computer can't work with a sentence until someone cuts it into pieces, and where you cut decides what it can learn.**

## Before you start
<!-- bite: a6b7ae8c-8d79-453f-9473-027852043573 -->

- You can divide two numbers and turn the answer into a percentage. That is all the maths here.
- It helps to have seen why words must become numbers: [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings|NLP and Embeddings]].

**After this lesson you will be able to:**

1. Cut a sentence into tokens, and count its tokens and its types.
2. Say what happens when a computer meets a word it has never seen.
3. Learn subwords from a small text by hand with byte-pair encoding, and use them to cut a new word.

## What tokenisation is
<!-- bite: c349a968-14b6-45a4-b927-15d6e4f4d88b -->

Somebody sends a food seller this message: *Abeg, how much is 2 plates of jollof?*

You see words. A computer sees one long row of 37 characters, and to it a space is only one more character. So before anything else can happen, the row must be cut.

> **Tokenisation is splitting a text into small units, called tokens, for a computer to work with. A token can be a word, a piece of a word, a punctuation mark or a single character.**

A **unit** is one piece that we treat as a whole. A **punctuation mark** is a sign such as a comma or a question mark.

Our message gives 10 tokens: 8 words (the 2 counts as one), a comma and a question mark. You will also see it spelt **tokenization**. That is the American spelling.

![The message as one row of 37 characters, and below it the same message cut into 10 tokens.](images/nlp-tokens.svg)

## Think of it like this
<!-- bite: b081bfeb-8bd9-4fd0-93ca-f5ba66314c6c -->

You are cooking yam. Leave the pieces too big, and they won't enter the pot. Cut them too small, and everything turns to porridge! A good cook cuts pieces that fit the pot and are still yam.

Text is the same. A whole sentence is too big, because you will hardly ever see the same sentence twice. A single letter is too small, because a letter alone means nothing. Words, or pieces of words, are the good size.

Where it stops matching: yam doesn't care where the knife lands. A word does. Cut *mango* into *man* and *go*, and you have two words that have nothing to do with the fruit.

![Three pots: one whole yam that is too big, good pieces, and porridge. Below them: a sentence, words, and letters.](images/nlp-yam.svg)

## Terms used in tokenisation
<!-- bite: 81f5154d-6680-49c7-a4b9-59108677b6fc -->

1. **Corpus**: This is the collection of texts that we learn from. The plural is **corpora**.
2. **Token**: This is one piece in the running text. If a word appears three times, that is three tokens.
3. **Type**: This is one **different** token. If a word appears three times, that is still one type.
4. **Vocabulary**: This is the set of all the types that a computer knows.
5. **Type–token ratio**: This is the number of types divided by the number of tokens. It tells you how varied a text is. A ratio of 1 means that no token is repeated.

Think of a wallet with three ₦200 notes and one ₦500 note. It holds four notes, but only two **kinds** of note. The notes are the tokens, and the kinds are the types.

![A wallet with four notes, three of 200 naira and one of 500. Four tokens, two types.](images/nlp-wallet.svg)

## Spaces are not enough
<!-- bite: c5db0bf4-acf1-4ae8-82ce-d90b2753c901 -->

The first idea everyone has is to cut at the spaces. Try it on our message, and look at the last word: you get *jollof?* with the question mark stuck to it. To a computer, *jollof?* and *jollof* are then two different words, and what it learns about one doesn't help with the other.

So a **word tokeniser** follows rules such as these:

1. Cut at every space.
2. Cut punctuation marks off the words, and keep each one as its own token.
3. Make every letter small, so that *Rice* and *rice* are one type. This is called **lowercasing**, and it is a choice, not a law.

![Cutting at spaces leaves Abeg with its comma and jollof with its question mark. Cutting punctuation too gives clean words.](images/nlp-spaces.svg)

## Hard cases
<!-- bite: 3e420fde-5d27-4e85-8202-a53b73a5371c -->

Are three rules enough? No! Language is full of traps:

| Text | The trap | What most tokenisers do |
| :--- | :--- | :--- |
| *₦1,500* | that comma isn't the end of anything | keep *1,500* whole |
| *Dr. Ada* | that full stop doesn't end a sentence | keep *Dr.* whole |
| *don't* | two words are hiding in it | *do* + *n't*, or keep it whole |
| *Port Harcourt* | one place, two words | two tokens; a later step joins them |
| *ọkọ* and *ọkọ̀* | husband and vehicle, in Yoruba | keep the marks, or you marry a bus |

And some languages, such as Chinese, put no spaces between words at all.

There is no perfect list of rules. What matters is that you use **the same rules** every time, when the computer learns and when it is used.

![Three texts and where the knife goes: 1,500 stays whole, Dr. stays whole, and don't becomes do and n't.](images/nlp-hard.svg)

## Worked example 1: tokens, types and their ratio
<!-- bite: a9f9a436-452b-48d9-8f56-8a1211e1d0c9 -->

*Rice is sweet, but jollof rice is sweeter.* Use the three rules. How many tokens and types are there, and what is the type–token ratio?

The rules give: rice · is · sweet · , · but · jollof · rice · is · sweeter · .

That is 10 tokens. *Rice* and *is* each appear twice, so there are 8 types.

**What we know:** types $V = 8$, tokens $N = 10$. **What we want:** $TTR = ?$

$$\begin{aligned}
TTR &= \dfrac{V}{N} &&\text{put the values in} \\
TTR &= \dfrac{8}{10} &&\text{divide} \\
TTR &= \mathbf{0.8}
\end{aligned}$$

![Ten tokens in a row. The two copies of rice have one colour, and the two copies of is have another. Eight types are left.](images/nlp-ex21.svg)

## Worked example 2: a capital letter changes the count
<!-- bite: 5c870b03-dd9d-46e2-bfd2-1aedf283bcea -->

*The bus left the park. The driver slept.* Find the type–token ratio **without** lowercasing, and then **with** it.

There are 10 tokens either way: The · bus · left · the · park · . · The · driver · slept · .

**Without lowercasing**, *The* and *the* are different types. The types are The, bus, left, the, park, the full stop, driver and slept. **What we know:** $V = 8$, $N = 10$. **What we want:** $TTR = ?$

$$\begin{aligned}
TTR &= \dfrac{V}{N} &&\text{put the values in} \\
TTR &= \dfrac{8}{10} &&\text{divide} \\
TTR &= \mathbf{0.8}
\end{aligned}$$

**With lowercasing**, *The* joins *the*. **What we know:** $V = 7$, $N = 10$. **What we want:** $TTR = ?$

$$\begin{aligned}
TTR &= \dfrac{V}{N} &&\text{put the values in} \\
TTR &= \dfrac{7}{10} &&\text{divide} \\
TTR &= \mathbf{0.7}
\end{aligned}$$

Same text, two answers, and both are right. So always say which rules you used.

![The same ten tokens twice. Without lowercasing The and the have two colours, and with lowercasing they have one.](images/nlp-ex22.svg)

## The word nobody has seen
<!-- bite: 1c1bfa1d-fcb4-4663-8b7f-5b54b2c142f4 -->

Now the computer has a vocabulary. Then a customer writes a word that isn't in it. What can it do? Nothing. It puts a special token there, usually written `<UNK>`, for **unknown**, and the word is lost.

> **An out-of-vocabulary word is a word in new text that is not in the vocabulary the system learned.**

It is often shortened to **OOV**. The **OOV rate** is the number of unknown tokens divided by all the tokens.

Can't we just learn from more text? It helps, but people never stop making new words, names and spelling mistakes.

![A new message goes through the vocabulary. Known words pass, and ofada comes out as UNK.](images/nlp-oov.svg)

## Worked example 3: how much of a message is lost?
<!-- bite: 9f6e98b5-bcff-40d1-aaa2-d66af4bd5c1f -->

A small system knows only these words: *i, want, jollof, rice, and, fish, please*. A customer writes: *i want ofada rice and fried fish please*. What is the OOV rate?

Check them one by one. *Ofada* and *fried* are not in the vocabulary, so 2 of the 8 tokens are unknown.

**What we know:** unknown tokens $U = 2$, tokens $N = 8$. **What we want:** $OOV = ?$

$$\begin{aligned}
OOV &= \dfrac{U}{N} &&\text{put the values in} \\
OOV &= \dfrac{2}{8} &&\text{divide} \\
OOV &= 0.25 &&\text{multiply by 100\% to get a percentage} \\
OOV &= \mathbf{25\%}
\end{aligned}$$

Only a quarter is lost, but look at **which** quarter. The kitchen now reads: *i want UNK rice and UNK fish please*. The two words that say what the customer really wants are gone!

![The message with ofada and fried replaced by UNK. Two of eight boxes are red.](images/nlp-ex23.svg)

## Subwords: pieces between a letter and a word
<!-- bite: 517ba75d-c8b1-48ec-8f4e-ab6436349b08 -->

You have never seen the word *unfollowable*. Yet you understand it, because you know *un*, *follow* and *able*. Let the computer do the same.

> **Subword tokenisation is splitting rare words into smaller pieces that are already in the vocabulary, while common words stay whole.**

**Sub** means *under*, so a **subword** is a piece below the size of a word.

| Token size | Vocabulary | Length of the text | New words |
| :--- | :--- | :--- | :--- |
| word | huge | short | lost as `<UNK>` |
| **subword** | medium, you choose it | medium | built from pieces |
| character | tiny | very long | no problem |

Nearly every large language model today uses subwords.

![The word unfollowable cut in three ways: as one unknown word, as un, follow, able, and as twelve letters.](images/nlp-subword.svg)

## Byte-pair encoding: the method
<!-- bite: fc14e205-03ff-46af-87af-bbc708c32438 -->

But who decides that *follow* is a piece? Nobody! The computer finds the pieces by counting.

> **Byte-pair encoding (BPE) is a way to learn subwords: start with single characters, then again and again join the pair of neighbouring symbols that appears most often.**

A **symbol** is whatever stands in one box at that moment: first one character, later a joined piece. A **byte** is a small unit of computer memory; the method was first made to squeeze files, and the name stayed.

1. Write each word as characters, with `_` at the end to mark where the word stops. Note how often the word appears.
2. Count every pair of neighbours. A pair in a word that appears 4 times counts 4 times.
3. Join the pair with the highest count, everywhere. This is one **merge**. If two pairs tie, take the one you met first.
4. Go back to step 2, until you have as many merges as you want.

Keep the list of merges **in order**. That list is your tokeniser.

![A loop of three boxes: count the pairs, join the top pair, write the merge down, and go round again.](images/nlp-bpe.svg)

## Worked example 4: learn five merges
<!-- bite: 42797a59-366c-4457-833e-40735085ee8b -->

A corpus holds *cook* 4 times, *cooked* 3 times and *looked* 2 times. Learn five merges.

Start with characters: `c o o k _` (4), `c o o k e d _` (3) and `l o o k e d _` (2). Count the pairs. For example, `o o` is in all three words, so it counts $4 + 3 + 2 = 9$.

| Pair | c o | o o | o k | k _ | k e | e d | d _ | l o |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Count | 7 | **9** | 9 | 4 | 5 | 5 | 5 | 2 |

`o o` and `o k` tie at 9. We met `o o` first, so join it. Then count again, and go on:

| Merge | Join | Count | *cook* | *cooked* | *looked* |
| :-: | :--- | :-: | :--- | :--- | :--- |
| 1 | o + o | 9 | c oo k _ | c oo k e d _ | l oo k e d _ |
| 2 | oo + k | 9 | c ook _ | c ook e d _ | l ook e d _ |
| 3 | c + ook | 7 | cook _ | cook e d _ | l ook e d _ |
| 4 | e + d | 5 | cook _ | cook ed _ | l ook ed _ |
| 5 | ed + _ | 5 | cook _ | cook ed_ | l ook ed_ |

Look at what it found: the word **cook**, and the ending **ed_**. Nobody taught it any grammar. It only counted.

![Three rows of boxes. After each merge, two neighbouring boxes become one, until cook and ed stand alone.](images/nlp-ex24.svg)

## Worked example 5: cut a word it has never seen
<!-- bite: 0a9fe9f7-c93e-4b02-a7f8-abaf4fd6b7bb -->

The word *cooled* wasn't in that corpus. Cut it with the five merges.

To **use** BPE, you don't count anything any more. Write the new word as characters, and try the merges in the order you learned them:

| Merge | Is the pair there? | *cooled* |
| :--- | :-: | :--- |
| start | | c o o l e d _ |
| 1. o + o | yes | c oo l e d _ |
| 2. oo + k | no | c oo l e d _ |
| 3. c + ook | no | c oo l e d _ |
| 4. e + d | yes | c oo l ed _ |
| 5. ed + _ | yes | **c oo l ed_** |

Four tokens: `c`, `oo`, `l` and `ed_`. Nothing became `<UNK>`, and the computer even sees the ending that *cooked* has.

**Your turn.** Cut *locked* with the same five merges.

<details><summary>Check</summary>

`l o c k e d _`. There is no `o o`, so merges 1 to 3 do nothing. Merge 4 gives `l o c k ed _`, and merge 5 gives `l o c k ed_`. That is 5 tokens.

</details>

![The word cooled falls through five merges. Only three of them change it.](images/nlp-ex25.svg)

## How big is the vocabulary?
<!-- bite: d580f6ad-8833-4b79-a1e6-e119449e2d4d -->

BPE starts with the different characters, and each merge adds one new piece. So you choose the size yourself, by choosing when to stop.

Our corpus had 7 different symbols at the start: c, o, k, e, d, l and `_`. **What we know:** start symbols $S = 7$, merges $M = 5$. **What we want:** $V = ?$

$$\begin{aligned}
V &= S + M &&\text{put the values in} \\
V &= 7 + 5 &&\text{add} \\
V &= \mathbf{12}
\end{aligned}$$

Real systems stop at tens of thousands of pieces or more. Many AI services also charge you **per token**, so a language that the tokeniser cuts into tiny pieces costs more for the same message. If a tokeniser saw little Yoruba or Igbo while it was learning, that is what happens to them.

![Seven start symbols and five merged pieces make a vocabulary of twelve.](images/nlp-vocab.svg)

## The same thing in code
<!-- bite: 311b9d0d-4b8b-4b83-bc68-9b4d3d4d301f -->

Save this as `bpe.py`, and run it with `python3 bpe.py`:

```python
from collections import Counter

words = {"cook": 4, "cooked": 3, "looked": 2}

def join(symbols, pair):
    out = []
    for s in symbols:
        if out and (out[-1], s) == pair:
            out[-1] += s              # glue it to the piece before
        else:
            out.append(s)
    return out

def cut(word, merges):
    symbols = list(word) + ["_"]
    for pair in merges:               # in the order we learned them
        symbols = join(symbols, pair)
    return symbols

merges = []
for step in range(1, 6):
    pairs = Counter()
    for word, n in words.items():
        s = cut(word, merges)
        for pair in zip(s, s[1:]):
            pairs[pair] += n
    best = max(pairs, key=pairs.get)  # a tie goes to the pair we met first
    merges.append(best)
    print(step, " + ".join(best), pairs[best])

print(cut("cooled", merges))
print(cut("locked", merges))
```

It should print:

```text
1 o + o 9
2 oo + k 9
3 c + ook 7
4 e + d 5
5 ed + _ 5
['c', 'oo', 'l', 'ed_']
['l', 'o', 'c', 'k', 'ed_']
```

## Common pitfalls
<!-- bite: 5fe72d14-d2c5-4e4c-a701-08d649b439e0 -->

1. **Mixing up tokens and types.** Every copy is a token. Only different ones are types.
2. **Not saying your rules.** Lowercasing alone moved the ratio from 0.8 to 0.7.
3. **Learning with one tokeniser and using another.** Then the computer meets pieces it doesn't know.
4. **Forgetting the word counts in BPE.** A pair in a word that appears 4 times counts 4 times.
5. **Trying the merges in another order.** `c + ook` can't happen before `oo + k` has made `ook`.
6. **Throwing tone marks away.** In Yoruba they change the word. Even Python's quick pattern `\w+` can cut a word at a tone mark, so test your own language first.

## Check your understanding
<!-- bite: ea3b5d1f-c626-41c8-a140-91d04d3da432 -->

1. <!-- q: mcq id="3539f3b0" -->
   In the text *go go go home*, how many tokens and how many types are there?

   - [ ] 2 tokens and 4 types
   - [x] 4 tokens and 2 types
   - [ ] 4 tokens and 4 types

   <details><summary>Answer</summary>

   Every copy counts as a token, so there are 4. Only *go* and *home* are different, so there are 2 types.

   </details>

2. <!-- q: mcq id="4e33f7d7" -->
   Why do large language models use subwords, and not whole words?

   - [ ] Subwords make the text shorter
   - [x] A new word can be built from known pieces, so it isn't lost
   - [ ] A computer can't store whole words

   <details><summary>Answer</summary>

   With whole words, every new word becomes `<UNK>`. With subwords, it is cut into pieces that are in the vocabulary. The text gets a little longer, not shorter.

   </details>

3. <!-- q: gap id="d24c46ae" answers="corpus;vocabulary" -->
   The collection of texts we learn from is the ___. The set of types a system knows is its ___.

   <details><summary>Answer</summary>

   Corpus, vocabulary.

   </details>

4. <!-- q: open id="84c6ffff" -->
   Why is it a bad idea to cut English text only at the spaces?

   <details><summary>Answer</summary>

   Punctuation stays stuck to the words. Then *rice*, *rice,* and *rice?* count as three different types, and what the computer learns about one doesn't help with the others. So punctuation is cut off as separate tokens too.

   </details>

## Check your understanding: worked problems
<!-- bite: f100a857-2f28-4279-a306-92413cf975d6 -->

1. <!-- q: exact id="a6dbeb45" answer="0.75" accept="3/4|75%" -->
   Lowercase this text, and count each punctuation mark as a token: *Come and eat. Come and dance!* What is its type–token ratio?

   <details><summary>Answer</summary>

   Tokens: come, and, eat, the full stop, come, and, dance, the exclamation mark. *Come* and *and* appear twice.

   **What we know:** $V = 6$, $N = 8$. **What we want:** $TTR = ?$

   $$\begin{aligned}
   TTR &= \dfrac{V}{N} &&\text{put the values in} \\
   TTR &= \dfrac{6}{8} &&\text{divide} \\
   TTR &= \mathbf{0.75}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="d4f84640" answer="0.3" accept="3/10|30%" -->
   A message has 10 tokens, and 7 of them are in the vocabulary. What is the OOV rate?

   <details><summary>Answer</summary>

   **What we know:** $N = 10$, and $10 - 7 = 3$ tokens are unknown, so $U = 3$. **What we want:** $OOV = ?$

   $$\begin{aligned}
   OOV &= \dfrac{U}{N} &&\text{put the values in} \\
   OOV &= \dfrac{3}{10} &&\text{divide} \\
   OOV &= \mathbf{0.3}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="7340356b" answer="11" -->
   A corpus holds *hat* 6 times, *chat* 5 times and *hot* 2 times. In byte-pair encoding, what is the count of the pair `h a` before the first merge?

   <details><summary>Answer</summary>

   `h a` is in *hat* and in *chat*, but not in *hot*.

   **What we know:** *hat* gives 6, *chat* gives 5. **What we want:** $n = ?$

   $$\begin{aligned}
   n &= n_\text{hat} + n_\text{chat} &&\text{put the values in} \\
   n &= 6 + 5 &&\text{add} \\
   n &= \mathbf{11}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="1135757e" answer="3" -->
   A tokeniser learned these merges, in this order: `i + n`, `in + g`, `ing + _`, `s + ing_`. Into how many tokens does it cut the word *doing*? (Start with `d o i n g _`.)

   <details><summary>Answer</summary>

   Merge 1 gives `d o in g _`. Merge 2 gives `d o ing _`. Merge 3 gives `d o ing_`. Merge 4 needs an `s`, and there is none. So the tokens are `d`, `o` and `ing_`: **3** tokens.

   </details>

5. <!-- q: exact id="58d48bed" answer="1000" -->
   A text has 60 different characters, with the end mark counted. You want a vocabulary of 1,060 pieces. How many merges must byte-pair encoding learn?

   <details><summary>Answer</summary>

   **What we know:** $V = 1060$, $S = 60$. **What we want:** $M = ?$

   $$\begin{aligned}
   V &= S + M &&\text{put the values in} \\
   1060 &= 60 + M &&\text{take 60 from both sides} \\
   \mathbf{1000} &= M
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: b1df8425-66de-420e-9df0-9301d26ca6ea -->

1. <!-- card: id="ff89f78f" --> What is tokenisation?

   <details><summary>Answer</summary>

   Splitting a text into small units, called tokens, for a computer to work with.

   </details>

2. <!-- card: id="8dc5ec04" --> What is the difference between a token and a type?

   <details><summary>Answer</summary>

   A token is every piece in the running text, copies included. A type is one different token.

   </details>

3. <!-- card: id="9cbd0a63" --> What is the formula for the type–token ratio?

   <details><summary>Answer</summary>

   $TTR = \dfrac{V}{N}$: types divided by tokens.

   </details>

4. <!-- card: id="6c492ba0" --> What is an out-of-vocabulary word?

   <details><summary>Answer</summary>

   A word in new text that isn't in the vocabulary the system learned.

   </details>

5. <!-- card: id="cf4696de" --> How does byte-pair encoding learn subwords?

   <details><summary>Answer</summary>

   It starts with single characters, and joins the most frequent pair of neighbours, again and again.

   </details>

## Practice — independent task
<!-- bite: 8a26744a-0db2-40d3-b69d-79fd36abb3b2 -->

1. Take three messages from your own phone. Leave out names and numbers.
2. Cut them into tokens with the three rules, on paper. Count the tokens and the types, and find the ratio.
3. Take the five longest words, write them as characters, and do three BPE merges by hand.
4. Put the same words and counts into `bpe.py`, and compare.

**Done when:** your three merges and the program's first three merges are the same, or you can say which tie made them different.

## Before moving on
<!-- bite: 14f6c5ef-ab4d-4cef-95fb-fe7467b462e3 -->

You are done when you can, with the lesson closed:

- [ ] Say what tokenisation is, and why spaces are not enough.
- [ ] Count tokens and types, and find a type–token ratio and an OOV rate.
- [ ] Learn merges from a small corpus, and cut a new word with them.

BPE found that *cook* sits inside *cooked*, but only because the counts were kind. Often we want all of *cook*, *cooked* and *cooking* to count as one word, every time. **Next:** [[natural-language-processing/03-stop-words-stemming-and-lemmatisation|Stop Words, Stemming and Lemmatisation]].

## Related
<!-- bite: 07c077f4-e822-49e2-8ed0-336bc9de43c5 -->

- [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings|NLP and Embeddings]]: how tokens become numbers
- [[ai-engineering/02-how-llms-work/index|How LLMs Work]]: tokens in today's large models
- [[compilers/02-lexical-analysis|Lexical Analysis]]: the same first step, for computer languages

## About this lesson
<!-- bite: 91f6e4ce-30a2-42b4-aee7-7e247983357f -->

- **Not run yet:** `bpe.py` hasn't been run, so its output here is what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** Beginner in natural language processing. **Covers:** tokens, types, the type–token ratio, word tokenisers and their hard cases, out-of-vocabulary words, subwords and byte-pair encoding. For "Text preprocessing: tokenisation" in LAG-SSG 563. Byte-pair encoding for words comes from Sennrich, Haddow and Birch (2016), who took it from Philip Gage's 1994 method for squeezing files. Every worked number is checked, and every picture drawn, by `scripts/diagrams/nlp_lessons.py`.
