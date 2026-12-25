---
id: 93fb7924-f5df-4991-85d4-215eb4dfeee5
---

# Projects 2: Tools, Roles, Charters and Contracts

**Project management tools, roles, charters and contracts are what keep a project on time, on budget and to quality.**

## Before you start
<!-- bite: b8527f9b-5333-4dd6-a25a-db7c7eec1742 -->

You should know what a project is and the levels of plan from [[engineering-economics/37-projects-1|Projects 1]].

After this lesson you will be able to:

1. describe the tools for planning, scheduling and control, and tell monitoring from evaluation;
2. describe the project manager's roles, and why communication matters most;
3. explain the project charter and the common contract types, and use the capital-budgeting terms from the 2017/2018 paper.

## What the tools are for
<!-- bite: d56162f0-d7f4-45c9-a838-00da3275e365 -->

A project is three objectives pulling apart. Which tools keep them together? Remember the three objectives from [[engineering-economics/37-projects-1|lesson 37]]: quality, time and cost? Every tool in this lesson exists to keep one of them on track. Some break the work down, some put it on a calendar, some say who does what, and some check progress against the plan.

## Think of it like this
<!-- bite: 27a98839-9394-48b7-9aa9-02358448ddad -->

Driving from Lagos to Kano, you break the trip into legs (WBS), pin each leg to the hours it should take (Gantt), assign who drives each leg (responsibility chart), and check the fuel gauge against the plan as you go (monitoring). Project tools are that journey discipline, formalised: break down, schedule, assign, watch. The charter is the trip approval — who authorised the journey and who is in charge — and the contract is whether the driver is paid a flat fee or by the litre.

**Where the analogy stops working.** Roads do not add scope mid-journey; clients do. And a fuel gauge reads the present, where monitoring must also forecast the finish — variance today, projected overrun tomorrow, judgement at evaluation.

## Terms used in project tools and contracts
<!-- bite: cf579f35-14de-4d14-9574-d851296002bd -->

1. **Work breakdown structure (WBS)**: This is breaking a large project into smaller manageable units, level by level, such as hostel → foundation, walls, roof, plumbing, electrics.
2. **Gantt (bar) chart**: This shows activities against time, used to plan and report progress.
3. **Responsibility chart**: This is also called a responsibility matrix. It shows who is responsible for which task.
4. **Monitoring**: This is systematic collection and analysis of information as work progresses, comparing performance with plan to find the **variance**.
## Terms used in project tools continued: control and contracts
<!-- bite: 4e0d273d-7d51-445c-8fa2-e66ed1c02270 -->

5. **Evaluation**: This judges the worth of the activity after the fact — "was it worth it?", against monitoring's live "are we on plan?".
6. **Project charter**: This formally authorises the project, outlines the manager's authority and refers to the project description; the detailed scope statement is separate.
7. **Contract types**: These are fixed price/lump sum (seller carries overrun risk), cost plus (buyer pays actual costs plus a fee, carrying the risk), and time and materials (buyer pays hours and materials at agreed rates).

## Tools for planning and scheduling
<!-- bite: 7aebf15d-5e7e-4c15-8b14-a47cf7e1d6b6 -->

- **Work breakdown structure (WBS):** breaks a large, complex project into smaller, more manageable units. A hostel splits into foundation, walls, roof, plumbing, electrics; each of those splits again.
- **Gantt (bar) chart:** shows activities against time; used to plan and report progress.
- **Responsibility (matrix) chart:** shows who is responsible for which task; useful when allocating tasks to different people in a team.
- **PERT and CPM:** network techniques for planning and control ([[engineering-economics/35-capital-budgeting-1|lesson 35]]).

## Worked example 1: breaking the hostel down (WBS)
<!-- bite: 5ed01262-702d-4dac-8516-7021084b82b1 -->

**Formula.** Split the project into units, then split each unit again until tasks are assignable and estimable.

**Knowns:** a student hostel project. **Want:** its work breakdown $=?$

**Put in the values:** level 1 is the hostel itself; level 2 splits it into **foundation, walls, roof, plumbing, electrics** — each of those splits again (foundation → excavation, footing concrete, damp-proof course; plumbing → pipes, sanitary fittings, testing). Stop splitting when a unit has one owner and one estimable cost: that is what makes the Gantt chart and responsibility chart below possible at all.

![A work breakdown structure for a hostel project: the whole project at the top split into foundation, walls, roof, plumbing and electrics below, each of which splits further into its own tasks](images/ee-38-wbs.svg)

## Worked example 2: the hostel on a Gantt chart
<!-- bite: 01de6608-379e-42ea-8075-36bac86d040d -->

**Formula.** Plot each WBS activity against weeks; the finish date is the end of the longest dependency chain.

**Knowns:** foundation weeks 1–2, walls 3–6, plumbing 5–7, electrics 6–8, roof 7–8. **Want:** project duration $=?$

**Put in the values:** plumbing starts only once walls are partly up (week 5) and electrics overlap plumbing, but the roof cannot close until walls and electrics are done — the foundation → walls → roof chain runs $2 + 4 + 2 = \mathbf{8}$ weeks by the chart's week marks (roof finishing at the end of week 8). Slip the foundation by a week and the whole chain slips: that is what makes it critical, and what the Gantt chart exists to show at a glance.

## Seeing worked example 2
<!-- bite: b7084442-5fca-44a8-b340-b07d4174fac4 -->

![A simple Gantt chart in weeks: foundation weeks 1 to 2, walls 3 to 6, plumbing 5 to 7, electrics 6 to 8 and roof 7 to 8, with plumbing and electrics overlapping the walls, and the foundation-to-roof chain finishing the project at week 8](images/ee-38-gantt.svg)

## Tools for control
<!-- bite: ae0e3288-fb32-4627-8007-c30121fe19a2 -->

- **Cost control:** the process of controlling cost-related items; it follows the cost management plan and the budget.
- **Monitoring:** a deliberate, systematic collection and analysis of information as the project progresses, to check efficiency and effectiveness. Performance is compared with the plan to find the **variance**.
- **Evaluation:** judges the worth of the activity.
- **Post-implementation review:** control begins early in planning and ends late with a thorough review of every step.

Monitoring asks "are we on plan?" while the work is going on. Evaluation asks "was it worth it?".

## Worked example 3: monitoring finds the variance
<!-- bite: d167bd68-6b25-4ee3-88ce-02004d6794ac -->

**Formula.** Variance $=$ actual $-$ planned (positive cost variance means overrunning).

**Knowns:** by week 6 the hostel plan says ₦9,000,000 should have been spent; ₦10,500,000 has actually been spent. **Want:** the cost variance $=?$, and is this monitoring or evaluation?

**Put in the values:** variance $= 10{,}500{,}000 - 9{,}000{,}000 = \mathbf{+₦1{,}500{,}000}$ over plan, found *during* the work — that is **monitoring** ("are we on plan?"), triggering corrective action while correction is still cheap. **Evaluation** is the later, separate judgement ("was it worth it?") at completion or review. Confusing the two — reporting variances only at the end — turns monitoring into an autopsy.

## The project manager's roles
<!-- bite: 08fb56f8-9dea-442b-8c5d-54a00aa4b7f7 -->

The project manager acts as a planner, an organiser, a coach and a leader (not a footballer!). **Leading** is a central role: working with and through others to achieve the project's objectives.

- **Staffing** means filling the project with qualified people who can take responsibility for specific parts.
- Managers also act as **motivator** (when the work is hard), negotiator and coordinator.
- They must practise the art of **integration** to build a good plan: pulling every part into one whole.
- **Functional management** controls resources and manages a business unit.

## Communication
<!-- bite: 3e58ff75-1293-4488-b545-8a7b37659cca -->

**Communication** is the most critical role for project success.

**Vertical communication** passes information on policies down and gives staff a way to respond up. The greater the complexity and uncertainty, the greater the need for **information**.

Most failed projects didn't fail for lack of engineering. Someone didn't know about a change, or a problem wasn't reported up in time.

## The project charter
<!-- bite: b7ba0cd5-c837-4177-8f19-d2e187527521 -->

The **project charter** formally authorises the project and gives it existence. It outlines the project manager's authority and refers to the project description.

The detailed scope statement is a separate document, not part of the charter.

## Contracts
<!-- bite: 1d9d1865-e5f4-4e7f-8afd-60e80ae77e5e -->

Common contract types:

1. **Fixed price (lump sum):** the seller agrees one price for the whole job. The seller carries the risk of overruns.
2. **Cost plus:** the buyer pays the seller's actual costs plus a fee. The buyer carries the risk.
3. **Time and materials:** the buyer pays for hours worked and materials used, at agreed rates.

The seller is also called the contractor, service provider or supplier. The buyer is the acquiring organisation.

## Worked example 4: who carries the overrun, priced
<!-- bite: e0976932-7fee-4f96-ab61-d924ca3c20d6 -->

**Formula.** Fixed price: seller keeps price minus actual cost. Cost-plus at fee $f$: buyer pays actual cost $\times (1+f)$.

**Knowns:** a ₦50,000,000 job actually costs ₦56,000,000. **Want:** seller's outcome under fixed price $=?$; buyer's total under cost-plus at 10% fee $=?$

**Put in the values:** fixed price: seller $= 50{,}000{,}000 - 56{,}000{,}000 = \mathbf{-₦6{,}000{,}000}$ — a loss, the seller carrying the overrun. Cost-plus: fee $= 0.10 \times 56{,}000{,}000 = ₦5{,}600{,}000$ profit to seller; buyer pays $56{,}000{,}000 + 5{,}600{,}000 = \mathbf{₦61{,}600{,}000}$ — the buyer carrying it. Same ₦6M overrun, opposite bearer: the contract type *is* the risk allocation.

## Seeing worked example 4
<!-- bite: 8256676c-cbcb-462f-bd32-f18e0281a147 -->

![Who carries a 6,000,000 naira cost overrun on a 50,000,000 naira job: under a fixed-price contract the seller agreed one price and loses 6,000,000 naira, while under cost-plus at a 10 percent fee the seller profits 5,600,000 naira and the buyer pays 61,600,000 naira in total](images/ee-38-contract.svg)

## Terms from the capital-budgeting side 1
<!-- bite: 50f89190-c321-4a49-a3ac-d970a0a1cb45 -->

These appear in the 2017/2018 multiple-choice questions.

- **Capital budgeting (capital expenditure) decision:** the firm's long-term investment decision ([[engineering-economics/35-capital-budgeting-1|lesson 35]]).
- **Assets** are grouped as current assets (cash, accounts receivable, inventory, prepaid expenses), fixed assets and investment assets. "Recurrent asset" is not a category.
- **Divestment:** cutting back or selling off part of an operation.
- **Total sales:** the full value of goods or services sold to third parties (cash plus credit).
- **Cost:** the outlay incurred to acquire an asset.

## Terms from the capital-budgeting side 2
<!-- bite: b420edae-8664-4aa8-a5d4-9db7fa29d3a8 -->

- **Time preference for money:** a person offered ₦1,000,000 now or later prefers it now, because money has time value ([[engineering-economics/04-time-value-of-money-1|lesson 04]]).
- **Internal rate of return:** the rate that equates the present value of cash inflows with the present value of cash outflows ([[engineering-economics/13-comparing-alternatives-3|lesson 13]]).
- **Two criteria that fully recognise the timing of cash flows:** net present value and internal rate of return. The accounting rate of return and the payback period do not ([[engineering-economics/14-comparing-alternatives-4|lesson 14]] and [[engineering-economics/18-depreciation-4|lesson 18]]).

That's the whole course. Part 9 has taken you from "should we spend this money?" to "how do we run the project once we do?". The [[engineering-economics/geg-501-question-bank|question bank]] is the best next step: try every past question closed-book.

## Common pitfalls
<!-- bite: 47268344-44f3-4ab6-88fc-10f641a25895 -->

1. **Decomposing by org chart instead of by work.** A WBS splits the *work* into assignable units (worked example 1); departments are a different chart. If a box cannot be owned and estimated, split it further.
2. **Drawing a Gantt chart with no dependencies.** Bars floating without the chain that binds them hide the critical path — worked example 2's foundation→walls→roof is the project's real duration.
3. **Confusing the charter with the scope statement.** The charter authorises and empowers (and refers to the description); the detailed scope lives in its own document (charter bite).
## Common pitfalls continued: control shortcuts
<!-- bite: 7d4660cd-0696-4497-a92f-ca35e7edaa07 -->

4. **Reporting variance only at completion.** Monitoring is live control (worked example 3's ₦1.5M found at week 6); evaluation judges worth afterwards. Autopsy is not control.
5. **Assuming fixed price means the buyer bears no risk.** The seller prices overrun risk into the bid, may cut corners, or may fail mid-job — risk transferred is risk transformed, as worked example 4's sign flip shows.
6. **Blaming engineering for communication failures.** The communication bite's warning: most failed projects failed on unreported changes. Vertical channels up *and* down are a tool, not a courtesy.

## Limits: tools organise, they do not deliver
<!-- bite: a532a71f-e942-49b8-9f28-7ef8da6672dd -->

- **Charts show the plan, not the ground.** Gantt bars assume durations that weather, deliveries and people then revise. Replan on variance (worked example 3), or the chart becomes decoration.
- **A charter authorises; it does not fund or staff.** Authority on paper still needs the financing phase ([[engineering-economics/35-capital-budgeting-1|lesson 35]]) and qualified people (staffing role) behind it.
- **Contract risk allocation cuts both ways.** Worked example 4's fixed-price loss tempts corner-cutting; cost-plus tempts cost inflation. Neither type removes the overrun — it only assigns it.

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

7. <!-- q: mcq id="454f1977" -->
   A software team breaks its system into modules (login, payments, reports), each assigned to a sub-team with its own estimate. Which tool is this?

   - [x] Work breakdown structure
   - [ ] Gantt chart
   - [ ] Project charter
   - [ ] Responsibility chart

   <details><summary>Answer</summary>

   The work breakdown structure: large work split into smaller manageable units (worked example 1). Scheduling them is the Gantt chart's job, a different tool.

   </details>

8. <!-- q: mcq id="6ff0f264" -->
   Mid-project, a weekly report compares actual spend and progress with the plan so corrective action can be taken. Which control activity is this?

   - [ ] Evaluation
   - [x] Monitoring
   - [ ] Post-implementation review only
   - [ ] Selection

   <details><summary>Answer</summary>

   Monitoring: systematic comparison with plan *during* the work to find variance (worked example 3). Evaluation judges worth afterwards.

   </details>

9. <!-- q: exact id="3556c6e0" answer="88000000" accept="88,000,000|₦88M|88M" -->
   Under a cost-plus contract with a 10% fee, a job's actual costs come to ₦80 million. What does the buyer pay in total, in naira?

   <details><summary>Answer</summary>

   Fee $= 0.10 \times 80{,}000{,}000 = ₦8{,}000{,}000$; buyer pays $80{,}000{,}000 + 8{,}000{,}000 = \mathbf{₦88{,}000{,}000}$ — the buyer carries the cost risk (worked example 4).

   </details>

## Before moving on
<!-- bite: 370269b3-14dd-4ecf-9d83-a093d3c254dc -->

You can describe the planning and control tools, the project manager's roles, the project charter and the contract types, and use the capital-budgeting terms. That finishes the course. **Next:** the [[engineering-economics/geg-501-question-bank|GEG 501 question bank]].

## Related
<!-- bite: a4ce6102-c7f5-43f9-9d02-9bd488548468 -->

- Previous: [[engineering-economics/37-projects-1|37 — Projects 1]] — what a project is and its cycle, which these tools operate.
- [[engineering-economics/index|Engineering economics map]]
- [[systems-engineering/index|Systems Engineering]]: managing big engineering projects through their whole life.

## About this lesson
<!-- bite: 0838a534-ecf8-40a6-8691-9b6a7eac3100 -->

**Level:** Beginner. **Covers:** planning/scheduling/control tools, monitoring and evaluation, the manager's roles and communication, the charter, contract types and the 2017/2018 capital-budgeting terms, in four traced worked examples (hostel WBS pictured, the same hostel on a Gantt chart with its 8-week critical chain, a ₦1,500,000 monitoring variance found live, and a ₦6,000,000 overrun priced under fixed-price against cost-plus), with pitfalls and limits bites and three added quiz questions. The lesson closes the subject, handing off to the question bank as its final bite directs.

**Where it sits:** part 2 of 2 on projects, and the end of the course.

**Source:** general knowledge, from section 14.3 of the author's GEG 501 note, written for the 2017/2018 paper. The descriptions of who carries the risk under each contract type were added for this lesson.
