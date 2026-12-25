---
id: 5e82b773-fd4c-4756-84a8-f67d7ea7c773
kind: exam
minutes: 120
choose: 3
---

# SSG 532 Mock Exam 2: The 2024/2025 Paper

This is the real 2024/2025 SSG 532 (Engineering Design and Prototyping) exam, set out as a timed paper. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **Question 1 and any other two questions**. Each question carries 20 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 40 minutes for each question. The app counts your best three questions, so make sure Question 1 is one of them. Worked answers open after you submit; mark your answers against them honestly.

## Question 1

A successful engineering design must effectively address user needs to enhance functionality, usability, and market adoption.

### (a) The stages of the design process
<!-- q: open id="e984cf42" marks="7" -->

Explain the key stages of the Engineering Design Process. (7 marks)

<details><summary>Solution</summary>

**(7 marks, 1 for each stage, explained):**

1. **Problem definition:** find out what is needed, and write the objectives, requirements, constraints and criteria for success.
2. **Concept generation:** produce many different ideas, with brainstorming, morphological analysis, TRIZ or SCAMPER.
3. **Concept selection:** score the ideas against the criteria and pick one, with a Pugh or decision matrix.
4. **Concept refinement:** improve the chosen idea, by breaking it into functions and finding weak spots.
5. **Detailed design:** fix every size, material and part, and make the drawings.
6. **Prototyping:** build physical or virtual models.
7. **Testing and evaluation:** test against the criteria, then release it or redesign it.

If testing shows a problem, you go back to an earlier stage, so the process is a loop.

![The seven phases of the design process in order, with a dashed arrow from testing back to an earlier phase](../../engineering-design-and-prototyping/images/ed-design-phases.svg)

**Revise:** [[engineering-design-and-prototyping/02-the-design-process|The Design Process]].

</details>

### (b) User-centred design
<!-- q: open id="01d8ce24" marks="6" -->

Discuss the importance of user-centered design (UCD) in engineering prototyping, highlighting its impact on product success. (6 marks)

<details><summary>Solution</summary>

**What it is (1 mark):** user-centred design means keeping the people who will use the product at the centre of every stage. You study them first, let them try each prototype, and change the design because of what you see.

**Why it matters in prototyping (3 marks, 1 each):**

1. **It finds mistakes early.** A nurse who can't open a cardboard model of a medicine box saves you from making 10,000 bad ones.
2. **It tests the real use.** Users do things that designers don't expect, such as pressing a button with wet hands.
3. **It shows which features matter,** so money isn't spent on features nobody wants.

**Its impact on success (2 marks, 1 each):**

1. People buy and keep a product that is easy and safe, so there are more sales and fewer returns.
2. There are fewer redesigns and complaints after launch, which cuts cost.

**Revise:** [[engineering-design-and-prototyping/43-user-centred-design|User-Centred Design]].

</details>

### (c) Gathering user needs
<!-- q: open id="9831a0c6" marks="7" -->

Describe three methods engineers can use to gather user needs and feedback. (7 marks)

<details><summary>Solution</summary>

**Three methods (6 marks, 2 each: 1 for how it works, 1 for its strength or weakness):**

1. **Interviews:** sit with a few users and ask about their problems, not about solutions. You get depth and reasons, but only from a few people.
2. **Surveys:** send the same questions to many users. You get numbers you can compare, but short answers with little "why".
3. **Observation:** watch people use what they have now. You see things they would never mention, but it takes time, and people act differently when they are watched.

Workshops, and tests with a prototype, are also accepted.

**Using them (1 mark):** combine them. Watch first, interview to learn why, then survey to see how common it is. Then turn each need into a requirement that can be measured.

**Revise:** [[engineering-design-and-prototyping/05-stakeholder-analysis|Stakeholder Analysis]].

</details>

## Question 2

A renewable energy company aims to develop a portable solar-powered refrigerator for off-grid communities. The product must be energy-efficient, affordable, and suitable for preserving food and medicines in rural areas.

### (a) The problem statement
<!-- q: open id="1923c66c" marks="5" -->

Clearly define the problem statement, identifying key user needs, constraints, and engineering challenges. (5 marks)

<details><summary>Solution</summary>

**Problem statement (2 marks):** *families and clinics in villages with no electricity lose food and medicines to heat. They need a small refrigerator they can move, that runs on sunlight, stays cold through the night, and costs little enough for a village to buy.*

**User needs (1 mark):** keep food fresh; keep vaccines between 2 °C and 8 °C; easy to carry, use and repair.

**Constraints (1 mark):** only the power a small solar panel gives; a low price; heat, dust and bad roads.

**Engineering challenges (1 mark):** staying cold at night and on cloudy days, and getting enough cooling from very little power.

**Revise:** [[engineering-design-and-prototyping/04-problem-definition|Problem Definition]].

</details>

### (b) The requirement specification
<!-- q: open id="ab19d559" marks="7" -->

Develop a comprehensive requirement specification (functional, performance, environmental, and regulatory requirements). (7 marks)

<details><summary>Solution</summary>

**(6 marks: 1½ for each of the four types, with two requirements in each.)** The numbers are reasonable choices; yours can differ, but each one must be something you can check.

| Type | Requirement | How to check it |
| --- | --- | --- |
| Functional | Cools food and medicines using solar power only | Demonstration |
| Functional | Shows the inside temperature, and sounds an alarm above 8 °C | Demonstration |
| Performance | Keeps the medicine section between 2 °C and 8 °C when it is 40 °C outside | Test |
| Performance | Stays below 8 °C for 24 hours with no sun | Test |
| Environmental | Works from 10 °C to 45 °C, and in dust and rain | Test |
| Environmental | Survives a drop of 0.5 m | Test |
| Regulatory | Meets the World Health Organization's rules for vaccine refrigerators | Inspection of the certificate |
| Regulatory | Uses a cooling gas allowed by environmental law, and meets SON electrical standards | Inspection |

**Written well (1 mark):** each requirement says one thing, uses "must" or a clear limit, and has a number or a yes/no answer.

**Revise:** [[engineering-design-and-prototyping/06-requirements-and-requirement-writing|Requirements and Requirement Writing]], [[engineering-design-and-prototyping/07-requirements-engineering|Requirements Engineering]].

</details>

### (c) Requirements that conflict
<!-- q: open id="fac08f20" marks="8" -->

Identify and discuss three potential conflicting requirements and propose trade-off strategies. (8 marks)

<details><summary>Solution</summary>

**Three conflicts, each with a way out (6 marks, 2 each: 1 for the conflict, 1 for the strategy):**

1. **Long cooling at night against low mass.** More batteries keep it cold longer but make it heavy. *Strategy:* store cold instead of electricity. Freeze ice packs by day and let them cool the box at night.
2. **Low price against good insulation.** The best insulation is expensive. *Strategy:* use thick, cheap foam everywhere, and the expensive panels only round the medicine section.
3. **Large space against low energy use.** A bigger box needs more cooling. *Strategy:* make two sections, a small, very cold one for medicines and a cool one for food, with a lid on top so cold air doesn't fall out.

**How to decide (2 marks, 1 each):**

1. Rank the requirements. Safe medicine temperature is a **must**; space is only a **should**, so space gives way first.
2. Compare the options with a weighted decision matrix, agree the result with the clinic and the villagers, and write it down.

**Revise:** [[engineering-design-and-prototyping/05-stakeholder-analysis|Stakeholder Analysis]], [[engineering-design-and-prototyping/22-multi-objective-design-optimisation|Multi-Objective Design Optimisation]].

</details>

## Question 3

A startup company is developing a wearable health monitoring device for athletes. The company has identified four alternative designs, each with different features, costs, and performances. The design team has defined the following four key selection criteria and assigned weights based on their importance: **Accuracy of health monitoring: 35%, Battery life: 25%, Cost-effectiveness: 20% and Comfort and aesthetics: 20%.** The four alternative designs are summarily described as follows:

- **Concept A:** Uses high-precision sensors with excellent accuracy, but has a shorter battery life and is expensive to produce. The design is sleek and comfortable.
- **Concept B:** Offers moderate accuracy but has the longest battery life. It is affordable but has a bulky and less attractive design.
- **Concept C:** Has balanced accuracy and battery life, is mid-range in cost, and is moderately comfortable.
- **Concept D:** Provides the cheapest solution, but with lower accuracy and battery life. However, it is very lightweight and aesthetically pleasing.

### (a) The decision matrix
<!-- q: open id="54a95695" marks="6" -->

Construct a decision matrix, assigning a score (1 to 10) for each alternative based on the descriptions given. (6 marks)

<details><summary>Solution</summary>

A higher score is always better, so 10 for cost means *cheapest*.

| Criterion | Weight | A | B | C | D |
| --- | --- | --- | --- | --- | --- |
| Accuracy | 0.35 | 9 | 6 | 7 | 4 |
| Battery life | 0.25 | 4 | 9 | 7 | 4 |
| Cost-effectiveness | 0.20 | 3 | 8 | 6 | 10 |
| Comfort and aesthetics | 0.20 | 8 | 3 | 6 | 9 |

**The layout (2 marks):** criteria in rows, concepts in columns, and the weights adding up to 1.

**The scores (4 marks, 1 for each concept).** Your numbers can differ, but the order in each row must follow the descriptions. For accuracy, A is highest and D is lowest. For battery life, B is highest. For cost, D is highest and A is lowest. For comfort, B is lowest.

**Revise:** [[engineering-design-and-prototyping/13-concept-selection-3|Concept Selection 3: The Decision Matrix and AHP]].

</details>

### (b) The weighted scores
<!-- q: open id="1463c8d8" marks="8" -->

Compute the weighted scores for each alternative. (8 marks)

(If you're marking your own scores from (a), follow the same steps with your numbers.)

<details><summary>Solution</summary>

The four products in each line are accuracy, battery, cost and comfort, in that order.

**Concept A (2 marks):**

$$\begin{aligned}
\text{Score} &= \text{sum of (weight} \times \text{score)} &&\text{put the values in} \\
\text{Score} &= (0.35 \times 9) + (0.25 \times 4) + (0.20 \times 3) + (0.20 \times 8) &&\text{multiply} \\
\text{Score} &= 3.15 + 1.00 + 0.60 + 1.60 &&\text{add} \\
\text{Score} &= \mathbf{6.35}
\end{aligned}$$

**Concept B (2 marks):**

$$\begin{aligned}
\text{Score} &= \text{sum of (weight} \times \text{score)} &&\text{put the values in} \\
\text{Score} &= (0.35 \times 6) + (0.25 \times 9) + (0.20 \times 8) + (0.20 \times 3) &&\text{multiply} \\
\text{Score} &= 2.10 + 2.25 + 1.60 + 0.60 &&\text{add} \\
\text{Score} &= \mathbf{6.55}
\end{aligned}$$

**Concept C (2 marks):**

$$\begin{aligned}
\text{Score} &= \text{sum of (weight} \times \text{score)} &&\text{put the values in} \\
\text{Score} &= (0.35 \times 7) + (0.25 \times 7) + (0.20 \times 6) + (0.20 \times 6) &&\text{multiply} \\
\text{Score} &= 2.45 + 1.75 + 1.20 + 1.20 &&\text{add} \\
\text{Score} &= \mathbf{6.60}
\end{aligned}$$

**Concept D (2 marks):**

$$\begin{aligned}
\text{Score} &= \text{sum of (weight} \times \text{score)} &&\text{put the values in} \\
\text{Score} &= (0.35 \times 4) + (0.25 \times 4) + (0.20 \times 10) + (0.20 \times 9) &&\text{multiply} \\
\text{Score} &= 1.40 + 1.00 + 2.00 + 1.80 &&\text{add} \\
\text{Score} &= \mathbf{6.20}
\end{aligned}$$

![Stacked bars of the weighted scores: A 6.35, B 6.55, C 6.60 and D 6.20, each split into accuracy, battery, cost and comfort](../../engineering-design-and-prototyping/images/ssg532-m2-scores.svg)

**Revise:** [[engineering-design-and-prototyping/13-concept-selection-3|Concept Selection 3: The Decision Matrix and AHP]].

</details>

### (c) The recommendation
<!-- q: open id="c733a5c6" marks="6" -->

Recommend the best concept, and justify your option. (6 marks)

<details><summary>Solution</summary>

**The choice (1 mark):** Concept C, with the highest weighted score, 6.60. (If your scores gave another winner, recommend that one.)

**The reasons (3 marks, 1 each):**

1. It has no weak spot: its lowest score is 6, while A, B and D each score 4 or less on something.
2. It is good at the two things that matter most. Accuracy and battery life carry 60% of the weight, and it scores 7 on both.
3. It suits athletes. A's battery may die during a long event, B is too bulky to run with, and D's readings can't be trusted.

**Be honest about the gap (2 marks, 1 each):**

1. C beats B by only 0.05, so a small change in one score could swap them. Check the scores and weights again before spending money.
2. Build prototypes of C and B, let athletes wear them, and borrow what works, such as a larger battery from B.

**Revise:** [[engineering-design-and-prototyping/13-concept-selection-3|Concept Selection 3: The Decision Matrix and AHP]], [[engineering-design-and-prototyping/11-concept-selection-1|Concept Selection 1: The Pugh Matrix]].

</details>

## Question 4

An automobile manufacturer is designing a next-generation electric vehicle (EV) charging station that reduces charging time and optimizes energy efficiency.

### (a) TRIZ and a contradiction
<!-- q: open id="89b0d7d3" marks="6" -->

Explain how TRIZ (Theory of Inventive Problem Solving) can be applied to overcome a key engineering contradiction in EV charging (e.g., fast charging vs. battery lifespan). (6 marks)

<details><summary>Solution</summary>

**What TRIZ is (1 mark):** a method that uses 40 inventive principles, found by studying many patents, to solve a problem without settling for a compromise.

**What a contradiction is (1 mark):** improving one thing makes another worse. Here a high current charges the car quickly, but it heats the battery, and heat shortens the battery's life.

**The steps (4 marks, 1 each):**

1. **State the contradiction:** we want to improve *charging speed*, and *battery life* gets worse.
2. **Make it general:** speed gets better, while harmful heat goes up.
3. **Look up the principles** that have solved that kind of contradiction before, using the contradiction matrix. Dynamicity, feedback and preliminary action are useful ones here.
4. **Turn the principle into a real solution** for the charger, then check that both sides are satisfied.

**Revise:** [[engineering-design-and-prototyping/08-concept-generation-1#Solving a contradiction from start to finish|Solving a contradiction from start to finish]].

</details>

### (b) Two TRIZ principles
<!-- q: open id="325ee7ed" marks="7" -->

Apply at least two TRIZ principles to propose an innovative improvement for the charging system. (7 marks)

<details><summary>Solution</summary>

**Two principles, each applied (6 marks, 3 each: 1 for the principle, 1 for the idea, 1 for how it removes the contradiction):**

1. **Preliminary action (principle 9):** do part of the job in advance. The car tells the charger it is on its way, and cools or warms its battery to the best temperature before it arrives. The battery can then take a high current with less damage.
2. **Feedback (principle 23):** measure, and adjust. Sensors read the battery's temperature and voltage many times a second, and the charger lowers the current when a cell gets hot. It is fast when that is safe, and gentle when it is not.

*Other good ones:* **dynamicity (15)**, starting with a high current and tapering it off as the battery fills; **segmentation (1)**, charging the battery in separate blocks.

**Together (1 mark):** the car arrives with its battery ready, gets a strong first burst, and the current is controlled to the end. The charge is quicker, and the battery is protected.

**Revise:** [[engineering-design-and-prototyping/08-concept-generation-1#Step 3: finding the principles|Finding the TRIZ principles]], [[engineering-design-and-prototyping/08-concept-generation-1#Step 4: the new design, and checking both sides|The new design, and checking both sides]].

</details>

### (c) A refinement strategy
<!-- q: open id="3327141a" marks="7" -->

Develop a concept refinement strategy, considering safety, efficiency, and user experience. (7 marks)

<details><summary>Solution</summary>

**The method (3 marks, 1 each):**

1. **Functional decomposition:** split "charge the car" into connect, check, supply power, control heat, take payment and disconnect.
2. **Design structure matrix:** mark which parts affect each other. The cooling system touches the cable, the power unit and the controller, so it gets attention first.
3. **Quality function deployment (QFD):** link what drivers want ("quick", "safe in the rain") to things you can measure, such as minutes and current leakage.

**The three concerns (3 marks, 1 each):**

- **Safety:** no power until the plug locks; an emergency stop; protection from shock and rain.
- **Efficiency:** better power electronics, and solar panels with a battery at the station to cut the load on the grid.
- **User experience:** a light cable, a screen that shows the minutes left, and simple payment.

**Repeat (1 mark):** prototype, test with real drivers, and refine again until the targets are met.

**Revise:** [[engineering-design-and-prototyping/14-concept-refinement|Concept Refinement]], [[engineering-design-and-prototyping/15-the-house-of-quality|The House of Quality]].

</details>

## Question 5

A technology firm is designing an autonomous delivery drone for urban logistics. The initial set of requirements provided by the stakeholders contains ambiguities and inconsistencies. The given requirements are:

1. The drone should be lightweight and should be able to carry heavy loads.
2. The system should be safe.
3. The drone should be able to fly fast and efficiently.
4. The battery should last as long as possible.
5. The drone should be cheap but high quality.
6. The drone should function in all weather conditions.
7. The control software should be user-friendly and error-free.
8. The drone should deliver within 15 minutes for all deliveries.

### (a) What is wrong with them
<!-- q: open id="fbac97d9" marks="6" -->

Identify at least four major issues with the given requirements. (6 marks)

<details><summary>Solution</summary>

**Any four, each with its example (6 marks, 1½ each):**

1. **Vague words:** "lightweight", "heavy", "fast" and "safe" mean different things to different people (1, 2, 3).
2. **Can't be measured:** "as long as possible" has no number, so no test can pass or fail it (4).
3. **They conflict:** light but carrying heavy loads (1); cheap but high quality (5); fast but efficient (3).
4. **Impossible to meet:** "all weather" would include a storm, and "error-free" software can't be proved (6, 7).
5. **Two requirements in one:** "user-friendly and error-free" needs two separate tests (7).
6. **Missing conditions:** 15 minutes over what distance, and with what load? (8)

**Revise:** [[engineering-design-and-prototyping/06-requirements-and-requirement-writing#Finding the faults|Finding the faults]].

</details>

### (b) Sorting them into types
<!-- q: open id="0de57fa0" marks="8" -->

Classify each requirement into Functional, Performance, Environmental, or Regulatory categories and suggest missing requirement types, if any. (8 marks)

<details><summary>Solution</summary>

**The classification (5 marks; take off about half a mark for each one you can't defend):**

| Requirement | Type | Why |
| --- | --- | --- |
| 1. Light, carries heavy loads | Functional and performance | Carrying is a function; how much is performance |
| 2. Safe | Regulatory | Safety is set by aviation law and standards |
| 3. Fast and efficient | Performance | How well it flies |
| 4. Battery lasts long | Performance | How long it flies |
| 5. Cheap but high quality | None of the four | It is a cost constraint |
| 6. All weather | Environmental | The conditions it must survive |
| 7. User-friendly, error-free | Performance | How well the software works |
| 8. Within 15 minutes | Performance | How quickly it delivers |

**What is missing (3 marks, 1 each for any three):**

1. **Regulatory:** permission to fly over a city, height limits and no-fly zones.
2. **Functional:** avoiding obstacles, landing itself when the battery is low, and releasing the parcel.
3. **Interface:** how it talks to the order system and to its charging station.
4. **Security and privacy:** protection from hackers, and rules for its camera.
5. **Maintenance:** how quickly parts can be changed.

**Revise:** [[engineering-design-and-prototyping/06-requirements-and-requirement-writing#Sorting them, and finding what is missing|Sorting requirements, and finding what is missing]].

</details>

### (c) Rewriting them
<!-- q: open id="c899d715" marks="6" -->

Rewrite the requirements in a clear, measurable, and unambiguous format. (6 marks)

<details><summary>Solution</summary>

**(6 marks: ¾ for each one that has a number or a yes/no test.)** The numbers are examples. In a real project the stakeholders agree them.

1. The drone must have a mass of at most 5 kg without its load, and must carry a load of up to 2 kg.
2. The drone must land itself safely if one motor fails or if it loses contact with the operator.
3. The drone must fly at 15 metres per second or more with a 2 kg load, in still air.
4. The battery must give at least 30 minutes of flight with a 2 kg load.
5. Each drone must cost at most ₦2,500,000 to make, and must complete 1,000 flights without a major repair.
6. The drone must work from 5 °C to 45 °C, in light rain, and in wind of up to 10 metres per second.
7. A new operator must be able to plan a delivery after 1 hour of training; and the software must complete 999 of every 1,000 test flights without a fault.
8. The drone must deliver within 15 minutes to any address within 5 km.

*Check that they agree with each other:* at 15 metres per second, 5 km takes $5000 \div 15 = 333$ seconds, about 5.6 minutes. That fits inside the 15 minutes in number 8, and the trip there and back fits inside the 30 minutes in number 4.

**Revise:** [[engineering-design-and-prototyping/06-requirements-and-requirement-writing#Rewriting them|Rewriting requirements]], [[engineering-design-and-prototyping/06-requirements-and-requirement-writing#Checking that the new numbers agree|Checking that the new numbers agree]].

</details>

## About this mock exam

These are the five questions of the 2024/2025 first semester paper, in the paper's own words, with its marks. The paper gives no numbers for Question 3's scores or Question 5's rewritten requirements, so those are ours, and so is the way each answer's marks are shared out. The numbers, marks and links are checked by `scripts/diagrams/ssg532_mocks.py`, which also draws the bar chart.
