---
id: eeb6f2c1-d58c-4182-877a-0de059063c1d
---

# Reinforcement Learning

**Reinforcement learning is a way of training a computer by trial and error, where it gets rewards for good actions and learns to collect as many rewards as it can.**

## Before you start
<!-- bite: 0833eef1-42c7-4373-b43e-6512f615e463 -->

Read [[machine-learning/11-other-architectures/02-recommendation-systems|Recommendation Systems]] first. You need supervised learning, to see what is different here ([[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]]).

After this lesson you will be able to:

- name the agent, environment, state, action, reward and policy;
- compute a discounted return;
- make one Q-learning update by hand;
- fill in a small table of Q-values over several tries;
- work out the probabilities in ε-greedy exploration.

## What reinforcement learning is
<!-- bite: 257f0e8f-ed20-41d7-b02a-da870aefa163 -->

There is no list of correct answers, only feedback after each try. It is how computers learned to beat people at games like chess and Go, and it is also used to make chatbots more helpful.

Next: learning from reward in more detail, then the main approaches.

## The paradigm: learning from reward
<!-- bite: d6e3a0b2-9e83-48bb-8d53-68258ebc7e21 -->

Unlike [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|supervised learning]], there's **no dataset of correct answers**. An **agent** interacts with an **environment**: it observes a **state**, takes an **action**, receives a **reward** and a new state, and repeats. Its goal is to learn a **policy** (a mapping from states to actions) that maximizes *cumulative* reward over time.

![The reinforcement learning loop: the agent sends an action to the environment, and the environment sends back a new state and a reward.](../images/rl-loop.svg)

The defining challenges that make RL distinct:

- **Delayed reward / credit assignment** — a reward may come many steps after the action that earned it (a chess move that wins 30 moves later). Figuring out which actions deserve credit is the hard part.
- **Exploration vs exploitation** — do you exploit the best-known action, or explore an uncertain one that might be better? Balancing this is central.
- **No supervision** — the agent must discover good behavior by trial and error, guided only by reward.

## Worked example 1: discounted return
<!-- bite: becb23c7-acb7-4f46-8ed9-588d9ff7dc43 -->

An agent adds up its rewards, but a reward $k$ steps away is multiplied by $\gamma^k$, where the discount $\gamma$ (gamma) is between 0 and 1:

$$
G = r_1 + \gamma r_2 + \gamma^2 r_3 + \dots
$$

Plan A earns 10 at step 3. Plan B earns 12 at step 4. Every other reward is 0.

**With $\gamma = 0.9$:** A is worth $0.9^2 \times 10 = 0.81 \times 10 = 8.1$, and B is worth $0.9^3 \times 12 = 0.729 \times 12 = 8.748$. Wait for B.

**With $\gamma = 0.5$:** A is worth $0.25 \times 10 = 2.5$, and B is worth $0.125 \times 12 = 1.5$. Take A.

The discount sets how patient the agent is. That is how RL turns "a reward that comes later" into one number it can compare.

## Seeing example 1
<!-- bite: 921c4517-e19f-4522-9039-7c9d75872a26 -->

Each later step is multiplied by one more 0.9.

![Plan A: rewards 0, 0, 10, worth 8.1 with γ = 0.9. Plan B: rewards 0, 0, 0, 12, worth 8.748. With γ = 0.5 they are worth 2.5 and 1.5.](../images/rl-ex1-return.svg)

## The main approaches
<!-- bite: c60373ce-fda5-46f9-83b5-fc5aff4734bb -->

- **Value-based (Q-learning)** — learn the *value* of taking each action in each state (the "Q-value" = expected future reward), then act greedily on it. **Deep Q-Networks (DQN)** use a neural network to approximate Q-values, famously learning to play Atari games from pixels.
- **Policy-based (policy gradient)** — directly learn the policy (a network mapping state → action probabilities), adjusting it in the direction of higher reward. Handles continuous action spaces better.
- **Actor-critic** — combine both: an *actor* (policy) chooses actions, a *critic* (value estimate) evaluates them, stabilizing learning. Modern algorithms (PPO) are actor-critic.

## Worked example 2: one Q-learning update
<!-- bite: e2257e09-3237-4f26-b446-a54bb78f1cd5 -->

Q-learning keeps a value $Q(s, a)$ for each action in each state. After taking action $a$ in state $s$, getting reward $r$ and landing in state $s'$, it nudges the value towards a target:

$$
Q(s, a) \leftarrow Q(s, a) + \alpha \left( r + \gamma \max_{a'} Q(s', a') - Q(s, a) \right)
$$

Say $Q(s, a) = 2$, the reward is 1, the best Q-value in the new state is 4, $\gamma = 0.9$, and the learning rate is $\alpha = 0.5$.

**Step 1: the target.** $1 + 0.9 \times 4 = 4.6$: the reward now, plus the discounted best you can do next.

**Step 2: the gap.** $4.6 - 2 = 2.6$.

**Step 3: move part of the way.** $2 + 0.5 \times 2.6 = 3.3$.

Q rises from 2 to 3.3, not all the way to 4.6. One experience can be lucky, so each one only moves the estimate part of the way.

## Seeing example 2
<!-- bite: 7d0b1988-ee6f-40d0-9086-7325a00826c5 -->

The old value moves towards the target, but stops halfway.

![On a number line: old Q = 2, target 4.6, and the new Q = 3.3, half way between them because α = 0.5.](../images/rl-ex2-q-update.svg)

## Worked example 3: ε-greedy exploration
<!-- bite: 11c21588-edf9-4ea7-ba22-df455610509e -->

ε-greedy is the simplest answer to "explore or exploit?". With probability $1 - \varepsilon$, take the best-known action; with probability $\varepsilon$, pick any action at random. Take $\varepsilon = 0.1$ and four actions:

- a random pick lands on each action with probability $\frac{0.1}{4} = 0.025$;
- the best-known action: $0.9 + 0.025 = 0.925$, because a random pick can land on it too;
- each of the other three: $0.025$.

Check: $0.925 + 3 \times 0.025 = 1$. The agent mostly uses what it knows, but every action still gets tried now and then, so a better one can be found.

## Seeing example 3
<!-- bite: b67e7a79-305a-4fa9-ab31-1976666ff34f -->

One tall bar, three short ones that never reach zero.

![With ε = 0.1 and four actions, the best action is chosen with probability 0.925 and each other action with 0.025.](../images/rl-ex3-epsilon.svg)

## Worked example 4: Ada learns the way to the buka
<!-- bite: 2580451a-26a5-4a5f-a978-441acdebebfd -->

One update is a single nudge. What do many nudges build? Ada is new in town. Her street has three stops in a row, and a buka at the far end. Reaching the buka gives a reward of 10. Every other step gives 0.

She keeps one number for each stop: how good is "go right" from here? All three start at 0, because she knows nothing. Take $\gamma = 0.8$ and $\alpha = 0.5$. The trip ends at the buka, so nothing comes after it.

**Trip 1.** From stops 1 and 2 she gets reward 0, and the next stop is worth 0, so nothing changes. From stop 3 she reaches the buka:

$$
Q(3) = 0 + 0.5 \times (10 - 0) = 5
$$

**Trip 2.** Stop 1 looks at stop 2, which is still 0, so it stays 0. Stop 2 now has something to look at:

$$
Q(2) = 0 + 0.5 \times (0 + 0.8 \times 5 - 0) = 2
$$

$$
Q(3) = 5 + 0.5 \times (10 - 5) = 7.5
$$

**Trip 3.** The news reaches stop 1:

$$
Q(1) = 0 + 0.5 \times (0 + 0.8 \times 2 - 0) = 0.8
$$

$$
Q(2) = 2 + 0.5 \times (0 + 0.8 \times 7.5 - 2) = 4
$$

$$
Q(3) = 7.5 + 0.5 \times (10 - 7.5) = 8.75
$$

## Seeing example 4
<!-- bite: 948ed6df-27f1-4dc5-b964-f83750da9ff9 -->

Read it from top to bottom. The reward is at the end of the street, and its value moves back one stop per trip. This is how Q-learning gives credit to early steps that earned nothing themselves.

![The value of going right at stops 1, 2 and 3. Start: 0, 0, 0. After trip 1: 0, 0, 5. After trip 2: 0, 2, 7.5. After trip 3: 0.8, 4, 8.75.](../images/rl-ex4-street.svg)

If she keeps making the trip, the numbers settle at 6.4, 8 and 10. Each stop is worth 0.8 of the next one, because it is one step further from the food.

## Worked example 5: what if Ada turns back?
<!-- bite: c7a681ba-9e72-401e-93ea-1c7ad47dded7 -->

So far she only went right. On her next trip she reaches stop 3 and explores: she goes left, back to stop 2. That action has its own Q-value, which starts at 0.

**What we know:** the reward is 0, and the best value at stop 2 is 4 (going right).

$$
Q(3, \text{left}) = 0 + 0.5 \times (0 + 0.8 \times 4 - 0) = 1.6
$$

Going left is not worth 0, because she can still turn round and reach the buka from stop 2. But it is worth much less than going right, which is 8.75.

## Seeing example 5
<!-- bite: e8967dfd-8d40-4baa-a4c0-33ca3ee1ecd3 -->

The policy comes straight from the table: at each stop, pick the action with the biggest Q-value.

![At stop 3, going right is worth 8.75 and going left is worth 1.6, so Ada goes right.](../images/rl-ex5-left-or-right.svg)

## Where RL is used — and its catch
<!-- bite: c0968575-1f90-4323-abc6-9ade18da3798 -->

RL shines where you can define a reward and simulate/interact cheaply: **game-playing** (AlphaGo, AlphaStar), **robotics** and control, resource optimization. Its big catch is **sample inefficiency** — RL often needs enormous amounts of interaction to learn, which is fine in a fast simulator but expensive or unsafe in the real world (you can't crash a real robot a million times).

## RLHF — why an AI/ML engineer cares
<!-- bite: b1a6afa7-7778-41d3-ab55-6b58850c3c5c -->

The most consequential recent application: **RLHF (Reinforcement Learning from Human Feedback)** is a key step in turning a raw pretrained LLM into a helpful, aligned assistant. Humans rank model outputs; a *reward model* is trained to predict those preferences; then RL (typically PPO) fine-tunes the LLM to maximize that reward — nudging it toward helpful, harmless, honest responses rather than merely statistically-likely text. This connects the modeling side directly to the [[ai-engineering/02-how-llms-work/index|instruction-tuning]] that makes the models the AI-engineer track uses behave the way they do. (Newer variants like DPO achieve similar alignment without full RL.)

## Check your understanding
<!-- bite: bcc12cd0-98b8-4aa4-abe7-82800c3b7338 -->

Try each one before you open the answer.

1. <!-- q: gap id="e71a5123" answers="policy" -->
   Fill in the gap. An RL agent's goal is to learn a ___, a mapping from states to actions that maximizes cumulative reward.

   <details><summary>Answer</summary>

   A policy.

   </details>

2. <!-- q: mcq id="c16546fe" -->
   A chess move wins the game 30 moves later. Which RL challenge is figuring out that it deserves credit?

   - [x] Delayed reward / credit assignment
   - [ ] Exploration vs exploitation
   - [ ] Overfitting

   <details><summary>Answer</summary>

   Credit assignment. The reward comes long after the action that earned it.

   </details>

3. <!-- q: mcq id="7e85a533" -->
   PPO uses an actor and a critic. What does each do?

   - [x] The actor chooses actions, the critic evaluates them
   - [ ] The actor evaluates actions, the critic chooses them
   - [ ] Both choose actions and vote

   <details><summary>Answer</summary>

   The actor (the policy) chooses, and the critic (a value estimate) evaluates, which stabilizes learning.

   </details>

4. <!-- q: mcq id="fb86ecc2" -->
   What is RL's big catch for real-world robots?

   - [ ] It can't handle continuous actions
   - [x] Sample inefficiency: it needs huge amounts of trial and error
   - [ ] It needs labelled data

   <details><summary>Answer</summary>

   Sample inefficiency. That is fine in a fast simulator, but you can't crash a real robot a million times.

   </details>

5. <!-- q: open id="fe063c3f" -->
   Describe the three steps of RLHF.

   <details><summary>Answer</summary>

   Humans rank the model's outputs. A reward model is trained to predict those preferences. Then RL (usually PPO) fine-tunes the LLM to maximize that reward, nudging it toward helpful, harmless and honest answers.

   </details>

## Check your understanding: worked problems
<!-- bite: 73c8fd7f-61fa-41b7-b772-5c2854e39871 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="f8b24b7d" answer="7.5" -->
   An agent gets reward 5 at step 1 and reward 5 at step 2, with $\gamma = 0.5$. What is the discounted return?

   <details><summary>Answer</summary>

   7.5. $5 + 0.5 \times 5 = 7.5$.

   </details>

2. <!-- q: exact id="2e29259b" answer="3.2" -->
   $Q(s, a) = 3$. The agent gets reward 2, the best Q-value in the next state is 6, $\gamma = 0.5$ and $\alpha = 0.1$. What is the new $Q(s, a)$?

   <details><summary>Answer</summary>

   3.2. The target is $2 + 0.5 \times 6 = 5$, the gap is $5 - 3 = 2$, and $3 + 0.1 \times 2 = 3.2$.

   </details>

3. <!-- q: exact id="d292f95c" answer="0.84" -->
   An agent uses ε-greedy with $\varepsilon = 0.2$ and has 5 actions. What is the probability that it picks the best-known action?

   <details><summary>Answer</summary>

   0.84. $0.8 + \frac{0.2}{5} = 0.8 + 0.04 = 0.84$.

   </details>

4. <!-- q: exact id="a94c1e37" answer="1" -->
   A robot drives from A to B, then from B to its charger. Reaching the charger gives reward 8, and every other step gives 0. All Q-values start at 0, with $\gamma = 0.5$ and $\alpha = 0.5$. It makes the trip twice, updating A first and then B each time. What is the Q-value of driving forward from A after the second trip?

   <details><summary>Answer</summary>

   1. On trip 1, A stays 0 and B becomes $0 + 0.5 \times (8 - 0) = 4$. On trip 2, A becomes $0 + 0.5 \times (0 + 0.5 \times 4 - 0) = 1$.

   </details>

## Before moving on
<!-- bite: cbbc859d-6734-40e7-9a64-70f0d3fd7de0 -->

In reinforcement learning one agent learns on its own. **Next:** [[machine-learning/11-other-architectures/04-self-organising-systems-1|Self-Organising Systems 1]], where order appears from many simple parts reacting to their neighbours, with no one in charge.

## Related
<!-- bite: 948d0f92-c99a-42ab-8a40-19263508de5e -->
- [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning]] — where RL sits among the paradigms
- [[ai-engineering/02-how-llms-work/index|How LLMs Work]] — RLHF's role in instruction-tuning
- [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|Optimization]] — policy gradients are gradient ascent on reward
- [[machine-learning/11-other-architectures/04-self-organising-systems-1|Self-Organising Systems 1]] — next in this section: order that emerges from many simple parts, with no boss

## About this lesson
<!-- bite: 4b053945-2b78-4fa3-b8a8-5e8f43547aa3 -->

**Level:** reference. **Covers:** from the roadmap.sh `machine-learning` roadmap. A fundamentally different learning paradigm — and the one behind the RLHF that makes LLMs usable.

Five worked examples (discounted return, a Q-learning update, ε-greedy, and a street learned over several trips) and calculation questions were added; their numbers are asserted by `scripts/diagrams/ml_other_examples.py`.
