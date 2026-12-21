# Quartz

## What Quartz is

**Quartz is the static site generator that turns this vault's Markdown notes into a website.**

These lessons are about this site's own Quartz set-up: its real configuration, the decisions behind it, and the problems that were only solved by getting them wrong first. For the full list of options, read the reference docs shipped at `quartz/docs/`.

## By the end you'll be able to

- follow a Quartz build from file glob to emitted page;
- change `quartz.config.yaml` and know which plugin order matters;
- restyle the site through its colour variables and `custom.scss`;
- move components between layout slots;
- tune the graph view for a large vault;
- publish the vault with GitHub Actions and keep chosen notes off the site.

> **The most useful habit:** in Quartz v5, plugins are installed npm packages under `node_modules/@quartz-community/`. When the docs are ambiguous, read the shipped source — it's version-matched and unambiguous. That's how the graph link-colour behaviour in note 05 was pinned down, after the docs turned out not to mention it at all.

## Lessons

0. [[tools/quartz/00-introduction|00 — Introduction]] — what Quartz is and what these notes cover, the route through all six, and what to have ready before lesson 01
1. [[tools/quartz/01-how-quartz-works|01 — How Quartz Works]] — the build pipeline (glob → parse → filter → emit), why some plugins must be emitters, the `"nav"` event, and how v5 differs from every v4 tutorial online
2. [[tools/quartz/02-configuration|02 — Configuration]] — `quartz.config.yaml` section by section; `order` vs `priority`; the transformer chain and why its sequence matters
3. [[tools/quartz/03-theming-and-styling|03 — Theming and Styling]] — the eight colour variables and what each *actually* drives, palette choices for long-form reading, and `custom.scss` as the extension point
4. [[tools/quartz/04-layout-and-components|04 — Layout and Components]] — the eight slots, groups, conditional rendering, per-page-type overrides, and page frames
5. [[tools/quartz/05-the-graph-view|05 — The Graph View]] — every option, tuning for 855 notes instead of 50, and the link-colour mechanic that makes a working graph look broken
6. [[tools/quartz/06-publishing-this-vault|06 — Publishing This Vault]] — the symlink layout and its one hazard, the deploy workflow, and the three different ways to keep a note off the site

## The findings worth remembering

Three things that cost real time to find and aren't in the Quartz docs:

- **`--lightgray` is the graph's link colour**, not just a border colour. The graph paints to canvas and reads CSS variables at draw time, so if `lightgray` sits near the background, every edge is invisible until hovered — and no graph option will fix it, because CSS can't reach a canvas. (Note 05)
- **Never symlink the vault root into `content/`.** Quartz lives inside the vault, so that creates a filesystem cycle. Symlink each top-level folder. (Note 06)
- **`fetch-depth: 0` in the deploy workflow is load-bearing.** Dates come from git history; a shallow clone makes every page claim it was modified today. (Note 06)

## Not covered yet

- **No custom component or plugin has been written yet.** That's the next real step — a dedicated `/graph` page is the obvious first one, and it's the thing note 04 stops short of
- **No custom page frame**, for the same reason
- **The `bases` and `canvas` page types are enabled but unused** — Obsidian Bases and Canvas files would render, but this vault has none
- **Search, popovers and SPA routing are used but not studied** — they work, and nobody has looked at how

## About this subject

- **Level:** intermediate. You should be comfortable with npm, YAML and a little CSS.
- **Source:** this site's own Quartz v5 configuration and the shipped plugin source under `node_modules/@quartz-community/`.

## Related
- [[tools/quartz/01-how-quartz-works|Start here]]
- [[devops/05-ci-cd/02-ci-cd-tools|CI/CD Tools]] — the deploy pipeline dissected as a teaching example
- [[git/24-the-github-cli-2|The GitHub CLI 2]] — `gh run watch` for following a deploy
- [[frontend/frameworks/next/index|Next.js]] — static generation with a runtime attached, for contrast
- [[HOME|Vault README]] — what this site is publishing
