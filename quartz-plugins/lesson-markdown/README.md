# Lesson markdown

Two things the vault writes work in EruditeMe and on GitHub, but not in Quartz. This plugin mends them when the site is built. The lessons themselves don't change.

1. **Pictures with `../`.** `![…](../images/a.svg)` in a folder lesson pointed to the top of the site, so the picture was missing. The plugin gives Quartz the path from the top of the vault.
2. **Maths blocks that open with text on the `$$` line**, such as `$$\begin{aligned}` with more lines under it. Quartz read the rest of the page as one broken formula. The plugin puts each `$$` on its own line. EruditeMe has the same rules in `src/lib/markdown/math-fences.ts`.

It has no dependencies. It is switched on in `quartz/quartz.config.yaml`, before the other transformers. Test it with `node --test` in this folder.

**Not covered:** pictures written as HTML (`<img src="…">`), and a `$` inside a picture's alt text, which Quartz still reads as maths.
