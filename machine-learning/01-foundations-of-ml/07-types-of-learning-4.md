---
id: 42f034e9-4dd9-42f2-b674-14fdf70b2b2a
---

# Types of Learning 4: Reinforcement Learning

All four types so far learn from a table of examples. The last one doesn't: you'll hear it called reinforcement learning. But what is that?

## Before you start
<!-- bite: bbc2a147-694a-4fd2-8dce-73e8d28f7953 -->

You should know the first four types from [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]] to [[machine-learning/01-foundations-of-ml/06-types-of-learning-3|Types of Learning 3]].

After this lesson you will be able to:

- name the parts of a reinforcement learning problem (agent, environment, state, action, reward, policy) on a new example;
- work out the total reward of a sequence of moves, and the value of each square on a small street;
- explain exploration versus exploitation, and say when reinforcement learning is the wrong tool.

## What reinforcement learning is
<!-- bite: 48fb103e-9911-403a-a252-351fa341a03f -->

Reinforcement learning is learning from reward. My class notes name it as the third type but don't go into it, so this lesson does.

There is no table of examples with answers at all. Instead, a learner acts in a world: it tries something, the world answers with a reward (good) or a penalty (bad), and the learner slowly changes what it does so that the rewards add up to as much as possible. Game-playing programs (AlphaGo, which beat the world's best Go players), robots learning to walk, and the step that makes chatbots follow instructions all use it.

## Think of it like this
<!-- bite: 4a4f0ff1-ae66-46d9-ace3-7ff2de649339 -->

Remember the child learning to ride a bicycle in [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]]? The falls were the teacher. Here is the same idea with a reward instead of a fall. Think of training a dog to sit. You can't explain "sit" in words. So the dog tries things: it jumps, it barks, it lies down, and once in a while it sits. When it sits, it gets a biscuit. After many tries, the dog has worked out that sitting is what brings biscuits, and it sits when you ask.

Nobody showed the dog the right answer. It found it by trying, guided only by the biscuits. That's reinforcement learning: **try, get a reward or not, adjust, try again**.

**Where the picture stops working.** The biscuit comes right after the sit, so the dog knows what earned it. In many real problems the reward comes long after the action that earned it (a chess move that wins the game 30 moves later), and working out which action deserves the credit is the hard part.

## Terms used in reinforcement learning
<!-- bite: dd8a1d79-01b9-45a4-9778-f6bccfaafa1d -->

These words come together, so here they all are, each one on the running example: a new delivery rider learning the way from Mama Put's stall to a customer.

1. **Agent**: This is the learner, the one that makes the choices. Here, the delivery rider.
2. **Environment**: This is the world the agent acts in, which answers each choice. Here, the street.
3. **State**: This is where things stand right now, as the agent sees it. Here, which square of the street the rider is on.
4. **Action**: This is a choice the agent can make in a state. Here, "move left" or "move right".

## Terms used in reinforcement learning: rewards and policies
<!-- bite: b7e74698-1acb-4d8a-a216-c33817d5954b -->

The last four terms are about scoring the agent and what it learns.

5. **Reward**: This is the number the environment gives back after each action: positive for good, negative for bad. Here, $-1$ for every move (time and fuel cost money) and $+10$ for reaching the customer.
6. **Episode**: This is one full attempt, from the start until it ends. Here, one delivery.
7. **Return**: This is the total of all the rewards in an episode. The agent wants it as big as possible.
8. **Policy**: This is the agent's rule for which action to take in each state. Learning a good policy is the whole goal.

## Seeing the loop
<!-- bite: b94348e8-b046-4a17-ad9d-8bd7fbd7bc38 -->

Every reinforcement learning problem is the same loop, round and round until the episode ends.

![The reinforcement learning loop for a delivery rider: the agent (the rider, who chooses a move) sends an action, left or right, to the environment (the street); the environment sends back the new state (which square he is on) and a reward (minus 1 a move, plus 10 at the customer).](../images/ml-rl-loop.svg)

Compare it with supervised learning. There, every example came with the right answer: "on this day she sold 57". Here nobody ever says "the right move was right". The rider only gets a number after each move, and has to work out from those numbers which moves were good.

## Working out a return by hand
<!-- bite: d1c4180b-31f1-47d6-a067-185dca2926d5 -->

The street has four squares. The rider starts on square 0, and the customer is on square 3. Each move costs 1, and arriving at the customer earns 10 (instead of the 1).

**Delivery A: straight there.** Right, right, right: the rewards are $-1$, $-1$, $+10$. The return is $-1 - 1 + 10 = 8$.

**Delivery B: a wrong turn.** Right, left (back to 0), right, right, right: the rewards are $-1$, $-1$, $-1$, $-1$, $+10$. The return is $-4 + 10 = 6$.

Delivery A's return is bigger, so the agent should prefer what it did there. Notice that the wrong turn wasn't punished on the spot with anything special; it just cost two extra moves. The reward signal is that simple, and the agent has to learn from it anyway.

Before the next bite: how much reward can the rider still collect if he is already on square 2? On square 1?

## Seeing the value of each square
<!-- bite: 27d2e062-9f9f-4854-8fa3-18f8da0e54f5 -->

That question has a name. The return the rider can still collect from a square, if he plays well from then on, is called that square's **value**.

![A street of four squares. Square 0 says rider starts and has value 8. Square 1 has value 9. Square 2 has value 10. Square 3 is the customer, plus 10 on arrival. Arrows point right between the squares, labelled minus 1, minus 1 and plus 10.](../images/ml-corridor-values.svg)

## Working the values out backwards
<!-- bite: 8d5304d6-f77d-4380-b2a1-0426b1f0be1a -->

The trick is to start at the end, where the answer is obvious.

Work backwards from the customer:

- **Square 2:** one move right earns $+10$. Value **10**.
- **Square 1:** one move ($-1$) gets you to square 2, worth 10. Value $-1 + 10 =$ **9**.
- **Square 0:** one move ($-1$) gets you to square 1, worth 9. Value $-1 + 9 =$ **8**.

Once the rider knows these values, the best policy is easy: **always move to the neighbour with the higher value**. From every square that's "right".

## How the agent learns the values
<!-- bite: 1df0df0a-7599-414b-b2ef-db823a51ffa2 -->

We worked the values out because we could see the whole street. The real agent can't: it doesn't know where the customer is until it gets there. So it learns the values **by trying**.

1. It starts knowing nothing: every square is worth 0 as far as it knows.
2. It makes deliveries, at first wandering almost at random.
3. After each move, it nudges its guess for the square it left towards "the reward I just got, plus my guess for where I landed".
4. After many deliveries the guesses settle on 8, 9 and 10.

Step 3 is the heart of the most famous method, called **Q-learning**. You'll write it properly in [[machine-learning/11-other-architectures/03-reinforcement-learning|Reinforcement Learning]] in section 11. For now, the idea is enough: **good outcomes leak backwards to the moves that led to them**, one delivery at a time.

## Exploration versus exploitation
<!-- bite: e129456f-9af4-49d0-b46c-fd153d746878 -->

Here's a problem every reinforcement learner has. Mama Put has a reward too: the plates she sells. She knows jollof sells about 70 plates. She's never tried ofada rice.

![What should I cook today? Most days, an arrow to exploit: cook jollof, known to sell about 70 plates. Some days, an arrow to explore: try ofada rice, unknown, maybe 40, maybe 100.](../images/ml-explore-exploit.svg)

1. **Exploit** means doing the best thing you know: cook jollof, get about 70 plates.
2. **Explore** means trying something you're unsure of: cook ofada, which might sell 40 or might sell 100.

## Getting the balance right
<!-- bite: e8306d31-055c-41d6-b04a-37e52b5c836a -->

If she only exploits, she'll never find out that ofada might be better. If she only explores, she wastes good days on bad dishes. The usual answer is to **mostly exploit, and explore now and then**, for example one day in ten. A popular version is called **epsilon-greedy**: with a small chance (epsilon, often 0.1) do something random, otherwise do the best known thing. The delivery rider needs the same balance, or he'll never find a shorter street.

## Where reinforcement learning is used, and its catch
<!-- bite: d77f0dd8-219a-44a2-93a6-d65534f33817 -->

So where does reinforcement learning actually get used? It shines where you can say what a good outcome is, and try things cheaply, usually in a simulation:

- **Games**: AlphaGo and the programs that play chess and video games better than people. A game gives a clear reward (win or lose) and can be played millions of times.
- **Robots and control**: learning to walk, or to grip things, first in a simulator.
- **Chatbots**: people rate the model's answers, and reinforcement learning nudges the model towards the answers people rated well. This is called **RLHF** (reinforcement learning from human feedback).

Its big catch is that it needs **an enormous number of tries**. That's fine in a fast simulator, but expensive or dangerous in the real world: you can't crash a real car or a real robot a million times.

## When not to use it
<!-- bite: 3527eaaa-b0cf-436c-a729-41ab25ea8e5b -->

This gives a useful rule. **If you have the answers, use supervised learning.** Mama Put has two years of "what I sold on each day", so predicting tomorrow's plates is a supervised problem, and it would be silly to make her cook the wrong amount for months to learn by trial and error.

Reinforcement learning is for when **there is no table of right answers, only a way to try and a score**: which route to take, which move to play, how to balance a robot. That's why the Mama Put project in this subject is mostly supervised, and section 11 is where reinforcement learning comes back for real.

That's all five types. Now it's time to stop reading about learning and get a computer ready to do some.

## Check your understanding
<!-- bite: 2d2a535a-f894-4109-8c4a-860d362ed6e8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a844fd8b" -->
   A self-driving car learns in a simulator to stay in its lane. It gets $+1$ for each second in the lane and $-100$ for leaving the road. What is the state?

   - [ ] The $+1$ and $-100$
   - [ ] Steering left or right
   - [x] What the car's cameras and sensors see right now
   - [ ] The car

   <details><summary>Answer</summary>

   What the sensors see right now is the state. The car is the agent, steering left or right is the action, and $+1$ and $-100$ are the rewards.

   </details>

2. <!-- q: exact id="6f909e02" answer="5" accept="five" -->
   Every move costs 1 and reaching the goal earns 10 (instead of the 1). A robot reaches the goal on its 6th move. What is the return?

   <details><summary>Answer</summary>

   5. Five moves cost 1 each, then the sixth earns 10: $-5 + 10 = 5$.

   </details>

3. <!-- q: exact id="07aab830" answer="7" accept="seven" -->
   A street has squares 0 to 4, and the customer is on square 4. Each move costs 1 and arriving earns 10 (instead of the 1). What is the value of square 0, if the rider plays well?

   <details><summary>Answer</summary>

   7. Work backwards: square 3 is worth 10, square 2 is $-1 + 10 = 9$, square 1 is $-1 + 9 = 8$, and square 0 is $-1 + 8 = 7$.

   </details>

4. <!-- q: gap id="ac53b0f2" answers="exploit|exploiting;explore|exploring" -->
   Fill in the gaps. Ordering your usual meal at a buka you know is good is choosing to ___. Trying the dish you've never had is choosing to ___.

   <details><summary>Answer</summary>

   Exploit, then explore. Exploiting does the best thing you know; exploring tries something uncertain that might turn out better.

   </details>

5. <!-- q: mcq id="eeb2c728" -->
   A bank has ten years of loans, each marked "paid back" or "not paid back", and wants to predict new loans. Which type of learning fits best?

   - [x] Supervised learning
   - [ ] Reinforcement learning
   - [ ] Self-supervised learning

   <details><summary>Answer</summary>

   Supervised learning. The bank has the answers for every past loan. Learning by trial and error would mean giving out bad loans on purpose to see what happens.

   </details>

6. <!-- q: open id="2f914f25" -->
   Why does reinforcement learning often train in a simulator first, instead of in the real world?

   <details><summary>Answer</summary>

   Because it needs a huge number of tries, and many of the early tries are bad. In a simulator, tries are fast, cheap and safe. In the real world each try costs time and money, and bad tries can break things or hurt people.

   </details>

## Before moving on
<!-- bite: 5db7e91c-1f62-41ba-ad91-532f8166fe6d -->

Reinforcement learning has no answers, only rewards. An agent acts in an environment, sees a state, takes an action and gets a reward; it learns a policy that makes the return as big as possible. Values spread backwards from good outcomes. It must balance exploring and exploiting, and it needs many tries, so it's used where trying is cheap. If you have the answers, use supervised learning instead.

**Next:** [[machine-learning/01-foundations-of-ml/08-setting-up-your-workspace/index|Setting Up Your Workspace]]. You know the five types now. Next, you install everything and start the Mama Put project on your own computer.

## Related
<!-- bite: 747f45a2-1d3a-423a-9eb4-1a0a3c5d4f06 -->

- [[machine-learning/11-other-architectures/03-reinforcement-learning|Reinforcement Learning]]: Q-learning, policy gradients and RLHF in depth
- [[artificial-intelligence/index|Artificial Intelligence]]: agents and search, where the same agent idea comes from
- [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]]: supervised learning, for comparison

## About this lesson
<!-- bite: 16633cd8-6ff1-46a7-92bf-86a0bf7194bd -->

**Level:** Beginner. Part 4 of 4 on the types of learning. **Covers:** the parts of a reinforcement learning problem, returns and values worked by hand on a four-square street, how values are learned by trying, exploration versus exploitation, where reinforcement learning is used, and when not to use it. **Source:** the SSG 535 class notes name reinforcement learning as the third type without going further; this lesson was written to give it the same depth as supervised learning. The street's returns and values are checked by `scripts/diagrams/ml_foundations.py`.
