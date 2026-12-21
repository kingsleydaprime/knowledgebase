---
id: f7cda8e8-a562-4d96-8512-ea08875c7817
---

# Neovim

**Neovim is a free, open-source modal text editor for the terminal — Vim's editing model rebuilt as a hyperextensible platform you configure, in Lua, into the editor you work in.**

## What Neovim is
<!-- bite: 9f3b79ea-4ae5-4cc5-9b03-31d18c78aff4 -->

- **What it is:** A terminal editor that runs the same over SSH, in tmux and on a laptop, using Vim's modal model: normal mode for commands, insert mode for typing, text objects for "inner bracket" style edits. Configuration lives in `init.lua`; plugins add language servers (LSP), syntax trees (Tree-sitter), fuzzy finding and everything else — or a ready-made distribution assembles them for you. GUIs exist as optional front-ends, including one inside VS Code.
- **Why it is worth keeping:** When the work happens in terminals — servers, containers, remote machines — Neovim is already there, with one config following you everywhere. It is also the editor this vault already has a working setup for, rather than a hypothetical one.
- **Link:** [neovim.io](https://neovim.io/) — releases, documentation and plugin listings. The vault's own setup is [[tools/neovim/neovim-setup|Setting up Neovim]] (LSPs, formatters and plugins via an NvChad-style distribution).
- **Cost or access limits:** Free and open source; no account, no subscription.
- **Caveats:** The learning curve is real — modal editing, Lua configuration and plugin assembly are a project before they are a productivity gain, so budget the setup time honestly. What you assemble is also what you maintain: when a plugin breaks, the debugger is you.
- **Last checked:** 2026-12-11.

## Related
<!-- bite: 88587e98-dbc2-4c19-bace-32e04c9fcb55 -->

- [[useful-resources/02-code-editors/index|Code Editors]] — the group and its comparison table
- [[tools/neovim/neovim-setup|Setting up Neovim]] — this vault's working configuration notes
- [[useful-resources/02-code-editors/007-helix|007 — Helix]] — the modal terminal editor with the features already built in
