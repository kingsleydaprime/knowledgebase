---
id: 4eed1307-5e17-4ea9-8097-59cdf63dfb61
---

# Introduction to AI Engineering

**AI engineering is building apps on top of AI models that someone else has already trained, and making the result dependable enough to ship.**

## Before you start
<!-- bite: aea01d82-e163-4360-853b-6bac3809df0c -->

[[ai-engineering/01-the-ai-engineer-role|Lesson 01]] assumes you can build and test an ordinary web feature end to end, and say in one sentence what a trained model is. [[machine-learning/01-foundations-of-ml/02-what-is-a-model|What Is a Model]] explains that idea from the training side. If you have never seriously used an AI chatbot, [[using-ai/index|Using AI]] is the gentler start; this subject teaches building with models, not chatting with one.

Before [[ai-engineering/01-the-ai-engineer-role|lesson 01]], have one plausible AI feature in mind from your project: a helper, a document search, a drafting aid. You do not need to design it here.

By the end of this lesson you can:

- say in your own words what AI engineering is for;
- say how it differs from training models and analysing data;
- name the route in its three parts;
- say what you will have built, and what to have ready before [[ai-engineering/01-the-ai-engineer-role|lesson 01]].

## What building on existing models is
<!-- bite: 079379bb-a288-4ed9-8c8f-7accbdc56e02 -->

The subject exists because training a capable model is no longer the first step for most features. You call a model someone else trained, give it the right instructions and information, let it use tools where safe, and check that answers are good enough to ship. The hard part moved to building dependably around a model you do not control: one that can vary answers, make mistakes and charge for every use.

That boundary separates three neighbours. Data science asks what the data tells us and usually produces an answer. Machine learning trains models and runs them as software. AI engineering builds a product on models others trained. The deliverable here is an app feature that uses existing models.

So the engineering questions become product questions: which model is enough, what cheaper option it must beat, what information it may see, how output is checked, what it costs at volume, and what happens when a call is slow or wrong. The route is organised around those questions, not around training algorithms.

## Think of it like this
<!-- bite: 1998e14d-a2bc-496f-82c6-88ab1c3a4007 -->

Think of hiring a brilliant specialist translator for a busy office. The translator is fast and fluent; your job is not to become the translator. You brief them clearly, hand them the right documents, decide which jobs they should touch, check work where errors would hurt, and keep private papers private.

Building with a pre-trained model is close. The model supplies capability you did not train. You supply instructions, documents, tools, checks and the product around it.

The analogy stops at trust. A good translator signals uncertainty and asks when a brief is unclear. A model may answer differently next time, follow an instruction hidden in text you pass it, or sound certain when wrong. Most of this subject is office discipline around that risk: briefs, sources, tools, tests, cost limits and guardrails.

## What you'll learn in this subject
<!-- bite: 98270c87-8441-451e-9049-88a386af24a0 -->

The subject has three parts. Part I is the core path to an AI feature end to end. Part II separates a shipped product from a demo. Part III is the reps. Some lessons live in section folders, partly with companion pages in other languages and lab material beside the main lesson; follow the order below.

**Part I — Building:** **The AI Engineer Role**, **How LLMs Work**, **The Model Landscape**, **Calling Models**, **Prompt Engineering**, **RAG & Embeddings**, **Tools & MCP**, **Agents**, **Multimodal AI**, **Safety & Production** — from deciding whether a model is needed, through prompting, retrieval, tools and agents, to production checks.

**Part II — Depth & Production:** **Structured Output**, **Evals**, **Reliability & Plumbing**, **Cost, Caching & Latency**, **Fine-Tuning (Applied)**, **Local & Open Models**, **Voice & Realtime** — dependable output, measuring quality, and controlling cost, speed and failure.

**Part III — Reps:** **Lab Setup**, **Practice Exercises**, **Solutions** — an environment, fifteen exercises, and answers.

By the end you will have the knowledge and practice for building an AI feature on pre-trained models: choosing when a model is worth it, calling it well, grounding it in your material, giving it tools safely, evaluating it, and running it as a product rather than a demo.

## Check your understanding
<!-- bite: ff43c9bb-2165-459d-9be2-18a8298518d4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5ca0c7ab" -->
   What is the main thing an AI engineer builds on, in this subject?
   - [x] Pre-trained models built and trained by someone else
   - [ ] A model trained from scratch for every app feature
   - [ ] A warehouse of company data with no model at all
   - [ ] A report answering one statistical question

   <details><summary>Answer</summary>

   Pre-trained models. The engineering is around the model: instructions, information, tools, checks, cost and safety. Training a model yourself is the neighbouring machine-learning job.

   </details>

2. <!-- q: open id="2a8e40d7" -->
   In your own words, why does building around a model you do not control need so much checking?

   <details><summary>Answer</summary>

   Model answer: the model can vary its answer, be confidently wrong, follow hidden instructions in supplied text, and fail or slow down as a network call. The product therefore needs briefs, grounded sources, tests and limits around it.

   </details>

3. <!-- q: gap id="0c3bfcc4" answers="pre-trained|pretrained" -->
   An AI engineer builds products on top of ___ models rather than training new ones for every feature.

   <details><summary>Answer</summary>

   Pre-trained. Someone else did the training; this subject is about using those models well inside an app.

   </details>

## Before moving on
<!-- bite: f82458a1-fcc4-44c6-9965-76c4768f92fb -->

This subject is about shipping app features on pre-trained models: choosing the cheapest sufficient model, briefing and grounding it, giving it safe tools, evaluating answers, and controlling cost, speed and failure.

**Done when** you can summarise in your own words what AI engineering is, name the three parts of the route, and say what you will have built. Have ready before [[ai-engineering/01-the-ai-engineer-role|lesson 01]]: ordinary web-building ability, a one-sentence sense of a trained model, and one candidate feature.

**Next:** [[ai-engineering/01-the-ai-engineer-role|The AI Engineer Role]] — what an AI engineer builds, and the decision every AI feature starts with.

## Related
<!-- bite: 72e81661-480c-4eaf-8d71-f5511e611ab2 -->

- [[ai-engineering/index|AI Engineering]] — the subject index, with the full reading order in three parts.
- [[ai-engineering/01-the-ai-engineer-role|The AI Engineer Role]] — [[ai-engineering/01-the-ai-engineer-role|lesson 01]], where the role and feature decision are taught properly.

## About this lesson
<!-- bite: d4d9a4db-433a-4d1f-a2c1-82a83f0f389b -->

**Level:** Beginner at the start. **Covers:** what this subject is about, its neighbours, and the route through building, depth and practice. **Sources:** the AI Engineering index and [[ai-engineering/01-the-ai-engineer-role|lesson 01]].
