---
id: f2331647-90bf-41bb-a364-5550882ac45f
---

# History of AI 1: From Turing to the First AI Winter

**AI's first thirty years ran from Alan Turing's question about thinking machines to big promises, and a crash when they weren't kept.**

## Before you start
<!-- bite: 5408e880-cec1-4d0b-baa3-2b1776dd726c -->

Read [[artificial-intelligence/01-foundations/04-foundations-of-ai|Foundations of AI]] first: it ends where this lesson begins, with the electronic computer. You should also know the Turing test from [[artificial-intelligence/01-foundations/03-the-four-approaches-to-ai|The Four Approaches to AI]].

After this lesson you will be able to:

1. say what Alan Turing gave AI in 1936 and in 1950;
2. put the main events from 1936 to 1974 in order, with what happened at each;
3. say why the first AI programs were search programs;
4. explain the first AI winter, and the lesson the course draws from it.

## AI's first thirty years
<!-- bite: bee7f1fc-220c-44d2-b1dd-22a24b419001 -->

How did AI get from "can machines think?" to its first crash? The story runs in one direction: from an idea on paper, to a new field with a name, to the first working programs, to the first crash. Each step happened because of the one before it.

Watch for one thing as you read. Almost every early AI program was trying out possibilities one after another until it found an answer. That's **search**, and it's why this subject spends sections 02 to 05 on search methods.

## Think of it like this
<!-- bite: ded7bf9c-5ee2-4510-8266-6a30da230bb2 -->

Imagine a boy who builds a go-kart and says, "Next summer it will fly." Everyone is excited and gives him money for parts. The go-kart really is good, but it doesn't fly, so next year nobody gives him anything. That's the first thirty years of AI: real progress, promises far bigger than the progress, and then the money stopped.

**Where the analogy stops working.** The go-kart builder was alone. AI's promises came from many of the best scientists of the day, and much of what they built in those years, like search, is still used.

## Seeing the story
<!-- bite: 67d6c884-c050-4413-a6df-cede46a94034 -->

Here are the first thirty years on one line. Read it left to right; the shaded band is the first AI winter.

![A timeline of AI from 1936 to 1980: the Turing machine 1936, the first artificial neuron 1943, Turing's paper "Can machines think?" 1950, Dartmouth naming AI 1956, the perceptron 1958, the ALPAC report cutting translation funding 1966, the Perceptrons book 1969 and the Lighthill report 1973, then a shaded band for the first AI winter from 1974 to 1980.](../images/ai-history-1.svg)

## 1936: Turing's machine on paper
<!-- bite: 421d8972-1042-439c-9df7-b9888b6273a6 -->

Before any electronic computer existed, a young English mathematician called **Alan Turing** asked a question about maths itself: which problems can be solved by following steps, with no cleverness at all?

To answer it he imagined a very simple machine: a long tape of squares, a head that reads and writes one symbol at a time, and a short table of rules saying what to do next. This is the **Turing machine**. He showed that one such machine, given the right rules on its tape, could copy any other. That's the idea behind every computer today: one machine that can run any program.

So before the computer was built, Turing already knew what it would be able to do, and what no step-by-step machine ever could.

## The 1940s: real computers and the first artificial neuron
<!-- bite: 152db005-73a2-4411-b664-d8988ab16466 -->

During the Second World War, Turing worked at Bletchley Park in England, helping to break the German Enigma code with machines that searched through possible settings far faster than people could.

Two more things from the 1940s matter for AI:

1. **1943: the first artificial neuron.** Warren McCulloch and Walter Pitts described a simple model of a brain cell: it adds up its inputs and "fires" if the total is big enough. The course counts this as the first AI work. It's the seed of every neural network.
2. **1945: the stored-program computer.** John von Neumann described the design you met in the last lesson. Within a few years, real electronic computers were running programs.

The machine existed now. The next question was what it could do.

## 1950: "Can machines think?"
<!-- bite: dd79d0f2-5881-4549-b6d3-2fb6790b36be -->

In 1950 Turing published a paper called *Computing Machinery and Intelligence*. It opens with the question "Can machines think?"

Turing said that question is too vague to answer, so he swapped it for one you can test: **can a machine hold a conversation well enough that a person can't tell it from a human?** That's the imitation game, now called the **Turing test**, the "acting humanly" approach from [[artificial-intelligence/01-foundations/03-the-four-approaches-to-ai|lesson 3]].

He also made a prediction: that in about fifty years, computers would play the game well enough to fool an ordinary judge a good part of the time after five minutes of questions. People argued about that prediction for the rest of the century.

## 1956: Dartmouth names the field
<!-- bite: 3cfd0a13-0aa4-4061-971e-bbe70e57fe03 -->

In 1955 **John McCarthy** and three colleagues wrote a proposal for a summer workshop at Dartmouth College in the United States. They wrote that every part of learning and intelligence could, in principle, be described so exactly that a machine could be made to copy it. McCarthy needed a name for this, and chose **"artificial intelligence"**.

The workshop ran in the summer of 1956. **Marvin Minsky**, **Herbert Simon**, **Allen Newell** and **Arthur Samuel** were among those there. Most histories count 1956 as the year AI was born.

The proposal also said a lot of progress could be made in a single summer by a small group of scientists. Hold on to that: it's the first of many promises that were far too big.

## The first programs were search
<!-- bite: 2f00d210-fad1-4e8b-94a5-3ee4fdd203c3 -->

The early period, the 1950s and 60s, is what the course calls **game playing by brute force** (calculate your way out) and **theorem proving by manipulating symbols**. In practice both meant the same thing: try possibilities, one after another, until one works.

1. **The Logic Theorist (1956).** Newell and Simon's program proved theorems from a famous maths book by searching through chains of logic rules. It was shown at Dartmouth.
2. **Samuel's checkers program (1950s).** Arthur Samuel's program at IBM looked ahead through possible moves and improved by playing against itself. In 1959 he called this "machine learning", the first use of the name.
3. **The General Problem Solver (1957).** Newell and Simon again: one program meant to solve any problem by searching for steps that shrink the gap between where you are and the goal.

All three are search. Section 02 teaches the methods they used, and section 04 teaches the look-ahead game playing Samuel started.

## The first neural network: the perceptron
<!-- bite: 8f3c387d-729a-41a8-bc5f-d7fee89b72ea -->

Not everyone searched. In 1958 **Frank Rosenblatt** built the **perceptron**, a machine made of McCulloch and Pitts style neurons that learned from examples by adjusting the strength of its connections. This is what the course calls the first **biological models**.

So by 1960 AI already had its two big families, side by side:

1. **Symbolic AI**: write the knowledge and the steps down as symbols, then search. This subject is about this family.
2. **Sub-symbolic AI**: let a network of simple units learn the right response from examples, without anyone writing the rules. That's the [[machine-learning/index|Machine Learning]] subject.

The two would take turns being in fashion for the next sixty years.

## Big promises
<!-- bite: e97199be-3126-4c79-8310-a4158ae2020a -->

Early successes made people bold. In 1958 Simon and Newell predicted that **within ten years a computer would be the world chess champion**. Others promised machines that would translate any language, and understand and talk like people, within a generation.

It's easy to see why. If a program can prove theorems in 1956, chess and English seem only a few years away.

What they hadn't met yet was the enemy you'll meet in [[artificial-intelligence/01-foundations/10-combinatorial-explosion|lesson 10]], [[artificial-intelligence/01-foundations/10-combinatorial-explosion|Combinatorial Explosion]]: the number of possibilities grows so fast that a search which works on a small puzzle is hopeless on a real problem.

## The first crashes: translation and the perceptron
<!-- bite: fa639487-e350-4578-bea9-f6599e127065 -->

The promises started to fail in the 1960s.

1. **Machine translation.** Translators built from grammar rules had been funded since the 1950s, during the Cold War, to turn Russian into English. In 1966 a US government report, the **ALPAC report**, found they weren't working, and US funding for machine translation was cancelled.
2. **Neural networks.** In 1969 Minsky and Papert published a book called ***Perceptrons***. It proved that a single-layer perceptron can't learn some very simple patterns. Nobody yet knew how to train a network with more layers, so work on neural nets nearly stopped for over a decade.

## The first AI winter
<!-- bite: ce848da0-872f-4d45-b177-755fb761e4c7 -->

In 1973 the British government asked the mathematician **James Lighthill** to report on AI. The **Lighthill report** said AI had not delivered what it promised. Its main complaint was combinatorial explosion: methods that worked on toy problems collapsed on real ones. AI funding in the UK was cut hard, and in the US funding was cut back at about the same time.

From about 1974 to 1980 money and interest in AI dried up. A period like this is called an **AI winter**, and this was the first.

The course's lesson from all of it: **don't claim too much for your discipline.** Overpromising brings the money in fast, and drives it out just as fast, taking the good work down with the bad.

## Terms used in this lesson
<!-- bite: 7a30bec1-cc40-4603-a058-107a07a0f7b2 -->

1. **Turing machine**: This is Turing's 1936 imaginary machine, a tape, a read-write head and a table of rules, that can carry out any step-by-step method. Every computer is one in practice.
2. **Turing test**: This is Turing's 1950 test of intelligence: a machine passes if a person talking to it can't reliably tell it from a human.
3. **Dartmouth conference**: This is the 1956 summer workshop where the name "artificial intelligence" was first used. It's usually taken as the birth of the field.
4. **Perceptron**: This is Rosenblatt's 1958 learning machine, a single layer of artificial neurons whose connection strengths are adjusted from examples.
5. **AI winter**: This is a period when funding and interest in AI collapsed after it failed to deliver what was promised. The first ran from about 1974 to 1980.

## Common pitfalls and traps
<!-- bite: 5f578087-77d7-47af-a0fc-ffd4c255f504 -->

- **Mixing up the Turing test date and the Dartmouth date.** The Turing test paper is 1950. The name "AI" and the Dartmouth conference are 1956. Turing's machine is 1936, earlier than both.
- **Thinking the early failures meant the early work was wrong.** Search, the perceptron and the Turing machine are all still taught. What failed was the promises, not the ideas.
- **Dating *Perceptrons* to the 1950s.** The perceptron itself is 1958; Minsky and Papert's book attacking it is 1969.

## Check your understanding
<!-- bite: e15d25ce-2f2e-44ae-bf57-5ca3845c53e8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f6c37832" -->
   What did Alan Turing describe in 1936, before any electronic computer was built?

   - [ ] The Turing test
   - [x] A simple machine of tape and rules that can carry out any step-by-step method
   - [ ] The first artificial neuron
   - [ ] The stored-program computer

   <details><summary>Answer</summary>

   The Turing machine. The Turing test came in his 1950 paper; the artificial neuron was McCulloch and Pitts in 1943; the stored-program computer was von Neumann in 1945.

   </details>

2. <!-- q: exact id="d2acba8c" answer="1956" -->
   In what year was the Dartmouth conference, where the name "artificial intelligence" was first used?

   <details><summary>Answer</summary>

   1956, organised by John McCarthy. Don't confuse it with 1950, the year of Turing's paper.

   </details>

3. <!-- q: mcq id="eb14862c" -->
   Which list puts these events in the order they happened?

   - [ ] Dartmouth names AI → Turing machine → artificial neuron → "Can machines think?" → *Perceptrons*
   - [x] Turing machine → artificial neuron → "Can machines think?" → Dartmouth names AI → *Perceptrons*
   - [ ] Artificial neuron → Turing machine → Dartmouth names AI → *Perceptrons* → "Can machines think?"
   - [ ] "Can machines think?" → Turing machine → *Perceptrons* → artificial neuron → Dartmouth names AI

   <details><summary>Answer</summary>

   1936 Turing machine, 1943 artificial neuron, 1950 Turing's paper, 1956 Dartmouth, 1969 *Perceptrons*.

   </details>

4. <!-- q: mcq id="253831f6" -->
   Samuel's checkers program, the Logic Theorist and the General Problem Solver were all early AI programs. What method did all three use?

   - [ ] Neural networks trained on examples
   - [x] Search: trying possibilities one after another until one works
   - [ ] Rules typed in by a human expert
   - [ ] Translating between languages

   <details><summary>Answer</summary>

   Search. That's why sections 02 to 05 of this subject are about search methods.

   </details>

5. <!-- q: gap id="c405bdef" answers="Lighthill;1973" -->
   In the UK, AI funding was cut hard after the ___ report of the year ___.

   <details><summary>Answer</summary>

   The Lighthill report, 1973. It said AI had not delivered what it promised, mainly because of combinatorial explosion.

   </details>

6. <!-- q: open id="f24e45eb" -->
   Using one example from this lesson, explain the course's lesson "don't claim too much for your discipline."

   <details><summary>Answer</summary>

   For example: machine translation was promised in the 1950s, but the grammar-based translators didn't work well, so in 1966 the ALPAC report ended US funding. Or: Simon and Newell promised a chess champion within ten years in 1958, and by the 1973 Lighthill report AI was seen to have failed its promises. Overpromising brings funding in quickly, but when results fall short the funding is cut and the whole field suffers, including the good work.

   </details>

## Before moving on
<!-- bite: aa8f8b2a-c916-4604-9c28-985dbf6fcc8d -->

You're done when you can say what Turing gave AI in 1936 and in 1950, put 1936, 1943, 1950, 1956, 1958, 1966, 1969 and 1973 in order with what happened, and explain why the first AI winter came.

Recap: Turing's 1936 machine showed what a computer could do; his 1950 paper asked whether it could think and gave the Turing test. Dartmouth named the field in 1956. The first programs searched (Logic Theorist, Samuel's checkers, GPS) or learned (the perceptron). Promises outran results, and the ALPAC report, *Perceptrons* and the Lighthill report led to the first AI winter, about 1974 to 1980.

**Next:** [[artificial-intelligence/01-foundations/06-history-of-ai-2|History of AI 2: From Expert Systems to Deep Learning]]. Search on its own had hit combinatorial explosion. The way out in the 1980s was to give programs knowledge: the rules a human expert uses.

## Related
<!-- bite: 77582503-9538-40a3-a732-37483e872f7e -->

- [[machine-learning/08-deep-learning/04-neural-network-fundamentals-1|Neural Network Fundamentals 1]]: the perceptron and what came after it.
- [[artificial-intelligence/04-adversarial-search/01-games-as-search|Games as Search]]: the look-ahead game playing Samuel started.

## About this lesson
<!-- bite: 2270f54e-6eb5-453d-9ce6-796c5fdfeb2d -->

**Level:** introductory, no maths. Lesson 5 of section 01 (foundations), part 1 of 2 on the history of AI. It covers Turing's machine and his 1950 paper, the Dartmouth conference, the first search programs and the perceptron, and the crashes that led to the first AI winter.

**Source:** University of Lagos SSG 518 Module 1 slides, *Introduction/History* (Turing test, Dartmouth, the early period, and the funding stages for machine translation and neural networks), told in full from Turing onwards at the author's request (2026-12-01). Two dates are corrected from the slides: *Perceptrons* was published in 1969, not in the 1950s or 60s; and the 1966 US funding cut followed the ALPAC report. Turing's 1936 machine, Bletchley Park, the Logic Theorist, Samuel's checkers program, the General Problem Solver, Rosenblatt's perceptron and Simon and Newell's 1958 chess prediction are added from the standard history of the field.
