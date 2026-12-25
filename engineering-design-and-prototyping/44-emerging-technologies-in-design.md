---
id: 36262aa6-e158-4409-9df4-17170a7f53c4
---

# Emerging Technologies in Design: AI, Big Data and 3D Printing

**New tools are changing how engineers find problems, think of answers and make the first model.**

## Before you start
<!-- bite: bb2d1620-bdbe-4bdb-b9d3-11c42a95212c -->

You should know the factor of safety ([[engineering-design-and-prototyping/25-factor-of-safety|lesson 25]]), 3D printing ([[engineering-design-and-prototyping/28-rapid-prototyping|lesson 28]]), and why a design often trades one goal for another ([[engineering-design-and-prototyping/22-multi-objective-design-optimisation|lesson 22]]).

After this lesson you will be able to:

1. say what AI, big data and 3D printing each change in the design process;
2. show how the three work together on one part;
3. name their limits and dangers;
4. say how they may shape engineering design in the next ten years, with reasons.

## What emerging technologies are
<!-- bite: aad5722c-aed5-4a02-8e11-cc8d2d943544 -->

For most of this subject, a person found the problem, a person drew the answer, and a person made the model. That is starting to change.

> **An emerging technology is a technology that is new, or newly useful, and is still growing, so its full effect hasn't been seen yet.**

Three of them matter most for design:

1. **Artificial intelligence (AI)**: computer programs that do jobs we normally need human thinking for, such as recognising a picture or suggesting an answer.
2. **Big data**: amounts of information so large, and growing so fast, that ordinary tools like a single spreadsheet can't handle them.
3. **3D printing**, also known as additive manufacturing: making a part by adding material one thin layer at a time, straight from a computer model.

## Think of it like this
<!-- bite: 2dd826a0-de66-4f17-aa17-27234f885949 -->

Imagine a tailor's shop with three new helpers. The first has a notebook on every dress ever returned, and why. The second can sketch a thousand dresses overnight. The third can sew a sample before lunch.

The notebook is big data, the sketcher is AI, and the fast sewer is 3D printing. The tailor still decides which dress is good, and it's still the tailor's name on the shop.

**Where this picture stops working:** a human helper knows when a sketch is silly. AI doesn't. It can suggest something impossible and sound completely sure, so somebody must check.

## Big data: finding the real problem
<!-- bite: 18b73e4e-a9e1-4429-a28a-49e6fe0a0660 -->

We'll follow one part all the way: the metal bracket that holds the carrier box on a delivery motorcycle. Some of these brackets are cracking. (The numbers in this example are made up.)

In the past, the company would ask a few riders what happened. Now a small sensor on each of 400 motorcycles records shaking, speed and place, many times a second, for six months. That's big data.

30 brackets cracked, and the records show where those motorcycles went. 24 of the 30 spent most of their time on roads full of potholes.

$$\begin{aligned}
\text{share on bad roads} &= \frac{\text{cracked, on bad roads}}{\text{all cracked}} \times 100 &&\text{put the values in} \\
\text{share on bad roads} &= \frac{24}{30} \times 100 &&\text{divide} \\
\text{share on bad roads} &= 0.8 \times 100 &&\text{multiply} \\
\text{share on bad roads} &= 80\%
\end{aligned}$$

So the trouble is probably not heavy parcels. It's sudden bumps. **What big data changes:** the problem definition comes from how thousands of people really use the product, not from a guess.

## AI: many answers instead of a few
<!-- bite: af207f4a-fa17-4477-ae05-bba30adc6979 -->

Now the team knows the problem. A person might sketch five new brackets in a day. With **generative design**, the computer does the sketching. You give it the goal and the limits, and it produces hundreds of shapes.

- **The goal:** as light as possible.
- **The limits:** the screw holes stay where they are, it must survive the bumps, and it must be made of aluminium.

AI helps in two more ways. It can **predict** how a shape will behave in seconds, by learning from thousands of earlier simulations. And it can **read** long documents, such as customer complaints, and group them for you.

**What AI changes:** the engineer moves from drawing one answer to setting the goal and judging many answers. That's a different job, and the next part shows why it still needs an engineer.

## Choosing from what the AI offers
<!-- bite: dcf5fd08-e624-4f1e-a60a-67da0e473d79 -->

The AI gives four brackets worth looking at. The old bracket has a mass of 600 g. The aluminium fails at a stress of 240 MPa, and the team wants a factor of safety of at least 2. What is the highest stress they can allow?

$$\begin{aligned}
\text{highest stress} &= \frac{\text{failure stress}}{\text{factor of safety}} &&\text{put the values in} \\
\text{highest stress} &= \frac{240}{2} &&\text{divide} \\
\text{highest stress} &= 120 \text{ MPa}
\end{aligned}$$

| Bracket | Mass (g) | Predicted stress in a bump (MPa) | 120 MPa or less? |
| --- | --- | --- | --- |
| P | 420 | 95 | Yes |
| Q | 310 | 118 | Yes |
| R | 250 | 160 | No |
| S | 380 | 105 | Yes |

R is the lightest, but it breaks the limit, so it's out. Of the three left, Q is the lightest, so the engineer picks Q.

## How much did we save?
<!-- bite: 421b7276-a998-4840-bff8-e4b1a7249e02 -->

The old bracket had a mass of 600 g, and Q has a mass of 310 g. How much lighter is Q?

$$\begin{aligned}
\text{mass saved} &= \frac{\text{old mass} - \text{new mass}}{\text{old mass}} \times 100 &&\text{put the values in} \\
\text{mass saved} &= \frac{600 - 310}{600} \times 100 &&\text{subtract} \\
\text{mass saved} &= \frac{290}{600} \times 100 &&\text{divide} \\
\text{mass saved} &= 0.4833 \times 100 &&\text{multiply} \\
\text{mass saved} &= 48.33\%
\end{aligned}$$

Q is about 48% lighter. If someone had just picked "the lightest one the AI made", the box would have fallen off.

![Predicted stress in four brackets, with a dashed line at the 120 MPa limit. P at 420 g, Q at 310 g and S at 380 g are under the line. R, the lightest at 250 g, is over it at 160 MPa. Q is the lightest one that passes.](images/et-brackets.svg)

## 3D printing: making it the same week
<!-- bite: a016e82a-34ac-48be-80eb-a148d609d520 -->

Shapes made by AI often look like bones or tree roots, with holes and curves that a cutting machine can't reach. A 3D printer builds in layers, so it can make many of them.

3D printing changes three things in design:

1. **Speed.** The bracket can be printed today, tested tomorrow, changed, and printed again. No mould is needed.
2. **Shape.** Material goes only where it carries load, so parts get lighter.
3. **Fewer pieces.** Several parts can become one, so there is less to join and less to come loose.

Two real examples. General Electric printed a fuel nozzle tip for a jet engine as one piece, where the old one had about 20, and reported that it was 25% lighter. Airbus and Autodesk used generative design and 3D printing together for a wall inside an aeroplane, and reported that it was about 45% (30 kg) lighter.

## The three together
<!-- bite: 6fd15262-a781-431f-aa44-33de63b31a96 -->

Each tool is useful alone. Together they make the design loop turn faster:

![A loop of four boxes. Big data shows what goes wrong, AI suggests designs, the engineer chooses and a 3D printer makes one, and it is tested on real motorcycles. The test sends new data back to the start.](images/et-loop.svg)

1. **Big data** says that bumps are cracking the bracket.
2. **AI** suggests shapes that can take the bumps.
3. **The engineer** checks them and picks Q, and **3D printing** makes it.
4. Q is **tested** on real motorcycles, and their sensors send back new data.

And round it goes. It's the same loop as [[engineering-design-and-prototyping/02-the-design-process|lesson 2]]. The steps haven't changed, but each one takes days where it used to take months.

## The limits and the dangers
<!-- bite: 037ca3b2-73db-428b-a9bb-d9f8c9f92f9c -->

An answer that only praises these tools is half an answer.

- **AI can be wrong and sound sure.** The 118 MPa for bracket Q is a prediction. It must be tested on a real one before anybody rides with it.
- **Bad data gives bad answers.** If the sensors were only on motorcycles in Lagos, the design may fail on village roads.
- **Privacy.** Records of where a rider goes all day are personal. Ask permission, keep only what you need, and protect it.
- **Responsibility.** If a bracket fails, "the AI chose it" is no excuse. The engineer who approved it answers for it.
- **3D printing is slow for large numbers.** It is great for 10 parts, but often too costly for 100,000.
- **Cost and access.** The machines, the software and steady electricity are expensive, so small companies can be left behind.

## The next ten years
<!-- bite: fc723a0a-acff-4ebb-a645-7b97a6ae2ec9 -->

Nobody knows the future, so give a prediction with a reason. Here are four sensible ones:

1. **Design will start from real use.** More products will carry sensors, so the next version will be planned from facts about the last one.
2. **AI will make the first drafts.** It already suggests shapes, so engineers will spend more time setting goals, checking and testing.
3. **More things will be made for one person.** A printer needs no new mould for each size, so an artificial leg can be made from a scan of one patient.
4. **Spare parts will travel as files.** A hospital far from the factory could print a broken clip instead of waiting weeks for it.

One thing stays the same: somebody must still decide what is worth making, and whether it is safe.

## Your turn: put the three on one product
<!-- bite: 197d4ec6-ebe4-4e53-8142-7b432f40f97e -->

Pick something you use often: a school bag, a fan, a generator or a pair of sandals.

1. **Big data:** write two things you would measure from thousands of users, and what each would tell you.
2. **AI:** write the goal and at least three limits you would give it.
3. **3D printing:** name one part you would print, and say why printing suits it.
4. **Danger:** write one thing that could go wrong, and how you would prevent it.

**Done when** you have a half-page answer in which every technology is tied to your product, not described in general.

## Common pitfalls
<!-- bite: 0e06bff9-7215-4606-bc5f-253d1143a371 -->

1. **Describing the technology and forgetting design.** "3D printing makes objects in layers" says what it is. The impact is "so a team can test five versions in one week".
2. **Thinking AI replaces testing.** It suggests and predicts. A real prototype still has to pass.
3. **Thinking big data only means "a lot of data".** It is useful only when it answers a question about the design.
4. **Predicting without a reason.** "Robots will design everything" earns little. Say what is changing now, and what that leads to.

## Check your understanding
<!-- bite: 5a574376-8192-4ab6-837c-74774b38887e -->

Try each one before you open the answer.

1. <!-- q: mcq id="861bcbbe" -->
   A washing machine company studies the records of 2 million washes, and finds that most people only use two of the twelve programmes. Which technology is helping?

   - [ ] 3D printing
   - [x] Big data
   - [ ] Generative design

   <details><summary>Answer</summary>

   Big data. A huge set of records shows how the product is really used, so the next design can be simpler.

   </details>

2. <!-- q: mcq id="2719b5d6" -->
   In generative design, what does the engineer give the computer?

   - [ ] One finished drawing to copy
   - [x] The goal and the limits
   - [ ] Only the name of the product

   <details><summary>Answer</summary>

   The goal (such as "as light as possible") and the limits (such as strength, size and material). The computer then suggests many shapes that try to meet them.

   </details>

3. <!-- q: mcq id="044cd80b" -->
   A bicycle pedal arm must have a stress of 100 MPa or less. An AI offers four designs. Which one should the engineer choose, if the lightest acceptable one is wanted?

   | Design | Mass (g) | Stress (MPa) |
   | --- | --- | --- |
   | 1 | 260 | 80 |
   | 2 | 190 | 125 |
   | 3 | 215 | 98 |
   | 4 | 240 | 90 |

   - [ ] Design 1
   - [ ] Design 2
   - [x] Design 3
   - [ ] Design 4

   <details><summary>Answer</summary>

   Design 3. Design 2 is lighter, but its 125 MPa is over the limit. Of designs 1, 3 and 4, design 3 has the lowest mass, 215 g.

   </details>

4. <!-- q: exact id="73100412" answer="35" accept="35%" -->
   A drone arm had a mass of 80 g. The new 3D printed one has a mass of 52 g. By what percentage is it lighter?

   <details><summary>Answer</summary>

   $80 - 52 = 28$, then $28 \div 80 = 0.35$, and $0.35 \times 100 = 35\%$.

   </details>

5. <!-- q: open id="061fe28a" -->
   An AI designs a new ladder and predicts that it is safe. Why must the engineer still build one and test it?

   <details><summary>Answer</summary>

   The AI only makes a prediction from its data and the limits it was given. It may have been given poor data or a missing limit, such as a user standing on one side or a wet floor. The real ladder may also differ from the model, for example in its joints. A test on a real prototype checks it before anyone is hurt, and the engineer, not the AI, is responsible for the result.

   </details>

6. <!-- q: open id="e67a63fe" -->
   Discuss the impact of 3D printing, AI and big data on the design of artificial hands, now and in the next ten years.

   <details><summary>Answer</summary>

   **Now:** 3D printing makes a hand that fits one person from a scan, quickly and with no mould, so several versions can be tried. AI suggests light and strong shapes, and can help read the signals from the user's arm muscles. Big data from hands already in use shows which movements people make most and which parts wear out.

   **Next ten years:** the three will join up, so the records from one hand improve the next design, AI adapts it to the person, and a local hospital prints it. Engineers will spend more time setting goals, testing and approving. **Limits:** health records are private, AI can be wrong, and printed parts must still pass strength and safety tests.

   </details>

## Before moving on
<!-- bite: 140b1db5-4e03-4f66-9d0b-fdb4d6b968f3 -->

You can say what big data, AI and 3D printing each change in design, show them working together, and give their limits. **Next:** the [[engineering-design-and-prototyping/ssg-532-question-bank|SSG 532 question bank]], to practise on the real exam.

## Related
<!-- bite: d94cd47b-32b7-4ea9-a0ee-71048edf1911 -->

- [[engineering-design-and-prototyping/index|Engineering design and prototyping map]]
- [[artificial-intelligence/index|Artificial Intelligence]]: how computers search, plan and decide.
- [[emerging-concepts-and-technologies/index|Emerging Concepts and Technologies]]: other growing technologies, such as nanotechnology and space technology.

## About this lesson
<!-- bite: 38726300-8c38-4485-9ce0-caf86edd7531 -->

**Level:** Intermediate. **Covers:** what AI, big data and 3D printing change in the design process, one motorcycle bracket taken through all three, their limits and dangers, and reasoned predictions for the next ten years.

**Where it sits:** in part 10, after the whole process has been seen on one problem.

**Source:** written from general engineering knowledge for the SSG 532 exam; it is not in the lecture notes. The motorcycle bracket and its numbers are made up, and `scripts/diagrams/edp_users_and_new_tools.py` checks them. The jet engine figures are General Electric's own ([General Electric news](https://www.ge.com/news/reports/epiphany-disruption-ge-additive-chief-explains-3d-printing-will-upend-manufacturing)), and the aeroplane wall figures are Autodesk's ([Autodesk news](https://adsknews.autodesk.com/news/autodesk-airbus-generative-design-aerospace-factory)).
