---
id: 477b7ff4-0052-4a98-ae65-af44f5374b0b
---

# Helix

**Helix is a free, open-source modal text editor for the terminal, written in Rust, that ships with the IDE features built in — language servers, Tree-sitter syntax and navigation work out of the box.**

## What Helix is
<!-- bite: 2f0d949b-2265-40da-9ac1-bdee98714eac -->

- **What it is:** A post-Vim modal editor built from scratch: selection-first editing (multiple selections are a core primitive, inspired by Kakoune), syntax-tree-aware navigation and text objects, built-in LSP completion/diagnostics/goto-definition with no extra configuration, a fuzzy finder, project-wide search and surround editing among the defaults. No Electron, no VimScript, no JavaScript — it is made to run over SSH and tmux on a plain terminal.
- **Why it is worth keeping:** It is the batteries-included answer to Neovim: the modern terminal-editor experience (LSP, highlighting, motions) with far less fiddling, which makes it the easier on-ramp to modal editing and the simpler tool to keep working. Its own FAQ puts it plainly — if Neovim is the modern Vim, Helix is post-modern.
- **Link:** [helix-editor.com](https://helix-editor.com/) — feature tour, docs and GitHub.
- **Cost or access limits:** Free and open source; development is supported by optional sponsorship.
- **Caveats:** There is currently **no plugin system** — the project's FAQ says one is intended eventually, but at the last check you cannot extend Helix the way you can Neovim, so a missing feature means waiting rather than installing. It is terminal-only in practice (a GUI front-end is an eventual prototype plan, not a shipped thing), and its selection–action model differs from Vim's operator model, so Vim habits need unlearning.
- **Last checked:** 2026-12-11.

## Related
<!-- bite: 5b3e19fd-1ec7-4d84-a8aa-33ab8a7a9f22 -->

- [[useful-resources/02-code-editors/index|Code Editors]] — the group and its comparison table
- [[useful-resources/02-code-editors/006-neovim|006 — Neovim]] — the assemble-it-yourself modal editor, with the vault's setup note
- [[useful-resources/02-code-editors/004-zed|004 — Zed]] — a graphical editor with a built-in Helix mode
