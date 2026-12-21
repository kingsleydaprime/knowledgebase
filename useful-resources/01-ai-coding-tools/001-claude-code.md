---
id: 522024c6-ae90-4bf6-8a64-6c5c1b1d16f5
---

# Claude Code

**Claude Code is Anthropic's agentic coding tool: a program that reads your codebase, edits files and runs commands to carry out a task you describe, from the terminal, an IDE extension, a desktop app or the web.**

## What Claude Code is
<!-- bite: 2629b02f-a659-4a33-b84d-a7f67c61b444 -->

- **What it is:** Anthropic's own coding agent. You describe the work ("write tests for the auth module, run them, and fix any failures"), and it plans, edits across files, runs commands and checks its own results. It can also connect to external tools through MCP, follow project instructions in `CLAUDE.md` files, run reusable skills and hooks, and spawn sub-agents for parallel work.
- **Why it is worth keeping:** It is the vendor-built reference point for this category — the tool to compare every other coding agent against, and the one most documentation, examples and team setups assume. If a workflow is described anywhere as "in Claude Code", this is the original.
- **Link:** [Claude Code documentation](https://code.claude.com/docs/en/overview) — start there; it covers install, surfaces and pricing links.
- **Cost or access limits:** Most surfaces require a Claude subscription or an Anthropic Console account. Plans and usage limits change often, so check the pricing page linked from the docs before budgeting on a number. Some surfaces (terminal CLI, VS Code, JetBrains) also support third-party providers.
- **Caveats:** It needs an account, and it works with real file and command access — read its permission prompts properly, especially outside a git-tracked project. Code sent to the model is governed by Anthropic's terms, so check before pointing it at client or private code.
- **Last checked:** 2026-12-11.

## The word "agent" inside Claude Code
<!-- bite: e59db969-435c-437c-a491-a203ca51808a -->

Claude Code itself is the coding agent (the product). *Inside* it, there are also sub-agents: extra agent sessions it can spawn on parts of a task and pull results back from. Its Agent SDK is the documented way to build custom agents on the same machinery.

## Related
<!-- bite: a0e96b66-5917-4db9-80a0-69a8bfa8f1c9 -->

- [[useful-resources/01-ai-coding-tools/index|AI Coding Tools]] — the group, and the model / agent / tool distinction
- [[useful-resources/01-ai-coding-tools/002-opencode|002 — OpenCode]] — the open-source, model-agnostic alternative
- [[using-ai/03-choosing-a-tool|Choosing a Tool]] — where coding tools sit among chat and research tools
