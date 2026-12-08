---
id: 329e741c-9ab2-4263-bd95-f857551891b5
kind: interview-bank
---

# AI Engineering Interview Questions: Building with LLMs

These questions check whether you treat an LLM system as software with an unreliable part inside it, or as a demo. They cover how a model produces text, how to give it your data (RAG, vector search, fine-tuning), how tools and agents work, and what it takes to ship: evals, prompt injection, cost and launch.

## How models work

### How an LLM generates text
<!-- q: interview id="62774640" level="intermediate" hot="2" -->

How does a transformer LLM actually generate text?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Text is split into tokens (pieces of words), and each token becomes an embedding with its position added.
- The embeddings pass through a stack of transformer blocks, each with self-attention (every token looks at the tokens before it, through learned query, key and value weights) and a feed-forward network.
- The output is a probability for every token in the vocabulary as the *next* token; one is sampled, appended, and the loop runs again.
- Because it is one token at a time, generation is sequential, so latency grows with output length. That is why time-to-first-token and tokens-per-second are measured separately.
- Attention costs grow with the square of the sequence length, which is why long context is expensive and the KV cache matters so much.
- The model predicts a plausible continuation, not a true statement, so hallucination is what the objective produces, and systems must be designed around it.

**Follow-up:** What do temperature and top-p do, and is temperature 0 deterministic?

**Detail worth adding:** Temperature flattens or sharpens the probability distribution before sampling; top-p (nucleus) samples only from the smallest set of tokens covering p of the probability. Temperature 0 is *not* deterministic in practice on hosted models: batching and floating-point maths on GPUs mean the same input can give different output. Knowing that saves you from writing tests that flake.

**Revise:** [[ai-engineering/02-how-llms-work/index|How LLMs Work]].

</details>

## Giving the model your data

### RAG and where it fails
<!-- q: interview id="38f48e14" level="intermediate" hot="2" -->

Explain RAG. Where does it usually fail?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- RAG splits documents into chunks, embeds them, and stores them in a vector index; at query time it embeds the question, retrieves the nearest chunks, and puts them in the prompt.
- It grounds answers in your data without retraining and gives citations, which is often the real business need.
- Most failures are retrieval, not generation: if the right chunk isn't retrieved, no model can save you, so measure retrieval (recall@k) separately from answer quality.
- Fixed-size chunking cuts tables and sentences apart; structure-aware chunks, overlap, and the document title in each chunk help.
- Pure semantic search misses exact terms like error codes and names, so hybrid search (BM25 keyword search plus vectors, merged with reciprocal rank fusion) is close to a default.
- Nothing handles "the answer isn't here" unless you instruct and test for "I don't know"; otherwise the model makes something up from irrelevant chunks.

**Follow-up:** Retrieval brings back 50 chunks but the right one keeps landing at position 30. What do you add?

**Detail worth adding:** A reranker. Embedding similarity is a cheap approximation; a cross-encoder reranker reads the question and each candidate chunk together and reorders the top ~50, which sharply improves precision in the top 5 you actually send. And build the eval set (question and expected-answer pairs) before the pipeline, so every change like this is measured, not guessed. This is exactly the [[project-ideas|RAG-over-this-vault]] project.

**Revise:** [[ai-engineering/06-rag-and-embeddings/index|RAG and embeddings]].

</details>

### Vector search trade-offs
<!-- q: interview id="85cc751a" level="intermediate" hot="1" -->

How does vector search work, and what are the trade-offs?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Text is turned into an embedding vector, and closeness is usually measured with cosine similarity.
- Exact nearest-neighbour search checks every vector, which is O(n), so production systems use approximate (ANN) indexes.
- HNSW builds a navigable graph: fast queries and high memory, and it is the common default.
- IVF clusters the vectors and searches only nearby clusters: lower memory, but it needs a training step.
- ANN trades recall for speed through a tunable setting (`ef_search` in HNSW), and a lot of "RAG isn't finding the right thing" is an untuned recall setting.

**Follow-up:** You already run Postgres. Do you need a dedicated vector database?

**Detail worth adding:** Usually not: pgvector is enough for most products, and a separate vector database is often premature infrastructure. The real things to check are filtering and size. Metadata filters plus an ANN index can behave badly unless the store supports filtering properly (filtering before the search vs after gives different results), and embedding dimensions drive memory and speed; Matryoshka embeddings let you shorten vectors to trade quality for cost. See [[databases/interview/01-sql-modelling-and-internals|the databases bank]].

**Revise:** [[ai-engineering/06-rag-and-embeddings/index|RAG and embeddings]].

</details>

### Fine-tuning vs prompting vs RAG
<!-- q: interview id="5a2fe11f" level="intermediate" hot="2" -->

When do you fine-tune instead of prompting or using RAG?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Try them in order: prompting, then RAG, then fine-tuning, because each step costs more and is slower to change.
- Prompting is for changing behaviour: it is free, instant and easy to iterate.
- RAG is for knowledge the model lacks: you update it by adding documents, with no retraining, and it gives citations.
- Fine-tuning is for form, not facts: a fixed output format, a tone, a domain's way of writing, or distilling a big model's behaviour into a smaller, cheaper one.
- Fine-tuning is a bad way to add knowledge: it is expensive, goes stale, can't cite sources, and can damage general ability. "Fine-tune it on our docs" is the most common wrong instinct in the field.

**Follow-up:** Fine-tuning a whole model sounds expensive. How do teams make it affordable?

**Detail worth adding:** LoRA and QLoRA. Instead of updating all the weights, you train small low-rank adapter matrices added to the frozen model (QLoRA also stores the base model in 4-bit). That fits a useful fine-tune on one GPU, and you can keep one small adapter per task and swap them on the same base model.

**Revise:** [[ai-engineering/15-fine-tuning-applied|Fine-Tuning (Applied)]].

</details>

## Tools and agents

### What MCP is for
<!-- q: interview id="ba4cafd9" level="intermediate" hot="1" -->

What is MCP and why does it exist?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The Model Context Protocol is an open standard for connecting models to tools and data, as a client and server.
- A server exposes tools (functions the model can call), resources (data it can read) and prompts (templates).
- Any host that speaks MCP can use any MCP server, with no custom integration.
- It exists to solve the N×M problem: without a standard, every host needs its own integration with every tool; with one, a tool is written once and works everywhere, like USB-C.

**Follow-up:** Have you used or built one?

**Detail worth adding:** Say what you've actually done: the MCP servers you use day to day, and better, one you built, because building one closes the loop and shows you understand the server side (tool descriptions, input schemas, what the tool returns). Building one is a 🟡 project in [[project-ideas|project ideas]].

**Revise:** [[ai-engineering/07-tools-and-mcp/index|Tools and MCP]].

</details>

### Why agents are hard
<!-- q: interview id="4dae387a" level="advanced" hot="2" -->

What makes an agent different from a chatbot, and why are agents hard to get right?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- An agent runs a loop: decide, call a tool, look at the result, decide again, until the goal is met. A chatbot replies; an agent acts over many steps, with state.
- Errors compound: 95% reliability per step over 10 steps is about 60% end to end, so long runs are unreliable by arithmetic, not by bad prompting.
- Agents get stuck repeating the same failing call, so they need step budgets and loop detection.
- Failure is often silent: the agent confidently reports success it didn't achieve, which is worse than an exception.
- Cost and latency have no ceiling unless you set limits.
- Tool design matters most: descriptions, parameter names and error messages are the interface the model reasons over, so write them for a reader.

**Follow-up:** So how do you engineer one to be reliable?

**Detail worth adding:** Shrink the space it can wander in. Fewer, better tools; explicit step limits; check outputs structurally; checkpoint so one failure doesn't restart everything; and a human in the loop for anything irreversible. Use plain deterministic code wherever you can afford to, and model judgement only where you can't.

**Revise:** [[ai-engineering/08-agents/index|Agents]].

</details>

### Prompt injection
<!-- q: interview id="912de5ab" level="advanced" hot="2" -->

What is prompt injection, and can you fully prevent it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Instructions and data share one channel, the context window, so attacker-controlled text the model reads (a web page, email, document or tool result) can carry instructions it follows.
- Direct injection is a user attacking their own session; indirect injection, where content the *system* fetches carries the payload, is far more dangerous because the attacker never touches your interface.
- An agent with tools that follows an injected instruction becomes a confused deputy: it has your credentials and pursues their goal.
- No, you can't fully prevent it. It is the same class of bug as [[cybersecurity/interview/01-appsec-crypto-and-defence|SQL injection]] (data treated as code), but SQL has parameterised queries because it has a grammar; natural language has no such separation.
- So you design for a successful injection to be survivable, not impossible.

**Follow-up:** Concretely, what mitigations would you put in place?

**Detail worth adding:** Architectural ones, not prompt wording. Least privilege (the agent's tools have the user's permissions and no more); human confirmation for irreversible or outbound actions, the single most effective control; treat all model output as untrusted (never `eval` it or pass it unchecked to a shell or SQL); keep privileged planning apart from reading untrusted content (dual-LLM pattern); constrain output structurally, since a model that can only return a value from an enum can't return an attack; and log and watch tool calls.

**Revise:** [[ai-engineering/10-safety-and-production/index|Safety and production]].

</details>

## Shipping to production

### Evaluating an LLM feature
<!-- q: interview id="343829f3" level="advanced" hot="2" -->

How do you evaluate an LLM feature?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Build the eval set first, from real or realistic inputs; even 50 examples is far better than none.
- Match the method to the task: exact match or schema validation where there is a right answer, LLM-as-judge for open-ended output, human review for the tail.
- Test failure modes on purpose: adversarial inputs, out-of-scope questions, prompt injection and ambiguity, not just the happy path.
- Run the evals in CI, because changing a prompt is a code change and needs the same gate.
- Measure cost and latency alongside quality, since they trade against each other.

**Follow-up:** You use an LLM as the judge. How do you know the judge is right?

**Detail worth adding:** Give it a written rubric and validate it against human labels on a sample: check how often it agrees with people before you trust its scores. An unvalidated judge is just a second unmeasured model. The line that lands: "an LLM feature without an eval set isn't an engineering artefact, it's a demo; with a probabilistic system you can't even tell whether your last change helped."

**Revise:** [[ai-engineering/12-evals/index|Evals]].

</details>

### Cost and latency
<!-- q: interview id="8f0171cc" level="intermediate" hot="1" -->

How do you control cost and latency in an LLM application?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Route by difficulty: most requests don't need the largest model, and a cheap model that falls back to a big one on low confidence can cut cost about tenfold with little quality loss.
- Use prompt caching when a long system prompt or document is reused across requests, and cache whole responses for repeated queries (semantic caching when exact match is too strict).
- Stream the output, because time-to-first-token is what users feel.
- Keep output short, since output tokens are generated one at a time and dominate latency; "be concise" is a performance fix.
- Batch offline work, set token limits, and watch spend per feature, because an unbounded agent loop is an unbounded bill.

**Follow-up:** Model A costs half as much per call as model B. Is A cheaper?

**Detail worth adding:** Not necessarily. Measure cost per *successful task*, not cost per call. If the cheaper model needs three retries, or fails more often so a human has to redo the work, it costs more, and per-call pricing hides that completely.

**Revise:** [[ai-engineering/14-cost-caching-and-latency/index|Cost, caching and latency]].

</details>

### Advice before launch
<!-- q: interview id="efbc85cd" level="intermediate" hot="1" -->

What would you tell a team about to put an LLM feature in front of users?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Decide before launch what happens when it's wrong, because it will be: whether a mistake is embarrassing, expensive or dangerous sets how much guarding it needs.
- Never let it take an irreversible action unsupervised.
- Show sources where you can, which turns "trust me" into "check me".
- Make it easy to report a bad answer, so the eval set grows itself.
- Set expectations in the UI: users forgive a system that says it might be wrong, not one that was confidently wrong.
- Log everything you're allowed to, and have a kill switch (a feature flag that turns it off without a deploy).

**Follow-up:** Sum up your whole stance in one sentence.

**Detail worth adding:** "Treat it as an unreliable component inside a reliable system, not as a reliable component." Everything above follows from that: guards for when it's wrong, sources so people can check it, logs because you can't debug a probabilistic system from a bug report alone, and a switch to turn it off.

**Revise:** [[ai-engineering/10-safety-and-production/index|Safety and production]].

</details>
