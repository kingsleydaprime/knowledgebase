---
id: 93fb7924-f5df-4991-85d4-215eb4dfeee5
---

# Projects 2: Tools, Roles, Charters and Contracts

**Most projects that fail don't fail because of bad engineering, but because somebody didn't tell somebody.**

## Before you start
<!-- bite: b8527f9b-5333-4dd6-a25a-db7c7eec1742 -->

You should know what a project is and its three objectives from [[engineering-economics/37-projects-1|Projects 1]].

By the end of this lesson you can:

1. break a project down and draw it on a Gantt chart;
2. tell monitoring from evaluation, and find a variance;
3. describe the roles of a project manager;
4. say what a project charter does;
5. say who carries the risk in each type of contract;
6. answer the capital-budgeting terms that came out in the 2017/2018 exam.

## What project tools are
<!-- bite: d56162f0-d7f4-45c9-a838-00da3275e365 -->

You must build a hostel. Where do you begin? The whole thing is too big to hold in your head. So you cut it into pieces, put the pieces on a calendar, give each one to a person, and check every week.

That's the whole of project management: **cut, schedule, share, check**. Each has its own tool.

> **Project management is the use of knowledge, skills, tools and techniques to plan, carry out and control a project so that it meets its objectives.**

## Think of it like this
<!-- bite: 27a98839-9394-48b7-9aa9-02358448ddad -->

Your family is cooking for a party of 200. Mummy makes a list of the food, decides what to cook first, and gives each cousin a job. Then she walks around all morning, tasting and asking, "Is the rice ready?" She's a project manager, and she has never seen a Gantt chart.

**Where the picture stops working.** She can see everybody from the kitchen door. On a big project, people are in different towns, so everything must be written down.

## Terms used in project management
<!-- bite: cf579f35-14de-4d14-9574-d851296002bd -->

1. **WBS (work breakdown structure)**: This is the project cut into smaller and smaller pieces.
2. **Gantt chart**: This is also known as a **bar chart**. It shows each activity as a bar on a calendar.
3. **Responsibility chart**: This is also known as a **responsibility matrix**. It is a table that shows who does what.
4. **Critical path**: This is the longest chain of activities that must follow each other. If one of them is late, the whole project is late.
5. **Variance**: This is the difference between what happened and what was planned.
6. **Scope**: This is everything the project must do, and nothing more.

## Cutting the work: the WBS
<!-- bite: 5ed01262-702d-4dac-8516-7021084b82b1 -->

Take the hostel. Cut it into foundation, walls, roof, plumbing and electrics. Then cut the foundation again: dig, pour the concrete, protect it from water.

When do you stop? When you can say **who** will do the piece and **how much** it will cost.

> **A work breakdown structure divides a large, complex project into smaller, more manageable units.**

![A work breakdown structure for a hostel project: the whole project at the top split into foundation, walls, roof, plumbing and electrics below, each of which splits further into its own tasks](images/ee-38-wbs.svg)

Cut the **work**, not the people. "The engineering department" is not a piece of a hostel.

## Worked example 1: cutting the plumbing
<!-- bite: 29778aab-9815-4637-9c01-f1fb8c04c371 -->

**The question.** One box in the hostel's WBS is "plumbing". Cut it into smaller units, and check that you can stop.

**The rule.** Cut until each unit has one owner and one cost.

| Unit | Who | Cost (₦) |
| --- | --- | --- |
| Lay the pipes | Musa | 1,200,000 |
| Fix the toilets and sinks | Ngozi | 900,000 |
| Test for leaks | Musa | 100,000 |

Every unit has a name and a cost, so **stop here**. Now you also know the cost of the whole box:

$$\begin{aligned}
\text{Plumbing} &= \text{pipes} + \text{toilets and sinks} + \text{testing} &&\text{put the values in} \\
\text{Plumbing} &= 1{,}200{,}000 + 900{,}000 + 100{,}000 &&\text{add} \\
\text{Plumbing} &= \mathbf{2{,}200{,}000}
\end{aligned}$$

That's the detailed estimate of [[engineering-economics/20-cost-estimation-2|Cost Estimation 2]]. The WBS is where it comes from. And the middle column is already a small responsibility chart.

## Scheduling: the Gantt chart
<!-- bite: 50645543-76c0-4820-894c-657c9ed3e2ed -->

> **A Gantt chart shows the activities of a project as bars against time, and is used to plan and report progress.**

The bars start and end on their dates. Bars above each other happen at the same time.

For bigger projects, there are two network methods, **PERT** (Program Evaluation and Review Technique) and **CPM** (Critical Path Method). They draw which activity must wait for which.

## Worked example 2: how long will the hostel take?
<!-- bite: 01de6608-379e-42ea-8075-36bac86d040d -->

**The question.** The foundation takes weeks 1 to 2, the walls weeks 3 to 6, the plumbing weeks 5 to 7, the electrics weeks 6 to 8 and the roof weeks 7 to 8. The roof must wait for the walls, and the walls for the foundation. How long is the project, and which activities decide it?

**The rule.** Find the longest chain of activities that wait for each other, and add up their weeks.

![A simple Gantt chart in weeks: foundation weeks 1 to 2, walls 3 to 6, plumbing 5 to 7, electrics 6 to 8 and roof 7 to 8, with plumbing and electrics overlapping the walls, and the foundation-to-roof chain finishing the project at week 8](images/ee-38-gantt.svg)

$$\begin{aligned}
\text{Project time} &= \text{foundation} + \text{walls} + \text{roof} &&\text{put the values in} \\
\text{Project time} &= 2 + 4 + 2 &&\text{add} \\
\text{Project time} &= \mathbf{8}
\end{aligned}$$

**8 weeks**, decided by the foundation, the walls and the roof. That's the **critical path**. If the foundation is one week late, the hostel is one week late. If the plumbing is one week late, it still ends in week 8, so you can breathe.

## Checking: monitoring and evaluation
<!-- bite: ae0e3288-fb32-4627-8007-c30121fe19a2 -->

1. **Monitoring** is collecting information **while** the work goes on, and comparing it with the plan. It asks, "Are we on plan?"
2. **Evaluation** judges the worth of the work. It asks, "Was it worth it?"
3. **Cost control** is keeping the spending inside the budget.
4. A **post-implementation review** looks at every step again at the end.

When you taste the soup while it's cooking, that's monitoring. When the guests taste it, that's evaluation, and it's too late to add salt.

## Worked example 3: week 6
<!-- bite: d167bd68-6b25-4ee3-88ce-02004d6794ac -->

**The question.** By week 6, the plan says that ₦9,000,000 should have been spent. The team has spent ₦10,500,000. What is the variance? Is this monitoring or evaluation?

**The formula.** $\text{Variance} = \text{actual} - \text{planned}$

**What we know:** actual = ₦10,500,000, planned = ₦9,000,000. **What we want:** the variance = ?

$$\begin{aligned}
\text{Variance} &= \text{actual} - \text{planned} &&\text{put the values in} \\
\text{Variance} &= 10{,}500{,}000 - 9{,}000{,}000 &&\text{subtract} \\
\text{Variance} &= \mathbf{1{,}500{,}000}
\end{aligned}$$

![At week 6 the plan is 9 million naira and the actual spending is 10.5 million, which is 1.5 million over](images/ees-38-week-six.svg)

They're **₦1,500,000 over** the plan. The work is still going on, so this is **monitoring**, and there's still time to do something. (Some books subtract the other way round, so always write "over" or "under" beside your number.)

## The project manager
<!-- bite: 08fb56f8-9dea-442b-8c5d-54a00aa4b7f7 -->

A project manager is a planner, an organiser, a coach and a leader. The exam once offered "footballer" as an option. Don't choose it.

1. **Leading:** working with people and through them to reach the goal. This is the central role.
2. **Staffing:** finding the right people for each part.
3. **Motivating:** keeping people going when it's hard.
4. **Negotiating:** agreeing with suppliers, workers and the client.
5. **Coordinating** and **integrating:** making all the parts fit into one whole.

A **functional manager** is different. That person runs one department, such as accounts, all year round.

## Communication
<!-- bite: 3e58ff75-1293-4488-b545-8a7b37659cca -->

If the exam asks for the **most critical** role for success, the answer is **communication**.

Think about how projects fail. The client changed the door, and the carpenter didn't hear about it. The mason saw a crack, but was afraid to say so.

**Vertical communication** goes down, from managers to workers, and also **up**. The second one is the one that saves buildings. And the more complex and uncertain the project is, the more information people need.

## The project charter
<!-- bite: b7ba0cd5-c837-4177-8f19-d2e187527521 -->

> **A project charter is the document that formally authorises a project and gives the project manager authority to use resources for it.**

To **authorise** means to give permission officially. Before the charter, it's only an idea that people talk about. After it, the project exists.

The charter mentions what the project is. The **detailed scope statement**, with everything that must be done, is a **separate** document. Examiners like that sentence.

## Contracts: who carries the risk?
<!-- bite: 1d9d1865-e5f4-4e7f-8afd-60e80ae77e5e -->

The person who pays is the **buyer**. The person who does the work is the **seller**, also called the contractor or the supplier.

| Contract | What the buyer pays | Who suffers if it costs more |
| --- | --- | --- |
| **Fixed price** (lump sum) | one price for the whole job | the **seller** |
| **Cost plus** | all the real costs, plus a fee | the **buyer** |
| **Time and materials** | hours worked and materials used, at agreed prices | mostly the **buyer** |

When do you use each? If the job is clear, use a fixed price. If nobody knows what's under the ground, no wise seller will accept a fixed price, so use cost plus. For a small repair, use time and materials.

## Worked example 4: the job that cost more
<!-- bite: e0976932-7fee-4f96-ab61-d924ca3c20d6 -->

**The question.** A job was expected to cost ₦50,000,000, but it really costs ₦56,000,000. (a) With a fixed price of ₦50,000,000, what does the seller gain or lose? (b) With cost plus a fee of 10%, what does the buyer pay?

**The formulas.** (a) $\text{Seller's result} = \text{price} - \text{real cost}$, and (b) $\text{Buyer pays} = \text{real cost} + \text{fee}$

**(a) Fixed price:**

$$\begin{aligned}
\text{Seller's result} &= \text{price} - \text{real cost} &&\text{put the values in} \\
\text{Seller's result} &= 50{,}000{,}000 - 56{,}000{,}000 &&\text{subtract} \\
\text{Seller's result} &= \mathbf{-6{,}000{,}000}
\end{aligned}$$

**(b) Cost plus:** the fee is 56,000,000 × 0.10 = ₦5,600,000.

$$\begin{aligned}
\text{Buyer pays} &= \text{real cost} + \text{fee} &&\text{put the values in} \\
\text{Buyer pays} &= 56{,}000{,}000 + 5{,}600{,}000 &&\text{add} \\
\text{Buyer pays} &= \mathbf{61{,}600{,}000}
\end{aligned}$$

![The job costs 6 million naira more than expected. Fixed price: the seller loses 6 million. Cost plus 10 percent: the buyer pays 61.6 million and the seller earns 5.6 million](images/ees-38-contracts.svg)

With a fixed price, the **seller loses ₦6 million**. With cost plus, the **buyer pays ₦61.6 million** and the seller still earns the fee. The extra cost didn't disappear. The contract only decides whose pocket it comes from.

## Money terms from the exam
<!-- bite: 50f89190-c321-4a49-a3ac-d970a0a1cb45 -->

The 2017/2018 paper mixed these with the project questions:

1. **Current assets** are cash, and things that will become cash within a year: money that customers owe you, goods in the store and expenses paid early.
2. **Fixed assets** are things you use for years, such as land and machines. There are also **investment assets**, such as shares. There's **no** such thing as a "recurrent asset".
3. **Divestment** is selling or closing a part of the business. It's the opposite of investment.
4. **Total sales** is the value of everything sold, for cash or on credit.
5. **Time preference for money:** people prefer ₦1,000,000 now to ₦1,000,000 later.
6. **Internal rate of return:** the rate that makes the present value of the money coming in equal to the present value of the money going out.
7. **Which methods respect the timing of the money?** NPV and IRR. The simple payback period and the accounting rate of return don't.

## Common pitfalls
<!-- bite: 47268344-44f3-4ab6-88fc-10f641a25895 -->

1. **Cutting the WBS by departments.** Cut the work.
2. **Adding all the bars of the Gantt chart to get the time.** Bars at the same time overlap. Follow the longest chain.
3. **Mixing up monitoring and evaluation.** During the work, or judging its worth.
4. **Putting the detailed scope in the charter.** It's a separate document.
5. **Mixing up who carries the risk.** Fixed price: the seller. Cost plus: the buyer.
6. **Finding the 10% fee from the expected cost.** In cost plus, this question uses the **real** cost.

## Limits: tools don't build hostels
<!-- bite: a532a71f-e942-49b8-9f28-7ef8da6672dd -->

1. **A chart is a promise, not a fact.** Rain doesn't read Gantt charts. Update yours every week.
2. **A charter gives authority, but not money or people.** You still have to find those.
3. **Every contract has a temptation.** With a fixed price, the seller may use weak materials to save money. With cost plus, the seller has no reason to save. So whichever you choose, visit the site.

## Check your understanding
<!-- bite: 5cf7c3ed-7286-4cba-8180-400ec646b770 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a19dc9b8" -->
   Which tool breaks a large, complex project into smaller, more manageable units?

   - [x] Work breakdown structure
   - [ ] Gantt chart
   - [ ] Project charter
   - [ ] Responsibility chart

   <details><summary>Answer</summary>

   The work breakdown structure (WBS).

   </details>

2. <!-- q: mcq id="997521d8" -->
   A team leader needs to show which engineer is responsible for each task on a project. Which chart suits best?

   - [ ] Gantt chart
   - [x] Responsibility (matrix) chart
   - [ ] Work breakdown structure
   - [ ] P/V chart

   <details><summary>Answer</summary>

   The responsibility (matrix) chart, which shows who is responsible for which task.

   </details>

3. <!-- q: mcq id="c8ef0f17" -->
   Which document formally authorises a project and outlines the project manager's authority?

   - [ ] The scope statement
   - [x] The project charter
   - [ ] The Gantt chart
   - [ ] The contract

   <details><summary>Answer</summary>

   The project charter. The detailed scope statement is a separate document.

   </details>

4. <!-- q: mcq id="06b6aa10" -->
   Under which contract type does the seller carry the risk if the job costs more than expected?

   - [x] Fixed price (lump sum)
   - [ ] Cost plus
   - [ ] Time and materials

   <details><summary>Answer</summary>

   Fixed price: the seller agreed one price, so any overrun comes out of the seller's profit. Under cost plus, the buyer pays actual costs.

   </details>

5. <!-- q: mcq id="2ef1eec8" -->
   Which of these is NOT a category of asset?

   - [ ] Current assets
   - [ ] Fixed assets
   - [ ] Investment assets
   - [x] Recurrent assets

   <details><summary>Answer</summary>

   "Recurrent asset" is not a category. Assets are current, fixed and investment assets.

   </details>

6. <!-- q: mcq id="f2c30905" -->
   Which is the most critical role of a project manager for project success?

   - [ ] Staffing
   - [x] Communication
   - [ ] Cost control
   - [ ] Negotiation

   <details><summary>Answer</summary>

   Communication. The greater the complexity and uncertainty, the greater the need for information.

   </details>

## Check your understanding: worked problems
<!-- bite: ffc151ab-fad8-4dae-bab7-6f13b011f069 -->

Take a pen, a paper and a calculator for these.

1. <!-- q: mcq id="454f1977" -->
   A software team breaks its system into modules (login, payments, reports), each assigned to a sub-team with its own estimate. Which tool is this?

   - [x] Work breakdown structure
   - [ ] Gantt chart
   - [ ] Project charter
   - [ ] Responsibility chart

   <details><summary>Answer</summary>

   The work breakdown structure: large work split into smaller manageable units. Scheduling them is the Gantt chart's job, a different tool.

   </details>

2. <!-- q: mcq id="6ff0f264" -->
   Mid-project, a weekly report compares actual spend and progress with the plan so corrective action can be taken. Which control activity is this?

   - [ ] Evaluation
   - [x] Monitoring
   - [ ] Post-implementation review only
   - [ ] Selection

   <details><summary>Answer</summary>

   Monitoring: systematic comparison with plan *during* the work to find variance. Evaluation judges worth afterwards.

   </details>

3. <!-- q: exact id="3556c6e0" answer="88000000" accept="88,000,000|₦88,000,000|₦88M|88M|₦88 million|88 million" -->
   Under a cost-plus contract with a 10% fee, a job's actual costs come to ₦80 million. What does the buyer pay in total, in naira?

   <details><summary>Answer</summary>

   The fee is 80,000,000 × 0.10 = ₦8,000,000.

   $$\begin{aligned}
   \text{Buyer pays} &= \text{real cost} + \text{fee} &&\text{put the values in} \\
   \text{Buyer pays} &= 80{,}000{,}000 + 8{,}000{,}000 &&\text{add} \\
   \text{Buyer pays} &= \mathbf{88{,}000{,}000}
   \end{aligned}$$

   </details>

## Before moving on
<!-- bite: 370269b3-14dd-4ecf-9d83-a093d3c254dc -->

You can cut a project into pieces, put it on a calendar, check it, and choose a contract. If you can explain why you taste the soup before the guests do, move on.

That's the end of the GEG 501 topics. To practise, open the [[engineering-economics/geg-501-question-bank|GEG 501 question bank]].

**Next:** [[engineering-economics/39-replacement-and-retention-analysis|Replacement and Retention Analysis]]. Projects bring machines, and machines get old. Your generator now drinks more oil than fuel. Do you repair it again, or is it time to let it go?

## Related
<!-- bite: a4ce6102-c7f5-43f9-9d02-9bd488548468 -->

- [[engineering-economics/37-projects-1|Projects 1]]: what a project is.
- [[engineering-economics/21-cost-estimation-3|Cost Estimation 3]]: scope creep.
- [[engineering-economics/18-depreciation-4|Depreciation 4]]: the accounting rate of return.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: 0838a534-ecf8-40a6-8691-9b6a7eac3100 -->

Part 2 of 2 on projects.

**Level:** Beginner.

**Covers:** the work breakdown structure, the Gantt chart and the critical path, monitoring and evaluation, the project manager's roles, the project charter, the types of contract and the exam's money terms, with four worked examples.

**Source:** general knowledge, from section 14.3 of the author's own GEG 501 note, which was written for the 2017/2018 paper. The lecture materials don't cover this topic. The amounts are made-up numbers.
