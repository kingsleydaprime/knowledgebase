---
id: 4dfadb52-100f-480a-bdf5-e089dcbc3201
---

# Random Numbers 3: Period, Combined Generators and Streams

**The period of a random number generator is the number of values it produces before its sequence starts repeating.**

## Before you start
<!-- bite: 2d3e114e-f500-4b1b-bf6e-27428fb317d2 -->

You should have read [[systems-simulation/19-random-numbers-2|19 — Random Numbers 2]].

After this lesson you will be able to:

1. state the longest possible period for mixed and multiplicative generators, and the conditions that reach it;
2. show how a bad seed shortens the period;
3. explain combined generators and random number streams.

## What the period is
<!-- bite: bbe69967-6227-4fa9-969c-3141efa79725 -->

[[systems-simulation/19-random-numbers-2|Lesson 19]] made numbers with a linear congruential generator. But how long before they repeat? The generator only has m possible values, 0 to m − 1. As soon as it produces a value it has produced before, the whole sequence from there repeats, because each X depends only on the one before. We write the period as P.

A long period matters: once the sequence repeats, the simulation is reusing the same randomness and its results stop being independent. A large modulus also helps in a second way: it gives a fine spacing between possible values (maximum density), so the numbers cover [0, 1] smoothly instead of in coarse steps.

## Think of it like this
<!-- bite: d163f2a9-1278-4fcf-b1f7-a4eff2447654 -->

Think of a bicycle chainring turning through every position before it comes back to the same tooth. A small ring with a worn tooth skips positions and repeats early; a sound ring visits every position exactly once per revolution, and only the revolution after that repeats.

A generator's values are those positions. Its period is one full revolution: how many distinct numbers it visits before the first repeat forces the whole sequence to start again. **Where the analogy stops working.** A chainring visits positions in a fixed order whatever the rider does, while a badly seeded generator can be trapped on a short sub‑cycle of positions and never reach the rest of the ring at all.

## Terms used in period and streams
<!-- bite: 543fd2e0-a63b-45a2-8091-94b1915a2877 -->

1. **Period $P$:** This is how many numbers a generator gives before its values start repeating.
2. **Relatively prime:** This means two whole numbers share no common factor greater than $1$, as $7$ and $1024$ do not.
3. **Seed:** This is the starting value $X_0$, which can shorten the period even when the constants are sound.
4. **Combined generator:** This is two or more multiplicative generators joined together for a far longer period.
5. **Stream:** This is a separate piece of a generator's sequence, starting from its own seed, reserved for one source of randomness.

## The three rules for the longest period
<!-- bite: 580aeb2f-3c34-41b4-89df-3961a9981223 -->

| Generator | Longest period | When it is reached |
| --- | --- | --- |
| Mixed, $m = 2^b$ | $P = m$ | $c$ is relatively prime to $m$ (no common factor), and $a = 1 + 4k$ |
| Multiplicative, $m = 2^b$ | $P = m/4$ | the seed is odd, and $a = 3 + 8k$ or $5 + 8k$ |
| Multiplicative, $m$ prime | $P = m - 1$ | the smallest $k$ for which $a^k - 1$ is divisible by $m$ is $k = m - 1$ |

Here k is any whole number, so "a = 1 + 4k" means a is one of 1, 5, 9, 13, ...

## Worked example 1: a bad seed
<!-- bite: a4fb85a4-4f3f-4fb6-88a0-bdc422a4429a -->

Take the multiplicative generator a = 13, m = 64, c = 0. Here m = 2⁶ and 13 = 5 + 8 × 1, so the rule promises P = 64/4 = 16, but only with an odd seed.

1. **Seed 1 or seed 3:** period 16, the maximum.
2. **Seed 2:** period 8.
3. **Seed 4:** period 4.

An even seed throws away part of the cycle. The constants were fine; the seed spoiled them.

## Seeing worked example 1
<!-- bite: 4b8f205a-40da-4361-83c7-8ef740b5bdb8 -->

![Periods of the multiplicative generator a 13, modulus 64, by seed: seeds 1 and 3 give the maximum period 16, even seed 2 gives 8, and even seed 4 gives only 4.](images/ss-18-bad-seed.svg)

## Worked example 2: a full mixed period
<!-- bite: 9c47e5f7-35a4-42be-9c53-9afe258e30b7 -->

The mixed generator a = 5, c = 3, m = 16 meets both conditions: 3 has no common factor with 16, and 5 = 1 + 4 × 1. So it reaches the full period P = m = 16, visiting every value 0 to 15 exactly once before repeating, whatever the seed.

## Seeing worked example 2
<!-- bite: cc0b660e-dc40-40ae-aea8-d2cd14e3cb81 -->

![The full mixed cycle with multiplier 5, increment 3 and modulus 16 from seed 7: the values 6, 1, 8, 11, 10, 5, 12, 15, 14, 9, 0, 3, 2, 13, 4 and back to 7 visit every value from 0 to 15 exactly once, so the period is the full 16.](images/ss-18-full-cycle.svg)

## Worked example 3: a mixed generator that fails one condition
<!-- bite: 4c0885d0-518f-4201-b881-7f7cdf054469 -->

**Formula.** For mixed $m = 2^b$, the longest period is $P = m$ when $c$ is relatively prime to $m$ and $a = 1 + 4k$.

**Knowns:** $m = 32$, $a = 5$, $c = 6$, seed $1$. **Want:** does it reach $P = 32$, and if not, where does it stop $=?$

## Worked example 3 continued: even increment, trapped among the odds
<!-- bite: 10e1e8a9-557d-4376-a50e-8b30b8883aaa -->

**Put in the values:** $a = 5 = 1 + 4 \times 1$ passes. But $c = 6$ shares the factor $2$ with $m = 32$, so the coprime condition fails.

Running it from seed $1$ gives $11$, $29$, $23$, $25$, $3$, \ldots — every value odd, because odd times $5$ plus even $6$ stays odd. There are only $16$ odd values on a dial of $32$, and the sequence cycles through them with period $\mathbf{16}$, half the promised maximum.

## Seeing worked example 3
<!-- bite: fe3db562-da89-425d-bda5-356401572156 -->

![A mixed generator with modulus 32, multiplier 5 and increment 6 checked against the longest-period rules: the multiplier passes but increment 6 shares a factor with 32, so from seed 1 the period is only 16 instead of the maximum 32.](images/ss-18-conditions.svg)

## Check your understanding: the period rules
<!-- bite: 136412f9-96f0-45e2-b479-7b65db71e7bd -->

Try each one before you open the answer.

1. <!-- q: exact id="2bc3175e" answer="64" -->
   A mixed generator has $m = 64$, $c = 7$ and $a = 13$. What is its period?

   <details><summary>Answer</summary>

   $c = 7$ shares no factor with $64$, and $a = 13 = 1 + 4 \times 3$. Both conditions hold, so $P = m = \mathbf{64}$.

   </details>

2. <!-- q: exact id="ed64a021" answer="16" -->
   A multiplicative generator has $m = 64$, $a = 11$ and an odd seed. What is its period?

   <details><summary>Answer</summary>

   $a = 11 = 3 + 8 \times 1$ and the seed is odd, so $P = m/4 = 64/4 = \mathbf{16}$.

   </details>

3. <!-- q: mcq id="65668774" -->
   A mixed generator has $m = 32$, $c = 6$ and $a = 5$. Does it reach the full period of 32?

   - [ ] Yes, because $a = 1 + 4k$
   - [x] No, because $c$ and $m$ share the factor 2
   - [ ] Yes, because $m$ is a power of 2
   - [ ] No, because $a$ is odd

   <details><summary>Answer</summary>

   $a = 5 = 1 + 4 \times 1$ is fine, but $c = 6$ is even, so it shares the factor 2 with $32$. One condition fails, so the period is shorter than 32.

   </details>


## Worked example 4: streams that keep a comparison fair
<!-- bite: 0227a422-dd0c-47b2-b149-e269702bf97d -->

**Setup.** A model compares two cashiers against three. Trace what happens to the randomness when the design changes.

1. **One stream for everything:** adding the third cashier inserts extra service draws into the one sequence, so every later arrival also changes. The two runs no longer see the same customers.
2. **One stream per source:** arrivals draw from their own seed, service times from theirs, breakdowns from theirs. Adding a cashier consumes more service numbers and leaves the arrivals stream untouched.

## Worked example 4 continued: same customers, different design
<!-- bite: 3c1351a8-6d90-46b6-977e-a27e6e39cfed -->

3. **Rerun the comparison:** both designs face identical arrival times and identical service times per customer.
4. **Read the result:** any difference in waiting comes from the extra cashier, not from a luckier day. That is the whole point of streams below.

## Seeing worked example 4
<!-- bite: e60f0179-4145-4ead-b496-7e5a903e2363 -->

![Separate random-number streams for one source each: arrivals, service times and breakdowns each draw from their own seed into the model, so comparing two cashiers against three replays identical customers and any difference in waiting comes from the design, not from luck.](images/ss-18-streams.svg)

## Combined generators
<!-- bite: c40bf01f-8a75-4c3a-8bea-9fcd077dfbe8 -->

With modern computing, a single generator with a period of around 2 billion (about 2³¹) is too short: a big simulation can use that many numbers in minutes. **Combined generators** join two or more multiplicative generators. L'Ecuyer's method gives periods of order 10¹⁸, far longer than any simulation needs.

## Streams
<!-- bite: d834c3b2-f9b6-437b-98d8-3ea2fc865e9c -->

A **stream** is a separate piece of the generator's sequence, starting from its own seed. Give each source of randomness its own stream: one for arrivals, one for service times, one for breakdowns.

The point is fair comparison. If you add a teller and rerun, the arrivals stream is untouched, so both designs see exactly the same customers. The difference in waiting time then comes from the extra teller, not from a luckier day.

## Common pitfalls
<!-- bite: 456da6f1-401c-428c-8038-5b14e622df58 -->

1. **Using an even seed with a multiplicative $2^b$ generator.** It shortens the period.
2. **Forgetting the c condition.** For the full mixed period, c must have no common factor with m.
3. **One stream for everything.** Changing one part of the model then reshuffles all the randomness, and comparisons get noisy.
4. **Assuming the maximum period from the constants alone.** Worked example 3 meets one condition and misses the other; both must hold, seed included.
5. **Treating a long period as a quality proof.** A long cycle can still be patterned; that is what the tests of [[systems-simulation/21-testing-random-numbers-1|lesson 21]]–[[systems-simulation/22-testing-random-numbers-2|lesson 22]] are for.
6. **Restarting every stream at the same seed.** Two sources fed identical streams march in lockstep, correlating arrivals with service times by accident.

We can now make good-looking numbers. But looking good isn't proof. Next lesson tests them, starting with the Kolmogorov-Smirnov test for uniformity.

## Limits: the rules cover the dials they cover
<!-- bite: b07c49ff-7db4-468c-96d4-a080cff28b4a -->

- **The longest-period rules are for prime‑power and prime moduli.** Other moduli have their own behaviour, so a table value from one row never transfers to another.
- **Period is a length, not a certificate.** Worked example 2 visits every value and could still correlate neighbours; uniformity and independence are tested separately.
- **Combined generators solve length, not design.** A period of $10^{18}$ removes the repeat problem and leaves the fair‑comparison problem, which only streams address.

## Check your understanding
<!-- bite: 4ec50c3f-5fd4-4bb2-bf06-7e1671a304a0 -->

Try each one before you open the answer.

1. <!-- q: exact id="6464ab26" answer="256" -->
   A multiplicative generator has m = 1,024 (that is 2¹⁰), a = 5 + 8k and an odd seed. What is its period?

   <details><summary>Answer</summary>

   256: for a multiplicative generator with $m = 2^b$, the longest period is $m/4 = 1024/4$.

   </details>

2. <!-- q: exact id="3f4bda2d" answer="1024" accept="1,024" -->
   A mixed generator has m = 1,024, c = 7 and $a = 1 + 4k$. What is its longest period?

   <details><summary>Answer</summary>

   1,024: a mixed generator with $m = 2^b$ reaches $P = m$ when $c$ is relatively prime to $m$ (7 is odd, so it shares no factor with 1,024) and $a = 1 + 4k$.

   </details>

3. <!-- q: exact id="e22568c0" answer="100" -->
   A multiplicative generator has a prime modulus m = 101, with a chosen to give the longest period. What is that period?

   <details><summary>Answer</summary>

   100: with m prime, the longest period is m − 1.

   </details>

4. <!-- q: mcq id="26f14c60" -->
   The multiplicative generator a = 13, m = 64 is run from seed 4. What goes wrong?

   - [ ] Nothing; every seed gives period 16
   - [x] The period drops to 4, because the seed is even
   - [ ] The numbers all come out as 0
   - [ ] The generator becomes mixed

   <details><summary>Answer</summary>

   The period drops to 4. The full period of m/4 = 16 needs an odd seed; seed 2 gives 8 and seed 4 gives 4.

   </details>

5. <!-- q: open id="515f2341" -->
   A model compares two and three cashiers. Why should arrivals, service times and breakdowns each use their own random number stream?

   <details><summary>Answer</summary>

   So that changing the design doesn't change the randomness. With separate streams, both designs see the same arrival times and the same service times, so any difference in waiting comes from the extra cashier and not from a different, luckier sequence of customers.

   </details>

## Check your understanding: worked problems
<!-- bite: 4004aba0-d1e9-4fb1-8a69-f038016b3ccd -->

Use the longest-period rules, then the values, on each calculable one.

1. <!-- q: exact id="170fbce2" answer="128" -->
   A multiplicative generator has $m = 512$ ($2^9$), with $a = 3 + 8k$ and an odd seed. What is its longest period?

   <details><summary>Answer</summary>

   Formula: for multiplicative $m = 2^b$ the longest period is $m/4 = 512/4 = \mathbf{128}$.

   </details>

2. <!-- q: exact id="984f3f9c" answer="512" -->
   A mixed generator has $m = 512$, $c = 9$ and $a = 1 + 4k$. What is its longest period?

   <details><summary>Answer</summary>

   Formula: mixed $m = 2^b$ reaches $P = m$ when $c$ is relatively prime to $m$ ($9$ is odd, so it shares no factor with $512$) and $a = 1 + 4k$. Period $= \mathbf{512}$.

   </details>

3. <!-- q: exact id="26b3a662" answer="2" -->
   A multiplicative generator has $X_0 = 2$, $a = 5$, $c = 0$ and $m = 16$. What is its period?

   <details><summary>Answer</summary>

   Run it: $5 \times 2 \bmod 16 = 10$, then $5 \times 10 \bmod 16 = 50 \bmod 16 = 2$, which is the seed again. The sequence is $2, 10, 2, 10, \ldots$, a period of $\mathbf{2}$ — an even seed trapped on a two‑value cycle.

   </details>

4. <!-- q: mcq id="7baad357" -->
   A team compares a model with manual service times against the same model with exponential service times, all drawn from one stream. What goes wrong with the comparison?

   - [ ] Nothing; one stream is always fairest
   - [x] Changing the service draws reshuffles every later arrival too, so the runs face different customers
   - [ ] The period becomes shorter than the modulus
   - [ ] The arrivals stream becomes multiplicative

   <details><summary>Answer</summary>

   With one stream, every draw shifts the sequence for everything after it. Separate streams for arrivals and for service keep the customers identical across the two designs, so only the service distribution differs.

   </details>

## Before moving on
<!-- bite: 07ee82dc-b1b8-4739-9628-baeeca1fc72d -->

You can find a generator's longest period and explain combined generators and streams. **Next:** [[systems-simulation/21-testing-random-numbers-1|21 — Testing Random Numbers 1]].

## Related
<!-- bite: 12ad07a3-3364-4455-be54-66fee9ca3f67 -->

- Previous: [[systems-simulation/19-random-numbers-2|19 — Random Numbers 2]] — making numbers with multiply, add and remainder.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: a0fcdcbf-fff8-4be5-8be8-90d6662381a7 -->

**Level:** Intermediate. **Covers:** the period, the three longest-period rules, the bad-seed example, a full mixed period, combined generators and streams.

**Where it sits:** in part 4 (random numbers and Monte Carlo).

**Source:** the author's own SSG 517 study notes, section 4. The full mixed period example is added for this lesson; every period here is checked in `scripts/diagrams/systems_simulation.py`.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and a numbered terms list; the bad-seed and full-period examples rebuilt as worked examples 1 and 2, with a failed-condition mixed case and a fair-comparison streams trace as worked examples 3 and 4 — each pictured from `scripts/diagrams/systems_simulation.py`; pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
