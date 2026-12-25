---
id: 73819ce4-b262-4f0a-9391-243d9dd9fe75
---

# Externalities, Public Goods and Asymmetric Information

**A market can work perfectly for the buyer and the seller and still be bad for the person standing beside them.**

## Before you start
<!-- bite: 7418963e-4f85-43d0-ab54-99c40ce9d180 -->

You should know how demand and supply meet, and what a consumer's surplus is, from [[engineering-economics/33-supply-and-market-equilibrium|Supply and Market Equilibrium]]. The idea of an efficient result comes from [[engineering-economics/42-input-markets-and-general-equilibrium|Input Markets and General Equilibrium]].

By the end of this lesson you can:

1. explain what market failure is;
2. find how much a good with an externality is over-produced or under-produced;
3. set the right tax or subsidy;
4. tell public goods from the other three kinds, and find how many to provide;
5. explain adverse selection and moral hazard, and what people do about them.

## What market failure is
<!-- bite: ee274da0-afbd-4322-a772-e4733480be0a -->

Your neighbour runs a generator all night. He enjoys his fan and his film. The man who sells him petrol is happy too. And you? You get the noise and the smoke, and nobody asked you.

The buyer is happy, the seller is happy, and still something is wrong.

> **Market failure is a situation in which a free market does not give an efficient result.**

**Free** here means that nobody interferes. **Efficient** means that nobody can be made better off without making somebody worse off.

Three big causes are in this lesson:

1. **Externalities**: somebody outside the deal is affected.
2. **Public goods**: everybody can use it, so nobody wants to pay.
3. **Asymmetric information**: one side knows something the other doesn't.

(A fourth cause is **monopoly**, where one seller has no competition.)

## Think of it like this
<!-- bite: d851cef1-90fa-4570-9607-2fe93c58e748 -->

Three friends share one pot of soup. The first one keeps adding pepper, because he loves it, and the others suffer. The second one sees that the gas is finishing, but says nothing and hopes somebody else will buy it. The third one put in fish that is two days old, and didn't tell anybody.

The pepper is an **externality**. The gas is a **public good**. And the fish is **asymmetric information**.

**Where the picture stops working.** Three friends can shout at each other until it's solved. A factory and 10,000 people can't.

## Terms used in this lesson
<!-- bite: 868a0be1-0ac2-4398-9105-61ec1f3cc145 -->

1. **Externality**: This is also known as a **spillover**. This is a cost or a benefit that falls on somebody who is not the buyer or the seller.
2. **Marginal private cost (MPC)**: This is what one more unit costs the producer.
3. **Marginal external cost (MEC)**: This is the harm that one more unit does to outsiders, in naira.
4. **Marginal social cost (MSC)**: This is the full cost of one more unit to everybody.
5. **Deadweight loss**: This is value that disappears because the wrong quantity is produced. Nobody receives it.
6. **Free rider**: This is a person who enjoys something without paying for it.

## Negative externalities
<!-- bite: 92f1fac2-7227-425c-b46a-c826b9ad467e -->

A block factory sends dust over the houses near it. People cough, and they wash their clothes twice. That is a real cost. But the factory doesn't pay it, so it's not in the price of a block.

> **A negative externality is a cost of producing or using a good that falls on people outside the transaction, who are not paid for it.**

**Transaction** means the buying and selling. To see the full cost, add the harm:

$$MSC = MPC + MEC$$

The factory looks only at its own cost. So blocks are too cheap, and **too many** are made. Not zero harm, not infinite harm, just too many. The best quantity is the one where what buyers will pay equals the **full** cost.

## Worked example 1: the dusty block factory
<!-- bite: 171625b9-ad3b-48ca-9096-0f62efccdee2 -->

**The question.** Buyers will pay $P = 500 - 2Q$ naira for a block, where $Q$ is in thousands a month. One more block costs the factory $MPC = 100 + 2Q$. The dust does ₦80 of harm for each block. Find (a) what the market produces, (b) what is best for everybody, and (c) the deadweight loss.

**The formulas.** The market: $P = MPC$. The best: $P = MPC + MEC$.

**(a) The market.**

$$\begin{aligned}
P &= MPC &&\text{put the two equations in} \\
500 - 2Q &= 100 + 2Q &&\text{add 2Q to both sides} \\
500 &= 100 + 4Q &&\text{subtract 100 from both sides} \\
400 &= 4Q &&\text{divide both sides by 4} \\
Q &= \mathbf{100}
\end{aligned}$$

The price is 500 − 2 × 100 = ₦300.

**(b) The best quantity.**

$$\begin{aligned}
P &= MPC + MEC &&\text{put the values in} \\
500 - 2Q &= 100 + 2Q + 80 &&\text{add} \\
500 - 2Q &= 180 + 2Q &&\text{add 2Q to both sides} \\
500 &= 180 + 4Q &&\text{subtract 180 from both sides} \\
320 &= 4Q &&\text{divide both sides by 4} \\
Q &= \mathbf{80}
\end{aligned}$$

The price is 500 − 2 × 80 = ₦340.

![The market for blocks. Buyers and the factory meet at 100 thousand blocks and 300 naira. When the 80 naira of harm from the dust is added to the cost, the lines meet at 80 thousand blocks and 340 naira. The triangle between them is the loss to society](images/ees-43-dust.svg)

**(c) The loss.** It's the triangle between the full cost and what buyers will pay, from 80 to 100. Its height at 100 is the harm, ₦80.

$$\begin{aligned}
\text{Loss} &= \frac{1}{2} \times \text{width} \times \text{height} &&\text{put the values in} \\
\text{Loss} &= \frac{1}{2} \times (100 - 80) \times 80 &&\text{subtract} \\
\text{Loss} &= \frac{1}{2} \times 20 \times 80 &&\text{multiply} \\
\text{Loss} &= \mathbf{800}
\end{aligned}$$

$Q$ is in thousands, so that is **₦800,000 a month**. The market makes 20,000 blocks too many.

## Four ways to fix it
<!-- bite: 87b764a4-f5f1-4a16-a975-dd16960ed55e -->

1. **A tax equal to the harm.** Charge the factory ₦80 for each block. Now its own cost is 180 + 2Q, and it chooses 80 by itself! This is called a **Pigouvian tax**, after the economist Arthur Pigou.
2. **A rule.** The government says "not more than 80,000 blocks", or "you must use a dust cover".
3. **Permits you can sell.** The government gives out a fixed number of permits to pollute. A factory that can clean up cheaply does it, and sells its permits to one that can't. So the total falls at the lowest cost.
4. **Let them bargain.** If it is clear who has the right to clean air, the two sides may agree on their own.

The tax doesn't ask for zero blocks. We need blocks. It only makes the price tell the truth.

## Worked example 2: can they settle it themselves?
<!-- bite: 38b4006d-2614-458e-8740-8721046fe7c3 -->

**The question.** A factory's smoke costs the school beside it ₦90,000 a year. A filter that stops the smoke costs ₦50,000 a year. Does the filter get installed (a) if the law says the school has a right to clean air, and (b) if the law says the factory may smoke?

**(a) The school has the right.** The factory must either pay for the harm, ₦90,000, or install the filter, ₦50,000. It chooses the filter.

**(b) The factory has the right.** Now the school suffers ₦90,000. It can say to the factory: "Take ₦60,000 from us and install a filter." The factory pays ₦50,000 and keeps 60,000 − 50,000 = ₦10,000. The school saves 90,000 − 60,000 = ₦30,000. Both agree.

In both cases the filter **is installed**. Only one thing changes: who pays for it.

> **The Coase theorem says that if rights are clear and bargaining costs nothing, people will reach an efficient result by themselves, whoever has the right.**

It works for one factory and one school. With 10,000 neighbours, who will call the meeting? Then you need a tax or a rule.

## Positive externalities
<!-- bite: 7a7590e4-d980-4a39-b79d-92af5f7fcde8 -->

Sometimes the outsider **gains**. You learn first aid, and one day you save a stranger at a bus stop. The stranger didn't pay for your class.

> **A positive externality is a benefit of producing or using a good that goes to people outside the transaction, who do not pay for it.**

Now the problem turns around. You only count your own gain when you decide. So **too little** is bought. Vaccines, education and research are like this.

The solution also turns around. Don't tax it. Pay a part of it, which is called a **subsidy**.

## Worked example 3: first aid classes
<!-- bite: a4b83a86-573e-4559-bd6d-96e2de353b2f -->

**The question.** People will pay $P = 300 - 2Q$ for a first aid class, in thousands of naira, where $Q$ is the number of people a month. One more place costs $MC = 100 + 2Q$. Each trained person is worth another ₦40 thousand to the people around them. Find the market quantity, the best quantity and the right subsidy.

**The market** counts only the learner's gain:

$$\begin{aligned}
P &= MC &&\text{put the two equations in} \\
300 - 2Q &= 100 + 2Q &&\text{add 2Q to both sides} \\
300 &= 100 + 4Q &&\text{subtract 100 from both sides} \\
200 &= 4Q &&\text{divide both sides by 4} \\
Q &= \mathbf{50}
\end{aligned}$$

**The best** adds the gain of the others:

$$\begin{aligned}
P + 40 &= MC &&\text{put the two equations in} \\
300 - 2Q + 40 &= 100 + 2Q &&\text{add 300 and 40} \\
340 - 2Q &= 100 + 2Q &&\text{add 2Q to both sides} \\
340 &= 100 + 4Q &&\text{subtract 100 from both sides} \\
240 &= 4Q &&\text{divide both sides by 4} \\
Q &= \mathbf{60}
\end{aligned}$$

![The market for first aid training. Alone, people buy 50 places at 200 naira thousand. When the 40 of benefit to others is added, the best number is 60](images/ees-43-training.svg)

The right subsidy is the gain of the others, **₦40,000 a person**. Check it: the school needs 100 + 2 × 60 = 220 thousand for a place. With 60 people, a learner will pay 300 − 2 × 60 = 180 thousand. The gap is 220 − 180 = 40.

## Public goods
<!-- bite: 8b508add-19a5-4b74-b511-4f1e8a8163a3 -->

Ask two questions about anything you can use:

1. If I use it, is there less for you? If yes, it is **rival**.
2. Can I stop people who didn't pay? If yes, it is **excludable**.

Two questions give four kinds of goods:

![Four kinds of goods. Private: used up and you can be kept out, such as a plate of rice. Common resource: used up but nobody can be kept out, such as fish in the lagoon. Club: not used up but you can be kept out, such as DStv. Public: not used up and nobody can be kept out, such as a street light](images/ees-43-four-goods.svg)

> **A public good is a good that is non-rival and non-excludable: one person's use leaves no less for others, and nobody can be kept from using it.**

A street light is one. It shines on you and on me, and it doesn't get tired. And nobody can switch it off for only the man who didn't pay.

So he says: "If you people buy it, I'll enjoy it anyway. Why should I pay?" He's a **free rider**. If everybody thinks like him, there is no light. That's why governments pay for street lights, defence and flood control from taxes.

Careful: "public" doesn't mean "the government owns it". A government bus is rival and excludable, so it isn't a public good.

## Worked example 4: how many street lights?
<!-- bite: 38da7497-a26a-4563-8120-a47a3a08f6f7 -->

**The question.** Three neighbours say what each new light is worth to them, in thousands of naira a year. One light costs 50 a year. How many lights should the street have? How many will be bought if each person decides alone?

| | Light 1 | Light 2 | Light 3 |
| --- | --- | --- | --- |
| Ada | 40 | 30 | 10 |
| Bola | 30 | 20 | 10 |
| Chidi | 20 | 10 | 5 |

**The formula.** All of them use the same light, so **add** what it's worth to each: $\text{Total} = \text{Ada} + \text{Bola} + \text{Chidi}$. Provide a light if the total is at least its cost.

1. Light 1: 40 + 30 + 20 = 90. More than 50, so yes.
2. Light 2: 30 + 20 + 10 = 60. More than 50, so yes.
3. Light 3: 10 + 10 + 5 = 25. Less than 50, so no.

![What the three neighbours together would pay for each street light: 90 thousand naira for the first, 60 for the second and 25 for the third. One light costs 50, drawn as a dashed line](images/ees-43-lights.svg)

The street should have **2 lights**.

**And alone?** The most that anybody will pay for a light is Ada's 40. That is less than 50, so nobody buys even one. The number is **0**.

Compare this with bread. For bread, at one price, we add the **loaves** that people want. For a public good, at one quantity, we add the **money** they would pay.

## Asymmetric information
<!-- bite: ff531498-0af0-4256-ae0a-049c0f95307f -->

You want to buy a used car. The seller says: "It's perfect. An old woman drove it only to church." He knows if that's true. You don't.

> **Asymmetric information is a situation in which one side of a transaction knows more than the other about something important.**

**Asymmetric** means "not equal on both sides". It causes two different problems, and the difference is **when** they happen:

1. **Before the deal: adverse selection.** Something is hidden about the **thing** or the **person**, and mostly the bad ones come to you. Sick people run to buy health insurance, and healthy ones don't bother.
2. **After the deal: moral hazard.** Now an **action** is hidden. A man insures his phone, and suddenly he's not so careful with it.

A quick way to remember them: adverse selection is about hidden **facts**, and moral hazard is about hidden **behaviour**.

## Worked example 5: the market that ate its good cars
<!-- bite: a0fdad84-1f63-4370-a794-2557c2e88dd6 -->

**The question.** Half of the used cars in a market are good and half are bad. A good car is worth ₦4.0m to a buyer, and its owner won't sell for less than ₦3.5m. A bad car is worth ₦2.0m to a buyer, and its owner wants at least ₦1.5m. Buyers can't tell which is which. What happens? And what if 80% of the cars were good?

**The formula.** $\text{Offer} = (\text{share of good} \times \text{its worth}) + (\text{share of bad} \times \text{its worth})$

This is the expected value from [[engineering-economics/23-risk-and-uncertainty-2|lesson 23]].

$$\begin{aligned}
\text{Offer} &= (\text{good share} \times \text{worth}) + (\text{bad share} \times \text{worth}) &&\text{put the values in} \\
\text{Offer} &= (0.5 \times 4.0) + (0.5 \times 2.0) &&\text{multiply} \\
\text{Offer} &= 2.0 + 1.0 &&\text{add} \\
\text{Offer} &= \mathbf{3.0}
\end{aligned}$$

Buyers offer ₦3.0m. Owners of good cars want ₦3.5m, so they take their cars home. Now every car left is bad! Buyers know it, and the price falls to at most ₦2.0m.

![How a used car market fails. Buyers can not tell good from bad, so they offer 3.0 million. Good cars are worth 3.5 million to their owners, so those owners leave. Only bad cars remain, and the price falls to 2.0 million](images/ees-43-lemons.svg)

What a waste. A buyer would happily pay ₦4.0m for a good car, and its owner would happily take ₦3.5m. But they can't find each other. In America a bad car is called a "lemon", so this is known as the **market for lemons**.

**With 80% good cars:**

$$\begin{aligned}
\text{Offer} &= (\text{good share} \times \text{worth}) + (\text{bad share} \times \text{worth}) &&\text{put the values in} \\
\text{Offer} &= (0.8 \times 4.0) + (0.2 \times 2.0) &&\text{multiply} \\
\text{Offer} &= 3.2 + 0.4 &&\text{add} \\
\text{Offer} &= \mathbf{3.6}
\end{aligned}$$

₦3.6m is more than ₦3.5m. So the good cars stay, and the market lives.

## What people do about it
<!-- bite: 47b2ad90-2c6d-4812-bac2-f100e77a1a00 -->

**Against adverse selection (hidden facts):**

1. **Signalling**: The side that knows shows proof that is hard to fake. A seller gives a 6-month warranty, because only the owner of a good car can afford to. A certificate does the same for a worker.
2. **Screening**: The side that doesn't know sets a test. You bring your own mechanic, or an insurance company asks for a medical check.
3. **Reputation**: A shop that wants you to come back tomorrow won't cheat you today.

**Against moral hazard (hidden behaviour):**

1. **Share the loss.** You pay the first ₦50,000 of any insurance claim, so you stay careful.
2. **Pay for the result.** Give a contractor part of the money only when the building passes inspection.
3. **Check.** Send an inspector to the site without a warning.

Engineers meet both. You choose a contractor without knowing how good he is, and then you can't watch him pour every bucket of concrete.

## Common pitfalls
<!-- bite: 7d242378-be83-425a-bba1-e388552ab4e1 -->

1. **Saying the best amount of pollution is zero.** The best amount is where the gain from one more unit equals its full cost.
2. **Calling a high price an externality.** If the buyer or the seller feels it, it's not external.
3. **Setting the tax equal to the price.** It equals the **harm** of one unit.
4. **Adding quantities for a public good.** Add what each person would pay.
5. **Thinking everything the government provides is a public good.** Test it with the two questions.
6. **Mixing up adverse selection and moral hazard.** Ask: did the problem exist before the deal, or did it start after?

## Limits: governments fail too
<!-- bite: c24a069e-bfe8-4994-882e-86e3a3b9b9f7 -->

1. To set the right tax, somebody must know the harm in naira. How much is a cough worth? It's hard to measure.
2. People lie when you ask what a light is worth to them. If they'll be charged by their answer, they say less. If it's free, they say more.
3. A government can be slow, badly informed, or corrupt. This is called **government failure**. A market that fails doesn't mean that every government action will do better.

So ask two questions, not one. Is the market failing? And will this solution cost less than the problem?

## Check your understanding
<!-- bite: 83bf0d48-a768-437f-99f2-2dd204ef2e58 -->

Try each one before you open the answer.

1. <!-- q: mcq id="10c41a08" -->
   A mining company washes its ore in a river, and the fish in the village downstream die. What is this?

   - [x] A negative externality
   - [ ] A positive externality
   - [ ] A public good
   - [ ] Moral hazard

   <details><summary>Answer</summary>

   The fishermen are outside the deal between the company and its buyers, and they carry a cost that nobody pays them for.

   </details>

2. <!-- q: mcq id="39a2adb2" -->
   A driver gets full insurance on his car, and then starts parking it anywhere at night. What is this?

   - [ ] Adverse selection
   - [x] Moral hazard
   - [ ] A positive externality
   - [ ] Signalling

   <details><summary>Answer</summary>

   His behaviour changed **after** the deal, because somebody else now carries the loss. That is moral hazard.

   </details>

3. <!-- q: mcq id="e773c9b4" -->
   Which of these is a public good?

   - [ ] A seat in a government bus
   - [ ] A bottle of water
   - [x] A siren that warns the whole town of a flood
   - [ ] A film on pay TV

   <details><summary>Answer</summary>

   Everybody hears the siren, and hearing it leaves no less for others. A bus seat and a bottle of water are used up, and pay TV can lock people out.

   </details>

4. <!-- q: open id="30ffd12d" -->
   Why does a free market provide too few public goods? (3 marks)

   <details><summary>Answer</summary>

   A public good is non-excludable, so people can use it without paying. Each person hopes that others will pay, and becomes a free rider. A seller can't collect money from the users, so private firms provide little or none of it, even when the total benefit to everybody is more than the cost.

   </details>

5. <!-- q: open id="caa0a178" -->
   Distinguish between adverse selection and moral hazard, and give one solution for each. (4 marks)

   <details><summary>Answer</summary>

   **Adverse selection** comes from hidden facts before the deal: one side knows its own quality or risk, so mostly the bad cases take part. Sick people buying health insurance is an example. Solutions: warranties, certificates, inspections or medical checks.

   **Moral hazard** comes from hidden behaviour after the deal: a person takes less care because somebody else carries the loss. A driver who becomes careless after insuring his car is an example. Solutions: sharing the loss, paying for results, or checking.

   </details>

## Check your understanding: worked problems
<!-- bite: 64282fd4-0e27-4f2f-8ecf-c4afa131ec1e -->

Take a pen, a paper and a calculator for these.

1. <!-- q: gap id="fe633ee6" answers="50;40" -->
   Buyers will pay $P = 260 - 3Q$ for a chemical. It costs the maker $MPC = 60 + Q$, and each unit does ₦40 of harm to a river. Fill in the gaps. The market produces ___ units, and the best quantity is ___ units.

   <details><summary>Answer</summary>

   The market:

   $$\begin{aligned}
   260 - 3Q &= 60 + Q &&\text{add 3Q to both sides} \\
   260 &= 60 + 4Q &&\text{subtract 60 from both sides} \\
   200 &= 4Q &&\text{divide both sides by 4} \\
   Q &= \mathbf{50}
   \end{aligned}$$

   The best, with the harm added:

   $$\begin{aligned}
   260 - 3Q &= 60 + Q + 40 &&\text{add} \\
   260 - 3Q &= 100 + Q &&\text{add 3Q to both sides} \\
   260 &= 100 + 4Q &&\text{subtract 100 from both sides} \\
   160 &= 4Q &&\text{divide both sides by 4} \\
   Q &= \mathbf{40}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="757dfc9d" answer="200" accept="₦200" -->
   A market makes 50 units of a chemical, but the best quantity is 40. Each unit does ₦40 of harm. The lines are straight. What is the deadweight loss, in naira?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Loss} &= \frac{1}{2} \times \text{width} \times \text{height} &&\text{put the values in} \\
   \text{Loss} &= \frac{1}{2} \times (50 - 40) \times 40 &&\text{subtract} \\
   \text{Loss} &= \frac{1}{2} \times 10 \times 40 &&\text{multiply} \\
   \text{Loss} &= \mathbf{200}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="ae600060" answer="3" -->
   Two estates share security guards. The first guard is worth ₦70, the second ₦60, the third ₦45 and the fourth ₦20 to Estate A. To Estate B they are worth ₦50, ₦40, ₦35 and ₦15. All amounts are in thousands a month, and a guard costs ₦75 thousand. How many guards should they hire together?

   <details><summary>Answer</summary>

   Add what each guard is worth to both: 70 + 50 = 120, then 60 + 40 = 100, then 45 + 35 = 80, then 20 + 15 = 35. The first three are at least 75, so hire **3**.

   </details>

4. <!-- q: exact id="b77d824e" answer="260000" accept="260,000|₦260,000" -->
   In a market for used phones, 60% are good and worth ₦300,000 to a buyer, and 40% are bad and worth ₦200,000. Buyers can't tell them apart. What is the most that a buyer who doesn't mind risk will offer, in naira?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Offer} &= (\text{good share} \times \text{worth}) + (\text{bad share} \times \text{worth}) &&\text{put the values in} \\
   \text{Offer} &= (0.6 \times 300{,}000) + (0.4 \times 200{,}000) &&\text{multiply} \\
   \text{Offer} &= 180{,}000 + 80{,}000 &&\text{add} \\
   \text{Offer} &= \mathbf{260{,}000}
   \end{aligned}$$

   </details>

## Before moving on
<!-- bite: 492bccb8-ffd2-4257-9814-f7f4e9e86455 -->

You can say why a market fails, how big the mistake is, and what can be done about it. If you can explain why the owner of a good used car leaves the market, you've finished the last lesson of this subject. Well done!

**Next:** the [[engineering-economics/geg-501-question-bank|question bank]] has past exam questions, each with the lesson that teaches it. Pick three and try them without looking back.

## Related
<!-- bite: c03ae9d7-df54-46f0-85e9-bac05ef73af5 -->

- [[engineering-economics/33-supply-and-market-equilibrium|Supply and Market Equilibrium]]: what happens when the market works.
- [[engineering-economics/14-comparing-alternatives-4|Comparing Alternatives 4]]: the benefit-cost ratio, which governments use to decide on public goods.
- [[engineering-economics/24-risk-and-uncertainty-3|Risk and Uncertainty 3]]: insurance as a way to manage risk.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: f5e32d56-8fea-471e-ac9f-a0d508dbd795 -->

**Level:** Intermediate.

**Covers:** market failure, negative and positive externalities, the corrective tax and subsidy, bargaining, the four kinds of goods, providing a public good, adverse selection and moral hazard, with five worked examples.

**Source:** standard microeconomics, for the "externalities, public goods and asymmetric information" topic. The amounts and equations are made up.
