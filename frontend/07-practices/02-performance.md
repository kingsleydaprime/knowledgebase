---
id: f37d5428-53e8-4277-86f6-1715d8f59905
---

# Performance

**Frontend performance is how fast a web page loads and how quickly it responds when you tap or scroll.**

## What frontend performance is
<!-- bite: e1110931-9f75-44f0-928c-31d1b0b94cd6 -->

How fast is fast enough? People leave a slow site, especially on a cheap phone with weak data.

## Measure first, and measure the right thing
<!-- bite: bc896cc6-5046-4d58-93b1-0388a28ce4f5 -->

**Lab data** (Lighthouse, on your machine) is reproducible and unrepresentative. **Field data** (real users, real devices) is noisy and true.

**Chrome's Core Web Vitals are the standard**, and each maps to a different cause:

| Metric | Measures | Good | Usually caused by |
|---|---|---|---|
| **LCP** | Largest element painted | < 2.5s | Slow server, render-blocking resources, unoptimised images |
| **INP** | Responsiveness to interaction | < 200ms | **Long tasks blocking the main thread** |
| **CLS** | Unexpected layout shift | < 0.1 | Images/ads without dimensions, late-loading fonts |

**INP replaced FID in 2024** and is harder to satisfy — FID measured only the *first* interaction's delay; INP measures every interaction end to end.

**The diagnostic order:**
1. Which metric is bad?
2. **Network or CPU?** The waterfall vs the Performance panel's long tasks
3. Fix one thing
4. **Measure again**

**Guessing is the expensive path** — the same method as [[computer-architecture/13-performance|performance method]] several layers down.

## Network
<!-- bite: 0382ed47-1088-40c5-b517-6449dc426236 -->

**JavaScript is the most expensive byte you ship**, because it must be downloaded, parsed, compiled *and* executed — unlike an image, which is only decoded.

- **Code splitting per route** — the biggest single lever in most apps
- **Tree shaking** — and check it works. A CommonJS dependency, or one with side effects, silently defeats it
- **Analyse the bundle** (`rollup-plugin-visualizer`, `@next/bundle-analyzer`) — **there is nearly always a surprise**, usually a date library or an icon set imported whole
- **Modern formats** — AVIF/WebP, responsive `srcset`, and **always set `width`/`height`** so the browser reserves space (that's the CLS fix)
- **Lazy-load below the fold**; **preload the LCP image**
- **`font-display: swap`** plus `<link rel="preload">` for fonts, and prefer variable fonts
- **Compress** — Brotli over gzip

**The single biggest win in many real apps is third-party scripts.** Analytics, chat widgets, tag managers, A/B tools. **Audit them, defer them, and delete the ones nobody can name an owner for** — it's the least technical and most effective performance work available.

## CPU
<!-- bite: 7d730a2e-a21e-455c-9355-da6a1b93be2b -->

**Long tasks are what INP measures**, and the main thread does layout, paint and input alongside your JavaScript → [[frontend/01-foundations/02-the-browser-and-the-dom|the browser]].

- **Break up long tasks** — `scheduler.yield()`, or chunk the work
- **Web Workers** for genuinely heavy computation. **The only real parallelism you have**
- **Virtualise long lists** — render the visible window, not 10,000 rows
- **Memoise expensive subtrees** — deliberately, after profiling, not by reflex
- **Debounce/throttle** high-frequency handlers; better, use `IntersectionObserver` instead of `scroll`

**Animate `transform` and `opacity` only** — those run on the compositor. Anything else forces layout or paint per frame → [[frontend/01-foundations/02-the-browser-and-the-dom|reflow and repaint]].

## The React-specific ones
<!-- bite: 8fbe985f-9be0-46bd-99a8-d174e3912cec -->

**Most "React is slow" is one of four things:**

1. **Rendering the whole tree on every keystroke** — state too high. Move it down → [[frontend/02-structuring-a-frontend/01-components-and-composition|components]]
2. **A context whose value is a new object each render** — every consumer re-renders → [[frontend/03-state-and-data/01-state-management|state]]
3. **Unstable props** — inline objects, arrays and functions break `memo`
4. **Unvirtualised long lists**

**Profile with React DevTools before memoising anything.** `useMemo` and `useCallback` are not free — they cost memory and comparison, and applied blindly they make things slower while looking like optimisation. **React Compiler (19+) automates much of this**, which is a good reason not to hand-optimise pre-emptively.

## A budget beats a vibe
<!-- bite: c8f299ed-717e-4dfc-8469-c440ba14d918 -->

**Set numbers, enforce them in CI:**

```text
JS  ≤ 170 KB compressed on the critical path
LCP ≤ 2.5s on a mid-tier Android over 4G
INP ≤ 200ms
CLS ≤ 0.1
```

**Fail the build when a budget is exceeded.** Otherwise performance degrades by a kilobyte a week and nobody can point at the commit that did it — the same argument as an [[devops/12-sre-and-platform-engineering/02-site-reliability-engineering|error budget]].

**Test on a real mid-range Android**, or at minimum throttle to 4× CPU slowdown. **Your laptop is the least representative device you own** — and this is the single most common reason a "fast" site is slow for actual users.

## What not to bother with
<!-- bite: 67535f88-2f44-4bb5-9b0c-ece2918848d5 -->

**Micro-optimising JavaScript.** `for` vs `forEach` is irrelevant next to a 300 KB bundle.

**Optimising before measuring.** The bottleneck is rarely where you assume.

**Chasing a Lighthouse 100.** It's a lab proxy. **Field data is the thing users experience**, and a perfect lab score with bad field INP is common.

## Related
<!-- bite: 8ffcc715-4763-4618-a68e-ab0e03348670 -->
- [[frontend/07-practices/01-frontend-best-practices|frontend best practices]]
- [[frontend/01-foundations/02-the-browser-and-the-dom|the browser and the DOM]]
- [[frontend/06-rendering/index|rendering]] — strategy affects LCP directly
- [[computer-architecture/13-performance|performance method]]

## About this lesson
<!-- bite: e6a5153f-6684-43a9-8cdb-f423b34b4bc3 -->

**Level:** Intermediate. **Covers:** Core Web Vitals, the method, and the fixes that actually move the numbers.

*Source: [reference] — from web.dev and the Core Web Vitals documentation, Aug 2026.*
