import { startApp, type App } from "./app.ts";
import type { Proxy } from "./proxy.ts";

const all = (apps: App[]) => apps.map((a) => ({ url: a.url, weight: 1 }));

// Recreate: stop every old instance, then start the new ones. Simple, and nothing answers in between.
export async function recreate(p: Proxy, old: App[], version: string, bootMs: number) {
  await Promise.all(old.map((a) => a.stop()));
  const next = await Promise.all(old.map(() => startApp(version, bootMs)));
  p.set(all(next));
  return next;
}

// Rolling: for each old instance, start a new one, put it in the proxy, take the old one out, then stop it.
// Never fewer instances answering than before, but old and new answer side by side until the last swap.
export async function rolling(p: Proxy, old: App[], version: string, bootMs: number) {
  let live = [...old];
  for (const o of old) {
    const n = await startApp(version, bootMs);
    live = [...live.filter((a) => a !== o), n];
    p.set(all(live));
    await o.stop();
  }
  return live;
}
