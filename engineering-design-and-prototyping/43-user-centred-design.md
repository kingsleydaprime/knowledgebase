---
id: c0882b5e-2963-455e-a141-c9583cdc7218
---

# User-Centred Design

**In user-centred design, the people who will use a product help to shape it from the first day to the last test.**

## Before you start
<!-- bite: dbf9a82e-a8c8-4056-9485-12c80766478b -->

You should know how to find out what people need ([[engineering-design-and-prototyping/05-stakeholder-analysis|lesson 05]]), and what a prototype and a usability test are ([[engineering-design-and-prototyping/27-prototyping-and-testing-protocols|lesson 27]]).

After this lesson you will be able to:

1. say what user-centred design is, and describe its four steps;
2. explain why it matters when you make prototypes;
3. use what users do to improve a prototype, round by round;
4. show how it helps a product succeed.

## What user-centred design is
<!-- bite: e557f58c-f1e6-4451-a334-0732afa3a6d6 -->

We can now build a prototype and test it. But who should do the testing? If only the engineers try it, it will pass, because the engineers already know how it works.

> **User-centred design (UCD), also known as human-centred design, is a way of designing in which you study the users first, let them try each version, and change the design because of what you learn.**

Let's open that up:

1. **User**: the person who will actually use the product. The user is often not the person who pays. A school buys a chair, but a pupil sits in it.
2. **Centred**: every big decision comes back to one question, "does this work for the user?"
3. **Each version**: users don't come in once at the end. They come back every time there is something new to try.

## Think of it like this
<!-- bite: 2c502bcc-dc14-4cc2-ba06-9c2b64f8bee6 -->

You're sewing a dress for your cousin. You could guess her size, finish the dress, and hand it over on the day of the party. Or you could measure her first, pin the cloth, and let her try it on before you sew it for good.

The second way is user-centred design. The measuring is studying the user. The fitting is testing a prototype. And moving a pin costs nothing, but cutting a finished dress costs a lot.

**Where this picture stops working:** a dress is for one person. A product is for thousands, so you can't fit it to everybody. You test it with a small group that is as mixed as the real users.

## The four steps
<!-- bite: 76a0e5d1-29c3-4fc8-990b-c5d5757858d2 -->

User-centred design has four steps, and you go round them until the design is good enough:

1. **Understand the users and where they use it.** Who are they? What are they trying to do? Is it dark, wet, noisy or crowded there?
2. **Say what they need.** Turn what you saw into requirements that you can measure.
3. **Make something they can try.** It can be cardboard.
4. **Let them try it, and watch.** Compare what happened with the requirements.

## Seeing the loop
<!-- bite: 093d749d-5797-4e37-95d2-4b338bf54374 -->

Here are the four steps as a picture. Look for the orange arrow:

![Four steps in a loop: understand the users, say what they need, make something to try, let users try it. An arrow goes back to the earlier steps when it is not good enough, and another goes on to finishing the design when it is.](images/ucd-loop.svg)

See where the arrow out of step 4 goes. If the design isn't good enough yet, you go back, and you pick the step that was wrong. Maybe the model was bad, or maybe you misunderstood the users.

## Steps 1 and 2: a handwashing station
<!-- bite: 55afda49-136a-440b-8124-33929abcb5ae -->

Let's go round the loop with one product. A primary school wants a handwashing station outside its toilets. The pupils are 5 to 11 years old. (The numbers in this example are made up.)

**Step 1, understand.** The team stands near the toilets at break time and watches. They see three things:

- the youngest pupils are only about 108 cm tall;
- many children arrive at once, and they are in a hurry to go and play;
- there is no teacher there to help.

**Step 2, say what they need.** The team turns this into one requirement they can test: *at least 18 out of 20 pupils must wash their hands with soap, without help.*

Notice that an adult would never have thought about the height. For an adult, the tap in the kitchen is fine. That's why you go and look.

## Steps 3 and 4: three rounds of trying
<!-- bite: f23d747b-c035-426b-a44b-22b746e9204f -->

The team makes a cheap model with a bucket, a tap and some wood. Then 20 pupils try it, one by one. Nobody helps them.

| Round | The design | Pupils who managed | What stopped the others |
| --- | --- | --- | --- |
| 1 | Tap at 90 cm, turned by hand, soap on top | 8 of 20 | 7 couldn't reach, 3 couldn't turn the tap, 2 forgot the soap |
| 2 | Tap at 60 cm, pushed with a lever | 14 of 20 | 4 didn't see the soap, 2 found the lever too stiff |
| 3 | Softer lever, bright soap hanging beside the tap | 19 of 20 | 1 dropped the soap |

Each change came from the column on the right. The team didn't guess what to improve. The pupils showed them.

![The first and third stations beside a 108 cm child. In round 1 the tap is 90 cm high, above the child's shoulder. In round 3 the tap is 60 cm high, with a push lever and bright soap hanging beside it.](images/ucd-station.svg)

## Measuring how well it works
<!-- bite: b72e45c2-7b67-4c37-97cd-71827ee38acb -->

How do we say how good each round was? We use the **success rate**: out of every 100 people who try, how many would manage it?

$$\text{success rate} = \frac{\text{number who managed}}{\text{number who tried}} \times 100$$

For round 1, 8 pupils managed and 20 tried:

$$\begin{aligned}
\text{success rate} &= \frac{\text{number who managed}}{\text{number who tried}} \times 100 &&\text{put the values in} \\
\text{success rate} &= \frac{8}{20} \times 100 &&\text{divide} \\
\text{success rate} &= 0.4 \times 100 &&\text{multiply} \\
\text{success rate} &= 40\%
\end{aligned}$$

The requirement was 18 out of 20, which is 90%. So round 1 fails, by a long way.

## Did rounds 2 and 3 pass?
<!-- bite: 05377502-d119-4466-8c74-490d286d83e5 -->

Round 2 is worked the same way, with 14 pupils out of 20:

$$\begin{aligned}
\text{success rate} &= \frac{\text{number who managed}}{\text{number who tried}} \times 100 &&\text{put the values in} \\
\text{success rate} &= \frac{14}{20} \times 100 &&\text{divide} \\
\text{success rate} &= 0.7 \times 100 &&\text{multiply} \\
\text{success rate} &= 70\%
\end{aligned}$$

And round 3, with 19 out of 20:

$$\begin{aligned}
\text{success rate} &= \frac{\text{number who managed}}{\text{number who tried}} \times 100 &&\text{put the values in} \\
\text{success rate} &= \frac{19}{20} \times 100 &&\text{divide} \\
\text{success rate} &= 0.95 \times 100 &&\text{multiply} \\
\text{success rate} &= 95\%
\end{aligned}$$

The school needs 90%, so only round 3 passes.

![Success rate in each round: 40% in round 1, 70% in round 2 and 95% in round 3. Only round 3 is above the dashed line at 90%.](images/ucd-rounds.svg)

## Why it matters when you make prototypes
<!-- bite: 92fac700-9541-485a-928e-dfa808c22cd4 -->

The handwashing station shows all four reasons:

1. **It finds mistakes early.** The tap was too high, and the team found out from a bucket and some wood.
2. **It tests the real use.** Users do things you never planned for. No engineer expected children to miss soap that was right on top.
3. **It shows what matters.** The team was planning to add a mirror. No pupil needed one, so the money went into a softer lever.
4. **It gives each prototype a job.** You aren't building a model to show off. You're building it to answer a question, such as "can a five-year-old reach this?"

## What it does for the product's success
<!-- bite: 746b94bc-1876-444c-8824-b7fcdfa96b00 -->

Finding a mistake early is also cheaper. Say one model costs ₦5,000, so three rounds cost ₦15,000. Now say the school group had skipped the models, built 50 stations with the tap at 90 cm, and then paid ₦8,000 to alter each one:

$$\begin{aligned}
\text{cost of altering} &= \text{number of stations} \times \text{cost for each} &&\text{put the values in} \\
\text{cost of altering} &= 50 \times 8{,}000 &&\text{multiply} \\
\text{cost of altering} &= ₦400{,}000
\end{aligned}$$

So ₦15,000 of models saves ₦400,000 of repairs. A product shaped by its users also succeeds in other ways:

- **People use it,** because it is easy. A station that children avoid is a failure, even if it never breaks.
- **It is safer.** Fewer people use it wrongly.
- **It sells more,** because happy users tell others, and fewer products are returned.

## When asking users is not enough
<!-- bite: 25596161-8260-44c1-afeb-5920e24c80db -->

Users are at the centre, but they don't replace the engineer.

- **They can't check what they can't see.** A pupil can't tell you that the water is unsafe or that the frame will rust. You still need tests and standards.
- **They ask for solutions.** A user may say "make it bigger" when the real need is "I can't reach". Look for the need behind the request.
- **The wrong group misleads you.** If you test only the 11-year-olds, the 90 cm tap looks fine. Include the smallest, the oldest, and people with disabilities.
- **What people say and do can differ.** The pupils may say "it's easy". Watch their hands.

## Your turn: test something you already have
<!-- bite: eb087c57-4f84-423d-8f09-969dab359bc9 -->

Choose something at home that a visitor might find confusing: a gas cooker, a padlock, a remote control or an app.

1. Write down who the user is and where they use it.
2. Write one requirement with a number, such as "3 out of 3 people can switch it on within 20 seconds".
3. Ask three people who have never used it to try. Don't help them, and don't explain.
4. Write down what each person did, and where they got stuck.
5. Change one thing (a label, a mark, a colour, a paper model of a better button), and test again with different people.

**Done when** you have two success rates, one from before your change and one from after, and one sentence that says what the users taught you.

## Common pitfalls
<!-- bite: faaa0318-2afe-4f0e-bfb5-b1c78faf4a8c -->

1. **Bringing users in only at the end.** By then, changing the design is expensive, so nobody changes it.
2. **Helping them during the test.** The moment you say "press the green one", the test is over. The product won't come with you inside the box.
3. **Testing with your friends on the team.** They know too much already.
4. **Thinking it means "do whatever users say".** You study what they need, then the engineer finds the answer.

## Check your understanding
<!-- bite: 6ac8a30e-961a-484a-aa27-e4bdf774d47e -->

Try each one before you open the answer.

1. <!-- q: mcq id="f58318eb" -->
   A company designs a hearing aid for elderly people. Which plan is user-centred design?

   - [ ] The engineers test it on themselves, then ask elderly people to buy it
   - [x] Elderly people are visited first, try each model, and the design changes after each trial
   - [ ] Elderly people fill in a survey after the product is on sale

   <details><summary>Answer</summary>

   The second one. The users are studied first, they try every version, and what they do changes the design.

   </details>

2. <!-- q: gap id="86469307" answers="understand|study;need|needs;make|build|prototype;try|test" -->
   Fill in the gaps with one word each. The four steps are: ___ the users and where they use the product, say what they ___, ___ something they can use, and let them ___ it while you watch.

   <details><summary>Answer</summary>

   Understand, need, make, try. Then you go round again until the design is good enough.

   </details>

3. <!-- q: exact id="80f1c4c6" answer="60" accept="60%" -->
   25 market traders try a new folding table. 15 of them open it without help. What is the success rate, as a percentage?

   <details><summary>Answer</summary>

   $15 \div 25 = 0.6$, and $0.6 \times 100 = 60\%$.

   </details>

4. <!-- q: mcq id="52db7745" -->
   A bank tests a new cash machine only with its own staff, and everybody succeeds. What is the main problem?

   - [ ] The test has no success rate
   - [x] The staff are not like the real users, so the result says little about customers
   - [ ] A cash machine can't be tested with a prototype

   <details><summary>Answer</summary>

   The staff already understand the bank's words and machines. The test should include real customers, such as people using a cash machine for the first time.

   </details>

5. <!-- q: open id="1c6840a6" -->
   A company is making prototypes of a wheelchair for rough village roads. Explain why user-centred design is important, and how it affects the product's success.

   <details><summary>Answer</summary>

   User-centred design means studying wheelchair users in those villages first, letting them try each prototype, and changing the design because of what happens. It matters because it finds mistakes early (such as small front wheels sinking in sand) while a change is still cheap. It tests the real use, such as crossing a gutter or washing the chair. It also shows which features matter, so money isn't wasted on the others. For success: people use a chair that works on their roads and recommend it, there are fewer injuries and returns, and there are fewer costly redesigns after it is sold.

   </details>

6. <!-- q: open id="1cd7b776" -->
   A user says, "This torch should be bigger." Why shouldn't the engineer simply make it bigger?

   <details><summary>Answer</summary>

   "Bigger" is the user's solution, not the need. The engineer should find the need behind it by asking and watching. Perhaps the torch slips from a wet hand, the switch is hard to find, or the light is too weak. Each of those has a different answer, and none of them has to be a bigger torch.

   </details>

## Before moving on
<!-- bite: 143319d7-aff9-47fd-80b7-76b1fe0b8d1f -->

You can name the four steps, use what users do to improve a prototype, and explain how that helps the product succeed. **Next:** [[engineering-design-and-prototyping/28-rapid-prototyping|28 — Rapid Prototyping]]. Going round the loop three times needs three prototypes, so now we need fast ways to make them.

## Related
<!-- bite: 0643eb99-96f5-4d0b-aae6-9c75a9d49e30 -->

- [[engineering-design-and-prototyping/index|Engineering design and prototyping map]]
- [[engineering-design-and-prototyping/05-stakeholder-analysis|Stakeholder Analysis]]: interviews, surveys, observation and workshops, the ways to find out what people need.

## About this lesson
<!-- bite: d4341cd6-2f6e-4539-9099-0e38c34ca750 -->

**Level:** Beginner. **Covers:** what user-centred design is, its four steps, a handwashing station improved over three rounds, the success rate, why it matters in prototyping, its effect on product success, and its limits.

**Where it sits:** in part 7 (prototyping and fabrication), straight after prototypes and testing.

**Source:** written from general engineering knowledge for the SSG 532 exam; it is not in the lecture notes. The four steps follow the international standard ISO 9241-210, which uses the name human-centred design. The handwashing station and its numbers are made up, and `scripts/diagrams/edp_users_and_new_tools.py` checks them.
