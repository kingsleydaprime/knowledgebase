# Code Editors

**A code editor is the program you open to read and change code: files, syntax highlighting, search, and shortcuts for the edits you make hundreds of times a day.** This group collects the ones worth knowing by name — what each is for, what it costs, and where it fits next to the AI coding tools.

## Think of it like this

An editor is your desk: the surface where the work actually happens. An IDE bolts specialist stations onto that desk — a debugger station, a build station, a test station. An AI coding tool from [[useful-resources/01-ai-coding-tools/index|group 01]] is someone else working *at* your desk, or at a bench of their own next door.

**Where the analogy stops working.** A desk never rearranges itself. Editors grow extensions, learn your keybindings, autocomplete your next line and, in the newest ones, run agents in side panels — the desk reshapes itself around the worker, which is most of what separates these programs.

## Words used in this group

1. **Code editor**: This is also known as a **text editor** when it mainly handles plain text. This is a program for opening, reading and editing files, with syntax highlighting and search at minimum.
2. **IDE (integrated development environment)**: This is an editor plus the surrounding stations built in — debugger, build and test runners, refactoring tools — aimed at one project at a time rather than loose files.
3. **Extension / plugin**: This is an add-on that gives an editor a new language, theme or feature. Editors live or die by how easy this is.
4. **Modal editing**: This is editing by mode: in *insert* mode you type text, in *normal* mode keys become commands ("delete inner bracket"). Neovim and Helix work this way; it is fast once learned and baffling before.
5. **Editor fork**: This is a copy of one editor's codebase changed into another product. Cursor and PearAI both started as forks of VS Code, so their habits carry over.

One naming trap: **PearAI** (002, an editor) is not **Perch AI** ([[useful-resources/01-ai-coding-tools/003-perchai|group 01, entry 003]], an agent harness). Different companies, different kinds of tool.

## The three questions that separate these editors

- **Graphical or terminal?** Mouse-and-window editors, or keyboard-only editors inside a terminal over SSH/tmux?
- **Where does AI live?** Built into the editor, bolted on as an extension or external agent, or not present at all?
- **Ecosystem or batteries included?** Grow it with extensions, or accept the defaults and configure little?

| Editor | Shape | AI | Cost snapshot | Entry |
|---|---|---|---|---|
| Visual Studio Code | Graphical | Agents now built in; choose model and harness | Free; official build under Microsoft's licence | [[useful-resources/02-code-editors/001-vs-code\|001 — VS Code]] |
| PearAI | Graphical (VS Code-based) | Agent and model router inside | Free to try; paid hosted-model credits | [[useful-resources/02-code-editors/002-pearai\|002 — PearAI]] |
| Cursor | Graphical (VS Code-based) | AI-native: agents, cloud agents, CLI | Free limited tier; paid subscription tiers | [[useful-resources/02-code-editors/003-cursor\|003 — Cursor]] |
| Zed | Graphical (native, not a fork) | External agents / own keys; hosted AI on Pro | Free forever; Pro $10/month | [[useful-resources/02-code-editors/004-zed\|004 — Zed]] |
| Sublime Text | Graphical, lightweight | None built in — pair with plugins or group 01 tools | Evaluate free; $99 personal licence | [[useful-resources/02-code-editors/005-sublime-text\|005 — Sublime Text]] |
| Neovim | Terminal, modal | Via plugins and external agents | Free and open source | [[useful-resources/02-code-editors/006-neovim\|006 — Neovim]] |
| Helix | Terminal, modal | Via external agents; no plugin system yet | Free and open source | [[useful-resources/02-code-editors/007-helix\|007 — Helix]] |

## What's here

1. [[useful-resources/02-code-editors/001-vs-code|001 — Visual Studio Code]] — the default graphical editor: free, huge extension ecosystem, now agent-hosting itself.
2. [[useful-resources/02-code-editors/002-pearai|002 — PearAI]] — the open-source VS Code-based editor with an AI agent and model router inside.
3. [[useful-resources/02-code-editors/003-cursor|003 — Cursor]] — the AI-native editor: agents in the editor, the cloud and the terminal.
4. [[useful-resources/02-code-editors/004-zed|004 — Zed]] — the fast native editor built for collaboration with humans and agents.
5. [[useful-resources/02-code-editors/005-sublime-text|005 — Sublime Text]] — the lightweight, buy-once editor that opens instantly and stays out of the way.
6. [[useful-resources/02-code-editors/006-neovim|006 — Neovim]] — the modal terminal editor you assemble into an IDE yourself; setup note linked.
7. [[useful-resources/02-code-editors/007-helix|007 — Helix]] — the modal terminal editor with the IDE features already built in.

## How to choose

Start from where your work happens: if tutorials, teammates and job listings all assume a graphical editor, VS Code (or a fork of it) is the path of least resistance. If you live in SSH and tmux, choose between Neovim's build-it-yourself ecosystem and Helix's batteries included — try each for a week of real editing, because modal habits run deep. Speed and collaboration point to Zed; owning the tool outright points to Sublime Text. Whichever you pick, the AI coding tools in [[useful-resources/01-ai-coding-tools/index|group 01]] can run beside any of them.

## Known gaps

- **Emacs** — the other great extensible editor; no entry until there is something specific worth saving.
- **The JetBrains family** (IntelliJ, WebStorm, PyCharm) — full IDEs rather than editors; candidate entries if used.
- **Classic Vim** — Neovim's parent; covered only as background until a reason to split it out appears.

## Related

- [[useful-resources/index|Useful Resources]] — the parent collection
- [[useful-resources/01-ai-coding-tools/index|01 — AI Coding Tools]] — agents that work in or beside these editors
- [[tools/index|Tools]] — setup notes, including [[tools/neovim/neovim-setup|the Neovim setup]]
