---
id: 23639bf7-98f4-4af1-bd4a-dfa0f549b867
kind: exam
minutes: 120
choose: 3
---

# SSG 517 Mock Exam 2: The 2024/25 Paper

This is the real 2024/2025 first-semester SSG 517 (Systems Simulation II) exam, set out as a timed paper. Take it after Mock 1. Sit it closed book, on paper, in one go.

**Instructions:** answer **any three questions out of five**. Each question carries 20 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, which is 40 minutes a question. Every question is a case, so tie each point to the case: a definition with no example from it loses marks. Draw neat diagrams where they help. The app counts your best three questions. Worked answers open after you submit; mark your long answers against them honestly.

## Question 1

### (a) The data an emergency department needs
<!-- q: open id="ea1b4d51" marks="5" -->

A mid-sized urban hospital is experiencing long patient wait times in its emergency department. The hospital administration wants to use simulation to analyze patient flow and identify potential bottlenecks.

Identify and classify at least five key types of data required for the simulation, explaining their relevance. (5 marks)

<details><summary>Solution</summary>

One mark for each type, with its kind and why it matters. **Stochastic means random; deterministic means fixed.**

| Data | Kind | Why the model needs it |
| --- | --- | --- |
| **1. Arrival times**, hour by hour (1 mark) | stochastic, continuous | they show when the crowd comes |
| **2. Service times** at triage, doctor, lab and pharmacy (1 mark) | stochastic, continuous | the slowest station is the likely bottleneck |
| **3. Resources:** doctors, nurses, beds and their shifts (1 mark) | deterministic | they limit how many patients can be treated at once |
| **4. Routing:** the share of patients who go to the lab, to a ward or home (1 mark) | stochastic, discrete | it shows where patients pile up |
| **5. Patient type:** critical, urgent or minor (1 mark) | stochastic, discrete | critical patients are seen first, so the others wait longer |

(Triage is the first check, where a nurse decides who is most urgent.)

Also collect the real waiting times, but **don't feed them into the model**. Waiting time is what the model must predict. Keep the real ones to check it against.

![The data a hospital model needs traced station by station: arrivals by hour and service times at triage, consultation, lab and pharmacy from databases and time studies, resource data for beds, doctors and nurses, and routing logic checked across every step](../../systems-simulation/images/ss-30-hospital-plan.svg)

**Revise:** [[systems-simulation/32-collecting-and-preparing-data|32 — Collecting and Preparing Data]].

</details>

### (b) Sources and challenges
<!-- q: open id="cd9b9310" marks="4" -->

A mid-sized urban hospital wants to simulate its emergency department to find the cause of long patient wait times.

Evaluate the possible sources of this data and analyze challenges associated with data collection. (4 marks)

<details><summary>Solution</summary>

**Sources (2 marks):**

| Source | Good for | Weak point |
| --- | --- | --- |
| **Hospital database** | thousands of arrival and discharge times | staff may type the times in late |
| **Time study** (watching with a stopwatch) | true service times at each station | slow, and it covers only a few days |
| **Interviews** with doctors and nurses | routes and rare cases that nobody recorded | it is opinion, not measurement |

Use the database first, a time study for what it lacks, and interviews to fill the last gaps.

**Challenges (2 marks), any two explained:**

- **Missing or wrong records:** in a busy hour nobody writes down the time, so the worst hours have the least data.
- **People change when watched:** a nurse works faster beside a stopwatch. This is observation bias.
- **The data changes with time:** Friday night is not like Tuesday morning, so one week may not be typical.
- **Privacy:** patient records are confidential, so you need permission, and the names must be removed.

**Revise:** [[systems-simulation/32-collecting-and-preparing-data|32 — Collecting and Preparing Data]].

</details>

### (c) Making the data accurate and representative
<!-- q: open id="edce7edb" marks="5" -->

A mid-sized urban hospital is collecting data for a simulation of its emergency department, where patients wait too long.

Propose systematic methods to enhance the accuracy and representativeness of the collected data. (5 marks)

<details><summary>Solution</summary>

**Accurate data is data that is true. Representative data is data that covers every situation the department really meets.** Do these in order:

**For accuracy:**

1. **Plan and practise (1 mark).** Decide exactly when "service starts" and "service ends", so that every observer times the same thing. Do a trial session first.
2. **Record automatically where possible (1 mark).** Scan each patient's wristband at every station instead of writing the time by hand.
3. **Check and clean (1 mark).** Compare two sources, such as the stopwatch and the database, and look into impossible values, such as a patient discharged before arriving.

**For representativeness:**

4. **Sample every kind of period (1 mark).** Cover day and night, weekdays and weekends, and the rainy season as well as the dry one.
5. **Test before you merge (1 mark).** Check that two days behave the same (a homogeneity test) before you join their data. If Monday and Sunday differ, keep them apart.

**Revise:** [[systems-simulation/32-collecting-and-preparing-data|32 — Collecting and Preparing Data]], [[systems-simulation/28-model-building-2|28 — Model Building 2]] (collecting data well).

</details>

### (d) Validating the hospital model
<!-- q: open id="baf823b8" marks="6" -->

A mid-sized urban hospital has a simulation of its emergency department, built to find the cause of long patient wait times.

Develop and justify a validation approach to ensure the simulation results reflect actual hospital performance. (6 marks)

<details><summary>Solution</summary>

**Validation is checking that the model behaves like the real system.** Use three steps, from cheap to strong:

1. **Face validity (1 mark).** Show the flow diagram and animation to the doctors and nurses. *Why first:* it is quick, and it catches an obviously wrong model.
2. **Test the assumptions (1 mark).** Check the structure (are critical patients really seen first?) and the data (does the arrival distribution pass a goodness-of-fit test?). *Why:* a right answer from wrong assumptions is luck.
3. **Compare outputs with the real hospital (2 marks).** Build the model from January to June, then give it the arrivals of July to September and compare the waits. *Why:* the model has never seen those months, so a match is real evidence.

**Example (1 mark).** The real average wait for July to September was 13.5 minutes and the model says 12.

$$\begin{aligned}
\text{gap} &= \frac{\text{real} - \text{model}}{\text{real}} \times 100 &&\text{put the values in} \\
\text{gap} &= \frac{13.5 - 12}{13.5} \times 100 &&\text{subtract} \\
\text{gap} &= \frac{1.5}{13.5} \times 100 &&\text{divide, then multiply by 100} \\
\text{gap} &\approx 11\%
\end{aligned}$$

![Historical data validation split by month: January to June builds the model, July to September is held back to test it; on the held-back months the model predicts a 12 minute average wait against a real 13.5 minutes, an 11 percent gap to investigate](../../systems-simulation/images/ss-32-historical-split.svg)

**Then decide (1 mark).** Agree the tolerance before the test. If it is 5%, then 11% fails: find the cause, adjust the model and test again, on months it has not seen. Compare the longest queue and the bed use too, because one matching average can hide other errors.

**Revise:** [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]].

</details>

## Question 2

### (a) Ways of recording arrivals
<!-- q: open id="21455935" marks="4" -->

A commercial bank has noticed fluctuating customer wait times at different hours of the day. You have been asked to develop a simulation model to analyze the customer arrival process.

Compare and justify different data collection methods for recording customer arrival patterns. (4 marks)

<details><summary>Solution</summary>

**Three methods compared, one mark each:**

| Method | Strength | Weakness |
| --- | --- | --- |
| **Watching at the door** with a stopwatch or phone (1 mark) | counts everyone, even those who see the queue and leave | tiring, so it covers only a few days |
| **Queue ticket machine** (1 mark) | exact times for months, at no extra effort | misses people who leave without a ticket |
| **Asking the staff** (1 mark) | works when there are no records | opinion, and people remember the worst days |

**The choice (1 mark).** Use the ticket machine as the main source, because waits change through the day and only a long record shows every hour. Then watch the door for a few days to find how many people the machine misses. Here it misses 20 out of 200, which is 10%:

![Customers counted over one day by two methods: the ticket machine records 180 customers while manual observation counts 200, so 20 customers, 10 percent, who saw the queue and left without a ticket are invisible to the automated data](../../systems-simulation/images/ss-30-balker-gap.svg)

**Revise:** [[systems-simulation/32-collecting-and-preparing-data|32 — Collecting and Preparing Data]].

</details>

### (b) Missing and inconsistent data
<!-- q: open id="6643a31a" marks="4" -->

A commercial bank is collecting customer arrival data for a simulation model, because its wait times change through the day.

Analyze the implications of missing or inconsistent data and formulate appropriate handling techniques. (4 marks)

<details><summary>Solution</summary>

**Implications (2 marks), any two:**

- **Queues look too short.** If the machine stops working at lunchtime, the busiest hour is missing and the model shows a calm bank.
- **Wrong decisions.** A busy teller looks idle on paper, and the manager removes one.
- **The model fails validation,** because it can't match the real bank.

**Handling (2 marks), any two:**

- **Missing for a short time:** use the same hour on similar days to fill the gap, and ask the staff whether that day was normal.
- **Missing for a whole day:** leave the day out. Don't record it as zero arrivals.
- **Inconsistent:** put every time in one format, delete repeated records, and check strange values with the bank before removing them. A strange value can be real, such as a crowd on salary day.

Write down every change, so that someone else can check it.

**Revise:** [[systems-simulation/32-collecting-and-preparing-data|32 — Collecting and Preparing Data]].

</details>

### (c) A data preprocessing framework
<!-- q: open id="0cf7efcc" marks="6" -->

A commercial bank has collected customer arrival data for a simulation model, because its wait times change through the day.

Develop a data preprocessing framework, explaining its importance for accurate simulation results. (6 marks)

<details><summary>Solution</summary>

**Preprocessing is everything you do to raw data before the model uses it.** Five stages, in this order **(4 marks)**. Take off one mark for each stage missing:

1. **Clean and filter.** Remove repeated records and days when the machine was off.
2. **Check whether the data changes with time.** Split it into periods, such as each hour, if the arrival rate changes.
3. **Explore it.** Draw a histogram for each period to see its shape.
4. **Test independence.** Check that one gap between customers doesn't depend on the gap before it, with a scatter diagram of each gap against the next.
5. **Fit a distribution.** Choose one, estimate its parameters and test the fit.

![The five-stage data preprocessing framework in order: data cleaning and filtering, stationarity analysis splitting data into periods, exploratory data analysis with histograms and stem-and-leaf diagrams, independence testing, and distribution fitting with parameter estimation](../../systems-simulation/images/ss-30-preprocess.svg)

**Why it matters (2 marks):**

- **Garbage in, garbage out.** A wrong input gives a wrong output, however good the model is.
- **The order protects the answer.** If you fit before you split by hour, you get one average rate, and the lunchtime rush the bank is asking about disappears.

**Revise:** [[systems-simulation/32-collecting-and-preparing-data|32 — Collecting and Preparing Data]].

</details>

### (d) A distribution for the arrivals
<!-- q: open id="2d59b532" marks="6" -->

A commercial bank has noticed fluctuating customer wait times at different hours of the day. A simulation model is being developed to analyze the customer arrival process.

Recommend an appropriate probability distribution to model customer arrivals, providing a reasoned justification for your choice. (6 marks)

<details><summary>Solution</summary>

**Recommendation (2 marks).** Use a **Poisson** distribution for the number of customers in an hour, with a **different rate for each hour**. This is a nonhomogeneous Poisson process (NHPP). Within one hour, the gaps between customers are then **exponential**.

**Why Poisson (2 marks):**

- Arrivals are counted: 0, 1, 2, 3. So the distribution must be discrete.
- Customers decide to come on their own, so one arrival doesn't affect the next.
- They come one at a time, and any moment within the hour is as likely as another.

**Why the rate must change (1 mark).** The bank says its waits change with the hour. One rate for the whole day would hide the rush.

**Example (1 mark).** If 25 customers an hour come between 12 and 1, the mean gap to put in the model is:

$$\begin{aligned}
\text{mean gap} &= \frac{60}{\lambda} &&\text{put the value in} \\
\text{mean gap} &= \frac{60}{25} &&\text{divide} \\
\text{mean gap} &= 2.4 \text{ minutes}
\end{aligned}$$

![A nonhomogeneous Poisson arrival rate by hour of day: 10 per hour from 8 to 9, 15 per hour from 9 to 12, a peak of 25 per hour from 12 to 13, and 12 per hour from 13 to 17](../../systems-simulation/images/ss-29-nhpp.svg)

Test the choice with a chi-square test on the counts. If the customers come in groups, such as a bus-load, plain Poisson is wrong and the group size needs its own distribution.

**Revise:** [[systems-simulation/30-input-analysis-2|30 — Input Analysis 2]], [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]].

</details>

## Question 3

### (a) Finding the best-fit distribution
<!-- q: open id="93975e60" marks="5" -->

A customer service call center records call arrival times and service durations for a week to optimize resource allocation and minimize wait times.

Design a systematic approach for identifying the best-fit probability distribution for call arrival times and service durations. (5 marks)

<details><summary>Solution</summary>

One mark for each step. Do it once for the arrivals and once for the durations.

1. **Prepare the data (1 mark).** Clean it. Turn the arrival times into gaps between calls, and split them by hour.
2. **Look at the shape (1 mark).** Draw a histogram. The gaps should start high and fall away. The durations should have one hump and a long tail to the right.
3. **Choose candidates (1 mark).** For the gaps: **exponential**, because the calls are independent. For the durations: **lognormal** or **gamma**, because a call is never negative and a few are very long.
4. **Estimate the parameters from the data (1 mark).** For the exponential, the rate is 1 divided by the mean gap. For the others, use the mean and standard deviation, or fitting software.
5. **Test and compare (1 mark).** Run a goodness-of-fit test on each candidate and keep the one closest to the data. If none passes, sample the data itself (an empirical distribution).

![Flow of the fitting method: clean the data and split it by hour, draw a histogram, choose candidate distributions, estimate parameters, test the fit; if it passes use it, if not try another candidate, and if none fits use the empirical distribution](../../systems-simulation/images/ssg517-fit-steps.svg)

**Revise:** [[systems-simulation/29-input-analysis-1|29 — Input Analysis 1]], [[systems-simulation/30-input-analysis-2|30 — Input Analysis 2]].

</details>

### (b) Tests for the chosen distributions
<!-- q: open id="c7cbf374" marks="5" -->

A customer service call center has a week of call arrival times and service durations, and has chosen a probability distribution for each.

Select and justify appropriate statistical tests for validating the chosen probability distributions. (5 marks)

<details><summary>Solution</summary>

**A goodness-of-fit test asks whether the gap between the data and the chosen curve is small enough to be chance.**

**1. Chi-square test (2 marks).** Put the data in classes and compare the number observed, $O$, with the number expected, $E$. *Why here:* a week gives hundreds of calls, and the test needs plenty of data (at least 5 expected in each class). It works for counts and for times.

**2. Kolmogorov-Smirnov (KS) test (1 mark).** Compare the cumulative curve of the data with that of the distribution, and take the largest gap. *Why here:* it needs no classes, so it suits continuous durations and quiet hours with few calls. The ordinary KS table is only right when the parameters were not estimated from the same data.

**3. A Q-Q plot (1 mark).** Plot the data against what the distribution predicts. A straight line means a good fit. *Why here:* it shows *where* the fit is bad, such as in the very long calls.

**Example (1 mark).** 100 call gaps are put in 5 classes that should hold 20 each under the exponential. The counts are 24, 18, 21, 17 and 20.

$$\begin{aligned}
\chi^2 &= \sum \frac{(O - E)^2}{E} &&\text{put the values in} \\
\chi^2 &= \frac{(24-20)^2 + (18-20)^2 + (21-20)^2 + (17-20)^2 + (20-20)^2}{20} &&\text{subtract} \\
\chi^2 &= \frac{4^2 + (-2)^2 + 1^2 + (-3)^2 + 0^2}{20} &&\text{square each one} \\
\chi^2 &= \frac{16 + 4 + 1 + 9 + 0}{20} &&\text{add} \\
\chi^2 &= \frac{30}{20} &&\text{divide} \\
\chi^2 &= 1.5
\end{aligned}$$

One parameter (the mean) was estimated, so:

$$\begin{aligned}
\text{degrees of freedom} &= \text{classes} - 1 - \text{parameters estimated} &&\text{put the values in} \\
\text{degrees of freedom} &= 5 - 1 - 1 &&\text{subtract} \\
\text{degrees of freedom} &= 3
\end{aligned}$$

At the 5% level the table gives 7.81. Since 1.5 is smaller, the data doesn't contradict the exponential, and we keep it.

**Revise:** [[systems-simulation/29-input-analysis-1|29 — Input Analysis 1]], [[systems-simulation/22-testing-random-numbers-2|22 — Testing Random Numbers 2]] (the chi-square test), [[systems-simulation/21-testing-random-numbers-1|21 — Testing Random Numbers 1]] (the KS test).

</details>

### (c) Challenges in fitting
<!-- q: open id="fdddb19b" marks="5" -->

A customer service call center is fitting probability distributions to a week of call arrival times and service durations.

Critically examine potential challenges in fitting the probability distributions and propose strategies to overcome them. (5 marks)

<details><summary>Solution</summary>

One mark for each challenge with its strategy. Any five earn full marks, so the last row is a spare:

| Challenge | Strategy |
| --- | --- |
| **The rate changes** through the day (1 mark) | fit each hour on its own (an NHPP) |
| **Two kinds of call mixed:** quick questions and long complaints give two humps (1 mark) | separate the two kinds and fit each one, or use a mixture |
| **Outliers:** a call left open for 3 hours by mistake (1 mark) | check it, and remove it only if it is an error |
| **Only one week of data:** it may include a holiday (1 mark) | collect more weeks, and see how much the answer moves if the fit is a little wrong |
| **Dependence:** busy hours also bring longer calls (1 mark) | check with a scatter diagram, and model the two together |
| **Lost calls:** people who hang up are not recorded | get the number of abandoned calls from the phone system |

**A warning about the tests.** With very few calls, almost any curve passes. With very many, even a good curve can fail because of a tiny difference. So look at the histogram as well as the test result.

**Revise:** [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]].

</details>

### (d) What the wrong distribution does
<!-- q: open id="b845e602" marks="5" -->

A customer service call center is building a simulation model from its call arrival times and service durations, to decide how many agents it needs.

Evaluate the impact of probability distribution selection on the accuracy and reliability of the simulation model. (5 marks)

<details><summary>Solution</summary>

**Accuracy (1 mark).** The right average is not enough. The *spread* of the distribution decides the queue, because queues form when several long calls come together.

**Proof with numbers (2 marks).** Take one agent, a call every 5 minutes on average ($\lambda = 0.2$ a minute, exponential gaps) and calls that last 4 minutes on average, so $\rho = 0.8$. If the durations are exponential, their standard deviation is also 4. Let $m$ be the mean and $\sigma$ the standard deviation:

$$\begin{aligned}
E[S^2] &= \sigma^2 + m^2 &&\text{put the values in} \\
E[S^2] &= 4^2 + 4^2 &&\text{square both} \\
E[S^2] &= 16 + 16 &&\text{add} \\
E[S^2] &= 32
\end{aligned}$$

$$\begin{aligned}
W_q &= \frac{\lambda E[S^2]}{2(1 - \rho)} &&\text{put the values in} \\
W_q &= \frac{0.2 \times 32}{2(1 - 0.8)} &&\text{multiply the top, and work out the bracket} \\
W_q &= \frac{6.4}{2 \times 0.2} &&\text{multiply the bottom} \\
W_q &= \frac{6.4}{0.4} &&\text{divide} \\
W_q &= 16 \text{ minutes}
\end{aligned}$$

If every call lasted exactly 4 minutes, $\sigma = 0$ and the same formula gives 8 minutes. The mean is the same, but the wait is half as long.

![Average wait for one agent with the same 4 minute mean call: 8 minutes if every call is exactly 4 minutes, 8.5 minutes if calls are normal with standard deviation 1, and 16 minutes if they are exponential](../../systems-simulation/images/ssg517-service-spread.svg)

**Reliability (1 mark).** A poor choice may match this week by luck and fail next month. A normal distribution can also give negative call times, which is impossible.

**The effect on the decision (1 mark).** A model that uses fixed 4-minute calls promises half the real wait, so the center employs too few agents. That is why the choice must be tested, and why you should try a second distribution to see whether the decision changes.

**Revise:** [[systems-simulation/30-input-analysis-2|30 — Input Analysis 2]], [[systems-simulation/39-arena-3|39 — Arena 3]] (the Pollaczek-Khinchine formula).

</details>

## Question 4

### (a) Verification and validation
<!-- q: open id="c92324ff" marks="4" -->

A simulation model for a supply chain network has been developed, but stakeholders are sceptical about its accuracy.

Define and differentiate the concepts of model verification and validation in simulation. (4 marks)

<details><summary>Solution</summary>

**Verification is checking that the computer program matches the design of the model (1 mark).** It asks, "Did we build the model right?"

**Validation is checking that the model matches the real system closely enough for its purpose (1 mark).** It asks, "Did we build the right model?"

**The differences (2 marks):**

| | Verification | Validation |
| --- | --- | --- |
| **Compares** | the program with the design | the model with the real supply chain |
| **How** | follow one order through the program, step by step | compare the model's delivery times with real records |
| **An error it finds** | an order is shipped twice because of a bug | the design forgot the delay at the port |

A model can pass the first and fail the second: the program does exactly what the design says, but the design is wrong.

![A chain from the real system to the conceptual model to the computerised model; verification checks the step from the conceptual model to the computerised model, and validation checks the computerised model against the real system](../../systems-simulation/images/ss-vv-chain.svg)

**Revise:** [[systems-simulation/33-verification-and-validation-1|33 — Verification and Validation 1]].

</details>

### (b) A structured validation process
<!-- q: open id="041063f5" marks="4" -->

A simulation model for a supply chain network has been developed, but stakeholders are sceptical about its accuracy.

Outline a structured validation process to ensure the model accurately represents the real-world system. (4 marks)

<details><summary>Solution</summary>

One mark for each step:

1. **Agree the target (1 mark).** Decide with the stakeholders which outputs matter, such as delivery time and stock-outs, and how close is close enough.
2. **Get face validity (1 mark).** Walk suppliers, warehouse managers and drivers through the model, and fix what they say is wrong.
3. **Test the assumptions (1 mark).** Check the structure, such as the rule for reordering, and check that each input distribution fits its data.
4. **Compare inputs and outputs (1 mark).** Give the model last year's real orders and compare its results with last year's real results. If the gap is too big, calibrate and test again on data it has not seen.

Write a report at the end that says where the model can be trusted and where it can't.

**Revise:** [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]].

</details>

### (c) Three ways to compare the model with reality
<!-- q: open id="a915c976" marks="6" -->

A simulation model for a supply chain network has been developed, but stakeholders are sceptical about its accuracy.

Compare at least three techniques for assessing simulation results against actual system performance. (6 marks)

<details><summary>Solution</summary>

**Three techniques, one mark each:**

| Technique | What you do | Strength | Weakness |
| --- | --- | --- | --- |
| **Statistical test** (1 mark) | run the model many times and use a confidence interval or t-test against the real average | gives a clear yes or no | needs enough real data |
| **Historical data validation** (1 mark) | build on one part of the records, test on the rest | the test data is new to the model | the past may not repeat |
| **Turing test** (1 mark) | mix real and model reports and ask managers to tell them apart | managers find it convincing | it is opinion, not measurement |

**Example of the first (2 marks).** The real average delivery time is 5.2 days. Ten runs of the model average 4.6 days, with standard deviation 0.5. For 10 runs the $t$ value at 95% is 2.262.

$$\begin{aligned}
\text{half-width} &= \frac{t\,s}{\sqrt{n}} &&\text{put the values in} \\
\text{half-width} &= \frac{2.262 \times 0.5}{\sqrt{10}} &&\text{multiply the top, and find the root} \\
\text{half-width} &= \frac{1.131}{3.162} &&\text{divide} \\
\text{half-width} &\approx 0.36 \text{ days}
\end{aligned}$$

So the interval is $4.6 \pm 0.36$, from 4.24 to 4.96 days. The real 5.2 is outside it, so chance does not explain the gap. The model is too fast.

![The model's 95 percent interval for the average delivery time runs from 4.24 to 4.96 days around 4.6, and the real average of 5.2 days lies outside it](../../systems-simulation/images/ssg517-supply-interval.svg)

**Which to use (1 mark).** Use all three: the test for the numbers, the held-back records for new conditions, and the Turing test to win over the sceptical managers.

**Revise:** [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]], [[systems-simulation/36-output-analysis|36 — Output Analysis]].

</details>

### (d) Closing the gap
<!-- q: open id="7c9727de" marks="6" -->

A simulation model for a supply chain network has been developed, but stakeholders are sceptical about its accuracy.

Propose strategies to address discrepancies between model predictions and real-world data, justifying your approach. (6 marks)

<details><summary>Solution</summary>

Work in this order, because each step rules out a cheaper cause before the next one. One mark for each:

1. **Check the real data first (1 mark).** The records may be wrong. *Why:* tuning a good model to match bad data makes it worse.
2. **Verify the program again (1 mark).** Follow one order from supplier to customer. *Why:* a bug can't be fixed by changing a parameter.
3. **Find where the gap starts (1 mark).** Compare supplier, port, warehouse and road one at a time. *Why:* a total hides which part is wrong.
4. **Fix the structure or the inputs (1 mark).** Add the missing port delay, or fit the lead time again. (Lead time is the wait between placing an order and receiving it.) *Why:* it removes the cause, not only the symptom.
5. **Calibrate (1 mark).** Change one parameter at a time, and start with those the output is most sensitive to. *Why:* if you change three at once, you won't know which one helped.
6. **Test on data kept aside, and write it down (1 mark).** *Why:* it shows the model has learned the system and has not just copied the records, and a sceptical stakeholder can check every change.

![A loop: run the model, compare its output with the real system, and if the gap is within tolerance stop; otherwise find the discrepancy, adjust an assumption or parameter, and run again](../../systems-simulation/images/ss-calibration-loop.svg)

Never add a "magic number" only to make the results agree. The model would match today and fail as soon as something changes.

**Revise:** [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]], [[systems-simulation/35-verification-and-validation-3|35 — Verification and Validation 3]].

</details>

## Question 5

### (a) A conceptual model of the warehouse
<!-- q: open id="8bb2e4fd" marks="4" -->

A warehouse uses a fleet of autonomous robots to move goods from storage to packing stations. The warehouse wants to optimize the efficiency of its autonomous robotic fleet through simulation.

Develop a conceptual model for simulating the warehouse operations, detailing its key components. (4 marks)

<details><summary>Solution</summary>

**The flow (2 marks):**

![Conceptual model of the robot warehouse: an order arrives and waits for a free robot, the robot drives to storage, picks the goods and drives to a packing station, where they are packed and leave; the robot then checks its battery and either goes to charge or becomes free for the next order](../../systems-simulation/images/ssg517-warehouse.svg)

**The components (2 marks):**

- **Entities:** the orders that move through the system.
- **Resources:** the robots, the packing stations and the chargers.
- **Queues:** orders waiting for a robot, loads waiting for a packing station, and robots waiting for a charger.
- **Events:** an order arrives, a robot picks a load, a robot delivers it, a battery runs low.
- **Decisions:** which free robot takes the next order, and whether a robot must charge.
- **Boundary:** the warehouse floor. Suppliers and delivery vans are outside.

**Revise:** [[systems-simulation/27-model-building-1|27 — Model Building 1]], [[systems-simulation/03-systems-and-their-components|03 — Systems and Their Components]].

</details>

### (b) Variables and assumptions
<!-- q: open id="014c285c" marks="4" -->

A warehouse uses a fleet of autonomous robots to move goods from storage to packing stations, and wants to optimize the fleet through simulation.

Identify and justify key variables and assumptions required for the simulation. (4 marks)

<details><summary>Solution</summary>

**Variables (2 marks):**

| Variable | Kind | Why it is needed |
| --- | --- | --- |
| Number of robots | input the manager controls | it is the thing to optimise |
| Time between orders | random input | it sets how much work comes in |
| Travel, picking and packing times | random inputs | they set how long a robot is tied up |
| Orders waiting, robots free, battery charge | state variables | they change during the run and drive the decisions |

**Assumptions (2 marks), each with its reason:**

- **Robots travel at a constant average speed.** Speeding up and slowing down take only seconds, so it hardly changes the trip time.
- **Each robot carries one load at a time.** It is how the fleet works now, and it keeps the first model simple.
- **Orders arrive independently of one another,** so exponential gaps can be used. Check this against the order records.
- **Robots don't block each other in the aisles.** This holds for a small fleet. For a large one it must be dropped, because traffic becomes the main delay.

**Revise:** [[systems-simulation/28-model-building-2|28 — Model Building 2]].

</details>

### (c) Performance metrics
<!-- q: open id="b3993cc3" marks="6" -->

A warehouse uses a fleet of autonomous robots to move goods from storage to packing stations, and wants to optimize the fleet through simulation.

Define key performance metrics that should be tracked in the simulation and analyze their impact on system optimization. (6 marks)

<details><summary>Solution</summary>

**The metrics, one mark each:**

- **Throughput (1 mark):** orders completed in an hour. If it stays below the orders coming in, the backlog never ends.
- **Order waiting time (1 mark):** how long an order waits for a robot. It decides whether customers get their goods on time.
- **Robot utilisation (1 mark):** the share of the time the robots are working. Too low, and money was wasted on robots. Too near 1, and queues explode.
- **Energy and charging time (1 mark):** the time robots spend at the charger. It shows whether more chargers would help more than more robots.

**How they pull against each other (2 marks).** Say 40 orders come in an hour and one trip takes 6 minutes, so one robot can do 10 trips an hour. With 5 robots:

$$\begin{aligned}
\rho &= \frac{\text{orders an hour}}{\text{robots} \times \text{trips an hour each}} &&\text{put the values in} \\
\rho &= \frac{40}{5 \times 10} &&\text{multiply} \\
\rho &= \frac{40}{50} &&\text{divide} \\
\rho &= 0.8
\end{aligned}$$

The same sum gives 0.67 for 6 robots and 0.57 for 7. Taking random arrivals and random trip times (the M/M/c queue), the average wait for a robot is:

| Robots | Utilisation | Average wait |
| --- | --- | --- |
| 5 | 0.80 | 3.3 minutes |
| 6 | 0.67 | 0.85 minutes |
| 7 | 0.57 | 0.27 minutes |

![Average wait for a robot against the number of robots: 3.3 minutes with 5 robots, 0.85 with 6 and 0.27 with 7, while utilisation falls from 0.80 to 0.67 to 0.57](../../systems-simulation/images/ssg517-fleet-size.svg)

The sixth robot saves about 2.5 minutes an order, but the seventh saves only about 0.6. So the best fleet is not the one with the shortest wait. It is the smallest one that meets the waiting-time target. The simulation then adds what the formula leaves out: batteries, breakdowns and traffic in the aisles.

**Revise:** [[systems-simulation/14-measuring-a-queue-1|14 — Measuring a Queue 1]], [[systems-simulation/17-the-mmc-queue|17 — The M/M/c Queue]].

</details>

### (d) Challenges and how to reduce them
<!-- q: open id="65326cee" marks="6" -->

A warehouse uses a fleet of autonomous robots to move goods from storage to packing stations, and wants to optimize the fleet through simulation.

Evaluate potential challenges in implementing the simulation and recommend mitigation strategies. (6 marks)

<details><summary>Solution</summary>

One mark for each challenge with its answer:

| Challenge | Why it matters | What to do |
| --- | --- | --- |
| **Traffic and collisions** (1 mark) | robots block each other, so extra robots can slow the fleet | model the aisles as resources that one robot holds at a time |
| **Batteries and breakdowns** (1 mark) | robots leave work at random times | take charging and repair times from the robots' own logs |
| **Poor or little data** (1 mark) | a new fleet has no history | do a time study, use triangular estimates, and see how much the answer moves |
| **Too much detail** (1 mark) | modelling every wheel makes the program slow and hard to check | start simple, and add detail only if it changes the decision |
| **Orders change with the season** (1 mark) | a fleet sized for a normal day fails in December | give each period its own rate, and test the peak on its own |
| **Trust** (1 mark) | managers won't act on a model they doubt | validate it against real trips, and show them the animation |

**Which matters most?** Traffic, for a large fleet. It is the one that can turn the answer round: with crowded aisles, buying more robots makes things worse.

**Revise:** [[systems-simulation/35-verification-and-validation-3|35 — Verification and Validation 3]], [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]].

</details>

## About this mock exam

These are the questions, wording and marks of the 2024/2025 SSG 517 paper. The case at the top of each question is repeated in short form in its later parts, so that each part can be read on its own. The paper gives no numbers, so every number in the worked answers is an example. `scripts/diagrams/ssg517_mocks.py` works them out again and draws the new pictures.
