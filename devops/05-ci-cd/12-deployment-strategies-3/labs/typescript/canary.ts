import type { App } from "./app.ts";
import type { Proxy } from "./proxy.ts";

// Canary: the new version gets `percent` of the requests; the stable instances share the rest.
export function canary(p: Proxy, stable: App[], next: App, percent: number) {
  const each = (100 - percent) / stable.length;
  p.set([...stable.map((a) => ({ url: a.url, weight: each })), { url: next.url, weight: percent }]);
}

// The check: the canary's error rate in what customers got. Over the limit, it's taken out at once.
export function judge(p: Proxy, stable: App[], answers: string[], version: string, limit = 0.01) {
  const mine = answers.filter((a) => a.startsWith(version));
  const rate = mine.filter((a) => a.endsWith("FAIL")).length / mine.length;
  if (rate > limit) p.set(stable.map((a) => ({ url: a.url, weight: 1 })));
  return rate;
}
