---
id: 81f6ce3e-d598-4bb1-93f8-ec0169868b04
---

# Software Systems Engineering

**In many modern systems, software does most of the work, and it fails in ways that metal and wires never do.**

## Before you start
<!-- bite: bafbfa7e-fe95-44f8-87ec-1a52436a2808 -->

- You know what a system is, and why it can fail when every part works: [[systems-engineering/01-what-systems-engineering-is|What Systems Engineering Is]].
- You can write a requirement that can be tested: [[systems-engineering/05-requirements|Requirements]].
- You know what an interface is, the place where two parts meet: [[systems-engineering/07-architecture-and-interfaces|Architecture and Interfaces]].

**What you will be able to do after this lesson:**

1. Say how software differs from the other parts of a system.
2. Share a time limit out between the steps of a job, and see whether it fits.
3. Work out how many computers a busy system needs.
4. Explain why nobody can test everything, and what to do about it.
5. Keep a system working while its software keeps changing.

## What software systems engineering is
<!-- bite: 0446e5fe-29e9-48db-bdcd-cb70663d8f8b -->

A car used to be metal, rubber and petrol. Today a car also runs millions of lines of software, which decide when to brake, how much fuel to burn and what the screen shows. So who makes sure that the software, the machine and the driver all work together? That is this job.

> **Software systems engineering is the use of systems engineering for systems in which software does most of the work: it covers the requirements, design, building, testing, use and change of the software as one part of the whole system.**

Breathe, it's friendlier than it sounds. **Software** is the list of instructions a computer follows. **Hardware** is everything you can touch: the screen, the battery, the wheels. The last few words are the important ones: *as one part of the whole system*. A software engineer asks, "Does my program work?" A software systems engineer asks, "Does the bus, the driver, the passenger and the program work, together?"

## Think of it like this
<!-- bite: 21280a8f-198c-4cc4-beee-d10461ac1bed -->

You hire a new cook who does exactly what is written, and nothing else. Your recipe says "add salt", but it doesn't say how much, so the cook stands there. It says "boil the rice", but it doesn't say when to stop, so the rice burns. The cook isn't stupid and isn't tired. The recipe was unfinished.

Software is the recipe, and the computer is that cook. When a system like this fails, nothing is broken: the computer did exactly what it was told.

**Where the picture stops working:** you can see a cook burning the rice, and shout. A computer makes a million mistakes in a second, with no smell and no smoke.

## One example: the bus card
<!-- bite: b913f300-a9b2-4dae-9235-d0c1d86bf8ec -->

A city's buses stop taking cash. You load money on a plastic card, and you tap it on a reader when you enter the bus.

![The bus card system: a card taps a reader on the bus; the reader sends the day's taps to the main computer; an agent's phone loads money through the same main computer](images/se-bus-card.svg)

1. **The card** remembers how much money you have.
2. **The reader** on the bus takes the fare and beeps.
3. **The main computer** keeps the record of every tap and every payment.
4. **The agent's phone** loads money on your card.

## What makes software different
<!-- bite: 68977f15-7b4c-4666-b0d4-48775771e486 -->

1. **You can't see it.** A cracked wall shows. A mistake in a program sits quietly until the day it matters.
2. **It doesn't wear out.** Bus tyres get old. Software gives the same answer on day 1,000 as on day 1.
3. **Every copy is the same.** If one tyre is bad, one bus stops. If one line of software is bad, **every** bus stops, on the same morning.
4. **It is easy to change, so it is easy to break.** Nobody changes a bridge on a Friday evening. People change software on Friday evening all the time.
5. **It holds everything together.** The reader, the card and the phone meet only through software, so mistakes at the joins show up there.

## If it doesn't wear out, why does it get worse?
<!-- bite: 458f9752-3906-4ddd-af45-13ce0a369a32 -->

Because people keep changing it. Each change repairs something or adds something, and some changes bring in a new mistake.

![Two sketches of failures against time. Hardware: high at first, low for a long time, then rising as parts wear out. Software: falling as mistakes are fixed, but jumping up a little at every change](images/se-wear.svg)

A tyre fails because of **age**. Software fails because of **mistakes that were always there**, or that came in with the last change. So you don't protect software by replacing it every five years. You protect it by being careful every time you change it. We come back to this at the end.

## Which part should do the job?
<!-- bite: 8bacd021-7a3b-4fd7-9f6f-ba8a0e08c560 -->

Take one requirement: *"The system shall not let a blocked card pay."* Who does it? The reader could keep a list of blocked cards. Or the main computer could check each tap. Or the driver could look at a screen.

Sharing the jobs out like this is called **allocation**. A simple guide:

- Give a job to **hardware** when it must be very fast, or when it must keep people safe even if the program stops.
- Give a job to **software** when the rule may change later. Fares go up; a program can be updated, and a printed board can't.
- Give a job to **a person** when it needs judgement, such as helping a passenger whose card is damaged.

Software can do nearly anything, so people give it everything. But each job takes time, and that's our next problem.

## Sharing out the time
<!-- bite: 474d9e3c-b620-4d23-8ee1-61c6c168eab7 -->

A bus is at a stop, and forty people want to enter. If each tap takes three seconds, that is two minutes at every stop. So there is a requirement: *"The reader shall finish a tap within 500 milliseconds."*

A **millisecond (ms)** is one thousandth of a second, so 500 ms is half a second. One tap is made of small steps, and each step uses some of the time. A list that shares a limit out between the steps is called a **budget**, just like money. In words: add up the steps, and compare the total with the limit.

$$\text{margin} = \text{limit} - (t_1 + t_2 + t_3 + \cdots)$$

Here $t_1$, $t_2$ and so on are the times of the steps. The **margin** is what is left over. If it is negative, you have spent more time than you have.

## Worked example 1: does the tap fit?
<!-- bite: e7e0aaaa-594a-4dac-8838-ad251d02ec73 -->

Reading the card takes 100 ms. Checking the balance takes 20 ms. Writing the new balance takes 180 ms. The beep and the green light take 50 ms. The limit is 500 ms.

$$\begin{aligned}
\text{margin} &= \text{limit} - (t_1 + t_2 + t_3 + t_4) &&\text{put the values in} \\
&= 500 - (100 + 20 + 180 + 50) &&\text{add the steps} \\
&= 500 - 350 &&\text{subtract} \\
&= \mathbf{150 \text{ ms}}
\end{aligned}$$

It fits, with 150 ms to spare. That is $\dfrac{150}{500} = 30\%$ of the limit, which is a healthy margin.

![A bar 500 ms long filled with four steps, 100, 20, 180 and 50 ms, and 150 ms left empty at the end](images/se-budget-1.svg)

## Worked example 2: ask the main computer first
<!-- bite: 3f47e2ff-8947-4781-bf7d-1494f8592e99 -->

Somebody says: "Let the reader ask the main computer before it takes the fare. It's safer." Sending the question over the phone network and getting the answer takes 400 ms more.

$$\begin{aligned}
\text{margin} &= \text{limit} - \text{total} &&\text{put the values in} \\
&= 500 - (350 + 400) &&\text{add} \\
&= 500 - 750 &&\text{subtract} \\
&= \mathbf{-250 \text{ ms}}
\end{aligned}$$

It doesn't fit, by a quarter of a second. And where there is no network, the bus can't take anybody at all.

So the reader must decide **alone**, and send its taps to the main computer later. That choice has a price: a card blocked this morning may still work until the reader gets the new list. You found that out with a small sum, before anybody wrote a program.

![The same 500 ms limit, but the steps now need 750 ms, so the bar runs 250 ms past the limit](images/se-budget-2.svg)

## Worked example 3: how many computers?
<!-- bite: 1d453d71-4f52-4109-81aa-c31c39272f38 -->

In the morning rush, 90,000 taps arrive in 1.5 hours. In the worst minute, taps come 3 times faster than the average. One computer can handle 20 taps each second. How many computers do you need, with one spare?

First, the average. 1.5 hours is $1.5 \times 3600 = 5400$ seconds.

$$\begin{aligned}
\text{average} &= \frac{\text{taps}}{\text{seconds}} &&\text{put the values in} \\
&= \frac{90\,000}{5400} &&\text{divide} \\
&= 16.7 \text{ taps each second}
\end{aligned}$$

The worst minute is $3 \times 16.7 = 50$ taps each second. Then:

$$\begin{aligned}
\text{computers} &= \frac{\text{worst rate}}{\text{rate of one computer}} &&\text{put the values in} \\
&= \frac{50}{20} &&\text{divide} \\
&= 2.5 &&\text{round up, because half a computer is no use} \\
&= \mathbf{3}
\end{aligned}$$

With one spare, buy **4**. If you had planned for the average, you would have bought one, and it would have failed on the first morning.

![Bars: the average is 16.7 taps a second, the worst minute is 50, and three computers can take 60](images/se-load.svg)

## Worked example 4: why you can't test everything
<!-- bite: c8c9ae30-d4e6-4263-98ad-871336a83006 -->

At each tap, the reader asks yes-or-no questions. Is the card blocked? Is there enough money? Is it a student card? How many different cases can there be?

One question gives 2 cases. Each new question **doubles** the number, because every old case can now happen with a yes or with a no.

$$\begin{aligned}
\text{cases} &= 2^n &&\text{put in } n = 3 \\
&= 2 \times 2 \times 2 &&\text{multiply} \\
&= \mathbf{8}
\end{aligned}$$

Eight is easy. But 10 questions give $2^{10} = 1024$ cases, and 20 questions give $2^{20} = 1\,048\,576$. At one test each second, day and night, that takes about 12 days. A real program has thousands of questions.

So testing can show that mistakes are there. It can't show that there are none.

![A tree that doubles three times, from 1 to 2 to 4 to 8 cases](images/se-cases.svg)

## So what do you do instead?
<!-- bite: a3bbfa74-556c-4fce-86c8-8c2e30312fbb -->

You choose. Test these first:

1. **The cases that hurt most.** Taking the fare twice is worse than a beep that comes late.
2. **The edges.** The fare is ₦500: try a balance of ₦499, ₦500 and ₦501. Mistakes love edges.
3. **The bad days.** The card leaves the reader halfway. The network is gone. The battery dies in the middle of a tap.

And you keep the software simple, because fewer questions means fewer cases.

## Agree on the units
<!-- bite: e77baa3e-9f81-4441-ae16-d23681e3d1f3 -->

The reader sends the main computer one number: 500. The reader's team means 500 **kobo**, which is ₦5. The main computer's team thinks it is 500 **naira**. Both programs work perfectly. Together, they charge the wrong person a hundred times too much.

This is an interface mistake, and it happens in real life: a spacecraft was lost at Mars because two teams used different units ([[systems-engineering/01-what-systems-engineering-is|What Systems Engineering Is]]).

The cure is to write down exactly what crosses the join, in the interface control document from [[systems-engineering/07-architecture-and-interfaces|Architecture and Interfaces]]:

| What | Meaning | Unit | Smallest | Biggest |
|---|---|---|---|---|
| `fare` | Money taken at this tap | kobo | 0 | 500,000 |
| `tap_time` | When the card was tapped | seconds, Lagos time | — | — |

Then test the two programs **together**, early, before each one is finished.

## Old software in a new place
<!-- bite: 38e76246-5b69-4bc7-ba8a-76364044db23 -->

Reusing software that already works saves money. But "it works" means "it worked *there*".

In 1996, the first Ariane 5 rocket broke up about 40 seconds after it took off. It carried a piece of software from the older Ariane 4. That software put a speed into a small space in memory, a space that could hold no number above 32,767. On the slower Ariane 4, the number always fitted. Ariane 5 was faster, the number was too big, and the guidance computers shut down.

Nobody made a new mistake. The software was right for the old rocket. So before you reuse software, ask: **what did it assume, and is that still true here?** For our bus card, a program built for a city with one fare may not survive a city where the fare depends on distance.

## Test in layers
<!-- bite: 6f50f756-8e88-4ff3-99f8-9edcb2fc04bd -->

Put it together in small steps, and test at each one. If something breaks, you know that the last thing you added is involved.

1. **One piece alone.** Does the "take the fare" program subtract correctly?
2. **Pieces together.** Does the reader's message arrive at the main computer, with the right units?
3. **With the real hardware.** Does it work on the real reader, not only on the programmer's laptop?
4. **In the real place.** Does it work on a bumpy bus, in the rain, with forty people in a hurry?

## Seeing the four layers
<!-- bite: 6ca19a90-b8c5-463a-ac24-4409dae8c26c -->

![Four layers of testing, one on top of the other: one piece alone, pieces together, with the real hardware, in the real place](images/se-layers.svg)

Many teams stop at layer 2, because layers 3 and 4 need a bus. But that is where the surprises live.

## After people start using it
<!-- bite: 9282f646-24f9-4104-bfaf-3d2175f60d1b -->

Is the work finished when the buses go live? No. Most of a program's life is still ahead, and most of its cost too. Changing software after people have started to use it is called **software maintenance**, and there are four kinds:

1. **Corrective:** You fix a mistake. Some cards were charged twice.
2. **Adaptive:** You keep up with a change outside. The phone network moves to a new system.
3. **Perfective:** You make it better. Passengers want to see their balance on the reader.
4. **Preventive:** You tidy it up before trouble comes. You rewrite a messy part that everybody is afraid to touch.

After **every** change, run the old tests again, to see whether something that used to work is now broken. This is called **regression testing**.

## Which versions go together?
<!-- bite: 0e88304d-67b9-46a2-b90c-bfcb55ea5d51 -->

There are 2,000 buses. On Monday you send new software to all the readers, but 300 buses are parked with no network. On Tuesday, some readers speak the new way and some speak the old way, and the main computer must understand both.

So somebody must always know **which version is where, and which versions work together**. Doing this carefully is called **configuration management**. In practice:

- Give every version a number, and keep every old version, so you can go back.
- Write down which reader version works with which main computer version.
- Send a change to 20 buses first. If they're fine after a few days, send it to the rest.

That last habit is cheap, and it turns a disaster on 2,000 buses into a small problem on 20.

## Common pitfalls and traps
<!-- bite: b274d76e-f047-44f3-98b2-23704a93e8d7 -->

1. **"It's only software, we'll fix it later."** Later, it is in 2,000 buses.
2. **Planning for the average.** Systems fail in the worst minute, not in the average one.
3. **Testing only on a laptop.** The bus is hot, it shakes, and it has no network.
4. **Leaving the units out of an interface.** A number without a unit is half a message.
5. **Reusing software without asking what it assumed.**
6. **Thinking that "it passed all the tests" means "it has no mistakes".** It means the tests found none.

## Check your understanding
<!-- bite: c70e2f5b-312c-4feb-9fef-6668a4d8fcbb -->

Try each one before you open the answer.

1. <!-- q: mcq id="ad862ea3" -->
   A city has 400 traffic lights that all run the same program. One morning every one of them freezes at the same moment. What does this show about software?

   - [ ] It wears out with age
   - [x] Every copy has the same mistakes
   - [ ] It is always the fault of the hardware
   - [ ] It should never be updated

   <details><summary>Answer</summary>

   Every copy is the same, so one mistake is in all 400 lights. Worn-out parts would fail one by one, on different days.

   </details>

2. <!-- q: mcq id="b06460b0" -->
   A lift must never move while its door is open, even if its program stops. Which part should do this job?

   - [x] A hardware switch on the door that cuts the power
   - [ ] A message on the lift's screen
   - [ ] A program that checks the door every minute
   - [ ] A notice asking people to be careful

   <details><summary>Answer</summary>

   The hardware switch. It keeps people safe even when the program has stopped.

   </details>

3. <!-- q: gap id="1cebaa9f" answers="corrective;adaptive" -->
   A school app shows wrong marks, and you repair it: that is ___ maintenance. A new kind of phone comes out, and you change the app so that it runs on it: that is ___ maintenance.

   <details><summary>Answer</summary>

   Corrective maintenance fixes a mistake. Adaptive maintenance keeps up with a change outside the software.

   </details>

4. <!-- q: mcq id="e23cefbc" -->
   You repair one part of a program, and then you run all the old tests again. Why?

   - [ ] To make the program faster
   - [x] To see whether your change broke something that used to work
   - [ ] To prove that the program has no mistakes
   - [ ] To make the tests pass more often

   <details><summary>Answer</summary>

   This is regression testing. No amount of testing can prove that there are no mistakes left.

   </details>

5. <!-- q: open id="9bd42b94" -->
   A company takes the software from its small water pump and puts it, unchanged, in a pump ten times bigger. It worked for years in the small pump. Why is this risky, and what should they do first?

   <details><summary>Answer</summary>

   The software may assume things that were true only of the small pump, such as the biggest pressure or the time the motor needs to stop. They should list what it assumes, check each one against the big pump, and then test it on the real big pump.

   </details>

6. <!-- q: open id="796ebc3d" -->
   Explain configuration management to a friend, using the example of a bank with 500 cash machines.

   <details><summary>Answer</summary>

   Model answer: the bank must always know which version of the software is in each cash machine, and which versions work with the bank's main computer. It gives every version a number, keeps the old ones so that it can go back, and tries a new version on a few machines before it sends it to all 500.

   </details>

## Check your understanding: worked problems
<!-- bite: dde82b2a-ef15-47b2-8a89-34cce5879e0a -->

1. <!-- q: exact id="cb6b9f31" answer="120" accept="120 ms" -->
   A door lock must open within 800 ms of a fingerprint. Reading the finger takes 350 ms, comparing it takes 250 ms, and moving the bolt takes 80 ms. What is the margin, in ms?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{margin} &= \text{limit} - (t_1 + t_2 + t_3) &&\text{put the values in} \\
   &= 800 - (350 + 250 + 80) &&\text{add} \\
   &= 800 - 680 &&\text{subtract} \\
   &= \mathbf{120 \text{ ms}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="28bf384f" answer="6" accept="6 computers" -->
   A results website gets 72,000 visits in one hour. In the worst minute, visits come 5 times faster than the average. One computer can handle 18 visits each second. How many computers does it need, with no spare?

   <details><summary>Answer</summary>

   The average is $\dfrac{72\,000}{3600} = 20$ visits each second, so the worst rate is $5 \times 20 = 100$.

   $$\begin{aligned}
   \text{computers} &= \frac{\text{worst rate}}{\text{rate of one computer}} &&\text{put the values in} \\
   &= \frac{100}{18} &&\text{divide} \\
   &= 5.6 &&\text{round up} \\
   &= \mathbf{6}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="7d443a70" answer="64" -->
   A washing machine's program checks 6 yes-or-no conditions. How many different cases are there?

   <details><summary>Answer</summary>

   Each condition doubles the number: $2^6 = 2 \times 2 \times 2 \times 2 \times 2 \times 2 = \mathbf{64}$.

   </details>

4. <!-- q: mcq id="8626b4fb" -->
   A bank's rule says that you can take out up to ₦20,000 at a time. You have time for only three tests. Which three are best?

   - [ ] ₦5,000, ₦10,000 and ₦15,000
   - [x] ₦19,999, ₦20,000 and ₦20,001
   - [ ] ₦1,000, ₦2,000 and ₦3,000
   - [ ] ₦20,000 three times

   <details><summary>Answer</summary>

   Mistakes love edges. These three check just under the limit, on it, and just over it, where the answer must change from yes to no.

   </details>

## Flashcards
<!-- bite: cc9290af-f285-42ed-95d9-35f212c8546e -->

1. <!-- card: id="30709258" --> What is software systems engineering?

   <details><summary>Answer</summary>

   Systems engineering for systems in which software does most of the work, with the software treated as one part of the whole.

   </details>

2. <!-- card: id="d49aa6cb" --> What does allocation mean?

   <details><summary>Answer</summary>

   Deciding whether hardware, software or a person does each job.

   </details>

3. <!-- card: id="1046df1f" --> Name the four kinds of software maintenance.

   <details><summary>Answer</summary>

   Corrective, adaptive, perfective and preventive.

   </details>

4. <!-- card: id="356a9252" --> What is regression testing?

   <details><summary>Answer</summary>

   Running the old tests again after a change, to catch things the change broke.

   </details>

5. <!-- card: id="1461553c" --> What is configuration management?

   <details><summary>Answer</summary>

   Always knowing which version of each part is where, and which versions work together.

   </details>

## Before moving on
<!-- bite: 4830ba16-496e-4ba3-b63e-70bc0a70d6e3 -->

You are done when you can, with the lesson closed:

- [ ] Name three ways in which software differs from hardware.
- [ ] Make a time budget for something you do every day, such as buying from a cash machine, and find the margin.
- [ ] Explain why testing can't prove that a program has no mistakes.
- [ ] Name the four kinds of software maintenance, with an example of each.

Our bus card now takes the fare on time. But will it still work next month? Can a thief copy it? Can someone with weak eyes use it? No single part answers those questions. **Next:** [[systems-engineering/14-specialty-engineering|Specialty Engineering]], where each expert looks after one such question for the whole system.

## Related
<!-- bite: 8da84153-fd24-4114-971b-fd2c52df4fb8 -->

- [[systems-engineering/07-architecture-and-interfaces|Architecture and Interfaces]]
- [[systems-engineering/09-verification-and-validation|Verification and Validation]]
- [[software-engineering/02-the-software-development-lifecycle|The Software Development Lifecycle]]

## About this lesson
<!-- bite: 368dc448-3bf1-4f2f-aabd-bed6f12225c6 -->

**Level:** Foundation. **Covers:** how software differs from hardware, allocation, time and load budgets, the limits of testing, interfaces and units, reuse, test layers, software maintenance and configuration management. The bus card and its numbers are made up; the Ariane 5 story is from the report of its inquiry board (1996). Every number is checked, and every picture drawn, by `scripts/diagrams/systems_engineering_100.py`.
