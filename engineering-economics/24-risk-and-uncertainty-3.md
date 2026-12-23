---
id: e5912c11-a485-41a0-b7c3-cd75781a643c
---

# Risk and Uncertainty 3: Decisions Under Risk and Ignorance

**Give the same numbers to a careful person and a bold person, and both can choose correctly but differently.**

## Before you start
<!-- bite: adfabbf0-3cd7-482b-b2d6-15565795c09f -->

You should have read [[engineering-economics/23-risk-and-uncertainty-2|Risk and Uncertainty 2]], because the first example uses the expected value and the standard deviation.

By the end of this lesson you can:

1. read a payoff table;
2. choose a strategy when you know the probabilities;
3. choose with the Laplace, Wald, maximax, Savage and Hurwicz rules when you don't;
4. name four ways to manage risk.

## What a payoff table is
<!-- bite: f6c8c483-6ab5-4cce-94e6-f74c97ad70dc -->

There is a football match on Saturday, and you will sell jollof rice outside. Should you cook a big pot, a medium pot or a small pot? It depends on the crowd, and you can't control the crowd.

So write down what you would make in every case, in thousands of naira:

| Your choice | Big crowd | Normal crowd | Small crowd |
| --- | --- | --- | --- |
| **Big pot** | 90 | 30 | −30 |
| **Medium pot** | 50 | 40 | 0 |
| **Small pot** | 20 | 20 | 15 |

Look at −30. You cooked a big pot, few people came, and you lost ₦30,000.

> **A payoff table lists the strategies in the rows and the states of nature in the columns. Each cell shows the payoff of that strategy in that state.**

This one table will serve us for the whole lesson.

## Think of it like this
<!-- bite: 301778a9-8aaf-4fe3-be5c-9025d1a637a4 -->

Ask your friends which pot to cook:

1. The careful one says, "Small pot. What if nobody comes?"
2. The dreamer says, "Big pot! What if everybody comes?"
3. The one who hates regret says, "Which pot will pain me least on Sunday?"

They all saw the same table. Each one only asked a different question. The rules in this lesson are those questions, with names and sums.

**Where this picture stops working.** Friends can change their minds after they see the answer. In an exam or a company, you choose the rule first, then accept what it says.

## Terms used in decision rules
<!-- bite: a74b58b6-328d-416e-9f72-d4331cd5a8a0 -->

1. **Strategy**: This is something you can choose, such as the big pot.
2. **State of nature**: This is something that can happen, and you can't choose it, such as a small crowd.
3. **Payoff**: This is what you get. A loss is a negative payoff.
4. **Decision under risk**: This is choosing when you know the probability of each state.
5. **Decision under complete ignorance**: This is choosing when nobody can give you any probability.
6. **Regret**: This is how much you lose by not having made the best choice for the state that came.
7. **Optimism index ($\alpha$)**: This is a number from 0 to 1 that says how hopeful you are. $\alpha$ is a Greek letter, and you say *alpha*.

## Worked example 1: when you know the chances
<!-- bite: 6bf21602-2a3d-406a-ae69-b553975f78fc -->

**The question.** From past matches, a big crowd has a probability of 0.3, a normal crowd 0.5 and a small crowd 0.2. In thousands of naira, the big pot pays 90, 30 or −30, the medium pot 50, 40 or 0, and the small pot 20, 20 or 15. Which pot has the highest expected value?

**The formula.** $\mu = \sum x\,p$

**What we know:** all the payoffs and probabilities. **What we want:** $\mu$ for each pot = ?

$$\begin{aligned}
\mu(\text{big}) &= 90(0.3) + 30(0.5) + (-30)(0.2) \\
\mu(\text{big}) &= 27 + 15 - 6 = \mathbf{36} \\
\mu(\text{medium}) &= 50(0.3) + 40(0.5) + 0(0.2) \\
\mu(\text{medium}) &= 15 + 20 + 0 = \mathbf{35} \\
\mu(\text{small}) &= 20(0.3) + 20(0.5) + 15(0.2) \\
\mu(\text{small}) &= 6 + 10 + 3 = \mathbf{19}
\end{aligned}$$

The **big pot** wins, with ₦36,000. But look how close the medium pot is!

## Highest average, or a quiet mind?
<!-- bite: fcc33509-842f-44a0-aee8-a597213712d0 -->

The big pot wins by only ₦1,000. Now check the standard deviations, with the same probabilities:

| Pot | Expected value | Standard deviation |
| --- | --- | --- |
| Big | 36 | 42 |
| Medium | 35 | 18.03 |
| Small | 19 | 2 |

![The mean and one standard deviation each side for the three pots. The big pot has a mean of 36 and reaches from minus 6 to 78. The medium pot has a mean of 35 and reaches from about 17 to 53. The small pot has a mean of 19 and reaches from 17 to 21.](images/ecn451-pots-spread.svg)

To gain ₦1,000 more on average, you carry more than twice the risk. A risk-neutral person still takes the big pot. A **risk-averse** person takes the medium one.

## The five rules on one page
<!-- bite: 36bb4df3-4162-4e21-aaf1-21e4b1ccbc1f -->

Now suppose it is a new stadium. There are no records, and nobody can even guess the chances. The expected value can't help you. Use one of these:

| Rule | What to do in each row | Then choose |
| --- | --- | --- |
| **Laplace** | Find the average | The highest average |
| **Wald** (maximin) | Find the worst payoff | The best of the worst |
| **Maximax** | Find the best payoff | The best of the best |
| **Savage** (minimax regret) | Find the biggest regret | The smallest of them |
| **Hurwicz** | $\alpha \times \text{best} + (1 - \alpha) \times \text{worst}$ | The highest score |

Only Savage needs a second table first, the table of regrets.

**To remember the names:** *maximin* is the **maxi**mum of the **min**imums. *Maximax* is the **maxi**mum of the **max**imums.

## The Laplace rule
<!-- bite: a578a274-26d1-4a82-9e20-fc304686de20 -->

You don't know the chances. So you say, "I have no reason to think one crowd is more likely than another. I will treat them as equal." That is Laplace.

> **The Laplace rule treats all the states of nature as equally likely, and chooses the strategy with the highest average payoff.**

$$\text{Average} = \frac{\text{sum of the payoffs in the row}}{\text{number of states}}$$

With three states, each one gets a chance of 1 out of 3. It is the ordinary average that you know from school.

It is named after Pierre-Simon Laplace, a French mathematician.

## Worked example 2: Laplace, and a tie
<!-- bite: 61aaae1c-5b27-440c-a063-b853e2e93495 -->

**The question.** In thousands of naira, the big pot pays 90, 30 or −30, the medium pot 50, 40 or 0, and the small pot 20, 20 or 15. Which pot does Laplace choose?

**The formula.** $\text{Average} = \dfrac{\text{sum of the payoffs}}{\text{number of states}}$

**What we know:** three payoffs for each pot. **What we want:** three averages = ?

$$\begin{aligned}
\text{Big} &= \frac{90 + 30 - 30}{3} = \frac{90}{3} = \mathbf{30} \\
\text{Medium} &= \frac{50 + 40 + 0}{3} = \frac{90}{3} = \mathbf{30} \\
\text{Small} &= \frac{20 + 20 + 15}{3} = \frac{55}{3} = \mathbf{18.33}
\end{aligned}$$

![The three payoffs of each pot on a line, with the average marked. The big pot and the medium pot both average 30, but the big pot's payoffs are much further apart. The small pot averages 18.33.](images/ecn451-pots-laplace.svg)

It is a tie! So look at the spread. With equal chances, the big pot has $\sigma$ = 48.99 and the medium pot has $\sigma$ = 21.60. Choose the **medium pot**: the same average with less risk.

## The Wald and maximax rules
<!-- bite: e8d76a09-a457-46ef-8d9a-66a92ba304ba -->

These two are opposites.

The **pessimist** says, "Whatever I choose, the worst will happen." So they compare only the worst payoffs:

> **The Wald rule, or maximin, chooses the strategy whose worst payoff is the highest.**

The **optimist** says, "Whatever I choose, the best will happen." So they compare only the best payoffs:

> **The maximax rule chooses the strategy whose best payoff is the highest.**

Wald suits a very risk-averse person, or a company that one loss can close. Maximax suits a risk lover, or someone who can afford to lose.

Wald is named after Abraham Wald, a mathematician.

## Worked example 3: the careful and the bold
<!-- bite: b5afac57-f0a7-40f9-b63d-595635d0a20f -->

**The question.** In thousands of naira, the big pot pays 90, 30 or −30, the medium pot 50, 40 or 0, and the small pot 20, 20 or 15. Which pot does each rule choose?

**The rules.** Wald: the highest of the worst. Maximax: the highest of the best.

| Pot | Worst payoff | Best payoff |
| --- | --- | --- |
| Big | −30 | **90** |
| Medium | 0 | 50 |
| Small | **15** | 20 |

1. **Wald:** the worst payoffs are −30, 0 and 15. The highest is 15, so choose the **small pot**.
2. **Maximax:** the best payoffs are 90, 50 and 20. The highest is 90, so choose the **big pot**.

![Each pot drawn from its worst payoff to its best: big from minus 30 to 90, medium from 0 to 50, small from 15 to 20. The small pot has the highest worst payoff, and the big pot has the highest best payoff.](images/ecn451-pots-worst-best.svg)

Both answers are correct. The two people are not alike.

## The Savage rule
<!-- bite: 1f6b86ab-a1a9-4605-b010-cfd0df38993d -->

You cooked the small pot and a big crowd came. You made ₦20,000. Then you see that the big pot would have made ₦90,000. That pain is your regret, and it is worth ₦70,000.

$$\text{Regret} = \text{best payoff in that column} - \text{your payoff}$$

> **The Savage rule, or minimax regret, finds the biggest regret of each strategy and chooses the strategy whose biggest regret is the smallest.**

Do it in three steps:

1. Find the best payoff in each **column**.
2. Subtract every payoff in the column from it. This gives the regret table.
3. Take the biggest regret in each **row**, and choose the smallest of them.

A regret is never negative. If you get a minus sign, you subtracted the wrong way round.

It is named after Leonard Savage, an American mathematician.

## Worked example 4: the least regret
<!-- bite: 0910c8fd-1718-49c2-adf1-2d90f624994b -->

**The question.** In thousands of naira, the big pot pays 90, 30 or −30, the medium pot 50, 40 or 0, and the small pot 20, 20 or 15, for a big, a normal and a small crowd. Which pot does Savage choose?

**The formula.** $\text{Regret} = \text{best payoff in that column} - \text{your payoff}$

**What we know:** the best payoffs are 90 (big crowd), 40 (normal) and 15 (small). **What we want:** the biggest regret of each pot = ?

| Pot | Big crowd | Normal crowd | Small crowd | Biggest |
| --- | --- | --- | --- | --- |
| Big | 90 − 90 = 0 | 40 − 30 = 10 | 15 − (−30) = 45 | 45 |
| Medium | 90 − 50 = 40 | 40 − 40 = 0 | 15 − 0 = 15 | **40** |
| Small | 90 − 20 = 70 | 40 − 20 = 20 | 15 − 15 = 0 | 70 |

![The regret table with the biggest regret in each row marked: 45 for the big pot, 40 for the medium pot and 70 for the small pot. The smallest of these is 40.](images/ecn451-pots-regret.svg)

The smallest of 45, 40 and 70 is 40, so choose the **medium pot**. Whatever crowd comes, you will never be more than ₦40,000 away from the best choice.

## The Hurwicz rule
<!-- bite: 9f683ef7-e2e5-4618-b8e4-03df1b13a8ab -->

Most people are not fully hopeful and not fully afraid. They are somewhere between. Hurwicz lets you say where, with the optimism index $\alpha$:

$$\text{Score} = \alpha \times \text{best} + (1 - \alpha) \times \text{worst}$$

> **The Hurwicz rule scores each strategy with a weighted average of its best and worst payoffs, using an optimism index $\alpha$ between 0 and 1, and chooses the highest score.**

1. If $\alpha$ = 1, only the best payoff counts. That is maximax.
2. If $\alpha$ = 0, only the worst payoff counts. That is Wald.
3. If $\alpha$ = 0.6, you give 60% to the best and 40% to the worst.

The question will give you $\alpha$. It is named after Leonid Hurwicz, an economist.

## Worked example 5: a little hopeful, then very careful
<!-- bite: 2bd53cf1-8311-4a95-a3ff-5b779ae04249 -->

**The question.** The best and worst payoffs, in thousands of naira, are 90 and −30 for the big pot, 50 and 0 for the medium pot, and 20 and 15 for the small pot. Which pot does Hurwicz choose at $\alpha$ = 0.6?

**The formula.** $\text{Score} = \alpha \times \text{best} + (1 - \alpha) \times \text{worst}$

**What we know:** the payoffs, $\alpha$ = 0.6, so $1 - \alpha$ = 0.4. **What we want:** each score = ?

$$\begin{aligned}
\text{Big} &= 0.6(90) + 0.4(-30) = 54 - 12 = \mathbf{42} \\
\text{Medium} &= 0.6(50) + 0.4(0) = 30 + 0 = \mathbf{30} \\
\text{Small} &= 0.6(20) + 0.4(15) = 12 + 6 = \mathbf{18}
\end{aligned}$$

Choose the **big pot**. Now try a very careful person, with $\alpha$ = 0.2. The scores become −6, 10 and 16, so they choose the **small pot**.

![The score of each pot as the optimism index goes from 0 to 1. The small pot is highest for a low index, the medium pot for a short part in the middle, and the big pot from about 0.43 upwards.](images/ecn451-pots-hurwicz.svg)

The highest line wins. As you become more hopeful, the answer moves from small to medium to big.

## One table, different answers
<!-- bite: 942e43da-b9df-439e-b1f6-562f9f5d94df -->

| Rule | Who thinks like this | Pot |
| --- | --- | --- |
| Expected value (chances known) | Risk neutral | Big |
| Laplace | "All crowds are equally likely" | Medium, after a tie |
| Wald | The pessimist | Small |
| Maximax | The optimist | Big |
| Savage | "Let me not regret it" | Medium |
| Hurwicz, $\alpha$ = 0.6 | A little hopeful | Big |

So which one is right? No rule is best for everybody. Two questions help you choose:

1. **Do you know the probabilities?** Then use the expected value and the standard deviation.
2. **If not, can you survive the worst payoff?** If you can't, use Wald. If you can, Savage is a good middle road for a big project, and Hurwicz lets you state your own $\alpha$.

## Four ways to manage risk
<!-- bite: f1a96b97-cc6b-4063-b1cb-76d81e3b88bb -->

Choosing well is not the end. You can also make the risk smaller:

1. **Insurance**: you pay a company a small amount every year, and it pays if the bad thing happens. You transfer the risk to it.
2. **Hedging**: you make a second contract that gains when the first one loses. A baker agrees today on the price of next year's flour.
3. **Diversification**: you spread your money over different things. Sell rice **and** cold drinks, so one bad day does not finish you.
4. **Adjusting for risk**: you leave room for trouble in your sums. Add a contingency allowance to the cost, or ask for a higher MARR.

The MARR is in [[engineering-economics/11-comparing-alternatives-1|Comparing Alternatives 1]], and contingency is in [[engineering-economics/21-cost-estimation-3|Cost Estimation 3]].

## Common pitfalls
<!-- bite: 8735daa5-9268-46c3-9350-6d5b645c5ede -->

1. **Ignoring probabilities that you have.** If the question gives them, use the expected value.
2. **Finding regret along the row.** The best payoff comes from the **column**.
3. **Choosing the biggest regret.** You want the **smallest** of the biggest.
4. **Swapping $\alpha$.** It goes with the **best** payoff, and $1 - \alpha$ goes with the worst.
5. **Forgetting that costs turn everything round.** If the table shows costs, the best number is the **smallest** one. Wald then finds the biggest cost in each row and chooses the smallest.
6. **Giving only the name of the pot.** Show the row of numbers that chose it.

## Limits: what the rules can't see
<!-- bite: cc9afcdf-2510-4a17-ae4e-bc9a3d34db33 -->

1. **They see only what you wrote.** If rain cancels the match, no column says so, and no rule will warn you.
2. **Laplace depends on how you cut the states.** Split "small crowd" into "few" and "nobody", and each state gets 1/4 in place of 1/3. The answer can change.
3. **Wald, maximax and Hurwicz throw numbers away.** They never look at the payoffs in the middle.
4. **Savage depends on the other choices.** Add a fourth pot, and the best payoff in a column can change. Then your regrets change too.
5. **$\alpha$ is a feeling.** Nobody measured it. Always write which $\alpha$ you used.

## Check your understanding
<!-- bite: 10e24fda-113e-4601-bc36-789c22465837 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9f1ab859" -->
   A company must choose the size of a new plant. The returns, in percent, are:

   | Plant | Boom | Normal | Slump |
   | --- | --- | --- | --- |
   | Big | 40 | 20 | −15 |
   | Medium | 25 | 18 | 0 |
   | Small | 12 | 10 | 6 |

   Which plant does the Wald (maximin) rule choose?

   - [ ] Big
   - [ ] Medium
   - [x] Small

   <details><summary>Answer</summary>

   Small. The worst payoffs are −15, 0 and 6. The highest of them is 6.

   </details>

2. <!-- q: mcq id="b14cb3ac" -->
   A company must choose the size of a new plant. The returns, in percent, are:

   | Plant | Boom | Normal | Slump |
   | --- | --- | --- | --- |
   | Big | 40 | 20 | −15 |
   | Medium | 25 | 18 | 0 |
   | Small | 12 | 10 | 6 |

   Which plant does the maximax rule choose?

   - [x] Big
   - [ ] Medium
   - [ ] Small

   <details><summary>Answer</summary>

   Big. The best payoffs are 40, 25 and 12. The highest of them is 40.

   </details>

3. <!-- q: mcq id="fe6af07d" -->
   A firm has a payoff table for three designs, and 25 years of records that give the probability of each state. The firm is risk neutral. What should it use?

   - [ ] The Laplace rule
   - [ ] The Wald rule
   - [ ] The Hurwicz rule with $\alpha$ = 0.5
   - [x] The expected value

   <details><summary>Answer</summary>

   The expected value. The other three rules are for complete ignorance. Here the probabilities are known, so don't throw them away.

   </details>

4. <!-- q: mcq id="74dacbd3" -->
   This table shows the **cost** of two machines, in millions of naira:

   | Machine | Few faults | Many faults |
   | --- | --- | --- |
   | P | 10 | 30 |
   | Q | 18 | 22 |

   Which machine does a pessimist choose?

   - [ ] P, because 10 is the smallest cost
   - [ ] P, because 30 is the biggest number
   - [x] Q, because its worst cost is only 22

   <details><summary>Answer</summary>

   Q. For costs, the worst is the biggest number: 30 for P and 22 for Q. The pessimist chooses the smaller of the two.

   </details>

5. <!-- q: mcq id="8dfcb9a7" -->
   A firm buys fuel on a contract that fixes next year's price, so a price rise won't hurt it. Which way of managing risk is this?

   - [ ] Insurance
   - [x] Hedging
   - [ ] Diversification
   - [ ] Adjusting for risk

   <details><summary>Answer</summary>

   Hedging. If the market price rises, the contract gains what the firm would have lost.

   </details>

6. <!-- q: open id="fb56eef3" -->
   State the Laplace, Wald, maximax, Savage and Hurwicz rules, and say when they are used in place of the expected value. (6 marks)

   <details><summary>Answer</summary>

   **When (1 mark):** under complete ignorance, when the probabilities of the states are unknown and nobody can estimate them.

   1. **Laplace (1 mark):** treat all states as equally likely, and choose the highest average payoff.
   2. **Wald, or maximin (1 mark):** choose the strategy whose worst payoff is the highest. It is for a pessimist.
   3. **Maximax (1 mark):** choose the strategy whose best payoff is the highest. It is for an optimist.
   4. **Savage, or minimax regret (1 mark):** regret is the best payoff in the state minus your payoff. Choose the strategy whose biggest regret is the smallest.
   5. **Hurwicz (1 mark):** score each strategy as $\alpha \times \text{best} + (1 - \alpha) \times \text{worst}$, with $\alpha$ between 0 and 1, and choose the highest score.

   </details>

## Check your understanding: worked problems
<!-- bite: dcedddbb-9e00-4d34-ac97-683c49e69a29 -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="9751df9d" answer="19" accept="19%" -->
   A big plant returns 40% in a boom, 20% in a normal year and −15% in a slump. The probabilities are 0.3, 0.5 and 0.2. What is its expected return, in percent?

   <details><summary>Answer</summary>

   $\mu = \sum x\,p$

   - 40 × 0.3 + 20 × 0.5 + (−15) × 0.2
   - 12 + 10 − 3 = **19%**

   </details>

2. <!-- q: exact id="ddd3d9a4" answer="11.67" sigfigs="3" tolerance="0.05" accept="11.67%|11.7%|11.7|35/3" -->
   A strategy returns 30%, −5% and 10% in three states, and nobody knows the probabilities. What is its Laplace average, in percent?

   <details><summary>Answer</summary>

   $\text{Average} = \dfrac{\text{sum of the payoffs}}{\text{number of states}}$

   - (30 − 5 + 10) ÷ 3
   - 35 ÷ 3 = **11.67%**

   </details>

3. <!-- q: gap id="e94ccd4b" answers="21;15;28;Medium|medium" -->
   A company must choose the size of a new plant. The returns, in percent, are:

   | Plant | Boom | Normal | Slump |
   | --- | --- | --- | --- |
   | Big | 40 | 20 | −15 |
   | Medium | 25 | 18 | 0 |
   | Small | 12 | 10 | 6 |

   Fill in the gaps for the Savage rule. The biggest regret of Big is ___, of Medium is ___, and of Small is ___, so the rule chooses ___.

   <details><summary>Answer</summary>

   $\text{Regret} = \text{best payoff in that column} - \text{your payoff}$

   The best payoffs are 40, 20 and 6.

   - Big: 0, 0, 21. The biggest is **21**.
   - Medium: 15, 2, 6. The biggest is **15**.
   - Small: 28, 10, 0. The biggest is **28**.

   The smallest of these is 15, so **Medium**.

   </details>

4. <!-- q: mcq id="e2d41b9d" -->
   Strategy X pays 20 in state A and 0 in state B. Strategy Y pays 12 in state A and 10 in state B. Which one does the Savage (minimax regret) rule choose?

   - [ ] X, because its best payoff is the highest
   - [x] Y, because its biggest regret is 8 and X's is 10
   - [ ] X, because its smallest regret is 0
   - [ ] They tie

   <details><summary>Answer</summary>

   $\text{Regret} = \text{best payoff in that column} - \text{your payoff}$

   The best payoffs are 20 in A and 10 in B.

   - X: 0 and 10. The biggest is 10.
   - Y: 8 and 0. The biggest is 8.

   The smaller is 8, so **Y**.

   </details>

5. <!-- q: exact id="1891bab1" answer="18" accept="18 million|₦18 million|18000000|18,000,000" -->
   Three designs pay these profits, in millions of naira:

   | Design | Good year | Normal year | Bad year |
   | --- | --- | --- | --- |
   | A | 35 | 10 | −10 |
   | B | 20 | 15 | 5 |
   | C | 8 | 8 | 8 |

   What is the biggest regret of design A, in millions of naira?

   <details><summary>Answer</summary>

   $\text{Regret} = \text{best payoff in that column} - \text{your payoff}$

   The best payoffs are 35, 15 and 8.

   - Good year: 35 − 35 = 0
   - Normal year: 15 − 10 = 5
   - Bad year: 8 − (−10) = 18

   The biggest is **₦18 million**.

   </details>

6. <!-- q: exact id="6a1090ac" answer="8" accept="8%" -->
   A strategy's best payoff is 50% and its worst is −20%. What is its Hurwicz score with an optimism index of $\alpha$ = 0.4, in percent?

   <details><summary>Answer</summary>

   $\text{Score} = \alpha \times \text{best} + (1 - \alpha) \times \text{worst}$

   - 0.4 × 50 + 0.6 × (−20)
   - 20 − 12 = **8%**

   </details>

7. <!-- q: exact id="12ec1dc7" answer="18" accept="18%" -->
   A big plant returns 40% in a boom, 20% in a normal year and −15% in a slump. What is its Hurwicz score with an optimism index of $\alpha$ = 0.6, in percent?

   <details><summary>Answer</summary>

   $\text{Score} = \alpha \times \text{best} + (1 - \alpha) \times \text{worst}$

   - The best is 40 and the worst is −15. The 20 is not used.
   - 0.6 × 40 + 0.4 × (−15)
   - 24 − 6 = **18%**

   </details>

## Before moving on
<!-- bite: 7d56efd9-b05f-462c-8a82-5d91ab07cc3b -->

You can choose from a payoff table with probabilities and without them, and name four ways to manage risk. If you can explain why the careful friend and the dreamer cook different pots, move on.

**Next:** [[engineering-economics/25-sensitivity-analysis|Sensitivity Analysis]]. Your present worth says accept. But you guessed the cost, the income and the life. Which wrong guess would turn your yes into a no?

## Related
<!-- bite: d5c2dbdf-7c8d-4ebe-b08d-709ded481806 -->

- [[engineering-economics/22-risk-and-uncertainty-1|Risk and Uncertainty 1]]: how to tell risk from complete ignorance.
- [[operations-research/14-decision-analysis-and-game-theory|Decision Analysis and Game Theory]]: decisions that come one after another, drawn as a tree.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: 67206bbf-4634-4b1a-89ff-bc7d6234b798 -->

**Level:** Beginner.

**Covers:** payoff tables, decisions under risk, the Laplace, Wald, maximax, Savage and Hurwicz rules, and four ways to manage risk, with five worked examples on one table of three pots of rice.

**Source:** the author's own GEG 501 note, section 9 (textbook unit 5). The Hurwicz formula was added from standard decision analysis. The amounts are made-up numbers.
