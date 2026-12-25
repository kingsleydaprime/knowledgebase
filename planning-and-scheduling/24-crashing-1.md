---
id: 675e1295-9a60-4e9e-89bd-54f9bf6558f3
---

# Crashing 1: Cost Slope and the Time-Cost Curve

**Crashing is shortening a project by spending extra money on selected activities, and an activity's cost slope is the extra cost of each day saved.**

## Before you start
<!-- bite: 6fd4e849-979f-4a9e-9b4d-875609b8daa6 -->

You should have read [[planning-and-scheduling/15-critical-path-method-2|15 — Critical Path Method 2]] and [[planning-and-scheduling/03-the-triple-constraint|03 — The Triple Constraint]].

After this lesson you will be able to:

1. define normal and crash time and cost, direct and indirect cost;
2. compute an activity's cost slope;
3. explain why total cost against duration is U-shaped, and where the cheapest duration is.

## What crashing is
<!-- bite: 5c6cb0fb-7716-418e-8faa-cd61316e6c9d -->

The fence needs 12 days but the party is in 10 — which days do you buy back, and what does each day cost?

The fence takes 12 days. The owner now has a party in 10 days and wants it finished before then. Remember the triple constraint: if scope stays fixed and time is cut, cost must rise. Crashing is how you decide *where* to spend the money.

You can shorten an activity by throwing resources at it: extra workers, overtime, a hired post-hole digger. But each activity has a limit, a point past which more money buys no more speed. And each has its own price for a day saved. Crashing finds the cheapest days to buy.

## Think of it like this
<!-- bite: 66f7c6ff-d654-45b3-b5bf-fdc305e3d51f -->

Think of getting to the airport for a flight. The normal bus takes an hour and costs little. A taxi saves twenty minutes for a lot more money, and a helicopter saves fifty minutes for a fortune. Each faster option has a price per minute saved, and none of them can beat the laws of distance — there is a fastest possible trip, however much you spend.

Crashing is choosing, activity by activity, where minutes are worth buying. The cost slope is each activity's price per day saved, and the crash time is its helicopter limit.

**Where the analogy stops working.** Airport options are fixed packages; crashing works a day at a time and re-decides after every day bought, because shortening one activity can change which chain of activities decides the finish. The next two lessons run that decision properly.

## Terms used in crashing
<!-- bite: 7b0307a3-7fe1-408d-af52-38ad013a6d03 -->

1. **Normal time (Tn)**: This is how long the activity takes under ordinary working conditions. Digging the holes: 3 days.
2. **Normal cost (Cn)**: This is what the activity costs at its normal time.
3. **Crash time (Tc)**: This is the shortest the activity can possibly take, however much you spend. With a hired digger, the holes take 1 day.
4. **Crash cost (Cc)**: This is what it costs at its crash time.
5. **Direct cost**: This is the cost of doing the activities themselves: labour, materials, equipment. It **rises** when you crash.
6. **Indirect cost**: This is also called **fixed cost** or overhead. It is the cost of running the project per day, such as supervision, site security and hired toilets. It is charged per day, so it **falls** when the project is shorter.

## The cost slope
<!-- bite: fc5c8917-bf8f-428d-955a-486e76c2e613 -->

**The cost slope is the extra cost of saving one day on an activity: how much more crashing costs, divided by how many days it saves.**

$$\text{Cost slope} = \frac{C_c - C_n}{T_n - T_c}$$

Say digging the holes costs N30,000 in 3 days normally, and N70,000 in 1 day with a hired digger. Then:

Cost slope = (70,000 − 30,000) / (3 − 1) = **N20,000 per day**.

So each day cut from the digging costs N20,000. The method assumes the cost rises in a straight line between normal and crash, which is why one slope describes the whole range.

If Tn = Tc, the activity **can't be crashed** at all: there's no day to save. The formula would divide by zero, so just write "cannot crash".

## Seeing the slope at work on the curve
<!-- bite: 4761822d-1c1b-462d-a214-415b403d5c5a -->

![Cost against project duration: direct cost rises as the duration is cut, indirect cost falls in a straight line, and total cost forms a U with its lowest point marked as the optimum duration, between the crash duration on the left and the normal duration on the right](images/ps-time-cost-u.svg)

Read the orange U from right to left — shortening the project. Direct cost climbs (the slopes you just computed, added day by day), indirect cost falls a fixed amount per day, and total cost dips to its optimum before the expensive days push it back up. Worked example 3 puts numbers on that dip.

## Why total cost is U-shaped
<!-- bite: a884706c-e558-4eaa-a70b-be5c944dd3b8 -->

As you shorten the project, two costs pull against each other.

1. **Direct cost goes up**, because you're paying for speed.
2. **Indirect cost goes down**, because there are fewer days of overhead.

Add them and you get the total cost, which falls at first (each crashed day saves more overhead than it costs) and then rises (the cheap days are used up and the remaining ones cost more than they save).

## The time-cost curve
<!-- bite: 7af3e52b-1772-47cc-ac7e-e58edfd9a4de -->

Here is that tug of war drawn as three curves.

![Cost against project duration: direct cost rises as the duration is cut, indirect cost falls in a straight line, and total cost forms a U with its lowest point marked as the optimum duration, between the crash duration on the left and the normal duration on the right](images/ps-time-cost-u.svg)

The cheapest duration is at the bottom of the U, and it is usually **not** the fastest possible one. Crashing everything to the limit gives the shortest project at a high price.

## The rule that follows
<!-- bite: f63e4227-05bb-40d8-8c9f-ca0c3c0f40d0 -->

Keep crashing only while the cost slope of the day you're buying is **less than the indirect cost you save per day**. If a day of crashing costs N20,000 and overhead is N25,000 a day, crashing that day saves N5,000 overall. If overhead is N15,000 a day, that day loses N5,000.

One more rule, from [[planning-and-scheduling/15-critical-path-method-2|lesson 15]]: crash **only critical activities**. Shortening a non-critical activity just adds float to it; the project doesn't finish any sooner, so the money is wasted.

The next lesson turns these two rules into a step-by-step algorithm and applies it to the table that has appeared in three papers.

## Worked example 1: the digging slope, formula first
<!-- bite: 326d5ead-fb30-4c66-a514-0c6757817f58 -->

**Formula.** $\text{Cost slope} = \dfrac{C_c - C_n}{T_n - T_c}$.

**Knowns:** digging holes normally costs $C_n = ₦30{,}000$ in $T_n = 3$ days, and $C_c = ₦70{,}000$ in $T_c = 1$ day with a hired digger.

**Want:** the cost slope $=$ ?

| Quantity | Working | Value |
|---|---|---|
| Extra cost | $70{,}000 - 30{,}000$ | $₦40{,}000$ |
| Days saved | $3 - 1$ | $2$ days |
| Slope | $40{,}000 / 2$ | $\mathbf{₦20{,}000}$ **per day** |

Meaning: each day cut from digging costs ₦20,000. Whether that day is worth buying depends on the overhead it saves — worked example 3.

## Worked example 2: choosing the cheaper day
<!-- bite: d68a5e64-c4e8-4e3b-894e-ee52963c441c -->

**Formula.** The same cost-slope formula, applied to each candidate, then compare.

**Knowns:** activity B normally takes $5$ days costing $₦2{,}000$, and crashes to $2$ days costing $₦5{,}000$. Activity C normally takes $4$ days costing $₦1{,}000$, crashing to $3$ days costing $₦1{,}600$. Both are critical.

**Want:** both slopes, and which day to buy first $=$ ?

| Activity | Slope working | Slope |
|---|---|---|
| B | $(5{,}000 - 2{,}000)/(5 - 2) = 3{,}000/3$ | $₦1{,}000$ per day |
| C | $(1{,}600 - 1{,}000)/(4 - 3) = 600/1$ | $\mathbf{₦600}$ **per day** |

Buy C's day first: at ₦600 it is the cheaper day, whatever B's bigger total saving might promise. Crashing compares *per-day* prices, never totals.

## Worked example 3: walking down the U, one day at a time
<!-- bite: 70f43986-8b04-4689-a879-2672801f3703 -->

**Formula.** $\text{Total} = \text{Direct} + \text{indirect per day} \times \text{duration}$. Buy a day only while its slope is below the indirect cost per day.

**Knowns:** a project normally takes $10$ days with direct cost $₦50{,}000$ and indirect cost $₦4{,}000$ per day. The cheapest critical day costs $₦3{,}000$ per day, for up to $2$ days. The next day after those costs $₦6{,}000$.

**Want:** the total at $10$, $8$ and $7$ days $=$ ?

| Duration | Direct cost | Indirect cost | Total |
|---|---|---|---|
| $10$ days (normal) | $₦50{,}000$ | $10 \times 4{,}000 = ₦40{,}000$ | $₦90{,}000$ |
| $8$ days (bought 2 at ₦3,000) | $50{,}000 + 6{,}000 = ₦56{,}000$ | $8 \times 4{,}000 = ₦32{,}000$ | $\mathbf{₦88{,}000}$ |
| $7$ days (next day at ₦6,000) | $56{,}000 + 6{,}000 = ₦62{,}000$ | $7 \times 4{,}000 = ₦28{,}000$ | $₦90{,}000$ |

Each of the first two days saved ₦1,000 overall ($4{,}000$ overhead saved minus $3{,}000$ spent). The third day loses ₦2,000, so the cheapest plan stops at $8$ days — the bottom of the U in the picture above, well short of full crash.

## Common pitfalls
<!-- bite: 97eb37f3-ec57-46c6-aed2-e288f36089c0 -->

1. **Turning the slope upside down.** It is cost difference over time difference: naira per day.
2. **Crashing a non-critical activity.** It spends money and saves nothing.
3. **Assuming the fastest plan is the cheapest.** The bottom of the U is usually well short of full crash.
4. **Counting indirect cost as rising with crashing.** It falls, because it is per day.
5. **Comparing totals instead of per-day slopes.** A large total saving spread over many days can be dearer per day than a small total (worked example 2).
6. **Crashing past the point where slope beats overhead.** The U turns up exactly there; the fastest duration is rarely the cheapest (worked example 3).

## Limits: a straight slope is a simplification
<!-- bite: 40a290ad-7b75-421b-ba81-0619407b7d0b -->

- **One slope assumes linear cost between normal and crash.** Real crashing often gets dearer day by day — the second extra crew helps less than the first — so the true curve steps up rather than running straight.
- **Indirect cost is only per-day if the paper says so.** Read as a lump sum, shortening saves no overhead at all and the U collapses into a rising line; [[planning-and-scheduling/26-crashing-3|lesson 26]] states this reading explicitly.
- **Crash limits are physical.** Beyond $T_c$ more money buys no speed, and some activities ($T_n = T_c$) cannot be crashed at all, however critical they are.

## Check your understanding
<!-- bite: 7aa8320d-4d7b-4435-9f38-e25fd061a099 -->

Try each one before you open the answer.

1. <!-- q: exact id="9d4e1f36" answer="300" -->
   An activity normally takes 6 days and costs N800. Crashed, it takes 4 days and costs N1,400. What is its cost slope, in naira per day?

   <details><summary>Answer</summary>

   300: (1,400 − 800) / (6 − 4) = 600 / 2.

   </details>

2. <!-- q: mcq id="62b0a8e5" -->
   An activity has normal time 3 days, crash time 3 days. What does that mean?

   - [ ] Its cost slope is zero, so crash it first
   - [x] It cannot be crashed
   - [ ] It is always critical
   - [ ] Its crash cost equals zero

   <details><summary>Answer</summary>

   There is no day to save, so it can't be crashed.

   </details>

3. <!-- q: mcq id="c7f31d0b" -->
   As a project is crashed from its normal duration towards its crash duration, which costs fall?

   - [ ] Direct cost
   - [x] Indirect cost
   - [ ] Both
   - [ ] Neither

   <details><summary>Answer</summary>

   Indirect cost, because it is charged per day and there are fewer days.

   </details>

4. <!-- q: mcq id="1f8e6c24" -->
   Overhead is N4,000 per day. The cheapest critical activity has a cost slope of N5,000 per day. Should you crash it?

   - [ ] Yes, crashing always saves money
   - [x] No, it costs N1,000 more than the overhead it saves
   - [ ] Yes, because it is critical
   - [ ] Only if it is not critical

   <details><summary>Answer</summary>

   No, if the aim is the lowest total cost: the day costs 5,000 and saves only 4,000. (If a deadline forces it, you'd crash anyway and accept the extra cost.)

   </details>

5. <!-- q: open id="b5d29a73" -->
   Explain why the total cost of a project against its duration is U-shaped.

   <details><summary>Answer</summary>

   Total cost is direct plus indirect. Shortening the project raises direct cost (paying for speed) and lowers indirect cost (fewer days of overhead). At first the cheap crash days save more overhead than they cost, so total cost falls; once those are used up, each further day costs more than it saves, so total cost rises. The bottom of the U is the cheapest duration.

   </details>

## Check your understanding: worked problems
<!-- bite: f8a3716f-6feb-4011-92c5-491f29889aff -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="26b39879" answer="700" accept="700" -->
   An activity normally takes 8 days and costs N1,200. Crashed, it takes 5 days and costs N3,300. What is its cost slope, in naira per day?

   <details><summary>Answer</summary>

   **700**: $(3{,}300 - 1{,}200)/(8 - 5) = 2{,}100/3 = 700$ naira per day.

   </details>

2. <!-- q: exact id="95ccd52e" answer="50000" accept="50,000" -->
   A project normally takes 12 days with direct cost N20,000. Indirect cost is N2,500 per day. What is its normal total cost, in naira?

   <details><summary>Answer</summary>

   **N50,000**: $20{,}000 + 2{,}500 \times 12 = 20{,}000 + 30{,}000$.

   </details>

## Before moving on
<!-- bite: e309bd6f-b34c-4fce-9820-28a1677c29f9 -->

You can compute cost slopes and explain the U-shaped curve. **Next:** [[planning-and-scheduling/25-crashing-2|25 — Crashing 2: The Crashing Algorithm]].

## Related
<!-- bite: d040c09a-131a-4b23-8a70-a418ae1b405f -->

- Previous: [[planning-and-scheduling/23-cpm-and-pert-compared|23 — CPM and PERT Compared]] — crashing is the time-cost trade CPM adds over PERT.
- [[planning-and-scheduling/index|Planning and scheduling map]]
- [[planning-and-scheduling/03-the-triple-constraint|03 — The Triple Constraint]]: the idea crashing puts into numbers.

## About this lesson
<!-- bite: 8005fc25-2d41-49af-aac1-017378779794 -->

**Level:** Intermediate. **Covers:** normal and crash time and cost, direct and indirect cost, the cost slope, the U-shaped total cost and the two crashing rules, through three formula-first calculations (a slope, a cheaper-day choice, and walking down the U).

**Where it sits:** in part 6 (crashing). Part 1 of 3 on crashing.

**Source:** the author's own SSG 513 study notes, section 6. The fence digging costs are added for this lesson. The curve comes from `scripts/diagrams/planning_scheduling.py` and shows the shape, not a particular project. Brought to standard on 2026-12-13: an everyday picture, a Seeing bite beside the cost-slope formula reusing the time-cost curve, three asserted worked examples, pitfalls extended from four to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged.
