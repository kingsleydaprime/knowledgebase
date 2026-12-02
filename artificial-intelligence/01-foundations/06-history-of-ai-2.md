---
id: b8be6e19-e3a0-458a-af51-25f64ccbacc9
---

# History of AI 2: From Expert Systems to Deep Learning

From 1980 to today, each new kind of AI came along because the one before it hit a wall.

## Before you start
<!-- bite: 0020c130-96e8-41f8-b1bc-bb0c01575a71 -->

Read [[artificial-intelligence/01-foundations/05-history-of-ai-1|History of AI 1]] first. You need its ending: by 1974 search on its own had run into combinatorial explosion, and AI was in its first winter.

After this lesson you will be able to:

1. explain what an expert system is, why it got AI out of the first winter, and why it led to the second;
2. put the main events from 1980 to today in order, with what happened at each;
3. say for each new era which weakness of the old one it fixed;
4. name the course's four periods of AI and what each was known for.

## What this lesson covers
<!-- bite: d0427ac6-9a53-4cae-ad98-964bfe9a9473 -->

The first lesson ended with a field in trouble. Search was a good idea, but on real problems there were far too many possibilities to try.

This lesson follows the three ways out that AI tried, one after another. Each one worked for a while, hit its own wall, and was overtaken by the next. That's the pattern to watch for: **a new method appears because an old one stopped being enough.**

## Think of it like this
<!-- bite: 504f8244-b566-478a-8694-193b89edf4b2 -->

Think of learning to cook jollof. First you try every mix of ingredients until one tastes right: that's search, and it takes forever. Then you ask your mum for her recipe and follow it exactly: that's an expert system, fast, but stuck the day an ingredient is missing. Finally you cook it a hundred times and learn the taste yourself: that's learning from data, and it's how most AI works today.

**Where the analogy stops working.** You don't forget the recipe when you start cooking by taste. AI doesn't either: modern systems still use search and still use rules alongside what they learn.

## Seeing the story
<!-- bite: 6af530bf-40c4-4bed-a53f-46100fef2b03 -->

Here are the years from 1980 to today on one line. The shaded band is the second AI winter.

![A timeline of AI from 1978 to 2024: the expert-systems boom 1980, backpropagation training deep nets 1986, a shaded band for the second AI winter from 1987 to 1993, Deep Blue beating Kasparov 1997, deep learning winning ImageNet 2012, AlphaGo beating Lee Sedol 2016, the transformer 2017 and ChatGPT 2022.](../images/ai-history-2.svg)

## The way out of the first winter: knowledge
<!-- bite: b135e566-2302-419a-8746-71f085ac4d13 -->

Search failed on real problems because it knew nothing: it tried every possibility blindly. So researchers in the 1970s asked a different question: what if the program knew what an expert knows?

An **expert system** stores a human expert's knowledge as many rules of the form "if this, then that", and applies them to a new case. **MYCIN**, built at Stanford University in the 1970s, used about 600 rules to suggest which bacteria were causing a blood infection, and how to treat it. In tests its advice was as good as many doctors'.

This is the course's **symbolic period, the 1970s**: the first expert systems, and the use of knowledge.

## The 1980s boom
<!-- bite: 0a221f93-f5fa-420f-9a06-5284bc7ff153 -->

Expert systems could be sold, so money came back. This is the course's **commercial period, the 1980s**: a boom in rule bases and knowledge bases.

1. **XCON (1980).** The computer company DEC used an expert system to work out exactly which parts each customer's computer order needed. It saved the company tens of millions of dollars a year.
2. **Big national projects.** In 1982 Japan launched its *Fifth Generation* project to build intelligent computers, and Britain and the US answered with programmes of their own.

By the mid-1980s, many large companies had an AI department, and new firms sold special computers made just for running AI programs.

## The wall: why expert systems failed
<!-- bite: f0b673c8-243f-4d44-9a68-682672dbbb87 -->

Expert systems had three problems that grew with every rule added:

1. **They were brittle.** Outside the cases their rules covered, they gave nonsense, with no sense that they had left their area.
2. **Getting the knowledge in was slow.** Every rule had to be pulled out of an expert's head by interview and typed in by hand. This is called the **knowledge acquisition bottleneck**.
3. **They couldn't learn.** When the world changed, a person had to rewrite the rules.

From about 1987 the market for AI computers collapsed, the big national projects fell short of their goals, and funding dried up again. This **second AI winter** lasted until the early 1990s.

## Neural nets come back
<!-- bite: 96e676cf-562c-4365-a814-8fdd8e181c06 -->

The fix for "can't learn" was already waiting. In History of AI 1, the 1969 book *Perceptrons* showed that a single layer of neurons can't learn some simple patterns, and nobody knew how to train more layers.

In **1986**, David Rumelhart, Geoffrey Hinton and Ronald Williams showed how: **backpropagation**, a way to work out how much each connection in a many-layered network is to blame for an error, and adjust it. The limit *Perceptrons* had found was gone, and neural-network research grew massively.

This is the old-to-new pattern again. The perceptron hit a wall; backpropagation is what got past it.

## The 1990s: learning from data
<!-- bite: 0867fed7-bb97-4313-b80a-db4f7ca1171c -->

In the 1990s AI settled down. Instead of big promises, it built real systems backed by theory and tested with evidence. The course calls this the **1990s and the new millennium**: data mining, genetic algorithms, fuzzy logic, agents, neural nets and autonomous systems, used for things like reading traffic, medical diagnosis and controlling power plants.

The big change was where the rules came from. An expert system's rules were **written by people**. A learning system's rules are **found in data**. With more and more data stored on computers, learning kept getting better while hand-written rules stayed the same.

## 1997: Deep Blue, a win for search
<!-- bite: 927ac1c0-b362-4d13-b145-1d73af14cfb9 -->

In 1958 Simon and Newell had predicted a computer chess champion within ten years. It took forty.

In May 1997 IBM's **Deep Blue** beat the world chess champion **Garry Kasparov** over a six-game match. Deep Blue didn't learn chess the way a person does. It **searched**: on special hardware it looked at about 200 million positions a second, using the minimax method with alpha-beta pruning and a hand-built evaluation of each position.

Those are exactly the methods in section 04 of this subject, [[artificial-intelligence/04-adversarial-search/02-minimax-1|Minimax]] and [[artificial-intelligence/04-adversarial-search/05-alpha-beta-pruning-1|alpha-beta pruning]]. Search hadn't failed after all; it needed far faster computers and a smart way to skip branches.

## 2012: deep learning takes over
<!-- bite: 4ae62ce8-4283-4821-820c-8c324fbd9759 -->

By 2010 three things had come together: huge collections of labelled data, graphics cards (GPUs) fast enough to train big networks, and better ways to train networks with many layers. Networks with many layers are called **deep learning**.

In 2012 a deep network called **AlexNet** entered **ImageNet**, a contest to name the objects in over a million photos. It won by a huge margin over every method built on hand-made rules. Within a few years, deep learning had taken over image recognition, speech recognition and translation, the same translation that had been cut off in 1966.

## 2016 to today: search and learning together
<!-- bite: cb8adde5-b420-4775-9b3b-f1fe73579184 -->

1. **2016: AlphaGo.** Go has far more possible games than chess, too many for Deep Blue-style search. Google DeepMind's AlphaGo beat the champion **Lee Sedol** 4–1 by joining the two families: deep networks learned which moves looked good, and search looked ahead from them.
2. **2017: the transformer.** A new design of network that reads a whole sentence at once. It's the "T" in GPT.
3. **2022: ChatGPT.** A chat program built on a large transformer, trained on a huge amount of text. Many people say it does well at Turing's imitation game, the question this history started with in 1950.

## The pattern: each era fixed the last one's wall
<!-- bite: 2d1b6b24-64c5-48b1-9637-5fddfe86a3a2 -->

Put the two lessons side by side and the same thing happens again and again:

1. **Search** (1950s–60s) solved small puzzles, but **combinatorial explosion** stopped it on real problems.
2. **Expert systems** (1970s–80s) added knowledge to beat the explosion, but were **brittle and couldn't learn**.
3. **Learning from data** (1990s) let programs find their own rules, and **backpropagation** fixed the old perceptron's limit.
4. **Deep learning** (2012 on) used big data and GPUs to learn what hand-written rules never could.
5. **Search plus learning** (AlphaGo) showed the old methods weren't thrown away: they were joined to the new ones.

That's also the order this subject and the [[machine-learning/index|Machine Learning]] subject teach things in: the old method first, then the one that fixed it.

## The course's four periods
<!-- bite: 4ee895e8-b797-4a31-9a9f-8feaf37946ec -->

The SSG 518 slides divide the history into four periods. Learn these names, because they're asked for directly:

1. **The early period, 1950s and 60s.** Game playing by brute force (calculate your way out), theorem proving by manipulating symbols, and the first biological models: neural nets.
2. **The symbolic period, 1970s.** The first expert systems: programs built from a human expert's knowledge.
3. **The commercial period, 1980s.** A boom in rule-based and knowledge-based systems sold to businesses.
4. **The 1990s and the new millennium.** Real-world applications backed by better theory and evidence: data mining, genetic algorithms, fuzzy logic, agents, neural nets and autonomous systems. From 2012, deep learning took over much of the field.

## Terms used in this lesson
<!-- bite: 0233744c-4332-4fa9-b403-341a89c129c8 -->

1. **Expert system**: This is a program that stores a human expert's knowledge as "if this, then that" rules and applies them to new cases, such as MYCIN suggesting a treatment from a patient's test results.
2. **Knowledge acquisition bottleneck**: This is the slow, costly work of getting an expert's knowledge out of their head and into rules, one interview at a time. It's a main reason expert systems stalled.
3. **Backpropagation**: This is the 1986 method for training a neural network with many layers, by working out how much each connection is to blame for an error and adjusting it.
4. **Deep learning**: This is machine learning with neural networks of many layers, trained on large amounts of data, usually on GPUs. It took over much of AI from 2012.

## Common pitfalls and traps
<!-- bite: b9ef1e88-0579-4027-8271-4993e0df507c -->

- **Thinking Deep Blue learned to play chess.** It searched, with minimax and alpha-beta on special hardware, and a hand-built evaluation of positions. AlphaGo, nineteen years later, is the one that learned.
- **Thinking each new era threw the old one away.** Search is inside AlphaGo, and rules still sit beside learned models in many real systems.
- **Mixing up the two winters.** The first, about 1974 to 1980, followed the failure of search-based promises. The second, about 1987 to the early 1990s, followed the collapse of the expert-systems market.

## Check your understanding
<!-- bite: b159dc5d-407b-4fb6-9614-3887eac86885 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d65de893" -->
   Why did expert systems get AI out of its first winter?

   - [ ] They searched faster than earlier programs
   - [x] They gave programs an expert's knowledge, so they didn't have to try every possibility blindly
   - [ ] They learned their own rules from data
   - [ ] They passed the Turing test

   <details><summary>Answer</summary>

   Knowledge cut down the search. Blind search had failed because of combinatorial explosion; an expert's rules point straight at the likely answers. Learning rules from data came later.

   </details>

2. <!-- q: mcq id="c1b12fcd" -->
   Which of these were problems with expert systems that helped cause the second AI winter? (choose all that apply)

   - [x] They gave nonsense outside the cases their rules covered
   - [x] Getting an expert's knowledge into rules was slow and costly
   - [x] They couldn't learn when the world changed
   - [ ] They needed GPUs to run

   <details><summary>Answer</summary>

   Brittleness, the knowledge acquisition bottleneck, and no learning. GPUs only became important for deep learning around 2010.

   </details>

3. <!-- q: exact id="c83ec28b" answer="1986" -->
   In what year did Rumelhart, Hinton and Williams show how backpropagation trains networks with many layers?

   <details><summary>Answer</summary>

   1986. It got past the limit the 1969 book *Perceptrons* had found in single-layer networks.

   </details>

4. <!-- q: mcq id="9cccea1f" -->
   In 1997 Deep Blue beat Garry Kasparov at chess. Which methods from this subject did it mainly use?

   - [ ] A deep neural network trained on millions of games
   - [ ] An expert system of chess rules typed in by grandmasters
   - [x] Minimax search with alpha-beta pruning, on very fast hardware
   - [ ] A genetic algorithm that evolved its moves

   <details><summary>Answer</summary>

   Minimax with alpha-beta pruning and a hand-built evaluation function, looking at about 200 million positions a second. Section 04 teaches both methods.

   </details>

5. <!-- q: gap id="62b25795" answers="symbolic;commercial" -->
   The course's four periods are the early period (1950s and 60s), the ___ period (1970s), the ___ period (1980s), and the 1990s and the new millennium.

   <details><summary>Answer</summary>

   Symbolic, then commercial. The symbolic period brought the first expert systems; the commercial period was the boom in selling rule-based systems to businesses.

   </details>

6. <!-- q: open id="7692e14d" -->
   Pick one new kind of AI from this lesson and explain which weakness of an older kind it was invented to fix.

   <details><summary>Answer</summary>

   Any one works. For example: expert systems were invented because blind search was stopped by combinatorial explosion, so knowledge was used to cut the search down. Or: learning from data came because expert systems were brittle and couldn't learn, so programs found their own rules in data. Or: backpropagation was invented because a single-layer perceptron couldn't learn some simple patterns, and it trains networks with many layers.

   </details>

## Before moving on
<!-- bite: f8c34158-f507-4d7a-8bc9-66f95265f7c6 -->

You're done when you can put 1980, 1986, 1997, 2012, 2016, 2017 and 2022 in order with what happened, say why each new era came, and name the course's four periods.

Recap: expert systems used human knowledge to beat combinatorial explosion and brought the 1980s boom, but they were brittle and couldn't learn, which led to the second winter from about 1987. Backpropagation (1986) brought neural nets back, the 1990s moved to learning from data, Deep Blue won at chess by search in 1997, deep learning took over from 2012, and AlphaGo (2016) joined search and learning. Each era came because the one before it hit a wall.

**Next:** [[artificial-intelligence/01-foundations/07-agents-and-environments|Agents and Environments]]. Every system in this history, from the Logic Theorist to AlphaGo, is something that senses its world and acts in it. The next lesson makes that idea precise: what an agent is made of, and the kinds of world it can live in.

## Related
<!-- bite: 97bfc2c5-f89d-46ba-8beb-a9618b3b85b0 -->

- [[artificial-intelligence/04-adversarial-search/01-games-as-search|Games as Search]]: the search behind Deep Blue.
- [[machine-learning/index|Machine Learning]]: learning from data, from the perceptron to transformers.
- [[ai-engineering/index|AI Engineering]]: building products on today's large language models.

## About this lesson
<!-- bite: e9f8abf7-ff3f-42b8-89ce-9a83c181242a -->

**Level:** introductory, no maths. Lesson 6 of section 01 (foundations), part 2 of 2 on the history of AI. It covers expert systems and the 1980s boom, the second AI winter, backpropagation, learning from data, Deep Blue, deep learning, AlphaGo, the transformer and ChatGPT, and the course's four periods.

**Source:** University of Lagos SSG 518 Module 1 slides, *Introduction/History* (the four periods, early expert systems, the commercial boom, and the 1986 rediscovery of neural-net training), told in full at the author's request (2026-12-01). MYCIN, XCON, the Fifth Generation project, the second AI winter, Deep Blue, ImageNet and AlexNet, AlphaGo, the transformer and ChatGPT are added from the standard history of the field to bring it up to date.
