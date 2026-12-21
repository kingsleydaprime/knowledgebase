---
id: ea8c9489-663a-4c3b-980d-02f5256115d6
---

# Perch AI

**Perch AI is a general agent harness that runs the same agent across web, desktop and terminal — and Perch Code is that harness pointed at a codebase, with shell, search, file editing, background jobs and a sealed sandbox.**

## What Perch AI is
<!-- bite: fdd01e3b-db13-449d-aa1d-643d991be38a -->

- **What it is:** You hand it a job in plain language; it reads the files in the folder you open, runs commands, splits big jobs across helper agents, checks their findings and cites where each claim came from. On desktop and CLI it is a full coding harness: real `bash`/`grep`/`glob`, validated file edits, detached background builds and tests, a network-disabled sandbox whose runs are recorded, plan mode with mutating tools blocked, and git/GitHub work where publishing sits behind an explicit permission gate. The web surface is the light one — cited answers in the browser, with no filesystem, shell or sandbox.
- **Why it is worth keeping:** It is the contrasting shape in this group. Claude Code is vendor-built and coding-first; OpenCode is coding-first and self-configured. Perch is general work first — built for audited document, legal and financial work — with coding as one workload on the same machinery, so the same session, memory and permission rules carry from a repo to the documents around it. Its permissions are also drawn by a useful line: reversible work can run alone, irreversible work (force pushes, bulk deletes, sends) always stops for you.
- **Link:** [perchai.app](https://perchai.app/) — product overview; [Perch Code](https://perchai.app/code) for the coding harness, and the [harness docs](https://perchai.app/docs/concepts/harness) for the full toolset and permission modes.
- **Cost or access limits:** Starter is free with no card needed, including a monthly usage allowance on a rotating pool of models. Pro was listed at $10/month during Early Access (up from a $20 list price) and Ultra at $30/month with no 5-hour limit, at the last check — usage is metered in dollars of model usage, so read the [pricing page](https://perchai.app/pricing) for current limits. Bringing your own API key works on any plan with no Perch limits. Models are routed automatically (their **Roost**), pinned by name, or supplied by your own key.
- **Caveats:** Web has no local file or shell access — coding work needs the desktop app or CLI (`npm install -g perchai-cli`). Starter's data programme is on by default for eligible Perch-funded usage and can be turned off; check the privacy notes for any model before pasting sensitive material. Plans, model lists and launch offers were changing weekly when last checked, so treat every figure here as a snapshot.
- **Last checked:** 2026-12-11.

## The word "agent" here
<!-- bite: c3a5dcb4-4cd8-425e-b4f0-7395bd432aa9 -->

Perch is explicit about the layering this group opens with: the product is an **agent harness**, and inside it the workers are helpers — spawned during a turn (**Workers**), planned as a parallel team (**Flock**), or detached to propose file changes and wait for approval (**Delegate**, where nothing is written until you say so). Helpers can run on a different model from the main agent, so one model can check another's work instead of grading its own.

## Related
<!-- bite: 2b1aae71-6c30-4633-9de5-d5ce4095878f -->

- [[useful-resources/01-ai-coding-tools/index|AI Coding Tools]] — the group, and the model / agent / tool distinction
- [[useful-resources/01-ai-coding-tools/001-claude-code|001 — Claude Code]] — coding-first, one vendor's models
- [[useful-resources/01-ai-coding-tools/002-opencode|002 — OpenCode]] — coding-first, open source, your own provider
