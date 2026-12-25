---
id: 2d3fefb1-01c8-49b6-95f4-aa9508c9f416
---

# Fintech Engineer

**A fintech engineer builds software that moves, stores or lends money: transfers, card payments, wallets, loans, savings apps, and the systems that catch fraud.**

## Before you start
<!-- bite: 7529da34-2203-4510-bfe9-2b2e0a345526 -->

You've read [[tech-careers/02-software-engineer|Software Engineer]] and [[tech-careers/12-cyber-security-engineer|Cyber Security Engineer]].

After this lesson you will be able to:

- describe what a fintech engineer builds and their normal day;
- explain why AI is adding fintech work, not removing it;
- say what the numbers show about money moving digitally in Nigeria;
- list the skills, in order, with the vault's lessons for each;
- describe the project that proves you can do the job.

## What a fintech engineer is
<!-- bite: 6b42ae8f-d7e9-4273-942e-da2e7a11d8b2 -->

Fintech is the busiest corner of Nigerian tech. What does it take to build software where every bug is somebody's money? When you send ₦5,000 to a friend and it lands in seconds, a chain of fintech engineers' systems made sure it left your account once, arrived once, and can be traced if anything goes wrong.

Fintech engineering is software engineering ([[tech-careers/02-software-engineer|lesson 02]]) with three extra demands: **correctness** (money can't be lost or doubled), **security** ([[tech-careers/12-cyber-security-engineer|lesson 12]]: thieves target money first), and **regulation** (the Central Bank sets rules, and auditors check them).

## Think of it like this
<!-- bite: e0cf3b5b-24b2-4450-90ef-7f65f923f359 -->

Think of a bus conductor collecting fares. If they lose track of one passenger's change, it's a small problem. Now picture a conductor taking fares from millions of passengers a second, on thousands of buses, where every naira must balance at the end of the day and the regulator can ask for any receipt from five years ago.

That's a fintech engineer's world. A small mistake, repeated a million times, is a disaster.

Where the picture stops working: a conductor can count coins by hand. At fintech scale, only software that's correct by design will do.

## Terms used in this lesson
<!-- bite: b6203b5c-b58b-4ae6-b449-58eb10229e75 -->

1. **Ledger**: A ledger is the record of every movement of money, where every debit has a matching credit and the totals always balance.
2. **Idempotency**: An operation is idempotent if doing it twice has the same effect as doing it once, so a retried transfer doesn't charge twice.
3. **Reconciliation**: Reconciliation is checking your records against the bank's or partner's records and explaining every difference.
4. **KYC**: KYC (know your customer) is the legal checks that confirm who a customer is, like BVN and ID checks.
5. **Credit scoring**: Credit scoring is deciding how likely someone is to repay a loan, now often with machine learning.

## 1. A normal day
<!-- bite: cffa6733-559c-41b0-96c3-dbb37ecf189d -->

![One normal day for a fintech engineer: stand-up, investigating a failed transfer, building a payment feature safely, reviewing fraud model alerts, a compliance check](images/tc-fintech-day.svg)

1. **9:00, stand-up.**
2. **9:30, trace a failed transfer**: a customer was debited but the money didn't arrive. Follow it through every system; reverse it or complete it.
3. **11:00, build a payment feature**: scheduled transfers. The hard part isn't the screen; it's making sure a network retry never sends the money twice.
4. **14:30, review fraud alerts**: the model blocked 40 transfers overnight. Were they fraud, or real customers?
5. **16:00, compliance check**: does the new feature meet the Central Bank's rules?

## 1. A normal day: what it tells you
<!-- bite: 2963d6d4-11df-411b-b7a7-c515dd45bf44 -->

**Correctness beats speed.** In most software a bug annoys someone; in fintech it moves real money to the wrong place. That's why the job pays well, and why careful engineers do well in it.

## 2. Where it's heading: second fastest worldwide
<!-- bite: 9d85f677-5f77-4920-be1b-d79346a4661a -->

The World Economic Forum's *Future of Jobs Report 2025* ranks **fintech engineers** as the **second fastest-growing job** in the world by percentage, after big data specialists ([[tech-careers/07-data-engineer|lesson 07]]).

**Why AI adds work here.** Banks and fintechs are putting AI into fraud detection, credit decisions and customer support. Each of those touches money and regulation, so each needs engineers who understand both, and humans who can explain to a regulator why the system decided what it did. AI makes fintech engineers more needed, not less.

## 2. Where it's heading: Nigeria went digital
<!-- bite: 8ad92d1f-8b9a-4ef8-a789-839be1dd8c0d -->

![NIBSS data: value moved through NIBSS Instant Payment rose from about 600 trillion naira in 2023 to about 1,070 trillion naira (1.07 quadrillion) in 2024](images/tc-nibss.svg)

NIBSS (Nigeria Inter-Bank Settlement System) runs the instant transfer system most Nigerian transfers pass through. In 2024 it moved about **₦1.07 quadrillion** (₦1,070 trillion), up from about **₦600 trillion** in 2023, across **11.2 billion** transactions.

In words: Nigerians now move most of their money by transfer, and every one of those transfers runs on software fintech engineers build and keep running.

## 3. What you need to know
<!-- bite: 1313ede8-7a48-40a3-a64c-4687ec77a714 -->

![The route through the vault for fintech: the software engineer route with backend first, database transactions, idempotent APIs, building a payment system, security, then data science and ML for fraud and credit](images/tc-fintech-route.svg)

Learn them in the order the picture shows; the next part lists each one with its lesson.

## 3. What you need to know, in order
<!-- bite: 64873fe8-ba01-4f79-8468-26bf5417ef77 -->

1. **The software engineer route** ([[tech-careers/02-software-engineer|lesson 02]]), with [[backend/index|Backend]] first.
2. [[databases/23-transactions-and-acid-1/index|Transactions and ACID]]: how a database keeps money from vanishing mid-transfer.
3. [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and retries]]: making sure a retry never charges twice.
4. [[backend/16-build-real-systems/02-payment-processing/index|Building a payment system]]: ledgers, reconciliation and the whole flow.
5. Security: [[cybersecurity/04-web-security/index|web security]], [[cybersecurity/14-api-security/index|API security]], [[cybersecurity/05-cryptography/index|cryptography]].
6. For fraud and credit work: [[data-science/index|Data Science]] and [[machine-learning/06-classical-ml/index|classical ML]].

**Not in the vault yet:** finance basics (how banks, cards and settlement work) and Nigerian financial regulation. Read the Central Bank's guidelines for the area you work in.

## 4. How people get in
<!-- bite: 4e05e445-ad70-4dc5-8130-a546ee1fbc51 -->

**Software engineer first**, often straight into a fintech as a junior backend engineer. Fintechs hire juniors, but they look for evidence that you're careful: tests, clear thinking about failure, a project that handles money correctly.

**The proof project:** a small wallet service (play money, never real) that:

1. keeps a double-entry ledger: every debit has a matching credit, and the totals always balance;
2. makes transfers idempotent: send the same request twice, money moves once;
3. survives failure: kill it halfway through a transfer, and it ends in a correct state;
4. reconciles: compares its records with a fake "bank" file and reports every difference;
5. has tests for all of the above, and a write-up of the hardest failure case.

## 4. How people get in: interviews
<!-- bite: 65da2fb5-19dc-4b3c-9415-a8311a8cc911 -->

Fintech interviews go deep on databases (transactions, locking), API design (what happens on a retry?), and system design for payments. The vault's [[backend/interview/index|Backend interview prep]] and [[databases/interview/index|Databases interview prep]] cover those.

## 5. The Nigerian angle
<!-- bite: def59b79-968f-4340-9205-e4c3700c8231 -->

**This is Nigeria's strongest tech sector.** Payments companies, digital banks, lenders and savings apps have grown into some of Africa's biggest tech companies, and fintech is one of the biggest employers of engineers in Nigerian tech. Many of them also serve other African countries, so the experience travels.

**Local problems are the job**: failed transfers, network drops mid-payment, agent banking in places with no bank branch, fraud and SIM-swap scams, BVN and NIN checks. Engineers who've solved these are valued abroad too.

**Regulation is part of the work.** The Central Bank of Nigeria licenses and regulates payment companies, and the **Nigeria Data Protection Act 2023** governs customer data. Knowing the rules for your area makes you more useful than someone who only knows the code.

We haven't found a reliable, recent source for Nigerian fintech salaries, so this lesson doesn't quote one.

## Common pitfalls
<!-- bite: ced2e87f-9143-4cb2-a81a-488ba0fcad74 -->

1. **Treating money like any other number.** Use whole kobo or a proper decimal type, never floating point, and a ledger, never a single balance field you overwrite.
2. **Ignoring retries.** Networks fail mid-request. Without idempotency, customers get charged twice.
3. **Skipping security.** Money attracts attackers first. [[tech-careers/12-cyber-security-engineer|Lesson 12]] isn't optional here.
4. **Testing only the happy path.** The failures are the job: timeouts, duplicates, partial transfers.

## Check your understanding
<!-- bite: 79f52165-b173-4d02-aec3-549f42e05ca7 -->

1. <!-- q: mcq id="3342e239" -->
   A customer's phone loses network just after tapping "Send". The app retries the request. What stops the customer being charged twice?

   - [ ] a faster database
   - [x] idempotency: the server recognises the repeated request and moves the money only once
   - [ ] a bigger server
   - [ ] asking the customer to wait

   <details><summary>Answer</summary>

   Idempotency. The request carries a key; the server sees it has already handled that key and doesn't move the money again.

   </details>

2. <!-- q: exact id="2c4fe529" answer="1070" accept="1,070,1.07 quadrillion,₦1,070 trillion,1070 trillion" -->
   NIBSS data: value moved through NIBSS Instant Payment was about ₦600 trillion in 2023 and about ₦1.07 quadrillion in 2024. How many trillion naira is ₦1.07 quadrillion? (1 quadrillion = 1,000 trillion.)

   <details><summary>Answer</summary>

   1,070 trillion naira: 1.07 × 1,000.

   </details>

## Check your understanding: more questions
<!-- bite: 492a1d2b-da16-4a93-aba8-fec5a8d9b3c8 -->

1. <!-- q: open id="19ac29f6" -->
   Why does this lesson say AI is adding fintech jobs rather than removing them?

   <details><summary>Answer</summary>

   Banks and fintechs are putting AI into fraud detection, credit decisions and support. Each touches money and regulation, so each needs engineers who understand both, and people who can explain the system's decisions to regulators.

   </details>

2. <!-- q: open id="01dcb6fc" -->
   In a double-entry ledger, a customer sends ₦5,000 to a friend. What two entries are written, and what must be true of the totals?

   <details><summary>Answer</summary>

   A debit of ₦5,000 from the sender's account and a credit of ₦5,000 to the friend's account. Debits and credits always balance, so the totals stay equal.

   </details>

3. <!-- q: open id="4ba22231" -->
   Why should money never be stored as a floating-point number?

   <details><summary>Answer</summary>

   Floating point can't represent many decimal amounts exactly, so tiny rounding errors creep in and, over millions of transactions, the books stop balancing. Use whole kobo (integers) or a decimal type.

   </details>

## Before moving on
<!-- bite: 9d198c77-324c-4d15-8578-23808eb043c3 -->

You can describe a fintech engineer's work and day, explain why AI adds fintech work, describe how much Nigerian money now moves digitally, list the route through the vault, and describe a proof project.

**Next:** [[tech-careers/26-biomedical-and-health-tech-engineer|Biomedical and Health Tech Engineer]]: another industry where mistakes are costly and regulators check the work.

## About this lesson
<!-- bite: 5d11a723-8a9c-4cf2-814d-edf176054471 -->

- **Level:** beginner. Part of [[tech-careers/index|Tech Careers]].
- **Sources:** World Economic Forum, [*Future of Jobs Report 2025*](https://www.weforum.org/publications/the-future-of-jobs-report-2025/in-full/2-jobs-outlook/) (fintech engineers second among the fastest-growing jobs by percentage). NIBSS data reported by Nairametrics, [*E-payment transactions in Nigeria hit all-time high of N1.07 quadrillion in 2024*](https://nairametrics.com/2025/01/29/e-payment-transactions-in-nigeria-hit-all-time-high-of-n1-07-quadrillion-in-2024), 29 January 2025 (NIP value about ₦1.07 quadrillion in 2024 against ₦600 trillion in 2023; 11.2 billion transactions processed by NIBSS, up from 9.7 billion). Checked 2026-12-09.
- **Not checked:** Nigerian salary figures; none quoted. NIBSS's own full-year 2025 figures weren't found, so 2024 is the latest year used.
- **Pictures:** made by `scripts/diagrams/careers.py`; the normal day is an illustration, not survey data.
- **Written:** 2026-12-09. Reported, not lived.
