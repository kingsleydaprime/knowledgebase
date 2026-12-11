# AI Coding Tools

**AI coding tools are programs that let a language model read a codebase, edit files and run commands in a loop until a task is done, rather than only answering in a chat window.** Claude Code and OpenCode are coding-first tools built around the terminal; Perch Code is the same kind of harness inside Perch AI, a general agent that also works on the web and desktop.

## Think of it like this

A model on its own is a brain with no hands: it can guide you, but it cannot open a file. A coding tool is the workshop around that brain — hands (file and command tools), a bench (your project and its context), and a foreman who keeps handing the brain the result of its last action: *read this error, now fix it, now run it again.*

**Where the analogy stops working.** A worker remembers yesterday. A model forgets between sessions unless the tool saves that context somewhere — which is why these tools have session files, memory files and permission settings, and why changing tools can feel like losing a colleague's memory.

## Words used in this group

In plain English, because the same word gets used for three different layers:

1. **Model**: This is also known as an **LLM (large language model)**. This is the program that predicts text. It cannot touch your files by itself.
2. **Agent**: This is a model plus tools plus a loop: act, see what happened, act again, until the goal is reached or it stops to ask. The loop is what makes it an agent instead of a chatbot.
3. **Coding agent / agentic coding tool**: This is the finished product — the loop and tools built into a program you install or open. The vendors use both names for the same thing: OpenCode calls itself "an open source coding agent", and Claude Code calls itself "an agentic coding tool".
4. **Agent profile / subagent**: This is a named role *inside* one of those tools — a system prompt, a chosen model and a set of permissions. OpenCode's built-ins are **Build** and **Plan** (the main agent) and **General** and **Explore** (subagents the main agent can send off to search or research). It is also known as a **subagent** when the main agent launches it in its own child session.

So when someone says "my coding agent fixed the bug", they usually mean layer 3. When the tool says "launch the Explore agent", they mean layer 4.

## The two questions that separate these tools

- **Where do you work?** In a terminal, or inside an editor?
- **Whose model do you pay for?** The vendor's subscription, or a provider/key of your own?

| Tool | Where you work | Whose model | Entry |
|---|---|---|---|
| Claude Code | Terminal first, plus IDE, desktop and web | Anthropic's, on a Claude subscription or Console account | [[useful-resources/01-ai-coding-tools/001-claude-code\|001 — Claude Code]] |
| OpenCode | Terminal first, plus desktop and web | Any provider you connect — the tool itself is open source | [[useful-resources/01-ai-coding-tools/002-opencode\|002 — OpenCode]] |
| Perch AI | Web, desktop and CLI — coding is one workload among document and audit work | Routed for you, pinned by name, or your own API key on any plan | [[useful-resources/01-ai-coding-tools/003-perchai\|003 — Perch AI]] |

## What's here

1. [[useful-resources/01-ai-coding-tools/001-claude-code|001 — Claude Code]] — Anthropic's agentic coding tool: the vendor-built reference point.
2. [[useful-resources/01-ai-coding-tools/002-opencode|002 — OpenCode]] — the open-source, model-agnostic coding agent: bring your own provider.
3. [[useful-resources/01-ai-coding-tools/003-perchai|003 — Perch AI]] — a general agent harness across web, desktop and CLI, whose Perch Code mode works a repo with the same audited permissions and sandbox.

## How to choose

Pick by **where you already work** first: terminal people rarely settle into an editor fork, and editor people rarely live in a terminal. Then check whose model you are paying for and what the limits are before committing — give two of them the same real task for a fortnight and keep the one whose mistakes you can work with. Prices and limits move every few months; each entry below is dated for exactly that reason.

## Related

- [[useful-resources/index|Useful Resources]] — the parent collection and its entry format
- [[tools/index|Tools]] — how a tool, once chosen, is set up on this machine
- [[using-ai/03-choosing-a-tool|Choosing a Tool]] — the same questions for chat, search and research tools
- [[tools/agent-skills/index|Agent Skills]] — instruction files that configure how a coding agent behaves
