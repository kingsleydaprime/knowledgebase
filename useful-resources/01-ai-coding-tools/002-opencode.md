---
id: f07e4fd3-b343-40c9-866c-1b7701c0d713
---

# OpenCode

**OpenCode is an open-source coding agent for the terminal — with desktop and web interfaces too — that connects to the LLM provider of your choice and gives the model file, search and command tools to work on your code.**

## What OpenCode is
<!-- bite: 08140591-3a09-4dec-afde-e69b92d98733 -->

- **What it is:** A coding agent you configure yourself. It ships with built-in support for many LLM providers (connect with `/connect`), and agents, permissions, skills, commands, plugins and MCP servers are all defined in configuration you control. Its built-in agents are **Build** (the default coding agent) and **Plan** (explores and plans without editing), plus **General** and **Explore** subagents for research and searching.
- **Why it is worth keeping:** It does not lock you to one vendor's model — swap providers without swapping tools, and tune permissions per agent. It is also the harness this knowledgebase is currently being worked in, so its behaviour, costs and sharp edges are the ones actually observed here rather than read about.
- **Link:** [OpenCode documentation](https://opencode.ai/docs/) — install methods, providers, agents and configuration all start there.
- **Cost or access limits:** The software is open source; you pay the provider whose model you connect for the tokens you use. There is also an optional OpenCode subscription for bundled model access — check the current price on the docs before relying on any figure.
- **Caveats:** Output quality follows the model you connect, not the tool, so a weak model makes OpenCode look bad. The configuration is powerful — agent permissions decide what may edit files or run shell commands, so set them deliberately, especially per project. Check which major version's docs you are reading before copying configuration.
- **Last checked:** 2026-12-11.

## The word "agent" inside OpenCode
<!-- bite: ebdf2fcb-21cd-40e1-aecb-6fa0b7ce1640 -->

Both uses appear in its own docs, which is where the confusion starts. OpenCode *the product* is "an open source coding agent". Inside it, an *agent* is a named profile: a system prompt, a model preference and permissions, run as either the main agent of a session (**primary**, e.g. Build or Plan) or a child session the main agent launches (**subagent**, e.g. Explore). A subagent starts with fresh context and reports back when it finishes.

## Related
<!-- bite: f4a1c54d-b78a-4367-9679-1feb8362d8a0 -->

- [[useful-resources/01-ai-coding-tools/index|AI Coding Tools]] — the group, and the model / agent / tool distinction
- [[useful-resources/01-ai-coding-tools/001-claude-code|001 — Claude Code]] — the vendor-built alternative this one is compared against
- [[tools/agent-skills/index|Agent Skills]] — instruction files that configure how a coding agent behaves
