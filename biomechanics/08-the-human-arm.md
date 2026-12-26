---
id: 0deced2c-1a86-4c6c-a5b9-874dc346f2e7
---

# The Human Arm

**To hold a 5-litre keg still, the muscle in your arm pulls with the weight of about ten kegs.**

## Before you start
<!-- bite: 3728ab8d-0adc-4f65-a6c3-a117acd708c4 -->

- You know that a force turns a body more when it acts further from the pivot, and that the turning effects balance when nothing moves: [[statics/04-equilibrium-of-rigid-bodies|Equilibrium of Rigid Bodies]].
- You know what a link, a joint and a degree of freedom are: [[mechatronics/29-serial-and-parallel-manipulators|Serial and Parallel Manipulators]].

You don't need any biology. Every body word is explained here.

**After this lesson you will be able to:**

1. Name the bones and joints of the arm, and count its seven freedoms.
2. Explain why muscles come in pairs.
3. Work out the force in a muscle and in a joint when the arm holds, pushes or lifts.
4. Say what a robot arm copies from the human arm, and what it can't copy yet.

## What the human arm is
<!-- bite: c2ed252b-6340-4f1a-bf42-ca6cb73db5d1 -->

A robot arm has links, joints and motors. Look at your own arm. Something stiff inside it doesn't bend. It bends only at certain places. And something in it is pulling, because you can feel it get hard when you lift. So have we been carrying a robot arm all along?

> **The human arm, also known as the upper limb, is the part of the body from the shoulder to the fingertips, in which bones act as links, joints let them turn, and muscles pull on the bones to move them.**

It is the other way round, of course. The robot arm copied us. That is why an engineer studies this one first:

- to build a robot that works beside a person, or that a person wears;
- to make an artificial arm for someone who has lost theirs;
- to arrange a job so that it doesn't damage the worker's shoulder.

## Think of it like this
<!-- bite: 5fe30c74-54dc-4351-82ce-bc943da7a678 -->

Try to open a heavy door by pushing it right beside the hinge. You will push until your face changes, and the door will only move a little. But that little movement at your hand is a big swing at the far edge of the door.

Your muscles are always pushing beside the hinge. The biceps is fixed about 4 cm from the elbow, and your hand is 35 cm away. So the muscle must pull very hard. What it gets in return is speed: it shortens by 1 cm, and the hand moves almost 9 cm.

Where it stops matching: you can push a door and pull it. A muscle can only pull.

## Terms used for the human arm
<!-- bite: 597cabaa-9a4f-405e-9e33-7f291a52156d -->

1. **Tendon**: This is a strong cord that ties a muscle to a bone.
2. **Ligament**: This is a strong band that ties one bone to another, so that the joint doesn't come apart.
3. **Cartilage**: This is the smooth, slippery layer on the ends of bones, where they meet.
4. **Flexion**: This is bending a joint, like bringing your hand to your shoulder.
5. **Extension**: This is straightening it again.
6. **Lever arm**: This is also called the **moment arm**. It is the shortest distance from the joint to the line of a force.
7. **Joint reaction**: This is the force with which one bone presses on the next one inside the joint.

## The bones are the links
<!-- bite: 1c10057f-45e8-4021-b872-31fc393f4c04 -->

- The **humerus** is the one bone of the upper arm, from the shoulder to the elbow.
- The **radius** and the **ulna** lie side by side in the forearm. The radius is on the side of the thumb. The ulna is the one whose end you knock on a table and then regret it.
- The **hand** has 27 small bones: 8 in the wrist, 5 in the palm and 14 in the fingers and thumb.

The shoulder blade, the **scapula**, is the base that the whole arm hangs from. Here is where we differ from a factory robot: our base isn't bolted down. When you reach far, the shoulder blade slides forward to help.

![The bones of the arm from the shoulder blade to the hand. The humerus runs to the elbow, and the radius and ulna lie side by side down to the wrist.](images/ha-bones.svg)

## The joints and their seven freedoms
<!-- bite: 7e142597-92b5-415d-84df-4ba29808e6d0 -->

| Joint | What it can do | Freedoms | Copied by a robot as |
| :-- | :-- | --: | :-- |
| Shoulder | forward and back, out to the side, and twist | 3 | a ball joint |
| Elbow | bend and straighten | 1 | a hinge |
| Forearm | turn the palm up and down | 1 | a turning tube |
| Wrist | bend, and tilt to each side | 2 | two crossed hinges |
| **Total, without the fingers** | | **7** | |

The turning of the palm is clever. No joint spins there. The radius rolls across the ulna, and the hand goes with it.

## The spare freedom
<!-- bite: 1dfae249-8637-4731-a84e-5ff2d3f22456 -->

To put a hand at any place and turn it in any way, 6 freedoms are enough. Why do we have 7? Put your palm flat on a table, and keep it there. Now move your elbow up and down. The hand never moved! That is the seventh freedom. It lets you reach round a corner, or rest a tired muscle. A robot arm with a spare freedom is called **redundant**, and many of the robots that work beside people have 7 joints for this reason.

![The arm drawn as a mechanism. The shoulder is marked 3, the elbow 1, the forearm 1 and the wrist 2. A dashed second position of the elbow shows the spare freedom.](images/ha-freedoms.svg)

## Muscles come in pairs
<!-- bite: 926d4942-f7cd-45f7-a76b-5cf2977c945d -->

A muscle can shorten and pull. It can't push. So how do you straighten your elbow?

With another muscle, on the other side of the bone. The two of them are called an **antagonistic pair**. "Antagonistic" only means that they work against each other.

| Movement | Who pulls |
| :-- | :-- |
| Bend the elbow | **biceps** and **brachialis**, in front |
| Straighten the elbow | **triceps**, behind |
| Lift the arm to the side | **deltoid**, the cap on the shoulder |
| Twist and steady the shoulder | four small muscles, the **rotator cuff** |
| Turn the palm up | biceps again |

When both muscles of a pair pull together, the elbow doesn't turn, but it becomes stiff. That is what you do before you catch something heavy. In the human operator lesson this was the tight grip.

![The elbow bent by the biceps in front, and straightened by the triceps behind. The muscle that works is drawn short and thick.](images/ha-pair.svg)

## How hard can a muscle pull?
<!-- bite: 6200b2dd-c43b-4f9b-8984-3276736ff503 -->

A thick rope is stronger than a thin one, and so it is with muscles. The strength depends on the area that you would see if you cut the muscle across its fibres:

$$F_{\max} = \sigma A$$

- $A$ is the area, in cm².
- $\sigma$ is what each square centimetre can give. For people it is about 30 N/cm², whether you are a footballer or a grandmother. Training makes $A$ bigger.

You don't always get that maximum. Two things reduce it:

- **Length.** A muscle is strongest near its middle length. Fully stretched or fully shortened, it is weak.
- **Speed.** The faster it shortens, the less it can pull. That is why you lift a heavy bag slowly.

![Two curves. On the left, the pull of a muscle is greatest at its middle length. On the right, the pull falls as the muscle shortens faster.](images/ha-muscle.svg)

## Forces in the arm on one page
<!-- bite: d8126f4f-2de3-4250-b46a-f94a7e713f1e -->

1. **Draw** the forearm alone. Mark every force on it, and how far each one is from the elbow.
2. **Muscle force.** The arm is still, so the turning effects about the joint balance:

$$F d = W_1 a_1 + W_2 a_2$$

   - $F$ is the muscle force, and $d$ is its lever arm.
   - $W_1$ is the weight of the forearm and hand, and $a_1$ is the distance to its centre.
   - $W_2$ is the weight of the load, and $a_2$ is its distance.

3. **Joint reaction.** The forces up and the forces down balance too:

$$F = R + W_1 + W_2$$

**Traps:**

- Take the turning effects about the joint. Then $R$ has no lever arm, and it leaves the first equation.
- A mass in kg isn't a weight. Multiply it by 9.81.
- A muscle that pulls at an angle has a shorter lever arm.

## Worked example 1: Musa holds a keg
<!-- bite: 1d64295e-6e66-44f4-9c9d-b54688f8282d -->

Musa sells water. He stands with his forearm level, and holds a 5 kg keg.

**What we know:** keg 5 kg at $a_2 = 0.35$ m; forearm and hand 1.5 kg at $a_1 = 0.17$ m; lever arm $d = 0.04$ m. **What we want:** $F = ?$, $R = ?$

First the two weights:

$$\begin{aligned}
W_1 &= m_1 g &&\text{put the values in} \\
W_1 &= 1.5 \times 9.81 &&\text{multiply} \\
W_1 &= \mathbf{14.7 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
W_2 &= m_2 g &&\text{put the values in} \\
W_2 &= 5 \times 9.81 &&\text{multiply} \\
W_2 &= \mathbf{49.1 \text{ N}}
\end{aligned}$$

Now the muscle:

$$\begin{aligned}
F d &= W_1 a_1 + W_2 a_2 &&\text{put the values in} \\
F \times 0.04 &= 14.7 \times 0.17 + 49.1 \times 0.35 &&\text{multiply the first pair} \\
F \times 0.04 &= 2.5 + 49.1 \times 0.35 &&\text{multiply the second pair} \\
F \times 0.04 &= 2.5 + 17.2 &&\text{add} \\
F \times 0.04 &= 19.7 &&\text{divide both sides by 0.04} \\
F &= \mathbf{492.5 \text{ N}}
\end{aligned}$$

And the joint:

$$\begin{aligned}
F &= R + W_1 + W_2 &&\text{put the values in} \\
492.5 &= R + 14.7 + 49.1 &&\text{add the weights} \\
492.5 &= R + 63.8 &&\text{take 63.8 from both sides} \\
\mathbf{428.7 \text{ N}} &= R
\end{aligned}$$

The keg weighs 49 N, and the muscles pull with ten times that. The bones of the elbow press together with the weight of a 44 kg person, and all he did was stand there.

## Seeing the forces on the forearm
<!-- bite: 17d6a107-cd6f-453d-9a7d-d429c8fc32bc -->

![The level forearm as a beam. The muscle pulls up with 492.5 newtons at 4 centimetres from the elbow. The weights of 14.7 and 49.1 newtons act at 17 and 35 centimetres, and the humerus presses down on the elbow with 428.7 newtons.](images/ha-keg.svg)

Look at how close the big arrow is to the pivot, and how far the small one is. That is the whole story of the arm.

**Your turn.** Musa now holds a 2 kg bag of sugar in the same way. Find the muscle force.

<details><summary>Check</summary>

**What we know:** $W_1 = 14.7$ N at 0.17 m; the 2 kg bag weighs $W_2 = 19.6$ N, at 0.35 m; $d = 0.04$ m. **What we want:** $F = ?$

$$\begin{aligned}
F d &= W_1 a_1 + W_2 a_2 &&\text{put the values in} \\
F \times 0.04 &= 14.7 \times 0.17 + 19.6 \times 0.35 &&\text{multiply the first pair} \\
F \times 0.04 &= 2.5 + 19.6 \times 0.35 &&\text{multiply the second pair} \\
F \times 0.04 &= 2.5 + 6.9 &&\text{add} \\
F \times 0.04 &= 9.4 &&\text{divide both sides by 0.04} \\
F &= \mathbf{235 \text{ N}}
\end{aligned}$$

</details>

## Worked example 2: pushing down on a table
<!-- bite: 515de8bc-0092-4d08-9cb0-39f6276565e1 -->

Musa rests his hand on a table to help himself up, and presses it with 60 N. The table pushes his hand **up** with the same 60 N. Now the biceps rests, and the triceps works from behind the elbow.

**What we know:** push $P = 60$ N at 0.35 m; $W_1 = 14.7$ N at 0.17 m; triceps lever arm $d = 0.025$ m. **What we want:** $F = ?$

The triceps and the forearm's own weight both turn the hand down. The table turns it up:

$$\begin{aligned}
F d + W_1 a_1 &= P a_2 &&\text{put the values in} \\
F \times 0.025 + 14.7 \times 0.17 &= 60 \times 0.35 &&\text{multiply on the left} \\
F \times 0.025 + 2.5 &= 60 \times 0.35 &&\text{multiply on the right} \\
F \times 0.025 + 2.5 &= 21 &&\text{take 2.5 from both sides} \\
F \times 0.025 &= 18.5 &&\text{divide both sides by 0.025} \\
F &= \mathbf{740 \text{ N}}
\end{aligned}$$

This time the weight of the forearm helped. But the triceps has a shorter lever arm than the biceps, so it still had to pull very hard.

![The level forearm pressing on a table. The triceps pulls up behind the elbow with 740 newtons, the table pushes the hand up with 60, and the weight of 14.7 acts down between them.](images/ha-push.svg)

## Worked example 3: an arm held out to the side
<!-- bite: 6f0e5caf-1967-45b2-b527-df937c71bc7b -->

He holds his straight arm out level, with a 1 kg bottle in his hand. The deltoid pulls on the humerus at a small angle.

**What we know:** arm 3.5 kg, so $W_1 = 34.3$ N at 0.3 m; bottle $W_2 = 9.81$ N at 0.6 m; the deltoid is fixed at $s = 0.12$ m and pulls at 15° to the bone. **What we want:** lever arm $d = ?$, $F = ?$

$$\begin{aligned}
d &= s \sin\theta &&\text{put the values in} \\
d &= 0.12 \times \sin 15° &&\text{find the sine} \\
d &= 0.12 \times 0.259 &&\text{multiply} \\
d &= \mathbf{0.0311 \text{ m}}
\end{aligned}$$

$$\begin{aligned}
F d &= W_1 a_1 + W_2 a_2 &&\text{put the values in} \\
F \times 0.0311 &= 34.3 \times 0.3 + 9.81 \times 0.6 &&\text{multiply the first pair} \\
F \times 0.0311 &= 10.3 + 9.81 \times 0.6 &&\text{multiply the second pair} \\
F \times 0.0311 &= 10.3 + 5.9 &&\text{add} \\
F \times 0.0311 &= 16.2 &&\text{divide both sides by 0.0311} \\
F &= \mathbf{521 \text{ N}}
\end{aligned}$$

A 1 kg bottle, and the shoulder muscle pulls harder than the elbow muscle did for the keg! Most of it is for the arm itself. This is why a painter's shoulders ache at the end of the day, though the brush weighs nothing.

![The straight arm held level. The deltoid pulls on the bone at 15 degrees with 521 newtons, close to the shoulder. The arm's weight acts at 30 centimetres and the bottle's at 60.](images/ha-shoulder.svg)

## Worked example 4: how heavy is too heavy?
<!-- bite: f69e6b99-a243-4df3-bae7-a8fd13134fa0 -->

Musa's elbow-bending muscles together have an area of 40 cm². What is the heaviest thing that he can hold with his forearm level?

**What we know:** $A = 40$ cm², $\sigma = 30$ N/cm², $d = 0.04$ m, forearm $W_1 a_1 = 2.5$ N·m, $a_2 = 0.35$ m. **What we want:** $F_{\max} = ?$, $W_2 = ?$

$$\begin{aligned}
F_{\max} &= \sigma A &&\text{put the values in} \\
F_{\max} &= 30 \times 40 &&\text{multiply} \\
F_{\max} &= \mathbf{1200 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
F d &= W_1 a_1 + W_2 a_2 &&\text{put the values in} \\
1200 \times 0.04 &= 2.5 + W_2 \times 0.35 &&\text{multiply on the left} \\
48 &= 2.5 + W_2 \times 0.35 &&\text{take 2.5 from both sides} \\
45.5 &= W_2 \times 0.35 &&\text{divide both sides by 0.35} \\
\mathbf{130 \text{ N}} &= W_2
\end{aligned}$$

Divide by 9.81, and it is a mass of about 13 kg. He can hold that for a second or two. For work that goes on all day, about 15% of the maximum is a common limit, and that is why the 20 kg keg goes on the head or in a wheelbarrow.

![A bar of 48 newton-metres that the muscles can give. The forearm itself takes 2.5 of it, and 45.5 is left for the load.](images/ha-limit.svg)

## Worked example 5: how high can he reach?
<!-- bite: e12d5ea3-d21d-4ec2-b0e9-3dd7a386f810 -->

For a model of an arm we need its lengths. We could measure everybody. Or we can use the average, which goes with the height $H$ of the person:

| Part | Length | Mass |
| :-- | --: | --: |
| Upper arm | $0.186H$ | 2.8% of the body |
| Forearm | $0.146H$ | 1.6% |
| Hand | $0.108H$ | 0.6% |
| **Whole arm** | $0.44H$ | **5%** |

The shoulder is $0.818H$ above the ground.

**What we know:** $H = 1.75$ m. **What we want:** highest reach $h = ?$

$$\begin{aligned}
h &= 0.818H + 0.44H &&\text{put the value in} \\
h &= 0.818 \times 1.75 + 0.44 \times 1.75 &&\text{multiply the first pair} \\
h &= 1.43 + 0.44 \times 1.75 &&\text{multiply the second pair} \\
h &= 1.43 + 0.77 &&\text{add} \\
h &= \mathbf{2.20 \text{ m}}
\end{aligned}$$

A shelf at 2.1 m is fine for him. For his wife, who is 1.55 m tall, it isn't: she reaches 1.95 m. Design for the short person when it is about reach, and for the tall one when it is about head room.

![A person of 1.75 metres with one arm straight up. The shoulder is at 1.43 metres, the arm adds 0.77, and the fingertips are at 2.20.](images/ha-reach.svg)

## The human arm against a robot arm
<!-- bite: 865d97bd-3ac4-441d-8ef7-30489768bd87 -->

| | Human arm | Factory robot arm |
| :-- | :-- | :-- |
| Weight, and what it lifts | about 4 kg, and lifts more than its own weight for a moment | often lifts less than a tenth of its own weight |
| Accuracy | about 1 mm, and only with the eyes | under 0.1 mm, all day |
| Delay | about 0.2 s | about 0.001 s |
| Stiffness | soft or stiff, as you like | stiff |
| When it gets tired | after minutes | never |
| When it is damaged | repairs itself | waits for spare parts |

So how does such a slow, inaccurate arm catch a ball? It has a good plan, and it is soft. The brain guesses where the ball will be, the muscles stiffen just enough, and the tendons store the shock like springs. Engineers now put springs into robot joints for the same reason.

## What the model leaves out
<!-- bite: 000114e7-26f8-4b06-b729-9c9d6cfc474a -->

- **Several muscles share one job.** We found the total. How the brain divides it between the biceps and the brachialis is one equation with many unknowns.
- **The lever arm changes** as the elbow bends. It is biggest near 90°, so that is where you are strongest.
- **Moving needs more force than holding.** A quick lift adds the force for the acceleration, as in the robot's equation of motion.
- **People differ** by age, training and injury. The numbers in the table are averages.

## Common pitfalls
<!-- bite: 2535b9ad-3230-4272-8c3b-ae78885243bf -->

1. **Forgetting the weight of the arm.** At the shoulder it is often the biggest load.
2. **Using mass as a force.** Kilograms first go through 9.81.
3. **Letting a muscle push.** If the hand must go the other way, another muscle is pulling.
4. **Thinking that the joint carries only the load.** It carries the muscle's pull too, and that is far more.
5. **Counting six freedoms.** Without the fingers there are seven.

## Check your understanding
<!-- bite: 7d0edc80-e293-4a09-a6e4-7d41e3db5fc0 -->

1. <!-- q: mcq id="a7286174" -->
   How many degrees of freedom has the human arm, from the shoulder to the wrist, without the fingers?

   - [ ] 5
   - [ ] 6
   - [x] 7

   <details><summary>Answer</summary>

   Seven: 3 at the shoulder, 1 at the elbow, 1 in the forearm and 2 at the wrist. One is spare, so the elbow can move while the hand stays still.

   </details>

2. <!-- q: gap id="4391965f" answers="pull;triceps" -->
   A muscle can only ___, so the elbow needs the biceps to bend it and the ___ to straighten it.

   <details><summary>Answer</summary>

   Pull, triceps. They are an antagonistic pair.

   </details>

3. <!-- q: mcq id="3c20682a" -->
   A boy trains for a year and becomes much stronger. What changed most in his muscles?

   - [x] The area across the fibres
   - [ ] The force that each square centimetre can give
   - [ ] The lever arm at the elbow

   <details><summary>Answer</summary>

   The area. The force for each square centimetre stays near 30 N, and the lever arm is set by the bones.

   </details>

4. <!-- q: mcq id="9bf19d4a" -->
   Which one ties a muscle to a bone?

   - [ ] A ligament
   - [x] A tendon
   - [ ] Cartilage

   <details><summary>Answer</summary>

   A tendon. A ligament ties bone to bone, and cartilage covers the ends of bones.

   </details>

5. <!-- q: open id="00b62b88" -->
   A muscle is fixed very close to the joint, so it must pull with a large force. What does the body gain from this?

   <details><summary>Answer</summary>

   Speed and range. When the muscle shortens by a small amount, the hand moves many times as far, and many times as fast. The arm also stays slim, because the muscle lies along the bone. The price is a large force in the muscle and in the joint.

   </details>

## Check your understanding: worked problems
<!-- bite: 23bb3fb6-5db4-4ebf-9e77-a75adb8868b7 -->

1. <!-- q: exact id="a3044cef" answer="150" -->
   A level forearm holds a load of 20 N at 0.3 m from the elbow. The biceps has a lever arm of 0.04 m. Leave out the weight of the forearm. Find the muscle force in newtons.

   <details><summary>Answer</summary>

   **What we know:** $W_2 = 20$ N, $a_2 = 0.3$ m, $d = 0.04$ m. **What we want:** $F = ?$

   $$\begin{aligned}
   F d &= W_2 a_2 &&\text{put the values in} \\
   F \times 0.04 &= 20 \times 0.3 &&\text{multiply} \\
   F \times 0.04 &= 6 &&\text{divide both sides by 0.04} \\
   F &= \mathbf{150 \text{ N}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="1e702b33" answer="260" -->
   In a level forearm the biceps pulls straight up with 300 N. The forearm weighs 15 N and the load weighs 25 N. With what force, in newtons, do the bones press on each other at the elbow?

   <details><summary>Answer</summary>

   **What we know:** $F = 300$ N, $W_1 = 15$ N, $W_2 = 25$ N. **What we want:** $R = ?$

   $$\begin{aligned}
   F &= R + W_1 + W_2 &&\text{put the values in} \\
   300 &= R + 15 + 25 &&\text{add the weights} \\
   300 &= R + 40 &&\text{take 40 from both sides} \\
   \mathbf{260 \text{ N}} &= R
   \end{aligned}$$

   </details>

3. <!-- q: exact id="aefe5c43" answer="360" -->
   A muscle has an area of 12 cm² across its fibres. Take 30 N for each square centimetre. What is its greatest pull in newtons?

   <details><summary>Answer</summary>

   **What we know:** $A = 12$ cm², $\sigma = 30$ N/cm². **What we want:** $F_{\max} = ?$

   $$\begin{aligned}
   F_{\max} &= \sigma A &&\text{put the values in} \\
   F_{\max} &= 30 \times 12 &&\text{multiply} \\
   F_{\max} &= \mathbf{360 \text{ N}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="5d5fec7b" answer="0.704" sigfigs="2" -->
   A whole arm is about 0.44 of a person's height. How long, in metres, is the arm of a person 1.6 m tall?

   <details><summary>Answer</summary>

   **What we know:** $H = 1.6$ m. **What we want:** $l = ?$

   $$\begin{aligned}
   l &= 0.44H &&\text{put the value in} \\
   l &= 0.44 \times 1.6 &&\text{multiply} \\
   l &= \mathbf{0.704 \text{ m}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: f7d570a3-d7be-49db-83c0-ea6bf058d03d -->

1. <!-- card: id="cf2eb053" --> What are the seven freedoms of the arm?

   <details><summary>Answer</summary>

   Three at the shoulder, one at the elbow, one in the forearm (palm up and down) and two at the wrist.

   </details>

2. <!-- card: id="16c9359a" --> What is an antagonistic pair?

   <details><summary>Answer</summary>

   Two muscles on opposite sides of a joint that turn it opposite ways, such as the biceps and the triceps.

   </details>

3. <!-- card: id="b9002c39" --> Write the formula for the greatest pull of a muscle.

   <details><summary>Answer</summary>

   $F_{\max} = \sigma A$, with $\sigma$ about 30 N/cm².

   </details>

4. <!-- card: id="4b8af849" --> Why is the force in a muscle much bigger than the load in the hand?

   <details><summary>Answer</summary>

   The muscle is fixed a few centimetres from the joint, and the load is far away, so the muscle has a short lever arm.

   </details>

5. <!-- card: id="85a1827d" --> What happens when both muscles of a pair pull together?

   <details><summary>Answer</summary>

   The joint doesn't turn, but it becomes stiffer.

   </details>

## Practice — independent task
<!-- bite: 090c5b0d-80cb-414d-b924-d4b7189f36c0 -->

Measure your own arm. You need a tape measure and a water bottle whose mass you know.

1. Measure your height, your upper arm, your forearm and your hand. Compare them with the table of lengths.
2. Take your body mass, and work out the mass of your forearm and hand from the same table (1.6% and 0.6%).
3. Hold the bottle with your forearm level. Work out the force in your biceps and in your elbow. Take $d = 0.04$ m, and the centre of the forearm and hand at half their length.
4. Hold it until it becomes uncomfortable, and write down the time. Then use a heavier one.

**Done when:** you have a drawing of your forearm with four forces on it, in newtons, and one sentence on how the time changed with the load.

## Before moving on
<!-- bite: 1f10d6aa-6200-4ceb-b08a-789097dfbcc5 -->

You are done when you can, with the lesson closed:

- [ ] Draw the arm as links and joints, with seven freedoms.
- [ ] Say which muscle works when you lift a cup, and which when you push a door.
- [ ] Find a muscle force and a joint reaction from a drawing of the forearm.
- [ ] Give two things that a robot arm does better, and two that yours does better.

This arm repairs itself. But a broken bone sometimes needs a plate, and a worn joint sometimes needs a new one. **Next:** [[biomechanics/09-biomaterials|Biomaterials]], the materials that the body will accept. If you are here for robots, go on to [[robotics/25-human-robot-interaction|Human-Robot Interaction]], where this arm and a robot's meet.

## Related
<!-- bite: 60a61069-dcc1-4da6-abd5-97f9e6878ad7 -->

- [[robotics/12-human-operator-dynamics|Human Operator Dynamics]]: the same arm as a mass, a spring and a damper
- [[robotics/09-dynamics|Dynamics]]: the forces when an arm moves

## About this lesson
<!-- bite: a43ec347-5708-4a8c-858c-53bda67f4c70 -->

**Level:** Beginner to intermediate. **Covers:** the bones, joints, freedoms and muscles of the arm, muscle strength, forces at the elbow and the shoulder, and body proportions. Part of the LAG-SSG 556 (Control of Robots and Human Arms) outline in the [[unilag-ccmas-systems-engineering/index|UNILAG CCMAS Systems Engineering]] course guide. The body lengths are the averages of Drillis and Contini, and the masses are the ones that David Winter gives in *Biomechanics and Motor Control of Human Movement*. Muscle areas and lever arms are typical, rounded values. Every worked number is checked, and every picture drawn, by `scripts/diagrams/human_arm.py`.
