---
id: 4660e6f8-3126-4308-a5bb-dd2b7049be43
---

# Voice & Realtime

**A voice agent is a conversational AI you talk to out loud: it turns your speech into text, decides what to say, and speaks the answer back, fast enough to feel like a conversation.**

## What a voice agent is
<!-- bite: e978f313-4df1-406f-9f93-fc3b7e5509ee -->

What does it take to talk to an AI out loud? The building blocks from [[ai-engineering/09-multimodal/index|Multimodal AI]]: speech-to-text and text-to-speech. A voice agent chains them around a model, and the hard part is time, because a long pause feels broken.

## Two ways to build a voice agent
<!-- bite: 3c4ecf7a-af38-408e-aea9-a4634d6867e8 -->

### The pipeline (cascaded) approach
Chain the components you already know:

```text
mic audio → [STT] → text → [LLM] → text → [TTS] → speaker audio
```

- **STT (speech-to-text)** transcribes the user's speech ([[ai-engineering/09-multimodal/index|multimodal]]).
- **The LLM** does the thinking — and everything else in this track still applies: [[ai-engineering/05-prompt-engineering/index|prompting]], [[ai-engineering/07-tools-and-mcp/index|tools]], [[ai-engineering/06-rag-and-embeddings/index|RAG]], [[ai-engineering/08-agents/index|the agent loop]].
- **TTS (text-to-speech)** voices the reply.

**Pros:** you control and swap each stage independently, reuse your existing text-LLM stack (a voice agent is your chatbot with ears and a mouth), and can inspect the transcript at every hop. **Con:** latency stacks up across three sequential models, and you lose the *non-text* information in speech — tone, emotion, interruptions.

### The realtime / speech-native approach
A single **speech-to-speech** model takes audio in and emits audio out directly, without a text bottleneck in the middle. **Pros:** far lower latency, and it preserves prosody — tone, laughter, emphasis — because it never flattens the conversation to text. **Cons:** less transparent (harder to log/inspect/guardrail the intermediate), newer, and often more expensive. Use it when *natural, low-latency conversation* is the product; use the pipeline when *control and reuse of your text stack* matter more.

## Latency is the whole game
<!-- bite: c3996b4e-d830-422e-a6ba-546beb555938 -->

In text, a second of delay is fine. In voice, **humans expect a reply in well under a second** — the natural gap between conversational turns is short, and a two-second pause feels broken, like the system froze. This single constraint reshapes every choice:

- **Stream everything.** Don't wait for the full transcript, then the full LLM answer, then the full audio. **Stream STT** (transcribe as they speak), **stream the LLM** (start generating on partial input, emit tokens as they come — [[ai-engineering/04-calling-models/index|calling models]]), and **stream TTS** (start voicing the first sentence while the model is still writing the rest). Overlapping the stages is what gets you under the latency budget; running them sequentially never will.
- **Time-to-first-word** is the number users feel, not total response time. Optimize the *start* of the reply.
- **Favor faster models** for the LLM step ([[ai-engineering/14-cost-caching-and-latency/index|cost, caching & latency]]) — a voice turn can't afford a slow frontier model unless the task truly needs it. A cascade (fast model for simple turns, escalate for hard ones) fits voice especially well.

## The hard parts unique to voice
<!-- bite: 67af993e-6249-43fa-9800-0599a4515b7d -->

Beyond latency, conversation has mechanics that text doesn't:
- **Turn-taking / endpointing** — knowing when the user has *finished* speaking versus just paused mid-sentence. Cut them off too early and you interrupt; wait too long and the agent feels sluggish. This "voice activity detection + endpointing" is a genuinely hard sub-problem and a common source of a bad feel.
- **Barge-in (interruption)** — a real conversation lets you interrupt. The agent must detect the user starting to talk *while it's speaking*, **stop its own audio immediately**, and listen. Without barge-in, the agent talks over people and feels robotic.
- **Backchannel and pacing** — natural conversation has "mm-hm"s, brief acknowledgments, and pauses. Getting the rhythm right is much of what makes a voice agent feel human rather than like a menu.

## Everything else still applies — plus voice-specific safety
<!-- bite: aba506f9-0d74-4f52-ba10-9ef25b3ef4c6 -->

A voice agent is still an LLM app, so the whole track carries over: it needs [[ai-engineering/07-tools-and-mcp/index|tools]] to *do* things, [[ai-engineering/06-rag-and-embeddings/index|RAG]] to know your data, [[ai-engineering/12-evals/index|evals]] to measure quality, and [[ai-engineering/13-reliability-and-plumbing/index|reliability plumbing]] underneath. Safety ([[ai-engineering/10-safety-and-production/index|safety & production]]) gains extra edges in voice:
- **[[ai-engineering/10-safety-and-production/index|Prompt injection]] via spoken input** — the same attack surface as text, now arriving as transcribed speech; treat the transcript as untrusted.
- **Higher stakes on errors** — voice interactions often *do* things (place orders, change bookings) and there's no "re-read the message" — a wrong action executes on a mishearing. Confirm before consequential, hard-to-reverse actions, and keep a [[ai-engineering/08-agents/index|human in the loop]] for the risky ones.
- **STT errors compound** — a misheard word propagates through the whole pipeline; the LLM should tolerate imperfect transcripts and ask for clarification rather than confidently acting on a mishearing.

## Gotchas
<!-- bite: 0ce2915d-e450-496d-bae9-1bbe1d71ebf5 -->

- **Sequential (non-streaming) stages blow the latency budget.** STT-then-LLM-then-TTS run end-to-end is always too slow. Overlap them by streaming, or the agent feels broken.
- **No barge-in = talks over the user.** Interruption handling isn't a nice-to-have; without it the thing is unusable in real conversation.
- **Endpointing too eager or too patient.** Cutting users off mid-thought, or leaving dead air, both wreck the feel — tune it, and expect it to be hard.
- **Frontier-model latency.** The most capable text model may simply be too slow for a voice turn. Right-size, and cascade.
- **Transcription errors acted on blindly.** Confirm consequential actions; a homophone shouldn't cancel someone's flight.

## Key insight
<!-- bite: 935ab6a9-6701-4009-9a30-f6ed47204c9d -->

**A voice agent is your text LLM stack wrapped in speech-in/speech-out — either as a streamed STT→LLM→TTS pipeline (control, reuse) or a speech-native realtime model (natural, low-latency) — and the defining constraint is sub-second latency, which forces you to stream and overlap every stage.** The genuinely voice-specific engineering is the conversation mechanics: turn-taking, barge-in, and pacing. Everything else you learned in this track (tools, RAG, evals, safety, reliability) still holds — it just now has to happen fast enough to feel like talking.

## Related
<!-- bite: fc3665ce-9627-4111-80b8-ba10b22163fa -->
- [[ai-engineering/09-multimodal/index|Multimodal AI]] — STT and TTS as the building blocks
- [[ai-engineering/14-cost-caching-and-latency/index|Cost, Caching & Latency]] — streaming and right-sizing for the latency budget
- [[ai-engineering/08-agents/index|Agents]] — a voice agent is an agent that listens and speaks
- [[ai-engineering/10-safety-and-production/index|Safety & Production]] — the raised stakes of voice actions
