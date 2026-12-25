---
id: f3c0091d-ad7d-4be3-85f8-068857bb013b
---

# Collecting and Preparing Data

**Good input data is data collected the right way and then cleaned, so the distribution fitted to it describes the real system.**

## Before you start
<!-- bite: 46cc982c-f5cd-4bdf-b8e1-8180705827d3 -->

You should have read [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]].

After this lesson you will be able to:

1. list the data a hospital model needs, and where it comes from;
2. compare three ways of collecting queue data, with a strength and weakness of each;
3. describe the five-stage data preprocessing framework and the harm done by missing data.

## What good input data is
<!-- bite: 2a2844f3-506e-44bc-b2a5-eceefc349fc8 -->

[[systems-simulation/29-input-analysis-1|Lesson 29]] to [[systems-simulation/31-input-analysis-3|lesson 31]] assumed you already had data. But the model is only as honest as its data, so how do you collect it right and clean it before you fit? This lesson is about getting it and preparing it. It follows the 2024/25 paper's hospital and bank questions, using the author's own handwritten answers, so it doubles as exam practice.

## Think of it like this
<!-- bite: c9a41dbe-57d1-46c9-9e9d-e98820ac9987 -->

Think of a detective who three sources describe differently: the security camera saw everyone who passed, the guard remembers everyone who stopped, and the receptionist can explain why people came. No single source tells the whole evening, and the camera's file has a four‑hour gap where it was switched off.

Hospital data works the same way: databases, time studies and interviews each cover part of the truth, and the gaps are where models go wrong. **Where the analogy stops working.** A detective's gaps are accidents, while a model's gaps are structural: ticket machines always miss confessors who walk away, and databases always over‑represent the hours someone remembered to log.

## Terms used in collecting and preparing data
<!-- bite: e0f9b9c3-26e7-4ace-ba05-6db6efe44c82 -->

1. **Input data:** This is the raw process data the model needs, such as inter‑arrival and service times, as opposed to performance data it must predict.
2. **Observation bias:** This is people working differently because they know they are being watched during a time study.
3. **Nonstationary data:** This is data whose behaviour changes over time, such as hospital arrivals by hour, split in preprocessing stage 2.
4. **Homogeneity:** This is data coming from the same conditions, tested before samples from different days are merged.

## Terms used in collecting and preparing data: checks
<!-- bite: 297cd1fc-fb40-4c05-9db0-3113757c8175 -->

5. **Preprocessing:** This is the five‑stage framework that cleans, splits, explores, tests independence and only then fits distributions.
6. **Turing test:** This is showing an expert one real report and one model report; failing to tell them apart is evidence of credibility.

## What a hospital model needs
<!-- bite: 0e9ea7b0-ce01-41b5-b0b3-695f448e2a7d -->

1. **Arrival data:** inter-arrival times, broken down by hour (because arrivals are nonstationary).
2. **Service times** at each station: triage, consultation, lab, pharmacy.
3. **Resource data:** beds, doctors, nurses, lab capacity.
4. **Routing logic:** the path each patient follows. It matters because it catches circular bottlenecks, such as a patient holding an emergency bed while waiting for lab results.

**Sources:** hospital databases (large samples), **time studies** (watching the flow and timing each station), and **interviews** with doctors, nurses and technicians where data is missing.

## Three ways to collect queue data
<!-- bite: 546e07cd-16cb-445a-9234-7cd6fd196cc6 -->

For a kiosk or service queue:

| Method | How | Strength | Weakness |
| --- | --- | --- | --- |
| Manual observation (time study) | Stopwatch or phone app, record each customer's times | The most reliable way to capture people who walk away or jump the line | Labour-intensive |
| Automated queue system | Pull timestamps from kiosks and logs | A huge cleaned dataset over long periods, good for spotting nonstationary trends | Only records customers who actually take a ticket |
| Expert interviews | Staff describe boundaries and typical behaviour | Works when no hard data exists | Subjective; the last resort |

Notice how the methods cover each other's gaps: the automated system misses the people who balk, and manual observation catches exactly them.

## The challenges
<!-- bite: a8cfa3a4-727a-4cd5-b736-09f6ecfb0890 -->

The usual problems: no or little data, poor data quality, **observation bias** (people work differently when watched), mixture distributions, nonstationary data and correlated data.

## The harm missing or inconsistent data does
<!-- bite: 9fc6faad-6750-4c0c-a854-1ac997d8dfa7 -->

1. **GIGO:** flawed input data gives wrong output, however good the model.
2. **Underestimated queues:** missing peak-hour data makes the model show less stress than the real system has.
3. **Wrong resource decisions:** inconsistent data can make a busy teller look idle, so management cuts the wrong staff.
4. **Validation failure:** the model won't match the real system, so it can't pass its checks.

## Fixing it
<!-- bite: 0980e299-f05d-4c25-af99-2a77e7c9dd9b -->

1. **Expert interviews** to fill gaps.
2. **Data cleaning:** remove outliers that don't represent typical operations, such as a day the system was down.
3. **Homogeneity testing:** if data came from different days, test statistically whether it comes from the same population before merging.
4. **Different rates for different times** of day, for nonstationary arrivals.
5. **An empirical distribution** when the data fits no standard curve.
6. **Validation:** face validity, input-output comparison, and a **Turing test**: give the administrator one model-generated report and one real one; if they can't tell which is which, the model is credible.

## The preprocessing framework
<!-- bite: f1e8d007-1f83-47db-a00c-853378ac6817 -->

Five stages, in order:

1. **Data cleaning and filtering.**
2. **Stationarity analysis:** split the data into periods if it changes over time.
3. **Exploratory data analysis:** histograms for the general shape; stem-and-leaf diagrams to see the detail.
4. **Independence testing:** check the observations are independent and identically distributed.
5. **Distribution fitting and parameter estimation:** hypothesise a distribution from the physical process, fit it, test it.

Why it matters: it prevents GIGO, builds the model's credibility, captures real variability, and avoids wrong conclusions.

## Worked example 1: a hospital data plan, station by station
<!-- bite: bad8bfdd-8948-412c-872d-c23ea7ba189b -->

**Setup.** List what the model needs before collecting anything, station by station.

1. **Arrivals:** inter‑arrival times broken down by hour, because arrivals are nonstationary — from the hospital database.
2. **Service times:** triage, consultation, lab and pharmacy, timed by time study where records are thin.
3. **Resources:** beds, doctors, nurses and lab capacity, from rosters and interviews.

## Worked example 1 continued: routing catches the circle
<!-- bite: c823c272-75d5-4f9e-89e3-150bf0dc6a9c -->

4. **Routing logic:** each patient's path through the stations, because it catches circular bottlenecks — a patient holding an emergency bed while waiting for lab results blocks the next emergency.

Sources divide the work: databases give large samples, time studies give true timings, interviews fill the missing corners.

## Seeing worked example 1
<!-- bite: 64eddb30-75c2-42d4-84fe-a37f0eca3356 -->

![The data a hospital model needs traced station by station: arrivals by hour and service times at triage, consultation, lab and pharmacy from databases and time studies, resource data for beds, doctors and nurses, and routing logic checked across every step so a patient holding an emergency bed while awaiting lab results exposes the circular bottleneck.](images/ss-30-hospital-plan.svg)

## Worked example 2: the customers the ticket machine cannot see
<!-- bite: bb3c2e42-6359-4a8f-b6e6-d97cbe303282 -->

**Formula.** Missed $=$ manual count $-$ machine count; missed fraction $=$ missed $/$ manual count.

**Knowns:** one kiosk day: the ticket machine records $180$ customers; a manual watch counts $200$. **Want:** the invisible customers and their share $=?$

## Worked example 2 continued: twenty balkers, ten percent
<!-- bite: 91615b45-d22c-487e-9dee-5046460421c0 -->

**Put in the values:** $200 - 180 = \mathbf{20}$ customers missed, $20/200 = \mathbf{10\%}$ of everyone who came. Those $20$ saw the queue and left without a ticket — exactly the balking behaviour of [[systems-simulation/13-queueing-systems-2|lesson 13]] — so automated data alone would understate arrivals by a tenth and erase balks from the model entirely. Manual observation catches them; that is its strength in the lesson's table.

## Seeing worked example 2
<!-- bite: 1de26310-2b81-4f7a-a0b5-81b79f173820 -->

![Customers counted at a kiosk over one day by two methods: the ticket machine records 180 customers while manual observation counts 200, so 20 customers, 10 percent, who saw the queue and left without a ticket are invisible to the automated data.](images/ss-30-balker-gap.svg)

## Worked example 3: five stages on messy hospital data
<!-- bite: 8bb4957a-48d3-4da5-b876-7b8d85cb9b39 -->

**Setup.** A hospital dataset arrives with a switched‑off scanner day, mixed weekday and weekend arrivals, and no station timings. Run the framework in order.

1. **Cleaning and filtering:** remove the switched‑off day, which represents no real operation.
2. **Stationarity analysis:** split arrivals by hour and weekday/weekend before anything is averaged.

## Worked example 3 continued: explore, test, then fit
<!-- bite: 55bbb4c1-be8c-4fdc-9ef1-628267e50b95 -->

3. **Exploratory analysis:** histograms for shape, stem‑and‑leaf for detail at each station.
4. **Independence testing:** check observations are independent and identically distributed within each period.
5. **Fitting:** hypothesise from the process, fit, and test — in that order, after cleaning, never before.

## Seeing worked example 3
<!-- bite: 08d75e60-1539-4f86-84ac-3422dd1adeb6 -->

![The five-stage data preprocessing framework in order: data cleaning and filtering, stationarity analysis splitting data into periods, exploratory data analysis with histograms and stem-and-leaf diagrams, independence testing, and distribution fitting with parameter estimation.](images/ss-30-preprocess.svg)

## Worked example 4: fitting the average day that never happens
<!-- bite: 6b970eec-6a05-4bb4-95bf-ec5ee2651d13 -->

**Formula.** Expected arrivals in a period $=$ rate $\times$ period length; the modelled peak count is what a single daily rate predicts for that hour.

**Knowns:** daily average $10$ arrivals per hour; the real $12$–$13$ peak runs at $30$ per hour. **Want:** expected peak‑hour arrivals under each input $=?$

## Worked example 4 continued: twenty arrivals missing at the peak
<!-- bite: 98f791cf-de31-40f7-aa71-5f6a65c83c73 -->

**Put in the values:** average‑rate model expects $10 \times 1 = \mathbf{10}$; reality brings $\mathbf{30}$. The missing $20$ arrivals are the busiest hour's entire stress: queues understated, tellers under‑sized, validation against real peak data failing. Stage 2 of the framework — split by period — exists to prevent exactly this.

## Seeing worked example 4
<!-- bite: 1122fac9-4f6b-4f81-bfd8-a929b02b9886 -->

![Arrivals expected in one peak hour under two inputs: a model fitted to a daily average of 10 per hour expects 10 arrivals, while the real peak hour brings 30, so 20 arrivals, the whole stress of the busiest hour, are missing from the model.](images/ss-30-peak-gap.svg)

## Common pitfalls
<!-- bite: da4d8220-b826-43df-bf1b-190f6e19c714 -->

1. **Relying on one source.** Each method misses something; combine them.
2. **Fitting before cleaning.** One bad day can distort a whole distribution.
3. **Merging data from different conditions** without a homogeneity test.
4. **Trusting automated logs for behaviour they cannot see.** Ticket machines miss balkers (worked example 2); only observation catches walk‑aways.
5. **Fitting before cleaning.** One switched‑off day in the sample distorts every parameter downstream (worked example 3).
6. **Averaging a peaked day into one rate.** Worked example 4's missing $20$ arrivals are where queues and validation failures live.

The inputs are ready. Now the model itself must earn trust. The next part is verification and validation: was it built right, and is it the right model?

## Limits: more data, carefully gathered, still finite
<!-- bite: a44da7a1-358b-464f-8a48-e56f93141913 -->

- **Every source has a blind spot.** Databases miss untimed work, time studies change behaviour, interviews embellish; triangulation, not volume, is the fix.
- **Cleaning can delete reality.** Removing a genuine extreme day as an outlier understates the stress the system must survive; justify each removal.
- **Prepared data is still a sample.** The five stages make it honest, not infinite: distribution fitting in [[systems-simulation/29-input-analysis-1|lesson 29]] still carries sampling error.

## Check your understanding
<!-- bite: 71c9434b-44ca-40cb-b6ba-668eccd88e2e -->

Try each one before you open the answer.

1. <!-- q: mcq id="569b1305" -->
   A bank's ticket machine records every customer who takes a ticket. Which customers does this data miss?

   - [ ] Customers served by the second teller
   - [x] Customers who see the queue and leave without taking a ticket
   - [ ] Customers who arrive in the afternoon
   - [ ] None; it records everyone

   <details><summary>Answer</summary>

   The ones who balk. Manual observation is needed to capture them.

   </details>

2. <!-- q: open id="df4ccf94" -->
   For a hospital model, name the four kinds of data to collect and one source for them.

   <details><summary>Answer</summary>

   Arrival data (inter-arrival times by hour), service times at each station, resource data (beds, doctors, nurses, labs) and routing logic (each patient's path). Sources: hospital databases, time studies, and interviews with staff.

   </details>

3. <!-- q: mcq id="20b9f118" -->
   What is the Turing test in model validation?

   - [ ] A test of the random number generator
   - [x] Experts are shown a real report and a model-generated one; if they can't tell them apart, the model is credible
   - [ ] A chi-square test on output
   - [ ] A test of the computer's speed

   <details><summary>Answer</summary>

   An expert tries to tell model output from real output. Failing to tell them apart is evidence the model is credible.

   </details>

4. <!-- q: open id="75c00cdc" -->
   Put the five stages of the preprocessing framework in order.

   <details><summary>Answer</summary>

   (1) Data cleaning and filtering, (2) stationarity analysis, (3) exploratory data analysis, (4) independence testing, (5) distribution fitting and parameter estimation.

   </details>

5. <!-- q: open id="5d03485e" -->
   A model of a post office was built without peak-hour data. Explain two consequences.

   <details><summary>Answer</summary>

   Queues are underestimated, because the model never sees the busiest hour's stress. And resources are mis-sized: management may conclude fewer counters are needed than the peak really requires, so customers wait far longer than the model says. The model would also likely fail validation against real peak-hour queues.

   </details>

## Check your understanding: worked problems
<!-- bite: 8c2c00dd-d8bf-4a37-a0fe-131df20f3ac7 -->

Choose the method or stage from the case itself, with arithmetic where asked.

1. <!-- q: mcq id="7882562a" -->
   A gym's turnstile app records every member who taps in. Management wants to model members who see a full gym and leave without tapping. Which data method catches them?

   - [ ] The turnstile logs, over a longer period
   - [x] Manual observation at the entrance, counting taps and walk‑aways alike
   - [ ] Expert interviews with trainers about typical behaviour
   - [ ] Fitting a distribution to the tap timestamps

   <details><summary>Answer</summary>

   Manual observation: like the kiosk balkers of worked example 2, walk‑aways never touch the automated system, so only watching the entrance counts them.

   </details>

2. <!-- q: gap id="29dd324b" answers="stationarity" -->
   In the five‑stage preprocessing framework, stage 2 is ___ analysis: splitting the data into periods because behaviour changes over time.

   <details><summary>Answer</summary>

   Stationarity analysis — stage 2, after cleaning and before any fitting, so peak and quiet periods are never averaged into fiction.

   </details>

3. <!-- q: exact id="0c6e9545" answer="24" -->
   A model fitted to a daily average of $12$ arrivals per hour is run for the real peak hour, which brings $36$ arrivals. How many arrivals does the model miss in that hour?

   <details><summary>Answer</summary>

   Formula: missed $=$ real $-$ modelled $= 36 - 12 \times 1 = \mathbf{24}$ arrivals — the peak's whole extra stress, smoothed away.

   </details>

4. <!-- q: open id="448c3097" -->
   For the hospital model of worked example 1, name one source for the routing logic and explain what it catches that service‑time data alone cannot.

   <details><summary>Answer</summary>

   Sources: follow sampled patients through triage, consultation, lab and pharmacy in a time study, or interview ward staff about exceptions. Routing catches circular bottlenecks — such as a patient holding an emergency bed while awaiting lab results — which station service times alone never reveal, because the blockage lives between stations, not inside one.

   </details>

## Before moving on
<!-- bite: 3f30f322-dfbb-40d5-a9d4-47d0e745b853 -->

You can plan data collection, compare methods, and prepare data with the five-stage framework. **Next:** [[systems-simulation/33-verification-and-validation-1|33 — Verification and Validation 1]].

## Related
<!-- bite: 86945957-1554-4b9d-a9a6-817d402986e5 -->

- Previous: [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]] — thin, lumpy, changing and correlated data.
- [[systems-simulation/index|Systems simulation map]]
- [[data-engineering/index|Data Engineering]]: cleaning and preparing data at scale.

## About this lesson
<!-- bite: ba8bf155-d3c1-4510-9bfb-acaeca5d3bdb -->

**Level:** Beginner to intermediate. **Covers:** data for a hospital model, three collection methods, the challenges, the harm of missing data, the fixes, and the five-stage preprocessing framework.

**Where it sits:** lesson 32 of 49, the end of part 7 (input analysis and data).

**Source:** the author's own SSG 517 study notes, section 10 (his handwritten 2024/25 answers).

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and numbered terms lists; four worked examples (a station‑by‑station hospital data plan, $20$ balkers invisible to a ticket machine, the five preprocessing stages on messy data, and $20$ peak arrivals smoothed away by a daily average) each pictured from `scripts/diagrams/systems_simulation.py`; pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
