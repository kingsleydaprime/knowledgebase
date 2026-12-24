---
id: ee065a7a-e5ea-4c16-b04d-7dfec371413b
---

# Research Questions and Hypotheses 1: Turning Fuzzy Words into Measurements

**Fuzzy words like "good" and "accurate" have to become measurements before a study can start.**

## Before you start
<!-- bite: 39eb8dbf-3272-491e-b881-57ae3a9af050 -->

Read [[research/03-finding-a-problem-and-literature-review|Finding a Problem and the Literature Review]] first, and have your scoped question, its FINER check and your `lit-review.md` from its steps. This part sharpens that question until every fuzzy word in it points at a measurement.

After this lesson you will be able to:

1. turn a topic into a question, and a question into a hypothesis you could test;
2. turn every fuzzy word in a question into something you can measure, with the exact metric written down;
3. score a week by hand for rain (hit rate) and for temperature (average error), and say why each number in a metric is a choice.

## What a research question is
<!-- bite: fc8c0338-896d-431e-88e9-ced7f2a987ce -->

Your question from the last lesson is scoped, but it isn't sharp yet. "How accurate are three free weather apps for Lagos?" still hides a problem: **what does "accurate" mean?** Two people could run that study and measure completely different things.

A **research question** is sharp when every word in it points at something you can measure, so you know what data to collect and when you're done. A **hypothesis** goes one step further: it's the answer you *predict*, written down before you look, in a form the data could show is wrong.

## Where we stopped
<!-- bite: 0d2efdfc-0211-45ee-b5a8-43ffce52ccf9 -->

You have a question that passes FINER and the "so what?" test, and a one-page literature review that ends in a gap. For the weather study, that's: *how accurate are three free weather apps for next-day rain and temperature in Lagos, over four weeks?* Now you'll make it precise enough to test.

## Think of it like this
<!-- bite: 53002fdc-dc7f-4151-9d59-ba88696dec4f -->

"Are dogs smart?" is a **wish**, not a question you can answer. You can't tell when you're done, and you don't know what to count. Now grind it down: *"Can my dog learn to sit in fewer tries than my cat?"*

Look what the sharp version gives you for free:

1. **What to count**: the number of tries to learn "sit".
2. **What to change**: dog or cat.
3. **When you're done**: when you've counted tries for both.
4. **A clear answer**: either the dog took fewer tries, or it didn't.

**Where the analogy stops working.** "Fewer tries" is easy to count. In real research, deciding *what* to count is the hard part, and two sensible choices can give opposite answers.

## From topic to hypothesis
<!-- bite: 9f6185fb-80ea-4072-bf41-e3ba57c82530 -->

That grind has three stages, and each one is narrower than the last:

![The funnel from topic to hypothesis, using the weather study. Top, widest: the topic, weather apps in Lagos, which is a direction, not something you can answer. Middle: the question, how often is each free app right about tomorrow's rain, over four weeks of rainy season, which you can answer. Bottom, narrowest: the hypothesis, each app is right about rain more often than simply guessing tomorrow will be like today, a predicted answer that could turn out false](images/rs-question-funnel.svg)

1. A **topic** is a direction. You can't finish it.
2. A **question** is something specific you can answer.
3. A **hypothesis** is the answer you predict, and it could turn out wrong.

Every study needs the question. Not every study needs a hypothesis, as you'll see near the end. Beginners often stop at the topic and call it a plan.

## Turning fuzzy words into measurements
<!-- bite: ee5fa233-8854-43fd-9977-5a09b2105a62 -->

To sharpen a question, find every fuzzy word in it and turn it into a measurement. This is called **operationalising**. A word you can't measure means you haven't got a research question yet.

In the weather study the fuzzy word is "accurate", and it splits into two measurements, one for rain and one for temperature:

1. **Rain:** each evening at 8 pm, write down each app's chance of rain for tomorrow. Count it as "the app said rain" if the chance is 50% or more. Count it as "it rained" if your gauge catches 1 mm or more. The app is **right** on a day when the two agree.
2. **Temperature:** write down each app's forecast high for tomorrow, then the high you actually measure. The day's **error** is the gap between them, whichever way it's wrong.

Each of these is a **metric**: a named number that stands for the fuzzy word.

## Scoring a week for rain
<!-- bite: b54c4fce-ebeb-4d51-956d-ad4c0a209866 -->

Here's one week of one app, scored for rain:

![One week of the weather study, scored for rain. For each day, Monday to Sunday, the top row shows whether the app said rain (its chance of rain was 50 percent or more) and the second row whether the rain gauge caught 1 millimetre or more. The app was right on Monday, Wednesday, Thursday, Saturday and Sunday, five days out of seven, a hit rate of 71 percent. On Tuesday it said rain and none fell, a false alarm; on Friday it said dry and rain fell, a missed rain](images/rs-rain-week.svg)

The app was right on five of the seven days.

## The hit rate
<!-- bite: 5a989260-9cef-4c78-b156-7bec99ca2b64 -->

The **hit rate** is the share of days a forecast got right:

$$\text{hit rate} = \frac{\text{days right}}{\text{days counted}} = \frac{5}{7} \approx 71\%$$

The two wrong days are wrong in different ways. Tuesday was a **false alarm**: it said rain and none came. Friday was a **missed rain**: it said dry and you got soaked. You'll want to count those separately later, because a farmer and a trader may care about different ones.

## Scoring a week for temperature
<!-- bite: ed0301d1-a686-459a-adb3-7b7af1e4d589 -->

Now the same week, for the daily high:

![The same week scored for temperature. For each day the blue dot is the app's forecast high and the orange dot is the measured high, in degrees Celsius, on a scale from 27 to 34. The grey gap between them is that day's error, ignoring which way it was wrong: 2, 0, 2, 0, 1, 1 and 1 degrees. Their average is 7 divided by 7, an average error of 1.0 degree](images/rs-temp-week.svg)

Each grey gap is one day's error: 2, 0, 2, 0, 1, 1 and 1 degrees.

## The average error
<!-- bite: 4c0c0b51-8a2e-496f-a5d1-2675074592dd -->

To turn the gaps into one number, ignore whether the app guessed too high or too low, add the gaps up, and divide by the number of days. That's the **average error** (its full name is the *mean absolute error*):

$$\text{average error} = \frac{|f_1 - a_1| + |f_2 - a_2| + \dots + |f_n - a_n|}{n} = \frac{2+0+2+0+1+1+1}{7} = 1.0\,^\circ\text{C}$$

Here $f$ is the forecast high, $a$ is the actual high, and $n$ is the number of days. The bars $|\;|$ mean "the size of the gap, ignoring its sign", so an app that's 2° too hot and an app that's 2° too cold are equally wrong.

## A metric is a choice
<!-- bite: 733becd1-d536-4ecb-b0ff-0fe902b577e0 -->

Every number in those metrics was a decision: 50% chance counts as "said rain", 1 mm counts as "it rained", 8 pm is when you read the apps. Change them and the answer can change. Set the rain line at 70% instead, and an app that often says "60% chance" suddenly looks like it never predicts rain.

One trap is worth seeing now. In the dry season, an app that *always* says "dry" would score a high hit rate without forecasting anything. That's why the weather study runs in the rainy season, and why [[research/06-methodology-and-experiment-design-1|Methodology and Experiment Design 1: Changing Only What You Test]] compares every app against a simple guess.

So: pick metrics that match what people actually care about, write them down exactly, and say why you chose them. Many weak papers are weak because "better" was never pinned to a number.

## Step 1: find and measure your fuzzy words
<!-- bite: a568f22d-2505-4d82-9c8e-8fd46a1168da -->

Write your question at the top of a new file, `plan.md`. Underline every fuzzy word: "accurate", "better", "fast", "reliable", "effective". For each one, write the exact metric that stands for it, including every number you had to choose (thresholds, times, units), and one line on why.

## Your project so far
<!-- bite: 53939001-a3ef-48b3-8214-8f07f7273ec1 -->

```text
my-study/
├── journal.md
├── reading-log.md
├── lit-review.md
└── plan.md          ← question at the top, every fuzzy word replaced by its exact metric and why
```

**Done when** every fuzzy word in your question has an exact metric in `plan.md`, including every number you had to choose (thresholds, times, units), with one line on why. Naming variables and writing the hypothesis are the next part.

## Terms used in this lesson
<!-- bite: 72635185-893d-451e-bea9-1d1abe48f401 -->

1. A **research question** is a specific question whose every word points at something you can measure.

2. **Operationalising** a word means turning it into an exact measurement, called a **metric**.

3. The **hit rate** is the share of days a forecast was right; the **average error** (mean absolute error) is the average size of the gap between forecast and actual.

## Common pitfalls and traps
<!-- bite: ab3e941c-afa7-40e4-8af3-39d93993f756 -->

1. **Stopping at the topic.** "I'm studying weather apps" isn't a plan.

2. **Leaving "better" unmeasured.** If you can't say what number would show it, you can't show it.

## Check your understanding
<!-- bite: 76eeefbb-fcf1-46b4-934f-a15676b9ad7a -->

Try each one before you open the answer.

1. <!-- q: mcq id="c3e8a170" -->
   A student wants to study "whether WhatsApp groups help students do better". Which version is the sharpest research question?

   - [ ] "Do WhatsApp groups help students?"
   - [ ] "How do students use WhatsApp?"
   - [x] "Do 300-level students in course study groups on WhatsApp score higher on the mid-semester test than those not in one?"
   - [ ] "Is social media good or bad for education?"

   <details><summary>Answer</summary>

   The third: it names who (300-level students), what changes (in a study group or not) and what's measured (the mid-semester test score). The others never say what to measure.

   </details>

2. <!-- q: gap id="5b91d4e2" answers="3;60" -->
   An app's rain forecast is checked for five days.

   | Day | App said rain? | Rain fell? |
   |---|---|---|
   | 1 | yes | yes |
   | 2 | no | yes |
   | 3 | no | no |
   | 4 | yes | no |
   | 5 | yes | yes |

   The app was right on ___ days, so its hit rate is ___ %.

   <details><summary>Answer</summary>

   Right on days 1, 3 and 5: 3 days. Hit rate = 3 ÷ 5 = 60%. Day 2 was a missed rain and day 4 a false alarm.

   </details>

3. <!-- q: gap id="e07a3c59" answers="1.5" -->
   An app forecast highs of 31, 30, 33 and 29 °C for four days. The measured highs were 30, 32, 33 and 26 °C. What is its average error, in °C?

   <details><summary>Answer</summary>

   The gaps, ignoring sign, are 1, 2, 0 and 3. Their sum is 6, and 6 ÷ 4 = 1.5 °C.

   </details>

## Before moving on
<!-- bite: a3747abf-257d-438c-8a65-fd261f381632 -->

You're done when you can turn a topic into a measurable question, turn every fuzzy word into an exact metric, score a week for rain and for temperature by hand, and say why each choice inside a metric is a choice worth writing down.

Recap: a topic is a direction, a question is answerable. Turn every fuzzy word into a metric, and remember each metric is a choice: change the thresholds and the answer can change.

**Next:** [[research/05-research-questions-and-hypotheses-2|Research Questions and Hypotheses 2: Variables, Falsifiable Hypotheses and a Dated Plan]], where the metrics get their variables and confounds, and the question becomes a hypothesis that could be proved wrong, dated before any data.

## Related
<!-- bite: f0501b7a-94c7-43d4-bb29-8ee813369981 -->

- [[research/03-finding-a-problem-and-literature-review|Finding a Problem and the Literature Review]]: where the question comes from.
- [[research/05-research-questions-and-hypotheses-2|Research Questions and Hypotheses 2: Variables, Falsifiable Hypotheses and a Dated Plan]]: variables, confounds, and the hypothesis.
- [[data-science/06-experimentation-and-ab-testing|Experimentation and A/B Testing]]: variables and hypotheses in practice.

## About this lesson
<!-- bite: 6f513463-1e90-468e-99ca-60b7425723e7 -->

**Level:** intermediate. Lesson 04 of the research subject, part A (doing the research). Part 1 of 2 on research questions and hypotheses. It covers the funnel from topic to question to hypothesis, operationalising with metrics (hit rate and average error, worked on one week of data), and why each metric is a choice. It moves the running study forward to fuzzy words replaced by exact metrics in a dated `plan.md` start.

**Source:** *The Craft of Research* (Booth, Colomb and Williams), Popper's falsifiability, and standard forecast-verification practice (hit rate, mean absolute error, the persistence forecast "tomorrow will be like today"). Rewritten to the course standard, as a hands-on lesson, on 2026-11-26; the pictures and the worked week's numbers come from `scripts/diagrams/research.py`, which asserts them.
