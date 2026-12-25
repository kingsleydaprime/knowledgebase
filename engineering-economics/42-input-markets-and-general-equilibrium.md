---
id: 05e03504-384f-4496-aaa0-b1d28d9967d6
---

# Input Markets and General Equilibrium

**Nobody hires a baker because they love bakers; they hire one because people are buying bread.**

## Before you start
<!-- bite: 349c24a4-9833-4b0e-a464-a4c353e97bcf -->

You should know demand from [[engineering-economics/29-demand-1|Demand 1]], and how demand and supply meet from [[engineering-economics/33-supply-and-market-equilibrium|Supply and Market Equilibrium]]. We also use the falling extra output of each new worker, from [[engineering-economics/32-production-2|Production 2]].

By the end of this lesson you can:

1. say why the demand for workers and machines is a derived demand;
2. find how many workers a firm should hire;
3. find the wage in a labour market, and what a minimum wage does to it;
4. find how many machines to buy at a given interest rate;
5. solve two linked markets together, and explain general equilibrium.

## What input markets are
<!-- bite: dbf06ba6-7f1a-4710-91d2-a24547024690 -->

You already know the market for bread. The baker sells and you buy.

But before the bread, there was another market. The baker had to **buy** something too: workers' time, a shop, an oven, flour. In that market you are the seller, if you work there, and the baker is the buyer.

> **An input market, also known as a factor market, is a market where firms buy the things they use to produce, such as labour, land and capital.**

**Labour** is people's work, and its price is the **wage**. **Land** has a price called **rent**. **Capital** means machines and buildings, and the price of using the money tied up in them is **interest**.

## Think of it like this
<!-- bite: 4cb7f935-b9b0-4602-8c24-7da88c7abd53 -->

It's December, and everybody wants new clothes for Christmas. So every tailor in town suddenly wants extra hands. They raise the pay, and people who never sewed anything last month are now sewing buttons.

Then January comes. Nobody is buying clothes, and the tailors send the extra hands home.

The tailors never wanted hands for their own sake. They wanted them because customers wanted clothes.

> **Derived demand is demand for an input that comes from the demand for the product it helps to make.**

**Where the picture stops working.** A real firm doesn't only ask "is there work?" It asks if the next worker brings in more than she costs. That is a sum, and we do it next.

## Terms used in input markets
<!-- bite: c69c3143-76a0-47ff-ba66-8ba54a0d7ccb -->

1. **Marginal product (MP)**: This is the extra output you get from one more worker.
2. **Marginal revenue product (MRP)**: This is the extra **money** you get from one more worker.
3. **Equilibrium wage**: This is the wage at which the number of workers wanted equals the number of people who want the job.
4. **Partial equilibrium**: This is the study of one market alone, as if nothing else changes.
5. **General equilibrium**: This is when all the markets are in balance at the same time.

## What one more worker is worth
<!-- bite: 6adbd9a8-e3c5-4da0-a9c8-d69672193ea2 -->

Workers add output, but firms pay wages in money. So turn the output into money:

$$MRP = MP \times \text{what one unit leaves you}$$

"What one unit leaves you" is the selling price minus the materials inside it. A loaf that sells for ₦1,000 and uses ₦800 of flour and gas leaves you ₦200.

Then the rule is simple:

> **A firm keeps hiring as long as the marginal revenue product of the next worker is at least equal to the wage.**

If the next worker brings ₦6,000 and takes ₦5,000, hire her. If she brings ₦4,000 and takes ₦5,000, stop.

(This is for a firm that is too small to change the price of its product or the wage in town.)

## Worked example 1: how many bakers?
<!-- bite: f12d1aca-2540-4ca4-89c1-6e69ff71f56c -->

**The question.** The table shows how many loaves a bakery makes in a day with 0 to 5 workers. Each loaf leaves ₦200 after flour and gas. The wage is ₦5,000 a day. How many workers should it hire?

| Workers | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- |
| Loaves a day | 0 | 50 | 90 | 120 | 140 | 150 |

**The formulas.** $MP = \text{loaves now} - \text{loaves before}$, then $MRP = MP \times 200$

**What we know:** the table, ₦200 a loaf, and a wage of ₦5,000. **What we want:** the last worker whose $MRP$ is at least ₦5,000 = ?

For worker 3:

$$\begin{aligned}
MP &= \text{loaves now} - \text{loaves before} &&\text{put the values in} \\
MP &= 120 - 90 &&\text{subtract} \\
MP &= 30
\end{aligned}$$

$$\begin{aligned}
MRP &= MP \times 200 &&\text{put the value in} \\
MRP &= 30 \times 200 &&\text{multiply} \\
MRP &= \mathbf{6{,}000}
\end{aligned}$$

Do it for everybody:

| Worker | $MP$ (loaves) | $MRP$ (₦) | More than ₦5,000? |
| --- | --- | --- | --- |
| 1 | 50 | 10,000 | yes |
| 2 | 40 | 8,000 | yes |
| 3 | 30 | 6,000 | yes |
| 4 | 20 | 4,000 | no |
| 5 | 10 | 2,000 | no |

![What each worker adds in a day: 10,000 naira for the first, then 8,000, 6,000, 4,000 and 2,000. The wage of 5,000 is a dashed line. The first three columns are above it](images/ees-42-hire.svg)

Hire **3 workers**. Worker 4 is not lazy! There is only one oven, so there's less left for her to do.

## The demand curve for workers
<!-- bite: c26b4661-abda-4826-8922-d6afe655b64d -->

Now change the wage and see what the bakery does.

1. If the wage falls to ₦3,500, worker 4 brings ₦4,000, which is more. So hire **4**.
2. If the wage rises to ₦7,000, worker 3 brings only ₦6,000. So keep **2**.

A lower wage means more workers. That's a demand curve, and it slopes down. **The MRP of a firm is its demand curve for labour.**

Two things can shift the whole curve:

1. **The product earns more.** If each loaf leaves ₦300 and not ₦200, worker 3 brings 30 × 300 = ₦9,000 and worker 4 brings 20 × 300 = ₦6,000. So hire 4, at the same ₦5,000 wage.
2. **Workers can produce more.** A second oven, or training, raises the $MP$ of everybody.

So if you want a higher pay, there are two ways: work where the product is worth more, or learn to produce more.

## Worked example 2: the wage in a town
<!-- bite: ec5c1d96-17e6-4d32-b0f1-86a769a2a85f -->

**The question.** In a town, employers want $L_d = 900 - 100w$ bricklayers, and $L_s = 100 + 60w$ people want the job. The wage $w$ is in thousands of naira a day. Find the wage and the number of workers.

**The formula.** At equilibrium, $L_d = L_s$

$$\begin{aligned}
L_d &= L_s &&\text{put the two equations in} \\
900 - 100w &= 100 + 60w &&\text{add 100w to both sides} \\
900 &= 100 + 160w &&\text{subtract 100 from both sides} \\
800 &= 160w &&\text{divide both sides by 160} \\
w &= \mathbf{5}
\end{aligned}$$

Then put it back:

$$\begin{aligned}
L_d &= 900 - 100w &&\text{put the value in} \\
L_d &= 900 - 100 \times 5 &&\text{multiply} \\
L_d &= 900 - 500 &&\text{subtract} \\
L_d &= \mathbf{400}
\end{aligned}$$

**Check it** with the other one: 100 + 60 × 5 = 400. The same!

The wage settles at **₦5,000 a day**, and **400** bricklayers get work.

## Worked example 3: a minimum wage
<!-- bite: ee0de1be-72be-4058-a582-ec7336c5d6ee -->

**The question.** In the same town, the government says nobody may be paid less than ₦6,000 a day. What happens?

**What we know:** $L_d = 900 - 100w$, $L_s = 100 + 60w$ and $w$ = 6. **What we want:** the two numbers of workers = ?

$$\begin{aligned}
L_d &= 900 - 100w &&\text{put the value in} \\
L_d &= 900 - 100 \times 6 &&\text{multiply} \\
L_d &= 900 - 600 &&\text{subtract} \\
L_d &= \mathbf{300}
\end{aligned}$$

$$\begin{aligned}
L_s &= 100 + 60w &&\text{put the value in} \\
L_s &= 100 + 60 \times 6 &&\text{multiply} \\
L_s &= 100 + 360 &&\text{add} \\
L_s &= \mathbf{460}
\end{aligned}$$

![The market for bricklayers. The demand line falls and the supply line rises. They cross at a wage of 5 thousand naira a day and 400 workers. At a lowest legal wage of 6 thousand, employers want 300 workers and 460 people want the job](images/ees-42-labour-market.svg)

Employers want 300 people, but 460 want the job. So 460 − 300 = **160** people look for work and don't find it.

The 300 who keep their jobs earn more. But 400 − 300 = 100 people lose theirs.

**Is a minimum wage always bad, then?** No. If there is only one big employer in town, it can pay people less than they are worth, because they have nowhere else to go. Then a minimum wage can raise the pay without losing jobs. Economists still argue about how big each effect is.

## The market for machines
<!-- bite: 8e3f6d1b-c489-4b55-afba-2bd43d7efceb -->

A machine is an input too. But you pay for it today, and it works for many years. So how do you decide?

You compare two percentages:

1. what the machine **earns** in a year, for every ₦100 you put in it;
2. the **interest rate**, which is what the money costs you if you borrow it, or what it could earn in the bank.

Buy the machine if it earns more than the interest rate. You know this rule already: it's the IRR against the MARR, from [[engineering-economics/13-comparing-alternatives-3|lesson 13]].

So the interest rate is the price in this market. When it goes up, fewer machines are worth buying. That's why businesses complain when the Central Bank raises its rate.

## Worked example 4: which machines at 15%?
<!-- bite: bfcbf15f-d65c-4342-9b14-823fa0ed93b0 -->

**The question.** A business can buy five things. In a year, the grinder earns 25%, the mixer 20%, the van 16%, the cold room 12% and the signboard 8%. Which ones should it buy if the interest rate is 15%? What if the rate falls to 10%?

At 15%, compare each one with 15:

1. Grinder, 25%: more, so buy it.
2. Mixer, 20%: more, so buy it.
3. Van, 16%: more, so buy it. But only just.
4. Cold room, 12%: less, so leave it.
5. Signboard, 8%: less, so leave it.

![Five machines a business could buy, with what each earns in a year: grinder 25 percent, mixer 20, van 16, cold room 12, signboard 8. At an interest rate of 15 percent, the first three are worth buying](images/ees-42-capital.svg)

It buys **3** things at 15%. At 10% the cold room passes too, so it buys **4**.

## Land and rent
<!-- bite: 61bbac90-6551-47d6-ba8b-74f0bfe2f6f9 -->

Land is a strange input, because nobody can make more of it. The number of plots on Lagos Island is the same whether the price is ₦1 or ₦1 billion. So its supply line stands straight up.

Then who decides the rent? Only demand. If more people want to be there, the rent goes up, and no new plots appear to bring it down.

> **Economic rent is the part of a payment to an input that is more than what is needed to keep it in its present use.**

A footballer earns ₦50 million a month. If he would still play for ₦5 million, then ₦45 million of it is economic rent. He gets it because there's only one of him.

## Partial and general equilibrium
<!-- bite: ce86edef-b297-4771-8418-c8f7326687c3 -->

Until now we've looked at one market and told the rest of the world to stand still. That is **partial equilibrium**. It's easy, and it's often good enough.

But markets talk to each other. Suppose that flour becomes expensive:

1. Bakers bake less, so bread costs more.
2. Some people leave bread and buy garri.
3. More buyers of garri means that garri costs more.
4. Now garri isn't so cheap, so some people return to bread.
5. That pushes bread up again, a little.

![Bread and garri are linked. Flour costs more, so bread rises from 400 to 455 naira. Buyers move to garri, so garri rises from 300 naira. Because garri costs more, some buyers return to bread. It settles at bread 460 and garri 320](images/ees-42-linked.svg)

> **General equilibrium is a set of prices at which demand equals supply in every market at the same time.**

To find it, you solve all the markets **together**, not one after the other.

## Worked example 5: bread and garri together
<!-- bite: 091f0f76-8204-457d-83d6-99c8cc76f1f2 -->

**The question.** Prices are in tens of naira, so 40 means ₦400. For bread, $D_b = 130 - 2b + g$ and $S_b = 2b$. For garri, $D_g = 50 - 2g + b$ and $S_g = g$. Here $b$ is the price of bread and $g$ is the price of garri. Find both prices.

Look at the $+g$ in the demand for bread. It says: when garri costs more, people want more bread.

**Step 1: put demand equal to supply in each market.**

$$\begin{aligned}
S_b &= D_b &&\text{put the two equations in} \\
2b &= 130 - 2b + g &&\text{add 2b to both sides} \\
4b &= 130 + g
\end{aligned}$$

$$\begin{aligned}
S_g &= D_g &&\text{put the two equations in} \\
g &= 50 - 2g + b &&\text{add 2g to both sides} \\
3g &= 50 + b &&\text{subtract 50 from both sides} \\
b &= 3g - 50
\end{aligned}$$

**Step 2: put the second answer into the first.**

$$\begin{aligned}
4b &= 130 + g &&\text{put 3g - 50 in place of b} \\
4(3g - 50) &= 130 + g &&\text{open the bracket} \\
12g - 200 &= 130 + g &&\text{subtract g from both sides} \\
11g - 200 &= 130 &&\text{add 200 to both sides} \\
11g &= 330 &&\text{divide both sides by 11} \\
g &= \mathbf{30}
\end{aligned}$$

**Step 3: find the other price.**

$$\begin{aligned}
b &= 3g - 50 &&\text{put the value in} \\
b &= 3 \times 30 - 50 &&\text{multiply} \\
b &= 90 - 50 &&\text{subtract} \\
b &= \mathbf{40}
\end{aligned}$$

Bread is **₦400** and garri is **₦300**.

**Check it.** Bread: 130 − 2 × 40 + 30 = 80, and the supply is 2 × 40 = 80. Garri: 50 − 2 × 30 + 40 = 30, and the supply is 30. Both markets are quiet.

## Worked example 6: flour becomes expensive
<!-- bite: 8d3013c4-6ed4-47ab-b9ed-8274682be178 -->

**The question.** Flour costs more, so bakers now supply only $S_b = 2b - 22$. The other three equations are the same. Find the new prices. Then compare with what you get if you forget about garri.

**All together.** Bread changes, and garri still gives $b = 3g - 50$:

$$\begin{aligned}
S_b &= D_b &&\text{put the two equations in} \\
2b - 22 &= 130 - 2b + g &&\text{add 2b to both sides} \\
4b - 22 &= 130 + g &&\text{add 22 to both sides} \\
4b &= 152 + g &&\text{put 3g - 50 in place of b} \\
4(3g - 50) &= 152 + g &&\text{open the bracket} \\
12g - 200 &= 152 + g &&\text{subtract g from both sides} \\
11g - 200 &= 152 &&\text{add 200 to both sides} \\
11g &= 352 &&\text{divide both sides by 11} \\
g &= \mathbf{32}
\end{aligned}$$

$$\begin{aligned}
b &= 3g - 50 &&\text{put the value in} \\
b &= 3 \times 32 - 50 &&\text{multiply} \\
b &= 96 - 50 &&\text{subtract} \\
b &= \mathbf{46}
\end{aligned}$$

Bread is now **₦460** and garri is **₦320**. The price of garri went up, and nothing happened to garri itself!

**Bread alone.** If you keep garri at 30:

$$\begin{aligned}
4b &= 152 + g &&\text{put the value in} \\
4b &= 152 + 30 &&\text{add} \\
4b &= 182 &&\text{divide both sides by 4} \\
b &= 45.5
\end{aligned}$$

You would say ₦455. The true answer is ₦460. The ₦5 is the push that came back from the garri market.

## When is everybody's share the best possible?
<!-- bite: c26f18dc-7d4d-486d-b953-0f8d7c1f293a -->

Imagine that all markets are in balance. Is that a good result for people?

Ada has 10 oranges and no bread. Bola has 10 loaves and no oranges. If they swap some, both are happier, and nobody loses. So the first situation was a waste. After they've swapped enough, there comes a point where you can't make Ada happier without taking something from Bola.

> **An allocation is Pareto efficient when nobody can be made better off without making somebody else worse off.**

**Allocation** means who gets what. **Pareto** is the name of an Italian economist.

Economists have proved this: if every market has many buyers and sellers, everybody knows the facts, and nobody's action harms or helps an outsider for free, then a general equilibrium is Pareto efficient. It's called the **first welfare theorem**.

But be careful. **Efficient doesn't mean fair.** If one person owns everything and you can't help the others without taking a little from him, that is also Pareto efficient!

## Common pitfalls
<!-- bite: a73b5e34-4c32-4ab3-89e2-95c874d884da -->

1. **Comparing the wage with the total output of all workers.** Use only what the **next** worker adds.
2. **Comparing the wage with loaves.** Turn the loaves into money first.
3. **Using the full selling price when materials are inside it.** Take away the flour and gas.
4. **Saying worker 4 is worse than worker 1.** They can be equally good. The fourth one shares the same oven.
5. **Solving one linked market and stopping.** If the price of the other good is inside the equation, solve both.
6. **Mixing up efficient and fair.** They are different questions.

## Limits: the real world is not so smooth
<!-- bite: 2eb113ab-f1c7-4f89-982e-a56efc82c0a9 -->

1. People don't move from one job to another in a day. They need training, transport and a place to stay.
2. Wages are also set by contracts, unions and the law, not only by two lines on a graph.
3. Nobody can write down every market in a country. Economists use computer models with some of the main ones.
4. The first welfare theorem needs perfect conditions. The next lesson is about what happens when they fail.

## Check your understanding
<!-- bite: b9800a6a-d282-4df8-9473-2711cd46d194 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ae07e7f0" -->
   More people are building houses, so the wages of bricklayers rise. Which idea explains this best?

   - [x] Derived demand
   - [ ] Economic rent
   - [ ] Partial equilibrium
   - [ ] Sunk cost

   <details><summary>Answer</summary>

   Derived demand. The demand for bricklayers comes from the demand for houses.

   </details>

2. <!-- q: mcq id="12e99be3" -->
   A shop's fourth worker adds ₦7,000 a day and the fifth adds ₦4,500. The wage is ₦6,000 a day. How many workers should it hire?

   - [ ] 3
   - [x] 4
   - [ ] 5
   - [ ] As many as want the job

   <details><summary>Answer</summary>

   The fourth brings more than the wage, and the fifth brings less. So stop at 4.

   </details>

3. <!-- q: mcq id="b12a137a" -->
   The interest rate rises from 12% to 18%. What will most businesses do?

   - [ ] Buy more machines, because money is worth more
   - [x] Buy fewer machines, because fewer of them earn more than 18%
   - [ ] Buy the same number, because machines are not affected by interest
   - [ ] Stop hiring workers completely

   <details><summary>Answer</summary>

   A machine is worth buying only if it earns more than the interest rate. At 18%, those that earn between 12% and 18% are no longer worth it.

   </details>

4. <!-- q: open id="404c5ca5" -->
   What is the difference between partial equilibrium and general equilibrium? Give an example. (4 marks)

   <details><summary>Answer</summary>

   Partial equilibrium studies one market alone and assumes that all other prices stay the same. General equilibrium finds the prices at which demand equals supply in all the markets at the same time, so it includes how they affect one another.

   For example, if a new tax raises the price of petrol, partial equilibrium looks only at petrol. General equilibrium also counts the higher bus fares, the higher price of food brought by road, and the way these change the demand for petrol again.

   </details>

5. <!-- q: open id="5607366a" -->
   "An economy that is Pareto efficient is a fair economy." Is this correct? Explain. (3 marks)

   <details><summary>Answer</summary>

   No. Pareto efficient means that nobody can be made better off without making somebody worse off. It says nothing about how much each person has. If one person owns nearly everything, the result can be efficient, because helping the others would take something from that person. Fairness is a separate question.

   </details>

## Check your understanding: worked problems
<!-- bite: 044c8469-1d42-406a-b340-cb43e73e206a -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="013adf5a" answer="12000" accept="12,000|₦12,000" -->
   With 6 welders a workshop makes 80 gates a month. With 7 welders it makes 84. Each gate leaves ₦3,000 after materials. What is the marginal revenue product of the seventh welder, in naira a month?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   MP &= \text{gates now} - \text{gates before} &&\text{put the values in} \\
   MP &= 84 - 80 &&\text{subtract} \\
   MP &= 4
   \end{aligned}$$

   $$\begin{aligned}
   MRP &= MP \times \text{what one gate leaves} &&\text{put the values in} \\
   MRP &= 4 \times 3{,}000 &&\text{multiply} \\
   MRP &= \mathbf{12{,}000}
   \end{aligned}$$

   </details>

2. <!-- q: gap id="f3f2366a" answers="6;260" -->
   In a labour market, $L_d = 500 - 40w$ and $L_s = 80 + 30w$, with $w$ in thousands of naira a day. Fill in the gaps. The equilibrium wage is ___ thousand naira, and the number of workers is ___.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   500 - 40w &= 80 + 30w &&\text{add 40w to both sides} \\
   500 &= 80 + 70w &&\text{subtract 80 from both sides} \\
   420 &= 70w &&\text{divide both sides by 70} \\
   w &= \mathbf{6}
   \end{aligned}$$

   The number of workers is 500 − 40 × 6 = **260**.

   </details>

3. <!-- q: exact id="420a339a" answer="140" -->
   In a labour market, $L_d = 500 - 40w$ and $L_s = 80 + 30w$, with $w$ in thousands of naira a day. A minimum wage of ₦8,000 a day is set. How many people want the job but can't find it?

   <details><summary>Answer</summary>

   Put $w$ = 8 in both:

   1. $L_d$ is 500 − 40 × 8 = 180
   2. $L_s$ is 80 + 30 × 8 = 320

   So 320 − 180 = **140** people.

   </details>

4. <!-- q: gap id="e6a6778d" answers="20;30" -->
   Two markets are linked. For tea, demand equals supply when $3t = 30 + c$. For coffee, demand equals supply when $2c = 40 + t$. Here $t$ and $c$ are the prices. Fill in the gaps: $t$ = ___ and $c$ = ___.

   <details><summary>Answer</summary>

   From the first, $c = 3t - 30$. Put it in the second:

   $$\begin{aligned}
   2c &= 40 + t &&\text{put 3t - 30 in place of c} \\
   2(3t - 30) &= 40 + t &&\text{open the bracket} \\
   6t - 60 &= 40 + t &&\text{subtract t from both sides} \\
   5t - 60 &= 40 &&\text{add 60 to both sides} \\
   5t &= 100 &&\text{divide both sides by 5} \\
   t &= \mathbf{20}
   \end{aligned}$$

   Then $c$ is 3 × 20 − 30 = **30**.

   </details>

## Before moving on
<!-- bite: 13cbe7ad-a976-4419-a433-47ff0f3c89c7 -->

You can find how many workers to hire and how many machines to buy, and you can solve two markets that push each other. If you can explain why the price of garri can rise when only flour became expensive, move on.

**Next:** [[engineering-economics/43-externalities-public-goods-and-asymmetric-information|Externalities, Public Goods and Asymmetric Information]]. We said that markets give an efficient result **if** nobody's action harms an outsider, and **if** everybody knows the facts. Look outside your window. Is that true?

## Related
<!-- bite: 49fa59e4-a373-4a82-99c2-d5567fcb8610 -->

- [[engineering-economics/32-production-2|Production 2]]: why each new worker adds less.
- [[engineering-economics/33-supply-and-market-equilibrium|Supply and Market Equilibrium]]: one market at a time.
- [[engineering-economics/13-comparing-alternatives-3|Comparing Alternatives 3]]: the rate a machine earns.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: d2b6a480-1e54-4766-8821-c3a1a30be5a6 -->

**Level:** Intermediate.

**Covers:** derived demand, marginal revenue product and hiring, the labour market and the minimum wage, capital and the interest rate, economic rent, partial and general equilibrium, and Pareto efficiency, with six worked examples.

**Source:** standard microeconomics, for the "input markets and general equilibrium analysis" topic. The amounts and equations are made up.
