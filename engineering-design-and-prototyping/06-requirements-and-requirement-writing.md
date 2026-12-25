---
id: 8d4b2274-8c7e-400a-a763-b30362a9b782
---

# Requirements and Requirement Writing

**A good requirement says exactly what a design must do, so you can check whether it does.**

## Before you start
<!-- bite: 70b15a45-1074-43f6-95dd-ab287e767707 -->

You should know the four parts of a problem definition ([[engineering-design-and-prototyping/04-problem-definition|lesson 04]]).

After this lesson you will be able to:

1. name eight types of requirements and say how each one influences design decisions;
2. explain how well-defined requirements affect design accuracy, project success, risk reduction and stakeholder satisfaction;
3. tell a good requirement from a weak one;
4. find the faults in a bad list of requirements, and rewrite it.

## What requirement writing is
<!-- bite: 410f3dc1-ee74-438a-87dd-bef24a4b6f9c -->

In [[engineering-design-and-prototyping/04-problem-definition|lesson 04]], requirements were the essential features and functions a design must have. How you write them down matters just as much.

Think about it like this. "Make me a nice bicycle" can mean a hundred things. "The frame must carry a rider of up to 100 kg" means one thing, and you can test it.

There isn't just one kind of requirement. Some say what the design must do, some say how well, some say what it must survive. Let's go through the types, all on one example: a bicycle.

## Types of requirements: what it does and for whom
<!-- bite: 543e932a-5eb7-4803-8cb5-c0aedefdcbde -->

| Type | What it states | Example (bicycle) | How it influences design decisions |
| --- | --- | --- | --- |
| Functional | What the system must do | Must carry a rider of up to 100 kg | Decides frame size, material and wall thickness |
| Performance (non-functional) | How well it must do it | Frame mass under 2 kg | Pushes the choice toward light materials |
| User or stakeholder | What users and stakeholders need or expect | Comfortable for 2-hour rides | Decides geometry, saddle and handlebar position |
| Constraints (technical, economic, social, environmental) | Limits on design choices | Retail price under ₦150,000 | Rules out expensive materials and processes |

## Types of requirements: what it must fit and survive
<!-- bite: b581ecad-cdff-417f-b193-a3169d77b3f8 -->

| Type | What it states | Example (bicycle) | How it influences design decisions |
| --- | --- | --- | --- |
| Interface | How it connects to other systems or parts | Fits standard wheels and brakes | Fixes dimensions at connection points |
| Safety and regulatory | Laws, codes and standards to meet | Passes frame fatigue standards | Adds safety factors and required tests |
| Environmental or service conditions | Conditions it must survive | Rain, dust, temperature range | Decides coating and corrosion protection |
| Manufacturing | What the factory can actually do | Must use welding available locally | Limits shape and process |

See how every type pushes a decision? That's the point of the last column, and it's what an exam wants when it says "show how each type influences design decisions".

## Why well-defined requirements matter
<!-- bite: 4b2b5dbc-21a7-45b4-a02c-adc396f4f0a5 -->

Now we know the types, why does writing them well matter so much?

- **Design accuracy:** the team designs the right thing, because everyone reads the requirement the same way.
- **Project success:** you can check each requirement at the end, so "done" has a clear meaning.
- **Risk reduction:** gaps and conflicts are found on paper, where they are cheap to fix, instead of during testing, where they are expensive.
- **Stakeholder satisfaction:** the requirements record what stakeholders asked for, so the result matches what they expected and there are fewer arguments later.

Imagine the bicycle requirement just said "light". The frame team makes it 3 kg and calls it light; the customer wanted under 2 kg. Nobody finds out until the bike is built. That is all four points failing at once.

## What makes a good requirement
<!-- bite: 3180ff6f-5646-4dfb-8dab-046e559067ee -->

A good requirement is:

1. **Clear**: only one way to read it.
2. **Measurable**: it has a number or a yes/no you can check.
3. **Testable**: you can design a test that passes or fails it.
4. **Feasible**: it can actually be done with the money, time and technology you have.
5. **Consistent** with the other requirements: it doesn't contradict them.
6. **Traceable** to a user need: you can say which need it came from.

"The stand should be strong" is weak; "the stand must hold at least 4 textbooks" is good (it comes from the study desk example in [[engineering-design-and-prototyping/38-study-desk-1|lesson 38]]).

## A bad list of requirements
<!-- bite: 4371ceff-ec02-4ef2-98e7-11656b3cdc90 -->

Knowing the six rules is one thing. Fixing a list that breaks them is what engineers (and examiners) really ask for. Let's do one from start to finish.

A hospital wants a water dispenser for its waiting area, where about 60 people an hour take a cup of water. The manager sends this list:

1. The dispenser should hold plenty of water but take little space.
2. It should give cold water quickly.
3. It must be hygienic and easy to use.
4. It should never break down.
5. It must have a stainless steel tank.
6. It should work even when there is no light.

It sounds reasonable, doesn't it? Everybody would nod in the meeting. But give it to two engineers and you'll get two different machines. We'll fix it in four moves: **find the faults, sort the list into types, rewrite it, then check the new numbers against each other.**

## Finding the faults
<!-- bite: c42a6d31-4fcc-4aa3-9a1a-c83f21284903 -->

Take each requirement and ask one question: "how would I test this?" When you can't answer, you've found a fault.

| No. | What is wrong | Name of the fault |
| --- | --- | --- |
| 1 | How much is "plenty"? How small is "little"? And one pulls against the other | Vague, and in conflict |
| 2 | "Cold" and "quickly" have no numbers | Can't be measured |
| 3 | A machine can be hygienic and hard to use, so one test can't cover both | Two requirements in one |
| 4 | Every machine breaks down one day | Impossible to meet |
| 5 | It picks the answer. The real need is a tank that doesn't rust | A solution, not a need |
| 6 | No light for ten minutes, or for two days? | Missing condition |

In an exam, always give the fault **and** the words that show it. "Number 4 is impossible, because 'never' can't be met" earns more than "some are unrealistic".

## Sorting them, and finding what is missing
<!-- bite: 945c2d59-6f9a-430f-aadf-8d1c7562b9fd -->

Now use the types from earlier in this lesson. Sorting isn't just for neatness: the types with nothing beside them show you what everybody forgot.

| Type | From the list |
| --- | --- |
| Functional | Holds water (1) |
| Performance | Cold and quick (2), rarely breaks down (4) |
| User | Easy to use (3) |
| Safety and regulatory | Hygienic (3) |
| Environmental or service conditions | No light (6) |
| Constraints | Little space (1) |
| Interface | *Nothing* |
| Manufacturing | *Nothing*: number 5 looks like one, but it's a solution |

So, what did the manager forget?

- **Interface:** how it connects to the hospital's water pipe and power socket.
- **Safety:** protection from electric shock. Water and electricity sit in one box here!
- **Cost:** a constraint nobody mentioned.

## Rewriting them
<!-- bite: bf955397-9584-4ef8-a996-8c6b46a28a21 -->

Each new requirement gets a number, or a yes/no test. The numbers below are examples. In real life you agree them with the hospital.

1. The dispenser must hold at least 40 litres of water, and must fit on a floor space of 0.5 m by 0.5 m.
2. It must fill a 250 ml cup with water at 10 °C or colder within 10 seconds.
3. Split into two:
   - no hand or cup may touch the part the water comes out of;
   - at least 9 out of 10 first-time users must fill a cup within 20 seconds, without help.
4. It must break down no more than twice a year, and each repair must take less than 24 hours.
5. After 12 months of use, the tank must show no rust.
6. It must keep serving cold water for 4 hours after the power goes off, even if the water supply stops too.
7. *New:* it must connect to a standard 13 A socket and a 15 mm water pipe.
8. *New:* it must cut off its own power if current leaks.
9. *New:* it must cost no more than ₦600,000.

Look at number 5. Stainless steel can still win, but now a cheaper plastic tank has a fair chance too.

## Checking that the new numbers agree
<!-- bite: 00170dae-20f7-4d50-921c-03cd7109a2ad -->

One move is left, and most people skip it. Good requirements can still fight each other. Number 6 says 4 hours with no supply. Is the 40 litres in number 1 enough? 60 people an hour each take 250 ml, which is 0.25 litres.

$$\begin{aligned}
\text{water needed} &= \text{people per hour} \times \text{litres each} \times \text{hours} &&\text{put the values in} \\
\text{water needed} &= 60 \times 0.25 \times 4 &&\text{multiply 60 by 0.25} \\
\text{water needed} &= 15 \times 4 &&\text{multiply} \\
\text{water needed} &= 60 \text{ litres}
\end{aligned}$$

A 40-litre tank would run dry. So number 1 must change to **at least 60 litres**. 

## Checking again: does the bigger tank fit?
<!-- bite: 260e6446-506f-4585-a58e-858b9e123258 -->

We changed a number, so we must check it against the others too. Does a 60-litre tank still fit the floor space? 60 litres is 0.06 cubic metres, and the floor space is 0.5 × 0.5 = 0.25 square metres.

$$\begin{aligned}
\text{height of water} &= \frac{\text{volume}}{\text{floor space}} &&\text{put the values in} \\
\text{height of water} &= \frac{0.06}{0.25} &&\text{divide} \\
\text{height of water} &= 0.24 \text{ m}
\end{aligned}$$

The water is only 24 cm high, so it fits easily under the counter. (The real tank will be a bit taller, because its walls take some of the floor space.)

![The water needed for 4 hours, 60 litres, beside a 40 litre tank that runs dry and a 60 litre tank that is enough. The 60 litres stand 0.24 m high on a floor space of 0.5 m by 0.5 m.](images/req-tank.svg)

We found the conflict with a pencil. The hospital would have found it on a hot afternoon with sixty thirsty people. Writing requirements well is the first skill. A real product has hundreds, so the next lesson covers the whole process of finding, checking and tracking them.

## Common pitfalls
<!-- bite: f490ab78-a2fa-460f-9788-a2f0619fe7eb -->

1. **Mixing up functional and performance requirements.** Functional is *what* it does (carries a rider). Performance is *how well* (under 2 kg, in under 5 seconds).
2. **Vague words.** "Strong", "light", "user-friendly" and "fast" are weak until they get a number.
3. **Writing a solution as a requirement.** "Must use carbon fibre" picks the answer before concept generation. Write the need ("frame mass under 2 kg") and let the design choose.
4. **Fixing each one alone.** Two clear requirements can still disagree, so check the numbers against each other at the end.

## Check your understanding
<!-- bite: e363adef-2ac6-4b4c-a582-da7ea4c01702 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1a7c93e0" -->
   A kettle requirement says: "Must boil 1 litre of water in under 4 minutes." What type of requirement is this?

   - [ ] Functional
   - [x] Performance
   - [ ] Interface

   <details><summary>Answer</summary>

   Performance: it says how well the kettle does its job. "Must boil water" alone would be functional.

   </details>

2. <!-- q: mcq id="e08b4f16" -->
   A phone charger requirement says: "Must plug into a standard USB-C port." What type is this?

   - [ ] Safety and regulatory
   - [x] Interface
   - [ ] Manufacturing

   <details><summary>Answer</summary>

   Interface: it says how the product connects to another system.

   </details>

3. <!-- q: mcq id="7f25d8c1" -->
   Which of these requirements are well written? Choose all that apply.

   - [ ] The chair should be comfortable
   - [x] The chair must support a load of 150 kg without permanent deformation
   - [x] The chair seat must be 450 mm above the floor
   - [ ] The chair should be modern-looking and strong

   <details><summary>Answer</summary>

   The second and third. They are clear, measurable and testable. "Comfortable", "modern-looking" and "strong" have no number and can be read many ways.

   </details>

4. <!-- q: open id="3c96a05b" -->
   Explain how well-defined requirements reduce risk in a project. Use an engineering example.

   <details><summary>Answer</summary>

   Clear requirements let gaps and conflicts be found on paper, where they are cheap to fix, instead of during testing or after release, where they are expensive. For example, if a water pump's requirement says "must deliver 20 litres per minute at a 10 m head", the team can check the motor choice on paper. A vague "must be powerful" would only be found to be wrong when the built pump fails to reach the tank.

   </details>

5. <!-- q: open id="b4d2e87a" -->
   Rewrite this weak requirement so it is good: "The school bag should be light."

   <details><summary>Answer</summary>

   For example: "The empty school bag must weigh no more than 800 g." Any version works if it is clear, measurable and testable.

   </details>

## Check your understanding: fixing a list
<!-- bite: 048bb37f-b6b0-49d3-a676-71e0328448a8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="70b6c92c" -->
   "The school gate must be painted with red oil paint so that it doesn't rust." What is the main fault in this requirement?

   - [ ] It is two requirements in one
   - [x] It gives a solution instead of the need
   - [ ] It is impossible to meet

   <details><summary>Answer</summary>

   It picks the paint before anyone has designed anything. The need is "the gate must show no rust after 5 years outdoors". Paint is one way to meet it, and a galvanised or aluminium gate is another.

   </details>

2. <!-- q: exact id="b7270e17" answer="36" accept="36 litres|36 l" -->
   A generator must run a clinic for 12 hours without a refill, and it burns 3 litres of fuel an hour. Another requirement says its tank must hold at least 20 litres. How many litres must the tank really hold?

   <details><summary>Answer</summary>

   Fuel needed = litres per hour × hours = 3 × 12 = 36 litres. So the 20 litres in the other requirement must be raised to 36.

   </details>

3. <!-- q: open id="ebcc7a12" -->
   A company sends these requirements for a baby's cot: (1) it should be strong but light; (2) it should be safe; (3) it must be easy to fold and look nice; (4) it should last forever. Name the fault in each, then rewrite them so they can be tested.

   <details><summary>Answer</summary>

   **Faults:** (1) vague, and the two halves conflict; (2) can't be measured; (3) two requirements in one, and "nice" is an opinion; (4) impossible to meet.

   **Rewritten, for example:** (1) the cot must hold 25 kg without bending permanently, and have a mass of at most 9 kg; (2) the gaps between bars must be no more than 6 cm, and it must have no sharp edges; (3) one adult must be able to fold it in under 30 seconds, and at least 8 out of 10 parents shown it must rate its looks 4 out of 5 or higher; (4) it must survive 1,000 folds with no loose joints. Any version works if each one has a number or a yes/no test, and they don't disagree with each other.

   </details>

## Before moving on
<!-- bite: db0468fb-1644-4f82-80c5-6e39acbcef9b -->

You can name eight types of requirements, show how each influences a design decision, explain why well-defined requirements matter, and turn a bad list into one you can test. **Next:** [[engineering-design-and-prototyping/07-requirements-engineering|07 — Requirements Engineering]]: the whole process of finding, agreeing, checking and tracking requirements.

## Related
<!-- bite: c79720ca-9b65-4266-9c1a-2e686ec33ce0 -->

- [[engineering-design-and-prototyping/index|Engineering design and prototyping map]]
- [[systems-engineering/05-requirements|Requirements (Systems Engineering)]]: tracing each requirement through a large system.

## About this lesson
<!-- bite: add99c35-db58-46e0-a301-acc33a2d5679 -->

**Level:** Beginner. **Covers:** the types of requirements with a bicycle example, why well-defined requirements matter (design accuracy, project success, risk reduction, stakeholder satisfaction), what makes a requirement good, and a bad list for a hospital water dispenser fixed from start to finish.

**Where it sits:** in part 2 (defining the problem).

**Source:** written for the SSG 532 exam from general engineering knowledge. It is not in the lecture notes, so check it against a textbook. The water dispenser and its numbers are made up, and `scripts/diagrams/edp_users_and_new_tools.py` checks them.
