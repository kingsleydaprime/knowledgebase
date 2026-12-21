import { startApp, type App } from "./app.ts";
import type { Proxy } from "./proxy.ts";

// Point the proxy at one colour: every new request goes there, at once.
export const flip = (p: Proxy, to: App[]) => p.set(to.map((a) => ({ url: a.url, weight: 1 })));

// Blue-green: start the whole of green beside blue, check every green instance before any customer reaches it,
// then flip. Blue keeps running, so going back is the same single flip. A green that fails its check is
// stopped, and customers never see it. `start` is how an instance is started; the lab swaps it for a broken one.
export async function blueGreen(p: Proxy, blue: App[], version: string, bootMs: number,
                                check: (a: App) => Promise<boolean>, start = startApp) {
  const green = await Promise.all(blue.map(() => start(version, bootMs)));
  for (const g of green) {
    if (!(await check(g))) {
      await Promise.all(green.map((a) => a.stop()));
      throw new Error(`green failed its check at ${g.url}; blue is still live`);
    }
  }
  flip(p, green);
  return green;
}
