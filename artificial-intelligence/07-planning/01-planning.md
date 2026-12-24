---
id: 7fe1740b-a8fa-4e34-bba0-89e1fb6f321f
---

# Planning

**Planning means finding a list of actions that takes you from where things stand now to your goal.**

## Before you start
<!-- bite: e9804b41-af13-4a2f-90ca-291c82c57a71 -->

Read [[artificial-intelligence/02-uninformed-search/03-breadth-first-search|Breadth-First Search]] and [[artificial-intelligence/06-logic-and-knowledge/01-representing-knowledge|Representing Knowledge]] first. You need search over states and facts as sentences.

After this lesson you will be able to:

1. describe a planning problem as an initial state, a goal and STRIPS-style operators;
2. apply an operator by checking preconditions and updating the state;
3. trace a plan state by state, and validate a proposed plan step by step;
4. compare breadth-first and greedy search effort on the same planning problem, with counts.

## What planning is
<!-- bite: cb02fa54-b684-4abd-b282-3daeb69d2276 -->

A **planning problem** has three parts. An **initial state**: the facts true at the start. A **goal**: facts that must hold at the end (a partial state — other facts may hold whatever they like). And **operators**: actions described by their **preconditions** (facts that must hold to use them), their **add effects** (facts that become true) and their **delete effects** (facts that stop being true). This precondition/add/delete form is called STRIPS notation, after the Stanford Research Institute Problem Solver system that made it standard.

A **plan** is a sequence of operators that transforms the initial state into a goal state, every precondition holding when its turn comes. Finding one is search: states are nodes, operators are edges, and the planner is a search algorithm — breadth-first search was enough in §02, heuristics help as the space grows. What is new is not the searching; it is describing actions precisely enough that a plan can be *checked*, step by step, before anyone acts.

## Think of it like this
<!-- bite: 0ab1c5cd-c004-4fa8-b7cd-4121d036c5c0 -->

Think of following a recipe printed with checks: “only start the sauce once the pan is hot; doing this removes raw onion from the board and adds it, softened, to the pan”. A cook who skips a check discovers the mistake mid-step, ingredients everywhere. A planner checks every precondition on paper first, where mistakes cost eraser rubber.

**Where the analogy stops working.** A recipe assumes the kitchen behaves. A STRIPS operator assumes the world does too — actions always succeed, exactly as described, with no surprises between steps. Real execution disagrees often enough that §08 exists; inside this lesson, the world is the operator list, nothing more.

## Operators for the blocks world
<!-- bite: dc3d01c7-d00a-4c9c-b66e-fa2088404bdc -->

The running example stacks three blocks, a, b and c, with facts `On(x, y)`, `OnTable(x)`, `Clear(x)`, `Holding(x)` and `HandEmpty`. Four operator schemas, each groundable for any block names:

| Operator | Preconditions | Add effects | Delete effects |
|---|---|---|---|
| `pickup(x)` | `Clear(x)`, `HandEmpty` | `Holding(x)` | `Clear(x)`, `HandEmpty`, `OnTable(x)` |
| `putdown(x)` | `Holding(x)` | `OnTable(x)`, `Clear(x)`, `HandEmpty` | `Holding(x)` |
| `stack(x, y)` | `Holding(x)`, `Clear(y)` | `On(x, y)`, `Clear(x)`, `HandEmpty` | `Holding(x)`, `Clear(y)` |
| `unstack(x, y)` | `On(x, y)`, `Clear(x)`, `HandEmpty` | `Holding(x)`, `Clear(y)` | `On(x, y)`, `Clear(x)`, `HandEmpty` |

Applying an operator means one mechanical move: check every precondition in the current state; if any fails, the operator cannot be used here; otherwise delete its delete-effects and add its add-effects. The initial state for this lesson is `On(c,a)`, `OnTable(a)`, `OnTable(b)`, `Clear(b)`, `Clear(c)`, `HandEmpty` — c sits on a, b sits alone, and a is not clear. The goal is `On(a,b)` and `On(b,c)`: the tower reversed, c at the bottom.

## Worked example 1: applying one operator
<!-- bite: 2d9fd232-62ee-47eb-b20e-7d1b29dae618 -->

**What we know:** the initial state above. **What we want:** the state after `unstack(c,a)`.

Check preconditions: `On(c,a)` holds, `Clear(c)` holds, `HandEmpty` holds. Apply effects: delete `On(c,a)`, `Clear(c)` and `HandEmpty`; add `Holding(c)` and `Clear(a)`.

**Answer:** `Clear(a)`, `Clear(b)`, `Holding(c)`, `OnTable(a)`, `OnTable(b)` — c is in hand, and a is finally clear to move.

## Seeing example 1
<!-- bite: 608d4252-4d95-4de7-93ae-f0471d95c4f8 -->

The state before and after that one operator:

![Applying unstack(c, a) to the first blocks state: the preconditions hold with c on a and the hand empty, so after the step c is held, a is clear, and On(c, a) is gone.](../images/lg-plan-operator.svg)

## Worked example 2: searching for the whole plan
<!-- bite: fa001bbd-4251-4ade-ac9f-e67210d06a88 -->

**What we know:** the initial state and the goal `On(a,b)`, `On(b,c)`. **What we want:** a shortest operator sequence reaching it, found by breadth-first search over states.

Breadth-first search expands states level by level (operators tried in alphabetical order), recording each new state's parent operator. The goal first appears at depth 6. Reading the parents back gives the plan, and the states it passes through:

1. `unstack(c,a)` — c off a; a becomes clear.
2. `putdown(c)` — c on the table; hand empty.
3. `pickup(b)` — b is clear; take it.
4. `stack(b,c)` — b onto c; `On(b,c)` achieved.
5. `pickup(a)` — a is clear; take it.
6. `stack(a,b)` — a onto b; both goal facts hold.

**Answer: the six-operator plan above**, reaching `On(a,b)`, `On(b,c)` and `OnTable(c)` with the hand empty. Breadth-first search expanded 51 states to find it.

## Seeing example 2
<!-- bite: ccc51012-f749-46d8-b78f-edb56a655390 -->

Every state on the plan, operator by operator:

![A vertical chain of the seven states on the six-operator plan: unstack c from a, put c down, pick up b and stack it on c, pick up a and stack it on b, ending in the goal state with a on b on c.](../images/lg-plan-states.svg)

## Worked example 3: rejecting a bad plan
<!-- bite: ec95912b-1047-471d-8759-2c9c04f0bde0 -->

**What we know:** a proposed two-step plan: `pickup(b)`, then `stack(b,a)`. **What we want:** validate it against the initial state.

Step 1: `Clear(b)` and `HandEmpty` both hold — `pickup(b)` is legal; the hand now holds b. Step 2: `stack(b,a)` needs `Holding(b)` (true) and `Clear(a)` — but `Clear(a)` is false, because c still sits on a in this branch. The precondition fails.

**Answer: rejected at step 2.** No amount of later cleverness repairs a plan whose second step is impossible; validation is every step, in order.

## Seeing example 3
<!-- bite: eef24e72-f85c-4748-8146-d3594a55786e -->

The validation, step by step to the failure:

![Validating pickup(b) then stack(b, a): step 1 succeeds because b is clear and the hand is empty, step 2 fails because a is not clear while c sits on it, so the plan is rejected at step 2.](../images/lg-plan-validate.svg)

## Worked example 4: heuristics cut the search
<!-- bite: 81701c5d-35ab-4f2d-bc30-3da7934af7b7 -->

**What we know:** the same problem. **What we want:** the effort of a greedy variant against breadth-first search.

Greedy best-first search ranks states by the number of goal facts still missing (2 at the start, 0 at the goal). It expands **41 states** — ten fewer than breadth-first search's 51 — and returns the same six-operator plan. The heuristic here cannot mislead about length, it only orders the frontier; on larger problems the same steering is the difference between searching thousands of states and searching most of the space.

## Seeing example 4
<!-- bite: 87dff792-c1b1-4b55-83e0-5cbe72f58986 -->

The two expansion counts side by side:

![A bar chart of states expanded on the blocks problem: breadth-first search expands 51 states and greedy best-first search using missing goal facts expands 41, both returning the same six-operator plan.](../images/lg-plan-search.svg)

## Planning in Python
<!-- bite: e91b3dd6-84b2-4f1b-9dfd-ac81c86deeaf -->

The planner and validator of the worked examples, as one short program: operators generated for blocks a, b and c, breadth-first search recording parents, and step-by-step validation. Save it as `planner.py` and run `python3 planner.py`.

```python
INIT = frozenset({'On(c,a)', 'OnTable(a)', 'OnTable(b)',
                  'Clear(b)', 'Clear(c)', 'HandEmpty'})
GOAL = frozenset({'On(a,b)', 'On(b,c)'})
BLOCKS = ['a', 'b', 'c']

def all_ops():
    ops = []
    for x in BLOCKS:
        ops += [f'pickup({x})', f'putdown({x})']
    for x in BLOCKS:
        for y in BLOCKS:
            if y != x:
                ops.append(f'stack({x},{y})')
    for x in BLOCKS:
        for y in BLOCKS + ['table']:
            if y != x:
                ops.append(f'unstack({x},{y})')
    return sorted(ops)

def apply_op(state, op):
    name = op[:op.index('(')]
    args = op[op.index('(') + 1:-1].split(',')
    s = set(state)
    if name == 'pickup':
        (x,) = args
        if {f'Clear({x})', 'HandEmpty'} - s:
            return None
        s -= {f'Clear({x})', 'HandEmpty', f'OnTable({x})'}
        s.add(f'Holding({x})')
    elif name == 'putdown':
        (x,) = args
        if f'Holding({x})' not in s:
            return None
        s -= {f'Holding({x})'}
        s |= {f'OnTable({x})', f'Clear({x})', 'HandEmpty'}
    elif name == 'stack':
        x, y = args
        if {f'Holding({x})', f'Clear({y})'} - s:
            return None
        s -= {f'Holding({x})', f'Clear({y})'}
        s |= {f'On({x},{y})', f'Clear({x})', 'HandEmpty'}
    elif name == 'unstack':
        x, y = args
        if {f'On({x},{y})', f'Clear({x})', 'HandEmpty'} - s:
            return None
        s -= {f'On({x},{y})', f'Clear({x})', 'HandEmpty'}
        s |= {f'Holding({x})', f'Clear({y})'}
    return frozenset(s)

def bfs():
    from collections import deque
    parent = {INIT: None}
    q = deque([INIT])
    expanded = 0
    while q:
        state = q.popleft()
        expanded += 1
        if GOAL <= state:
            plan = []
            cur = state
            while parent[cur] is not None:
                prev, op = parent[cur]
                plan.append(op)
                cur = prev
            return plan[::-1], expanded
        for op in all_ops():
            nxt = apply_op(state, op)
            if nxt is not None and nxt not in parent:
                parent[nxt] = (state, op)
                q.append(nxt)
    return None, expanded

def validate(plan):
    state = INIT
    for i, op in enumerate(plan, 1):
        nxt = apply_op(state, op)
        if nxt is None:
            return False, i, state
        state = nxt
    return True, len(plan) + 1, state

plan, expanded = bfs()
print("plan:", ", ".join(plan))
print("expanded:", expanded)
ok, _, final = validate(plan)
print(f"valid: {ok}, goal reached: {GOAL <= final}")
bad_ok, bad_step, _ = validate(['pickup(b)', 'stack(b,a)'])
print("invalid plan rejected at step:", bad_step)
```

## Planning in Python: what it prints
<!-- bite: 99157575-9d17-4ecb-9f5a-c951c668fbf4 -->

Run it, and it prints:

```
plan: unstack(c,a), putdown(c), pickup(b), stack(b,c), pickup(a), stack(a,b)
expanded: 51
valid: True, goal reached: True
invalid plan rejected at step: 2
```

The plan is worked example 2's, found by the same breadth-first search; the last line is worked example 3's rejection at step 2. Change `GOAL` and rerun: the planner answers for the new goal without any other edits — try `On(a,c)` alone in the practice below.

## Terms used in this lesson
<!-- bite: 2876a498-5287-4222-9b77-51abe773ec19 -->

1. **Initial state**: This is the set of facts true before any operator runs.
2. **Goal**: This is a set of facts that must all hold in the final state; other facts are unrestricted.
3. **Operator**: This is an action schema with preconditions, add effects and delete effects, groundable to named objects.
4. **Precondition**: This is a fact that must hold for an operator application to be legal.
5. **Plan**: This is a sequence of ground operators transforming the initial state into a goal state, every step legal.
6. **Planner**: This is a search procedure over states that returns a plan, or reports none within its search.
7. **STRIPS form**: This is describing operators purely by precondition, add and delete lists over facts.

## Common pitfalls and traps
<!-- bite: e5daf374-cd81-454b-8dd1-d4c4ba45465a -->

- **Forgetting delete effects.** Stacking b on c without deleting `OnTable(b)` leaves b in two places at once; the state must lose facts as well as gain them.
- **Checking preconditions against the goal instead of the current state.** Legality is per step, in sequence — a fact true at the start may be gone by step 3.
- **Calling any sequence a plan.** A plan whose step 2 is impossible is not a plan; validation rejects the whole sequence.
- **Assuming the goal fixes every fact.** `On(a,b)` and `On(b,c)` say nothing about the hand or the table; goal states are partial.
- **Seeking the plan the search “should” find.** Breadth-first with alphabetical operators returns one shortest plan; other complete searches may return a different shortest one.

## Check your understanding
<!-- bite: 03cc843b-60bd-44da-8b1a-1e79d17079a1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9df7aa69" -->
   A plan is best defined as:

   - [ ] a set of facts true at the end
   - [x] a sequence of operators taking the initial state to a goal state, every step legal
   - [ ] the goal itself, written as operators
   - [ ] any order of operators that mentions the goal blocks

   <details><summary>Answer</summary>

   A legal sequence from initial to goal state. Set membership alone ignores whether the steps can actually be taken in order.

   </details>

2. <!-- q: exact id="c712a911" answer="6" -->
   The breadth-first plan for `On(a,b)` and `On(b,c)` from the lesson's initial state has how many operators?

   <details><summary>Answer</summary>

   6: unstack and put down c, stack b on c, then stack a on b — and breadth-first search confirms no shorter sequence exists.

   </details>

3. <!-- q: gap id="e08cfa43" answers="precondition|preconditions" -->
   For `stack(b,a)` to be legal, every ___ of the operator must hold in the current state.

   <details><summary>Answer</summary>

   Preconditions: `Holding(b)` and `Clear(a)` must both hold at that step.

   </details>

4. <!-- q: mcq id="a76040c5" -->
   The goal test for `On(a,b)` and `On(b,c)` succeeds in a state when:

   - [ ] every fact of the state is one of the two goal facts
   - [x] both goal facts are present, whatever else also holds
   - [ ] the state equals the initial state with those facts swapped
   - [ ] the hand is holding a

   <details><summary>Answer</summary>

   Both goal facts are present. Goals are partial states: extra facts such as `OnTable(c)` do not block success.

   </details>

5. <!-- q: open id="5ebac3d9" -->
   Name two assumptions STRIPS operators make about the world, and why each matters for real execution.

   <details><summary>Answer</summary>

   Actions always succeed exactly as described, and the state is fully known before planning. In reality actions fail, effects surprise, and facts are sensed imperfectly — which is why executed plans need monitoring and replanning, the subject of the next section.

   </details>

## Check your understanding: worked problems
<!-- bite: 829c68a5-ce39-487a-b56b-f03e9f5a8745 -->

The blocks world of this lesson is in force. Work each one before opening the answer.

1. <!-- q: exact id="1f038186" answer="OnTable(c)" accept="On(c,table)" -->
   After `unstack(c,a)` then `putdown(c)` from the initial state, which fact newly states where c rests?

   <details><summary>Answer</summary>

   `OnTable(c)`: putdown adds it, and deleting `Holding(c)` leaves the hand empty again.

   </details>

2. <!-- q: exact id="8fbc4cd1" answer="51" -->
   How many states did breadth-first search expand to find the lesson's six-operator plan?

   <details><summary>Answer</summary>

   51 states were taken off the frontier before the goal state was reached.

   </details>

3. <!-- q: exact id="e47bc629" answer="41" -->
   Greedy best-first search with the missing-goal-facts heuristic expands how many states on the same problem?

   <details><summary>Answer</summary>

   41 states, returning the same six-operator plan.

   </details>

4. <!-- q: mcq id="4c979010" -->
   `pickup(b)` then `stack(b,a)` is rejected because at step 2:

   - [ ] the hand is not empty
   - [x] `Clear(a)` is false — c is still on a
   - [ ] b is not held
   - [ ] the goal is already reached

   <details><summary>Answer</summary>

   `Clear(a)` fails: nothing removed c from a, so a cannot receive b. Step 1 was legal; step 2 is impossible.

   </details>

5. <!-- q: sketch id="a5ea98fe" -->
   Draw the state chain for just the first two operators of the plan — `unstack(c,a)` then `putdown(c)` — showing each state's facts and the operator between them.

   <details><summary>Answer</summary>

   ![Answer state chain: the initial state, then after unstack(c, a) the hand holds c and a is clear, then after putdown(c) all three blocks rest clear.](../images/lg-plan-sketch.svg)

   **What to check in your drawing**

   - Start state with `On(c,a)`, `OnTable(a)`, `OnTable(b)`, `Clear(b)`, `Clear(c)`, `HandEmpty`.
   - Middle state holding c, with `Clear(a)` added and `On(c,a)` gone.
   - Final state with `OnTable(c)` added and the hand empty again.
   - Operator names on the arrows between states.

   </details>

## Practice — independent task
<!-- bite: cff73c6a-f2a2-4b9b-acf4-3cb65f40eb7b -->

Change the goal, predict, then run:

1. On paper, find a plan for the single goal `On(a,c)` from the initial state.
2. In the planner code, replace `GOAL` with that one fact and run it. Compare plans and lengths.
3. Validate your paper plan with the `validate` function by printing its result.

**Done when** your paper plan validates, the planner's plan has the same length as yours (it may differ in detail only if equally short — check), and you can name the first step where your two plans diverge, if they do.

## Tradeoffs, limits and extensions
<!-- bite: 8a4188d1-8241-432d-a9d8-21fa131fa0a2 -->

STRIPS planning buys checkable plans at real costs. Grounding every operator over every object explodes the operator set as domains grow; breadth-first search over states explodes with it — the 51 expansions here become thousands with a fourth block. Greedy heuristics cut effort without guaranteeing shortest (or, with careless closed lists, any) plans. And the deepest limit is the model itself: deterministic effects, full observability, no time, no concurrency, no other agents moving the blocks. Planning under that uncertainty — sensing, monitoring, replanning — opens the next section.

## Before moving on
<!-- bite: 56f880cf-5e54-4349-8099-72a892158c91 -->

You're done when you can state a planning problem in STRIPS form, apply operators checking preconditions, trace a plan through its states, validate a proposed plan, and quote the search-effort counts for breadth-first against greedy search.

Recap: initial state plus goal facts plus precondition/add/delete operators define the problem. Breadth-first search over states found the six-operator tower reversal expanding 51 states; greedy search on missing goal facts expanded 41 for the same plan; validation rejects any plan with one illegal step. The planner in this lesson is the same search, runnable.

**Next:** [[artificial-intelligence/08-reasoning-under-uncertainty/01-reasoning-under-uncertainty|Reasoning Under Uncertainty]] asks what changes when facts and rules stop being simply true or false — degrees of belief instead of certainties.

## Related
<!-- bite: dfbc7c5a-8ad2-48b9-8382-234571a6d96e -->

- [[artificial-intelligence/06-logic-and-knowledge/08-implementing-expert-systems|Implementing Expert Systems]]: the previous lesson, deriving conclusions instead of actions.
- [[artificial-intelligence/02-uninformed-search/03-breadth-first-search|Breadth-First Search]]: the search underneath the planner.

## About this lesson
<!-- bite: c13295e2-b13d-4046-a68f-857be441820e -->

**Level:** intermediate. Lesson 1 of section 07 (planning). It covers planning problems as search in state space, STRIPS-style operators on the blocks world, applying and validating operators, breadth-first plan search, a greedy missing-goal-facts heuristic with asserted expansion counts, and a runnable Python planner and validator.

**Source:** planned from the SSG 524 (Automated Reasoning) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Every plan step, state, expansion count and quiz answer is computed and asserted by `scripts/diagrams/ai_logic.py`; the planner was extracted from this lesson and run, and its printed output matches the text.
