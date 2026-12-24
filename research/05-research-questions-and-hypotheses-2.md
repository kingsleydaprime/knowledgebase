---
id: 81617fd7-c96b-4138-9de3-d3bc1c9ef622
---

# Research Questions and Hypotheses 2: Variables, Falsifiable Hypotheses and a Dated Plan

**A prediction only counts if you write it down and date it before the data comes in.**

## Before you start
<!-- bite: 7d4fceec-a07c-4e0c-954a-70b65627c696 -->

Read [[research/04-research-questions-and-hypotheses-1|Research Questions and Hypotheses 1: Turning Fuzzy Words into Measurements]] first, and have the metrics it wrote into `plan.md`: for the weather study, the hit rate and the average error, with every threshold, time and unit chosen exactly. This part names the variables behind those metrics, hunts their confounds, and writes the hypothesis.

After this lesson you will be able to:

1. name the independent, dependent, controlled and confounding variables in a study, and hunt confounds;
2. tell descriptive, comparative and causal questions apart, and say what each needs;
3. write a hypothesis that could be proved wrong, with its null hypothesis;
4. write your plan down, dated, before you collect any data.

## What a hypothesis is
<!-- bite: 204e85ee-4a79-4ef5-a471-eab362eb1fdb -->

**A hypothesis is the answer you predict before you look, stated so the data could prove it wrong.** "The apps are quite good" can never lose, so it can teach you nothing; "each app is right about tomorrow's rain more often than guessing that tomorrow will be like today" loses if an app falls behind that guess over four weeks. Its partner, the null hypothesis, is the boring default you test against. This part writes that pair, dated.

## Where we stopped
<!-- bite: 246c3bc6-4cca-4fca-b6e2-7c5df2727fb0 -->

Part 1 ended with metrics chosen exactly and written into `plan.md`: "accurate" split into a rain hit rate (50% counts as "said rain", 1 mm counts as "it rained") and a temperature average error, each worked on one week. No variables are named yet and no hypothesis is written. Now you name what changes, what you measure, what could fool you, and what you predict.

## The four kinds of variable
<!-- bite: d55045b7-ccaf-48ab-ae94-07c2676865f3 -->

Every study is "change one thing, measure another, keep the rest the same". Those things have names:

![The four kinds of variable in the weather study. The independent variable, which app, is what you change; an arrow runs from it to the dependent variable, the rain hit rate and temperature error, which is what you measure. Below, the controlled variables are held the same for every app: the same time of reading, the same location setting, the same rain gauge. Above, a confound sneaks in with a dashed arrow: if you read app A at 6 pm but app B at 10 pm, app B has seen four more hours of weather, and that, not the app, could be why it scores better](images/rs-variables.svg)

1. The **independent variable** is what you change: which app.
2. The **dependent variable** is what you measure: hit rate and average error.
3. The **controlled variables** are what you keep the same for every app: the reading time, the location, the gauge.
4. A **confounding variable** (a confound) is something that changes *along with* the independent variable, so it could be the real cause of any difference.

## Hunting confounds
<!-- bite: 20f0899d-f566-4155-9a64-bfce08c5f371 -->

Confounds are how honest studies give wrong answers, so hunt for them before you collect anything. For each one, ask: *does this differ between the things I'm comparing?* In the weather study:

1. **Reading time.** Read app A at 6 pm and app B at 10 pm, and app B has seen four more hours of weather. Fix: read all three within the same few minutes.
2. **Location.** If one app is set to "Lagos" and another uses your phone's GPS in Yaba, they're forecasting different places. Fix: set the same location in all three.
3. **Different weeks.** Test app A in week 1 and app B in week 3, and the weather itself differs. Fix: test all three on the same days.
4. **Where the gauge is.** A gauge under a tree catches less rain than one in the open, but that affects every app equally, so it's a measurement problem rather than a confound. Note it anyway; [[research/06-methodology-and-experiment-design-1|Methodology and Experiment Design 1: Changing Only What You Test]] deals with it.

Finding confounds is the heart of [[research/06-methodology-and-experiment-design-1|experiment design]], the next lesson.

## Three kinds of question
<!-- bite: 4975b584-5d01-49ad-8528-f62a1677d28f -->

The *kind* of question decides how much work it takes to answer. From easiest to hardest:

1. **Descriptive**: what, how much, how often? *"How often is each app right about tomorrow's rain?"* You measure carefully, and that's it.
2. **Comparative**: does A differ from B? *"Is app B right more often than app A?"* You need a fair comparison, and later some statistics.
3. **Causal**: does A *cause* B? *"Do apps that use a local weather service forecast better* because *of the local data?"* Much harder: you'd have to rule out every other difference between the apps, and you can't change where an app gets its data.

The weather study is descriptive and comparative. It can't claim causes, and an honest paper says so. Claiming a cause when you've only seen two things go together is one of the oldest mistakes in research; [[data-science/07-causal-inference-and-econometrics|causal inference]] is the field that tackles cause properly.

## A hypothesis that could be wrong
<!-- bite: 334a0895-d29e-49e2-be64-50c786bb205c -->

A real hypothesis makes a specific prediction that some result could prove **wrong**. This is called being **falsifiable**, an idea from the philosopher Karl Popper: a claim is scientific only if you can say what result would disprove it.

Compare two hypotheses for the weather study:

1. *"The apps are quite good."* What result would prove that wrong? None. It's unfalsifiable.
2. *"Each app is right about tomorrow's rain more often than simply guessing that tomorrow will be like today."* Run four weeks and count. If an app loses to the guess, the hypothesis is wrong.

The second one also has a reason behind it, which every hypothesis should: forecasting tools are built to beat that guess, so an app that can't is failing at its job. Your literature review is where a reason like this comes from.

## The null and the alternative
<!-- bite: b312dc1a-ceec-45aa-847b-ca3d43a309ec -->

Formally, a hypothesis comes as a pair:

1. The **null hypothesis**, written H₀, is the boring default: there's no effect. *"The app is right no more often than 'tomorrow will be like today'."*
2. The **alternative hypothesis**, written H₁, is what you suspect: there is an effect. *"The app is right more often."*

You collect data to see whether it lets you **reject the null**. You never *prove* H₁; you show that the null doesn't fit the data well. And if you can't reject the null, that doesn't prove there's no effect: four weeks may just be too short to tell. [[research/08-analyzing-and-interpreting-results-1|Analysing results]] shows how to decide.

In the week you scored, the guess would have been right on only 2 days, against the app's 5. One week proves nothing, but it shows what the full study will count.

## Exploring or confirming
<!-- bite: 213b4d11-06c6-4b56-8fb3-91b78849b7b9 -->

Not all good research tests a hypothesis:

1. **Exploratory** research maps unknown ground: *"what patterns show up in this data?"* Its output is new questions and hypotheses. That's legitimate.
2. **Confirmatory** research tests a hypothesis you stated beforehand.
3. **Engineering** research asks *"can we build something that does X, and how well?"* The build and its measurements are the answer.

The dishonest move is exploring, finding something, and then writing the paper as though you'd predicted it. That's called **HARKing** (hypothesising after the results are known), and it makes chance findings look like confirmed ones.

## Write it down first
<!-- bite: f96afb5c-140c-44ba-98a1-24c5af91fc17 -->

The cure for HARKing is simple: **write your question, hypothesis and metrics down, with a date, before you collect any data.** Doing this publicly is called **pre-registration**, and many fields now expect it. The Open Science Framework (osf.io) lets anyone register a plan for free.

For your study, a dated file is enough to start. If you keep your study in git, commit it, and the commit records the date for you. Later, anything you report that wasn't in the plan gets labelled honestly as exploratory.

## A good question, checked
<!-- bite: 80d9f381-4b0d-488f-bb55-68a56751634d -->

Before you move on, run your question through five checks:

1. **Specific**: one clear thing, not a bundle.
2. **Measurable**: every fuzzy word has a metric, written down exactly.
3. **Answerable in scope**: it still passes FINER's *feasible*.
4. **Connected to the gap**: answering it fills the gap your literature review named.
5. **Honest about its type**: descriptive, comparative or causal; exploratory or confirmatory.

## Step 2: name your variables and hunt confounds
<!-- bite: 725275cb-70e9-4d85-a079-ba43108b99c3 -->

In `plan.md`, under a heading **Variables**, write your independent variable, your dependent variables, and your controls. Then list **at least three possible confounds**, and next to each, how you'll stop it (keep it the same, test everything on the same days, and so on).

## Step 3: write your questions and hypothesis
<!-- bite: 1a19e674-c0c4-47d0-838e-38b2c439a888 -->

Under **Questions**, write one descriptive question and one comparative question. Label each with its kind.

Under **Hypothesis**, write H₀ and H₁ as a pair, then one line saying where your prediction comes from (a paper, a reason, a pattern you noticed). Then write the result that would prove H₁ wrong. If you can't write that result, the hypothesis isn't falsifiable yet; sharpen it.

If your study is exploratory, write *"Exploratory: no hypothesis"* instead, and say what you hope to find out.

## Step 4: date it before you collect
<!-- bite: 09d12db2-98a5-48bf-9bda-b97a147ed6b8 -->

Put today's date at the top of `plan.md`. If your study folder is a git repository, commit the file. Don't collect a single data point until this is done.

## Your project so far
<!-- bite: 30cda468-9250-40bd-b4ea-722d73ea2e75 -->

```text
my-study/
├── journal.md
├── reading-log.md
├── lit-review.md
└── plan.md          ← dated: question, metrics, variables, confounds, H₀ and H₁
```

**Done when** `plan.md` is dated, every fuzzy word in your question has an exact metric, you've named your variables and at least three confounds with a fix for each, and your hypothesis pair comes with the result that would prove it wrong (or the plan says plainly that the study is exploratory).

## Terms used in this lesson
<!-- bite: 0c67856a-3baa-46e6-96dd-a6f1b4403b9c -->

1. A **hypothesis** is a predicted answer, written before you look, that the data could prove wrong.

2. The **independent variable** is what you change, the **dependent variable** is what you measure, **controlled variables** are what you keep the same, and a **confound** changes along with the independent variable and could be the real cause.

3. A claim is **falsifiable** when some result could prove it wrong.

4. The **null hypothesis** (H₀) says there's no effect; the **alternative hypothesis** (H₁) says there is one.

5. **HARKing** is presenting a finding as if you'd predicted it, after seeing the results; **pre-registration** prevents it by recording the plan first.

## Common pitfalls and traps
<!-- bite: 9d94463b-0a8e-422c-88ec-724418ae42bc -->

1. **Comparing under different conditions.** Different times, places or weeks for each thing you compare, and the comparison means nothing.

2. **An unfalsifiable hypothesis.** "Works well" can't lose, so it can't tell you anything.

3. **Claiming a cause from a comparison.** Seeing that two things go together isn't proof that one causes the other.

4. **Deciding the hypothesis after the data.** Write it down and date it first.

## Check your understanding
<!-- bite: 3d726af4-915f-4438-b746-0c0ec9f31304 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8d2f6b41" -->
   A farmer compares two fertilisers. Fertiliser A goes on her plot by the stream; fertiliser B goes on her plot on the dry hillside. A's maize grows taller. Why can't she say A is the better fertiliser?

   - [ ] Maize height is not a dependent variable
   - [x] Where the plot is changes along with the fertiliser, so the water by the stream could be the real cause
   - [ ] She should have used three fertilisers
   - [ ] Fertiliser is a controlled variable

   <details><summary>Answer</summary>

   Location is a confound: it changes along with the fertiliser. The fix is to use both fertilisers on similar land, for example on alternating strips across both plots.

   </details>

2. <!-- q: mcq id="41c9e7a6" -->
   Which hypothesis is falsifiable?

   - [ ] "Our new solar charger performs well."
   - [ ] "Students may sometimes learn better with videos."
   - [x] "Our charger fills a 10,000 mAh power bank in under 6 hours of Lagos sunshine."
   - [ ] "Good teachers make a difference."

   <details><summary>Answer</summary>

   The third: it names a number, and a charge that takes 7 hours would prove it wrong. The others have no result that could count against them.

   </details>

3. <!-- q: mcq id="f6a2b083" -->
   A researcher tests whether a new phone keyboard lets people type faster than the old one. What is the null hypothesis?

   - [ ] The new keyboard is faster
   - [x] People type no faster on the new keyboard than on the old one
   - [ ] The old keyboard is faster
   - [ ] Typing speed can't be measured

   <details><summary>Answer</summary>

   The null is the "no effect" default: no difference in speed. The study then asks whether the data let you reject it.

   </details>

4. <!-- q: mcq id="9e5c1d72" -->
   "Do danfo buses that use a mobile-money payment system cause fewer fare arguments, because the money doesn't change hands?" What kind of question is this?

   - [ ] Descriptive
   - [ ] Comparative
   - [x] Causal
   - [ ] Exploratory

   <details><summary>Answer</summary>

   Causal: it asks whether the payment system *causes* the change, and why. Comparing buses with and without it would only show whether the two go together; other differences between the buses (routes, conductors) could explain it.

   </details>

5. <!-- q: open id="b2d07e94" -->
   Take the question "Is pidgin radio more popular than English radio in Port Harcourt?" Turn "popular" into one exact metric, name the independent and dependent variables, and give one confound with its fix.

   <details><summary>Answer</summary>

   For example: "popular" becomes the share of a random sample of 200 adults who say they listened to a station in the past week. The independent variable is the station's language (pidgin or English); the dependent variable is that share. A confound: if you survey only near a university, you'll get younger, more English-schooled listeners; fix it by sampling markets, parks and offices across the city in the same week.

   </details>

## Before moving on
<!-- bite: d4f02483-207e-45ac-a1ee-673fda66101d -->

You're done when you can name the four kinds of variable, spot a confound with its fix, say whether a question is descriptive, comparative or causal, write a falsifiable hypothesis with its null, and your dated `plan.md` exists.

Recap: change one thing, measure another, keep the rest the same, and hunt the confounds that could fool you. A hypothesis could be wrong or it teaches nothing; write the null and the alternative as a pair, and write the plan down, dated, before you collect anything.

**Next:** [[research/06-methodology-and-experiment-design-1|Methodology and Experiment Design 1: Changing Only What You Test]], where your plan becomes a fair test.

## Related
<!-- bite: 1c6e1f04-45a9-48e5-80ae-28e217584641 -->

- [[research/04-research-questions-and-hypotheses-1|Research Questions and Hypotheses 1: Turning Fuzzy Words into Measurements]]: turning fuzzy words into exact metrics.
- [[research/03-finding-a-problem-and-literature-review|Finding a Problem and the Literature Review]]: where the question comes from.
- [[research/06-methodology-and-experiment-design-1|Methodology and Experiment Design 1: Changing Only What You Test]]: how you answer it fairly.
- [[research/08-analyzing-and-interpreting-results-1|Analysing and Interpreting Results 1: Real or Luck — the Coin-Flip Test]]: H₀, H₁ and honest conclusions.
- [[data-science/07-causal-inference-and-econometrics|Causal Inference]]: when the question is about cause.

## About this lesson
<!-- bite: 0beecc39-a946-4d84-9038-3bd7e933bcae -->

**Level:** intermediate. Lesson 05 of the research subject, part A (doing the research). Part 2 of 2 on research questions and hypotheses. It covers the four kinds of variable and hunting confounds, descriptive, comparative and causal questions, falsifiability, the null and alternative hypotheses, exploratory versus confirmatory work, and pre-registration. It moves the running study forward to a dated `plan.md`: question, metrics, variables, confounds and hypothesis pair.

**Source:** *The Craft of Research* (Booth, Colomb and Williams), Popper's falsifiability, and standard forecast-verification practice (hit rate, mean absolute error, the persistence forecast "tomorrow will be like today"). Rewritten to the course standard, as a hands-on lesson, on 2026-11-26; the variables picture comes from `scripts/diagrams/research.py`.
