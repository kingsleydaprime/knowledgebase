---
id: 095e7d62-5723-4ddb-902c-305f6fd87423
---

# AI Engineer

**An AI engineer builds products on top of AI models someone else trained, mostly the big language models (LLMs) like Claude, GPT and Gemini, and makes them work reliably inside a real product.**

## Before you start
<!-- bite: 364db2dd-de5d-484f-8b15-3ab0929a502b -->

You've read [[tech-careers/02-software-engineer|Software Engineer]] and [[tech-careers/08-machine-learning-engineer|Machine Learning Engineer]].

After this lesson you will be able to:

- describe an AI engineer's normal day, and how the job differs from a machine learning engineer's;
- say what the hiring numbers show about AI engineering;
- list the skills the job adds on top of software engineering, in order, with the vault's lessons for each;
- describe the project that proves you can do the job;
- say how Nigerians get into AI engineering.

## What an AI engineer is
<!-- bite: e419f65a-21eb-4f5e-837d-c28f98209024 -->

Every company now wants AI in its product, and AI engineers build it. Most were software engineers first. What do they add on top? A bank's support assistant that answers from the bank's own policies, checks your account and hands over to a human when it should: an AI engineer built that.

## What an AI engineer adds
<!-- bite: 82bc4d62-b024-4f6e-98d9-d50911e2d6e6 -->

![An AI engineer is a software engineer who adds language model skills: prompts, retrieval, tools, agents, evaluation and cost control](images/tc-ai-eng-mix.svg)

Most of the job is software engineering ([[tech-careers/02-software-engineer|lesson 02]]): APIs, data, tests, production. What's new is knowing how language models behave and how to make them dependable.

## Think of it like this
<!-- bite: 556ac9a3-0cd8-4b57-a01c-d3aa90c9cbd5 -->

Think of hiring a very clever new graduate who has read everything but knows nothing about *your* company. They answer confidently even when wrong, and they cost money for every word.

The AI engineer is the manager who gives them the right documents to read (retrieval), the right tools to use (tools and agents), clear instructions (prompts), checks their work every day (evals), and keeps the bill under control.

Where the picture stops working: a graduate learns from their mistakes. A model doesn't change between conversations unless you change what you give it.

## Terms used in this lesson
<!-- bite: c076924d-aa23-4d86-94fa-131a2cd42a3f -->

1. **LLM**: An LLM (large language model) is a model trained on huge amounts of text that can read and write language: Claude, GPT and Gemini are LLMs.
2. **Prompt**: A prompt is the instructions and context you send to a model with each request.
3. **RAG**: RAG (retrieval-augmented generation) means finding the relevant documents first and giving them to the model, so it answers from your data, not just memory.
4. **Agent**: An agent is a model that can call tools (search, a database, an API) step by step to finish a task.
5. **Eval**: An eval is a fixed set of test questions with known good answers, run every time you change something, to see whether the AI got better or worse.

## 1. A normal day
<!-- bite: c150caff-c5d2-4edf-8ed0-6c527eda2e6d -->

![One normal day for an AI engineer: stand-up, improving a support assistant, running the evaluation set, cutting cost and latency, reviewing failures with the product team](images/tc-ai-eng-day.svg)

1. **9:00, stand-up.**
2. **9:30, fix the support assistant**: it quotes the old transfer limit, because retrieval found an old policy.
3. **13:00, run the evals**: 300 real customer questions with known good answers. Did the fix help? Did it break anything else?
4. **14:00, cut cost and delay**: answers take six seconds and cost too much. Cache common answers, use a smaller model where it's good enough.
5. **15:30, review failures** with product: which answers should go to a human?

## 1. A normal day: what it tells you
<!-- bite: cb22a8a8-8e46-44c8-a279-3df6f7d3a373 -->

The model is bought, not built. The work is everything around it: **the right data in, checked answers out, at a cost and speed the business can live with.** That's engineering, which is why software engineers make the move most easily.

## 2. Where it's heading: number one
<!-- bite: d430d6f9-704a-431e-9758-19c469c71da7 -->

**LinkedIn** says **AI engineer** is the **#1 fastest-growing job in the US**, for the second year running (*Jobs on the Rise 2026*).

![Of the rise in US software postings from May 2025 to May 2026, 71% was senior roles and 37% had AI in the title (a job can be both)](images/tc-indeed-who.svg)

**Indeed Hiring Lab** ([[tech-careers/02-software-engineer|lesson 02]]) found that of the rise in US software adverts from May 2025 to May 2026, **37%** had "AI" in the title. The new software jobs are increasingly AI jobs.

## 2. Where it's heading: what that means
<!-- bite: 8497619d-5d9e-4ea5-a33b-ea4e8e95931b -->

**Who gets these jobs.** The same Indeed data shows 71% of the rise was senior roles. Companies want people who can already build production software, and then add AI skills. That's why most AI engineers were software engineers first.

**Why it's growing.** Building on ready-made models is much cheaper than training your own, so every company can do it, and every company now wants to. The hard part isn't calling the model; it's making it reliable, safe and affordable, and that takes engineering.

## 3. What you need to know
<!-- bite: 26265436-b24a-4a80-8b4d-af66bd2f1dee -->

![The route through the vault for AI engineering: software engineering first, then how LLMs work and calling them, prompts and RAG, tools and agents, evals and production, then fine-tuning and local models](images/tc-ai-eng-route.svg)

Learn them in the order the picture shows; the next part lists each one with its lesson.

## 3. What you need to know, in order
<!-- bite: 503b354f-2b77-4a61-a6a9-d9c822e24c79 -->

1. **Software engineering first**: [[tech-careers/02-software-engineer|lesson 02]]'s route, at least through [[backend/index|Backend]] and [[databases/index|Databases]].
2. [[ai-engineering/01-the-ai-engineer-role|The AI engineer role]], [[ai-engineering/02-how-llms-work/index|how LLMs work]], [[ai-engineering/03-the-model-landscape|the model landscape]], [[ai-engineering/04-calling-models/index|calling models]].
3. [[ai-engineering/05-prompt-engineering/index|Prompt engineering]], [[ai-engineering/11-structured-output/index|structured output]], [[ai-engineering/06-rag-and-embeddings/index|RAG and embeddings]].
4. [[ai-engineering/07-tools-and-mcp/index|Tools and MCP]] and [[ai-engineering/08-agents/index|agents]].
5. [[ai-engineering/12-evals/index|Evals]], [[ai-engineering/10-safety-and-production/index|safety]], [[ai-engineering/13-reliability-and-plumbing/index|reliability]], and [[ai-engineering/14-cost-caching-and-latency/index|cost and latency]].
6. When you need them: [[ai-engineering/15-fine-tuning-applied|fine-tuning]] and [[ai-engineering/16-local-and-open-models/index|local and open models]].

## 4. How people get in
<!-- bite: 1770d8a3-1b87-4fd7-8922-c60b22f32b70 -->

**Software engineer first** ([[tech-careers/02-software-engineer|lesson 02]]), then add the AI skills, usually inside your current job by building one AI feature well. This is the most common route by far. A master's isn't needed; this is the AI job most open to people without one.

**The proof project:** one AI feature inside a real application, live, that people use. It should:

1. answer from your own data with RAG, and show its sources;
2. use at least one tool (look something up, take an action);
3. have an eval set of at least 50 questions, with scores before and after each change;
4. handle failure: say "I don't know", or hand over to a human;
5. track cost and speed per request, with a write-up of one change that cut either.

## 4. How people get in: interviews
<!-- bite: 0632e716-cb8b-4a44-943d-d7fe2efd5055 -->

The vault's [[ai-engineering/projects|AI Engineering projects]] and [[ai-engineering/interview/index|AI Engineering interview prep]] give you builds and the questions interviews ask: "how would you stop it making things up?", "how do you know it got better?", "it's too slow and too expensive; what do you do?".

## 5. The Nigerian angle
<!-- bite: a5e1206e-f866-457d-a31c-b06cecf73ddb -->

**Local jobs**: banks, fintechs, telecoms and start-ups are adding AI support assistants, document readers and fraud tools. Many need people who can build on the big models rather than train their own, which is exactly this job.

**A local advantage**: models are weaker in Pidgin, Yoruba, Hausa and Igbo, and on Nigerian context (naira, local banks, local addresses). An engineer who can test and fix that has something foreign teams lack.

**Remote jobs**: AI engineering is one of the most remote-friendly jobs right now, and companies abroad hire on proof: a live project with evals.

**Cost matters here.** Model calls are paid in dollars. Building features that work with smaller, cheaper or local models ([[tech-careers/16-hardware-and-chip-engineer|lesson 16]] of AI Engineering) is a valuable skill for Nigerian companies.

We haven't found a reliable, recent source for Nigerian AI engineering salaries, so this lesson doesn't quote one.

## Common pitfalls
<!-- bite: 1ced68d5-876f-443a-910d-6f3a575a71bb -->

1. **Skipping software engineering.** AI engineering is software engineering plus. Without the base, the AI part has nothing to stand on.
2. **No evals.** "It looked good when I tried it" isn't evidence. Measure every change.
3. **Trusting the model.** It answers confidently when wrong. Check its work, show sources, and plan for failure.
4. **Ignoring the bill.** A feature that costs more than it earns gets switched off.

## Check your understanding
<!-- bite: 5f5bdb97-2f01-4435-9d40-8955ab9beb2a -->

1. <!-- q: mcq id="a96e5499" -->
   A company wants a support assistant built on Claude that answers from its own policy documents. Which job is this?

   - [ ] machine learning engineer: train a new language model
   - [x] AI engineer: build the feature on a ready-made model
   - [ ] data analyst: build a dashboard
   - [ ] data engineer only

   <details><summary>Answer</summary>

   AI engineer. The model is bought; the work is retrieval, prompts, tools, evals and cost around it. (A data engineer may help keep the documents clean.)

   </details>

2. <!-- q: mcq id="19d46936" -->
   An assistant keeps quoting last year's transfer limit. Which part most likely went wrong?

   - [ ] the model's training
   - [x] retrieval picked an old document
   - [ ] the GPU
   - [ ] the user's phone

   <details><summary>Answer</summary>

   Retrieval: it handed the model an old policy document, and the model answered from it. The fix is in the data and retrieval, not the model.

   </details>

## Check your understanding: more questions
<!-- bite: a5c059e0-19a6-42fd-84a8-32fedba182ee -->

1. <!-- q: exact id="70a2a7e7" answer="37" accept="37%" -->
   Indeed Hiring Lab looked at the rise in US software adverts from May 2025 to May 2026: 71% of it was senior roles and 37% had "AI" in the title. What percentage had "AI" in the title? (Type the number.)

   <details><summary>Answer</summary>

   37%.

   </details>

2. <!-- q: open id="57994aff" -->
   What is an eval set, and why does an AI engineer run it after every change?

   <details><summary>Answer</summary>

   A fixed set of test questions with known good answers. Running it after every change shows whether the AI got better or worse overall, instead of guessing from a few tries; a fix for one question can quietly break others.

   </details>

3. <!-- q: open id="a3139d9a" -->
   Why do software engineers move into AI engineering more easily than people from other backgrounds?

   <details><summary>Answer</summary>

   Most of the job is software engineering: APIs, data, tests, production, cost. The AI-specific skills (prompts, RAG, tools, evals) sit on top of that base.

   </details>

## Before moving on
<!-- bite: 97fc7120-8c0d-4455-8d87-f92879b7ef14 -->

You can describe an AI engineer's day, tell the job apart from a machine learning engineer's, explain the hiring numbers, list the route through the vault, and describe a proof project.

**Next:** [[tech-careers/10-ai-infrastructure-engineer|AI Infrastructure Engineer (MLOps)]]: keeping AI models running reliably, the DevOps of AI.

## About this lesson
<!-- bite: aca1cb9b-1c04-4518-9601-d120b10c2d90 -->

- **Level:** beginner. Part of [[tech-careers/index|Tech Careers]].
- **Sources:** LinkedIn, [*A New World of Work*](https://news.linkedin.com/2026/2026-Davos-Press-Release), 14 January 2026 ("AI Engineer remains the #1 U.S. role for the second year running"). Indeed Hiring Lab, [software development postings](https://www.hiringlab.org/?p=20708) (71% senior and 37% AI-titled shares of the rise, May 2025 to May 2026; see [[tech-careers/02-software-engineer|lesson 02]]). Checked 2026-12-09.
- **Not checked:** Nigerian salary figures; none quoted.
- **Pictures:** made by `scripts/diagrams/careers.py`; the normal day is an illustration, not survey data.
- **Written:** 2026-12-09. Reported, not lived.
