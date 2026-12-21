# AI Engineering

## What AI engineering is

**AI engineering is building apps on top of AI models that someone else has already trained, like Claude or GPT.**

You don't train the model. You call it from your code over an API, give it the right instructions and information, let it use tools, and check that its answers are good enough to ship. That covers prompting, retrieval, tools and agents, and it is the work behind real applied-AI products built with things like the AI SDK and MCP.

## Three subjects, three jobs

Data science, machine learning and AI engineering used to be one subject called "AI & ML". They are three jobs that share some basics, so each is its own subject now.

| Subject | The question it answers | What you produce | Do you train models? |
|---|---|---|---|
| [[data-science/index\|Data Science]] | "What does the data tell us?" | an answer or insight, often a report | sometimes, mostly simpler models |
| [[machine-learning/index\|Machine Learning]] | "How do we build a model and run it reliably in a real product?" | a trained model running as software | **yes** |
| [[ai-engineering/index\|AI Engineering]] | "How do we build a product on top of models others have trained?" | an app that uses models like Claude or GPT | **no**, you use existing ones |

## By the end you'll be able to

- explain how an LLM turns your prompt into a reply, and set the sampling knobs on purpose;
- call a model from code, stream its answer, and get structured output and tool calls back;
- write prompts that hold up, and give the model the right context;
- build a RAG pipeline over your own documents and tell a retrieval failure from a generation failure;
- give a model tools through function calling and MCP, and build a simple agent loop;
- build an eval set and use it to decide whether a change made things better;
- make a model call dependable with retries, timeouts, fallbacks, caching and cost limits;
- defend an app against prompt injection;
- decide when fine-tuning or running an open model on your own machine beats an API.

## Lessons

Lessons 00–10 are the core path: everything you need to build an AI feature end to end. Read them in order. Lessons 11–17 go deeper on what separates a demo from a shipped product, so dip into them as you need them. Lessons 18–20 are the practice.

### Part I — Building

0. [[ai-engineering/00-introduction|00 — Introduction to AI Engineering]]: what this subject is about, how building on trained models differs from training your own, the three-part route, and what to have ready before lesson 01.
1. [[ai-engineering/01-the-ai-engineer-role|01 — The AI Engineer Role]]: AI engineer versus ML engineer, building on trained models, and how to choose the right tool for a job.
2. [[ai-engineering/02-how-llms-work/index|02 — How LLMs Work]]: tokens, context windows, transformers and attention, generating one token at a time, and the sampling knobs (temperature, top-p, top-k, penalties) you set on every call.
3. [[ai-engineering/03-the-model-landscape|03 — The Model Landscape]]: kinds of models, the companies that provide them, open versus closed models, and the kinds of AI tools.
4. [[ai-engineering/04-calling-models/index|04 — Calling Models]]: provider APIs, the messages format, SDKs (streaming, structured output, tool calling), and keeping up with tools that change fast.
5. [[ai-engineering/05-prompt-engineering/index|05 — Prompt Engineering]]: system and user roles, zero-shot and few-shot prompts, chain of thought, structured output and giving the model the right context.
6. [[ai-engineering/06-rag-and-embeddings/index|06 — RAG and Embeddings]]: embeddings, searching by meaning, the RAG pipeline, vector databases, and when to use RAG instead of fine-tuning.
7. [[ai-engineering/07-tools-and-mcp/index|07 — Tools and MCP]]: function and tool calling, and the Model Context Protocol (servers, clients and hosts).
8. [[ai-engineering/08-agents/index|08 — Agents]]: the agent loop (ReAct), memory, several agents working together, frameworks, and watching what an agent does.
9. [[ai-engineering/09-multimodal/index|09 — Multimodal AI]]: images as input, image generation, speech to text, text to speech, and video.
10. [[ai-engineering/10-safety-and-production/index|10 — Safety and Production]]: prompt injection, guardrails, evals, cost and monitoring, which together turn a demo into a product people can use.

### Part II — Depth and production

11. [[ai-engineering/11-structured-output/index|11 — Structured Output]]: JSON mode and schema-constrained decoding, so an LLM call behaves like a dependable function.
12. [[ai-engineering/12-evals/index|12 — Evals]]: golden datasets, using an LLM as a judge (and its biases), tests before release versus signals from real users, and evaluating RAG and agents.
13. [[ai-engineering/13-reliability-and-plumbing/index|13 — Reliability and Plumbing]]: retries with backoff, timeouts, rate limits, fallbacks and AI gateways, so a flaky network call becomes dependable.
14. [[ai-engineering/14-cost-caching-and-latency/index|14 — Cost, Caching and Latency]]: sending easy requests to cheaper models, prompt caching, streaming so replies feel faster, and trimming tokens.
15. [[ai-engineering/15-fine-tuning-applied|15 — Fine-Tuning (Applied)]]: when fine-tuning is worth it (rarely), LoRA and other cheap methods, SFT versus DPO, and why the dataset is most of the work.
16. [[ai-engineering/16-local-and-open-models/index|16 — Local and Open Models]]: Ollama and vLLM, quantisation (GGUF, AWQ), and when running an open model yourself beats an API.
17. [[ai-engineering/17-voice-and-realtime|17 — Voice and Realtime]]: speech-to-text, LLM and text-to-speech pipelines versus models that take speech directly, and answering in under a second (streaming, turn-taking, interruptions).

### Part III — Practice

Reading these lessons won't make you an AI engineer; building will. So the practice lives here too.

18. [[ai-engineering/18-lab-setup|18 — Lab Setup]]: what the exercises assume: one API key with a spending cap, a cheap model, token usage printed on every call, and checking the SDK's docs for your version instead of your memory.
19. [[ai-engineering/19-practice-exercises|19 — Practice Exercises]]: fifteen exercises across the subject, each naming the lesson it practises and what "done" looks like. The four that matter most: build an eval set, build a RAG over your own notes, find out whether its failures come from retrieval or generation, and try prompt injection on it.
20. [[ai-engineering/20-practice-exercises-solutions|20 — Practice Exercises — Solutions]]: worked answers with code, and the reasoning behind each. Try the exercises first.

This follows the same lab, exercises and solutions pattern as [[cybersecurity/02-ethical-hacking/12-practice-exercises|ethical hacking]] and the [[devops/01-linux/15-rhcsa/15-practice-exercises|RHCSA lessons]].

## About this subject

- **Level:** beginner to advanced. Lessons 00–03 and 18 are for beginners; agents (08), safety (10), fine-tuning (15) and voice (17) are the hardest.
- **Before you start:** some programming, and ideally Using AI (listed under Related), which covers using LLMs as a user.
- **Sources:** the [roadmap.sh AI engineer roadmap](https://roadmap.sh/ai-engineer). Calling models and tools and MCP are based on real project work.

## Related
- [[using-ai/index|Using AI]] — using LLMs as a user, for non-programmers; lesson 01 assumes you know it
- [[machine-learning/index|Machine Learning]] · [[data-science/index|Data Science]] — the two sibling subjects
- [[ai-engineering/projects|Projects]] · [[ai-engineering/interview/index|Interview prep]]
- [[machine-learning/01-foundations-of-ml/02-what-is-a-model|What Is a Model]] and [[machine-learning/07-linear-algebra-calculus-and-optimisation/index|Machine Learning: Linear Algebra, Calculus and Optimisation]] — what a model is, and the light maths this subject needs
- [[ai-automation/index|AI automation]] — building with AI without code
