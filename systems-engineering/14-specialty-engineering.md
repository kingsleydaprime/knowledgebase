---
id: 9a0668ef-ce07-41fe-be8e-081cfbfca862
---

# Specialty Engineering

**Some qualities, such as safety, belong to the whole system and to no single part, so each one gets its own expert.**

## Before you start
<!-- bite: d53d6750-f4f2-4dc5-afc4-2030069f5f5d -->

- You know the difference between what a system does and how well it does it: [[systems-engineering/05-requirements|Requirements]].
- You know what a risk is, and the four things you can do about one: [[systems-engineering/11-risk-and-failure-analysis|Risk and Failure Analysis]].
- You have met the bus card, the example we use here: [[systems-engineering/13-software-systems-engineering|Software Systems Engineering]].

**What you will be able to do after this lesson:**

1. Name the main specialties, and the question each one asks.
2. Work out how reliable a system is from the reliability of its parts.
3. Work out how much of the time a system is ready for use.
4. Put safety measures in the right order.
5. Say what to do when two specialties want opposite things.

## What specialty engineering is
<!-- bite: 30548eb9-35b2-4523-beaa-3eab78eaa4b0 -->

One team builds the card reader. Another builds the main computer. A third fits the readers in the buses. Now ask: which team is in charge of *safety*? None of them. Or all of them, which often means the same thing.

> **Specialty engineering is the work of the engineering disciplines, such as reliability, safety, security and human factors, that each look after one quality of the whole system, across all its parts and for its whole life.**

Small wahala, but it opens up nicely. A **discipline** is a field of work with its own knowledge. A **quality** here means how *well* the system does its job, not what the job is. "Take the fare" is a job. "Take the fare without hurting anyone" adds a quality. And **across all its parts** is the main point: other teams own a part, and these experts own a question.

Some newer books call these the system's **quality characteristics**. Many of the English names end in "-ility", so engineers also joke about "the ilities".

## Think of it like this
<!-- bite: 8aed612d-8c67-4325-91ff-446672b7334b -->

You are building a house. The bricklayer makes the walls, the carpenter makes the doors and the electrician puts in the wires. Then a fire officer visits. The officer builds nothing. The officer walks through **every** room with one question: if there's a fire tonight, does everybody get out?

The answer depends on the doors *and* the wires *and* the stairs together. No single worker could have given it.

**Where the picture stops working:** a fire officer often comes when the house is finished. In a good project, these experts are there from the first drawing, because moving a staircase on paper is free.

## Will it keep working?
<!-- bite: b6722ad3-5eb1-46cc-8892-e6f51545f987 -->

The first three specialties belong together. Think of the card reader on the bus:

1. **Reliability:** This is the chance that something does its job without failing, for a stated time, in stated conditions. *Does the reader get through the day?*
2. **Maintainability:** This is how quickly and easily something can be repaired. *When the reader fails, can the driver swap it in five minutes, or must the bus go to the workshop?*
3. **Availability:** This is the part of the time that something is ready for use. *When you enter the bus, is the reader working?*

Availability is what the passenger feels, and it comes from the other two. A reader that rarely fails is available. So is a reader that fails a little more often but is swapped in one minute.

## Will it treat people well?
<!-- bite: 66cfff11-d40c-4e23-b4ef-52f21da2624f -->

The other specialties ask about people, and about the world around the system:

1. **Safety:** Protecting people from harm by accident. *Can the reader give somebody an electric shock?*
2. **Security:** Protecting the system from people who mean harm. *Can a thief copy a card?*
3. **Human factors:** Making the system fit the people who use it. *Can an old woman with weak eyes tell that her tap worked?*
4. **Environmental engineering:** Protecting the world from the system, and the system from the world. *Where do 2,000 dead batteries go? Does the reader survive the rain?*
5. **Logistics:** Having the right spare parts and trained people in the right place. *Is there a spare reader at the garage tonight?*

Safety and security sound alike, so remember it this way: **safety is about accidents, and security is about enemies.**

## Every part must work: multiply
<!-- bite: 189f6332-6aa5-4605-b5f4-8e5c24b55e6f -->

A reliability of 0.90 means that if you send out 100 readers in the morning, about 90 finish the day.

When a system needs **every** part to work, we say the parts are **in series**. In words: the reliability of the whole, $R$, is the reliabilities of the parts, $R_1$, $R_2$ and so on, multiplied together.

$$R = R_1 \times R_2 \times R_3 \times \cdots$$

![Three boxes joined in one line, battery 0.90, radio 0.95 and screen 0.98. If any one stops, the line is cut](images/se-series.svg)

The numbers are below 1, so multiplying shrinks them. The whole is **weaker than its weakest part**.

## Worked example 1: one reader, three parts
<!-- bite: 67f86926-d5ab-4bdc-825f-dac9f8fd24ae -->

For one day, the reader's battery has a reliability of 0.90, its radio 0.95 and its screen 0.98. It needs all three. How reliable is the reader?

$$\begin{aligned}
R &= R_1 \times R_2 \times R_3 &&\text{put the values in} \\
&= 0.90 \times 0.95 \times 0.98 &&\text{multiply the first two} \\
&= 0.855 \times 0.98 &&\text{multiply} \\
&= \mathbf{0.838}
\end{aligned}$$

About 84 readers in 100 finish the day. That is worse than the battery alone (0.90).

![Bars: battery 0.90, radio 0.95, screen 0.98, and the whole reader lower than all of them at 0.838](images/se-bars.svg)

## A spare: multiply the chances of failing
<!-- bite: a45911a6-399d-48af-a91c-e970d92b5dc9 -->

What if you put in two batteries, and either one is enough? Then the parts are **in parallel**. The pair fails only when **both** fail. In words: multiply the chances of *failing*, and take the answer from 1.

$$R = 1 - (1 - R_1)(1 - R_2)$$

$1 - R_1$ is the chance that the first one fails. If it works 90 times in 100, it fails 10 times in 100.

![Two batteries side by side between the same two points. If one stops, the other still joins them](images/se-parallel.svg)

A spare that can take over like this is called **redundancy**.

## Worked example 2: two batteries
<!-- bite: 93efe535-6835-4272-af73-45c738e7d2e8 -->

Each battery has a reliability of 0.90. How reliable is the pair?

$$\begin{aligned}
R &= 1 - (1 - R_1)(1 - R_2) &&\text{put the values in} \\
&= 1 - (1 - 0.90)(1 - 0.90) &&\text{work out the brackets} \\
&= 1 - 0.10 \times 0.10 &&\text{multiply} \\
&= 1 - 0.01 &&\text{subtract} \\
&= \mathbf{0.99}
\end{aligned}$$

The chance of failing went from 10 in 100 to 1 in 100.

![100 small squares. With one battery, 10 are red for failed. With two batteries, only 1 is red](images/se-squares.svg)

But this works only if the two batteries fail for **different** reasons. If both sit in the same hot box, the same heat kills both.

## Worked example 3: the better reader
<!-- bite: dd87de61-f832-4719-8587-8688fe7b920b -->

Now put the pair of batteries (0.99) with the same radio (0.95) and screen (0.98). First turn the pair into one box, and then multiply in series.

$$\begin{aligned}
R &= R_{\text{pair}} \times R_{\text{radio}} \times R_{\text{screen}} &&\text{put the values in} \\
&= 0.99 \times 0.95 \times 0.98 &&\text{multiply the first two} \\
&= 0.9405 \times 0.98 &&\text{multiply} \\
&= \mathbf{0.922}
\end{aligned}$$

From 0.838 to 0.922, with one more battery. We doubled the **weakest** part, and that's why it helped so much. A second screen would have raised it only to about 0.855.

![The pair of batteries drawn as one box of 0.99, then the radio and the screen in line, giving 0.922](images/se-mixed.svg)

For more on these sums, see [[engineering-design-and-prototyping/31-reliability|Reliability]].

## Ready for use: availability
<!-- bite: 0ce52547-1a92-49f3-b831-1ade6bff07df -->

How much of the time is it ready? You need two averages:

1. **MTBF, the mean time between failures:** how long it runs, on average, before it fails.
2. **MTTR, the mean time to repair:** how long it takes, on average, to get it working again.

The **availability**, $A$, is the time it runs divided by all the time there is:

$$A = \frac{\text{MTBF}}{\text{MTBF} + \text{MTTR}}$$

![A time line: a long green stretch marked running, a short red stretch marked being repaired, over and over](images/se-availability.svg)

## Worked example 4: how often is it ready?
<!-- bite: e9f0759b-9f02-4cea-abb1-c69336c016b1 -->

A reader runs for 190 hours, on average, before it fails. Then it takes 10 hours to get it repaired.

$$\begin{aligned}
A &= \frac{\text{MTBF}}{\text{MTBF} + \text{MTTR}} &&\text{put the values in} \\
&= \frac{190}{190 + 10} &&\text{add} \\
&= \frac{190}{200} &&\text{divide} \\
&= \mathbf{0.95}
\end{aligned}$$

It is ready 95% of the time. So with 2,000 buses, about 100 have a dead reader at any moment.

## Worked example 5: fail less, or repair faster?
<!-- bite: fe707c39-8364-4c9c-b435-2b4c7ed0daaa -->

You have money for only one improvement. **Plan A** buys better readers that run twice as long, 380 hours. **Plan B** keeps a spare in every bus, so a repair takes 2 hours in place of 10. Which is better?

Plan A:

$$A = \frac{380}{380 + 10} = \frac{380}{390} = \mathbf{0.974}$$

Plan B:

$$A = \frac{190}{190 + 2} = \frac{190}{192} = \mathbf{0.990}$$

**Plan B wins**, though its readers fail just as often as before. Here a specialty (maintainability) did more than a better machine.

![Bars of hours lost in every 1,000: 50 now, 26 with Plan A, 10 with Plan B](images/se-plans.svg)

## Safety: which measure comes first?
<!-- bite: d678625b-7daf-4eb0-a411-7154d8216679 -->

A bus door can crush a hand. There are three kinds of measure, and the order matters:

1. **Remove the danger.** Use a soft edge and a weak motor, so that the door can't crush anything.
2. **Guard against it.** Put a sensor in the door, which opens it again when something is in the way.
3. **Warn people.** Put up a notice: "Mind your hands."

![Three steps from strongest to weakest: remove the danger, guard against it, warn people](images/se-safety.svg)

Always try them from the top. A soft edge can't be forgotten. A sensor can break. And a notice works only if people read it, on the day they are late.

## When it fails, fail safely
<!-- bite: 6278d05f-3181-4f32-8971-09ce9ec5214f -->

What happens to the bus door when the power goes? If it locks, and there's a fire, people are trapped. So the door should be easy to push open when it has no power.

**Fail-safe** means that when a thing fails, it fails into the state that doesn't hurt anybody. A traffic light that loses its program goes to flashing red, not to green for everybody. You can't stop every failure, but you can choose what each failure looks like.

## Human factors: fit the person
<!-- bite: c1bfbeb1-ee55-49b2-8f2b-e86c68ccea83 -->

A tap can fail with no broken part at all. The reader beeps, but the bus is noisy, so the passenger taps again and pays twice. The engineer says "user error". Human factors says: *the design never told her that it had worked*.

So design for real people:

- Tell them in more than one way: a beep, **and** a light, **and** the word "Paid". Some people can't hear well, and some can't tell red from green.
- Put the reader where a child and a person in a wheelchair can both reach it.
- Make the wrong action hard. The reader can refuse the same card for the next 10 seconds.
- **Watch** real people use it. Don't only ask them.

When many people make the same mistake, the mistake is in the design.

## Security: think like a thief
<!-- bite: e0061804-574f-4b4d-aed8-e0179d4a01c9 -->

An accident doesn't plan. A thief does. So a security expert asks, "If I wanted free rides, what would I do?" Then the expert closes that door. Three things need protecting:

1. **Secrets stay secret** (confidentiality). Nobody else can see where you travelled.
2. **Records stay true** (integrity). Nobody can change ₦50 into ₦5,000 on their own card.
3. **The system stays up** (availability). Nobody can stop all the readers at once.

And the thief goes for the easiest way in, which may not be the card at all. It may be an agent who loads money for friends. That's why security, like every specialty, must look at the whole system, people included.

## When the experts disagree
<!-- bite: 4c65b305-d823-4f15-9b6d-46cc8deaa5ad -->

The security expert wants the garage door locked at all times. The safety expert wants it to open at once if there's a fire. Both are right.

This is normal. More safety adds weight. A longer code is more secure, and harder to remember. Nobody can have everything, so:

1. **Go back to the need.** What must be true? Thieves stay out, and people get out.
2. **Look for a design that gives both.** A door that is locked from outside and pushes open from inside does exactly that.
3. **If there isn't one, choose in the open.** Compare the options in a [[systems-engineering/08-trade-studies|trade study]], and write down who decided and why.

The systems engineer is the person who puts the experts in one room.

## Bring them in early
<!-- bite: 2f06673f-e148-4880-9f84-c96600396dc2 -->

What happens if the human factors expert first sees the reader when 2,000 are already made? The expert says that the screen is too high for a child, and everybody groans. It is too late.

So for each specialty, do three things from the start:

- **Write it as a requirement you can test.** "The reader shall be safe" is a wish. "The reader's surface shall never be hotter than 45 °C" is a requirement.
- **Invite the expert to every design review**, not only the last one.
- **Give the quality an owner.** Write down one name.

## Common pitfalls and traps
<!-- bite: 6e12accd-6e45-485e-8592-5ec95eba5d94 -->

1. **"Everybody is responsible for safety."** Without one named owner, nobody is.
2. **Multiplying reliabilities in parallel.** For a spare, multiply the chances of *failing*, and take that from 1.
3. **A spare that shares the weakness.** Two batteries in one hot box are not two chances.
4. **Mixing up reliability and availability.** Reliability is about not failing. Availability is about being ready, and quick repair helps it.
5. **Starting with the warning notice.** Try to remove the danger first.
6. **Blaming the user.**

## Check your understanding
<!-- bite: 015f6a04-6c88-44e4-9999-f70d256421e9 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e9dca59a" -->
   A hospital wants to stop strangers from reading patients' records. Which specialty is this?

   - [ ] Safety
   - [x] Security
   - [ ] Maintainability
   - [ ] Logistics

   <details><summary>Answer</summary>

   Security: it protects the system from people who mean harm. Safety is about harm by accident.

   </details>

2. <!-- q: mcq id="5d1d5ca1" -->
   A blender's blades can cut a finger. Which measure should the designers try first?

   - [ ] A warning on the box
   - [ ] A video that teaches safe use
   - [x] A blender that can't start unless the lid is on, so fingers can't reach the blades
   - [ ] A first-aid kit

   <details><summary>Answer</summary>

   Remove or block the danger by design first. Warnings and lessons depend on people remembering them.

   </details>

3. <!-- q: mcq id="a49c1711" -->
   Two water pumps can each supply a school alone. Both get their electricity from one old cable. Why isn't the school as safe as it looks?

   - [ ] Two pumps use too much water
   - [x] One broken cable stops both pumps
   - [ ] Pumps in parallel are always less reliable
   - [ ] The pumps are too far apart

   <details><summary>Answer</summary>

   A spare helps only when the two fail for different reasons. Here they share a weakness, the cable.

   </details>

4. <!-- q: gap id="7c0ba64e" answers="reliability;availability" -->
   The chance that a generator runs all night without failing is its ___. The part of the year in which it is ready for use is its ___.

   <details><summary>Answer</summary>

   Reliability is about not failing for a stated time. Availability is about being ready, so repair time counts too.

   </details>

5. <!-- q: open id="5eb70043" -->
   At a clinic, nurses keep pressing the wrong one of two buttons that look the same. The manager says, "Tell them to be more careful." What would a human factors engineer say?

   <details><summary>Answer</summary>

   If many people make the same mistake, the mistake is in the design. Make the buttons different in shape, colour and place, label them, and make the dangerous one harder to press by accident. Then watch nurses use the new design.

   </details>

6. <!-- q: open id="2e09f9bb" -->
   Why should specialty engineers join a project at the start, and not at the end?

   <details><summary>Answer</summary>

   Their qualities belong to the whole system, so they depend on early choices, such as where things go and what they are made of. A change on paper costs almost nothing. The same change after building can mean taking everything apart.

   </details>

## Check your understanding: worked problems
<!-- bite: 7d080202-2b47-48a3-80ee-a385918b4a9f -->

1. <!-- q: exact id="cf28de24" answer="0.7695" sigfigs="3" -->
   A solar lamp needs its panel (reliability 0.95), its battery (0.90) and its bulb (0.90) for one year. It works only if all three work. What is its reliability?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   R &= R_1 \times R_2 \times R_3 &&\text{put the values in} \\
   &= 0.95 \times 0.90 \times 0.90 &&\text{multiply} \\
   &= \mathbf{0.770}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="5176ad45" answer="0.96" accept="96%" -->
   A clinic has two generators, and either one is enough. Each has a reliability of 0.80 for one night. What is the chance that the clinic has power all night?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   R &= 1 - (1 - R_1)(1 - R_2) &&\text{put the values in} \\
   &= 1 - 0.20 \times 0.20 &&\text{multiply} \\
   &= 1 - 0.04 &&\text{subtract} \\
   &= \mathbf{0.96}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="b5221807" answer="0.96" accept="96%" -->
   A printer runs 120 hours, on average, before it fails, and then takes 5 hours to repair. What is its availability?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   A &= \frac{\text{MTBF}}{\text{MTBF} + \text{MTTR}} &&\text{put the values in} \\
   &= \frac{120}{120 + 5} &&\text{add, then divide} \\
   &= \mathbf{0.96}
   \end{aligned}$$

   </details>

4. <!-- q: sketch id="7d9ae9ff" -->
   A water system has two pumps, and either one is enough. After the pumps comes one filter, which must work. Draw it as boxes joined by lines, from "water in" to "water out".

   <details><summary>Answer</summary>

   ![Water in, then two pumps side by side in parallel, then one filter in series, then water out](images/se-quiz-pumps.svg)

   **What to check:**

   - The two pumps are side by side, between the same two points.
   - The filter is in line after them, so every path passes through it.

   </details>

## Flashcards
<!-- bite: 8e1fea0e-1846-452b-a628-28b811de1f93 -->

1. <!-- card: id="c26bfd84" --> What is specialty engineering?

   <details><summary>Answer</summary>

   The work of disciplines such as reliability, safety, security and human factors, which each look after one quality of the whole system.

   </details>

2. <!-- card: id="27091305" --> How do safety and security differ?

   <details><summary>Answer</summary>

   Safety is about accidents. Security is about people who mean harm.

   </details>

3. <!-- card: id="3729231a" --> State the reliability of two parts in series, and of two parts in parallel.

   <details><summary>Answer</summary>

   Series: $R = R_1 \times R_2$. Parallel: $R = 1 - (1 - R_1)(1 - R_2)$.

   </details>

4. <!-- card: id="4e27be14" --> State the formula for availability.

   <details><summary>Answer</summary>

   $A = \dfrac{\text{MTBF}}{\text{MTBF} + \text{MTTR}}$: the running time, divided by the running time plus the repair time.

   </details>

5. <!-- card: id="ad1b2814" --> In what order do you try safety measures?

   <details><summary>Answer</summary>

   Remove the danger, then guard against it, then warn people.

   </details>

## Before moving on
<!-- bite: c521f6ee-23c3-4db3-9df2-315d40682f77 -->

You are done when you can, with the lesson closed:

- [ ] Name five specialties, and the question each one asks about a bus.
- [ ] Show that parts of 0.90, 0.95 and 0.98 in series give 0.838, and that two parts of 0.90 in parallel give 0.99.
- [ ] Find the availability of something that runs 190 hours and takes 10 hours to repair.
- [ ] Put remove, warn and guard in the right order, and say why.

So far, the bus card has one owner, who can put all the experts in one room. Now the train company and the ferry company want to accept the same card, and neither of them takes orders from the bus company. **Next:** [[systems-engineering/15-systems-of-systems-and-agile-systems-engineering|Systems of Systems and Agile Systems Engineering]].

## Related
<!-- bite: 71df3a0d-8511-4f8f-84c1-02f4509d99a7 -->

- [[engineering-design-and-prototyping/31-reliability|Reliability]]
- [[engineering-design-and-prototyping/32-safety-and-risk|Safety and Risk]]
- [[systems-engineering/11-risk-and-failure-analysis|Risk and Failure Analysis]]

## About this lesson
<!-- bite: 0ca555a9-70e1-4d5b-8e20-fb17300ca7a7 -->

**Level:** Foundation. **Covers:** the main specialties, reliability in series and in parallel, availability, the order of safety measures, human factors, security, and settling disagreements. The bus card and its numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/systems_engineering_100.py`.
