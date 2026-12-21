---
id: fbcc1eff-5ab0-4fb8-9f2c-7beddd2a0017
---

# Choosing What to Build Next

**Choosing what to build next means picking your own first projects, so you practise the decisions a tutorial makes for you.**

## What comes after the concepts
<!-- bite: 102a5080-72b6-455a-bb2c-bade19e8ebdc -->

Why does building still feel impossible once you know the concepts?

You've reached the end of the concepts. Variables, control flow, collections, functions, recursion, debugging, planning. **Every mainstream language is now a matter of syntax and libraries rather than new ideas.**

And you will still, most likely, feel unable to build anything. That feeling is accurate, and it's not a knowledge problem.

## Why finishing a course doesn't make you a programmer
<!-- bite: 51133cfc-b428-4168-a87a-23d749d9e9b7 -->

**Reading about programming and doing it exercise different skills entirely.** Following a tutorial, every decision has been made for you — what to build, how to structure it, which library, what to do when it breaks. Take those away and there's nothing to fall back on, because none of them were practised.

This produces **tutorial hell**: completing course after course, understanding every line, and freezing in front of an empty file. The exit is not another course. **It is building something nobody told you how to build**, which will be uncomfortable, and the discomfort is the mechanism.

The vault has a name for this: [[PRIMETECHIE|reading is not a rank]].

## Pick a language and commit for a while
<!-- bite: ecae5995-21d8-4dce-ada4-a9a6b79c3575 -->

You've probably already chosen → [[programming-fundamentals/02-languages-and-the-translation-problem|note 02]]. If not: **Python** unless you have a specific reason otherwise.

**Then stay there for a few months.** Switching languages at every friction point feels like progress and is avoidance — the difficulty is almost never the language. The concepts transfer; the fluency doesn't, and fluency is what you're building.

## Build something small and finish it
<!-- bite: 671adee9-874c-4940-8c6f-5bca74562fe4 -->

**Finished is the operative word.** Ten abandoned half-projects teach less than one complete small one, because everything hard about software lives in the last 20%: the edge cases, the errors, the awkward inputs, making it usable by someone who isn't you.

Good first projects share three properties: **you can describe them in one sentence**, **you'd actually use them**, and **you can finish in a few days.**

- A command-line to-do list that saves to a file
- A script that renames or organises files in a folder by rule
- A number-guessing game with input validation and a score
- A tool that reads a CSV and prints a summary
- A password generator with configurable rules
- A script that fetches something from an API and formats it

**Then extend the one you built.** Add persistence. Add error handling for every bad input you can think of. Add tests. Give it a config file. **Extending an existing project teaches you more than starting a new one**, because you're forced to read and modify code — which is the actual job → [[software-engineering/01-what-software-engineering-is|where the time goes]].

When you want bigger, the vault has two lists: [[project-ideas|project ideas]] across every domain, and [[build-your-own-shit/index|build your own shit]] for when you want to build the tools themselves.

## Practise deliberately, but don't mistake it for building
<!-- bite: 2021b4e9-8c7f-4cde-a366-05c69c7fe0d5 -->

Sites with small, self-contained problems — Exercism, Codewars, LeetCode, Advent of Code — are genuinely useful for fluency: loops, string handling, collections, thinking in code without looking things up.

**Two honest limits.** They're all *given a specification, produce an answer* — no design decisions, no structure, no naming, no maintenance, which is most of real work. And **LeetCode specifically is interview preparation**, a distinct skill from building software, and starting it now is premature. The vault's position on this is in [[dsa/index|DSA]] and [[INTERVIEW|the interview index]].

**Roughly 20% exercises, 80% projects** is a reasonable split at this stage. The reverse is a way of feeling productive while avoiding the hard thing.

## Learn the surrounding tools now, not later
<!-- bite: b542be00-309c-4943-95de-8cdadb091baa -->

Concepts aren't the whole of programming. Three things are worth starting immediately, while your projects are small enough that mistakes are cheap:

**[[git/index|Git]].** Start on your first project, not your fifth. Learning version control on a codebase you care about is significantly worse.

**The [[devops/01-linux/index|command line]].** Every tool, server and CI system assumes it → [[programming-fundamentals/03-where-code-gets-written|note 03]].

**Reading other people's code.** Deeply uncomfortable and enormously effective. Pick a small library you use, open the source, and work out how one function does its job. You will be surprised how ordinary it is — and that demystification is itself the lesson.

## Use AI without letting it do the learning
<!-- bite: 33c577fb-39d4-48be-a231-69d5f2cf860b -->

You'll be using an LLM. Two ways to do it, and they lead to different places.

**Corrosive:** *"write me a program that does X"*, paste, move on. It works, you learned nothing, and you cannot debug or extend it — because you never built the model of *why* it's shaped that way.

**Useful:** write it yourself, get stuck, then ask *"why is this returning None?"*, *"what's the idiomatic way to do this in Python?"*, *"review this function — what have I missed?"* Ask it to explain, to quiz you, to critique your attempt.

**The test is simple: can you explain every line you're about to keep?** If not, you have a dependency rather than a skill. → [[using-ai/index|using AI]], especially [[using-ai/06-verifying-what-it-tells-you|verifying what it tells you]].

This vault's own position is that AI is best used as a [[learning/06-ai-as-sparring-partner|sparring partner]] — hints and questions rather than answers.

## Where to go from here
<!-- bite: 40bd463d-6099-4ef0-8eb9-66172d366561 -->

Once you can build small things unaided, the vault opens up:

| Interest | Start at |
|---|---|
| **Any direction at all** | [[PRIMETECHIE\|the Primetechie path]] — a tiered progression through everything |
| A specific language, properly | [[languages/index\|languages/]] |
| Web servers, APIs, databases | [[backend/index\|backend]] |
| Browsers, interfaces | [[frontend/index\|frontend]] · [[frontend/index\|frontend concepts]] |
| Efficiency, interviews | [[dsa/index\|DSA]] |
| Data, models | [[machine-learning/index\|AI & ML]] |
| Servers, deployment, cloud | [[devops/index\|devops]] |
| How the machine works | [[os/index\|OS]] · [[computer-architecture/index\|architecture]] |
| Breaking things, defensively | [[cybersecurity/index\|cybersecurity]] |

**And [[learning/index|how I learn]]** for the method behind all of it — the reading list is not the point; the reps are.

## The three things worth carrying
<!-- bite: 02adc96b-4850-4cb1-8076-9d71fb16f8c7 -->

**Confusion is the normal working state.** Everyone doing this is confused most of the time; experienced programmers are just used to it and have better tactics for getting unstuck. It never becomes "obvious" — you just get faster at the loop.

**You cannot read your way to competence.** Reading gives you vocabulary and the ability to recognise things. Building gives you the judgement. Both are needed; only one is comfortable, which is why most people do only one.

**Finish things.** It's the single highest-return habit at this stage, and it's the one almost nobody does.

## Check your understanding
<!-- bite: d7e3f211-00fd-42ca-8b7b-0f25e902bc2b -->

Try each one before you open the answer.

1. <!-- q: mcq id="52ff78e4" -->
   Someone has finished five programming courses, understood every line, and freezes in front of an empty file. What will help most?

   - [ ] A sixth, more advanced course
   - [ ] Switching to an easier language
   - [x] Building a small project nobody told them how to build, and finishing it
   - [ ] Starting LeetCode

   <details><summary>Answer</summary>

   Building something unguided. Tutorials make every decision for you, so those decisions never get practised. The discomfort of deciding for yourself is how the skill grows.

   </details>

2. <!-- q: mcq id="37a72181" -->
   Which of these make a good first project? Choose all that apply.

   - [x] A command-line to-do list that saves to a file
   - [x] A script that reads a CSV and prints a summary
   - [ ] A full social network with chat and video
   - [ ] Your own programming language

   <details><summary>Answer</summary>

   The to-do list and the CSV summary. A good first project can be described in one sentence, is something you'd use, and can be finished in a few days. The other two are months of work.

   </details>

3. <!-- q: gap id="6ae6efda" answers="20;80" -->
   At this stage, a reasonable split of practice time is about ___% small exercises and ___% projects.

   <details><summary>Answer</summary>

   20% exercises, 80% projects. Exercises build fluency but involve no design, structure or maintenance, which is most of real work.

   </details>

4. <!-- q: open id="998701a7" -->
   Why does extending a project you've already built teach more than starting a new one?

   <details><summary>Answer</summary>

   Adding persistence, error handling, tests or a config file forces you to read and change existing code, which is most of the real job. Everything hard about software also lives in the last 20%: the edge cases, the errors, the awkward inputs. A new project lets you skip that part again.

   </details>

5. <!-- q: open id="be7efed8" -->
   Give one corrosive way and one useful way to use an AI assistant while you're learning, and the test that tells them apart.

   <details><summary>Answer</summary>

   Corrosive: "write me a program that does X", paste it and move on. It works, but you can't debug or extend it.

   Useful: write it yourself, then ask "why is this returning None?" or "review this function, what have I missed?", or ask it to quiz you.

   The test: can you explain every line you're about to keep? If not, you have a dependency, not a skill.

   </details>

## Related
<!-- bite: 331320ed-663b-4a10-bc76-72d7f0fbab6b -->
- [[project-ideas|project ideas]] — the vault's build list, tiered
- [[build-your-own-shit/index|build your own shit]] — where reading stops
- [[PRIMETECHIE|the Primetechie path]] — an order to do all of this in
- [[learning/index|how I learn]] — the method
- [[software-engineering/index|software engineering]] — what this becomes professionally

## About this lesson
<!-- bite: 7026f47b-cf22-4f35-a909-38cc8f9840eb -->

**Level:** Beginner. **Covers:** The gap between "I know the concepts" and "I can build things", and the honest way across it.

*Source: [reference] — from the freeCodeCamp Introduction to Programming course (closing segments), extended with this vault's own position on tutorial hell and AI-assisted learning.*
